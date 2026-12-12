"""su3rehearse.py -- noisy rehearsal of every circuit of every stage of the SU(3) one-plaquette device test,
round 1, through the same analysis code as real data (SPEC.md section 7).  Offline: it uses only the device
snapshots stored in qiskit-ibm-runtime's fake provider; nothing contacts any service, nothing is submitted, no
account file is created or read.  Every arm is a device test: its outcome on a perfect device is fixed by the
circuit and computed beforehand; the rehearsal shows what a device with the snapshot's error model would give.

WHAT THE EXACT NOISY SIMULATOR DOES (exact_distribution)
-------------------------------------------------------
Input: one logical circuit (su3circuits.Spec), a backend snapshot, a line (x, y, z) and a device variant.
 1. The circuit is transpiled exactly as for the device (su3isa.transpile_spec: level 1, seed 2026, q0 -> z,
    q1 -> y, spare -> x; costs asserted for the faithful circuits).
 2. It is scheduled as late as possible with the backend's own durations and every idle stretch on every qubit
    of the circuit filled with an explicit delay (qiskit_ibm_runtime.transpiler.passes.scheduling
    ALAPScheduleAnalysis + PadDelay, as in yang-mills/qpu-2026-12-01/work/hardware-facts/).  So a qubit waits
    through a look (2584 ns on Marrakesh), through the idle control's delay, through the other qubit's
    single-qubit gates, and gates on different qubits run in parallel as the schedule puts them.
 3. Aer's own noise model of the snapshot is built (qiskit_aer NoiseModel.from_backend, the builder
    AerSimulator.from_backend uses) and its relaxation pass (RelaxationNoisePass) is run on the scheduled
    circuit: it appends a thermal-relaxation channel (amplitude and phase damping from the snapshot's T1, T2,
    T2 truncated at 2 T1, zero temperature) after every delay, for the delay's duration.
 4. The circuit is walked instruction by instruction on a density matrix of its 2 or 3 qubits (4 x 4 or 8 x 8):
      gate          ideal unitary, then the noise model's channel for that gate on those physical qubits
                    (depolarizing composed with thermal relaxation over the gate's duration; rz is virtual and
                    carries none), each channel converted to Kraus operators from Aer's QuantumError;
      relaxation    the channel the pass inserted (after a delay), as Kraus operators;
      delay         identity (its noise is the channel after it); barrier: nothing (scheduling only);
      measure       exact projective branching on the measured qubit, the state kept per branch; the bit
                    recorded is the true outcome passed through the noise model's readout matrix of that physical
                    qubit (P(record r | true m)), for mid-run and final reads alike; branches with the same
                    record are summed.
    The result is the exact joint probability of every outcome, keys in su3quantities.KEY_FORMAT.  No sampling.
 Not modelled: crosstalk (including between the two layouts and from the spectator line), leakage out of the
 qubit space, drift of any number during or between runs, non-Markovian noise, any disturbance by the
 measurement pulse beyond what T1 and T2 do to the waiting qubits (the measured qubit itself gets no decay
 during its own measurement, as in Aer), measurement-induced dephasing or state change, readout errors
 correlated between qubits or depending on the previous outcome, thermal excited-state population (zero
 temperature, as Aer's default), the server's gate twirling and dynamical decoupling (the rehearsed circuits
 are the exported ISA circuits without them), coherent (unitary) gate errors in the faithful model, and the
 real device's own scheduling choices.  This is exactly Aer's model of the snapshot; validate_against_aer()
 compares the two at 200,000 shots.

DEVICE VARIANTS (VARIANTS; parameters of the simulator, combinable)
-----------------------------------------------------------------
  noise=False                 all errors off (ideal device); reproduces su3predict to rounding.
  scale=f                     every error number of the snapshot times f and every waiting rate times f:
                              the target's error of every instruction (gates and readout, capped at 0.5) times
                              f, T1 and T2 of every qubit divided by f; the noise model is rebuilt from that
                              target with the same Aer builder (so Aer's split of a gate error into relaxation
                              and depolarizing parts is recomputed, and readout matrices are e -> f e).
  angle_factor=a              every rotation angle of the LOGICAL circuit times a before transpilation: every
                              rx, ry, rz parameter (PREP's ry, every rotation of every step, the rz of every
                              two-qubit Z Z term), and every compiled wait exp(-i H t) replaced by
                              exp(-i H a t) (the same H, the time scaled).  Fixed gates (x, z, h, s, sdg, cx) and
                              the idle delay are unchanged.  The circuits are re-transpiled (costs not asserted).
  mid_readout_factor=k        readout error of every mid-run read (measurement into 'mid') times k (both
                              kinds of error; capped at 0.5); final reads unchanged.
  mid_extra_dephasing=c       after every mid-run read, an extra pure dephasing of every qubit of the circuit
                              (the measured qubit and its neighbours) whose coherence factor is
                              exp(-c tau / T2) (tau = the read's duration from the backend, T2 the qubit's
                              snapshot T2): c = 1 is "the waiting dephasing again".
  spectator_dephasing=lam     after every mid-run read, the coherence of every qubit not being read is
                              multiplied by (1 - lam) (a dephasing by the measurement of strength lam).
  twin=True                   the Z3 twin Hamiltonian in place of SU(3) in every arm: every circuit is rebuilt
                              with su3models.h1 / h2 returning the twin (PREP, WAIT, STEPS, references); the
                              analysis still compares with the SU(3) predictions.  Step circuits of the twin have
                              fewer factors and so fewer gates (costs not asserted).
The mid-run read "twice as bad" of SPEC 7 is the variant 'midread_x2' = mid_readout_factor 2 plus
mid_extra_dephasing 1.

API
---
VARIANTS, variant(name_or_dict) -> normalised dict
Device(backend, variant)                          noise model, readout matrices and channels of a variant
noise_model(backend, scale=1.0)                   Aer's model of the snapshot, scaled
stage_specs(stage, backend, lines, variant)       the logical circuits of a stage (Stage 1: 'all') as run
isa_circuit(spec, backend, line, check)           transpiled (su3isa) and scheduled with delays
exact_distribution(sched, layout, device)         the exact noisy simulator on a scheduled circuit
stage_distributions(stage, backend, variant)      {layout label: {circuit id: exact distribution}}, lines
sample_counts(dists, shots_per_layout, rng)       multinomial counts from exact distributions
rehearse(stage, snapshot, variant, shots, seed)   distributions, counts, su3analysis on the counts and on the
                                                  exact probabilities (the infinite-shot values: the bias of
                                                  the device model); writes rehearsal/<snapshot>/<variant>/
validate_against_aer(backend, cases, shots, seed) the same circuits in AerSimulator, compared with the exact
                                                  probabilities in units of the binomial standard deviation
summary_tables(results)                           plain-text tables of rehearse() outputs
Command line (stored snapshots only):
    <python> -I -B code/su3rehearse.py run [--fake FakeMarrakesh,...] [--variants faithful,...] [--stages 0,1,2]
    <python> -I -B code/su3rehearse.py validate [--fake FakeMarrakesh] [--shots 200000]
"""
from __future__ import annotations

