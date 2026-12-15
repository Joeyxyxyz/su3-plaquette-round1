"""export_independent.py -- a second, separately written check of the exported circuits (SPEC 11.11).

    <python> -I -B checks/export_independent.py <package folder> <backend folder name> [--json <out.json>]
    e.g.  checks/export_independent.py . fake_marrakesh        (exit status 0 only if every check passes)

Taken from an independent reviewer's own parser and branching simulator (package review 1, circuits end to end,
scripts/qasm_sim.py) and tightened.  It reads the OpenQASM 3 text of every file of isa/<backend folder>/ with its
own line parser and simulates it with its own numpy state vector; it imports nothing of the package's code (not
su3predict, su3rehearse, su3models, su3circuits, su3quantities, nor qiskit), and reads only the export index
files, the exported files and predictions/predictions_stage<k>.json.  Every arm is a device test: the predicted
distribution is what a perfect device gives for the circuit.

For the export folder as a whole:
  inventory  nothing in isa/<backend folder>/ but index_stage<k>.json, index_stage<k>.sha256 and the folders
             stage<k>/ (k = 0, 1, 2); inside stage<k>/ only the files the index lists (SPEC 12.14)
For every stage k in 0, 1, 2:
  index      index_stage<k>.json has the sha256 recorded in index_stage<k>.sha256; it names this backend (the
             folder's name) and stage k, optimisation level 1, the compiler seed 2026, exactly the six candidate
             lines of round 2, labelled A to F (N_LINES and LAYOUTS below: this check's own constants, written from
             the round 2 design, never read from the index it checks), each of three distinct qubits, no two with a
             qubit in common (SPEC 13.12, pairwise), n_circuits and n_files that fit its entries; every
             circuit id of predictions_stage<k>.json is in the index on each of the six layouts A to F once, and
             nothing else is;
             every listed file exists; each entry's scored flag is the prediction's, and its logical hash too
             (except an idle control exported with another idle length than the predictions' own)
  idle       the idle length: idle_delay_ns = idle_delay_dt x dt_ns in both places of the index, and
             idle_delay_dt is the longest measurement length of the model qubits of the six lines (from the
             index's durations), rounded up to whole dt (at most 15 dt more, for a backend's granularity); an
             idle control's entry records that length, every other entry none
  sha256     each file's sha256 equals its index entry
  placement  the entry's line is the index's line of its layout; q1 on the middle qubit y, q0 on z, the spare on
             x (physical_qubits of the entry, which places the spare exactly in Stage 0 and the recorded
             circuits); no instruction, barrier or delay touches any other qubit; every
             final read fin[0] is of z and fin[1] of y, rec[0] of x; mid bits: Stage 1 mid[0] of y, Stage 2
             mid[0] of z and mid[1] of y, Stage 0 the qubit the circuit's name says (mcm_*_0 and spect_0: z,
             mcm_*_1 and spect_1: y; known_a and known_b: z, as built; no look in the others)
  spare      no instruction at all (gate, read, delay or barrier) on the spare x outside Stage 0 and the
             recorded circuits (ids containing "rec")
  reads      every classical bit declared is measured exactly once
  delays     a delay only in the idle controls (arm I), there exactly the index's idle length, once on each of
             the two model qubits and nowhere else (SPEC 12.14), and on each of them the first operation after the
             preparation block (the stretch that holds PREP's cz and ends at a barrier) (SPEC 13.12)
  header     every file begins with exactly the two lines the package's export writes, HEADER below (read from
             the stored files), and holds no other OPENQASM or include line (SPEC 13.12)
  1q runs    a run of single-qubit gates on one qubit between other operations on it holds at most two pulses
             (sx or x) and five gates: optimisation level 1 merges every such run into at most rz sx rz sx rz;
             between two of the qubit's cz, reads or delays, barriers in between, at most four pulses
  layouts    for every circuit id, the operations on each of x, y, z (gate names, rz angles to 1e-12, reads with
             their classical bit, delays with their length, barriers with the qubits they cover, cz with its
             partner) are the same in every layout B to F as in layout A, in the same order (SPEC 13.12)
  two-qubit  the number of cz equals the count derived from the circuit's id with TWO_QUBIT_TABLE, which is
             written below from section 3 of SPEC.md (not taken from the index), and equals the entry's
             two_qubit_gates
  barriers   every barrier covers both model qubits (and the spare where the circuit uses it); between barriers
             the cz fall into blocks whose sizes, in order, are the ones the id's blocks give (PREP 1, a WAIT 3
             or 2, each step 22 or 14, a recorded look 1); a stretch between barriers that holds a read holds no
             cz and no delay, and no gate follows a read in it; one that holds a delay holds only delays; nothing
             but reads after the first final read
  control    no if, else, while, for, switch, reset, or any instruction other than rz, sx, x, cz, barrier,
             delay[<n>dt] and measure (any other line is a failure, never skipped); the classical registers are
             exactly the prediction's
  outcomes   the exact joint distribution over (mid, fin, rec), by projective branching at every measurement
             (delays and barriers are the identity on a perfect device), equals the prediction to 1e-9 on every
             outcome key, with no key on one side only above 1e-12
What it cannot see: a wrong prediction matched by an equally wrong export passes here (checks/
predictions_independent.py checks the predictions themselves against the formulas of SPEC section 1); a change
that leaves every outcome on a perfect device, every count and the block structure as they are (for example a
changed rz just before a read, or one look moved across a barrier next to it) is not a device difference; and it
has no calibration data, so it cannot see which end of a line is z (the orientation rule of SPEC section 6), nor a
measurement length in the index's durations that differs from the backend's (verify.sh step 5 regenerates the
export of a stored fake backend and catches both there; for a real backend this check cannot).
Gates: rz(t) = diag(exp(-i t/2), exp(i t/2)), sx = (1/2)[[1+i, 1-i], [1-i, 1+i]], x, cz (symmetric).  Angles are
read by a small arithmetic reader (numbers, pi, + - * /), not by eval.  A backend whose export uses another gate
set fails here with "unsupported instruction"; the reader would then need that gate's matrix.
"""
import ast
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

