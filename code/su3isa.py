"""su3isa.py -- line ranking, transpilation, pinned two-qubit costs, exact equivalence checks and
OpenQASM 3 export for the SU(3) one-plaquette device test (round 1's code; round 2 adds the candidate lines)
(SPEC.md sections 2, 3 and 6).
Every arm is a device test.  Offline: nothing here contacts IBM or any network service; every function
takes a BackendV2 object (a stored fake snapshot now, a real backend object later) and reads only its
own target (coupling map, calibration errors, durations).

Line ranking (rank_lines, SPEC section 6)
    Every path x - y - z of the coupling map (y the middle qubit; a path and its reverse are one path).
    score = mean two-qubit error of the couplers x-y and y-z + 0.5 * mean readout error of x, y, z,
    from target[<two-qubit gate>][(a, b)].error (the larger of the two directions if both are listed)
    and target['measure'][(q,)].error.  A path with a qubit at readout error >= 0.05, a coupler at
    error >= 0.02, or any missing number is put last ("excluded"; excluded paths are ordered among
    themselves by score, missing numbers counting as +inf).  Ties: by the sorted qubit indices.
    Chosen: the first path of the ranking (A) and the first path after it sharing no qubit with it (B).
    Round 2 (candidates): carried on greedily, the best path, then the best path sharing no qubit with any
    path already taken, until N_CANDIDATES (six) are taken, labelled A, B, C, D, E, F in that order
    (rank_lines(...)['candidates']; 'best', 'second' and 'lines' stay round 1's two, which the stored studies
    read).  A candidate the ranking puts last is still returned, with its 'excluded' flag; the runner refuses it.
    Orientation (which end is z, i.e. carries q0): SPEC section 2 puts q1 on y, q0 on z and the spare
    on x but does not say which end is z.  Rule used here, fixed: z is the end whose coupler to y has
    the lower two-qubit error (every two-qubit gate of every model circuit acts on y-z; the y-x coupler
    carries only the recorded CNOT), then the lower readout error, then the lower qubit index.

Transpilation (transpile_spec)
    initial_layout = [z, y, x][:n_qubits] (q0 -> z, q1 -> y, spare q2 -> x), basis and coupling from the
    backend target, optimization_level 1, fixed seed (SEED).  Level 1 is used for every circuit: the
    core's barriers (after PREP, around every LOOK and recorded CNOT, after every step, around the delay,
    before READ) keep PREP, LOOK, WAIT and every step as separate blocks; level 1 has no two-qubit
    block consolidation, so a step is translated gate by gate (CX -> CZ + single-qubit gates) and its
    two-qubit count equals the logical count.  check_isa then asserts: no if / control flow / reset;
    only target operations; only the layout's physical qubits; no routing (trivial final layout);
    barriers, measurements and delays preserved in number; every delay a whole number of dt equal to
    the logical length; and segment by segment (between barriers) the same two-qubit count as the
    logical circuit wherever the segment holds no compiled WAIT (so no two steps merged and no step was
    simplified).

Pinned costs (PINNED_*, pinned_cost, assert_cost)
    Established by transpiling all 191 circuits on FakeMarrakesh, FakeKingston and FakeAachen, two
    lines each, seeds 1, 11 and 12345 (3,438 transpilations, every count identical) and then fixed
    here; the Stage 2 step cost was re-measured after SPEC amendment 1 (14 per step, was 18).
    Two-qubit depth equals the count for every circuit (all two-qubit gates share the qubit y).

Equivalence (equivalence_error, qasm_roundtrip_error)
    The transpiled circuit is restricted to its physical qubits (z -> 0, y -> 1, x -> 2) and simulated
    exactly with su3predict.simulate (projective branching, no sampling); every outcome's probability
    is compared with the exact logical prediction.  The OpenQASM 3 text is loaded back
    (qiskit.qasm3.loads) and compared instruction by instruction with the transpiled circuit.

Idle delay (idle_delay_ns)
    The I arms hold a delay of "one measurement length" on q0 and q1.  Per backend it is set to the
    longest duration of target['measure'] on the model qubits (y, z) of the chosen lines, rounded up
    to a whole number of dt (and of the target's granularity), in ns.  The stored snapshots give
    2584 ns (646 dt) on FakeMarrakesh and FakeAachen and 2280 ns (570 dt) on FakeKingston.

Command line (offline; fake snapshots only):
    <python> -I -B code/su3isa.py lines  [--fake FakeMarrakesh ...]
    <python> -I -B code/su3isa.py costs  [--fake ...] [--seeds 1,11,12345]   re-derive and compare the pins
    <python> -I -B code/su3isa.py verify [--fake ...]                        full equivalence check
    <python> -I -B code/su3isa.py export [--fake ...] [--out isa]            write isa/<snapshot name>/
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, transpile, qasm3

import su3circuits as C
import su3predict as P
import su3manifest as MF

SEED = 2026
OPT_LEVEL = 1
READOUT_LIMIT = 0.05
COUPLER_LIMIT = 0.02
READOUT_WEIGHT = 0.5
EQUIV_TOL = 1e-7
QASM_PARAM_TOL = 1e-12
TWO_QUBIT_GATES = ('cz', 'ecr', 'cx')      # the first one present in the target is used
SNAPSHOTS = ('FakeMarrakesh', 'FakeKingston', 'FakeAachen')
# round 2: the labels of the candidate lines in rank order (the first two are round 1's A and B; every zip over two
# lines, as in the stored studies, is unchanged) and how many candidates the ranking carries on to
LAYOUT_LABELS = ('A', 'B', 'C', 'D', 'E', 'F')
N_CANDIDATES = len(LAYOUT_LABELS)
FRAMING = 'device test: transpiled (ISA) circuits of the logical circuits as built; nothing submitted'

_NON_GATES = ('barrier', 'measure', 'delay')
_FORBIDDEN = ('if_else', 'while_loop', 'for_loop', 'switch_case', 'box', 'reset')


class CostError(AssertionError):
    """A transpiled circuit's two-qubit count or depth differs from its pinned value."""


