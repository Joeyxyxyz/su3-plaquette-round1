"""test_analysis.py -- su3analysis: counts to verdicts.  Plain asserts; run with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_analysis.py
or through tests/run_all.py.  Offline; every measured distribution here is constructed from the stored
predictions (exact, distorted by known readout errors, damped, or sampled with a fixed seed).

(a) exact probabilities pushed through known readout errors (a separate forward implementation) and back
    return every prediction to 1e-10, all stages, both Stage 1 variants;
(b) sampled counts, 4,000 shots per circuit (2,000 per layout), known readout errors: every scored difference
    within 5 bootstrap standard deviations of the layout average and below 0.08, mean z^2 below 3, and the
    bootstrap sd of the unreferenced L numbers within 0.7-1.5 x the binomial value;
(c) the step arms damped by a known factor (physics and reference circuits alike) come back to the
    predictions to 1e-10; a reference pushed below 0.02 gives no value and the stage fails;
(d) a scored circuit (or its reference, or a calibration circuit) missing makes the stage FAIL;
(e) the rules on constructed cases just inside and just outside the tolerance, Stage 0 limits and consequences;
(f) dropped and omitted arms are listed as dropped, never as missing (SPEC amendments 8 and 9), and the Z3
    comparison of SPEC amendment 7 (reported, outside the rules; on by default, switched off here except where
    tested, with a small search so that the tests stay fast).
Also: converters, the rebuilt circuit descriptions against su3circuits, JSON and text output."""
import itertools
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3analysis as A  # noqa: E402
import su3manifest as MF  # noqa: E402

_PRED = {}


def preds(stage):
    if stage not in _PRED:
        _PRED[stage] = A.load_predictions(stage)
    return _PRED[stage]


# known readout errors (e0 = P(1|0), e1 = P(0|1)), different on the two layouts
ERRS = {
    'LA': {'fin0': (0.011, 0.023), 'fin1': (0.017, 0.031), 'mid0': (0.028, 0.041), 'mid1': (0.019, 0.037),
           'rec0': (0.013, 0.027), 'mid0@q0': (0.021, 0.035), 'mid0@q1': (0.030, 0.044)},
    'LB': {'fin0': (0.024, 0.012), 'fin1': (0.009, 0.038), 'mid0': (0.036, 0.022), 'mid1': (0.015, 0.046),
           'rec0': (0.031, 0.016), 'mid0@q0': (0.017, 0.029), 'mid0@q1': (0.026, 0.048)},
}


def _bits(registers):
    return [(r, i) for r in ('mid', 'fin', 'rec') if r in registers for i in range(registers[r] - 1, -1, -1)]


def _key(registers, vals):
    out, j = [], 0
    for r in ('mid', 'fin', 'rec'):
        if r in registers:
            out.append('%s=%s' % (r, ''.join(str(v) for v in vals[j:j + registers[r]])))
            j += registers[r]
    return ' '.join(out)


def distort(dist, registers, err_of_bit):
    """Forward readout: every true outcome spread over every read outcome with the product of per-bit
    probabilities (written separately from the module's tensor code)."""
    bits = _bits(registers)
    out = {}
    for k, p in dist.items():
        true = [int(c) for part in k.split(' ') for c in part.split('=')[1]]
        for read in itertools.product((0, 1), repeat=len(bits)):
            w = p
            for b, t, r in zip(bits, true, read):
                e0, e1 = err_of_bit(b)
                w *= ((1 - e0) if r == 0 else e0) if t == 0 else (e1 if r == 0 else (1 - e1))
            kk = _key(registers, read)
            out[kk] = out.get(kk, 0.0) + w
    return out


def _err_fn(stage, lay, entry):
    def f(b):
        reg, i = b
        if stage == 0 and reg == 'mid':
            return ERRS[lay]['mid0@q%d' % entry['meta']['qubit']]
        return ERRS[lay]['%s%d' % (reg, i)]
    return f


def exact_data(stage, readout=True, modify=None):
    """Two layouts holding the exact (optionally readout-distorted) distributions as float weights.
    modify(cid, dist) -> dist is applied before the readout distortion."""
    pr = preds(stage)
    lay = {}
    for n in ('LA', 'LB'):
        lay[n] = {}
        for cid, e in pr['circuits'].items():
            d = dict(e['distribution'])
            if modify is not None:
                d = modify(cid, d)
                if d is None:
                    continue
            if readout:
                d = distort(d, e['registers'], _err_fn(stage, n, e))
            lay[n][cid] = d
    return A.make_data(stage, lay)


def sampled_data(stage, shots_per_layout, seed):
    rng = np.random.default_rng(seed)
    d = exact_data(stage)
    for lay in d['layouts'].values():
        for cid, dist in lay['counts'].items():
            ks = list(dist)
            p = np.clip(np.array([dist[k] for k in ks]), 0, None)
            p /= p.sum()
            lay['counts'][cid] = {k: int(v) for k, v in zip(ks, rng.multinomial(shots_per_layout, p)) if v}
    return d


SMALL_Z3 = dict(e_max=4.0, x_max=1.5, grid=(81, 241), n_starts=20, n_polish=2)