import contextlib
import copy
import dataclasses
import json
import math
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Kraus, Operator
from qiskit.transpiler import PassManager
from qiskit_aer.noise import NoiseModel

import su3models as M
import su3circuits as C
import su3isa as I
import su3manifest as MF
import su3analysis as A
import su3quantities as Q

ROOT = os.path.dirname(_HERE)
REHEARSAL_DIR = os.path.join(ROOT, 'rehearsal')
FRAMING = ('device test rehearsal: exact noisy outcome probabilities of the circuits as exported, under the '
           'error model of a stored device snapshot (not today\'s device), analysed by su3analysis as real data '
           'would be')
SNAPSHOTS = ('FakeMarrakesh', 'FakeKingston', 'FakeAachen', 'FakeFez')
SHOTS_PER_CIRCUIT = {k: int(MF.PARAMS['shots']['per_logical_circuit']['stage%d' % k]) for k in (0, 1, 2)}
#                  (su3manifest.PARAMS, SPEC amendment 6; half on each layout)
LAYOUT_LABELS = I.LAYOUT_LABELS
BRANCH_FLOOR = 1e-18
SCHEDULER = ('qiskit_ibm_runtime.transpiler.passes.scheduling ALAPScheduleAnalysis + PadDelay with the '
             'backend target durations')

VARIANT_DEFAULTS = dict(noise=True, scale=1.0, angle_factor=1.0, mid_readout_factor=1.0, mid_extra_dephasing=0.0,
                        spectator_dephasing=0.0, twin=False)
VARIANTS = {
    'faithful': dict(),
    'ideal': dict(noise=False),
    'errors_x1.5': dict(scale=1.5),
    'angles_0.9': dict(angle_factor=0.9),
    'midread_x2': dict(mid_readout_factor=2.0, mid_extra_dephasing=1.0),
    'spectator_0.05': dict(spectator_dephasing=0.05),
    'z3_twin': dict(twin=True),
}


def variant(v):
    """Normalised variant dict (all keys of VARIANT_DEFAULTS plus 'name') from a name of VARIANTS or a dict."""
    if isinstance(v, str):
        if v not in VARIANTS:
            raise KeyError('unknown variant %r (known: %s)' % (v, ', '.join(VARIANTS)))
        d = dict(VARIANT_DEFAULTS, **VARIANTS[v])
        d['name'] = v
        return d
    d = dict(VARIANT_DEFAULTS)
    unknown = set(v) - set(VARIANT_DEFAULTS) - {'name'}
    if unknown:
        raise KeyError('unknown variant keys %s' % sorted(unknown))
    d.update(v)
    if 'name' not in d:
        d['name'] = 'custom_' + '_'.join('%s=%s' % (k, d[k]) for k in sorted(VARIANT_DEFAULTS)
                                         if d[k] != VARIANT_DEFAULTS[k]) if d != VARIANT_DEFAULTS else 'faithful'
    return d


def fake_backend(name):
    """A stored snapshot of qiskit_ibm_runtime.fake_provider by class name (offline)."""
    return I.fake_backend(name)


# ----------------------------------------------------------------------------------------------
# noise model of a snapshot (Aer's builder), optionally scaled
# ----------------------------------------------------------------------------------------------
class _TargetBackend:
    """The minimal BackendV2 face NoiseModel.from_backend reads (version, target, operation_names, dt)."""
    version = 2

    def __init__(self, target, name):
        self.target = target
        self.operation_names = list(target.operation_names)
        self.dt = target.dt
        self.name = name


def scaled_target(target, f):
    """Deep copy of a target with every instruction error times f (capped at 0.5) and T1, T2 divided by f."""
    t = copy.deepcopy(target)
    for name in t.operation_names:
        props = t[name]
        for qargs, p in props.items():
            if p is not None and p.error is not None:
                p.error = min(0.5, float(p.error) * f)
    qps = t.qubit_properties          # a fresh list of copies: modify, then assign back
    if qps:
        for qp in qps:
            if qp is None:
                continue
            if qp.t1 is not None:
                qp.t1 = qp.t1 / f
            if qp.t2 is not None:
                qp.t2 = qp.t2 / f
        t.qubit_properties = qps
        for a, b in zip(t.qubit_properties, target.qubit_properties):
            if a is not None and a.t1 is not None and abs(a.t1 * f - b.t1) > 1e-9 * b.t1:
                raise RuntimeError('scaled_target: T1 was not scaled')
    return t


_NM_CACHE = {}


def noise_model(backend, scale=1.0):
    """Aer's noise model of the snapshot (NoiseModel.from_backend, as AerSimulator.from_backend builds it);
    with scale != 1, built by the same function from scaled_target(backend.target, scale)."""
    key = (backend.name, float(scale))
    if key not in _NM_CACHE:
        if scale == 1.0:
            _NM_CACHE[key] = NoiseModel.from_backend(backend)
        else:
            _NM_CACHE[key] = NoiseModel.from_backend(_TargetBackend(scaled_target(backend.target, scale),
                                                                    backend.name + '_x%g' % scale))
    return _NM_CACHE[key]


# ----------------------------------------------------------------------------------------------
# a device described by a calibration snapshot (a JSON dict of su3devicecheck.snapshot_from_backend) in place of
# a backend object: the same Aer builder is run on a Target rebuilt from the snapshot's numbers, so Device,
# exact_distribution and the scheduler see exactly what they would read from the backend on the six recorded
# qubits and their couplers (SPEC 11.8).  Nothing above or below this block changes for a real backend object.
# ----------------------------------------------------------------------------------------------
SNAPSHOT_FORMAT = 'su3devicecheck calibration snapshot 1'


def _qargs_of(key):
    return tuple(int(v) for v in str(key).split(','))


