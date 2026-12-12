"""test_rehearse.py -- the exact noisy simulator of su3rehearse on one stored snapshot (FakeMarrakesh, offline,
sockets blocked).  Checks: with all errors switched off it reproduces the stored predictions to 1e-9; noisy
probabilities are non-negative and sum to one; each device variant moves the numbers in the expected direction
(errors x 1.5, mid-run read twice as bad, dephasing of the waiting neighbour by the look, rotation angles 10%
short, the Z3 twin in place of SU(3)); the scaled target leaves the snapshot untouched; one small comparison with
Aer's own sampling; the device rebuilt from a calibration snapshot (SPEC 11.8) equals the backend's on the recorded
qubits; and a Stage 0 rehearsal end to end through su3analysis into a temporary folder.
Plain asserts; run alone with
    <python> -I -B tests/test_rehearse.py
or through tests/run_all.py.  The full rehearsal and the 200,000-shot validation are
    <python> -I -B code/su3rehearse.py run   and   <python> -I -B code/su3rehearse.py validate"""
import json
import math
import os
import socket
import sys
import tempfile
import time


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3rehearse as R  # noqa: E402
import su3isa as I  # noqa: E402
import su3quantities as Q  # noqa: E402

BE = R.fake_backend('FakeMarrakesh')
LINES = R.lines_of(BE)
LINE_A, LINE_B = LINES
PRED = {k: json.load(open(os.path.join(ROOT, 'predictions', 'predictions_stage%d.json' % k)))['circuits']
        for k in (0, 1, 2)}
_SPECS = {}


def specs(stage, v='faithful'):
    key = (stage, R.variant(v)['twin'], R.variant(v)['angle_factor'])
    if key not in _SPECS:
        _SPECS[key] = {s.id: s for s in R.stage_specs(stage, BE, LINES, v)[0]}
    return _SPECS[key]


_ISA = {}
_DEV = {}


def dist(cid, v='faithful', line=LINE_A):
    stage = int(cid[1])
    vv = R.variant(v)
    s = specs(stage, v)[cid]
    key = (cid, vv['twin'], vv['angle_factor'], tuple(line))
    if key not in _ISA:
        _ISA[key] = R.isa_circuit(s, BE, line, check=(vv['angle_factor'] == 1.0 and not vv['twin']))[1]
    if vv['name'] not in _DEV:
        _DEV[vv['name']] = R.Device(BE, vv)
    return R.exact_distribution(_ISA[key], I.layout_of(s, line), _DEV[vv['name']])


def quant(cid, d):
    stage = int(cid[1])
    return Q.quantities(specs(stage)[cid], d)


def maxdiff(d, p):
    return max(abs(d.get(k, 0.0) - p.get(k, 0.0)) for k in set(d) | set(p))


IDEAL_IDS = (['s0_' + a for a in ('all_zeros', 'walk_0', 'walk_1', 'walk_2', 'cal_fin0', 'cal_fin1', 'mcm_prep0_0',
                                  'mcm_prep1_0', 'mcm_prep0_1', 'mcm_prep1_1', 'mcm_flip_0', 'mcm_flip_1', 'spect_0',
                                  'spect_1', 'known_a', 'known_b')]
             + ['s1_cal_mid1', 's1_cal_rec1', 's1_g100_U', 's1_g100_L_t01250', 's1_g150_L_t03000', 's1_g100_Lstep_n02',
                's1_g100_refL_n02', 's1_g100_Lrec_t00500', 's1_g100_Lsteprec_n02', 's1_g100_Kp_t01000',
                's1_g100_Q_t02000', 's1_g100_I_t01000', 's1_g100_Z3L_t01250', 's1_g100_F_t00500']
             + ['s2_cal_mid1', 's2_g200_M', 's2_g200_T_t10000', 's2_g150_T_t06700', 's2_g200_Nstepz_n04',
                's2_g150_Nstepx_n04', 's2_g200_refNx_n04', 's2_g200_I', 's2_g200_F', 's2_g200_Z3T_t05000'])