def run(stage, data, **params):
    params.setdefault('nboot', 0)
    params.setdefault('z3_comparison', False)
    return A.analyze_stage(stage, data, preds(stage), params)


# ----------------------------------------------------------------------------------------------
# (a)
# ----------------------------------------------------------------------------------------------
def test_a_readout_roundtrip_exact():
    worst = 0.0
    for stage, variants in ((0, (None,)), (1, ('look', 'recorded')), (2, (None,))):
        pr = preds(stage)
        data = exact_data(stage)
        for var in variants:
            kw = {'stage1_variant': var} if var else {}
            res = run(stage, data, **kw)
            assert res['problems'] == [], res['problems']
            # readout matrices recovered
            for lay in ('LA', 'LB'):
                for lab, e in res['readout'][lay].items():
                    assert abs(e['e0'] - ERRS[lay][lab][0]) < 1e-12 and abs(e['e1'] - ERRS[lay][lab][1]) < 1e-12, (stage, lab)
            if stage == 0:
                assert res['verdict'] == 'PASS'
                for r in res['stage0_rows']:
                    for lay in ('LA', 'LB'):
                        dv = abs(r['readout_corrected'][lay] - r['predicted'])
                        worst = max(worst, dv)
                        assert dv < 1e-10, (r['name'], lay, dv)
                continue
            assert res['verdict'] == 'PASS', res['rule']
            n = 32 if stage == 1 else 16
            assert len(res['scored']) == n and res['rule']['n_scored'] == n
            for r in res['scored'] + res['reported'] + res['comparisons']['twin_arms']:
                for lay in ('LA', 'LB'):
                    dv = abs(r['measured'][lay] - r['predicted'])
                    worst = max(worst, dv)
                    assert dv < 1e-10, (r['name'], lay, dv)
                assert abs(r['difference']) < 1e-10, r['name']
            assert res['rule']['D'] < 1e-10
            for x in res['comparisons']['identities']:
                assert abs(x['difference']) < 1e-10, x['name']
            # every numeric prediction of every circuit is recovered (calibration circuits included)
            ev = A._layout_eval(stage, data['layouts']['LA']['counts'],
                                {c: A.SpecView(c, stage, e) for c, e in pr['circuits'].items()}, pr, 0.02)
            for cid, e in pr['circuits'].items():
                for q, v in e['quantities'].items():
                    if isinstance(v, float):
                        dv = abs(ev['rc'][cid][q] - v)
                        worst = max(worst, dv)
                        assert dv < 1e-10, (cid, q, dv)
    print('   (a) worst difference after the round trip: %.2e' % worst)


def test_a_correct_distribution_direct():
    reg = {'mid': 2, 'fin': 2}
    rng = np.random.default_rng(3)
    p = rng.random(16)
    p /= p.sum()
    true = {_key(reg, v): float(x) for v, x in zip(itertools.product((0, 1), repeat=4), p)}
    errs = {('mid', 1): (0.05, 0.08), ('mid', 0): (0.02, 0.1), ('fin', 1): (0.03, 0.01), ('fin', 0): (0.07, 0.04)}
    read = distort(true, reg, lambda b: errs[b])
    back = A.correct_distribution({k: 2000 * v for k, v in read.items()}, reg,
                                  {b: A.readout_matrix(*e) for b, e in errs.items()})
    assert max(abs(back[k] - true[k]) for k in true) < 1e-13
    # no clipping: a read distribution that is impossible under the matrices gives negative entries
    back = A.correct_distribution({'mid=00 fin=00': 1.0}, reg, {b: A.readout_matrix(*e) for b, e in errs.items()})
    assert min(back.values()) < 0 and abs(sum(back.values()) - 1) < 1e-12


# ----------------------------------------------------------------------------------------------
# (b)
# ----------------------------------------------------------------------------------------------
def test_b_shot_noise():
    for stage, seed in ((1, 11), (2, 12)):
        data = sampled_data(stage, 2000, seed)
        res = run(stage, data, nboot=60, seed=5)
        z2 = []
        for r in res['scored']:
            sd = r['bootstrap_sd']['average']
            assert sd is not None and sd > 0, r['name']
            z = r['difference'] / sd
            z2.append(z * z)
            assert abs(z) < 5 and abs(r['difference']) < 0.08, (r['name'], r['difference'], sd)
        mz2 = float(np.mean(z2))
        assert mz2 < 3.0, mz2
        assert res['verdict'] == 'PASS', res['rule']
        if stage == 1:
            # bootstrap sd of the unreferenced second readings against the binomial value of the read
            # (readout-distorted) expectation, scaled by the readout correction, averaged over two layouts
            for r in res['scored']:
                if '_L_' in r['circuit'] and r['quantity'] == 'second_reading':
                    var = 0.0
                    for lay in ('LA', 'LB'):
                        e0, e1 = ERRS[lay]['fin1']
                        a_read = (1 - e0 - e1) * r['predicted'] + (e1 - e0)
                        var += (1 - a_read ** 2) / 2000 / (1 - e0 - e1) ** 2
                    binom = 0.5 * np.sqrt(var)
                    ratio = r['bootstrap_sd']['average'] / binom
                    assert 0.7 < ratio < 1.4, (r['name'], ratio)
        print('   (b) stage %d: D = %.4f, mean z^2 = %.2f over %d scored numbers' % (
            stage, res['rule']['D'], mz2, len(z2)))