class ISAError(AssertionError):
    """A transpiled circuit breaks a structural rule (qubits, control flow, barriers, delays, ...)."""


# ----------------------------------------------------------------------------------------------
# pinned costs (fixed; see the module docstring for how they were established)
# ----------------------------------------------------------------------------------------------
# (two-qubit gate count, two-qubit depth) after transpilation, per arm, for arms with a fixed cost
PINNED_FIXED = {
    0: {'known_a': (1, 1), 'known_b': (1, 1)},          # every other Stage 0 circuit: (0, 0)
    1: {'U': (1, 1), 'Z3U': (1, 1),                     # PREP only
        'L': (4, 4), 'Kp': (4, 4), 'Km': (4, 4), 'F': (4, 4), 'I': (4, 4),   # PREP 1 + WAIT 3
        'Q': (3, 3),                                    # WAIT only
        'Z3L': (3, 3),                                  # PREP 1 + twin WAIT 2
        'Lrec': (5, 5)},                                # PREP 1 + recorded CNOT 1 + WAIT 3
    2: {'M': (1, 1), 'Gz': (1, 1), 'Gx': (1, 1), 'F': (1, 1), 'I': (1, 1),
        'Z3Gz': (1, 1), 'Z3Gx': (1, 1),
        'T': (4, 4), 'Z3T': (4, 4)},                    # PREP 1 + WAIT 3
}
# step arms: cost = offset + per_step * n   (n = number of steps, forward + inverse)
# Stage 2: 14 per step since SPEC amendment 1 (the unused code word takes J's diagonal energy, so the
# diagonal factors are one rz on q1 and the ZZ pair of CX at each end of a step is gone; it was 18 before).
# Measured on FakeMarrakesh, FakeKingston and FakeAachen, both ranked lines, seeds 1, 7, 11, 2026, 12345:
# 57 at n = 4 and 113 at n = 8 for Nstepz, Nstepx, refNz, refNx, every time.
PINNED_PER_STEP = {1: 22, 2: 14}
PINNED_STEP_OFFSET = {
    1: {'Ustep': 1, 'Lstep': 1, 'refU': 1, 'refL': 1, 'Lsteprec': 2, 'refLrec': 2},
    2: {'Nstepz': 1, 'Nstepx': 1, 'refNz': 1, 'refNx': 1},
}
# the WAIT block's pinned cost (used by the segment check): SU(3) waits 3, Stage 1 Z3 twin wait 2
PINNED_WAIT = {'Z3L': 2}
PINNED_WAIT_DEFAULT = 3


def pinned_cost(spec):
    """(two-qubit gate count, two-qubit depth) pinned for this circuit after transpilation."""
    st, arm = spec.stage, spec.arm
    if spec.meta.get('calibration'):
        return (0, 0)
    if st == 0:
        return PINNED_FIXED[0].get(arm, (0, 0))
    if arm in PINNED_STEP_OFFSET[st]:
        n = int(spec.param)
        c = PINNED_STEP_OFFSET[st][arm] + PINNED_PER_STEP[st] * n
        return (c, c)
    if arm in PINNED_FIXED[st]:
        return PINNED_FIXED[st][arm]
    raise KeyError('no pinned cost for %s' % spec.id)


