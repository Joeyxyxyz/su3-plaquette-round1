"""su3manifest.py -- the parameter block of the SU(3) one-plaquette device test, round 1, plus the
circuit-id grammar, the ordered scored-number names, and hashing helpers.  No qiskit import.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand.  Tolerances and shot numbers below are the draft values of SPEC amendment 6, from the pass-rate
study (rehearsal/passrates/), each marked DRAFT_NOTE; the Stage 2 lock is Joey's decision of 11 December 2026
(SPEC 18: Stage 2 after a final Stage 1 verdict, PASS or FAIL), not a value of the pass-rate study.  All of them
become binding only once the pre-registration is adopted.

Id grammar (SPEC.md section 3):
    s{stage}_g{round(100*g2):03d}_{arm}[_{param}]    param: t{round(1000*t):05d} (times) or n{steps:02d}
    s{stage}_{name}                                   calibration circuits and all of Stage 0
Arms with no parameter (U, Z3U, M, Gz, Gx, Stage 2 F and I, Z3Gz, Z3Gx) carry no param part.
Stage 2 plain and X readings of the step arms are told apart in the arm name: Nstepz / Nstepx,
refNz / refNx (following the design's Gz / Gx).

Hashes: the logical circuit hashes in predictions/ (qpy_sha256) are those of the circuits built with the
default idle delay (2584 ns); a pre-registration pins the hashes of the exported circuits for the named
backend, which pinned_hashes(isa/<backend>/index_stage<k>.json) returns (index sha256 and per-file sha256).
"""
from __future__ import annotations

import hashlib
import json
import os
import re

# ----------------------------------------------------------------------------------------------
# ids
# ----------------------------------------------------------------------------------------------
TIME_ARMS = {1: ('L', 'Lrec', 'Kp', 'Km', 'Q', 'F', 'I', 'Z3L'), 2: ('T', 'Z3T')}
STEP_ARMS = {1: ('Ustep', 'Lstep', 'refU', 'refL', 'Lsteprec', 'refLrec'),
             2: ('Nstepz', 'Nstepx', 'refNz', 'refNx')}
PLAIN_ARMS = {1: ('U', 'Z3U'), 2: ('M', 'Gz', 'Gx', 'F', 'I', 'Z3Gz', 'Z3Gx')}

ID_REGEX = re.compile(
    r'^(s0_[a-z0-9_]+'
    r'|s[12]_cal_(fin|mid|rec)[01]'
    r'|s[12]_g\d{3}_[A-Za-z0-9]+(_t\d{5}|_n\d{2})?)$')


def gtag(g2):
    return 'g%03d' % int(round(100 * g2))


def ttag(t):
    v = 1000 * t
    if abs(v - round(v)) > 1e-9:
        raise ValueError('time not representable in the id grammar: %r' % t)
    return 't%05d' % int(round(v))


def ntag(n):
    return 'n%02d' % int(n)


def make_id(stage, arm, g2=None, param=None):
    """Circuit id by the SPEC grammar.  Calibration and Stage 0 ids: make_id(stage, name)."""
    if g2 is None:
        return 's%d_%s' % (stage, arm)
    s = 's%d_%s_%s' % (stage, gtag(g2), arm)
    if param is None:
        return s
    if arm in STEP_ARMS.get(stage, ()):
        return s + '_' + ntag(param)
    if arm in TIME_ARMS.get(stage, ()):
        return s + '_' + ttag(param)
    raise ValueError('arm %s takes no parameter' % arm)


# ----------------------------------------------------------------------------------------------
# the parameter block
# ----------------------------------------------------------------------------------------------
TAU2_DRAFT = 0.040      # re-derived by su3passrates.recommend() after amendment 5 (see rehearsal/passrates/)
DRAFT_NOTE = 'draft value from the pass-rate study; binding only once the pre-registration is adopted'

