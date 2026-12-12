"""test_predictions.py -- su3predict: the exact simulator against the model-level references of
su3models (1e-9), the design identities at circuit level, Stage 2 arm T against exp(-iHt) directly,
the twins, the handling of non-exact distributions, and the stored JSON files.  Plain asserts; run with
    <python> -I -B tests/test_predictions.py
or through tests/run_all.py."""
import json
import os
import sys

import numpy as np
from scipy.linalg import expm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3models as M  # noqa: E402
import su3circuits as C  # noqa: E402
import su3predict as P  # noqa: E402
import su3manifest as MF  # noqa: E402

PRED = os.path.join(ROOT, 'predictions')
_CACHE = {}


def predictions():
    if not _CACHE:
        for s in C.all_circuits():
            dist, q = P.predict(s)
            _CACHE[s.id] = (s, dist, q)
    return _CACHE


def _q(i, name):
    return predictions()[i][2][name]


def test_distributions_well_formed():
    for sid, (s, dist, q) in predictions().items():
        assert abs(sum(dist.values()) - 1) < 1e-12, sid
        for k in dist:
            parsed = P.parse_key(k)
            assert list(parsed) == [r for r in ('mid', 'fin', 'rec') if r in s.registers], (sid, k)
            for r, bits in parsed.items():
                assert len(bits) == s.registers[r] and set(bits) <= {'0', '1'}
        for name in s.quantities:
            assert q[name] is not None
    # key format: bit order checked on a calibration circuit with distinct bits
    d = P.simulate(C.build_stage(0)[1].circuit)           # walk_0: X on q0
    assert d == {'fin=01 rec=0': 1.0}


def test_against_model_references():
    worst = 0.0
    n = 0
    for sid, (s, dist, q) in predictions().items():
        if s.stage == 0 or s.meta.get('calibration'):
            continue
        if s.stage == 1:
            ref = M.stage1_reference(s.arm, s.g2, s.param)
        else:
            ref = M.stage2_reference(s.arm, s.g2, s.param)
        for k, v in ref.items():
            if k in q:
                d = abs(q[k] - v)
                worst = max(worst, d)
                n += 1
                assert d < 1e-9, (sid, k, q[k], v)
        for name in s.quantities:
            assert name in ref, (sid, name)
    assert n > 400
    print('   %d circuit-level numbers against model references, worst difference %.1e' % (n, worst))


