"""test_circuits.py -- su3circuits: counts per stage against SPEC.md section 3, ids, registers and their
wiring, barriers, exactness of PREP and of the step circuits, no classical control, and the level-1
two-qubit counts on a stored device snapshot (FakeMarrakesh, offline).  Plain asserts; run alone with
    <python> -I -B tests/test_circuits.py
or through tests/run_all.py."""
import dataclasses
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3models as M  # noqa: E402
import su3circuits as C  # noqa: E402
import su3manifest as MF  # noqa: E402

# Expected numbers of circuits (SPEC section 3):
#   Stage 0: all_zeros, walk_0..2, cal_fin0/1, (mcm_prep0, mcm_prep1, mcm_flip, spect) x 2, known_a/b = 16
#   Stage 1 per coupling: U 1, L 6, Ustep 4, Lstep 4, refU 4, refL 4, Kp 5, Km 5, Q 5, F 5, I 2 = 45;
#           x 2 = 90; twin Z3U 1 + Z3L 6 = 7; calibration 4  -> 101 ('look')
#           'recorded': the same 101 with L, Lstep, refL in recorded form, plus cal_rec0/1 -> 103
#           'all': 101 + 2 cal_rec + 2 x (Lrec 6 + Lsteprec 4 + refLrec 4) = 131
#   Stage 2 per coupling: M 1, T 4, Nstep 4, refN 4, Gz, Gx, F, I = 17; x 2 = 34; twin 6; calibration 4 -> 44
EXPECTED = {(0, 'look'): 16, (1, 'look'): 101, (1, 'recorded'): 103, (1, 'all'): 131, (2, 'look'): 44}


def test_counts():
    for (st, var), n in EXPECTED.items():
        assert len(C.build_stage(st, var)) == n, (st, var, len(C.build_stage(st, var)))
    assert len(C.all_circuits()) == 16 + 131 + 44
    arms = {}
    for s in C.build_stage(1, 'look'):
        arms[s.arm] = arms.get(s.arm, 0) + 1
    assert arms == {'cal_fin0': 1, 'cal_fin1': 1, 'cal_mid0': 1, 'cal_mid1': 1, 'U': 2, 'L': 12, 'Ustep': 8,
                    'Lstep': 8, 'refU': 8, 'refL': 8, 'Kp': 10, 'Km': 10, 'Q': 10, 'F': 10, 'I': 4,
                    'Z3U': 1, 'Z3L': 6}, arms
    arms = {}
    for s in C.build_stage(2):
        arms[s.arm] = arms.get(s.arm, 0) + 1
    assert arms == {'cal_fin0': 1, 'cal_fin1': 1, 'cal_mid0': 1, 'cal_mid1': 1, 'M': 2, 'T': 8, 'Nstepz': 4,
                    'Nstepx': 4, 'refNz': 4, 'refNx': 4, 'Gz': 2, 'Gx': 2, 'F': 2, 'I': 2, 'Z3Gz': 1,
                    'Z3Gx': 1, 'Z3T': 4}, arms
    rec = [s.arm for s in C.build_stage(1, 'recorded')]
    assert 'L' not in rec and 'Lstep' not in rec and 'refL' not in rec
    assert rec.count('Lrec') == 12 and rec.count('Lsteprec') == 8 and rec.count('refLrec') == 8
    # fixed order: two builds give the same id list
    assert [s.id for s in C.all_circuits()] == [s.id for s in C.all_circuits()]


def test_ids():
    allc = C.all_circuits()
    ids = [s.id for s in allc]
    assert len(set(ids)) == len(ids)
    for s in allc:
        assert MF.ID_REGEX.match(s.id), s.id
        assert s.circuit.name == s.id
        if s.g2 is not None:
            assert s.id == MF.make_id(s.stage, s.arm, s.g2, s.param)
            assert s.id.startswith('s%d_g%03d_%s' % (s.stage, round(100 * s.g2), s.arm))
    for x in ('s1_g100_L_t01250', 's1_g150_Lstep_n04', 's1_g100_Z3L_t07000', 's2_g200_T_t05000',
              's2_g150_T_t10300', 's2_g200_Z3T_t20000', 's2_g150_Nstepx_n08', 's1_cal_mid1', 's0_spect_1'):
        assert x in ids, x
    try:
        MF.ttag(0.12345)
        raise AssertionError('ttag accepted an unrepresentable time')
    except ValueError:
        pass


def test_no_classical_control_and_immutable():
    for s in C.all_circuits():
        assert not C.has_classical_control(s.circuit), s.id
        names = {i.operation.name for i in s.circuit.data}
        assert names <= {'barrier', 'measure', 'delay', 'unitary', 'cx', 'rz', 'ry', 'rx', 'h', 's', 'sdg', 'z',
                         'x'}, (s.id, names)
    s = C.build_stage(0)[0]
    try:
        s.id = 'x'
        raise AssertionError('Spec is mutable')
    except dataclasses.FrozenInstanceError:
        pass
    try:
        s.meta['x'] = 1
        raise AssertionError('meta is mutable')
    except TypeError:
        pass