def pinned_table(specs=None):
    """{id: (count, depth)} for every circuit (default: all 191)."""
    specs = C.all_circuits() if specs is None else specs
    return {s.id: pinned_cost(s) for s in specs}


def _is2q(ins):
    return ins.operation.name not in _NON_GATES and len(ins.qubits) == 2


def isa_cost(qc):
    """(two-qubit gate count, two-qubit depth) of a (transpiled) circuit; barriers are not gates."""
    n = sum(1 for ins in qc.data if _is2q(ins))
    d = qc.depth(lambda ins: _is2q(ins)) if n else 0
    return n, d


def assert_cost(spec, isa_circuit):
    """Raise CostError unless the transpiled circuit has exactly the pinned two-qubit count and depth."""
    got = isa_cost(isa_circuit)
    want = pinned_cost(spec)
    if got != want:
        raise CostError('%s: transpiled to two-qubit count/depth %s, pinned %s' % (spec.id, got, want))
    return got


# ----------------------------------------------------------------------------------------------
# backend facts
# ----------------------------------------------------------------------------------------------
def two_qubit_gate_name(backend):
    names = backend.target.operation_names
    for g in TWO_QUBIT_GATES:
        if g in names:
            return g
    raise ISAError('%s: no two-qubit gate among %s' % (backend.name, TWO_QUBIT_GATES))


def _edges(backend):
    return {(min(a, b), max(a, b)) for a, b in backend.coupling_map.get_edges()}


def _props(backend, op, qargs):
    try:
        return backend.target[op][qargs]
    except KeyError:
        return None


def _finite_or_none(v):
    """A calibration number as a float, or None when it is missing or not finite (NaN or an infinity counts as a
    missing number: judgement B3 of attack round 1)."""
    if v is None:
        return None
    v = float(v)
    return v if math.isfinite(v) else None


def coupler_error(backend, a, b, gate=None):
    """Two-qubit gate error of the coupler a-b (the larger of the listed directions); None if missing.  A listed
    direction whose error is not finite (NaN, an infinity) makes the whole coupler's number missing."""
    gate = gate or two_qubit_gate_name(backend)
    vals = []
    for key in ((a, b), (b, a)):
        p = _props(backend, gate, key)
        if p is not None and p.error is not None:
            v = _finite_or_none(p.error)
            if v is None:
                return None
            vals.append(v)
    return max(vals) if vals else None


def coupler_duration_ns(backend, a, b, gate=None):
    gate = gate or two_qubit_gate_name(backend)
    vals = []
    for key in ((a, b), (b, a)):
        p = _props(backend, gate, key)
        if p is not None and p.duration is not None:
            vals.append(float(p.duration) * 1e9)
    return max(vals) if vals else None


def readout_error(backend, q):
    """The readout error of qubit q; None if missing or not finite (NaN, an infinity)."""
    p = _props(backend, 'measure', (q,))
    return _finite_or_none(p.error) if p is not None else None


def measure_duration_ns(backend, q):
    p = _props(backend, 'measure', (q,))
    return float(p.duration) * 1e9 if p is not None and p.duration is not None else None


def check_line(backend, line):
    """line = (x, y, z): three distinct qubits with x-y and y-z coupled."""
    x, y, z = (int(v) for v in line)
    e = _edges(backend)
    if len({x, y, z}) != 3 or (min(x, y), max(x, y)) not in e or (min(y, z), max(y, z)) not in e:
        raise ISAError('%s: %s is not a coupled line x - y - z' % (backend.name, list(line)))
    return (x, y, z)


# ----------------------------------------------------------------------------------------------
# line ranking (SPEC section 6)
# ----------------------------------------------------------------------------------------------
def _orient(backend, a, y, b, gate):
    """Return (x, y, z): z is the end with the better coupler to y (then readout error, then index)."""
    def key(end):
        ce = coupler_error(backend, end, y, gate)
        ro = readout_error(backend, end)
        return (math.inf if ce is None else ce, math.inf if ro is None else ro, end)
    z, x = sorted((a, b), key=key)
    return (x, y, z)