# ----------------------------------------------------------------------------------------------
# (c)
# ----------------------------------------------------------------------------------------------
STEP_ARMS = {1: ('Ustep', 'Lstep', 'refU', 'refL', 'Lsteprec', 'refLrec'), 2: ('Nstepz', 'Nstepx', 'refNz', 'refNx')}


def _damper(stage, f, only=None):
    pr = preds(stage)

    def modify(cid, d):
        e = pr['circuits'][cid]
        if e['arm'] not in STEP_ARMS[stage] or (only is not None and cid not in only):
            return d
        reg = e['registers']
        keys = [_key(reg, v) for v in itertools.product((0, 1), repeat=sum(reg.values()))]
        if stage == 2 and e['basis'] == 'z':
            # P1, P2 scale by f: the lost weight goes to J (fin = 11)
            out = {k: f * v for k, v in d.items()}
            out['fin=11'] = out.get('fin=11', 0.0) + (1 - f)
            return out
        out = {k: f * d.get(k, 0.0) + (1 - f) / len(keys) for k in keys}   # A, correlation, X scale by f
        return out
    return modify


def test_c_reference_correction_removes_damping():
    f = 0.62
    for stage, var in ((1, 'look'), (1, 'recorded'), (2, None)):
        kw = {'stage1_variant': var} if var else {}
        res = run(stage, exact_data(stage, modify=_damper(stage, f)), **kw)
        assert res['verdict'] == 'PASS', res['rule']
        nstep = 0
        for r in res['scored'] + res['reported']:
            if r.get('reference'):
                for lay in ('LA', 'LB'):
                    info = r['reference'][lay]
                    assert abs(info['readout_corrected'] - f * r['predicted']) < 1e-10, r['name']
                    assert abs(r['measured'][lay] - r['predicted']) < 1e-10, r['name']
                nstep += 1
        # Stage 1: Ustep 8 + Lstep 16 + Lsteprec 16 (all forms are in the data); Stage 2: Nstepz 8 + Nstepx 4
        assert nstep == (40 if stage == 1 else 12), (stage, nstep)
    # floor: refU n02 at g100 damped so that its A falls below 0.02 -> no value, FAIL
    res = run(1, exact_data(1, modify=_damper(1, 0.02, only={'s1_g100_refU_n02'})))
    assert res['verdict'] == 'FAIL' and res['rule']['missing'] == ['s1_g100_Ustep_n02:A'], res['rule']
    info = [r for r in res['scored'] if r['name'] == 's1_g100_Ustep_n02:A'][0]['reference']['LA']
    assert abs(info['reference_measured']) < 0.02 and info['value'] is None
    # just above the floor still gives a value
    res = run(1, exact_data(1, modify=_damper(1, 0.0250, only={'s1_g100_refU_n02', 's1_g100_Ustep_n02'})))
    assert res['verdict'] == 'PASS', res['rule']


# ----------------------------------------------------------------------------------------------
# (d)
# ----------------------------------------------------------------------------------------------
def _drop(ids, layouts=('LA', 'LB')):
    def modify_layouts(data):
        for n in layouts:
            for cid in ids:
                data['layouts'][n]['counts'].pop(cid, None)
        return data
    return modify_layouts


def test_d_missing_circuit_fails():
    cases = [
        (1, ['s1_g150_Lstep_n04'], ('LB',), ['s1_g150_Lstep_n04:second_reading', 's1_g150_Lstep_n04:correlation']),
        (1, ['s1_g100_L_t01250'], ('LA', 'LB'), ['s1_g100_L_t01250:second_reading', 's1_g100_L_t01250:correlation']),
        (1, ['s1_g100_refU_n04'], ('LA',), ['s1_g100_Ustep_n04:A']),
        (2, ['s2_g200_T_t10000'], ('LA', 'LB'), ['s2_g200_T_t10000:p2_given_p1']),
        (2, ['s2_g150_refNx_n04'], ('LB',), ['s2_g150_Nstepx_n04:X']),
    ]
    for stage, ids, lays, missing in cases:
        data = _drop(ids, lays)(exact_data(stage))
        res = run(stage, data)
        assert res['verdict'] == 'FAIL', (ids, res['rule'])
        assert res['rule']['missing'] == missing, (ids, res['rule']['missing'])
        assert any(ids[0] in p for p in res['problems']), res['problems']
    # a missing calibration circuit: no mid matrix, every looked number without a value
    res = run(1, _drop(['s1_cal_mid1'], ('LA',))(exact_data(1)))
    assert res['verdict'] == 'FAIL' and len(res['rule']['missing']) == 2 * (10 + 4)
    # an empty circuit (no shots) counts as missing
    data = exact_data(2)
    data['layouts']['LA']['counts']['s2_g200_M'] = {}
    res = run(2, data)
    assert res['verdict'] == 'FAIL' and res['rule']['missing'] == ['s2_g200_M:X']