def test_identities():
    for g2 in M.STAGE1_COUPLINGS:
        g = MF.gtag(g2)
        U = _q('s1_%s_U' % g, 'A')
        for t in M.STAGE1_TIMES:
            tt = MF.ttag(t)
            Lsec = _q('s1_%s_L_%s' % (g, tt), 'second_reading')
            Kp = _q('s1_%s_Kp_%s' % (g, tt), 'A')
            Km = _q('s1_%s_Km_%s' % (g, tt), 'A')
            F = _q('s1_%s_F_%s' % (g, tt), 'A')
            cf = M.stage1_closed_forms(g2, t)
            assert abs((Kp + Km) / 2 - Lsec) < 1e-12
            assert abs((F + U) / 2 - Lsec) < 1e-12
            assert abs((Km - Kp) / 2 - cf['S']) < 1e-12
            assert abs(_q('s1_%s_L_%s' % (g, tt), 'correlation') - cf['C']) < 1e-12
            assert abs(_q('s1_%s_L_%s' % (g, tt), 'first_reading') - U) < 1e-12
            # recorded form gives the same statistics
            for k in ('first_reading', 'second_reading', 'correlation'):
                assert abs(_q('s1_%s_Lrec_%s' % (g, tt), k) - _q('s1_%s_L_%s' % (g, tt), k)) < 1e-12
        for t in M.STAGE1_IDLE_TIMES:
            assert abs(_q('s1_%s_I_%s' % (g, MF.ttag(t)), 'A') - U) < 1e-12
        for n in M.STAGE1_STEP_COUNTS:
            nn = MF.ntag(n)
            assert abs(_q('s1_%s_refU_%s' % (g, nn), 'A') - U) < 1e-12                   # ideal: the vacuum
            assert abs(_q('s1_%s_refL_%s' % (g, nn), 'second_reading') - U) < 1e-12      # second = first
            assert abs(_q('s1_%s_refL_%s' % (g, nn), 'correlation') - 1) < 1e-12
            assert abs(_q('s1_%s_refLrec_%s' % (g, nn), 'correlation') - 1) < 1e-12
            for k in ('second_reading', 'correlation'):
                assert abs(_q('s1_%s_Lsteprec_%s' % (g, nn), k) - _q('s1_%s_Lstep_%s' % (g, nn), k)) < 1e-12
    for g2 in M.STAGE2_COUPLINGS:
        g = MF.gtag(g2)
        Gz = predictions()['s2_%s_Gz' % g][2]
        Gx = _q('s2_%s_Gx' % g, 'X')
        assert abs(_q('s2_%s_F' % g, 'X') + Gx) < 1e-12                                 # average with Gx is 0
        assert abs(_q('s2_%s_I' % g, 'X') - Gx) < 1e-12
        assert abs(_q('s2_%s_M' % g, 'X')) < 1e-14
        for n in M.STAGE2_STEP_COUNTS:
            nn = MF.ntag(n)
            for k in ('P1', 'P2', 'J'):
                assert abs(_q('s2_%s_refNz_%s' % (g, nn), k) - Gz[k]) < 1e-12
            assert abs(_q('s2_%s_refNx_%s' % (g, nn), 'X') - Gx) < 1e-12
        # the unused code word is never populated by the ideal circuits
        for sid, (s, dist, q) in predictions().items():
            if s.stage == 2 and not s.meta.get('calibration'):
                if s.basis == 'z':
                    assert q['unused'] < 1e-24, sid
                if 'mid' in s.registers:
                    assert q['mid_unused'] < 1e-24, sid


def test_T_against_expm():
    for g2 in M.STAGE2_COUPLINGS:
        H3 = M.h2(g2)[np.ix_([0, 1, 3], [0, 1, 3])]
        for twin, arm in ((False, 'T'), (True, 'Z3T')):
            if twin and g2 != M.STAGE2_TWIN_COUPLING:
                continue
            Ht = M.h2(g2, twin)[np.ix_([0, 1, 3], [0, 1, 3])] if twin else H3
            for t in M.STAGE2_TIMES[g2]:
                U = expm(-1j * Ht * t)
                p2 = abs(U[1, 0]) ** 2
                sid = 's2_%s_%s_%s' % (MF.gtag(g2), arm, MF.ttag(t))
                assert abs(_q(sid, 'p2_given_p1') - p2) < 1e-10, (sid, _q(sid, 'p2_given_p1'), p2)
                assert abs(_q(sid, 'j_given_p1') - abs(U[2, 0]) ** 2) < 1e-10
                # symmetric runs: the look found P2, chance of P1
                assert abs(_q(sid, 'p1_given_p2') - abs(U[0, 1]) ** 2) < 1e-10


def test_twins():
    # Stage 1 twin: a two-level system (1, 3s) ringing at 2.587
    Hz = M.h1(1.0, True)[np.ix_([0, 2], [0, 2])]
    E, V = np.linalg.eigh(Hz)
    om = E[1] - E[0]
    assert abs(om - 2.5873624) < 1e-6
    a = V[:, 0] * np.sign(V[0, 0])
    w1 = (V[:, 1] @ np.diag([1, -1]) @ a) ** 2
    for t in M.STAGE1_TIMES + (M.STAGE1_EXTRA_TIME,):
        c = _q('s1_g100_Z3L_%s' % MF.ttag(t), 'correlation')
        assert abs(c - ((1 - w1) + w1 * np.cos(om * t))) < 1e-12
    assert abs(_q('s1_g100_Z3U', 'A') - 0.83740) < 5e-6
    # the swing of the Z3 line (design note: 0.93, 0.17, 0.63, 0.56 at t = 5, 10, 15, 20)
    for t, v in zip((5.0, 10.0, 15.0, 20.0), (0.929, 0.167, 0.628, 0.557)):
        assert abs(_q('s2_g200_Z3T_%s' % MF.ttag(t), 'p2_given_p1') - v) <= 0.0005 + 1e-12
    assert abs(_q('s2_g200_Z3Gx', 'X') - 0.985924) < 5e-7