def target_from_snapshot(snap, asymmetric_readout=False):
    """A qiskit Target holding exactly the snapshot's numbers: dt, T1, T2 (and frequency where recorded) of the
    recorded qubits, and every recorded instruction (error, duration) on its recorded qubits.  Qubits the snapshot
    does not hold get empty QubitProperties (Aer then adds no relaxation on them) and no instructions.
    asymmetric_readout=False (the rehearsal's model): the measure instruction carries only its averaged error, which
    Aer's builder applies to both kinds of readout error, as it does for a fake or real backend's target.  True: the
    snapshot's P(1|0) and P(0|1) are attached as prob_meas1_prep0 / prob_meas0_prep1, which Aer's builder reads
    (qiskit_aer/noise/device/models.py basic_device_readout_errors) in place of the averaged error; a qubit
    without both numbers keeps the averaged error."""
    from qiskit.circuit.library.standard_gates import get_standard_gate_name_mapping
    from qiskit.transpiler import InstructionProperties, QubitProperties, Target
    if snap.get('format') != SNAPSHOT_FORMAT:
        raise ValueError('not a calibration snapshot of format %r' % SNAPSHOT_FORMAT)
    n = int(snap['num_qubits'])
    qps = [QubitProperties() for _ in range(n)]
    for qs, d in snap['qubits'].items():
        qps[int(qs)] = QubitProperties(t1=d.get('t1'), t2=d.get('t2'), frequency=d.get('frequency'))
    tgt = Target(description='calibration snapshot of %s' % snap['backend'], num_qubits=n, dt=snap['dt'],
                 granularity=int(snap.get('granularity') or 1), qubit_properties=qps)
    names = get_standard_gate_name_mapping()
    for name in sorted(snap['instructions']):
        if name not in names:
            continue                 # e.g. a second measure operation or control flow: not in the rehearsal's model
        props = {}
        for key, p in snap['instructions'][name].items():
            ip = None if p is None else InstructionProperties(duration=p.get('duration'), error=p.get('error'))
            if ip is not None and name == 'measure' and asymmetric_readout:
                d = snap['qubits'].get(str(_qargs_of(key)[0]), {})
                if d.get('prob_meas1_prep0') is not None and d.get('prob_meas0_prep1') is not None:
                    ip.prob_meas1_prep0 = float(d['prob_meas1_prep0'])
                    ip.prob_meas0_prep1 = float(d['prob_meas0_prep1'])
            props[_qargs_of(key)] = ip
        tgt.add_instruction(names[name], props, name=name)
    return tgt


def backend_from_snapshot(snap, asymmetric_readout=False):
    """The BackendV2 face that Device, noise_model and the scheduler read, built from a snapshot.  Its name carries
    a hash of the snapshot (and the readout option), because noise_model caches by backend name: a snapshot must
    never be served the model of the backend it was taken from, or of another snapshot."""
    import hashlib
    h = hashlib.sha256(json.dumps(snap, sort_keys=True).encode()).hexdigest()[:16]
    name = 'snapshot of %s %s%s' % (snap['backend'], h, ' asymmetric readout' if asymmetric_readout else '')
    return _TargetBackend(target_from_snapshot(snap, asymmetric_readout), name)


def schedule(circuit, backend):
    """A transpiled (or exported and loaded) circuit scheduled as isa_circuit schedules it: ALAP with the backend's
    durations and every idle stretch filled with a delay."""
    return _scheduler(backend).run(circuit)


class Device:
    """The channels of one device variant on one snapshot."""

    def __init__(self, backend, v='faithful'):
        self.backend = backend
        self.v = variant(v)
        self.dt = backend.target.dt
        self.noisy = bool(self.v['noise'])
        self.nm = noise_model(backend, self.v['scale']) if self.noisy else None
        self.npm = self.nm._pass_manager() if self.noisy else None
        self._kraus = {}
        if self.noisy:
            relax = [p for p in self.nm._custom_noise_passes if hasattr(p, '_t2s')]
            self.t2 = list(relax[0]._t2s) if relax else None
        else:
            self.t2 = None

    # ---- channels
    def gate_kraus(self, name, qubits):
        """Kraus operators of the noise model's error on (name, physical qubits), or None."""
        if not self.noisy:
            return None
        key = (name, tuple(qubits))
        if key not in self._kraus:
            err = self.nm._local_quantum_errors.get(name, {}).get(tuple(qubits))
            if err is None:
                err = self.nm._default_quantum_errors.get(name)
            self._kraus[key] = None if err is None else [np.asarray(k) for k in Kraus(err.to_quantumchannel()).data]
        return self._kraus[key]

    def readout(self, q, mid=False):
        """2 x 2 matrix R[true][recorded] of physical qubit q (mid=True: the mid-run read of the variant)."""
        if not self.noisy:
            return np.eye(2)
        ro = self.nm._local_readout_errors.get((q,))
        if ro is None:
            ro = self.nm._default_readout_error
        R = np.eye(2) if ro is None else np.array(ro.probabilities, dtype=float)
        if mid and self.v['mid_readout_factor'] != 1.0:
            k = self.v['mid_readout_factor']
            a, b = min(0.5, R[0, 1] * k), min(0.5, R[1, 0] * k)
            R = np.array([[1 - a, a], [b, 1 - b]])
        return R

    def measure_ns(self, q):
        return I.measure_duration_ns(self.backend, q)


# ----------------------------------------------------------------------------------------------
# circuits as run
# ----------------------------------------------------------------------------------------------
@contextlib.contextmanager
def _twin_models():
    """su3models.h1 / h2 return the Z3 twin whatever they are asked (restored on exit)."""
    h1, h2 = M.h1, M.h2
    M.h1 = lambda g2, twin=False: h1(g2, True)
    M.h2 = lambda g2, twin=False: h2(g2, True)
    try:
        yield
    finally:
        M.h1, M.h2 = h1, h2


def short_angles(spec, a):
    """The logical circuit with every rx / ry / rz angle times a and every compiled wait exp(-i H t) replaced by
    exp(-i H a t).  The wait's H is taken from the spec (stage, g2, twin) and checked against the stored gate."""
    if a == 1.0:
        return spec
    qc = spec.circuit
    out = qc.copy_empty_like()
    for ins in qc.data:
        op = ins.operation
        if op.name in ('rx', 'ry', 'rz'):
            op = op.copy()
            op.params = [float(op.params[0]) * a]
        elif op.name == 'unitary' and getattr(op, 'label', None) == 'wait':
            H = (M.h1 if spec.stage == 1 else M.h2)(spec.g2, bool(spec.meta.get('twin')))
            U = M.evolve(H, spec.param)
            if np.max(np.abs(U - op.to_matrix())) > 1e-9:
                raise ValueError('%s: wait gate is not exp(-i H t) of its spec' % spec.id)
            op = UnitaryGate(M.evolve(H, a * spec.param), label='wait')
        elif op.name in ('rxx', 'ryy', 'rzz', 'rzx', 'p', 'u', 'u1', 'u2', 'u3', 'crx', 'cry', 'crz', 'cp'):
            raise ValueError('%s: unexpected parametrised gate %s' % (spec.id, op.name))
        out.append(op, ins.qubits, ins.clbits)
    return dataclasses.replace(spec, circuit=out)


def stage_specs(stage, backend, lines, v='faithful', stage1_form='all'):
    """The logical circuits of a stage as the variant runs them, with the backend's own idle delay."""
    v = variant(v)
    delay = I.idle_delay_ns(backend, lines)
    form = stage1_form if stage == 1 else 'all'
    if v['twin']:
        with _twin_models():
            specs = C.build_stage(stage, form, delay_ns=delay)
    else:
        specs = C.build_stage(stage, form, delay_ns=delay)
    if v['angle_factor'] != 1.0:
        specs = [short_angles(s, v['angle_factor']) for s in specs]
    return specs, delay