# ----------------------------------------------------------------------------------------------
# (e)
# ----------------------------------------------------------------------------------------------
def test_e_rule_edges_constructed_rows():
    tau = 0.05
    base = [{'name': 'x%d' % i, 'predicted': 0.3 + 0.1 * i, 'average': 0.3 + 0.1 * i} for i in range(5)]
    for delta, verdict in ((tau - 1e-6, 'PASS'), (tau, 'PASS'), (tau + 1e-6, 'FAIL'),
                           (-(tau - 1e-6), 'PASS'), (-(tau + 1e-6), 'FAIL')):
        rows = [dict(r) for r in base]
        rows[3]['average'] += delta
        out = A.stage_rule(rows, tau)
        assert out['verdict'] == verdict and out['worst'] == 'x3', (delta, out)
    rows = [dict(r) for r in base]
    rows[1]['average'] = None
    assert A.stage_rule(rows, tau)['verdict'] == 'FAIL'
    rows = [dict(r) for r in base]
    rows[2]['average'] += 0.3
    rows[2]['dropped'] = True
    out = A.stage_rule(rows, tau, verdict_possible=False)
    assert out['verdict'] == 'NO VERDICT' and out['D'] < 1e-12
    assert A.stage_rule([], tau)['verdict'] == 'FAIL'


def _mix_uniform(target, lam):
    pr = {1: preds(1), 2: preds(2)}

    def modify(cid, d):
        if cid != target:
            return d
        e = pr[int(cid[1])]['circuits'][cid]
        reg = e['registers']
        keys = [_key(reg, v) for v in itertools.product((0, 1), repeat=sum(reg.values()))]
        return {k: (1 - lam) * d.get(k, 0.0) + lam / len(keys) for k in keys}
    return modify


def test_e_rule_edges_end_to_end():
    for stage, cid, q, tau in ((1, 's1_g100_Ustep_n02', 'A', 0.05), (2, 's2_g150_Nstepx_n04', 'X', 0.03)):
        pred = preds(stage)['circuits'][cid]['quantities'][q]
        for eps, verdict in ((-1e-4, 'PASS'), (1e-4, 'FAIL')):
            lam = (tau + eps) / pred                 # value = (1 - lam) * pred, reference untouched
            res = run(stage, exact_data(stage, modify=_mix_uniform(cid, lam)), tau=tau)
            assert res['verdict'] == verdict, (cid, eps, res['rule'])
            assert res['rule']['worst'] == '%s:%s' % (cid, q)
            assert abs(res['rule']['D'] - (tau + eps)) < 1e-10, res['rule']


def _s0_modify(changes):
    def modify(cid, d):
        return changes.get(cid, d)
    return modify


def test_e_stage0_limits_and_consequences():
    res = run(0, exact_data(0, readout=False))
    assert res['verdict'] == 'PASS'
    assert res['consequences']['stage1_variant'] == 'look' and res['consequences']['stage2_looked_arms'] == 'kept'
    assert res['consequences']['gate_randomisation'] == 'on'
    # with readout errors the raw repeat agreement carries the mid-run and the final read errors
    res = run(0, exact_data(0))
    assert res['verdict'] == 'PASS'
    for lay in ('LA', 'LB'):
        for k in (0, 1):
            m0, m1 = ERRS[lay]['mid0@q%d' % k]
            f0, f1 = ERRS[lay]['fin%d' % k]
            a0 = (1 - m0) * (1 - f0) + m0 * f0
            a1 = (1 - m1) * (1 - f1) + m1 * f1
            assert abs(res['repeat_agreement'][lay]['q%d' % k] - (a0 + a1) / 2) < 1e-12
    # final readout error just below / above 0.05 (no further distortion: raw counts are the read counts)
    for e0, verdict in ((0.049, 'PASS'), (0.051, 'FAIL')):
        ch = {'s0_cal_fin0': {'fin=00 rec=0': 1 - e0, 'fin=10 rec=0': e0}}
        res = run(0, exact_data(0, readout=False, modify=_s0_modify(ch)))
        assert res['verdict'] == verdict, (e0, res['rule'])
        assert res['rule']['decoding_ok']
    for e1, verdict in ((0.049, 'PASS'), (0.051, 'FAIL')):
        ch = {'s0_cal_fin1': {'fin=11 rec=1': 1 - e1, 'fin=11 rec=0': e1}}
        res = run(0, exact_data(0, readout=False, modify=_s0_modify(ch)))
        assert res['verdict'] == verdict, (e1, res['rule'])
    # repeat agreement on q1 just above / below 0.95 (mean of prep0 at 1.0 and prep1 at 2a - 1)
    for a, variant, s2 in ((0.951, 'look', 'kept'), (0.949, 'recorded', 'dropped')):
        ch = {'s0_mcm_prep1_1': {'mid=1 fin=10 rec=0': 2 * a - 1, 'mid=1 fin=00 rec=0': 2 - 2 * a}}
        res = run(0, exact_data(0, readout=False, modify=_s0_modify(ch)))
        assert res['verdict'] == 'PASS'
        assert abs(res['repeat_agreement']['LA']['q1'] - a) < 1e-12
        assert res['consequences']['stage1_variant'] == variant and res['consequences']['stage2_looked_arms'] == s2
    # on q0 only: Stage 2 looked arms dropped, Stage 1 keeps the look
    ch = {'s0_mcm_prep0_0': {'mid=0 fin=00 rec=0': 0.89, 'mid=1 fin=00 rec=0': 0.11}}
    res = run(0, exact_data(0, readout=False, modify=_s0_modify(ch)))
    assert res['consequences']['stage1_variant'] == 'look' and res['consequences']['stage2_looked_arms'] == 'dropped'
    # a known-answer circuit fails alone: judged separately (SPEC amendment 3): Stage 0 passes and gate
    # randomisation goes off; the old strict option no longer exists
    ch = {'s0_known_a': {'mid=1 fin=11 rec=0': 0.4, 'mid=0 fin=00 rec=0': 0.6}}
    data = exact_data(0, readout=False, modify=_s0_modify(ch))
    res = run(0, data)
    assert res['verdict'] == 'PASS' and res['consequences']['gate_randomisation'] == 'off'
    assert not res['rule']['known_answer_ok']
    assert 'known_answer_failure_fails_stage0' not in A.default_params(0)
    # ... on one layout only: the same
    data = exact_data(0, readout=False)
    data['layouts']['LB']['counts']['s0_known_b'] = {'mid=1 fin=10 rec=0': 0.3, 'mid=0 fin=00 rec=0': 0.7}
    res = run(0, data)
    assert res['verdict'] == 'PASS' and res['consequences']['gate_randomisation'] == 'off'
    # another deterministic circuit fails (mid bit wrong): FAIL, randomisation stays on
    ch = {'s0_mcm_flip_1': {'mid=0 fin=00 rec=0': 0.7, 'mid=1 fin=00 rec=0': 0.3}}
    res = run(0, exact_data(0, readout=False, modify=_s0_modify(ch)))
    assert res['verdict'] == 'FAIL' and res['consequences']['gate_randomisation'] == 'on'
    assert res['rule']['failed_decodes'] == ['s0_mcm_flip_1 on LA', 's0_mcm_flip_1 on LB']
    # one layout only: FAIL
    data = exact_data(0)
    del data['layouts']['LB']
    res = run(0, data)
    assert res['verdict'] == 'FAIL' and any('1 layout' in p for p in res['problems'])