PARAMS = {
    'name': 'SU(3) one-plaquette device test, round 1',
    'framing': 'device test: every outcome on a perfect device is fixed by the circuit and computed beforehand',
    'lattice_spacing': 1.0,
    'models': {
        'stage1': {
            'code_order': {'1': '00', '8': '01', '3s': '10', '6s': '11'},
            'bit_string_convention': 'b(q1) b(q0); code index = 2*b(q1) + b(q0)',
            'diagonal_over_g2': [0.0, 6.0, 8.0 / 3.0, 20.0 / 3.0],
            'W1_nonzero': {'(0,2)': 'sqrt2', '(1,2)': 'sqrt2', '(1,3)': 'sqrt2', '(2,2)': '1', '(2,3)': '1'},
            'H': 'g2*diag(0,6,8/3,20/3) - W1/(2 g2)',
            'twin_W_nonzero': {'(0,2)': 'sqrt2', '(2,2)': '1'},
            'reading_A': 'Z on q1 (triality bit): +1 on 1, 8; -1 on 3s, 6s',
        },
        'stage2': {
            'code_order': {'P1': '00', 'P2': '01', 'unused': '10', 'J': '11'},
            'H_on_P1_P2_J': '(g2/2) diag(8/3,8/3,16/3) - (1/(2 g2)) [[0,1/3,1/sqrt3],[1/3,0,1/sqrt3],[1/sqrt3,1/sqrt3,0]]',
            'unused_code_word': 'decoupled, diagonal energy equal to J\'s, (g2/2) 16/3 (SPEC amendment 1); '
                                'PREP prepares the lowest state within (P1, P2, J), which is also the lowest '
                                'state of the full 4 x 4 matrix',
            'twin_offdiagonal': [1.0, 1.0, 1.0],
            'X_reading': 'H on q0, then X = P(q1=0,q0=0) - P(q1=0,q0=1) over all runs',
        },
    },
    'couplings': {'stage1': [1.0, 1.5], 'stage2': [2.0, 1.5], 'stage1_twin': [1.0], 'stage2_twin': [2.0]},
    'times': {
        'stage1_T5': [0.5, 1.0, 1.25, 2.0, 3.0],
        'stage1_extra': 7.0,
        'stage1_idle': [1.0, 2.0],
        'stage2_T': {'2.0': [5.0, 10.0, 15.0, 20.0], '1.5': [6.7, 10.3, 11.8, 18.1]},
        'stage2_T_note': 'g2 = 1.5 times from SPEC amendment 5 (2026-12-02)',
    },
    'steps': {
        'splitting': 'second order, one pair at a time: D(dt/2), M_1(dt/2) .. M_{m-1}(dt/2), M_m(dt), '
                     'M_{m-1}(dt/2) .. M_1(dt/2), D(dt/2); pairs (a<b) lexicographic in code order, unused skipped',
        'stage1_dt': 0.2, 'stage1_pairs': [[0, 2], [1, 2], [1, 3], [2, 3]], 'stage1_counts': [2, 4, 8, 12],
        'stage1_scored_counts': [2, 4],
        'stage2_dt': 0.5, 'stage2_pairs': [[0, 1], [0, 3], [1, 3]], 'stage2_counts': [4, 8],
        'stage2_scored_counts': [4],
        'two_qubit_gates_per_step_logical': {'stage1': 22, 'stage2': 14},
        'factor_gates': 'diagonal: rz on q0, rz on q1, cx-rz-cx (ZZ), each only where its coefficient is '
                        'nonzero (Stage 1: all three; Stage 2: rz on q1 only, no two-qubit gate); pair differing '
                        'in one bit: rx + (h, cx-rz-cx, h); pair differing in both bits: XX and YY rotations, '
                        'each a cx-rz-cx with basis changes',
        'references': 'same depth: n/2 steps then n/2 inverse steps',
    },
    'state_preparation': 'exact: Ry on q1, CX(q1 -> q0), real orthogonal 2x2 on each qubit (one two-qubit gate)',
    'wait': 'exp(-i H t) as one UnitaryGate on (q0, q1)',
    'idle_delay': {'length': 2584, 'unit': 'ns', 'note': 'default: one measurement length on the stored snapshots '
                   'FakeMarrakesh and FakeAachen (646 dt at dt = 4 ns); FakeKingston measures in 2280 ns',
                   'per_backend': 'one measurement length of the named backend (su3isa.idle_delay_ns: the longest '
                                  'on the model qubits of the two lines, rounded up to whole dt); the logical '
                                  'hashes in predictions/ are for the default length, the pinned hashes are '
                                  'those of the exported circuits (pinned_hashes)'},
    'registers': {
        'mid': 'stage 1: 1 bit = q1 (mid-run look); stage 2: 2 bits, mid[0] = q0, mid[1] = q1; '
               'stage 0: 1 bit, the looked qubit',
        'fin': '2 bits, fin[0] = q0, fin[1] = q1',
        'rec': '1 bit, the spare q2 (stage 0 and the recorded variants of stage 1)',
        'outcome_key': "'mid=<bits> fin=<bits> rec=<bits>' (registers present only, in this order, "
                       "each written most significant bit first: fin=10 means fin[1]=1, fin[0]=0)",
    },
    'placement': {'line': 'x - y - z', 'q1': 'y (middle)', 'q0': 'z', 'q2': 'x (spare)',
                  'layouts_per_stage': 2, 'layouts': 'chosen by the ranking rule of SPEC section 6 at submission',
                  'shots_split': 'half of each circuit\'s shots on each layout'},
    'shots': {'per_logical_circuit': {'stage0': 2000, 'stage1': 4000, 'stage2': 4000},
              'per_layout': {'stage0': 1000, 'stage1': 2000, 'stage2': 2000},
              'status': DRAFT_NOTE + ' (SPEC amendment 6)'},
    'tolerances': {'tau1': 0.050, 'tau2': TAU2_DRAFT,
                   'tau1_applies_to': 'Stage 1 in the looked and in the recorded form',
                   'tau2_rule': 'the smallest value on the 0.005 grid at which the faithful device passes Stage 2 at '
                                'least 95% on every one of FakeMarrakesh, FakeKingston, FakeAachen at 4,000 shots '
                                'per logical circuit, with the Stage 2 times of amendment 5',
                   'status': DRAFT_NOTE + ' (SPEC amendment 6)'},
    'stage_locks': {'stage2_requires_stage1_pass': False,
                    'note': 'Stage 2 is sent after Stage 1 has a final verdict, PASS or FAIL, whichever it is (SPEC 18, '
                            'Joey\'s decision of 11 December 2026; until then SPEC amendment 6 sent it only after a '
                            'Stage 1 PASS); binding only once the pre-registration is adopted'},
    'stage0_rule': {'final_readout_error_max': 0.05, 'look_repeat_agreement_min': 0.95},
    'step_reference_floor': 0.02,
    'device_options': {
        'sampler': 'SamplerV2 (as in the SU(2) round); client-side sampler is the pre-registered fallback',
        'gate_twirling': True, 'measure_twirling': False,
        'dynamical_decoupling': {'enable': True, 'sequence_type': 'XY4'},
        'classical_control': 'none anywhere (no if on any outcome)',
        'optimization_level': 1,
        'optimization_level_note': 'transpiler optimisation level of every circuit (SPEC 6, amendment 9)',
    },
    'software': {'qiskit': '2.6.1', 'qiskit-aer': '0.18.2', 'qiskit-ibm-runtime': '0.51.0',
                 'numpy': '2.5.4', 'scipy': '1.18.1'},
    'scored_quantities': {
        'stage1': {'L': ['second_reading', 'correlation'], 'Ustep': ['A'], 'Lstep': ['second_reading', 'correlation'],
                   'Lrec': ['second_reading', 'correlation'], 'Lsteprec': ['second_reading', 'correlation']},
        'stage2': {'M': ['X'], 'T': ['p2_given_p1'], 'Nstepz': ['P1', 'P2'], 'Nstepx': ['X']},
    },
}


