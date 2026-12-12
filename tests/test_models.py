"""test_models.py -- su3models against the design note's numbers (to the digits printed there) and
against the reference outputs of the design work (read-only).  Plain asserts; run alone with
    <python> -I -B tests/test_models.py
or through tests/run_all.py."""
import hashlib
import json
import os
import sys

import numpy as np
from scipy.linalg import expm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3models as M  # noqa: E402

# The design work's reference outputs are read from the package's own copies (SPEC 11.11), so that the
# package verifies from any location; ORIGIN.json records where they came from and their sha256.
REF = os.path.join(ROOT, 'checks', 'reference_data', 'stage-predictions')
# The originals, two folders above the package; compared with the copies only when they are present.
MATH = os.path.dirname(os.path.dirname(ROOT))
REF_FILES = ('stage1_predictions.json', 'stage1_extra.json', 'stage2_predictions.json')


def _sha256(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def near(x, v, digits):
    """x printed to `digits` decimals equals v."""
    return abs(x - v) <= 0.5 * 10 ** (-digits) + 1e-12


# ---------------------------------------------------------------------------------------------
def test_matrices():
    for g2 in (1.0, 1.5):
        for twin in (False, True):
            H = M.h1(g2, twin)
            assert H.shape == (4, 4) and np.allclose(H, H.T) and np.isrealobj(H)
    for g2 in (2.0, 1.5):
        for twin in (False, True):
            H = M.h2(g2, twin)
            assert np.allclose(H, H.T)
            # SPEC amendment 1: unused code word decoupled, with J's diagonal energy (g2/2) 16/3
            off = H - np.diag(np.diag(H))
            assert np.all(off[2, :] == 0) and np.all(off[:, 2] == 0)
            assert H[2, 2] == H[3, 3] == (g2 / 2) * (16 / 3)
            # so the diagonal depends on q1 only: d(q1 q0) = d(q1 0) for q0 = 1
            d = np.diag(H)
            assert d[0] == d[1] and d[2] == d[3]
            # PREP (lowest state within P1, P2, J) is the lowest state of the full 4 x 4 matrix
            E, V = np.linalg.eigh(H)
            assert E[1] - E[0] > 0.1
            psi = M.ground_state(H, M.STAGE2_SUPPORT)
            assert abs(abs(V[:, 0] @ psi) - 1) < 1e-12 and abs(psi[2]) == 0
    # Stage 1 matrix is the design note's (1, 3s, 6s, 8) matrix reordered to (1, 8, 3s, 6s)
    s = 2 ** 0.5
    W0 = np.array([[0, s, 0, 0], [s, 1, 1, s], [0, 1, 0, s], [0, s, s, 0]])
    C0 = np.array([0, 8 / 3, 20 / 3, 6.0])
    perm = [0, 3, 1, 2]
    for g2 in (1.0, 1.5):
        H0 = g2 * np.diag(C0) - W0 / (2 * g2)
        assert np.max(np.abs(H0[np.ix_(perm, perm)] - M.h1(g2))) < 1e-15
    assert np.allclose(M.A1, np.kron(np.diag([1, -1]), np.eye(2)))        # Z on q1 (msb)
    assert M.X2[0, 1] == M.X2[1, 0] == 1 and np.sum(np.abs(M.X2)) == 2


def test_ground_state():
    for g2 in (1.0, 1.5):
        psi = M.ground_state(M.h1(g2))
        assert psi[0] > 0 and abs(np.linalg.norm(psi) - 1) < 1e-14
        E = np.linalg.eigvalsh(M.h1(g2))
        assert abs(psi @ M.h1(g2) @ psi - E[0]) < 1e-12
        tw = M.ground_state(M.h1(g2, True), M.STAGE1_TWIN_SUPPORT)
        assert tw[1] == 0 and tw[3] == 0 and tw[0] > 0
    for g2 in (2.0, 1.5):
        psi = M.ground_state(M.h2(g2), M.STAGE2_SUPPORT)
        assert psi[2] == 0 and psi[0] > 0
    psi = M.ground_state(M.h1(1.0))
    # vacuum at g2 = 1: 90.9% no flux, 8.9% 3s, 0.14% octet, 0.06% sextet
    p = psi ** 2
    assert near(p[0], 0.909, 3) and near(p[2], 0.089, 3) and near(p[1], 0.0014, 4) and near(p[3], 0.0006, 4)


def test_stage1_design_numbers():
    psi = M.ground_state(M.h1(1.0))
    assert near(M.expval(psi, M.A1), 0.8205, 4)
    assert near(M.expval(M.ground_state(M.h1(1.5)), M.A1), 0.9678, 4)
    assert near(M.first_frequency(1.0), 2.396, 3)
    assert near(M.first_frequency(1.5), 3.724, 3)
    assert near(M.first_frequency(1.0, twin=True), 2.587, 3)
    table = {0.5: (0.6646, 0.7721, +0.2917, 0.7830), 1.0: (0.4136, 0.4577, +0.2088, 0.4472),
             1.25: (0.3222, 0.3683, +0.0585, 0.4038), 2.0: (0.5898, 0.7086, -0.3173, 0.8345),
             3.0: (0.7414, 0.8729, +0.2347, 0.7287), 7.0: (0.4244, 0.5160, -0.2834, 0.9223)}
    for t, (sec, cor, S, cz3) in table.items():
        r = M.stage1_reference('L', 1.0, t)
        cf = M.stage1_closed_forms(1.0, t)
        z = M.stage1_reference('Z3L', 1.0, t)
        assert near(r['second_reading'], sec, 4), (t, r)
        assert near(r['correlation'], cor, 4), (t, r)
        assert near(cf['S'], S, 4), (t, cf)
        assert near(z['correlation'], cz3, 4), (t, z)
        assert abs(cf['C'] - r['correlation']) < 1e-12 and abs(cf['mean2'] - r['second_reading']) < 1e-12
    om, w = M.spectral_weights(M.h1(1.0))
    assert near(w[0], 0.6732, 4) and near(w[1], 0.3118, 4) and near(w[2], 0.0136, 4) and near(w[3], 0.0014, 4)
    assert near(om[1], 2.396, 3) and near(om[2], 5.986, 3) and near(om[3], 7.337, 3)
    assert near(0.5 * np.sum(w * om), 0.419, 3)
    om15, w15 = M.spectral_weights(M.h1(1.5))
    assert near(0.5 * np.sum(w15 * om15), 0.119, 3)
    # step arms (dt = 0.2): the design note's and trotter_edges_output's digits
    steps = {(1.0, 2): (0.8203, 0.7119, 0.8392), (1.0, 4): (0.8186, 0.5101, 0.5659),
             (1.0, 8): (0.8182, 0.3444, 0.4176), (1.0, 12): (0.8206, 0.7987, 0.9397),
             (1.5, 2): (0.9666, 0.9103, 0.9387), (1.5, 4): (0.9650, 0.8437, 0.8700)}
    for (g2, n), (a, sec, cor) in steps.items():
        assert near(M.stage1_reference('Ustep', g2, n)['A'], a, 4), (g2, n)
        r = M.stage1_reference('Lstep', g2, n)
        assert near(r['second_reading'], sec, 4) and near(r['correlation'], cor, 4), (g2, n, r)
    # second reading lowest 0.305 at t = 1.39; at g2 = 1.5 it falls from 0.968 by at most 0.122
    ts = np.arange(0.0, 3.0, 0.01)
    sec = np.array([M.stage1_reference('L', 1.0, t)['second_reading'] for t in ts])
    assert near(sec.min(), 0.305, 3) and near(ts[np.argmin(sec)], 1.39, 2)
    ts = np.arange(0.0, 12.0, 0.25)
    sec = np.array([M.stage1_reference('L', 1.5, t)['second_reading'] for t in ts])
    assert near(0.96784 - sec.min(), 0.122, 3)
    # Q: zero-state start, A falls to 0.36 (0.3656 on the 0.25 grid at t = 6.5)
    assert near(M.stage1_reference('Q', 1.0, 6.5)['A'], 0.3656, 4)


def test_stage2_design_numbers():
    for g2, probs, X, split, Ts, Tz in (
            (2.0, (0.4973, 0.4973, 0.0054), 0.9946, 0.1817, (0.190, 0.614, 0.950, 0.937), (0.929, 0.167, 0.628, 0.557)),
            (1.5, (0.4921, 0.4921, 0.0158), 0.9842, 0.2567, (0.554, 0.913, 0.994, 0.530), (0.289, 0.460, 0.914, 0.273))):
        g = M.stage2_reference('Gz', g2)
        assert near(g['P1'], probs[0], 4) and near(g['P2'], probs[1], 4) and near(g['J'], probs[2], 4)
        assert near(M.stage2_reference('Gx', g2)['X'], X, 4)
        assert near(M.hopping_splitting(g2), split, 4)
        for t, v, vz in zip(M.STAGE2_TIMES[g2], Ts, Tz):
            assert near(M.stage2_reference('T', g2, t)['p2_given_p1'], v, 3), (g2, t)
            assert near(M.stage2_reference('Z3T', g2, t)['p2_given_p1'], vz, 3), (g2, t)
        assert M.stage2_reference('M', g2)['X'] == 0.0
        assert abs(M.stage2_reference('F', g2)['X'] + M.stage2_reference('Gx', g2)['X']) < 1e-15
    assert near(M.hopping_splitting(2.0, True), 0.5422, 4) and near(M.hopping_splitting(1.5, True), 0.7583, 4)
    assert near(2 * np.pi / M.hopping_splitting(2.0), 34.6, 1) and near(2 * np.pi / M.hopping_splitting(1.5), 24.5, 1)
    n4 = M.stage2_reference('Nstepz', 2.0, 4)
    assert near(n4['P1'], 0.4972, 4) and near(n4['P2'], 0.4972, 4)
    assert near(M.stage2_reference('Nstepx', 2.0, 4)['X'], 0.9943, 4)
    for (g2, n), (p1, p2, x) in {(2.0, 4): (0.49716, 0.49716, 0.9943), (2.0, 8): (0.49683, 0.49685, 0.9937),
                                 (1.5, 4): (0.49091, 0.49093, 0.9818), (1.5, 8): (0.49055, 0.49062, 0.9812)}.items():
        z = M.stage2_reference('Nstepz', g2, n)
        assert near(z['P1'], p1, 5) and near(z['P2'], p2, 5), (g2, n, z)
        assert near(M.stage2_reference('Nstepx', g2, n)['X'], x, 4)
        assert z['unused'] < 1e-28


# ---------------------------------------------------------------------------------------------
def _trotter_edges_step(H, dt):
    """Literal copy of step() from work/final-numbers2/trotter_edges.py (the checker's reference)."""
    D = np.diag(np.diag(H))
    facs = [D]
    n = len(H)
    for a in range(n):
        for b in range(a + 1, n):
            if abs(H[a, b]) > 1e-12:
                Mm = np.zeros_like(H)
                Mm[a, b] = Mm[b, a] = H[a, b]
                facs.append(Mm)
    seq = [(f, dt / 2) for f in facs] + [(f, dt / 2) for f in reversed(facs)]
    m = len(facs)
    seq = seq[:m - 1] + [(facs[-1], dt)] + seq[m + 1:]
    U = np.eye(n, dtype=complex)
    for f, t in seq:
        U = expm(-1j * f * t) @ U
    return U


def test_step_factors():
    f = M.step_factors(M.h1(1.0), 0.2)
    kinds = [('D' if x['kind'] == 'diag' else (x['a'], x['b'])) for x in f]
    assert kinds == ['D', (0, 2), (1, 2), (1, 3), (2, 3), (1, 3), (1, 2), (0, 2), 'D'], kinds
    assert [x['time'] for x in f] == [0.1, 0.1, 0.1, 0.1, 0.2, 0.1, 0.1, 0.1, 0.1]
    f2 = M.step_factors(M.h2(2.0), 0.5, M.STAGE2_UNUSED)
    assert [('D' if x['kind'] == 'diag' else (x['a'], x['b'])) for x in f2] == ['D', (0, 1), (0, 3), (1, 3), (0, 3), (0, 1), 'D']
    ft = M.step_factors(M.h1(1.0, True), 0.2)
    assert [('D' if x['kind'] == 'diag' else (x['a'], x['b'])) for x in ft] == ['D', (0, 2), 'D']
    for g2 in (1.0, 1.5):
        H = M.h1(g2)
        S = M.step_unitary(H, 0.2)
        assert np.max(np.abs(S - _trotter_edges_step(H, 0.2))) < 1e-13
        assert np.max(np.abs(M.inverse_step_unitary(H, 0.2) @ S - np.eye(4))) < 1e-13
        assert np.max(np.abs(S.conj().T @ S - np.eye(4))) < 1e-13
    for g2 in (2.0, 1.5):
        H = M.h2(g2)
        S = M.step_unitary(H, 0.5, M.STAGE2_UNUSED)
        # trotter_edges works on the 3 x 3 (P1, P2, J) matrix
        H3 = H[np.ix_([0, 1, 3], [0, 1, 3])]
        assert np.max(np.abs(S[np.ix_([0, 1, 3], [0, 1, 3])] - _trotter_edges_step(H3, 0.5))) < 1e-13
        assert np.max(np.abs(S[2, [0, 1, 3]])) == 0 and np.max(np.abs(S[[0, 1, 3], 2])) == 0
        assert np.max(np.abs(M.inverse_step_unitary(H, 0.5, M.STAGE2_UNUSED) @ S - np.eye(4))) < 1e-13
    # the step converges to exp(-i H dt) at second order
    H = M.h1(1.0)
    e1 = np.max(np.abs(M.step_unitary(H, 0.02) - M.evolve(H, 0.02)))
    e2 = np.max(np.abs(M.step_unitary(H, 0.01) - M.evolve(H, 0.01)))
    assert 6.0 < e1 / e2 < 10.0


def test_relations():
    for g2 in (1.0, 1.5):
        for t in M.STAGE1_TIMES + (M.STAGE1_EXTRA_TIME,):
            L = M.stage1_reference('L', g2, t)
            Kp = M.stage1_reference('Kp', g2, t)['A']
            Km = M.stage1_reference('Km', g2, t)['A']
            F = M.stage1_reference('F', g2, t)['A']
            U = M.stage1_reference('U', g2)['A']
            cf = M.stage1_closed_forms(g2, t)
            assert abs((Kp + Km) / 2 - L['second_reading']) < 1e-12
            assert abs((F + U) / 2 - L['second_reading']) < 1e-12
            assert abs((Km - Kp) / 2 - cf['S']) < 1e-12
            assert abs(L['correlation'] - cf['C']) < 1e-12
            assert abs(M.stage1_reference('I', g2, t)['A'] - U) < 1e-12
        for n in M.STAGE1_STEP_COUNTS:
            assert abs(M.stage1_reference('refU', g2, n)['A'] - M.stage1_reference('U', g2)['A']) < 1e-12
            r = M.stage1_reference('refL', g2, n)
            assert abs(r['second_reading'] - r['first_reading']) < 1e-12 and abs(r['correlation'] - 1) < 1e-12


def test_reference_scripts():
    """Against stage1_predictions.json, stage1_extra.json, stage2_predictions.json of the design work."""
    s1 = json.load(open(os.path.join(REF, 'stage1_predictions.json')))
    for g2 in (1.0, 1.5, 2.0):
        d = s1[str(g2)]
        psi = M.ground_state(M.h1(g2))
        assert np.max(np.abs(psi - np.array(d['vacuum_amplitudes_1_8_3s_6s']))) < 1e-12
        assert abs(M.expval(psi, M.A1) - d['mean_A']) < 1e-12
        for row in d['table']:
            t, C, S, mean2, shift, Kp, Km = row
            L = M.stage1_reference('L', g2, t)
            assert abs(L['correlation'] - C) < 1e-10 and abs(L['second_reading'] - mean2) < 1e-10
            assert abs(M.stage1_reference('Kp', g2, t)['A'] - Kp) < 1e-10
            assert abs(M.stage1_reference('Km', g2, t)['A'] - Km) < 1e-10
            assert abs(M.stage1_closed_forms(g2, t)['S'] - S) < 1e-10
    ex = json.load(open(os.path.join(REF, 'stage1_extra.json')))
    for g2 in (1.0, 1.5):
        for row in ex[str(g2)]['table']:
            t, Csu3, Cz3, qA, pers = row
            assert abs(M.stage1_reference('Z3L', g2, t)['correlation'] - Cz3) < 1e-10
            assert abs(M.stage1_reference('Q', g2, t)['A'] - qA) < 1e-10
        assert abs(M.first_frequency(g2, True) - ex[str(g2)]['z3']['omega']) < 1e-10
    s2 = json.load(open(os.path.join(REF, 'stage2_predictions.json')))
    for g2 in (2.0, 1.5, 1.0):
        for kind, twin in (('su3', False), ('z3', True)):
            d = s2['%s_%s' % (kind, g2)]
            g = M.stage2_reference('Gz', g2, twin=twin)
            assert np.max(np.abs(np.array([g['P1'], g['P2'], g['J']]) - np.array(d['ground_probs_P1_P2_J']))) < 1e-12
            assert abs(M.stage2_reference('Gx', g2, twin=twin)['X'] - d['X12_coherent']) < 1e-12
            assert abs(M.hopping_splitting(g2, twin) - d['splitting']) < 1e-12


def test_reference_copies():
    """The package's copies are the files ORIGIN.json names, byte for byte; and, when the design work lies
    beside the package (math/yang-mills/...), they still equal the originals there."""
    origin = json.load(open(os.path.join(REF, 'ORIGIN.json')))
    assert sorted(origin['sources']) == sorted(REF_FILES), origin['sources'].keys()
    for name in REF_FILES:
        rec = origin['sources'][name]
        assert _sha256(os.path.join(REF, name)) == rec['sha256'], name
    originals = [os.path.join(MATH, origin['sources'][n]['file']) for n in REF_FILES]
    if not all(os.path.isfile(p) for p in originals):
        # a clone elsewhere has no design work: the copies alone are the reference
        print('  test_reference_copies: comparison with the originals skipped: design work not present')
        return
    for name, path in zip(REF_FILES, originals):
        assert _sha256(path) == origin['sources'][name]['sha256'], 'design work changed: ' + path


TESTS = [test_matrices, test_ground_state, test_stage1_design_numbers, test_stage2_design_numbers,
         test_step_factors, test_relations, test_reference_scripts, test_reference_copies]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_models: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