def test_ideal_reproduces_predictions():
    worst = 0.0
    for cid in IDEAL_IDS:
        lines = (LINE_A, LINE_B) if cid.startswith('s0_') or 'rec' in cid else (LINE_A,)
        for line in lines:
            d = dist(cid, 'ideal', line)
            dd = maxdiff(d, PRED[int(cid[1])][cid]['distribution'])
            assert dd < 1e-9, (cid, line, dd)
            worst = max(worst, dd)
    print('  ideal device: %d circuits, worst outcome difference %.1e' % (len(IDEAL_IDS), worst))


def test_probabilities_sum_to_one():
    for v in ('faithful', 'errors_x1.5', 'midread_x2', 'spectator_0.05'):
        for cid in ('s0_spect_1', 's0_known_b', 's1_g100_L_t01250', 's1_g100_Lrec_t02000', 's1_g100_I_t02000',
                    's2_g200_T_t05000', 's2_g200_M'):
            d = dist(cid, v)
            assert abs(sum(d.values()) - 1.0) < 1e-12, (v, cid, sum(d.values()))
            assert min(d.values()) > -1e-15, (v, cid, min(d.values()))
    print('  probabilities: non-negative, sum 1 to 1e-12 (4 variants x 7 circuits)')


def test_scaled_target_leaves_snapshot():
    q = LINE_A[1]
    e0 = BE.target['measure'][(q,)].error
    t1 = BE.target.qubit_properties[q].t1
    t = R.scaled_target(BE.target, 1.5)
    assert abs(t['measure'][(q,)].error - 1.5 * e0) < 1e-15
    assert abs(t.qubit_properties[q].t1 - t1 / 1.5) < 1e-18
    assert BE.target['measure'][(q,)].error == e0 and BE.target.qubit_properties[q].t1 == t1
    R1 = R.Device(BE, 'faithful').readout(q)
    R15 = R.Device(BE, 'errors_x1.5').readout(q)
    assert abs(R15[0, 1] - 1.5 * R1[0, 1]) < 1e-12
    Rm = R.Device(BE, 'midread_x2').readout(q, mid=True)
    assert abs(Rm[1, 0] - 2 * R1[1, 0]) < 1e-12 and abs(R.Device(BE, 'midread_x2').readout(q)[1, 0] - R1[1, 0]) < 1e-15


def test_variants_move_in_expected_direction():
    # errors x 1.5: every looked and step number further from its prediction; readout errors larger
    for cid, qn in (('s1_g100_L_t01250', 'second_reading'), ('s1_g100_L_t01250', 'correlation'),
                    ('s1_g100_Lstep_n04', 'correlation'), ('s2_g200_T_t15000', 'p2_given_p1'),
                    ('s2_g200_Nstepx_n04', 'X')):
        pred = PRED[int(cid[1])][cid]['quantities'][qn]
        d1 = abs(quant(cid, dist(cid))[qn] - pred)
        d15 = abs(quant(cid, dist(cid, 'errors_x1.5'))[qn] - pred)
        assert d15 > d1 > 0.0, (cid, qn, d1, d15)
    e1 = quant('s0_cal_fin0', dist('s0_cal_fin0'))['bit1_fin1']
    e15 = quant('s0_cal_fin0', dist('s0_cal_fin0', 'errors_x1.5'))['bit1_fin1']
    assert e15 > e1 > 0.0
    # mid-run read twice as bad: repeat agreement and the waiting neighbour's coherence fall
    for k in (0, 1):
        a1 = quant('s0_mcm_prep1_%d' % k, dist('s0_mcm_prep1_%d' % k))['repeat_agreement']
        a2 = quant('s0_mcm_prep1_%d' % k, dist('s0_mcm_prep1_%d' % k, 'midread_x2'))['repeat_agreement']
        assert a2 < a1 < 1.0, (k, a1, a2)
        c1 = quant('s0_spect_%d' % k, dist('s0_spect_%d' % k))['neighbour_coherence']
        c2 = quant('s0_spect_%d' % k, dist('s0_spect_%d' % k, 'midread_x2'))['neighbour_coherence']
        assert c2 < c1 < 1.0, (k, c1, c2)
        # dephasing of the waiting neighbour by the look: the neighbour's contrast falls by about lam
        c5 = quant('s0_spect_%d' % k, dist('s0_spect_%d' % k, 'spectator_0.05'))['neighbour_coherence']
        assert 0.04 < (c1 - c5) / c1 < 0.06, (k, c1, c5)
        # the looked qubit's own reads do not see the spectator dephasing
        m1 = quant('s0_spect_%d' % k, dist('s0_spect_%d' % k))['mid_correct']
        m5 = quant('s0_spect_%d' % k, dist('s0_spect_%d' % k, 'spectator_0.05'))['mid_correct']
        assert abs(m1 - m5) < 1e-12
    # angles 10% short on an otherwise perfect device: the looked arm moves away from its prediction
    ideal_short = {'noise': False, 'angle_factor': 0.9, 'name': 'ideal_angles_0.9'}
    cid = 's1_g100_L_t01250'
    sr = quant(cid, dist(cid, ideal_short))['second_reading']
    assert abs(sr - PRED[1][cid]['quantities']['second_reading']) > 0.01, sr
    # the Z3 twin on a perfect device: arm L of SU(3) run with the twin gives the twin's own prediction (Z3L)
    twin_ideal = {'noise': False, 'twin': True, 'name': 'ideal_z3_twin'}
    for t in ('00500', '01250', '03000'):
        d = dist('s1_g100_L_t%s' % t, twin_ideal)
        assert maxdiff(d, PRED[1]['s1_g100_Z3L_t%s' % t]['distribution']) < 1e-9, t
        assert maxdiff(d, PRED[1]['s1_g100_L_t%s' % t]['distribution']) > 1e-3, t
    d = dist('s2_g200_T_t10000', twin_ideal)
    assert maxdiff(d, PRED[2]['s2_g200_Z3T_t10000']['distribution']) < 1e-9
    print('  variants: x1.5, mid-read x2, spectator dephasing, short angles and the twin all act as expected')