def _scheduler(backend):
    from qiskit_ibm_runtime.transpiler.passes.scheduling import ALAPScheduleAnalysis, PadDelay
    return PassManager([ALAPScheduleAnalysis(target=backend.target), PadDelay(target=backend.target)])


def isa_circuit(spec, backend, line, check=True):
    """(transpiled circuit, scheduled circuit with delays).  check: su3isa's structural and cost checks."""
    tq = I.transpile_spec(spec, backend, line, check=check)
    return tq, _scheduler(backend).run(tq)


# ----------------------------------------------------------------------------------------------
# the exact noisy simulator
# ----------------------------------------------------------------------------------------------
def _apply(t, mat, axes):
    """Apply a k-qubit matrix (little-endian over its qargs) to the tensor t on the given axes (as
    su3predict._apply)."""
    k = len(axes)
    G = mat.reshape([2] * (2 * k))
    in_axes = [axes[k - 1 - j] for j in range(k)]
    out = np.tensordot(G, t, axes=(list(range(k, 2 * k)), in_axes))
    rest = [a for a in range(t.ndim) if a not in in_axes]
    return np.moveaxis(out, list(range(t.ndim)), in_axes + rest)


def _channel(rho, kraus, qubits, n):
    """rho (tensor [2]*2n: row axes 0..n-1, column axes n..2n-1; axis of qubit q = n-1-q) -> sum K rho K^+."""
    rows = [n - 1 - q for q in qubits]
    cols = [2 * n - 1 - q for q in qubits]
    if len(kraus) == 1:
        return _apply(_apply(rho, kraus[0], rows), kraus[0].conj(), cols)
    out = None
    for K in kraus:
        term = _apply(_apply(rho, K, rows), K.conj(), cols)
        out = term if out is None else out + term
    return out


def _dephase(rho, q, c, n):
    """Multiply the coherences of qubit q by c (pure dephasing)."""
    if c >= 1.0:
        return rho
    p = (1.0 - c) / 2.0
    Z = np.diag([1.0, -1.0]).astype(complex)
    return _channel(rho, [math.sqrt(1 - p) * np.eye(2, dtype=complex), math.sqrt(p) * Z], [q], n)


def _project(rho, q, m, n):
    out = rho.copy()
    sl = [slice(None)] * (2 * n)
    sl[n - 1 - q] = 1 - m
    out[tuple(sl)] = 0.0
    sl = [slice(None)] * (2 * n)
    sl[2 * n - 1 - q] = 1 - m
    out[tuple(sl)] = 0.0
    return out


def _trace(rho, n):
    d = 2 ** n
    return float(np.real(np.trace(rho.reshape(d, d))))


def exact_distribution(sched, layout, device, with_noise_pass=True):
    """Exact joint outcome probabilities {key: p} of a scheduled ISA circuit on the physical qubits `layout`
    ([z, y] or [z, y, x]: logical q0, q1, q2) under `device` (a Device).  See the module docstring."""
    v = device.v
    circ = device.npm.run(sched) if (device.noisy and with_noise_pass and device.npm is not None) else sched
    n = len(layout)
    pmap = {int(p): k for k, p in enumerate(layout)}
    rho = np.zeros([2] * (2 * n), dtype=complex)
    rho[(0,) * (2 * n)] = 1.0
    branches = {(): rho}
    regs = {}
    for c in circ.cregs:
        regs[c.name] = c.size
    pending_mid = set()           # physical qubits read mid-run since the last flush

    def flush():
        if not pending_mid or not device.noisy:
            pending_mid.clear()
            return
        extra = v['mid_extra_dephasing']
        lam = v['spectator_dephasing']
        tau = max(device.measure_ns(q) for q in pending_mid) * 1e-9
        for k_loc, p in enumerate(layout):
            c = 1.0
            if extra and device.t2 is not None:
                c *= math.exp(-extra * tau / device.t2[int(p)]) if math.isfinite(device.t2[int(p)]) else 1.0
            if lam and int(p) not in pending_mid:
                c *= (1.0 - lam)
            if c < 1.0:
                for key in branches:
                    branches[key] = _dephase(branches[key], k_loc, c, n)
        pending_mid.clear()

    for ins in circ.data:
        op = ins.operation
        name = op.name
        phys = [circ.find_bit(q).index for q in ins.qubits]
        if name == 'barrier':
            flush()
            continue
        if not set(phys) <= set(pmap):
            if name in ('delay',) or getattr(op, '_quantum_error', None) is not None or name == 'quantum_channel':
                continue            # idle qubits outside the circuit's line: no crosstalk, ignored
            raise ValueError('%s on qubits %s outside the layout %s' % (name, phys, layout))
        loc = [pmap[p] for p in phys]
        if name in ('if_else', 'while_loop', 'for_loop', 'switch_case', 'reset', 'box') or \
                getattr(op, 'condition', None) is not None:
            raise ValueError('instruction not allowed: %s' % name)
        if name == 'measure':
            clbit = ins.clbits[0]
            loc_reg = circ.find_bit(clbit).registers[0]
            reg, idx = loc_reg[0].name, loc_reg[1]
            is_mid = reg == 'mid'
            R = device.readout(phys[0], mid=is_mid)
            new = {}
            for key, r in branches.items():
                for m in (0, 1):
                    pr = _project(r, loc[0], m, n)
                    w = _trace(pr, n)
                    if w <= BRANCH_FLOOR:
                        continue
                    for rec in (0, 1):
                        f = R[m, rec]
                        if f <= 0.0:
                            continue
                        k2 = tuple(sorted([kv for kv in key if kv[0] != (reg, idx)] + [((reg, idx), rec)]))
                        new[k2] = new[k2] + f * pr if k2 in new else f * pr
            branches = new
            if is_mid:
                pending_mid.add(phys[0])
            continue
        if pending_mid:
            flush()
        if name == 'delay':
            continue
        qe = getattr(op, '_quantum_error', None)
        if qe is not None or name == 'quantum_channel':
            kr =[np.asarray(k) for k in Kraus(qe.to_quantumchannel() if qe is not None else op).data]
            for key in branches:
                branches[key] = _channel(branches[key], kr, loc, n)
            continue
        U = Operator(op).data
        err = device.gate_kraus(name, phys)
        for key in branches:
            r = _channel(branches[key], [U], loc, n)
            if err is not None:
                r = _channel(r, err, loc, n)
            branches[key] = r
    flush()
    dist = {}
    for key, r in branches.items():
        bits = dict(key)
        parts = []
        for reg in Q.REG_ORDER:
            if reg in regs:
                parts.append('%s=%s' % (reg, ''.join(str(bits.get((reg, i), 0)) for i in range(regs[reg] - 1, -1, -1))))
        k = ' '.join(parts)
        dist[k] = dist.get(k, 0.0) + _trace(r, n)
    return dist