def test_e_stage0_amendment3():
    """SPEC amendment 3: the readout limit includes the spare; a number missing on either layout has no
    value; repeat agreement fires on either layout; the thresholds are parameters."""
    # the spare's readout error (rec0, both kinds) is in the limit
    for cid, key_ok, key_bad in (('s0_cal_fin0', 'fin=00 rec=0', 'fin=00 rec=1'),
                                 ('s0_cal_fin1', 'fin=11 rec=1', 'fin=11 rec=0')):
        for e, verdict in ((0.049, 'PASS'), (0.051, 'FAIL')):
            res = run(0, exact_data(0, readout=False, modify=_s0_modify({cid: {key_ok: 1 - e, key_bad: e}})))
            assert res['verdict'] == verdict, (cid, e, res['rule'])
            assert res['rule']['decoding_ok']
    # a calibration circuit missing on one layout: that layout's final readout errors have no value -> FAIL
    data = exact_data(0, readout=False)
    del data['layouts']['LB']['counts']['s0_cal_fin1']
    res = run(0, data)
    assert res['verdict'] == 'FAIL' and not res['rule']['final_readout_ok']
    assert any(x['layout'] == 'LB' and x['e0'] is None for x in res['readout_checks'])
    # the repeat-agreement circuits missing on one layout: no value there -> the consequences fire (and the
    # missing deterministic circuit fails Stage 0)
    data = exact_data(0, readout=False)
    del data['layouts']['LA']['counts']['s0_mcm_prep1_0']
    res = run(0, data)
    assert res['repeat_agreement']['LA']['q0'] is None and res['repeat_agreement']['LB']['q0'] == 1.0
    assert res['consequences']['stage2_looked_arms'] == 'dropped' and res['verdict'] == 'FAIL'
    # poor agreement on one layout only fires; a lower threshold (parameter) does not
    data = exact_data(0, readout=False)
    data['layouts']['LB']['counts']['s0_mcm_prep1_1'] = {'mid=1 fin=10 rec=0': 0.896, 'mid=1 fin=00 rec=0': 0.104}
    res = run(0, data)
    assert abs(res['repeat_agreement']['LB']['q1'] - 0.948) < 1e-12 and res['repeat_agreement']['LA']['q1'] == 1.0
    assert res['verdict'] == 'PASS' and res['consequences']['stage1_variant'] == 'recorded'
    assert res['consequences']['stage2_looked_arms'] == 'dropped'
    res = run(0, data, agreement_min=0.94)
    assert res['consequences']['stage1_variant'] == 'look' and res['consequences']['stage2_looked_arms'] == 'kept'
    assert res['rule']['agreement_min'] == 0.94
    # the readout limit is a parameter too
    res = run(0, exact_data(0, readout=False, modify=_s0_modify({'s0_cal_fin0': {'fin=00 rec=0': 0.97,
                                                                                  'fin=00 rec=1': 0.03}})),
              readout_max=0.02)
    assert res['verdict'] == 'FAIL'