def _measure_map(qc):
    out = {}
    for ins in qc.data:
        if ins.operation.name == 'measure':
            q = qc.find_bit(ins.qubits[0]).index
            reg, i = qc.find_bit(ins.clbits[0]).registers[0]
            out.setdefault((reg.name, i), []).append(q)
    return out


def test_registers():
    for s in C.all_circuits():
        names = [c.name for c in s.circuit.cregs]
        assert names == [n for n in ('mid', 'fin', 'rec') if n in names], (s.id, names)
        regs = s.registers
        assert regs['fin'] == 2
        mm = _measure_map(s.circuit)
        assert mm[('fin', 0)] == [0] and mm[('fin', 1)] == [1], s.id
        if 'rec' in regs:
            assert regs['rec'] == 1 and mm[('rec', 0)] == [2] and s.n_qubits == 3
        if s.stage == 0:
            assert s.n_qubits == 3 and 'rec' in regs
            if 'mid' in regs:
                assert regs['mid'] == 1 and mm[('mid', 0)] == [s.meta['qubit']]
        elif s.stage == 1:
            recorded = s.arm.endswith('rec') or s.arm.startswith('cal_rec')
            assert ('rec' in regs) == recorded, s.id
            assert s.n_qubits == (3 if recorded else 2)
            looked = s.arm in ('L', 'Lstep', 'refL', 'Z3L', 'cal_mid0', 'cal_mid1')
            assert ('mid' in regs) == looked, s.id
            if looked:
                assert regs['mid'] == 1 and mm[('mid', 0)] == [1]
        else:
            assert s.n_qubits == 2 and 'rec' not in regs
            looked = s.arm in ('M', 'T', 'Z3T', 'cal_mid0', 'cal_mid1')
            assert ('mid' in regs) == looked, s.id
            if looked:
                assert regs['mid'] == 2 and mm[('mid', 0)] == [0] and mm[('mid', 1)] == [1]


def _segments(qc):
    """Instruction names between barriers."""
    segs = [[]]
    for ins in qc.data:
        if ins.operation.name == 'barrier':
            segs.append([])
        else:
            segs[-1].append(ins.operation.name)
    return [x for x in segs if x]


def test_barriers():
    for s in C.all_circuits():
        segs = _segments(s.circuit)
        for seg in segs:
            # PREP never shares a segment with a WAIT; a look is alone in its segment
            assert not ('cx' in seg and 'unitary' in seg), (s.id, seg)
            assert seg.count('unitary') <= 1
            if 'measure' in seg:
                assert set(seg) <= {'measure', 'h'}, (s.id, seg)
            cap = 22 if s.stage == 1 else 14
            assert seg.count('cx') <= cap
        base = s.arm[2:] if s.arm.startswith('Z3') else s.arm
        if base in ('Ustep', 'Lstep', 'refU', 'refL', 'Lsteprec', 'refLrec', 'Nstepz', 'Nstepx', 'refNz', 'refNx'):
            step_segs = [x for x in segs if x.count('cx') == (22 if s.stage == 1 else 14)]
            assert len(step_segs) == s.param, (s.id, len(step_segs))
        if s.stage in (1, 2) and not s.meta.get('calibration') and base != 'Q':
            assert segs[0].count('cx') == 1 and 'measure' not in segs[0], (s.id, segs[0])   # PREP, then a barrier


def test_prep_and_steps_exact():
    for g2 in M.STAGE1_COUPLINGS:
        assert C.verify_prep(M.ground_state(M.h1(g2))) < 1e-12
        for inv in (False, True):
            dev, leak = C.verify_step(M.h1(g2), M.STAGE1_DT, (), inv)
            assert dev < 1e-12 and leak == 0.0
    assert C.verify_prep(M.ground_state(M.h1(1.0, True), M.STAGE1_TWIN_SUPPORT)) < 1e-12
    for g2 in M.STAGE2_COUPLINGS:
        for tw in (False, True):
            assert C.verify_prep(M.ground_state(M.h2(g2, tw), M.STAGE2_SUPPORT)) < 1e-12
        for inv in (False, True):
            dev, leak = C.verify_step(M.h2(g2), M.STAGE2_DT, M.STAGE2_UNUSED, inv)
            assert dev < 1e-12 and leak < 1e-12, (dev, leak)
    # the whole STEPS block of a circuit equals step_unitary^n on the used code words
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Operator
    for stage, H, dt, un, n in ((1, M.h1(1.0), 0.2, (), 4), (2, M.h2(1.5), 0.5, (2,), 4)):
        qc = QuantumCircuit(2)
        C._steps(qc, H, dt, n, un)
        U = Operator(qc).data
        ref = np.linalg.matrix_power(M.step_unitary(H, dt, un), n)
        used = [k for k in range(4) if k not in un]
        assert np.max(np.abs(U[np.ix_(used, used)] - ref[np.ix_(used, used)])) < 1e-12
    # WAIT is the exact exponential
    from scipy.linalg import expm
    for t in (0.5, 7.0):
        g = C.wait_gate(M.h1(1.0), t)
        assert np.max(np.abs(Operator(g).data - expm(-1j * M.h1(1.0) * t))) < 1e-12