# ----------------------------------------------------------------------------------------------
# stages
# ----------------------------------------------------------------------------------------------
def lines_of(backend):
    return [tuple(int(q) for q in ln) for ln in I.rank_lines(backend)['lines']]


def stage_distributions(stage, backend, v='faithful', lines=None, ids=None, log=None):
    """Exact noisy distributions of every circuit of a stage (Stage 1: 'all') on both lines.
    Returns {'lines': {label: line}, 'idle_delay_ns', 'dists': {label: {id: dist}}, 'costs': {label: {id: n2}},
    'seconds'}."""
    v = variant(v)
    t0 = time.time()
    lines = lines or lines_of(backend)
    specs, delay = stage_specs(stage, backend, lines, v)
    if ids is not None:
        specs = [s for s in specs if s.id in set(ids)]
    dev = Device(backend, v)
    check = (v['angle_factor'] == 1.0 and not v['twin'])
    out = {'lines': {}, 'idle_delay_ns': delay, 'dists': {}, 'costs': {}}
    for lab, line in zip(LAYOUT_LABELS, lines):
        out['lines'][lab] = list(line)
        out['dists'][lab] = {}
        out['costs'][lab] = {}
        for s in specs:
            tq, sc = isa_circuit(s, backend, line, check=check)
            lay = I.layout_of(s, line)
            d = exact_distribution(sc, lay, dev)
            out['dists'][lab][s.id] = d
            out['costs'][lab][s.id] = I.isa_cost(tq)[0]
        if log:
            log('  %s stage %d layout %s %s: %d circuits, %.0f s' % (backend.name, stage, lab, line, len(specs),
                                                                    time.time() - t0))
    out['seconds'] = time.time() - t0
    return out


def sample_counts(dists, shots, rng):
    """{id: dist} -> {id: {key: count}}: multinomial draws of `shots` from each exact distribution."""
    out = {}
    for cid, d in dists.items():
        keys = sorted(d)
        p = np.array([max(0.0, d[k]) for k in keys])
        p = p / p.sum()
        draw = rng.multinomial(int(shots), p)
        out[cid] = {k: int(c) for k, c in zip(keys, draw) if c}
    return out


def _seed(stage, snapshot, vname, seed):
    import hashlib
    h = hashlib.sha256(('%s|%s|%d|%d' % (snapshot, vname, stage, seed)).encode()).hexdigest()
    return int(h[:12], 16)


def _scored_detail(stage, res_exact, res_shots, dists, preds, specs_by_id):
    """Per scored number: predicted, exact (infinite-shot) value, value from the sampled counts, and for step
    arms the raw (no correction), readout-corrected and reference-corrected deviations (layout averages)."""
    rows = []
    sh = {r['name']: r for r in res_shots.get('scored', [])}
    for r in res_exact.get('scored', []):
        cid, q = r['circuit'], r['quantity']
        raw_vals = []
        for lab, dd in dists.items():
            raw_vals.append(Q.quantities(specs_by_id[cid], dd[cid]).get(q))
        raw = float(np.mean(raw_vals)) if all(x is not None for x in raw_vals) else None
        row = {'name': r['name'], 'predicted': r['predicted'], 'exact_value': r['average'],
               'exact_deviation': r['difference'], 'raw_deviation': None if raw is None else raw - r['predicted'],
               'sampled_value': sh.get(r['name'], {}).get('average'),
               'sampled_deviation': sh.get(r['name'], {}).get('difference'),
               'sampled_bootstrap_sd': (sh.get(r['name'], {}).get('bootstrap_sd') or {}).get('average')}
        if r.get('reference'):
            rc = [v['readout_corrected'] for v in r['reference'].values() if v]
            refm = [v['reference_measured'] for v in r['reference'].values() if v]
            row['readout_corrected_deviation'] = (float(np.mean(rc)) - r['predicted']) if rc and all(
                x is not None for x in rc) else None
            row['reference_measured'] = refm
            row['reference_predicted'] = [v['reference_predicted'] for v in r['reference'].values() if v][0]
            row['reference_corrected_deviation'] = r['difference']
        rows.append(row)
    return rows


class _SpecLite:
    """What su3quantities reads, from a stored prediction entry (as su3analysis.SpecView)."""

    def __init__(self, cid, stage, e):
        self.id, self.stage, self.arm, self.basis = cid, stage, e['arm'], e.get('basis', 'z')
        self.registers = {r: int(e['registers'][r]) for r in Q.REG_ORDER if r in e['registers']}
        self.meta = {k: v for k, v in e['meta'].items() if v is not None}
        self.quantities = tuple(e.get('scored_quantities', ()))


def _stage0_summary(res):
    ro = {}
    for r in res['readout_checks']:
        ro.setdefault(r['layout'], {})[r['bit']] = {'e0': r['e0'], 'e1': r['e1']}
    spect = {}
    for row in res['stage0_rows']:
        if row['quantity'] == 'neighbour_coherence':
            spect[row['circuit']] = {'predicted': row['predicted'], 'raw': row['measured_raw'],
                                     'readout_corrected': row['readout_corrected']}
    return {'verdict': res['verdict'], 'rule': res['rule'], 'consequences': res['consequences'],
            'readout': ro, 'repeat_agreement': res['repeat_agreement'], 'spectator': spect,
            'failed_decodes': res['rule'].get('failed_decodes')}