def test_stage2_dropped_looked_arms():
    data = exact_data(2, modify=_mix_uniform('s2_g200_M', 0.0))
    res = run(2, data, stage2_looked_dropped=True)
    assert res['verdict'] == 'NO VERDICT'
    assert sum(1 for r in res['scored'] if r.get('dropped')) == 10 and res['rule']['n_scored'] == 6
    # amendment 9: a job without the looked arms lists them as dropped, not as missing
    looked = [cid for cid, e in preds(2)['circuits'].items() if e['arm'] in ('M', 'T')]
    assert len(looked) == 2 + 8
    data = exact_data(2, modify=lambda cid, d: None if cid in looked else d)
    res = run(2, data, stage2_looked_dropped=True)
    assert res['verdict'] == 'NO VERDICT' and res['rule']['missing'] == [], res['rule']
    assert sorted(res['dropped_circuits']['ids']) == sorted(looked), res.get('dropped_circuits')
    assert not any('missing' in p for p in res['problems']), res['problems']
    assert 'dropped (not missing' in A.format_result(res)
    # without the consequence the same job names them as missing and fails
    res = run(2, data)
    assert res['verdict'] == 'FAIL' and any('missing' in p for p in res['problems']) and 'dropped_circuits' not in res


def test_f_omitted_idle_arms():
    """Amendment 8: under the fallback sampler the idle controls (arm I, reported only) are left out of the
    job; the analysis lists them as dropped by a pre-registered consequence, and the verdicts are unchanged."""
    for stage, n_i in ((1, 4), (2, 2)):
        idle = [cid for cid, e in preds(stage)['circuits'].items() if e['arm'] == 'I']
        assert len(idle) == n_i, idle
        full = run(stage, exact_data(stage))
        data = exact_data(stage, modify=lambda cid, d: None if cid in idle else d)
        res = run(stage, data, omitted_arms=['I'], omitted_reason='fallback sampler (test)')
        assert res['verdict'] == full['verdict'] == 'PASS' and res['problems'] == [], res['problems']
        assert sorted(res['dropped_circuits']['ids']) == sorted(idle)
        assert 'fallback sampler (test)' in res['dropped_circuits']['reason']
        assert abs(res['rule']['D'] - full['rule']['D']) < 1e-15
        res = run(stage, data)
        assert any('missing' in p for p in res['problems'])


def test_f_z3_comparison():
    """Amendment 7b: the Z3 comparison is attached to Stages 1 and 2 when switched on (the default), is never
    part of a rule, leaves out dropped rows, never raises, and the joint comparison takes both stages at
    g2 = 1.5."""
    assert A.default_params(1)['z3_comparison'] is True and A.default_params(2)['z3_comparison'] is True
    r1 = run(1, exact_data(1), z3_comparison=True, z3_params=SMALL_Z3)
    r1_off = run(1, exact_data(1))
    assert 'z3_comparison' not in r1_off and r1['verdict'] == r1_off['verdict'] and r1['rule'] == r1_off['rule']
    z = r1['z3_comparison']
    assert set(z['fits']) == {'stage1_g100', 'stage1_g150'} and 'no verdict' in z['verdict'].replace('without a', 'no')
    assert z['fits']['stage1_g150']['su3']['max_difference_from_measured'] < 1e-9
    r2 = run(2, exact_data(2), z3_comparison=True, z3_params=SMALL_Z3, stage2_looked_dropped=True)
    assert set(r2['z3_comparison']['fits']) == {'stage2_g200', 'stage2_g150'}
    names = r2['z3_comparison']['fits']['stage2_g150']['names']
    assert not any('_T_' in n or '_M:' in n for n in names) and len(names) == 3, names      # dropped rows left out
    r2 = run(2, exact_data(2))
    j = A.z3_comparison_of(r1, 'both', SMALL_Z3, other=r2)
    f = j['fits']['both_g150']
    assert f['n'] == 16 + 7 and all('_g150_' in n for n in f['names']), f['n']
    assert f['su3']['max_difference_from_measured'] < 1e-9
    assert json.loads(json.dumps(j, allow_nan=False)) == j
    bad = A.z3_comparison_of(r1, 'neither', SMALL_Z3)
    assert 'error' in bad and 'failed' in bad['verdict']
    txt = A.format_result(dict(r1, z3_comparison=r1['z3_comparison'], z3_joint_comparison=j))
    assert 'reported, no verdict' in txt and 'joint comparison' in txt
    # SPEC amendment 11.9: the comparison is made with the Z3 numbers as analysed, the raw ones beside them, and
    # the unlooked X of Gx (raw) for every Stage 2 coupling of a fit
    assert 'as analysed' in j['numbers'] and f['numbers'] == 'analysed'
    assert 'max_difference_raw_from_measured' in f['best_z3'] and all('best_z3_raw' in r for r in f['table'])
    assert [u['name'] for u in f['unlooked_x']] == ['s2_g150_Gx:X']
    assert abs(f['unlooked_x'][0]['su3'] - preds(2)['circuits']['s2_g150_Gx']['quantities']['X']) < 1e-10
    assert z['fits']['stage1_g150']['unlooked_x'] == []          # a Stage 1 fit has no Stage 2 coupling
    assert 'unlooked X of s2_g150_Gx (raw, reported)' in txt and 'with its raw numbers' in txt
    assert 'compared as analysed' in txt