def rank_lines(backend, n_candidates=N_CANDIDATES):
    """Rank every path x - y - z of the backend's coupling map by SPEC section 6 from the backend's
    own calibration data.  Returns a dict: backend, two_qubit_gate, rule, n_paths, n_excluded, table
    (list of rows in rank order; each row: rank, line [x, y, z], couplers {'x-y', 'y-z'}, readout
    {x, y, z}, mean_2q, mean_readout, score, excluded, reasons), best (row), second (row: first path
    after best sharing no qubit with it, or None), lines [best line, second line] (always two entries,
    round 1's), candidates (round 2: the greedy pairwise-disjoint rows in rank order, at most n_candidates
    of them: the best row, then the best row sharing no qubit with any row already taken, and so on; the
    first two are best and second; fewer when the coupling map holds no more), warnings."""
    gate = two_qubit_gate_name(backend)
    adj = {}
    for a, b in _edges(backend):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    rows = []
    for y in sorted(adj):
        nb = sorted(adj[y])
        for i in range(len(nb)):
            for j in range(i + 1, len(nb)):
                x, yy, z = _orient(backend, nb[i], y, nb[j], gate)
                cxy = coupler_error(backend, x, y, gate)
                cyz = coupler_error(backend, y, z, gate)
                ro = {q: readout_error(backend, q) for q in (x, y, z)}
                reasons = []
                if cxy is None or cyz is None or any(v is None for v in ro.values()):
                    reasons.append('missing calibration number')
                if any(v is not None and v >= READOUT_LIMIT for v in ro.values()):
                    reasons.append('readout error >= %.2f on %s' % (
                        READOUT_LIMIT, [q for q, v in ro.items() if v is not None and v >= READOUT_LIMIT]))
                if any(v is not None and v >= COUPLER_LIMIT for v in (cxy, cyz)):
                    reasons.append('coupler error >= %.2f' % COUPLER_LIMIT)
                if 'missing calibration number' in reasons:
                    m2 = mr = score = math.inf
                else:
                    m2 = (cxy + cyz) / 2
                    mr = sum(ro.values()) / 3
                    score = m2 + READOUT_WEIGHT * mr
                rows.append(dict(line=[x, y, z], couplers={'x-y': cxy, 'y-z': cyz},
                                 readout={str(q): v for q, v in ro.items()},
                                 mean_2q=m2, mean_readout=mr, score=score,
                                 excluded=bool(reasons), reasons=reasons))
    rows.sort(key=lambda r: (r['excluded'], r['score'], sorted(r['line']), r['line']))
    for k, r in enumerate(rows, 1):
        r['rank'] = k
    warnings = []
    best = rows[0] if rows else None
    second = None
    if best is not None:
        used = set(best['line'])
        for r in rows[1:]:
            if not used & set(r['line']):
                second = r
                break
    if best is None or best['excluded']:
        warnings.append('no path meets the readout and coupler limits')
    if second is None:
        warnings.append('no path disjoint from the best path')
    elif second['excluded']:
        warnings.append('the best disjoint path does not meet the limits')
    # round 2: the candidates, greedy over the rows in rank order (round 1's best and second are the first two)
    candidates, taken = [], set()
    for r in rows:
        if len(candidates) >= int(n_candidates):
            break
        if not taken & set(r['line']):
            candidates.append(r)
            taken |= set(r['line'])
    return dict(backend=backend.name, two_qubit_gate=gate,
                rule='score = mean 2q error of the two couplers + %.1f x mean readout error of the three '
                     'qubits; last: any readout error >= %.2f or coupler error >= %.2f or a missing number; '
                     'z = end with the better coupler to y' % (READOUT_WEIGHT, READOUT_LIMIT, COUPLER_LIMIT),
                n_paths=len(rows), n_excluded=sum(r['excluded'] for r in rows),
                table=rows, best=best, second=second, candidates=candidates,
                lines=[tuple(best['line']) if best else None, tuple(second['line']) if second else None],
                warnings=warnings)


# ----------------------------------------------------------------------------------------------
# durations and the idle delay
# ----------------------------------------------------------------------------------------------
def idle_delay_ns(backend, lines):
    """One measurement length for the I arms: the longest target['measure'] duration on the model qubits
    (y and z) of the given lines, rounded up to a whole number of dt (and of the target's granularity),
    in ns (an integer)."""
    tgt = backend.target
    durs = []
    for line in lines:
        x, y, z = check_line(backend, line)
        for q in (y, z):
            d = measure_duration_ns(backend, q)
            if d is None:
                raise ISAError('%s: no measurement duration for qubit %d' % (backend.name, q))
            durs.append(d)
    dmax = max(durs)
    dt_ns = tgt.dt * 1e9
    gran = max(1, int(getattr(tgt, 'granularity', 1) or 1))
    k = math.ceil(dmax / dt_ns - 1e-9)
    k = gran * math.ceil(k / gran)
    ns = k * dt_ns
    if abs(ns - round(ns)) > 1e-6:
        raise ISAError('%s: %d dt is not a whole number of ns' % (backend.name, k))
    return int(round(ns))