def rehearse(stage, snapshot, v='faithful', shots=None, seed=20261202, out_root=REHEARSAL_DIR, nboot=100,
             write=True, log=None, lines=None, z3=True):
    """Noisy rehearsal of one stage on one snapshot under one device variant.
    shots: per logical circuit (half on each layout); default SHOTS_PER_CIRCUIT[stage].
    Returns a dict: exact distributions, counts, the su3analysis result on the counts ('result') and on the exact
    probabilities ('exact_result', infinite shots), a scored detail table and a summary.  With write=True it
    writes <out_root>/<snapshot>/<variant>/stage<k>_counts.json, stage<k>_result.json, stage<k>_exact.json and
    stage<k>_table.txt (Stage 1 also stage1_recorded_result.json: the same data analysed in the recorded form).
    z3: the analysis of the sampled counts (looked form) carries su3analysis's Z3 comparison (SPEC amendment 7,
    reported without a verdict); the exact and recorded-form analyses leave it out (it takes tens of seconds)."""
    v = variant(v)
    be = fake_backend(snapshot) if isinstance(snapshot, str) else snapshot
    snap = be.name if not isinstance(snapshot, str) else snapshot
    shots = int(shots or SHOTS_PER_CIRCUIT[stage])
    per_layout = shots // 2
    sd = stage_distributions(stage, be, v, lines=lines, log=log)
    rng = np.random.default_rng(_seed(stage, snap, v['name'], seed))
    counts = {lab: sample_counts(d, per_layout, rng) for lab, d in sd['dists'].items()}
    preds = A.load_predictions(stage)
    forms = ['look', 'recorded'] if stage == 1 else [None]
    out = {'framing': FRAMING, 'stage': stage, 'snapshot': snap, 'variant': v, 'shots_per_circuit': shots,
           'shots_per_layout': per_layout, 'seed': seed, 'lines': sd['lines'], 'idle_delay_ns': sd['idle_delay_ns'],
           'scheduler': SCHEDULER, 'seconds_simulation': sd['seconds'], 'two_qubit_costs': sd['costs']}
    specs_by_id = {cid: _SpecLite(cid, stage, e) for cid, e in preds['circuits'].items()}
    phys = {lab: sd['lines'][lab] for lab in sd['lines']}
    for form in forms:
        params = {'nboot': nboot}
        if form:
            params['stage1_variant'] = form
        data_s = A.make_data(stage, {lab: {'counts': counts[lab], 'physical_qubits': phys[lab]} for lab in counts},
                             variant=form)
        data_x = A.make_data(stage, {lab: {'counts': sd['dists'][lab], 'physical_qubits': phys[lab]}
                                     for lab in counts}, variant=form)
        res_s = A.analyze_stage(stage, data_s, preds, dict(params, z3_comparison=bool(z3 and form in (None, 'look'))))
        res_x = A.analyze_stage(stage, data_x, preds, dict(params, nboot=0, z3_comparison=False))
        tag = '' if form in (None, 'look') else '_' + form
        out['result' + tag] = res_s
        out['exact_result' + tag] = res_x
        if stage != 0:
            out['detail' + tag] = _scored_detail(stage, res_x, res_s, sd['dists'], preds, specs_by_id)
    out['counts'] = counts
    out['distributions'] = sd['dists']
    out['summary'] = summarise(out)
    if write:
        folder = os.path.join(out_root, snap, v['name'])
        os.makedirs(folder, exist_ok=True)
        _dump(os.path.join(folder, 'stage%d_counts.json' % stage),
              dict(framing=FRAMING, stage=stage, snapshot=snap, variant=v, shots_per_layout=per_layout,
                   seed=seed, data=A.make_data(stage, {lab: {'counts': counts[lab], 'physical_qubits': phys[lab]}
                                                      for lab in counts})))
        _dump(os.path.join(folder, 'stage%d_exact.json' % stage),
              dict(framing=FRAMING, stage=stage, snapshot=snap, variant=v, lines=sd['lines'],
                   idle_delay_ns=sd['idle_delay_ns'], scheduler=SCHEDULER, two_qubit_costs=sd['costs'],
                   distributions=sd['dists'], exact_result=out['exact_result'], summary=out['summary'],
                   **({'exact_result_recorded': out['exact_result_recorded']} if stage == 1 else {})))
        _dump(os.path.join(folder, 'stage%d_result.json' % stage),
              dict(rehearsal=dict(snapshot=snap, variant=v, shots_per_layout=per_layout, seed=seed,
                                  lines=sd['lines']), result=out['result'], summary=out['summary']))
        if stage == 1:
            _dump(os.path.join(folder, 'stage1_recorded_result.json'),
                  dict(rehearsal=dict(snapshot=snap, variant=v, shots_per_layout=per_layout, seed=seed,
                                      lines=sd['lines']), result=out['result_recorded']))
        with open(os.path.join(folder, 'stage%d_table.txt' % stage), 'w') as f:
            f.write(summary_tables([out]))
            f.write('\n\n==== su3analysis on the sampled counts ====\n')
            f.write(A.format_result(out['result']))
            f.write('\n')
    return out


def _dump(path, obj):
    with open(path, 'w') as f:
        json.dump(A._clean(obj), f, indent=1, allow_nan=False)
        f.write('\n')


def summarise(out):
    """The numbers asked of a rehearsal, from rehearse()'s output."""
    stage = out['stage']
    s = {'stage': stage, 'snapshot': out['snapshot'], 'variant': out['variant']['name'], 'lines': out['lines']}
    if stage == 0:
        s['sampled'] = _stage0_summary(out['result'])
        s['exact'] = _stage0_summary(out['exact_result'])
        return s
    for tag in ([''] + (['_recorded'] if stage == 1 else [])):
        rs, rx = out['result' + tag], out['exact_result' + tag]
        det = out['detail' + tag]
        steps = [r for r in det if 'reference_corrected_deviation' in r]
        s['form' + tag if tag else 'look'] = {
            'verdict_sampled': rs['verdict'], 'D_sampled': rs['rule']['D'], 'worst_sampled': rs['rule']['worst'],
            'verdict_exact': rx['verdict'], 'D_exact': rx['rule']['D'], 'worst_exact': rx['rule']['worst'],
            'missing': rs['rule']['missing'], 'tau': rs['rule']['tau'],
            'step_arms': [{k: r.get(k) for k in ('name', 'predicted', 'raw_deviation', 'readout_corrected_deviation',
                                                 'reference_corrected_deviation', 'reference_measured',
                                                 'reference_predicted')} for r in steps],
            'max_abs_raw_step': max((abs(r['raw_deviation']) for r in steps if r['raw_deviation'] is not None),
                                    default=None),
            'max_abs_readout_corrected_step': max((abs(r['readout_corrected_deviation']) for r in steps
                                                   if r.get('readout_corrected_deviation') is not None), default=None),
            'max_abs_reference_corrected_step': max((abs(r['reference_corrected_deviation']) for r in steps
                                                     if r['reference_corrected_deviation'] is not None), default=None),
            'max_abs_exact_nonstep': max((abs(r['exact_deviation']) for r in det
                                          if 'reference_corrected_deviation' not in r and r['exact_deviation'] is not None),
                                         default=None),
            'twin_max_abs_difference_exact': rx['comparisons'].get('twin_max_abs_difference'),
            'z3_comparison_sampled': _z3_brief(rs.get('z3_comparison')),
        }
    return s


def _z3_brief(z):
    """The few numbers of an su3analysis Z3 comparison (reported, no verdict) kept in a summary."""
    if not z:
        return None
    if z.get('error'):
        return {'error': z['error']}
    return {k: {'e': f['best_z3']['e'], 'x': f['best_z3']['x'],
                'best_z3_max_difference': f['best_z3']['max_difference_from_measured'],
                'su3_max_difference': f['su3']['max_difference_from_measured'],
                'twin_max_difference': f['twin_same_couplings']['max_difference_from_measured'], 'n': f['n']}
            for k, f in sorted((z.get('fits') or {}).items())}


def _f(x, d=4):
    if x is None:
        return '--'
    if isinstance(x, (int, float)):
        return '%.*f' % (d, x)
    return str(x)