# ----------------------------------------------------------------------------------------------
# formats and plumbing
# ----------------------------------------------------------------------------------------------
def test_converters():
    c = A.counts_from_register_bitstrings({'fin': ['10', '10', '01'], 'mid': ['1', '0', '1']}, sizes={'mid': 1, 'fin': 2})
    assert c == {'mid=1 fin=10': 1, 'mid=0 fin=10': 1, 'mid=1 fin=01': 1}
    c = A.counts_from_register_bitstrings({'mid': ['01', '11'], 'fin': ['00', '10'], 'rec': ['1', '0']})
    assert c == {'mid=01 fin=00 rec=1': 1, 'mid=11 fin=10 rec=0': 1}
    for bad in ({'fin': ['10'], 'mid': ['1', '0']}, {'fin': ['1x']}, {'foo': ['1']}):
        try:
            A.counts_from_register_bitstrings(bad)
            raise AssertionError('accepted %r' % bad)
        except ValueError:
            pass
    # qiskit joined format: last register of the circuit leftmost
    assert A.counts_from_joined({'1 10 0': 5, '0 00 1': 2}, ['mid', 'fin', 'rec']) == {'mid=0 fin=10 rec=1': 5,
                                                                                         'mid=1 fin=00 rec=0': 2}
    d = A.make_data(1, {'X': {'s1_cal_fin0': {'fin=00': 3}}})
    assert d == {'format': A.FORMAT, 'stage': 1, 'layouts': {'X': {'counts': {'s1_cal_fin0': {'fin=00': 3}}}}}


def test_specview_matches_circuits():
    import su3circuits as C  # noqa: PLC0415
    import su3predict as P  # noqa: PLC0415
    for stage in (0, 1, 2):
        pr = preds(stage)
        specs = C.build_stage(stage, 'all')
        assert [s.id for s in specs] == list(pr['circuits'])
        for s in specs:
            v = A.SpecView(s.id, stage, pr['circuits'][s.id])
            assert v.registers == s.registers and list(v.registers) == list(s.registers), s.id
            assert (v.arm, v.basis, v.quantities, v.g2, v.param) == (s.arm, s.basis, s.quantities, s.g2, s.param), s.id
            for k in ('expected', 'qubit', 'prepared', 'neighbour'):
                assert v.meta.get(k) == s.meta.get(k), (s.id, k)
            assert bool(v.meta.get('calibration')) == bool(s.meta.get('calibration'))
            assert bool(v.meta.get('twin')) == bool(s.meta.get('twin'))
            dist = pr['circuits'][s.id]['distribution']
            assert P.quantities(v, dist) == P.quantities(s, dist), s.id
            e = pr['circuits'][s.id]
            assert e['registers'] == s.registers and e['meta'] == P.entry_meta(s), s.id
    # the stored JSON alone is enough: an entry without registers or meta is refused
    e = dict(preds(1)['circuits']['s1_g100_L_t01250'])
    del e['meta']
    try:
        A.SpecView('x', 1, e)
        raise AssertionError('accepted an entry without meta')
    except ValueError:
        pass
    assert set(preds(1)['source_files']) == {'predictions_stage1.json'}


_NO_QISKIT = r"""
import sys, json
class _Block:
    def find_spec(self, name, path=None, target=None):
        if name == 'qiskit' or name.startswith('qiskit.') or name.startswith('qiskit_'):
            raise ImportError('qiskit blocked by test_runs_without_qiskit: ' + name)
        return None
sys.meta_path.insert(0, _Block())
sys.path.insert(0, sys.argv[1])
import su3analysis as A
import su3quantities
out = {}
for stage in (0, 1, 2):
    pr = A.load_predictions(stage)
    lay = {cid: e['distribution'] for cid, e in pr['circuits'].items()}
    res = A.analyze_stage(stage, A.make_data(stage, {'LA': lay, 'LB': lay}), pr,
                          {'nboot': 0, 'z3_params': dict(e_max=4.0, x_max=1.5, grid=(41, 121), n_starts=10, n_polish=1)})
    z = res.get('z3_comparison') or {}
    out[stage] = [res['verdict'], (res.get('rule') or {}).get('D'), sorted(z.get('fits') or {}), z.get('error')]
mods = sorted(m for m in sys.modules if m == 'qiskit' or m.startswith('qiskit'))
print(json.dumps({'out': out, 'qiskit_modules': mods}))
"""