def durations(backend, lines):
    """Durations the backend's own target gives (ns): two-qubit gate on each coupler of each line,
    measurement of each qubit, the device-wide ranges, dt, and the idle delay chosen from them."""
    gate = two_qubit_gate_name(backend)
    tgt = backend.target
    per_line = []
    for line in lines:
        x, y, z = check_line(backend, line)
        per_line.append(dict(line=[x, y, z],
                             two_qubit_ns={'x-y': coupler_duration_ns(backend, x, y, gate),
                                           'y-z': coupler_duration_ns(backend, y, z, gate)},
                             measure_ns={str(q): measure_duration_ns(backend, q) for q in (x, y, z)}))
    g_all = sorted({round(p.duration * 1e9, 3) for p in tgt[gate].values() if p is not None and p.duration})
    m_all = sorted({round(p.duration * 1e9, 3) for p in tgt['measure'].values() if p is not None and p.duration})
    out = dict(backend=backend.name, dt_ns=tgt.dt * 1e9, two_qubit_gate=gate, lines=per_line,
               two_qubit_ns_range=[g_all[0], g_all[-1]] if g_all else None,
               measure_ns_range=[m_all[0], m_all[-1]] if m_all else None,
               idle_delay_ns=idle_delay_ns(backend, lines),
               idle_delay_rule='longest target measure duration on the model qubits (y, z) of the lines, '
                               'rounded up to whole dt and granularity')
    out['idle_delay_dt'] = int(round(out['idle_delay_ns'] / out['dt_ns']))
    alt = [n for n in tgt.operation_names if n.startswith('measure') and n != 'measure']
    if alt:
        out['other_measure_operations'] = sorted(alt)      # e.g. FakeKingston's measure_2 (not used)
    return out


# ----------------------------------------------------------------------------------------------
# transpilation and structural checks
# ----------------------------------------------------------------------------------------------
def layout_of(spec, line):
    x, y, z = (int(v) for v in line)
    return [z, y, x][:spec.n_qubits]


def transpile_spec(spec, backend, line, seed=SEED, check=True):
    """Transpile one logical circuit onto the line (x, y, z) of the backend: q0 -> z, q1 -> y, spare
    q2 -> x; optimization_level 1; fixed seed.  With check=True, check_isa and assert_cost run."""
    check_line(backend, line)
    tq = transpile(spec.circuit, backend=backend, initial_layout=layout_of(spec, line),
                   optimization_level=OPT_LEVEL, seed_transpiler=seed)
    if check:
        check_isa(spec, tq, backend, line)
        assert_cost(spec, tq)
    return tq


def _segments(qc, count_wait=True):
    """Split the circuit at barriers.  Per segment: (two-qubit gate count, holds a 'wait' unitary)."""
    segs = [[0, False]]
    for ins in qc.data:
        nm = ins.operation.name
        if nm == 'barrier':
            segs.append([0, False])
            continue
        if nm == 'unitary' and len(ins.qubits) == 2:
            segs[-1][1] = True
            continue
        if _is2q(ins):
            segs[-1][0] += 1
    return [tuple(s) for s in segs]