TOL = 1e-9
KEY_TOL = 1e-12
# round 2: the number of candidate lines and their labels, in order: this check's OWN constants (DESIGN_FINAL BC7),
# never taken from the index it checks or from the package's code
N_LINES = 6
LAYOUTS = ('A', 'B', 'C', 'D', 'E', 'F')
assert len(LAYOUTS) == N_LINES
REG_ORDER = ('mid', 'fin', 'rec')
SX = 0.5 * np.array([[1 + 1j, 1 - 1j], [1 - 1j, 1 + 1j]])
X = np.array([[0, 1], [1, 0]], dtype=complex)
FORBIDDEN = re.compile(r'^\s*(if|else|while|for|switch|reset|box|def|gate|input|output)\b')
# the first two lines of every file the package's export writes (as in every stored file of isa/)
HEADER = ('OPENQASM 3.0;', 'include "stdgates.inc";')
SEED = 2026                 # the compiler seed the index must record (SPEC 6 and 13.12)


class Unsupported(ValueError):
    pass


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def rz(t):
    return np.diag([np.exp(-0.5j * t), np.exp(0.5j * t)])


def angle(text):
    """Value of an angle expression made of numbers, pi, unary minus and + - * / (no eval)."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return float(n.value)
        if isinstance(n, ast.Name) and n.id in ('pi', 'π'):
            return math.pi
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = ev(n.left), ev(n.right)
            return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b}.get(type(n.op), a / b if b else math.nan)
        raise Unsupported('angle expression not understood: %r' % text)
    v = ev(ast.parse(text.strip(), mode='eval'))
    if not math.isfinite(v):
        raise Unsupported('angle is not finite: %r' % text)
    return v


def parse(text):
    """(ops, registers) of an exported file.  ops: ('u', q, 2x2, (name,) or ('rz', angle)) | ('cz', a, b) |
    ('barrier', qubits) | ('delay', n_dt, qubits) | ('measure', q, (register, index)).  A file that does not begin
    with HEADER, and any other line, raises Unsupported."""
    ops, regs = [], {}
    lines = text.splitlines()
    if tuple(lines[:len(HEADER)]) != HEADER:
        raise Unsupported('the file does not begin with exactly the header lines the export writes: %s'
                          % ' / '.join(HEADER))
    for raw in lines[len(HEADER):]:
        ln = raw.strip()
        if not ln:
            continue
        if FORBIDDEN.match(ln) or '{' in ln or '}' in ln:
            raise Unsupported('control flow, reset or a definition: %s' % ln)
        if not ln.endswith(';'):
            raise Unsupported('line without ";": %s' % ln)
        ln = ln[:-1].strip()
        m = re.fullmatch(r'bit\[(\d+)\] (\w+)', ln)
        if m:
            if m.group(2) in regs:
                raise Unsupported('register declared twice: %s' % ln)
            regs[m.group(2)] = int(m.group(1))
            continue
        m = re.fullmatch(r'(\w+)\[(\d+)\] = measure \$(\d+)', ln)
        if m:
            ops.append(('measure', int(m.group(3)), (m.group(1), int(m.group(2)))))
            continue
        m = re.fullmatch(r'rz\(([^()]*)\) \$(\d+)', ln)
        if m:
            t = angle(m.group(1))
            ops.append(('u', int(m.group(2)), rz(t), ('rz', t)))
            continue
        m = re.fullmatch(r'(sx|x) \$(\d+)', ln)
        if m:
            ops.append(('u', int(m.group(2)), SX if m.group(1) == 'sx' else X, (m.group(1),)))
            continue
        m = re.fullmatch(r'cz \$(\d+), \$(\d+)', ln)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a == b:
                raise Unsupported('cz on one qubit: %s' % ln)
            ops.append(('cz', a, b))
            continue
        m = re.fullmatch(r'barrier((?: \$\d+,?)+)', ln)
        if m:
            ops.append(('barrier', tuple(int(q) for q in re.findall(r'\$(\d+)', m.group(1)))))
            continue
        m = re.fullmatch(r'delay\[(\d+)dt\]((?: \$\d+,?)+)', ln)
        if m:
            ops.append(('delay', int(m.group(1)), tuple(int(q) for q in re.findall(r'\$(\d+)', m.group(2)))))
            continue
        raise Unsupported('unsupported instruction: %s' % ln)
    for op in ops:
        if op[0] == 'measure':
            reg, i = op[2]
            if reg not in regs or not 0 <= i < regs[reg]:
                raise Unsupported('measurement into an undeclared bit %s[%d]' % (reg, i))
    return ops, regs


def touched(ops):
    q = set()
    for op in ops:
        if op[0] in ('u', 'measure'):
            q.add(op[1])
        elif op[0] == 'cz':
            q.update(op[1:3])
        elif op[0] == 'barrier':
            q.update(op[1])
        elif op[0] == 'delay':
            q.update(op[2])
    return q


def qubit_sequences(ops, x, y, z):
    """{'x': [...], 'y': [...], 'z': [...]}: the operations on each qubit of the line in order, with the qubits
    renamed x, y, z: ('rz', angle), ('sx',), ('x',), ('cz', partner), ('measure', register, index),
    ('delay', n_dt), ('barrier', the qubits it covers)."""
    role = {x: 'x', y: 'y', z: 'z'}
    out = {'x': [], 'y': [], 'z': []}
    for op in ops:
        if op[0] == 'u':
            out[role[op[1]]].append(op[3])
        elif op[0] == 'cz':
            a, b = role[op[1]], role[op[2]]
            out[a].append(('cz', b))
            out[b].append(('cz', a))
        elif op[0] == 'measure':
            out[role[op[1]]].append(('measure',) + op[2])
        elif op[0] == 'delay':
            for q in op[2]:
                out[role[q]].append(('delay', op[1]))
        elif op[0] == 'barrier':
            cover = ''.join(sorted({role[q] for q in op[1]}))
            for q in op[1]:
                out[role[q]].append(('barrier', cover))
    return out


def first_difference(a, b):
    """Index of the first operation where two sequences of qubit_sequences differ (rz angles to 1e-12), or None."""
    for i in range(max(len(a), len(b))):
        p, q = (a[i] if i < len(a) else None), (b[i] if i < len(b) else None)
        if p is None or q is None or p[0] != q[0]:
            return i
        if (abs(p[1] - q[1]) > 1e-12) if p[0] == 'rz' else p != q:
            return i
    return None


def _show(seq, i):
    """Operation i of a qubit_sequences list, as text."""
    if i >= len(seq):
        return 'nothing'
    o = seq[i]
    return {'rz': lambda: 'rz(%r)' % o[1], 'cz': lambda: 'cz with %s' % o[1],
            'measure': lambda: '%s[%d] = measure' % o[1:], 'delay': lambda: 'delay[%ddt]' % o[1],
            'barrier': lambda: 'barrier on %s' % o[1]}.get(o[0], lambda: o[0])()


def simulate(ops, regs, phys2ax):
    """Exact joint distribution {key: p}: state vector over three axes (one per line qubit), a branch per outcome
    of every measurement; keys 'mid=.. fin=.. rec=..' (registers present, each most significant bit first)."""
    psi = np.zeros((2, 2, 2), dtype=complex)
    psi[0, 0, 0] = 1.0
    branches = [(1.0, psi, {})]
    for op in ops:
        if op[0] == 'u':
            ax = phys2ax[op[1]]
            branches = [(p, np.moveaxis(np.tensordot(op[2], s, axes=([1], [ax])), 0, ax), c) for p, s, c in branches]
        elif op[0] == 'cz':
            a, b = phys2ax[op[1]], phys2ax[op[2]]
            new = []
            for p, s, c in branches:
                s = s.copy()
                idx = [slice(None)] * 3
                idx[a] = 1
                idx[b] = 1
                s[tuple(idx)] *= -1
                new.append((p, s, c))
            branches = new
        elif op[0] == 'measure':
            ax = phys2ax[op[1]]
            new = []
            for p, s, c in branches:
                for v in (0, 1):
                    idx = [slice(None)] * 3
                    idx[ax] = v
                    proj = np.zeros_like(s)
                    proj[tuple(idx)] = s[tuple(idx)]
                    pv = float(np.sum(np.abs(proj) ** 2))
                    if pv < 1e-30:
                        continue
                    c2 = dict(c)
                    c2[op[2]] = v
                    new.append((p * pv, proj / math.sqrt(pv), c2))
            branches = new
        # barrier and delay: the identity on a perfect device
    dist = {}
    for p, s, c in branches:
        key = ' '.join('%s=%s' % (r, ''.join(str(c.get((r, i), 0)) for i in reversed(range(regs[r]))))
                       for r in REG_ORDER if r in regs)
        dist[key] = dist.get(key, 0.0) + p
    return dist


# ----------------------------------------------------------------------------------------------
# the two-qubit gate count of every circuit, written here from section 3 of SPEC.md (data, not read from the
# package): the building blocks and the cz each costs after transpilation
# ----------------------------------------------------------------------------------------------
TWO_QUBIT_TABLE = {
    'PREP': 1,               # exact preparation of the ground state: one two-qubit gate
    'WAIT': 3,               # exp(-i H t) as one compiled two-qubit operation: 3 cz
    'WAIT_stage1_twin': 2,   # the Stage 1 twin's wait (W only on the pair 1, 3s): 2 cz
    'RECORDED_LOOK': 1,      # the look replaced by CNOT(q1 -> spare)
    'STEP_stage1': 22,       # one step-by-step step of Stage 1
    'STEP_stage2': 14,       # one step-by-step step of Stage 2
    'STAGE0_KNOWN': 1,       # Stage 0's known-answer circuits (known_a, known_b): one two-qubit gate
    'STAGE0_OTHER': 0,       # every other Stage 0 circuit
    'CALIBRATION': 0,        # cal_fin0, cal_fin1, cal_mid0, cal_mid1, cal_rec0, cal_rec1
}
# the blocks of each arm, in order (SPEC section 3); 'STEPS' stands for n steps (n from the id)
ARM_BLOCKS = {
    1: {'L': ('PREP', 'LOOK', 'WAIT'), 'Lrec': ('PREP', 'RECORDED_LOOK', 'WAIT'),
        'Ustep': ('PREP', 'STEPS'), 'refU': ('PREP', 'STEPS'),
        'Lstep': ('PREP', 'LOOK', 'STEPS'), 'refL': ('PREP', 'LOOK', 'STEPS'),
        'Lsteprec': ('PREP', 'RECORDED_LOOK', 'STEPS'), 'refLrec': ('PREP', 'RECORDED_LOOK', 'STEPS'),
        'U': ('PREP',), 'Kp': ('PREP', 'WAIT'), 'Km': ('PREP', 'WAIT'), 'Q': ('WAIT',), 'F': ('PREP', 'WAIT'),
        'I': ('PREP', 'IDLE', 'WAIT'), 'Z3L': ('PREP', 'LOOK', 'WAIT_stage1_twin'), 'Z3U': ('PREP',)},
    2: {'M': ('PREP', 'LOOK'), 'T': ('PREP', 'LOOK', 'WAIT'), 'Nstepz': ('PREP', 'STEPS'),
        'Nstepx': ('PREP', 'STEPS'), 'refNz': ('PREP', 'STEPS'), 'refNx': ('PREP', 'STEPS'), 'Gz': ('PREP',),
        'Gx': ('PREP',), 'F': ('PREP',), 'I': ('PREP', 'IDLE'), 'Z3Gz': ('PREP',), 'Z3Gx': ('PREP',),
        'Z3T': ('PREP', 'LOOK', 'WAIT')},
}
# Stage 0: the qubit each circuit looks at ('y' = q1, 'z' = q0; None = no look), from the circuit's name
STAGE0_LOOKED = {'all_zeros': None, 'walk_0': None, 'walk_1': None, 'walk_2': None, 'cal_fin0': None,
                 'cal_fin1': None, 'mcm_prep0_0': 'z', 'mcm_prep1_0': 'z', 'mcm_flip_0': 'z', 'spect_0': 'z',
                 'mcm_prep0_1': 'y', 'mcm_prep1_1': 'y', 'mcm_flip_1': 'y', 'spect_1': 'y',
                 'known_a': 'z', 'known_b': 'z'}
_ID = re.compile(r's([012])_g(\d{3})_([A-Za-z0-9]+?)(?:_t(\d{5})|_n(\d{2}))?')


def expected_blocks(stage, cid):
    """The cz of each block of circuit `cid`, in order, from TWO_QUBIT_TABLE and ARM_BLOCKS (blocks without a cz,
    such as a look or an idle stretch, are left out); raises Unsupported for an id the table does not know."""
    name = cid[len('s%d_' % stage):] if cid.startswith('s%d_' % stage) else None
    if name is None:
        raise Unsupported('%s is not an id of stage %d' % (cid, stage))
    if stage == 0:
        if name not in STAGE0_LOOKED:
            raise Unsupported('%s is not a Stage 0 circuit of SPEC section 3' % cid)
        n = TWO_QUBIT_TABLE['STAGE0_KNOWN' if name in ('known_a', 'known_b') else 'STAGE0_OTHER']
        return [n] if n else []
    if name.startswith('cal_'):
        if name not in ('cal_fin0', 'cal_fin1', 'cal_mid0', 'cal_mid1') + (('cal_rec0', 'cal_rec1') if stage == 1
                                                                             else ()):
            raise Unsupported('%s is not a calibration circuit of stage %d' % (cid, stage))
        return []
    m = _ID.fullmatch(cid)
    if not m or int(m.group(1)) != stage or m.group(3) not in ARM_BLOCKS[stage]:
        raise Unsupported('%s: arm not in the table of SPEC section 3' % cid)
    arm, n = m.group(3), m.group(5)
    if ('STEPS' in ARM_BLOCKS[stage][arm]) != (n is not None) or (m.group(4) is not None and n is not None):
        raise Unsupported('%s: a step arm needs a step count, other arms none' % cid)
    out = []
    for blk in ARM_BLOCKS[stage][arm]:
        if blk == 'STEPS':
            # n steps; a reference runs n/2 steps and their inverse, the same count
            out += [TWO_QUBIT_TABLE['STEP_stage%d' % stage]] * int(n)
        elif blk in TWO_QUBIT_TABLE:
            out.append(TWO_QUBIT_TABLE[blk])
    return out


def _arm(stage, cid):
    m = _ID.fullmatch(cid)
    return m.group(3) if m and int(m.group(1)) == stage else None


def _read_placement_errors(stage, cid, ops, x, y, z):
    """Final and mid-run reads on the qubits the SPEC names (section 2), and in Stage 0 the look the name says."""
    want = {('fin', 0): {z}, ('fin', 1): {y}, ('rec', 0): {x}}
    if stage == 1:
        want[('mid', 0)] = {y}
    elif stage == 2:
        want[('mid', 0)], want[('mid', 1)] = {z}, {y}
    else:
        looked = STAGE0_LOOKED.get(cid[3:])
        if looked is not None:
            want[('mid', 0)] = {y if looked == 'y' else z}
    bad = []
    for op in ops:
        if op[0] == 'measure':
            w = want.get(op[2])
            if w is None or op[1] not in w:
                bad.append('%s[%d] reads qubit %d' % (op[2][0], op[2][1], op[1]) +
                           (' (not the look its name says)' if stage == 0 and op[2][0] == 'mid' else ''))
    return bad


def structure_errors(stage, cid, ops, regs, x, y, z, idle_dt):
    """SPEC 12.14 and 13.12: the spare, the reads, the delays and where the idle control's stand, the runs of
    single-qubit gates, the two-qubit count from the table and the barriers."""
    bad = []
    recorded = stage == 0 or 'rec' in cid
    if not recorded and x in touched(ops):
        bad.append('an instruction acts on the spare qubit %d outside Stage 0 and the recorded circuits' % x)
    # every declared bit measured exactly once
    seen = {}
    for op in ops:
        if op[0] == 'measure':
            seen[op[2]] = seen.get(op[2], 0) + 1
    for r, n in regs.items():
        for i in range(n):
            if seen.get((r, i), 0) != 1:
                bad.append('%s[%d] is measured %d times, not once' % (r, i, seen.get((r, i), 0)))
    # delays: only in the idle controls, exactly the idle length, once on each model qubit
    delays = [(q, op[1]) for op in ops if op[0] == 'delay' for q in op[2]]
    if _arm(stage, cid) == 'I':
        if sorted(delays) != sorted([(y, idle_dt), (z, idle_dt)]):
            bad.append('idle control: delays %s, expected %d dt once on each of %d and %d'
                       % (sorted(delays), idle_dt, y, z))
    elif delays:
        bad.append('a delay %s in a circuit that is not an idle control' % sorted(delays))
    seqs = qubit_sequences(ops, x, y, z)
    if _arm(stage, cid) == 'I':
        # SPEC 13.12: on each model qubit the delay is the first operation after the preparation block, which is
        # the stretch holding PREP's one cz and ends at the next barrier
        for q, role in ((y, 'y'), (z, 'z')):
            s = seqs[role]
            i = next((k for k, o in enumerate(s) if o[0] == 'cz'), None)
            j = None if i is None else next((k for k in range(i, len(s)) if s[k][0] == 'barrier'), None)
            k = None if j is None else next((k for k in range(j, len(s)) if s[k][0] != 'barrier'), None)
            if k is None or s[k][0] != 'delay':
                bad.append('idle control: the first operation on qubit %d after the preparation block is %s, not '
                           'its delay' % (q, 'missing' if k is None else s[k][0]))
    # optimisation level 1 merges each run of single-qubit gates into at most rz sx rz sx rz; across barriers (the
    # end of one block and the start of the next) such a run holds at most four pulses
    for role, s in sorted(seqs.items()):
        run, span = [], 0
        for o in s + [('end',)]:
            if o[0] in ('rz', 'sx', 'x'):
                run.append(o[0])
                span += o[0] != 'rz'
                continue
            if len(run) > 5 or len(run) - run.count('rz') > 2:
                bad.append('a run of %d single-qubit gates with %d pulses on qubit %d; the compiler at optimisation '
                           'level 1 leaves at most rz sx rz sx rz' % (len(run), len(run) - run.count('rz'),
                                                                      {'x': x, 'y': y, 'z': z}[role]))
            run = []
            if o[0] != 'barrier':
                if span > 4:
                    bad.append('%d pulses on qubit %d between two of its cz, reads or delays, across barriers; the '
                               'compiled blocks leave at most four' % (span, {'x': x, 'y': y, 'z': z}[role]))
                span = 0
    # the two-qubit count from SPEC section 3, and the blocks between barriers
    try:
        blocks = expected_blocks(stage, cid)
    except Unsupported as ex:
        return bad + [str(ex)]
    n2 = sum(1 for op in ops if op[0] == 'cz')
    if n2 != sum(blocks):
        bad.append('%d cz, SPEC section 3 gives %d for this circuit' % (n2, sum(blocks)))
    need = {y, z} | ({x} if x in touched(ops) else set())
    segs, cur = [], []
    for op in ops:
        if op[0] == 'barrier':
            if not need <= set(op[1]):
                bad.append('a barrier on %s does not cover the qubits %s' % (sorted(op[1]), sorted(need)))
            segs.append(cur)
            cur = []
        else:
            cur.append(op)
    segs.append(cur)
    got = [c for c in (sum(1 for op in sg if op[0] == 'cz') for sg in segs) if c]
    if got != blocks:
        bad.append('cz between barriers %s, the blocks of SPEC section 3 give %s' % (got, blocks))
    for sg in segs:
        kinds = {op[0] for op in sg}
        # a read may follow single-qubit gates in its stretch (Stage 2's H on q0 before an X reading is built
        # that way), but never shares it with a cz or a delay, and no gate follows a read before a barrier
        if 'measure' in kinds and kinds & {'cz', 'delay'}:
            bad.append('a read shares a stretch between barriers with a cz or a delay')
        k = next((i for i, op in enumerate(sg) if op[0] == 'measure'), None)
        if k is not None and any(op[0] != 'measure' for op in sg[k:]):
            bad.append('a gate follows a read before the next barrier')
        if 'delay' in kinds and kinds != {'delay'}:
            bad.append('a delay shares a stretch between barriers with gates or reads')
    first = next((k for k, op in enumerate(ops) if op[0] == 'measure' and op[2][0] in ('fin', 'rec')), None)
    if first is not None and any(op[0] != 'measure' for op in ops[first:]):
        bad.append('an instruction other than a read follows the first final read')
    return bad


def index_errors(idx, backend_folder, stage):
    """The index's backend, stage, optimisation level, counts and idle length (SPEC 12.14)."""
    bad = []
    if idx.get('backend') != backend_folder:
        bad.append('the index names backend %r, the folder is %r' % (idx.get('backend'), backend_folder))
    if idx.get('stage') != stage:
        bad.append('the index names stage %r, the file is index_stage%d.json' % (idx.get('stage'), stage))
    if idx.get('optimization_level') != 1:
        bad.append('the index names optimisation level %r, SPEC section 6 says 1' % idx.get('optimization_level'))
    if idx.get('seed') != SEED:
        bad.append('the index names compiler seed %r, the pinned seed is %d' % (idx.get('seed'), SEED))
    named = idx.get('lines') if isinstance(idx.get('lines'), dict) else {}
    if sorted(named) != sorted(LAYOUTS):
        bad.append('the index names the lines %s, not the %d lines %s' % (sorted(named), N_LINES, ', '.join(LAYOUTS)))
    got = {lab: [int(q) for q in named[lab]] for lab in LAYOUTS if lab in named}
    for lab, ln in got.items():
        if len(ln) != 3 or len(set(ln)) != 3:
            bad.append('line %s %s is not a line of three different qubits' % (lab, ln))
    for i, a in enumerate(LAYOUTS):
        for b in LAYOUTS[i + 1:]:
            if a in got and b in got and set(got[a]) & set(got[b]):
                bad.append('the lines %s %s and %s %s have a qubit in common' % (a, got[a], b, got[b]))
    ids = {e['id'] for e in idx['circuits']}
    if idx.get('n_circuits') != len(ids) or idx.get('n_files') != len(idx['circuits']):
        bad.append('n_circuits %r / n_files %r do not fit the %d ids and %d entries'
                   % (idx.get('n_circuits'), idx.get('n_files'), len(ids), len(idx['circuits'])))
    du = idx.get('durations') or {}
    try:
        dt_ns, idle_dt = float(du['dt_ns']), int(du['idle_delay_dt'])
        if du.get('backend') != idx.get('backend'):
            bad.append('the durations name backend %r' % du.get('backend'))
        if not (idx['idle_delay_ns'] == du['idle_delay_ns'] and abs(idle_dt * dt_ns - du['idle_delay_ns']) < 1e-6):
            bad.append('idle length: %r ns and %r ns in the index, %d dt x %g ns' % (
                idx['idle_delay_ns'], du['idle_delay_ns'], idle_dt, dt_ns))
        by_line = {tuple(int(q) for q in d['line']): d for d in du['lines']}
        meas = []
        for lab in [k for k in LAYOUTS if k in named]:
            ln = tuple(int(q) for q in named[lab])
            d = by_line.get(ln)
            if d is None:
                bad.append('the durations hold no line %s' % (list(ln),))
                continue
            meas += [float(d['measure_ns'][str(q)]) for q in ln[1:]]
        if meas:
            lo = int(math.ceil(max(meas) / dt_ns - 1e-9))
            if not lo <= idle_dt <= lo + 15:
                bad.append('idle length %d dt is not the longest measurement of the model qubits (%g ns = %d dt), '
                           'rounded up' % (idle_dt, max(meas), lo))
    except (KeyError, TypeError, ValueError) as ex:
        bad.append('the index\'s durations cannot be read: %r' % ex)
        idle_dt = None
    return bad, idle_dt


