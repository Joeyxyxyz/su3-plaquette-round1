"""test_isa.py -- su3isa on one stored snapshot (FakeMarrakesh, offline, sockets blocked): the line
ranking against SPEC section 6, the pinned two-qubit costs and the structural rules for every circuit,
exact equivalence of transpiled and logical circuits, the OpenQASM 3 round trip, the idle delay, that
the cost and structure checks catch a merged or altered circuit, and a small export.  Plain asserts;
run alone with
    <python> -I -B tests/test_isa.py
or through tests/run_all.py.  The full version (three snapshots, both lines, three seeds) is
    <python> -I -B code/su3isa.py costs   and   <python> -I -B code/su3isa.py verify"""
import json
import os
import socket
import sys
import tempfile


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


# nothing here may contact any network service: every connect is refused
socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3circuits as C  # noqa: E402
import su3predict as P  # noqa: E402
import su3isa as I  # noqa: E402

from qiskit import transpile, qasm3  # noqa: E402
from qiskit_ibm_runtime.fake_provider import FakeMarrakesh  # noqa: E402

BE = FakeMarrakesh()
RK = I.rank_lines(BE)
LINE_A, LINE_B = RK['lines']
DELAY = I.idle_delay_ns(BE, RK['lines'])
SPECS = C.all_circuits(DELAY)
_TQ = {}


def _tq(s, line=None):
    line = LINE_A if line is None else line
    key = (s.id, tuple(line))
    if key not in _TQ:
        _TQ[key] = I.transpile_spec(s, BE, line)          # runs check_isa and assert_cost
    return _TQ[key]