def check_isa(spec, tq, backend, line):
    """Structural rules for a transpiled circuit; raises ISAError."""
    sid = spec.id
    phys = set(layout_of(spec, line))
    tgt = backend.target
    for ins in tq.data:
        op = ins.operation
        if op.name in _FORBIDDEN or getattr(op, 'condition', None) is not None:
            raise ISAError('%s: forbidden instruction %s' % (sid, op.name))
        qs = {tq.find_bit(q).index for q in ins.qubits}
        if not qs <= phys:
            raise ISAError('%s: %s acts on %s, outside the layout %s' % (sid, op.name, sorted(qs), sorted(phys)))
        if op.name != 'barrier' and op.name not in tgt.operation_names:
            raise ISAError('%s: %s is not a target operation' % (sid, op.name))
        if op.name not in ('barrier', 'delay') and not tgt.instruction_supported(op.name, tuple(
                tq.find_bit(q).index for q in ins.qubits)):
            raise ISAError('%s: %s not supported on %s' % (sid, op.name, sorted(qs)))
    lay = tq.layout
    if lay is not None and lay.final_layout is not None:
        perm = lay.final_index_layout()
        ini = lay.initial_index_layout()
        if list(perm) != list(ini):
            raise ISAError('%s: routing permuted the qubits' % sid)

    def counts(qc):
        c = {'barrier': 0, 'measure': 0, 'delay': 0}
        for ins in qc.data:
            if ins.operation.name in c:
                c[ins.operation.name] += 1
        return c
    cl, ct = counts(spec.circuit), counts(tq)
    if cl != ct:
        raise ISAError('%s: barriers/measures/delays %s logical, %s transpiled' % (sid, cl, ct))
    dt_ns = tgt.dt * 1e9
    ld = [ins.operation for ins in spec.circuit.data if ins.operation.name == 'delay']
    td = [ins.operation for ins in tq.data if ins.operation.name == 'delay']
    for a, b in zip(ld, td):
        want = a.duration / dt_ns if a.unit == 'ns' else (a.duration if a.unit == 'dt' else None)
        if b.unit != 'dt' or want is None or abs(want - round(want)) > 1e-9 or int(b.duration) != int(round(want)):
            raise ISAError('%s: delay %s %s became %s %s' % (sid, a.duration, a.unit, b.duration, b.unit))
    sl, st = _segments(spec.circuit), _segments(tq)
    if len(sl) != len(st):
        raise ISAError('%s: %d barrier segments logical, %d transpiled' % (sid, len(sl), len(st)))
    wait_cost = PINNED_WAIT.get(spec.arm, PINNED_WAIT_DEFAULT)
    for k, ((nl, wl), (nt, _)) in enumerate(zip(sl, st)):
        want = nl + (wait_cost if wl else 0)
        if nt != want:
            raise ISAError('%s: segment %d has %d two-qubit gates, expected %d' % (sid, k, nt, want))
    return True


# ----------------------------------------------------------------------------------------------
# exact equivalence
# ----------------------------------------------------------------------------------------------
def compact(qc, spec, line):
    """The circuit restricted to the layout's physical qubits, renumbered z -> 0, y -> 1, x -> 2, with
    classical registers of the same names and sizes (bits matched by register and index)."""
    lay = layout_of(spec, line)
    pmap = {p: k for k, p in enumerate(lay)}
    cregs = [ClassicalRegister(c.size, c.name) for c in qc.cregs]
    out = QuantumCircuit(QuantumRegister(spec.n_qubits, 'q'), *cregs)
    byname = {c.name: c for c in cregs}
    for ins in qc.data:
        qs = []
        for q in ins.qubits:
            p = qc.find_bit(q).index
            if p not in pmap:
                raise ISAError('%s: %s on qubit %d outside the layout' % (spec.id, ins.operation.name, p))
            qs.append(out.qubits[pmap[p]])
        cs = []
        for c in ins.clbits:
            regs = qc.find_bit(c).registers
            if not regs:
                raise ISAError('%s: classical bit outside any register' % spec.id)
            reg, i = regs[0]
            cs.append(byname[reg.name][i])
        out.append(ins.operation, qs, cs)
    return out


def equivalence_error(spec, tq, line, reference=None):
    """Largest |P_transpiled(outcome) - P_logical(outcome)| over all outcomes (exact, no sampling)."""
    ref = P.simulate(spec.circuit) if reference is None else reference
    got = P.simulate(compact(tq, spec, line))
    keys = set(ref) | set(got)
    return max(abs(ref.get(k, 0.0) - got.get(k, 0.0)) for k in keys)