def test_logical_two_qubit_counts():
    for s in C.all_circuits():
        n2, nu = C.two_qubit_counts(s.circuit)
        base = s.arm[2:] if s.arm.startswith('Z3') else s.arm
        extra = 1 if s.arm.endswith('rec') and not s.arm.startswith('cal') else 0
        if base in ('Ustep', 'Lstep', 'refU', 'refL', 'Lsteprec', 'refLrec'):
            assert (n2, nu) == (1 + 22 * s.param + extra, 0), (s.id, n2)
        elif base in ('Nstepz', 'Nstepx', 'refNz', 'refNx'):
            assert (n2, nu) == (1 + 14 * s.param, 0), (s.id, n2)       # 14 per step (SPEC amendment 1)
        elif base in ('L', 'Lrec', 'Kp', 'Km', 'F', 'I', 'T') and s.stage in (1, 2) and s.param is not None:
            assert (n2, nu) == (1 + extra, 1), (s.id, n2, nu)
        elif base == 'Q':
            assert (n2, nu) == (0, 1)
        elif s.stage == 0:
            assert nu == 0 and n2 == (1 if s.arm.startswith('known') else 0)
        elif s.meta.get('calibration'):
            assert (n2, nu) == (0, 0)
        else:
            assert (n2, nu) == (1, 0), (s.id, n2, nu)


def test_delay():
    for s in C.all_circuits():
        d = [i for i in s.circuit.data if i.operation.name == 'delay']
        base = s.arm
        if base == 'I':
            assert len(d) == 2 and all(x.operation.unit == 'ns' and float(x.operation.duration) == 2584 for x in d)
            assert sorted(s.circuit.find_bit(x.qubits[0]).index for x in d) == [0, 1]   # one delay on each
            assert s.meta['delay_ns'] == 2584
        else:
            assert not d
    alt = [s for s in C.build_stage(1, 'look', delay_ns=2280) if s.arm == 'I']
    assert alt and all(float([i for i in s.circuit.data if i.operation.name == 'delay'][0].operation.duration) == 2280
                       for s in alt)


def test_scored_flags():
    for variant in ('look', 'recorded'):
        names = []
        for s in C.build_stage(1, variant):
            names += ['%s:%s' % (s.id, q) for q in s.quantities]
        assert sorted(names) == sorted(MF.scored_names(1, variant))
        assert len(names) == 32
    names = []
    for s in C.build_stage(2):
        names += ['%s:%s' % (s.id, q) for q in s.quantities]
    assert sorted(names) == sorted(MF.scored_names(2)) and len(names) == 16
    for s in C.all_circuits():
        if s.meta.get('twin') or s.meta.get('calibration') or s.stage == 0:
            assert not s.scored


def test_hash_deterministic():
    a = [C.circuit_hash(s.circuit) for s in C.build_stage(2)]
    b = [C.circuit_hash(s.circuit) for s in C.build_stage(2)]
    assert a == b and len(set(a)) == len(a)


def test_level1_counts_on_snapshot():
    """Level-1 transpilation on the stored FakeMarrakesh snapshot (offline) gives the logical counts:
    22 two-qubit gates per Stage 1 step, 14 per Stage 2 step, 1 for PREP, 3 per SU(3) WAIT."""
    from qiskit import transpile
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    be = FakeMarrakesh()
    line = [109, 108, 107]          # q0 -> z, q1 -> y (middle), q2 -> x
    assert be.coupling_map.graph.has_edge(108, 109) or be.coupling_map.graph.has_edge(109, 108)
    for s in C.all_circuits():
        tq = transpile(s.circuit, be, initial_layout=line[:s.n_qubits], optimization_level=1, seed_transpiler=11)
        ncz = tq.count_ops().get('cz', 0)
        n2, nu = C.two_qubit_counts(s.circuit)
        if s.meta.get('twin') and nu:
            assert ncz <= n2 + 3 * nu, (s.id, ncz)
        else:
            assert ncz == n2 + 3 * nu, (s.id, ncz, n2, nu)


TESTS = [test_counts, test_ids, test_no_classical_control_and_immutable, test_registers, test_barriers,
         test_prep_and_steps_exact, test_logical_two_qubit_counts, test_delay, test_scored_flags,
         test_hash_deterministic, test_level1_counts_on_snapshot]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_circuits: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