def test_stage0_and_calibration_deterministic():
    for sid, (s, dist, q) in predictions().items():
        if s.stage == 0 or s.meta.get('calibration'):
            assert abs(q['p_expected'] - 1) < 1e-12, sid
            if s.stage == 0:
                assert q['decodes'] is True
                for k in ('repeat_agreement', 'mid_correct', 'mid_placement', 'fin_restored', 'neighbour_coherence'):
                    if k in q:
                        assert abs(q[k] - 1) < 1e-12, (sid, k)


def test_quantities_on_non_exact_input():
    s, dist, q = predictions()['s1_g100_L_t00500']
    scaled = {k: 2000 * v for k, v in dist.items()}                # counts-like weights
    q2 = P.quantities(s, scaled)
    for k in ('first_reading', 'second_reading', 'correlation', 'A'):
        assert abs(q2[k] - q[k]) < 1e-12
    noisy = dict(dist)
    noisy['mid=1 fin=11'] = -0.001                                  # quasi-probability
    q3 = P.quantities(s, noisy)
    assert all(q3[k] is not None and np.isfinite(q3[k]) for k in ('first_reading', 'second_reading', 'correlation'))
    tot = sum(noisy.values())
    assert abs(q3['correlation'] - sum(v * (1 - 2 * int(P.parse_key(k)['mid'])) *
                                       (1 - 2 * int(P.parse_key(k)['fin'][0])) for k, v in noisy.items()) / tot) < 1e-12
    sT, dT, qT = predictions()['s2_g200_T_t05000']
    none = {k: v for k, v in dT.items() if not k.startswith('mid=00')}
    assert P.quantities(sT, none)['p2_given_p1'] is None
    sN, dN, qN = predictions()['s2_g200_Nstepz_n04']
    bad = dict(dN)
    bad['fin=10'] = 0.01                                            # unused code word appears
    qb = P.quantities(sN, bad)
    assert abs(qb['unused'] - 0.01 / 1.01) < 1e-12 and abs(qb['P1'] - qN['P1']) < 1e-12
    sX, dX, qX = predictions()['s2_g200_Gx']
    assert abs(qX['X'] - (dX.get('fin=00', 0) - dX.get('fin=01', 0))) < 1e-15


def test_stored_json():
    files = {st: json.load(open(os.path.join(PRED, 'predictions_stage%d.json' % st))) for st in (0, 1, 2)}
    clist = json.load(open(os.path.join(PRED, 'circuit_list.json')))
    assert [files[st]['n_circuits'] for st in (0, 1, 2)] == [16, 131, 44]
    assert clist['n_circuits'] == 191 and len(clist['circuits']) == 191
    ids = [c['id'] for c in clist['circuits']]
    assert ids == [s.id for s in C.all_circuits()]
    for st in (0, 1, 2):
        assert files[st]['scored_names'] == MF.scored_names(st)
        assert files[st]['parameter_sha256'] == MF.parameter_hash()
        for sid, e in files[st]['circuits'].items():
            s, dist, q = predictions()[sid]
            assert e['qpy_sha256'] == C.circuit_hash(s.circuit), sid
            for k, v in dist.items():
                if v >= P.JSON_FLOOR:
                    assert abs(e['distribution'][k] - v) < 1e-12
            for k, v in q.items():
                if isinstance(v, float):
                    assert abs(e['quantities'][k] - v) < 1e-12, (sid, k)
                else:
                    assert e['quantities'][k] == v
    here = os.path.join(ROOT, 'code')
    for f, h in files[1]['code_sha256'].items():
        assert MF.sha256_file(os.path.join(here, f)) == h, 'stale predictions: %s changed; rerun su3predict.py' % f


TESTS = [test_distributions_well_formed, test_against_model_references, test_identities, test_T_against_expm,
         test_twins, test_stage0_and_calibration_deterministic, test_quantities_on_non_exact_input,
         test_stored_json]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_predictions: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