def _stage1_scored(variant='look'):
    Larm = 'Lrec' if variant == 'recorded' else 'L'
    LSarm = 'Lsteprec' if variant == 'recorded' else 'Lstep'
    out = []
    for g2 in PARAMS['couplings']['stage1']:
        for t in PARAMS['times']['stage1_T5']:
            for q in ('second_reading', 'correlation'):
                out.append('%s:%s' % (make_id(1, Larm, g2, t), q))
        for n in PARAMS['steps']['stage1_scored_counts']:
            out.append('%s:A' % make_id(1, 'Ustep', g2, n))
        for n in PARAMS['steps']['stage1_scored_counts']:
            for q in ('second_reading', 'correlation'):
                out.append('%s:%s' % (make_id(1, LSarm, g2, n), q))
    return out


def _stage2_scored():
    out = []
    for g2 in PARAMS['couplings']['stage2']:
        out.append('%s:X' % make_id(2, 'M', g2))
        for t in PARAMS['times']['stage2_T']['%.1f' % g2]:
            out.append('%s:p2_given_p1' % make_id(2, 'T', g2, t))
        for n in PARAMS['steps']['stage2_scored_counts']:
            out.append('%s:P1' % make_id(2, 'Nstepz', g2, n))
            out.append('%s:P2' % make_id(2, 'Nstepz', g2, n))
            out.append('%s:X' % make_id(2, 'Nstepx', g2, n))
    return out