def summary_tables(outs):
    """Plain-text tables of a list of rehearse() outputs."""
    L = []
    for o in outs:
        s = o['summary']
        L.append('== %s, %s, stage %d; lines %s; %d shots per layout per circuit; idle delay %s ns' % (
            s['snapshot'], s['variant'], s['stage'], o['lines'], o['shots_per_layout'], o['idle_delay_ns']))
        L.append('   ' + FRAMING)
        if s['stage'] == 0:
            for kind in ('exact', 'sampled'):
                z = s[kind]
                L.append('  [%s] verdict %s; consequences: stage1 %s, stage2 looked arms %s, randomisation %s' % (
                    kind, z['verdict'], z['consequences']['stage1_variant'], z['consequences']['stage2_looked_arms'],
                    z['consequences']['gate_randomisation']))
                for lay, ro in z['readout'].items():
                    L.append('    layout %s readout e0/e1: %s' % (lay, ', '.join(
                        '%s %s/%s' % (b, _f(e['e0']), _f(e['e1'])) for b, e in ro.items())))
                for lay, ag in z['repeat_agreement'].items():
                    L.append('    layout %s repeat agreement: q0 %s (prep0 %s, prep1 %s), q1 %s (prep0 %s, prep1 %s)' % (
                        lay, _f(ag['q0']), _f(ag['q0_by_prepared'][0]), _f(ag['q0_by_prepared'][1]),
                        _f(ag['q1']), _f(ag['q1_by_prepared'][0]), _f(ag['q1_by_prepared'][1])))
                for cid, sp in z['spectator'].items():
                    L.append('    %s neighbour coherence: predicted %s; raw %s; readout-corrected %s' % (
                        cid, _f(sp['predicted']), ', '.join('%s %s' % (k, _f(v)) for k, v in sp['raw'].items()),
                        ', '.join('%s %s' % (k, _f(v)) for k, v in sp['readout_corrected'].items())))
                if z['failed_decodes']:
                    L.append('    failed decodes: %s' % ', '.join(z['failed_decodes']))
            continue
        for form in ('look', 'form_recorded'):
            if form not in s:
                continue
            z = s[form]
            L.append('  [%s] exact (infinite shots): D = %s (%s), %s at tau %s;  sampled: D = %s (%s), %s' % (
                'look' if form == 'look' else 'recorded', _f(z['D_exact']), z['worst_exact'], z['verdict_exact'],
                _f(z['tau'], 3), _f(z['D_sampled']), z['worst_sampled'], z['verdict_sampled']))
            zb = z.get('z3_comparison_sampled')
            if zb and not zb.get('error'):
                for key, f in zb.items():
                    L.append('    Z3 comparison of the sampled numbers (reported, no verdict) %s: best Z3 (e %.4f, x %+.4f) '
                             'within %s; SU(3) within %s; twin within %s' % (
                                 key, f['e'], f['x'], _f(f['best_z3_max_difference']), _f(f['su3_max_difference']),
                                 _f(f['twin_max_difference'])))
            L.append('    step arms: largest |deviation| raw %s, readout-corrected %s, reference-corrected %s; '
                     'largest exact |deviation| of the other scored numbers %s' % (
                         _f(z['max_abs_raw_step']), _f(z['max_abs_readout_corrected_step']),
                         _f(z['max_abs_reference_corrected_step']), _f(z['max_abs_exact_nonstep'])))
            for r in z['step_arms']:
                L.append('      %-42s pred %s  raw %s  readout-corr %s  ref-corr %s  (ref measured %s, predicted %s)' % (
                    r['name'], _f(r['predicted']), _f(r['raw_deviation']), _f(r['readout_corrected_deviation']),
                    _f(r['reference_corrected_deviation']),
                    '/'.join(_f(x) for x in (r['reference_measured'] or [])), _f(r['reference_predicted'])))
        det = o.get('detail') or []
        if det:
            L.append('    scored numbers (look form): predicted, exact value, exact deviation, sampled deviation, bootstrap sd')
            for r in det:
                L.append('      %-46s %s %s %+.4f %s %s' % (r['name'], _f(r['predicted']), _f(r['exact_value']),
                                                         r['exact_deviation'] if r['exact_deviation'] is not None else float('nan'),
                                                         _f(r['sampled_deviation']), _f(r['sampled_bootstrap_sd'])))
    return '\n'.join(L) + '\n'


# ----------------------------------------------------------------------------------------------
# validation against Aer
# ----------------------------------------------------------------------------------------------
VALIDATION_CASES = {
    0: ('s0_spect_0', 's0_spect_1', 's0_mcm_prep1_1', 's0_mcm_flip_0', 's0_known_b', 's0_cal_fin1'),
    1: ('s1_g100_L_t01250', 's1_g100_Lstep_n04', 's1_g100_I_t01000', 's1_g150_refL_n04', 's1_g100_Lrec_t02000'),
    2: ('s2_g200_T_t10000', 's2_g200_M', 's2_g200_Nstepx_n04', 's2_g200_I', 's2_g150_refNz_n04'),
}


def validate_against_aer(backend, cases=None, shots=200000, seed=7, layouts=('A',), log=None):
    """Run each case in AerSimulator.from_backend(backend, method='density_matrix') on the same scheduled ISA
    circuit (real mid-run measurement, delays from the schedule, Aer's own relaxation pass) and compare with
    exact_distribution.  Returns rows: id, layout, shots, max |p_aer - p_exact|, max |z| (binomial sd of the
    exact p), chi2 and its degrees of freedom (outcomes with expected count >= 5)."""
    from qiskit_aer import AerSimulator
    cases = cases or VALIDATION_CASES
    lines = lines_of(backend)
    dev = Device(backend, 'faithful')
    sim = AerSimulator.from_backend(backend, method='density_matrix', seed_simulator=seed)
    rows = []
    for stage, ids in cases.items():
        specs, _ = stage_specs(stage, backend, lines, 'faithful')
        byid = {s.id: s for s in specs}
        for cid in ids:
            s = byid[cid]
            for lab in layouts:
                line = lines[LAYOUT_LABELS.index(lab)]
                t0 = time.time()
                tq, sc = isa_circuit(s, backend, line)
                d = exact_distribution(sc, I.layout_of(s, line), dev)
                raw = sim.run(sc, shots=shots).result().get_counts()
                cnt = A.counts_from_joined(raw, [c.name for c in sc.cregs])
                keys = sorted(set(d) | set(cnt))
                zmax, dmax, chi2, dof = 0.0, 0.0, 0.0, 0
                for k in keys:
                    p = max(d.get(k, 0.0), 0.0)
                    f = cnt.get(k, 0) / shots
                    dmax = max(dmax, abs(f - p))
                    sdv = math.sqrt(max(p * (1 - p), 1e-300) / shots)
                    if p * shots >= 5:
                        zmax = max(zmax, abs(f - p) / sdv)
                        chi2 += (cnt.get(k, 0) - p * shots) ** 2 / (p * shots)
                        dof += 1
                    elif cnt.get(k, 0) > 0 and p * shots < 1e-3:
                        zmax = max(zmax, float('inf'))
                rows.append(dict(id=cid, stage=stage, layout=lab, line=list(line), shots=shots,
                                 max_abs_diff=dmax, max_abs_z=zmax, chi2=chi2, dof=max(dof - 1, 0),
                                 n_outcomes=len(keys), seconds=time.time() - t0))
                if log:
                    log('  %s %s: max|diff| %.5f, max|z| %.2f, chi2 %.1f / %d (%.0f s)' % (
                        cid, lab, dmax, zmax, chi2, max(dof - 1, 0), time.time() - t0))
    return rows