def test_waiting_through_the_look_decays():
    # the idle control's delay costs coherence: I (wait a measurement length) against U in Stage 2's X reading
    xi = quant('s2_g200_I', dist('s2_g200_I'))['X']
    xg = quant('s2_g200_Gx', dist('s2_g200_Gx'))['X']
    assert xi < xg, (xi, xg)


def test_tiny_aer_comparison():
    from qiskit_aer import AerSimulator
    import su3analysis as A
    shots = 20000
    sim = AerSimulator.from_backend(BE, method='density_matrix', seed_simulator=11)
    dev = R.Device(BE)
    for cid in ('s0_spect_0', 's1_g100_L_t01250'):
        s = specs(int(cid[1]))[cid]
        tq, sc = R.isa_circuit(s, BE, LINE_A)
        d = R.exact_distribution(sc, I.layout_of(s, LINE_A), dev)
        cnt = A.counts_from_joined(sim.run(sc, shots=shots).result().get_counts(), [c.name for c in sc.cregs])
        zmax = 0.0
        for k in set(d) | set(cnt):
            p = d.get(k, 0.0)
            if p * shots >= 5:
                zmax = max(zmax, abs(cnt.get(k, 0) / shots - p) / math.sqrt(p * (1 - p) / shots))
            else:
                assert cnt.get(k, 0) <= max(5, 10 * p * shots + 5), (cid, k, p, cnt.get(k))
        assert zmax < 4.5, (cid, zmax)
        print('  Aer %d shots, %s: largest |z| %.2f' % (shots, cid, zmax))


