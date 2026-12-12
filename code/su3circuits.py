"""su3circuits.py -- every logical circuit of Stages 0, 1 and 2 of the SU(3) one-plaquette device test,
round 1, built exactly as SPEC.md section 3 lists them.  Every arm is a device test.

Logical qubits: q0, q1 (the model; code index = 2*b(q1) + b(q0), qiskit little-endian), q2 = spare
(Stage 0 and the recorded variants of Stage 1 only).  Classical registers, added in the order
mid, fin, rec (only those a circuit uses): mid (Stage 1: 1 bit = q1; Stage 2: mid[0] = q0, mid[1] = q1;
Stage 0: 1 bit, the looked qubit), fin (fin[0] = q0, fin[1] = q1), rec (1 bit, q2).

Building blocks
    PREP(psi)   exact preparation of the real ground state from |00>: Ry on q1, CX(q1 -> q0), then a real
                orthogonal 2 x 2 on each qubit (Ry, preceded by Z when the determinant is -1).  One CX.
                The CX is kept even when the state is a product state (the Z3 twin of Stage 1), so the
                twin has the same gate structure as the SU(3) arm.
    WAIT(H, t)  one UnitaryGate of exp(-i H t) on (q0, q1), labelled 'wait'.
    STEPS       built gate by gate from su3models.step_factors, a barrier after every step.
    LOOK        measurement into mid, with a barrier before and after it.
    READ        barrier, then q0 -> fin[0], q1 -> fin[1] (and q2 -> rec where used).
There is a barrier after PREP in every circuit, so no compiler level can merge PREP with what follows,
nor a WAIT with PREP across a LOOK, nor two steps.  No circuit has any classical control.
The idle delay is expressed in nanoseconds (default 2584 ns, one measurement length on the stored
FakeMarrakesh / FakeAachen snapshots), so that the transpiler converts it with the target's own dt
(646 dt at dt = 4 ns); a length in dt would silently assume a dt.
"""
from __future__ import annotations

import io
import hashlib
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)
from dataclasses import dataclass, field
from types import MappingProxyType

import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, qpy
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector, Operator

import su3models as M
from su3manifest import make_id, PARAMS

DEFAULT_DELAY_NS = 2584


# ----------------------------------------------------------------------------------------------
# the record
# ----------------------------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Spec:
    id: str
    stage: int
    arm: str
    g2: float | None
    param: float | int | None
    basis: str                  # 'z' (plain reading) or 'x' (H on q0 before READ, Stage 2)
    scored: bool
    quantities: tuple           # scored quantity names of this circuit (empty if not scored)
    n_qubits: int
    circuit: QuantumCircuit
    meta: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))

    @property
    def registers(self):
        return {c.name: c.size for c in self.circuit.cregs}


def _spec(sid, stage, arm, g2, param, basis, quantities, qc, **meta):
    qc.name = sid
    return Spec(id=sid, stage=stage, arm=arm, g2=g2, param=param, basis=basis, scored=bool(quantities),
                quantities=tuple(quantities), n_qubits=qc.num_qubits, circuit=qc,
                meta=MappingProxyType(dict(meta)))


def _new(n_qubits, mid=0, rec=False):
    regs = [QuantumRegister(n_qubits, 'q')]
    if mid:
        regs.append(ClassicalRegister(mid, 'mid'))
    regs.append(ClassicalRegister(2, 'fin'))
    if rec:
        regs.append(ClassicalRegister(1, 'rec'))
    return QuantumCircuit(*regs)


def _creg(qc, name):
    for c in qc.cregs:
        if c.name == name:
            return c
    raise KeyError(name)


# ----------------------------------------------------------------------------------------------
# building blocks
# ----------------------------------------------------------------------------------------------
def _orth(qc, O, q):
    """Apply the real orthogonal 2 x 2 matrix O (|k> -> O[:, k]) on qubit q exactly."""
    phi = float(np.arctan2(O[1, 0], O[0, 0]))
    if np.linalg.det(O) < 0:
        qc.z(q)                 # O = Ry(2 phi) Z
    qc.ry(2 * phi, q)