def inventory_errors(pkg, backend_folder):
    """Nothing in isa/<backend folder>/ but the three indices, their .sha256 files and stage0..2/ (SPEC 12.14)."""
    base = os.path.join(pkg, 'isa', backend_folder)
    allowed = {'index_stage%d.%s' % (k, e) for k in (0, 1, 2) for e in ('json', 'sha256')} | \
              {'stage%d' % k for k in (0, 1, 2)}
    bad = []
    for name in sorted(os.listdir(base)):
        p = os.path.join(base, name)
        if name not in allowed or (name.startswith('stage') and not os.path.isdir(p)) or \
                (name.startswith('index') and not os.path.isfile(p)):
            bad.append('%s in the export folder is not part of an export' % name)
    return bad


def check_stage(pkg, backend_folder, stage):
    base = os.path.join(pkg, 'isa', backend_folder)
    res = {'stage': stage, 'n_files': 0, 'failures': [], 'worst_difference': 0.0, 'worst_file': None}
    fail = res['failures'].append
    ipath = os.path.join(base, 'index_stage%d.json' % stage)
    with open(ipath, 'rb') as f:
        raw = f.read()
    try:
        with open(os.path.join(base, 'index_stage%d.sha256' % stage)) as f:
            want = f.read().split()[0]
        if _sha_bytes(raw) != want:
            fail('index_stage%d.json does not have the sha256 of index_stage%d.sha256' % (stage, stage))
    except OSError:
        fail('index_stage%d.sha256 is missing' % stage)
    idx = json.loads(raw)
    with open(os.path.join(pkg, 'predictions', 'predictions_stage%d.json' % stage)) as f:
        pdoc = json.load(f)
    preds = pdoc['circuits']
    bad, idle_dt = index_errors(idx, backend_folder, stage)
    for b in bad:
        fail('index_stage%d.json: %s' % (stage, b))
    lines = {lab: [int(q) for q in idx['lines'][lab]] for lab in LAYOUTS if lab in (idx.get('lines') or {})}
    seen = {}
    for e in idx['circuits']:
        seen.setdefault(e['id'], []).append(e['layout'])
    for cid in sorted(set(preds) | set(seen)):
        if cid not in preds:
            fail('%s is in the index but has no prediction' % cid)
        elif sorted(seen.get(cid, [])) != sorted(LAYOUTS):
            fail('%s is in the index on layouts %s, expected %s once each' % (cid, sorted(seen.get(cid, [])),
                                                                            ', '.join(LAYOUTS)))
    by_layout = {}                         # id -> {layout: (qubit_sequences, (x, y, z))}
    listed = {e['file'] for e in idx['circuits']}
    sub = os.path.join(base, 'stage%d' % stage)
    on_disk = {'stage%d/%s' % (stage, f) for f in os.listdir(sub)} if os.path.isdir(sub) else set()
    for f in sorted(on_disk - listed):
        fail('%s is not listed in the index' % f)
    for e in idx['circuits']:
        name = e['file']
        path = os.path.join(base, name)
        if not os.path.isfile(path):
            fail('%s is listed but missing' % name)
            continue
        res['n_files'] += 1
        with open(path, 'rb') as f:
            data = f.read()
        if _sha_bytes(data) != e['sha256']:
            fail('%s: sha256 differs from its index entry' % name)
        if name != 'stage%d/%s__%s.qasm' % (stage, e['id'], e['layout']):
            fail('%s: the file name is not stage%d/<id>__<layout>.qasm of its entry' % (name, stage))
        x, y, z = (int(q) for q in e['line'])
        if [x, y, z] != lines.get(e['layout']):
            fail('%s: line %s is not the index line of layout %s %s' % (name, e['line'], e['layout'],
                                                                         lines.get(e['layout'])))
        pq = {k: int(v) for k, v in e['physical_qubits'].items()}
        if pq.get('q0') != z or pq.get('q1') != y or pq.get('q2', x) != x or set(pq) - {'q0', 'q1', 'q2'}:
            fail('%s: placement %s is not q1 -> %d (middle), q0 -> %d, spare -> %d' % (name, pq, y, z, x))
        if ('q2' in pq) != (stage == 0 or 'rec' in e['id']):
            fail('%s: the entry %s the spare, but the circuit %s it' % (
                name, 'places' if 'q2' in pq else 'does not place', 'does not use' if 'q2' in pq else 'uses'))
        p = preds.get(e['id'])
        is_idle = _arm(stage, e['id']) == 'I'
        if e.get('delay_ns') != (idx.get('idle_delay_ns') if is_idle else None):
            fail('%s: the entry records the idle length %r, expected %r' % (
                name, e.get('delay_ns'), idx.get('idle_delay_ns') if is_idle else None))
        if p is not None:
            if bool(e.get('scored')) != bool(p.get('scored')):
                fail('%s: the entry says scored=%r, the prediction %r' % (name, e.get('scored'), p.get('scored')))
            # the logical hash of an idle control depends on the idle length; the predictions' own is
            # logical_hash_delay_ns
            if not (is_idle and idx.get('idle_delay_ns') != pdoc.get('logical_hash_delay_ns')) and \
                    e.get('logical_qpy_sha256') != p.get('qpy_sha256'):
                fail('%s: the logical circuit\'s hash is not the prediction\'s' % name)
        try:
            ops, regs = parse(data.decode())
        except (Unsupported, UnicodeDecodeError) as ex:
            fail('%s: %s' % (name, ex))
            continue
        extra = touched(ops) - {x, y, z}
        if extra:
            fail('%s: touches qubits %s outside its line %s' % (name, sorted(extra), [x, y, z]))
            continue
        for b in _read_placement_errors(stage, e['id'], ops, x, y, z):
            fail('%s: %s' % (name, b))
        for b in structure_errors(stage, e['id'], ops, regs, x, y, z, idle_dt):
            fail('%s: %s' % (name, b))
        by_layout.setdefault(e['id'], {})[e['layout']] = (qubit_sequences(ops, x, y, z), (x, y, z))
        n2 = sum(1 for op in ops if op[0] == 'cz')
        if n2 != e['two_qubit_gates']:
            fail('%s: %d cz, the index says %d' % (name, n2, e['two_qubit_gates']))
        if p is None:
            continue
        if {k: int(v) for k, v in p['registers'].items()} != regs:
            fail('%s: registers %s, the prediction %s' % (name, regs, p['registers']))
            continue
        dist = simulate(ops, regs, {z: 0, y: 1, x: 2})
        pd = p['distribution']
        d = max(abs(dist.get(k, 0.0) - pd.get(k, 0.0)) for k in set(dist) | set(pd))
        if abs(sum(dist.values()) - 1.0) > TOL:
            fail('%s: probabilities sum to %.12f' % (name, sum(dist.values())))
        stray = sorted(k for k in set(dist) ^ set(pd) if max(dist.get(k, 0.0), pd.get(k, 0.0)) > KEY_TOL)
        if stray:
            fail('%s: outcomes on one side only: %s' % (name, stray[:4]))
        if d > TOL:
            fail('%s: distribution differs from the prediction by %.3g' % (name, d))
        if d >= res['worst_difference']:
            res['worst_difference'], res['worst_file'] = d, name
    # SPEC 13.12: the same operations on each qubit in every layout as in layout A, after renaming the qubits x, y, z
    for cid, got in sorted(by_layout.items()):
        if set(got) != set(LAYOUTS):
            continue                       # a file that could not be read has failed above
        for other in LAYOUTS[1:]:
            for role in ('x', 'y', 'z'):
                (sa, qa), (sb, qb) = got[LAYOUTS[0]], got[other]
                i = first_difference(sa[role], sb[role])
                if i is not None:
                    k = 'xyz'.index(role)
                    fail('%s: the operations on %s (qubit %d in layout %s, %d in layout %s) differ between the layouts '
                         'from its operation %d on: %s in %s, %s in %s' % (
                             cid, role, qa[k], LAYOUTS[0], qb[k], other, i + 1, _show(sa[role], i), LAYOUTS[0],
                             _show(sb[role], i), other))
    return res