def test_runs_without_qiskit():
    """su3analysis (with su3quantities, su3models, su3manifest) imports and analyses all three stages in a
    fresh interpreter in which every import of qiskit raises ImportError."""
    import subprocess  # noqa: PLC0415
    r = subprocess.run([sys.executable, '-I', '-B', '-c', _NO_QISKIT, os.path.join(ROOT, 'code')],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout.strip().splitlines()[-1])
    assert got['qiskit_modules'] == [], got
    assert got['out']['0'][0] == 'PASS' and got['out']['1'][0] == 'PASS' and got['out']['2'][0] == 'PASS', got
    assert got['out']['1'][1] < 1e-12 and got['out']['2'][1] < 1e-12, got
    # the Z3 comparison (on by default) ran without qiskit too
    assert got['out']['1'][2] == ['stage1_g100', 'stage1_g150'] and got['out']['2'][2] == ['stage2_g150', 'stage2_g200'], got
    assert got['out']['1'][3] is None and got['out']['2'][3] is None, got
    # and the block really bites: su3predict (which needs qiskit) fails under it
    r = subprocess.run([sys.executable, '-I', '-B', '-c', _NO_QISKIT.replace('import su3quantities', 'import su3predict'),
                        os.path.join(ROOT, 'code')], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode != 0 and 'qiskit blocked' in r.stderr, r.stderr[-500:]


def test_outputs_serialise():
    for stage in (0, 1, 2):
        res = run(stage, sampled_data(stage, 500, 7), nboot=3)
        txt = json.dumps(res, allow_nan=False)
        assert json.loads(txt) == res
        out = A.format_result(res)
        assert ('VERDICT: %s' % res['verdict']) in out
        for w in ('mass gap', 'confinement', 'flux tube', 'GeV', 'Lean'):
            assert w.lower() not in out.lower(), w
    src = open(os.path.join(ROOT, 'code', 'su3analysis.py')).read().lower()
    for w in ('mass gap', 'confinement', 'flux tube', 'gev', 'lean library'):
        assert w not in src, w


def test_layouts_not_two_no_verdict():
    """SPEC amendment 11.10: a Stage 1 or Stage 2 data set with one layout, or with three, gets NO VERDICT and a
    note saying how many were given; two layouts of the same exact data give PASS."""
    for stage in (1, 2):
        two = exact_data(stage)
        assert run(stage, two)['verdict'] == 'PASS'
        one = A.make_data(stage, {'LA': two['layouts']['LA']})
        three = A.make_data(stage, dict(two['layouts'], LC=two['layouts']['LA']))
        for data, n in ((one, 1), (three, 3)):
            res = run(stage, data)
            assert res['verdict'] == 'NO VERDICT', (stage, n, res['verdict'])
            assert res['rule']['verdict'] == 'NO VERDICT' and res['rule']['D'] is not None
            assert ('%d layout(s) given, 2 expected' % n) in res['verdict_note'], res.get('verdict_note')
            assert ('%d layout(s) given, 2 expected' % n) in A.format_result(res)
    # with Stage 0's drop as well, both reasons are given
    one = A.make_data(2, {'LA': exact_data(2)['layouts']['LA']})
    res = run(2, one, stage2_looked_dropped=True)
    assert res['verdict'] == 'NO VERDICT' and 'layout(s) given' in res['verdict_note'] and 'dropped' in res['verdict_note']


def test_docstring_states_contrast_rule_and_x_formula():
    """SPEC amendment 11.10: the module docstring states the readout-contrast rule and the exact X formula."""
    doc = A.__doc__
    assert 'MIN_READOUT_CONTRAST' in doc and '1 - e0 - e1 <= 0.02' in doc and A.MIN_READOUT_CONTRAST == 0.02
    assert 'X = [N(fin = 00) - N(fin = 01)] / N(all runs)' in doc
    assert 'exactly two layouts' in doc


def test_scored_lists_match_manifest():
    for stage, var in ((1, 'look'), (1, 'recorded'), (2, None)):
        kw = {'stage1_variant': var} if var else {}
        res = run(stage, exact_data(stage, readout=False), **kw)
        names = [r['name'] for r in res['scored']]
        assert names == (MF.scored_names(1, var) if stage == 1 else MF.scored_names(2))


def test_tolerance_status_text():
    """SPEC 12.12 (instructions dry run, finding 7): the text beside the tolerance is the caller's.  By default it is
    su3manifest's draft text; with TAU_STATUS_ADOPTED (what the runner passes for a device job under an adopted
    pre-registration) the result reads 'pre-registered value' and no longer calls its rule a draft."""
    assert A.TAU_STATUS_ADOPTED == 'pre-registered value'
    data = exact_data(1)
    draft = A.format_result(run(1, data))
    assert 'tau = 0.05 (%s)' % MF.PARAMS['tolerances']['status'] in draft and MF.DRAFT_NOTE in draft
    res = run(1, data, tau_status=A.TAU_STATUS_ADOPTED)
    out = A.format_result(res)
    assert 'tau = 0.05 (pre-registered value)' in out and MF.DRAFT_NOTE not in out, out[:400]
    assert res['params']['tau_status'] == 'pre-registered value' and res['verdict'] == 'PASS'


TESTS = [test_a_readout_roundtrip_exact, test_a_correct_distribution_direct, test_b_shot_noise,
         test_c_reference_correction_removes_damping, test_d_missing_circuit_fails,
         test_e_rule_edges_constructed_rows, test_e_rule_edges_end_to_end, test_e_stage0_limits_and_consequences,
         test_e_stage0_amendment3, test_stage2_dropped_looked_arms, test_f_omitted_idle_arms, test_f_z3_comparison,
         test_runs_without_qiskit, test_converters, test_specview_matches_circuits, test_outputs_serialise,
         test_layouts_not_two_no_verdict, test_docstring_states_contrast_rule_and_x_formula,
         test_scored_lists_match_manifest, test_tolerance_status_text]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            import traceback
            traceback.print_exc()
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_analysis: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