def prep(qc, psi, q0=0, q1=1):
    """Exact preparation of the real 2-qubit state psi (code order) from |00>, with one CX."""
    psi = np.asarray(psi, dtype=float)
    Mx = psi.reshape(2, 2)                     # Mx[b1, b0] = psi[2 b1 + b0]
    U, s, Vt = np.linalg.svd(Mx)
    theta = 2 * float(np.arctan2(s[1], s[0]))
    qc.ry(theta, q1)                           # s0|0> + s1|1> on q1
    qc.cx(q1, q0)                              # s0|00> + s1|11>
    _orth(qc, U, q1)                           # |k>_q1 -> U[:, k]
    _orth(qc, Vt.T, q0)                        # |k>_q0 -> Vt[k, :]


def prep_circuit(psi):
    qc = QuantumCircuit(2)
    prep(qc, psi)
    return qc


def _zz(qc, theta, q0, q1, basis0='z', basis1='z'):
    """exp(-i theta/2 P0 P1) with P in {z, x, y} on qubits q0, q1 (two CX)."""
    pre = {'z': [], 'x': ['h'], 'y': ['sdg', 'h']}
    post = {'z': [], 'x': ['h'], 'y': ['h', 's']}
    for q, b in ((q0, basis0), (q1, basis1)):
        for g in pre[b]:
            getattr(qc, g)(q)
    qc.cx(q0, q1)
    qc.rz(theta, q1)
    qc.cx(q0, q1)
    for q, b in ((q0, basis0), (q1, basis1)):
        for g in post[b]:
            getattr(qc, g)(q)


def factor_gates(qc, f, q=(0, 1)):
    """Append the exact gates of one step factor (su3models.step_factors) on qubits q = (q0, q1)."""
    s = f['time']
    if f['kind'] == 'diag':
        d = f['diag']
        c0 = (d[0] + d[1] + d[2] + d[3]) / 4
        cz0 = (d[0] - d[1] + d[2] - d[3]) / 4
        cz1 = (d[0] + d[1] - d[2] - d[3]) / 4
        czz = (d[0] - d[1] - d[2] + d[3]) / 4
        # a coefficient that vanishes gets no gate: with SPEC amendment 1 the Stage 2 diagonal depends on
        # q1 only (cz0 = czz = 0), so its diagonal factor is one rz on q1 and costs no two-qubit gate.
        # Stage 1 has all three coefficients nonzero, so its circuits are unchanged.
        zero = 1e-14 * (1.0 + max(abs(x) for x in d))
        if abs(cz0) > zero:
            qc.rz(2 * s * cz0, q[0])
        if abs(cz1) > zero:
            qc.rz(2 * s * cz1, q[1])
        if abs(czz) > zero:
            _zz(qc, 2 * s * czz, q[0], q[1])
        qc.global_phase -= s * c0
        return
    a, b, h = f['a'], f['b'], f['h']
    diff = a ^ b
    if diff in (1, 2):
        fq = 0 if diff == 1 else 1             # the bit that flips
        cq = 1 - fq                            # the bit that is fixed
        v = (a >> cq) & 1
        sign = 1.0 if v == 0 else -1.0         # projector (I + sign Z_c)/2
        qc.rx(s * h, q[fq])                    # exp(-i s h/2 X_f)
        # exp(-i s h/2 sign Z_c X_f)
        if cq == 0:
            _zz(qc, sign * s * h, q[0], q[1], 'z', 'x')
        else:
            _zz(qc, sign * s * h, q[0], q[1], 'x', 'z')
        return
    # both bits differ: (0,3) -> (h/2)(XX - YY); (1,2) -> (h/2)(XX + YY)
    ysign = -1.0 if (a, b) == (0, 3) else 1.0
    _zz(qc, s * h, q[0], q[1], 'x', 'x')
    _zz(qc, ysign * s * h, q[0], q[1], 'y', 'y')


def step_circuit(H, dt, unused=(), inverse=False):
    qc = QuantumCircuit(2)
    facs = M.inverse_step_factors(H, dt, unused) if inverse else M.step_factors(H, dt, unused)
    for f in facs:
        factor_gates(qc, f)
    return qc


def wait_gate(H, t):
    return UnitaryGate(M.evolve(H, t), label='wait')


def _steps(qc, H, dt, n, unused=(), inverse=False):
    blk = step_circuit(H, dt, unused, inverse)
    for _ in range(n):
        qc.compose(blk, qubits=[0, 1], inplace=True)
        qc.barrier()