def test_device_from_snapshot():
    """SPEC 11.8: the device description rebuilt from a calibration snapshot (a JSON dict, no backend object) gives
    the same channels, readout matrices, waiting rates, durations and exact distributions on the recorded qubits as
    the backend itself; it never shares the backend's cached noise model; asymmetric readout uses both kinds."""
    import su3devicecheck as DC
    snap = json.loads(json.dumps(DC.snapshot_from_backend(BE, LINES)))      # as stored in lines.json
    sb = R.backend_from_snapshot(snap)
    assert sb.name != BE.name and snap['backend'] in sb.name
    d0, d1 = R.Device(BE), R.Device(sb)
    assert d1.nm is not d0.nm
    for line in LINES:
        x, y, z = line
        for q in line:
            assert abs(d1.readout(q) - d0.readout(q)).max() == 0.0, q
            assert d1.measure_ns(q) == d0.measure_ns(q)
            assert d1.t2[q] == d0.t2[q]
            for g in ('sx', 'x'):
                a, b = d0.gate_kraus(g, [q]), d1.gate_kraus(g, [q])
                assert len(a) == len(b) and max(abs(u - v).max() for u, v in zip(a, b)) < 1e-15, (g, q)
        for pair in ((y, z), (z, y), (x, y), (y, x)):
            a, b = d0.gate_kraus('cz', list(pair)), d1.gate_kraus('cz', list(pair))
            assert (a is None) == (b is None), pair
            if a is not None:
                assert max(abs(u - v).max() for u, v in zip(a, b)) < 1e-15, pair
    for cid in ('s1_g100_L_t01250', 's1_g100_Lrec_t02000', 's2_g200_I'):
        s = specs(int(cid[1]))[cid]
        tq, sc = R.isa_circuit(s, BE, LINE_B)
        lay = I.layout_of(s, LINE_B)
        assert maxdiff(R.exact_distribution(R.schedule(tq, sb), lay, d1), R.exact_distribution(sc, lay, d0)) < 1e-12, cid
    # asymmetric readout: P(1|0) and P(0|1) of the snapshot in place of the averaged error
    da = R.Device(R.backend_from_snapshot(snap, asymmetric_readout=True))
    q = str(LINE_A[1])
    Ra = da.readout(int(q))
    assert Ra[0, 1] == snap['qubits'][q]['prob_meas1_prep0'] and Ra[1, 0] == snap['qubits'][q]['prob_meas0_prep1']
    assert Ra[0, 1] != Ra[1, 0]
    print('  snapshot device: channels, readout, T2 and durations equal to the backend\'s on the six qubits')


def test_rehearse_stage0_end_to_end():
    with tempfile.TemporaryDirectory() as tmp:
        out = R.rehearse(0, 'FakeMarrakesh', 'faithful', out_root=tmp, nboot=5)
        folder = os.path.join(tmp, 'FakeMarrakesh', 'faithful')
        for f in ('stage0_counts.json', 'stage0_result.json', 'stage0_exact.json', 'stage0_table.txt'):
            assert os.path.exists(os.path.join(folder, f)), f
        data = json.load(open(os.path.join(folder, 'stage0_counts.json')))['data']
        for lab, lay in data['layouts'].items():
            assert len(lay['counts']) == 16
            assert all(sum(c.values()) == 1000 for c in lay['counts'].values())
        assert out['result']['verdict'] == 'PASS' and out['exact_result']['verdict'] == 'PASS'
        assert out['summary']['exact']['consequences']['stage1_variant'] == 'look'
        text = open(os.path.join(folder, 'stage0_table.txt')).read()
        bad = [w for w in ('mass' + ' gap', 'confine' + 'ment', 'flux' + ' tube', 'Ge' + 'V', 'Lean' + ' library')
               if w.lower() in text.lower()]
        assert not bad, bad
    src = open(os.path.join(ROOT, 'code', 'su3rehearse.py')).read().lower()
    for w in ('mass' + ' gap', 'confine' + 'ment', 'flux' + ' tube', ' ge' + 'v', 'lean' + ' library'):
        assert w not in src, w


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    order = ['test_ideal_reproduces_predictions', 'test_probabilities_sum_to_one', 'test_scaled_target_leaves_snapshot',
             'test_variants_move_in_expected_direction', 'test_waiting_through_the_look_decays',
             'test_tiny_aer_comparison', 'test_device_from_snapshot', 'test_rehearse_stage0_end_to_end']
    tests.sort(key=lambda f: order.index(f.__name__) if f.__name__ in order else 99)
    failed = 0
    for t in tests:
        t0 = time.time()
        try:
            t()
            print('PASS %s (%.1f s)' % (t.__name__, time.time() - t0))
        except Exception as ex:  # noqa: BLE001
            failed += 1
            import traceback
            traceback.print_exc()
            print('FAIL %s: %r' % (t.__name__, ex))
    print('test_rehearse: %d/%d passed' % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
