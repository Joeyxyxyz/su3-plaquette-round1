"""su3predict.py -- exact predictions for the circuits of su3circuits as built (no sampling), and the
numbers (scored and reported) computed from any joint outcome distribution.

Simulator: the state vector on the circuit's qubits is evolved instruction by instruction with each
gate's exact matrix (qiskit Operator of the instruction); a measurement splits every branch into its
two projections (projective measurement by branching), records the bit in its classical bit, and
keeps both branches with their weights; delays are the identity; barriers are ignored; the global
phase is irrelevant.  Anything else (reset, classical control) is refused.

Outcome key format (KEY_FORMAT): 'mid=<bits> fin=<bits> rec=<bits>', registers present in the circuit
only, always in the order mid, fin, rec, separated by one space; each register written most
significant bit first, as qiskit prints a register: 'fin=10' means fin[1] = 1 (q1) and fin[0] = 0 (q0),
so the fin string of Stages 1 and 2 is the code word in binary.  Stage 2 'mid=01' means mid[1] = q1 = 0,
mid[0] = q0 = 1 (P2).

The numbers of a distribution (parse_key, bit, quantities, scored_values and their helpers, the key
format and every quantity name) are in su3quantities.py, which imports no qiskit; they are re-exported
here so that `su3predict.quantities` etc. keep working.

Stored files (write_all): predictions_stage<k>.json and circuit_list.json.  Every circuit entry carries
its registers ({name: size}) and its meta (calibration, expected, qubit, prepared, neighbour, twin,
variant), so the pre-registered JSON alone is enough to analyse.  The logical hashes (qpy_sha256) are those
of the circuits built with the default idle delay (LOGICAL_HASH_NOTE); a pre-registration pins the
hashes of the exported circuits for the named backend.
"""
from __future__ import annotations

import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np
from qiskit.quantum_info import Operator

import su3models as M
import su3circuits as C
import su3manifest as MF
# The numbers of a distribution live in su3quantities (no qiskit); re-exported here unchanged.
from su3quantities import (KEY_FORMAT, REG_ORDER, parse_key, bit, quantities, scored_values,  # noqa: F401
                           _items, _ratio, _marginals, _stage0, _stage1, _stage2)

BRANCH_FLOOR = 1e-30     # branches below this weight are dropped by the simulator
JSON_FLOOR = 1e-15       # outcomes below this weight are not written to the JSON files
CODE_FILES = ('su3models.py', 'su3circuits.py', 'su3predict.py', 'su3manifest.py', 'su3quantities.py')
META_KEYS = ('calibration', 'expected', 'qubit', 'prepared', 'neighbour', 'twin', 'variant')
LOGICAL_HASH_NOTE = ('qpy_sha256 is the sha256 of the logical circuit (QPY, this qiskit version) built with the '
                     'default idle delay of %d ns; only the idle arms (I) depend on the delay, and their logical '
                     'hashes differ for another delay while no prediction changes.  A pre-registration pins the '
                     'hashes of the exported circuits for the named backend (isa/<backend>/index_stage<k>.json, '
                     'built with that backend\'s own delay; see su3manifest.pinned_hashes).' % C.DEFAULT_DELAY_NS)


# ----------------------------------------------------------------------------------------------
# exact simulator
# ----------------------------------------------------------------------------------------------
def _apply(psi, mat, axes):
    """Apply a k-qubit matrix (little-endian over its qargs) to psi (tensor, axis of qubit q = n-1-q)."""
    k = len(axes)
    G = mat.reshape([2] * (2 * k))
    # G's input axes k..2k-1 correspond to qargs[k-1], ..., qargs[0]
    in_axes = [axes[k - 1 - j] for j in range(k)]
    out = np.tensordot(G, psi, axes=(list(range(k, 2 * k)), in_axes))
    # out axes: qargs[k-1], ..., qargs[0], then the remaining psi axes in order
    rest = [a for a in range(psi.ndim) if a not in in_axes]
    order = in_axes + rest
    return np.moveaxis(out, list(range(psi.ndim)), order)