def qasm_roundtrip_error(spec, tq, line, text=None):
    """Load the OpenQASM 3 text back and compare it with the transpiled circuit instruction by
    instruction (name, qubits, classical bits, parameters to QASM_PARAM_TOL, delay length and unit).
    Returns the largest parameter difference; raises ISAError on any structural difference."""
    text = qasm3.dumps(tq) if text is None else text
    lq = qasm3.loads(text)
    a, b = compact(tq, spec, line), compact(lq, spec, line)
    if len(a.data) != len(b.data):
        raise ISAError('%s: %d instructions, %d after the OpenQASM 3 round trip' % (spec.id, len(a.data), len(b.data)))
    worst = 0.0

    def cl(qc, ins):
        out = []
        for c in ins.clbits:
            reg, i = qc.find_bit(c).registers[0]
            out.append((reg.name, i))
        return out
    for ia, ib in zip(a.data, b.data):
        oa, ob = ia.operation, ib.operation
        qa = [a.find_bit(q).index for q in ia.qubits]
        qb = [b.find_bit(q).index for q in ib.qubits]
        if oa.name != ob.name or qa != qb or cl(a, ia) != cl(b, ib):
            raise ISAError('%s: round trip changed %s %s into %s %s' % (spec.id, oa.name, qa, ob.name, qb))
        if oa.name == 'delay':
            if (int(oa.duration), oa.unit) != (int(ob.duration), ob.unit):
                raise ISAError('%s: round trip changed a delay' % spec.id)
            continue
        if len(oa.params) != len(ob.params):
            raise ISAError('%s: round trip changed the parameters of %s' % (spec.id, oa.name))
        for pa, pb in zip(oa.params, ob.params):
            worst = max(worst, abs(float(pa) - float(pb)))
    if worst > QASM_PARAM_TOL:
        raise ISAError('%s: round trip moved a parameter by %.3g' % (spec.id, worst))
    return worst


# ----------------------------------------------------------------------------------------------
# export
# ----------------------------------------------------------------------------------------------
def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


_UMASK = os.umask(0o022)                   # read once (os.umask can only be read by setting it), and put back
os.umask(_UMASK)


def _write_atomic(path, text):
    """SPEC 15.2: every file the runner writes (here the export's files and index) is written to a temporary file in
    the same folder, flushed to the disk and moved into place with os.replace, so that it is either as before or
    wholly new.  The bytes are those open(path, 'w', newline='\\n') would write (UTF-8), the permissions those open()
    would give."""
    folder = os.path.dirname(path) or '.'
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=os.path.basename(path) + '.', suffix='.tmp')
    try:
        os.chmod(tmp, 0o666 & ~_UMASK)
        with os.fdopen(fd, 'wb') as f:
            f.write(text.encode('utf-8'))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def export_stage(stage, backend, lines, folder, seed=SEED, variant='all', verify=True):
    """Write one OpenQASM 3 file per circuit and layout into folder/stage<k>/ (<id>__<label>.qasm; the labels
    LAYOUT_LABELS in the order of `lines`: from two lines (round 1) up to six pairwise disjoint ones (round 2)), the
    index folder/index_stage<k>.json and folder/index_stage<k>.sha256 (sha256 of the index file's
    bytes).  The logical circuits are built with the backend's own idle delay (idle_delay_ns).  Every
    circuit is checked (check_isa, assert_cost) and, with verify=True, simulated exactly against the
    logical prediction (EQUIV_TOL) and round-tripped through OpenQASM 3.  Returns (index path, sha256)."""
    lines = [check_line(backend, ln) for ln in lines]
    if not 2 <= len(lines) <= len(LAYOUT_LABELS) or len({q for ln in lines for q in ln}) != 3 * len(lines):
        raise ISAError('export needs from 2 to %d pairwise disjoint lines, got %s' % (len(LAYOUT_LABELS), lines))
    delay = idle_delay_ns(backend, lines)
    specs = C.build_stage(stage, variant, delay_ns=delay)
    sub = os.path.join(folder, 'stage%d' % stage)
    os.makedirs(sub, exist_ok=True)
    entries = []
    worst_eq = worst_rt = 0.0
    for s in specs:
        ref = P.simulate(s.circuit) if verify else None
        for lab, line in zip(LAYOUT_LABELS, lines):
            tq = transpile_spec(s, backend, line, seed)
            text = qasm3.dumps(tq)
            if verify:
                e = equivalence_error(s, tq, line, ref)
                if e > EQUIV_TOL:
                    raise ISAError('%s on %s: transpiled distribution differs by %.3g' % (s.id, line, e))
                worst_eq = max(worst_eq, e)
                worst_rt = max(worst_rt, qasm_roundtrip_error(s, tq, line, text))
            fname = '%s__%s.qasm' % (s.id, lab)
            _write_atomic(os.path.join(sub, fname), text)
            n2, d2 = isa_cost(tq)
            x, y, z = line
            entries.append(dict(id=s.id, layout=lab, line=[x, y, z],
                                physical_qubits={k: v for k, v in (('q0', z), ('q1', y), ('q2', x))
                                                 if int(k[1]) < s.n_qubits},
                                two_qubit_gates=n2, two_qubit_depth=d2, file='stage%d/%s' % (stage, fname),
                                sha256=_sha(text), logical_qpy_sha256=C.circuit_hash(s.circuit),
                                scored=s.scored, delay_ns=s.meta.get('delay_ns')))
    index = dict(stage=stage, variant=variant, backend=backend.name, seed=seed, optimization_level=OPT_LEVEL,
                 lines={lab: list(ln) for lab, ln in zip(LAYOUT_LABELS, lines)},
                 placement='q0 -> z, q1 -> y (middle), spare q2 -> x; line = [x, y, z]',
                 durations=durations(backend, lines), idle_delay_ns=delay,
                 n_circuits=len(specs), n_files=len(entries),
                 verified=dict(done=bool(verify), equivalence_tol=EQUIV_TOL,
                               worst_equivalence=worst_eq, worst_qasm_param=worst_rt),
                 software=MF.software_versions(), framing=FRAMING, circuits=entries)
    path = os.path.join(folder, 'index_stage%d.json' % stage)
    _write_atomic(path, json.dumps(index, indent=1, allow_nan=False, sort_keys=True) + '\n')
    h = MF.sha256_file(path)
    _write_atomic(os.path.join(folder, 'index_stage%d.sha256' % stage), '%s  index_stage%d.json\n' % (h, stage))
    return path, h