def main(pkg, backend_folder, verbose=True):
    out = {'check': 'export_independent', 'backend_folder': backend_folder, 'tolerance': TOL, 'stages': []}
    try:
        out['inventory_failures'] = inventory_errors(pkg, backend_folder)
    except OSError as ex:
        out['inventory_failures'] = ['the export folder could not be listed: %r' % ex]
    if verbose:
        print('export folder: %d failure(s)' % len(out['inventory_failures']))
        for f in out['inventory_failures'][:20]:
            print('  FAIL ' + f)
    for st in (0, 1, 2):
        try:
            r = check_stage(pkg, backend_folder, st)
        except (OSError, ValueError, KeyError, TypeError) as ex:
            r = {'stage': st, 'n_files': 0, 'failures': ['stage %d could not be read: %r' % (st, ex)],
                 'worst_difference': None, 'worst_file': None}
        out['stages'].append(r)
        if verbose:
            print('stage %d: %d files, worst outcome difference %s (%s), %d failure(s)' % (
                st, r['n_files'], '--' if r['worst_difference'] is None else '%.2e' % r['worst_difference'],
                r['worst_file'], len(r['failures'])))
            for f in r['failures'][:20]:
                print('  FAIL ' + f)
            if len(r['failures']) > 20:
                print('  ... and %d more' % (len(r['failures']) - 20))
    out['status'] = 'PASS' if all(not r['failures'] for r in out['stages']) and not out['inventory_failures'] \
        else 'FAIL'
    if verbose:
        print('export_independent %s: %s' % (backend_folder, out['status']))
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    jpath = None
    if '--json' in args:
        i = args.index('--json')
        if i + 1 >= len(args):
            sys.exit('--json needs a file name')
        jpath = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        sys.exit('usage: export_independent.py <package folder> <backend folder name> [--json <out.json>]')
    result = main(args[0], args[1])
    if jpath:
        with open(jpath, 'w') as fh:
            json.dump(result, fh, indent=1)
            fh.write('\n')
    sys.exit(0 if result['status'] == 'PASS' else 1)