def _look(qc, stage):
    mid = _creg(qc, 'mid')
    qc.barrier()
    if stage == 1:
        qc.measure(1, mid[0])
    else:
        qc.measure(0, mid[0])
        qc.measure(1, mid[1])
    qc.barrier()


def _record(qc):
    """Recorded form of the Stage 1 look: CNOT(q1 -> spare); the spare is read at the end into rec."""
    qc.barrier()
    qc.cx(1, 2)
    qc.barrier()


def _read(qc, xbasis=False):
    qc.barrier()
    if xbasis:
        qc.h(0)
    fin = _creg(qc, 'fin')
    qc.measure(0, fin[0])
    qc.measure(1, fin[1])
    if any(c.name == 'rec' for c in qc.cregs):
        qc.measure(2, _creg(qc, 'rec')[0])


def _prep_block(qc, H, sup):
    prep(qc, M.ground_state(H, sup))
    qc.barrier()


def _delay(qc, ns, qubits):
    qc.barrier()
    qc.delay(ns, qubits, unit='ns')
    qc.barrier()


# ----------------------------------------------------------------------------------------------
# Stage 1
# ----------------------------------------------------------------------------------------------
S1Q = PARAMS['scored_quantities']['stage1']


def _s1(arm, g2, param=None, twin=False, scored=False, delay_ns=DEFAULT_DELAY_NS):
    base = arm[2:] if arm.startswith('Z3') else arm
    twin = twin or arm.startswith('Z3')
    H = M.h1(g2, twin)
    sup = M.support(1, twin)
    dt = M.STAGE1_DT
    recorded = base.endswith('rec')
    looked = base in ('L', 'Lstep', 'refL')
    if recorded:
        qc = _new(3, rec=True)
    else:
        qc = _new(2, mid=1 if looked else 0)
    if base != 'Q':
        _prep_block(qc, H, sup)
    if looked:
        _look(qc, 1)
    if recorded:
        _record(qc)
    core = base[:-3] if recorded else base
    if core in ('L', 'Q', 'I', 'Kp', 'Km', 'F'):
        if core == 'Kp':
            qc.s(1)
        elif core == 'Km':
            qc.sdg(1)
        elif core == 'F':
            qc.z(1)
        elif core == 'I':
            _delay(qc, delay_ns, [0, 1])
        if core in ('Kp', 'Km', 'F'):
            qc.barrier()
        qc.append(wait_gate(H, param), [0, 1])
    elif core in ('Ustep', 'Lstep'):
        _steps(qc, H, dt, param)
    elif core in ('refU', 'refL'):
        _steps(qc, H, dt, param // 2)
        _steps(qc, H, dt, param // 2, inverse=True)
    elif core == 'U':
        pass
    else:
        raise KeyError(arm)
    _read(qc)
    if not scored:
        q = ()
    elif core in ('L', 'Lstep'):
        q = tuple(S1Q['L'])
    else:
        q = tuple(S1Q[core])
    return _spec(make_id(1, arm, g2, param), 1, arm, g2, param, 'z', q, qc, twin=twin,
                 variant='recorded' if recorded else 'look',
                 delay_ns=delay_ns if core == 'I' else None)


def _cal(stage, name, n_qubits=2):
    """Calibration circuits.  Stage 1: cal_fin0 |00>; cal_fin1 X on both; cal_mid0 |0> on q1, LOOK;
    cal_mid1 X on q1, LOOK.  Stage 2: the same with the two-bit look and X on both for cal_mid1.
    cal_rec0 / cal_rec1 (Stage 1, recorded variants only): spare in 0 / 1, q0 q1 in 0, read all."""
    kind, bit = name[4:7], int(name[-1])
    if kind == 'rec':
        qc = _new(3, rec=True)
        if bit:
            qc.x(2)
        _read(qc)
        exp = 'fin=00 rec=%d' % bit
    elif kind == 'fin':
        qc = _new(2)
        if bit:
            qc.x(0)
            qc.x(1)
        _read(qc)
        exp = 'fin=%s' % ('11' if bit else '00')
    else:
        qc = _new(2, mid=1 if stage == 1 else 2)
        if bit:
            if stage == 1:
                qc.x(1)
            else:
                qc.x(0)
                qc.x(1)
        _look(qc, stage)
        _read(qc)
        if stage == 1:
            exp = 'mid=%d fin=%s' % (bit, '10' if bit else '00')
        else:
            exp = 'mid=%s fin=%s' % (('11', '11') if bit else ('00', '00'))
    return _spec(make_id(stage, name), stage, name, None, None, 'z', (), qc, calibration=True, expected=exp)


def build_stage1(variant='look', delay_ns=DEFAULT_DELAY_NS):
    """variant 'look' (default), 'recorded' (L, Lstep, refL replaced by Lrec, Lsteprec, refLrec, plus
    cal_rec0/1), or 'all' (both forms: everything that is built and predicted)."""
    if variant not in ('look', 'recorded', 'all'):
        raise ValueError(variant)
    T5 = M.STAGE1_TIMES
    out = [_cal(1, n) for n in ('cal_fin0', 'cal_fin1', 'cal_mid0', 'cal_mid1')]
    if variant in ('recorded', 'all'):
        out += [_cal(1, n, 3) for n in ('cal_rec0', 'cal_rec1')]
    Lname = 'Lrec' if variant == 'recorded' else 'L'
    LSname = 'Lsteprec' if variant == 'recorded' else 'Lstep'
    rLname = 'refLrec' if variant == 'recorded' else 'refL'
    for g2 in M.STAGE1_COUPLINGS:
        out.append(_s1('U', g2))
        for t in T5 + (M.STAGE1_EXTRA_TIME,):
            out.append(_s1(Lname, g2, t, scored=t in T5))
        for n in M.STAGE1_STEP_COUNTS:
            out.append(_s1('Ustep', g2, n, scored=n in M.STAGE1_SCORED_STEP_COUNTS))
        for n in M.STAGE1_STEP_COUNTS:
            out.append(_s1(LSname, g2, n, scored=n in M.STAGE1_SCORED_STEP_COUNTS))
        for n in M.STAGE1_STEP_COUNTS:
            out.append(_s1('refU', g2, n))
        for n in M.STAGE1_STEP_COUNTS:
            out.append(_s1(rLname, g2, n))
        for arm in ('Kp', 'Km', 'Q', 'F'):
            for t in T5:
                out.append(_s1(arm, g2, t))
        for t in M.STAGE1_IDLE_TIMES:
            out.append(_s1('I', g2, t, delay_ns=delay_ns))
    g2 = M.STAGE1_TWIN_COUPLING
    out.append(_s1('Z3U', g2))
    for t in T5 + (M.STAGE1_EXTRA_TIME,):
        out.append(_s1('Z3L', g2, t))
    if variant == 'all':
        for g2 in M.STAGE1_COUPLINGS:
            for t in T5 + (M.STAGE1_EXTRA_TIME,):
                out.append(_s1('Lrec', g2, t, scored=t in T5))
            for n in M.STAGE1_STEP_COUNTS:
                out.append(_s1('Lsteprec', g2, n, scored=n in M.STAGE1_SCORED_STEP_COUNTS))
            for n in M.STAGE1_STEP_COUNTS:
                out.append(_s1('refLrec', g2, n))
    return out


# ----------------------------------------------------------------------------------------------
# Stage 2
# ----------------------------------------------------------------------------------------------
S2Q = PARAMS['scored_quantities']['stage2']


def _s2(arm, g2, param=None, scored=False, delay_ns=DEFAULT_DELAY_NS):
    twin = arm.startswith('Z3')
    base = arm[2:] if twin else arm
    H = M.h2(g2, twin)
    dt = M.STAGE2_DT
    un = M.STAGE2_UNUSED
    looked = base in ('M', 'T')
    xb = base in ('Gx', 'Nstepx', 'refNx', 'F', 'I', 'M')
    qc = _new(2, mid=2 if looked else 0)
    _prep_block(qc, H, M.STAGE2_SUPPORT)
    if looked:
        _look(qc, 2)
    if base == 'T':
        qc.append(wait_gate(H, param), [0, 1])
    elif base in ('Nstepz', 'Nstepx'):
        _steps(qc, H, dt, param, un)
    elif base in ('refNz', 'refNx'):
        _steps(qc, H, dt, param // 2, un)
        _steps(qc, H, dt, param // 2, un, inverse=True)
    elif base == 'F':
        qc.z(0)
    elif base == 'I':
        _delay(qc, delay_ns, [0, 1])
    elif base in ('M', 'Gz', 'Gx'):
        pass
    else:
        raise KeyError(arm)
    _read(qc, xbasis=xb)
    q = tuple(S2Q[base]) if scored else ()
    return _spec(make_id(2, arm, g2, param), 2, arm, g2, param, 'x' if xb else 'z', q, qc, twin=twin,
                 variant='look', delay_ns=delay_ns if base == 'I' else None)


def build_stage2(delay_ns=DEFAULT_DELAY_NS):
    out = [_cal(2, n) for n in ('cal_fin0', 'cal_fin1', 'cal_mid0', 'cal_mid1')]
    for g2 in M.STAGE2_COUPLINGS:
        out.append(_s2('M', g2, scored=True))
        for t in M.STAGE2_TIMES[g2]:
            out.append(_s2('T', g2, t, scored=True))
        for n in M.STAGE2_STEP_COUNTS:
            sc = n in M.STAGE2_SCORED_STEP_COUNTS
            out.append(_s2('Nstepz', g2, n, scored=sc))
            out.append(_s2('Nstepx', g2, n, scored=sc))
        for n in M.STAGE2_STEP_COUNTS:
            out.append(_s2('refNz', g2, n))
            out.append(_s2('refNx', g2, n))
        out.append(_s2('Gz', g2))
        out.append(_s2('Gx', g2))
        out.append(_s2('F', g2))
        out.append(_s2('I', g2, delay_ns=delay_ns))
    g2 = M.STAGE2_TWIN_COUPLING
    out.append(_s2('Z3Gz', g2))
    out.append(_s2('Z3Gx', g2))
    for t in M.STAGE2_TIMES[g2]:
        out.append(_s2('Z3T', g2, t))
    return out


# ----------------------------------------------------------------------------------------------
# Stage 0 (witness; three qubits)
# ----------------------------------------------------------------------------------------------
def _s0(name, qc, expected, **meta):
    return _spec(make_id(0, name), 0, name, None, None, 'z', (), qc, expected=expected, **meta)


def _s0_look(qc, k):
    qc.barrier()
    qc.measure(k, _creg(qc, 'mid')[0])
    qc.barrier()


def _key(mid=None, fin='00', rec='0'):
    return ('mid=%s ' % mid if mid is not None else '') + 'fin=%s rec=%s' % (fin, rec)


def _fin(b0, b1):
    return '%d%d' % (b1, b0)


def build_stage0():
    """all_zeros; walk_k (k = 0, 1, 2); cal_fin0, cal_fin1 (X on all three); for k = 0, 1: mcm_prep0_k,
    mcm_prep1_k, mcm_flip_k, spect_k (neighbour of q0 is q1, of q1 is q0); known_a (X q1, CX q1 -> q0,
    LOOK q0, READ: mid 1, fin 11); known_b (X q0, LOOK q0, CX q0 -> q1, X q0, READ: mid 1, fin 10).
    Every Stage 0 circuit reads q2 into rec at the end."""
    out = []
    qc = _new(3, rec=True)
    _read(qc)
    out.append(_s0('all_zeros', qc, _key()))
    for k in range(3):
        qc = _new(3, rec=True)
        qc.x(k)
        _read(qc)
        bits = [0, 0, 0]
        bits[k] = 1
        out.append(_s0('walk_%d' % k, qc, _key(fin=_fin(bits[0], bits[1]), rec=str(bits[2])), qubit=k))
    qc = _new(3, rec=True)
    _read(qc)
    out.append(_s0('cal_fin0', qc, _key()))
    qc = _new(3, rec=True)
    for k in range(3):
        qc.x(k)
    _read(qc)
    out.append(_s0('cal_fin1', qc, _key(fin='11', rec='1')))
    for k in (0, 1):
        for b in (0, 1):
            qc = _new(3, mid=1, rec=True)
            if b:
                qc.x(k)
            _s0_look(qc, k)
            _read(qc)
            bits = [0, 0]
            bits[k] = b
            out.append(_s0('mcm_prep%d_%d' % (b, k), qc, _key(mid=str(b), fin=_fin(*bits)), qubit=k, prepared=b))
        qc = _new(3, mid=1, rec=True)
        qc.x(k)
        _s0_look(qc, k)
        qc.x(k)
        _read(qc)
        out.append(_s0('mcm_flip_%d' % k, qc, _key(mid='1', fin='00'), qubit=k))
        nb = 1 - k
        qc = _new(3, mid=1, rec=True)
        qc.h(nb)
        _s0_look(qc, k)
        qc.h(nb)
        _read(qc)
        out.append(_s0('spect_%d' % k, qc, _key(mid='0', fin='00'), qubit=k, neighbour=nb))
    qc = _new(3, mid=1, rec=True)
    qc.x(1)
    qc.cx(1, 0)
    _s0_look(qc, 0)
    _read(qc)
    out.append(_s0('known_a', qc, _key(mid='1', fin='11'), qubit=0))
    qc = _new(3, mid=1, rec=True)
    qc.x(0)
    _s0_look(qc, 0)
    qc.cx(0, 1)
    qc.x(0)
    _read(qc)
    out.append(_s0('known_b', qc, _key(mid='1', fin='10'), qubit=0))
    return out


# ----------------------------------------------------------------------------------------------
# lists, counts, hashes
# ----------------------------------------------------------------------------------------------
def build_stage(stage, variant='look', delay_ns=DEFAULT_DELAY_NS):
    """The list of Spec of a stage in a fixed order.  variant applies to Stage 1 only ('look',
    'recorded', 'all'); Stages 0 and 2 accept 'look' or 'all' (identical lists)."""
    if stage == 0:
        if variant not in ('look', 'all'):
            raise ValueError(variant)
        return build_stage0()
    if stage == 1:
        return build_stage1(variant, delay_ns)
    if stage == 2:
        if variant not in ('look', 'all'):
            raise ValueError(variant)
        return build_stage2(delay_ns)
    raise ValueError(stage)


def all_circuits(delay_ns=DEFAULT_DELAY_NS):
    """Every circuit that is built and predicted: Stage 0, Stage 1 (both forms), Stage 2."""
    return build_stage(0) + build_stage(1, 'all', delay_ns) + build_stage(2, 'all', delay_ns)


def two_qubit_counts(qc):
    """(number of explicit two-qubit gates, number of two-qubit UnitaryGate blocks) at the logical level."""
    n2 = nu = 0
    for ins in qc.data:
        op = ins.operation
        if op.name in ('barrier', 'measure', 'delay'):
            continue
        if len(ins.qubits) == 2:
            if op.name == 'unitary':
                nu += 1
            else:
                n2 += 1
    return n2, nu


def has_classical_control(qc):
    for ins in qc.data:
        op = ins.operation
        if getattr(op, 'condition', None) is not None:
            return True
        if op.name in ('if_else', 'while_loop', 'for_loop', 'switch_case', 'box'):
            return True
    return False


def circuit_hash(qc):
    """sha256 of the circuit's QPY serialisation (same software versions give the same bytes)."""
    buf = io.BytesIO()
    qpy.dump(qc, buf)
    return hashlib.sha256(buf.getvalue()).hexdigest()


def verify_prep(psi, tol=1e-12):
    sv = Statevector(prep_circuit(psi)).data
    return float(np.max(np.abs(sv - np.asarray(psi))))


def verify_step(H, dt, unused=(), inverse=False):
    """Largest deviation between the gate-built step and su3models.step_unitary (or its inverse) on the
    used code words, and the largest amplitude leaking between used and unused code words."""
    U = Operator(step_circuit(H, dt, unused, inverse)).data
    ref = M.inverse_step_unitary(H, dt, unused) if inverse else M.step_unitary(H, dt, unused)
    used = [k for k in range(4) if k not in unused]
    dev = float(np.max(np.abs(U[np.ix_(used, used)] - ref[np.ix_(used, used)])))
    leak = 0.0
    if unused:
        leak = float(max(np.max(np.abs(U[np.ix_(list(unused), used)])),
                         np.max(np.abs(U[np.ix_(used, list(unused))]))))
    return dev, leak