# ----------------------------------------------------------------------------------------------
# command line (stored snapshots only)
# ----------------------------------------------------------------------------------------------
def fake_backend(name):
    from qiskit_ibm_runtime import fake_provider
    return getattr(fake_provider, name)()


def _fmt_row(r):
    return ('rank %d line %s  couplers x-y %.5f y-z %.5f  readout %s  mean2q %.5f  meanRO %.5f  score %.5f%s'
            % (r['rank'], r['line'], r['couplers']['x-y'], r['couplers']['y-z'],
               ' '.join('%.4f' % v for v in r['readout'].values()), r['mean_2q'], r['mean_readout'],
               r['score'], '  EXCLUDED' if r['excluded'] else ''))


def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='offline line ranking, cost pins, equivalence and ISA export')
    ap.add_argument('cmd', choices=('lines', 'costs', 'verify', 'export'))
    ap.add_argument('--fake', nargs='*', default=list(SNAPSHOTS))
    ap.add_argument('--seeds', default='1,11,12345')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(_HERE), 'isa'))
    a = ap.parse_args(argv)
    bad = 0
    for name in a.fake:
        be = fake_backend(name)
        rk = rank_lines(be)
        lines = rk['lines']
        if a.cmd == 'lines':
            print('%s: %d paths, %d excluded; gate %s' % (be.name, rk['n_paths'], rk['n_excluded'], rk['two_qubit_gate']))
            print('  A', _fmt_row(rk['best']))
            print('  B', _fmt_row(rk['second']))
            for w in rk['warnings']:
                print('  WARNING', w)
            print('  durations', json.dumps(durations(be, lines)))
        elif a.cmd == 'costs':
            seeds = [int(v) for v in a.seeds.split(',')]
            delay = idle_delay_ns(be, lines)
            specs = C.all_circuits(delay)
            for s in specs:
                for line in lines:
                    for sd in seeds:
                        tq = transpile_spec(s, be, line, sd, check=False)
                        got, want = isa_cost(tq), pinned_cost(s)
                        if got != want:
                            bad += 1
                            print('DIFFERS', be.name, line, sd, s.id, got, want)
            print('%s: %d circuits x %d lines x %d seeds checked against the pins' % (be.name, len(specs), len(lines), len(seeds)))
        elif a.cmd == 'verify':
            delay = idle_delay_ns(be, lines)
            worst = worst_rt = 0.0
            n = 0
            for s in C.all_circuits(delay):
                ref = P.simulate(s.circuit)
                for line in lines:
                    tq = transpile_spec(s, be, line)
                    e = equivalence_error(s, tq, line, ref)
                    worst = max(worst, e)
                    worst_rt = max(worst_rt, qasm_roundtrip_error(s, tq, line))
                    n += 1
                    if e > EQUIV_TOL:
                        bad += 1
                        print('NOT EQUIVALENT', be.name, line, s.id, e)
            print('%s: %d transpiled circuits, worst outcome difference %.3g, worst OpenQASM 3 parameter '
                  'difference %.3g' % (be.name, n, worst, worst_rt))
        else:
            folder = os.path.join(a.out, be.name)
            for st in (0, 1, 2):
                p, h = export_stage(st, be, lines, folder)
                print('wrote', p, h)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