def simulate(qc):
    """Exact joint distribution {key: probability} of a circuit's classical registers."""
    n = qc.num_qubits
    psi0 = np.zeros([2] * n, dtype=complex)
    psi0[(0,) * n] = 1.0
    branches = [(psi0, {})]
    regs = [c for name in REG_ORDER for c in qc.cregs if c.name == name]
    if len(regs) != len(qc.cregs):
        raise ValueError('unexpected classical register names')
    for ins in qc.data:
        op = ins.operation
        name = op.name
        if name == 'barrier' or name == 'delay':
            continue
        if getattr(op, 'condition', None) is not None or name in ('if_else', 'while_loop', 'for_loop',
                                                                   'switch_case', 'reset', 'box'):
            raise ValueError('instruction not allowed: %s' % name)
        qidx = [qc.find_bit(q).index for q in ins.qubits]
        axes = [n - 1 - q for q in qidx]
        if name == 'measure':
            cl = ins.clbits[0]
            new = []
            for psi, bits in branches:
                for v in (0, 1):
                    sl = [slice(None)] * n
                    sl[axes[0]] = 1 - v
                    phi = psi.copy()
                    phi[tuple(sl)] = 0.0
                    w = float(np.real(np.vdot(phi, phi)))
                    if w > BRANCH_FLOOR:
                        b = dict(bits)
                        b[cl] = v
                        new.append((phi, b))
            branches = new
            continue
        mat = Operator(op).data
        branches = [(_apply(psi, mat, axes), bits) for psi, bits in branches]
    dist = {}
    for psi, bits in branches:
        parts = []
        for reg in regs:
            s = ''.join(str(bits.get(reg[i], 0)) for i in range(reg.size - 1, -1, -1))
            parts.append('%s=%s' % (reg.name, s))
        key = ' '.join(parts)
        dist[key] = dist.get(key, 0.0) + float(np.real(np.vdot(psi, psi)))
    return dist


# ----------------------------------------------------------------------------------------------
# output
# ----------------------------------------------------------------------------------------------
def predict(spec):
    dist = simulate(spec.circuit)
    return dist, quantities(spec, dist)


def _code_hashes():
    here = os.path.dirname(os.path.abspath(__file__))
    return {f: MF.sha256_file(os.path.join(here, f)) for f in CODE_FILES}


def entry_meta(spec):
    """The meta a stored entry carries (META_KEYS): calibration and twin as booleans, variant and expected
    (None where not applicable), qubit / prepared / neighbour only where the circuit has them (Stage 0)."""
    m = spec.meta
    out = dict(calibration=bool(m.get('calibration')), twin=bool(m.get('twin')), variant=m.get('variant'),
               expected=m.get('expected'))
    for k in ('qubit', 'prepared', 'neighbour'):
        if m.get(k) is not None:
            out[k] = int(m[k])
    return out


def circuit_entry(spec, h=None):
    n2, nu = C.two_qubit_counts(spec.circuit)
    meta = entry_meta(spec)
    return dict(id=spec.id, stage=spec.stage, arm=spec.arm, g2=spec.g2, param=spec.param, basis=spec.basis,
                scored=spec.scored, scored_quantities=list(spec.quantities), registers=spec.registers,
                n_qubits=spec.n_qubits, variant=meta['variant'], twin=meta['twin'],
                calibration=meta['calibration'], meta=meta,
                two_qubit_gates_logical=n2, two_qubit_unitary_blocks=nu,
                delay_ns=spec.meta.get('delay_ns'), expected=meta['expected'],
                qpy_sha256=h if h is not None else C.circuit_hash(spec.circuit))


def write_all(folder):
    """Write predictions_stage0.json, predictions_stage1.json (both forms of Stage 1),
    predictions_stage2.json and circuit_list.json into `folder`.  Returns the paths."""
    os.makedirs(folder, exist_ok=True)
    common = dict(key_format=KEY_FORMAT, json_floor=JSON_FLOOR, software=MF.software_versions(),
                  parameter_sha256=MF.parameter_hash(), code_sha256=_code_hashes(),
                  framing='device test: exact outcome distributions of the circuits as built',
                  logical_hash_delay_ns=C.DEFAULT_DELAY_NS, logical_hash_note=LOGICAL_HASH_NOTE)
    paths = []
    clist = []
    for stage in (0, 1, 2):
        specs = C.build_stage(stage, 'all')
        circuits = {}
        for s in specs:
            dist, q = predict(s)
            h = C.circuit_hash(s.circuit)
            circuits[s.id] = dict(qpy_sha256=h, arm=s.arm, g2=s.g2, param=s.param, basis=s.basis,
                                  scored=s.scored, scored_quantities=list(s.quantities),
                                  registers=s.registers, meta=entry_meta(s), delay_ns=s.meta.get('delay_ns'),
                                  distribution={k: v for k, v in sorted(dist.items()) if v >= JSON_FLOOR},
                                  quantities=q)
            clist.append(circuit_entry(s, h))
        doc = dict(stage=stage, n_circuits=len(specs), scored_names=MF.scored_names(stage), **common,
                   circuits=circuits)
        if stage == 1:
            doc['scored_names_recorded'] = MF.scored_names(1, 'recorded')
        p = os.path.join(folder, 'predictions_stage%d.json' % stage)
        with open(p, 'w') as f:
            json.dump(doc, f, indent=1, allow_nan=False)
            f.write('\n')
        paths.append(p)
    p = os.path.join(folder, 'circuit_list.json')
    with open(p, 'w') as f:
        json.dump(dict(**common, n_circuits=len(clist), circuits=clist), f, indent=1, allow_nan=False)
        f.write('\n')
    paths.append(p)
    return paths


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'predictions')
    for p in write_all(out):
        print('wrote', p)