def test_rank_lines():
    edges = {(min(a, b), max(a, b)) for a, b in BE.coupling_map.get_edges()}
    deg = {}
    for a, b in edges:
        deg[a] = deg.get(a, 0) + 1
        deg[b] = deg.get(b, 0) + 1
    assert RK['n_paths'] == sum(d * (d - 1) // 2 for d in deg.values()) == len(RK['table'])
    seen = set()
    prev = (False, -1.0)
    for r in RK['table']:
        x, y, z = r['line']
        assert (min(x, y), max(x, y)) in edges and (min(y, z), max(y, z)) in edges
        key = (y, min(x, z), max(x, z))
        assert key not in seen
        seen.add(key)
        cxy = I.coupler_error(BE, x, y)
        cyz = I.coupler_error(BE, y, z)
        ro = [BE.target['measure'][(q,)].error for q in (x, y, z)]
        score = (cxy + cyz) / 2 + 0.5 * sum(ro) / 3
        assert abs(score - r['score']) < 1e-15
        excl = max(ro) >= 0.05 or max(cxy, cyz) >= 0.02
        assert excl == r['excluded'], r
        assert (r['excluded'], r['score']) >= prev
        prev = (r['excluded'], r['score'])
        # orientation: z has the better coupler to y (ties: readout, index)
        assert (cyz, BE.target['measure'][(z,)].error, z) <= (cxy, BE.target['measure'][(x,)].error, x)
    best, second = RK['best'], RK['second']
    assert best['rank'] == 1 and not best['excluded'] and not second['excluded']
    assert not set(best['line']) & set(second['line'])
    for r in RK['table'][1:second['rank'] - 1]:
        assert set(r['line']) & set(best['line'])          # every better path shares a qubit with A
    assert not RK['warnings'], RK['warnings']
    assert list(LINE_A) == [12, 13, 14] and list(LINE_B) == [112, 111, 98], RK['lines']


def _synthetic_backend():
    """A small offline BackendV2 with asymmetric, single-direction and missing calibration numbers."""
    from qiskit.circuit.library import CZGate, Measure  # noqa: PLC0415
    from qiskit.providers import BackendV2, Options  # noqa: PLC0415
    from qiskit.transpiler import Target, InstructionProperties  # noqa: PLC0415
    cz = {(1, 2): 0.001, (2, 1): 0.004,          # listed in two directions: the larger (0.004) counts
          (2, 3): 0.003,                         # one direction only
          (2, 4): None,                          # missing error
          (0, 1): 0.002, (1, 0): 0.002,
          (3, 5): 0.002, (3, 6): 0.002, (3, 7): 0.002,
          (0, 8): 0.001}
    ro = {0: 0.01, 1: 0.01, 2: 0.01, 3: 0.02, 4: 0.01, 5: 0.03, 6: 0.01, 7: 0.01, 8: None}
    t = Target(num_qubits=9, dt=4e-9)
    t.add_instruction(CZGate(), {k: InstructionProperties(error=v, duration=6.8e-8) for k, v in cz.items()})
    t.add_instruction(Measure(), {(q,): InstructionProperties(error=v, duration=2.584e-6) for q, v in ro.items()})

    class _B(BackendV2):
        def __init__(self):
            super().__init__(name='synthetic_amendment4')

        @property
        def target(self):
            return t

        @property
        def max_circuits(self):
            return None

        @classmethod
        def _default_options(cls):
            return Options()

        def run(self, *a, **k):
            raise RuntimeError('offline test backend')
    return _B()


def test_amendment4_orientation_directions_missing():
    """SPEC amendment 4 on a constructed backend: z is the end whose coupler to y has the lower error, then
    the lower readout error, then the lower index; a coupler listed in two directions counts with the
    larger error; a missing number counts as infinite (the path goes last)."""
    be = _synthetic_backend()
    assert I.coupler_error(be, 1, 2) == I.coupler_error(be, 2, 1) == 0.004
    assert I.coupler_error(be, 2, 3) == I.coupler_error(be, 3, 2) == 0.003
    assert I.coupler_error(be, 2, 4) is None and I.readout_error(be, 8) is None
    rk = I.rank_lines(be)
    rows = {(r['line'][1], frozenset((r['line'][0], r['line'][2]))): r for r in rk['table']}
    # 1 - 2 - 3: by the larger direction 1-2 is 0.004 > 0.003, so z = 3 (with the smaller, z would be 1)
    assert rows[(2, frozenset((1, 3)))]['line'] == [1, 2, 3]
    assert abs(rows[(2, frozenset((1, 3)))]['mean_2q'] - 0.0035) < 1e-15
    # 0 - 1 - 2: coupler 0-1 0.002 < 1-2 0.004, so z = 0
    assert rows[(1, frozenset((0, 2)))]['line'] == [2, 1, 0]
    # 5 - 3 - 6: equal couplers, readout 0.03 vs 0.01: z = 6;  6 - 3 - 7: all equal: z = 6 (lower index)
    assert rows[(3, frozenset((5, 6)))]['line'] == [5, 3, 6]
    assert rows[(3, frozenset((6, 7)))]['line'] == [7, 3, 6]
    # a missing coupler error (2-4) or readout error (8) counts as infinite: excluded, ranked last
    miss = [r for r in rk['table'] if 4 in r['line'] or 8 in r['line']]
    assert miss and all(r['excluded'] and r['score'] == float('inf') for r in miss)
    assert all('missing calibration number' in r['reasons'] for r in miss)
    n_ok = sum(1 for r in rk['table'] if not r['excluded'])
    assert all(r['excluded'] for r in rk['table'][n_ok:]) and not any(r['excluded'] for r in rk['table'][:n_ok])
    # an end with a missing coupler error is never z when the other end has a number
    r = rows[(2, frozenset((3, 4)))]
    assert r['line'] == [4, 2, 3]
    assert not set(rk['lines'][0]) & set(rk['lines'][1])


def test_pinned_table():
    tab = I.pinned_table(SPECS)
    assert len(tab) == 191
    assert tab['s1_g100_L_t01250'] == (4, 4) and tab['s1_g150_Q_t03000'] == (3, 3)
    assert tab['s1_g100_Z3L_t07000'] == (3, 3) and tab['s1_g100_Lrec_t00500'] == (5, 5)
    for n in (2, 4, 8, 12):
        assert tab['s1_g100_Ustep_n%02d' % n] == (1 + 22 * n,) * 2
        assert tab['s1_g150_refLrec_n%02d' % n] == (2 + 22 * n,) * 2
    for n in (4, 8):
        assert tab['s2_g200_Nstepx_n%02d' % n] == (1 + 14 * n,) * 2       # 57, 113 (SPEC amendment 1)
        assert tab['s2_g150_refNz_n%02d' % n] == (1 + 14 * n,) * 2
    assert tab['s2_g200_Nstepz_n04'] == (57, 57) and tab['s2_g150_refNx_n08'] == (113, 113)
    assert I.PINNED_PER_STEP == {1: 22, 2: 14}
    assert tab['s2_g200_T_t05000'] == (4, 4) and tab['s2_g150_M'] == (1, 1)
    assert tab['s0_known_a'] == (1, 1) and tab['s0_spect_0'] == (0, 0) and tab['s1_cal_mid1'] == (0, 0)
    # each logical step block costs the pinned amount at the logical level too
    for s in SPECS:
        n2, nu = C.two_qubit_counts(s.circuit)
        assert tab[s.id][0] == n2 + nu * I.PINNED_WAIT.get(s.arm, I.PINNED_WAIT_DEFAULT), s.id


def test_every_circuit_transpiles_to_its_pin():
    """All 191 circuits on line A (structure + cost); on line B the three-qubit circuits."""
    for s in SPECS:
        tq = _tq(s)
        assert I.isa_cost(tq) == I.pinned_cost(s)
        used = {tq.find_bit(q).index for ins in tq.data for q in ins.qubits}
        assert used <= set(LINE_A), (s.id, used)
        names = set(tq.count_ops())
        assert names <= {'rz', 'sx', 'x', 'cz', 'measure', 'barrier', 'delay'}, (s.id, names)
    for s in SPECS:
        if s.n_qubits == 3:
            _tq(s, LINE_B)


def test_equivalence_and_qasm_roundtrip():
    """Exact outcome distributions of the transpiled circuits equal the logical prediction to 1e-7
    (in fact ~1e-13); OpenQASM 3 text loads back instruction for instruction.  Every circuit except the
    8- and 12-step arms (of which one each is kept) on line A; the three-qubit circuits on line B."""
    worst = worst_rt = 0.0
    n = 0
    keep_deep = {'s1_g100_Lstep_n12', 's2_g150_Nstepx_n08'}
    for s in SPECS:
        deep = s.param in (8, 12) and s.id.split('_')[2] in I.PINNED_STEP_OFFSET.get(s.stage, {})
        if deep and s.id not in keep_deep:
            continue
        ref = P.simulate(s.circuit)
        lines = [LINE_A, LINE_B] if s.n_qubits == 3 else [LINE_A]
        for line in lines:
            tq = _tq(s, line)
            e = I.equivalence_error(s, tq, line, ref)
            assert e < I.EQUIV_TOL, (s.id, line, e)
            worst = max(worst, e)
            worst_rt = max(worst_rt, I.qasm_roundtrip_error(s, tq, line))
            n += 1
    assert n > 150 and worst < 1e-11 and worst_rt <= I.QASM_PARAM_TOL, (n, worst, worst_rt)


def test_idle_delay():
    assert DELAY == 2584
    s = [s for s in SPECS if s.id == 's1_g100_I_t01000'][0]
    d = [ins.operation for ins in _tq(s).data if ins.operation.name == 'delay']
    assert len(d) == 2 and all(op.unit == 'dt' and int(op.duration) == 646 for op in d)
    dur = I.durations(BE, RK['lines'])
    assert dur['dt_ns'] == 4.0 and dur['measure_ns_range'] == [2584.0, 2584.0]
    assert dur['two_qubit_ns_range'] == [68.0, 80.0]


def test_checks_catch_changes():
    s = [s for s in SPECS if s.id == 's1_g100_Ustep_n02'][0]
    # level 3 consolidates each step into one two-qubit block: the cost pin and the segment rule fire
    t3 = transpile(s.circuit, backend=BE, initial_layout=I.layout_of(s, LINE_A), optimization_level=3,
                   seed_transpiler=I.SEED)
    for fn in (lambda: I.assert_cost(s, t3), lambda: I.check_isa(s, t3, BE, LINE_A)):
        try:
            fn()
            raise RuntimeError('a merged circuit was accepted')
        except (I.CostError, I.ISAError):
            pass
    # drop one CZ: the cost pin fires and the exact simulation differs
    tq = _tq(s).copy()
    k = next(i for i, ins in enumerate(tq.data) if ins.operation.name == 'cz')
    del tq.data[k]
    try:
        I.assert_cost(s, tq)
        raise RuntimeError('an altered circuit was accepted')
    except I.CostError:
        pass
    assert I.equivalence_error(s, tq, LINE_A) > 1e-3
    # a wrong line is refused
    try:
        I.check_line(BE, (12, 14, 13))
        raise RuntimeError('an uncoupled line was accepted')
    except I.ISAError:
        pass


def test_export_stage0():
    with tempfile.TemporaryDirectory() as d:
        path, h = I.export_stage(0, BE, RK['lines'], d)
        assert h == I.MF.sha256_file(path)
        with open(os.path.join(d, 'index_stage0.sha256')) as f:
            assert f.read().split()[0] == h
        with open(path) as f:
            idx = json.load(f)
        assert idx['n_circuits'] == 16 and idx['n_files'] == 32 and len(idx['circuits']) == 32
        assert idx['verified']['done'] and idx['verified']['worst_equivalence'] < 1e-11
        for e in idx['circuits']:
            with open(os.path.join(d, e['file'])) as f:
                text = f.read()
            assert I._sha(text) == e['sha256']
            assert e['two_qubit_gates'] == (1 if e['id'] in ('s0_known_a', 's0_known_b') else 0)
            assert sorted(e['physical_qubits'].values()) == sorted(idx['lines'][e['layout']])
            qasm3.loads(text)
        # deterministic: a second export gives the same index bytes
        with tempfile.TemporaryDirectory() as d2:
            _, h2 = I.export_stage(0, BE, RK['lines'], d2)
        assert h2 == h


def test_round2_candidates():
    """Round 2 (R3, BC2): rank_lines keeps best, second and lines (two lines, round 1's) and adds 'candidates', the
    greedy pairwise-disjoint rows in rank order: each is the first row of the ranking sharing no qubit with the rows
    taken before it; the first two are best and second; as many as asked, fewer when no more exist."""
    assert I.LAYOUT_LABELS == ('A', 'B', 'C', 'D', 'E', 'F') and I.N_CANDIDATES == 6
    assert len(RK['lines']) == 2 and RK['lines'] == [tuple(RK['best']['line']), tuple(RK['second']['line'])]
    cands = RK['candidates']
    assert [r['rank'] for r in cands] == [1, 2, 4, 5, 7, 14], [r['rank'] for r in cands]
    assert [r['line'] for r in cands] == [[12, 13, 14], [112, 111, 98], [34, 35, 19], [7, 6, 5], [45, 46, 47],
                                          [0, 1, 2]]
    assert cands[0] is RK['best'] and cands[1] is RK['second'] and not any(r['excluded'] for r in cands)
    taken = set()
    for r in cands:                         # greedy: no earlier row of the ranking was free of every line taken
        for earlier in RK['table'][:r['rank'] - 1]:
            assert earlier in cands or set(earlier['line']) & taken, (r['rank'], earlier['rank'])
        assert not set(r['line']) & taken
        taken |= set(r['line'])
    # as many as asked; the default is six; on a small backend fewer, the ones put last included with their flag
    assert [r['rank'] for r in I.rank_lines(BE, 3)['candidates']] == [1, 2, 4]
    small = I.rank_lines(_synthetic_backend(), 6)['candidates']
    assert 1 <= len(small) < 6 and len({q for r in small for q in r['line']}) == 3 * len(small)
    assert [r['rank'] for r in small] == sorted(r['rank'] for r in small)


def test_round2_export_six_lines():
    """Round 2 (R4, BC6): export_stage takes from two to six pairwise disjoint lines and labels them A to F in the
    order given; the files of A and B are byte-identical to a two-line export when the idle delay is equal; seven
    lines, one line, or two lines sharing a qubit are refused."""
    six = [r['line'] for r in RK['candidates']]
    assert I.idle_delay_ns(BE, six) == DELAY
    with tempfile.TemporaryDirectory() as d6, tempfile.TemporaryDirectory() as d2:
        p6, _h6 = I.export_stage(0, BE, six, d6)
        I.export_stage(0, BE, RK['lines'], d2)
        idx = json.load(open(p6))
        assert idx['lines'] == {lab: list(ln) for lab, ln in zip('ABCDEF', six)}
        assert idx['n_circuits'] == 16 and idx['n_files'] == 96 == len(idx['circuits'])
        for e in idx['circuits']:
            assert e['line'] == idx['lines'][e['layout']] and e['file'].endswith('__%s.qasm' % e['layout'])
            if e['layout'] in 'AB':
                with open(os.path.join(d6, e['file']), 'rb') as f6, open(os.path.join(d2, e['file']), 'rb') as f2:
                    assert f6.read() == f2.read(), e['file']
    for bad in (six + [[3, 4, 5]], six[:1], [six[0], [14, 15, 16]]):
        try:
            with tempfile.TemporaryDirectory() as d:
                I.export_stage(0, BE, bad, d)
            raise AssertionError('export_stage took %s' % (bad,))
        except I.ISAError as e:
            assert 'pairwise disjoint' in str(e) or 'coupled line' in str(e), e


TESTS = [test_rank_lines, test_amendment4_orientation_directions_missing, test_pinned_table, test_every_circuit_transpiles_to_its_pin,
         test_equivalence_and_qasm_roundtrip, test_idle_delay, test_checks_catch_changes, test_export_stage0,
         test_round2_candidates, test_round2_export_six_lines]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_isa: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