# ----------------------------------------------------------------------------------------------
# Stage 0: repeat agreement over every admissible line of a snapshot
# ----------------------------------------------------------------------------------------------
def model_agreement(e0, e1):
    """Repeat agreement of a look in this model (mean over the two preparations) for a qubit whose read
    has P(1|0) = e0 and P(0|1) = e1, the mid-run and the final read alike: ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2.
    Exact in Aer's model up to the x gate's own error in the prep-1 circuit (about 2e-4)."""
    return ((1 - e0) ** 2 + e0 ** 2 + (1 - e1) ** 2 + e1 ** 2) / 2


def stage0_line_study(backend, threshold=0.95):
    """For every path of the ranking that meets the readout and coupler limits (SPEC 6), the model's repeat
    agreement on y (q1) and z (q0) from the snapshot's readout errors, and how many paths would fire the
    Stage 0 consequences at `threshold`; also the readout error at which a qubit's agreement reaches it."""
    rk = I.rank_lines(backend)
    nm = noise_model(backend)
    rows = []
    for r in rk['table']:
        if r['excluded']:
            continue
        x, y, z = r['line']
        ag = {}
        for lab, q in (('q1', y), ('q0', z)):
            P = np.array(nm._local_readout_errors[(q,)].probabilities)
            ag[lab] = model_agreement(P[0, 1], P[1, 0])
        rows.append(dict(rank=r['rank'], line=r['line'], agreement=ag, fires_q1=ag['q1'] < threshold,
                         fires_any=min(ag.values()) < threshold))
    e_star = (1 - math.sqrt(2 * threshold - 1)) / 2        # (1-e)^2 + e^2 = threshold
    return dict(backend=backend.name, threshold=threshold, n_admissible=len(rows),
                n_fire_q1=sum(r['fires_q1'] for r in rows), n_fire_any=sum(r['fires_any'] for r in rows),
                readout_error_at_threshold=e_star,
                min_agreement=min((min(r['agreement'].values()) for r in rows), default=None),
                chosen=[r for r in rows if r['line'] in (rk['best']['line'], (rk['second'] or {}).get('line'))],
                rows=rows)


def collect(out_root=REHEARSAL_DIR, variant_name='faithful', snapshots=None):
    """Read the summaries written by rehearse() for one variant and write summary_<variant>.json / .txt."""
    snapshots = snapshots or [d for d in sorted(os.listdir(out_root)) if os.path.isdir(os.path.join(out_root, d))]
    rows, text = [], []
    for snap in snapshots:
        for st in (0, 1, 2):
            p = os.path.join(out_root, snap, variant_name, 'stage%d_exact.json' % st)
            if not os.path.exists(p):
                continue
            with open(p) as f:
                doc = json.load(f)
            s = doc['summary']
            rows.append(s)
            with open(os.path.join(out_root, snap, variant_name, 'stage%d_table.txt' % st)) as f:
                t = f.read()
            text.append(t.split('\n\n==== su3analysis')[0])
    _dump(os.path.join(out_root, 'summary_%s.json' % variant_name), dict(framing=FRAMING, variant=variant_name,
                                                                         summaries=rows))
    with open(os.path.join(out_root, 'summary_%s.txt' % variant_name), 'w') as f:
        f.write('\n'.join(text))
    return rows


# ----------------------------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------------------------
def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='noisy rehearsal on stored snapshots (offline)')
    ap.add_argument('cmd', choices=('run', 'validate', 'collect', 'stage0-lines'))
    ap.add_argument('--fake', default=','.join(SNAPSHOTS[:3]))
    ap.add_argument('--variants', default='faithful')
    ap.add_argument('--stages', default='0,1,2')
    ap.add_argument('--shots', type=int, default=None)
    ap.add_argument('--nboot', type=int, default=100)
    ap.add_argument('--seed', type=int, default=20261202)
    ap.add_argument('--out', default=REHEARSAL_DIR)
    ap.add_argument('--no-z3', action='store_true', help='leave the Z3 comparison out of the sampled analysis')
    a = ap.parse_args(argv)
    log = lambda m: print(m, flush=True)  # noqa: E731
    if a.cmd == 'collect':
        for vn in a.variants.split(','):
            rows = collect(a.out, vn)
            log('summary_%s: %d stage summaries' % (vn, len(rows)))
        return 0
    if a.cmd == 'stage0-lines':
        res = []
        for name in a.fake.split(','):
            st = stage0_line_study(fake_backend(name))
            res.append(st)
            log('%s: %d admissible paths, agreement below %.2f on q1: %d, on q0 or q1: %d; lowest %.4f; readout '
                'error at the threshold %.4f; chosen lines %s' % (
                    name, st['n_admissible'], st['threshold'], st['n_fire_q1'], st['n_fire_any'], st['min_agreement'],
                    st['readout_error_at_threshold'],
                    ['%s q0 %.4f q1 %.4f' % (r['line'], r['agreement']['q0'], r['agreement']['q1']) for r in st['chosen']]))
        os.makedirs(a.out, exist_ok=True)
        _dump(os.path.join(a.out, 'stage0_agreement_lines.json'),
              dict(framing=FRAMING, note=model_agreement.__doc__, studies=res))
        return 0
    if a.cmd == 'validate':
        allrows = []
        for name in a.fake.split(','):
            be = fake_backend(name)
            log('validation against Aer on %s' % name)
            allrows += [dict(r, snapshot=name) for r in validate_against_aer(be, shots=a.shots or 200000, log=log)]
        os.makedirs(a.out, exist_ok=True)
        _dump(os.path.join(a.out, 'validation_aer.json'),
              dict(framing=FRAMING, scheduler=SCHEDULER, method='AerSimulator.from_backend(method=density_matrix)',
                   rows=allrows))
        return 0
    outs = []
    for name in a.fake.split(','):
        for vn in a.variants.split(','):
            for st in (int(x) for x in a.stages.split(',')):
                log('rehearse %s %s stage %d' % (name, vn, st))
                o = rehearse(st, name, vn, shots=a.shots, seed=a.seed, out_root=a.out, nboot=a.nboot, log=log,
                             z3=not a.no_z3)
                outs.append(o)
                log(summary_tables([o]))
    return 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