def scored_names(stage, variant='look'):
    """Ordered list of the scored numbers of a stage, each 'circuit_id:quantity'.  Stage 0 has no
    scored numbers (its rule is decoding and readout error).  variant='recorded' gives Stage 1 with the
    recorded forms of L and Lstep."""
    if stage == 0:
        return []
    if stage == 1:
        return _stage1_scored(variant)
    if stage == 2:
        return _stage2_scored()
    raise ValueError(stage)


# ----------------------------------------------------------------------------------------------
# hashing and versions
# ----------------------------------------------------------------------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def sha256_json(obj):
    return hashlib.sha256(canonical_json(obj).encode('ascii')).hexdigest()


def software_versions():
    """Installed versions of the pinned packages (read from the local environment, no network)."""
    from importlib import metadata
    out = {}
    for name in PARAMS['software']:
        try:
            out[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            out[name] = None
    return out


def versions_match():
    return software_versions() == PARAMS['software']


def parameter_hash():
    return sha256_json(PARAMS)


# ----------------------------------------------------------------------------------------------
# hashes a pre-registration pins (SPEC section 6: those of the exported circuits for the named backend)
# ----------------------------------------------------------------------------------------------
def pinned_hashes(index_path, verify_files=True):
    """The hashes a pre-registration pins for one backend and stage, from an export index
    isa/<backend>/index_stage<k>.json written by su3isa.export_stage:

        {'backend', 'stage', 'variant', 'idle_delay_ns', 'index_file', 'index_sha256', 'n_files',
         'circuits': {'<id>__<layout>': {'sha256', 'file', 'layout', 'line', 'logical_qpy_sha256',
                                         'delay_ns'}}}

    index_sha256 is the sha256 of the index file's bytes; each circuit's sha256 is that of its exported
    OpenQASM 3 file.  The logical_qpy_sha256 of an exported entry is that of the logical circuit built
    with this backend's own idle delay (so the I arms' logical hashes may differ from predictions/,
    which are built with the default delay).  Checks, raising ValueError on any mismatch: the
    index_stage<k>.sha256 file beside the index (if present) names the same hash; with verify_files,
    every exported file exists and has the sha256 the index records."""
    folder = os.path.dirname(os.path.abspath(index_path))
    h = sha256_file(index_path)
    side = os.path.splitext(index_path)[0] + '.sha256'
    if os.path.exists(side):
        with open(side) as f:
            words = f.read().split()
        if not words or words[0] != h:
            raise ValueError('%s names %s, the index hashes to %s' % (side, words[:1], h))
    with open(index_path) as f:
        idx = json.load(f)
    out = {}
    for e in idx['circuits']:
        key = '%s__%s' % (e['id'], e['layout'])
        if key in out:
            raise ValueError('%s: %s listed twice' % (index_path, key))
        if verify_files:
            p = os.path.join(folder, e['file'])
            if not os.path.exists(p):
                raise ValueError('%s: exported file %s missing' % (index_path, e['file']))
            if sha256_file(p) != e['sha256']:
                raise ValueError('%s: %s does not have the recorded sha256' % (index_path, e['file']))
        out[key] = {'sha256': e['sha256'], 'file': e['file'], 'layout': e['layout'], 'line': e['line'],
                    'logical_qpy_sha256': e.get('logical_qpy_sha256'), 'delay_ns': e.get('delay_ns')}
    if len(out) != idx.get('n_files', len(out)):
        raise ValueError('%s: %d entries, the index says %s' % (index_path, len(out), idx.get('n_files')))
    return {'backend': idx.get('backend'), 'stage': idx.get('stage'), 'variant': idx.get('variant'),
            'idle_delay_ns': idx.get('idle_delay_ns'), 'index_file': os.path.basename(index_path),
            'index_sha256': h, 'n_files': len(out), 'circuits': out}


def pinned_hashes_for_backend(folder, stages=(0, 1, 2), verify_files=True):
    """{stage: pinned_hashes(folder/index_stage<stage>.json)} for one exported backend folder
    (e.g. isa/fake_marrakesh); every stage asked for must be present."""
    return {st: pinned_hashes(os.path.join(folder, 'index_stage%d.json' % st), verify_files) for st in stages}
