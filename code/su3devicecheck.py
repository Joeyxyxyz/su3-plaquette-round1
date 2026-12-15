"""su3devicecheck.py -- the day's calibration of the chosen lines, and how often a device with exactly those errors
would pass (SPEC.md 11.8).  Reported only: no rule of the pre-registration uses anything computed here.

Offline.  Nothing here contacts any service: snapshot_from_backend reads a backend object it is given (a stored
fake snapshot in the tests; the runner passes a real backend object at "lines --backend", where the runner itself
does whatever talking to the service is needed), and everything else works on the JSON snapshot alone.  Every arm
of the experiment is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand; this module asks how often a simulated device with the recorded error numbers passes the rules.

SNAPSHOT (snapshot_from_backend)
    A JSON-serialisable dict, for the qubits of the given lines (round 1: two lines, six qubits; round 2: the six
    candidate lines A to F, eighteen qubits) and the couplers of those lines, holding
    everything the rehearsal's error model (su3rehearse: Aer's NoiseModel.from_backend, the ALAP scheduler, the
    readout matrices) reads from a backend: dt and granularity; T1, T2 (and frequency, if given) of each qubit;
    every instruction the backend's target defines on those qubits and couplers, with its error and duration
    (single-qubit gates, the two-qubit gate in both directions where listed, measure, reset, delay); and, from
    backend.properties() where the backend has it, both kinds of readout error, P(read 1 | prepared 0) and
    P(read 0 | prepared 1), and the time of the calibration.  Also the averaged readout error the line ranking uses
    (target['measure'].error) and the coupler errors as the ranking counts them (the larger direction).  Read only
    through backend.name, backend.target and backend.properties(); a number the backend does not give is stored
    as null and listed under 'missing', never guessed.  No account identifier, instance or job is read or stored.

PREDICTED REPEAT AGREEMENT (predicted_agreement; first-contact review, finding 10)
    Per layout of the snapshot (every candidate line, or the labels asked for) and model qubit (q1 on y, q0 on z): ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2 with e0 = P(1|0), e1 =
    P(0|1), the mid-run and the final read alike (su3rehearse.model_agreement); flagged when below 0.97.  The
    Stage 0 threshold itself stays 0.95.

EVERY PAIR OF CANDIDATE LINES (predict_passrate_pairs; round 2, DESIGN_FINAL R19)
    The same simulation for each of the 15 pairs of the six candidate lines, in one table (format_pairs_report): each
    line's exact distributions are computed once per readout model and stage and shared by its pairs, and each pair is
    drawn with the seed predict_passrate uses, so a row equals predict_passrate(..., pair=that pair).  A line whose
    numbers check_simulation_numbers refuses gets no figure in any of its pairs.  Information only: no rule reads it.

PREDICTED PASS RATE (predict_passrate)
    For one pair of lines, given by their candidate labels (pair, default ('A', 'B'); round 2 may name any two
    candidates of the snapshot and the export, such as ('A', 'C')).  The device model is the rehearsal's own: su3rehearse.backend_from_snapshot rebuilds a target from the snapshot
    and su3rehearse.Device builds Aer's noise model from it; each EXPORTED circuit of isa/<backend>/ (the files a
    pre-registration pins, checked against the sha256 of their index) is loaded, scheduled as the rehearsal
    schedules, and simulated exactly by su3rehearse.exact_distribution.  Shot noise and the rules are the pass-rate
    study's (su3passrates.Engine, draw_counts, exact_freqs, summarise_rule): half the shots of each logical circuit
    per layout, readout correction from the trial's own calibration circuits, reference correction, equal-weight
    layout average, D = max |average - predicted|.  Half the shots is 2,000 per line, as in the study; the
    service returns 2,048 (32 randomised copies of 64 shots), so the figure is very slightly pessimistic, and the
    report says so.  Readout in the simulation: both models are simulated and printed, one row each per rule (SPEC
    12.13): the averaged error applied to both kinds of error (the stored study's model), and P(1|0) and P(0|1)
    separately (closer to a device; the in-job readout correction removes either model exactly, so only the shot
    noise differs).  The "+-" printed is the sampling error of this simulation, sqrt(p(1-p)/trials); a figure less
    than twice that error from 0.95 is marked; where no trial or every trial passed, the bound 3/trials is printed.
    Not modelled: what the rehearsal leaves out (crosstalk, leakage, drift, non-Markovian noise,
    measurement-induced effects beyond T1 and T2, correlated readout errors, coherent gate errors, the server's
    gate twirling and dynamical decoupling, the device's own scheduling), so a real device with these calibration
    numbers can do worse.

REFUSAL BEFORE ANY SIMULATION (check_simulation_numbers; SPEC 12.13)
    The exported files that the rules use are read first, and every number the simulation would read for them is
    looked up in the snapshot: the error and the length of every gate they use, on exactly those qubits and in
    exactly that direction; T1, T2, both kinds of readout error, the averaged readout error and the measurement
    length of every qubit they touch; dt.  If one is null or absent, predict_passrate raises ValueError naming all
    of them (the runner turns it into a refusal) and gives no figure: Aer would simulate a missing number as a
    perfect gate or read and print a pass rate that is too high, or crash.  A gate or read with an error above 0.5
    (1.0 is how a backend marks one that does not work) is named the same way instead of an unexplained pass rate
    of 0.  snapshot_from_backend lists every such number of the six qubits and the line couplers under 'missing'.
    A calibration time without a time zone is stored with " (time zone not given)" appended and listed as
    missing; each qubit's 'readout_date' records the date of its readout numbers.

API
    snapshot_from_backend(backend, lines) -> dict           lines: a list of 2 to 6 pairwise disjoint [x, y, z]
                                                            (labelled A, B, ... in order) or a dict
                                                            {label: [x, y, z]} with labels among CANDIDATE_LABELS
    load_snapshot(path) -> dict                             a snapshot file, or a lines.json holding one
                                                            under the key 'calibration'
    predicted_agreement(snapshot, flag_below=0.97, labels=None) -> dict      labels None: every line of the snapshot
    exported_distributions(snapshot, export_folder, stage, ids=None, asymmetric_readout=False, pair=('A', 'B'),
                           labels=None) -> dict          labels: one or more candidate labels in place of the pair
    simulation_numbers(snapshot, export_folder, stages, pair=('A', 'B')) -> {'missing', 'broken', 'instructions', 'qubits'}
    check_simulation_numbers(snapshot, export_folder, stages, pair=('A', 'B'))   raises ValueError (see above)
    predict_passrate(snapshot, export_folder, shots=None, trials=10000, seed=None, asymmetric_readout=False,
                     stages=(1, 2), log=None, keep_dists=False, readout=None, pair=('A', 'B')) -> dict
                     readout None = both models; result['rules'] = the averaged model's (as before),
                     result['rules_by_readout'] = {'averaged': .., 'separate': ..}
    predict_passrate_pairs(snapshot, export_folder, shots=None, trials=10000, seed=None, stages=(1, 2), log=None,
                           readout=None) -> dict        every pair of the snapshot's candidate lines (round 2, R19;
                                                        15 pairs for six lines); each line simulated once and shared;
                                                        every row equal to predict_passrate for that pair alone;
                                                        information only
    all_pairs(labels) -> [(a, b), ...]                  (A, B), (A, C), ..., (E, F)
    format_pairs_report(result) -> str                  one table of every pair
    service_shots(per_line) -> (returned, copies, shots per copy)
    tau_at(D, target=0.95, step=0.005) -> smallest grid tolerance passing `target` of the trials (or None)
    format_report(result) -> str
Command line (offline):
    <python> -I -B code/su3devicecheck.py passrate --lines <lines.json> --isa <export folder> [--trials N]
                                                   [--seed S] [--readout both|averaged|separate]
                                                   [--asymmetric-readout] [--json <out.json>]
                                                   (exit status 2 and "REFUSED: ..." on an incomplete snapshot)
    <python> -I -B code/su3devicecheck.py snapshot --fake FakeMarrakesh [--out <file.json>]
                                                   (a stored fake snapshot's calibration on its ranked lines)
"""
from __future__ import annotations

import datetime
import hashlib
import json
import math
import os
import re
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np

import su3manifest as MF

SNAPSHOT_FORMAT = 'su3devicecheck calibration snapshot 1'      # equal to su3rehearse.SNAPSHOT_FORMAT
# round 2: the labels a snapshot's lines may carry, in rank order (the candidate lines), and the pair of lines a
# pass-rate simulation uses when none is named (round 1's two lines)
CANDIDATE_LABELS = ('A', 'B', 'C', 'D', 'E', 'F')
LAYOUT_LABELS = ('A', 'B')
AGREEMENT_FLAG = 0.97
PASS_TARGET = 0.95
TAU_GRID_STEP = 0.005
N_TRIALS = 10000
SINGLE_QUBIT_GATES = ('rz', 'sx', 'x')       # the single-qubit gates of the exported circuits (su3isa's basis)
BROKEN_ERROR = 0.5                            # an error above this marks a gate or a read that does not work
READOUT_MODELS = ('averaged', 'separate')
READOUT_LABELS = {'averaged': "averaged readout error (the stored study's model)",
                  'separate': 'the two kinds of readout error separately'}
SNAPSHOT_NOTE = ('calibration numbers of the qubits of the lines named under "lines" and their couplers, as the backend '
                 'object reported them; seconds for durations, T1 and T2; probabilities for errors; null = not given '
                 'by the backend (never guessed)')
REPORT_HEADING = ('Simulation of a device with exactly the stored calibration numbers (the rehearsal\'s error model); '
                  'a real device has errors the model leaves out.  Reported only: no rule uses these numbers.')
SAMPLING_NOTE = ('It draws %s shots per line for each circuit, as the stored pass-rate study did; the service returns '
                 '%s (%d randomised copies of %d shots), so these figures are very slightly pessimistic.')
ERROR_COLUMN_NOTE = ('"+-" is the sampling error of this simulation (sqrt(p(1-p)/trials)), not an error of the '
                     'device; where no trial or every trial passed, the 95% bound 3/trials is printed instead.')
READOUT_NOTE = ('The two readout models differ only in the shot noise left after the in-job readout correction, '
                'which removes either model exactly ("D exact" is the same); hold the lower figure against your '
                'decision.')


# ----------------------------------------------------------------------------------------------
# the snapshot
# ----------------------------------------------------------------------------------------------
def _num(v):
    """A finite float, or None (a missing or unreadable number is recorded as missing)."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _lines(lines):
    """{label: [x, y, z]} in CANDIDATE_LABELS order: a list of 2 to 6 lines is labelled A, B, ... in its order; a
    dict keeps its labels, which must be among CANDIDATE_LABELS (at least two of them).  The lines must be lines of
    three qubits, pairwise disjoint."""
    if isinstance(lines, dict):
        if not set(lines) <= set(CANDIDATE_LABELS):
            raise ValueError('line labels must be among %s, got %s' % (', '.join(CANDIDATE_LABELS), sorted(lines)))
        labs = [k for k in CANDIDATE_LABELS if k in lines]
        raw = [lines[k] for k in labs]
    else:
        raw = list(lines)
        labs = list(CANDIDATE_LABELS[:len(raw)])
    out = [[int(q) for q in ln] for ln in raw]
    if not 2 <= len(out) <= len(CANDIDATE_LABELS) or any(len(ln) != 3 for ln in out) or \
            len({q for ln in out for q in ln}) != 3 * len(out):
        raise ValueError('from 2 to %d pairwise disjoint lines of three qubits are needed, got %s'
                         % (len(CANDIDATE_LABELS), lines))
    return dict(zip(labs, out))


def _pair(pair, snapshot=None):
    """The pair of candidate labels a pass-rate simulation uses: two different labels among CANDIDATE_LABELS, in
    CANDIDATE_LABELS order; with a snapshot, both must be among its lines."""
    pair = tuple(pair)
    if len(pair) != 2 or len(set(pair)) != 2 or not set(pair) <= set(CANDIDATE_LABELS):
        raise ValueError('a pair of two different candidate labels among %s is needed, got %s'
                         % (', '.join(CANDIDATE_LABELS), list(pair)))
    pair = tuple(k for k in CANDIDATE_LABELS if k in pair)
    if snapshot is not None:
        lost = [k for k in pair if k not in (snapshot.get('lines') or {})]
        if lost:
            raise ValueError('the calibration snapshot holds no line %s (it holds %s)' % (
                ', '.join(lost), ', '.join(sorted(snapshot.get('lines') or {}))))
    return pair


def _key(qargs):
    return ','.join(str(int(q)) for q in qargs)


NO_ZONE = ' (time zone not given)'


def _iso(t):
    """ISO text of a calibration date.  A datetime without a time zone is stored with NO_ZONE appended, so that
    nobody reads it as UTC or as local time by mistake (second review, finding 7); a time-zone-aware one is stored
    as the backend gave it, offset included."""
    if t is None:
        return None
    try:
        text = t.isoformat()
    except AttributeError:
        return str(t)
    return text + NO_ZONE if getattr(t, 'tzinfo', None) is None else text


def _properties(backend):
    """backend.properties() where the backend has it; None otherwise or when it raises."""
    f = getattr(backend, 'properties', None)
    if f is None:
        return None
    try:
        return f()
    except Exception:  # noqa: BLE001 -- a backend without properties is a normal case, recorded as missing
        return None


def _qubit_property(props, q, name):
    """(value, date) of backend.properties().qubit_property(q)[name], or (None, None)."""
    if props is None:
        return None, None
    try:
        d = props.qubit_property(q)
    except Exception:  # noqa: BLE001
        return None, None
    v = d.get(name) if isinstance(d, dict) else None
    if v is None:
        return None, None
    if isinstance(v, (tuple, list)):
        return _num(v[0]), _iso(v[1]) if len(v) > 1 else None
    return _num(v), None


def snapshot_from_backend(backend, lines):
    """The calibration snapshot of the qubits of `lines` and their couplers (see the module docstring)."""
    lines = _lines(lines)
    tgt = backend.target
    missing = []
    six = [q for ln in lines.values() for q in ln]          # every qubit of the lines (six in round 1, 18 in round 2)
    pairs = set()
    for x, y, z in lines.values():
        pairs |= {(x, y), (y, x), (y, z), (z, y)}
    props = _properties(backend)
    if props is None:
        missing.append('backend.properties() (both kinds of readout error, calibration time)')
    qps = getattr(tgt, 'qubit_properties', None)
    n = int(tgt.num_qubits)
    snap = {'format': SNAPSHOT_FORMAT, 'note': SNAPSHOT_NOTE, 'backend': str(backend.name),
            'calibration_time': None, 'taken_utc': datetime.datetime.now(datetime.timezone.utc).strftime(
                '%Y-%m-%dT%H:%M:%SZ'),
            'num_qubits': n, 'dt': _num(getattr(tgt, 'dt', None)),
            'granularity': int(getattr(tgt, 'granularity', 1) or 1),
            'two_qubit_gate': None, 'lines': dict(lines),
            'qubits': {}, 'couplers': {}, 'instructions': {}, 'missing': missing}
    if snap['dt'] is None:
        missing.append('dt')
    if props is not None:
        snap['calibration_time'] = _iso(getattr(props, 'last_update_date', None))
        if snap['calibration_time'] is None:
            missing.append('calibration time')
        elif snap['calibration_time'].endswith(NO_ZONE):
            missing.append('time zone of the calibration time')
    # every instruction the target defines on the six qubits and the line couplers (error, duration)
    for name in sorted(tgt.operation_names):
        try:
            per = tgt[name]
        except KeyError:
            continue
        if per is None:
            continue                      # global (ideal) instruction, e.g. control flow: no numbers
        rec = {}
        for qargs, p in per.items():
            if qargs is None:
                continue
            qa = tuple(int(q) for q in qargs)
            if not ((len(qa) == 1 and qa[0] in six) or (len(qa) == 2 and qa in pairs)):
                continue
            rec[_key(qa)] = None if p is None else {'error': _num(getattr(p, 'error', None)),
                                                    'duration': _num(getattr(p, 'duration', None))}
        if rec:
            snap['instructions'][name] = rec
    try:
        import su3isa as I
        snap['two_qubit_gate'] = I.two_qubit_gate_name(backend)
    except Exception:  # noqa: BLE001
        missing.append('two-qubit gate name')
    gate = snap['two_qubit_gate']
    meas = snap['instructions'].get('measure', {})
    for q in six:
        qp = qps[q] if qps and q < len(qps) else None
        m = meas.get(str(q)) or {}
        d = {'t1': _num(getattr(qp, 't1', None)), 't2': _num(getattr(qp, 't2', None)),
             'frequency': _num(getattr(qp, 'frequency', None)),
             'readout_error': m.get('error'), 'measure_duration': m.get('duration')}
        # both kinds: from the target's measure properties if it carries them, else from backend.properties()
        p = (tgt['measure'].get((q,)) if 'measure' in tgt.operation_names else None)
        for kind in ('prob_meas1_prep0', 'prob_meas0_prep1'):
            v = _num(getattr(p, kind, None)) if p is not None else None
            if v is None:
                v, _ = _qubit_property(props, q, kind)
            d[kind] = v
        # the date of the qubit's readout numbers, which shows how old they are (second review, finding 7): the
        # date of P(0|1), else of P(1|0), else of the averaged error; null where the backend gives none
        d['readout_date'] = next((t for t in (_qubit_property(props, q, k)[1] for k in (
            'prob_meas0_prep1', 'prob_meas1_prep0', 'readout_error')) if t), None)
        for k, label in (('t1', 'T1'), ('t2', 'T2'), ('readout_error', 'averaged readout error'),
                         ('measure_duration', 'measurement length'), ('prob_meas1_prep0', 'P(1|0)'),
                         ('prob_meas0_prep1', 'P(0|1)')):
            if d[k] is None:
                missing.append('%s of qubit %d' % (label, q))
        # the single-qubit gates the exported circuits use: an absent entry, or one without an error or a length,
        # is missing (a missing gate error used to be simulated as an ideal gate, with nothing said)
        for g in SINGLE_QUBIT_GATES:
            e = snap['instructions'].get(g, {}).get(str(q))
            if e is None:
                missing.append('%s of qubit %d (no entry)' % (g, q))
                continue
            for k, label in (('error', 'error'), ('duration', 'length')):
                if e.get(k) is None:
                    missing.append('%s %s of qubit %d' % (g, label, q))
        snap['qubits'][str(q)] = d
    for lab, (x, y, z) in lines.items():
        cp = {}
        for name, (a, b) in (('x-y', (x, y)), ('y-z', (y, z))):
            ins = snap['instructions'].get(gate, {}) if gate else {}
            errs = [ins[k]['error'] for k in (_key((a, b)), _key((b, a))) if ins.get(k) and ins[k]['error'] is not None]
            durs = [ins[k]['duration'] for k in (_key((a, b)), _key((b, a)))
                    if ins.get(k) and ins[k]['duration'] is not None]
            cp[name] = {'qubits': [a, b], 'error': max(errs) if errs else None,
                        'duration': max(durs) if durs else None}
            present = [k for k in (_key((a, b)), _key((b, a))) if ins.get(k)]
            if not present:
                missing.append('%s of coupler %d-%d (no entry in either direction)' % (gate, a, b))
            elif not errs:
                missing.append('%s error of coupler %d-%d' % (gate, a, b))
            # a direction the backend lists without an error or a length is missing too: the exported circuits
            # may use exactly that direction
            for k in present:
                for f, label in (('error', 'error'), ('duration', 'length')):
                    if ins[k][f] is None and (f == 'duration' or errs):
                        missing.append('%s %s of coupler %s (this direction)' % (gate, label, k.replace(',', '->')))
        snap['couplers'][lab] = cp
    return snap


def load_snapshot(path):
    """A snapshot from a file holding one, or from a lines.json holding one under 'calibration'."""
    with open(path) as f:
        doc = json.load(f)
    if isinstance(doc, dict) and doc.get('format') == SNAPSHOT_FORMAT:
        return doc
    cal = doc.get('calibration') if isinstance(doc, dict) else None
    if isinstance(cal, dict) and cal.get('format') == SNAPSHOT_FORMAT:
        return cal
    raise ValueError('%s holds no calibration snapshot (format %r), neither at the top nor under "calibration"'
                     % (path, SNAPSHOT_FORMAT))


# ----------------------------------------------------------------------------------------------
# predicted repeat agreement
# ----------------------------------------------------------------------------------------------
def model_agreement(e0, e1):
    """((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2 (as su3rehearse.model_agreement; kept here so that the runner can
    print it without importing qiskit)."""
    return ((1 - e0) ** 2 + e0 ** 2 + (1 - e1) ** 2 + e1 ** 2) / 2


def predicted_agreement(snapshot, flag_below=AGREEMENT_FLAG, labels=None):
    """{'rows': [{layout, model_qubit, physical_qubit, e0, e1, agreement, flag}], 'any_flag', 'flag_below'}, for
    every line of the snapshot in CANDIDATE_LABELS order (labels: only those).
    agreement is None (and flag None) where P(1|0) or P(0|1) is missing; 'agreement_averaged' is the same formula
    with the averaged readout error for both kinds (what the rehearsal's model gives), shown beside it."""
    rows = []
    have = snapshot['lines']
    for lab in [k for k in CANDIDATE_LABELS if k in have and (labels is None or k in labels)]:
        x, y, z = snapshot['lines'][lab]
        for mq, q in (('q1', y), ('q0', z)):
            d = snapshot['qubits'].get(str(q), {})
            e0, e1, ea = d.get('prob_meas1_prep0'), d.get('prob_meas0_prep1'), d.get('readout_error')
            ag = model_agreement(e0, e1) if e0 is not None and e1 is not None else None
            rows.append({'layout': lab, 'model_qubit': mq, 'physical_qubit': q, 'e0': e0, 'e1': e1,
                         'agreement': ag, 'flag': None if ag is None else bool(ag < flag_below),
                         'agreement_averaged': model_agreement(ea, ea) if ea is not None else None})
    return {'flag_below': flag_below, 'rows': rows, 'any_flag': any(r['flag'] for r in rows),
            'any_missing': any(r['agreement'] is None for r in rows)}


# ----------------------------------------------------------------------------------------------
# exact noisy distributions of the exported circuits
# ----------------------------------------------------------------------------------------------
def _sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def read_index(export_folder, stage):
    """The export index of a stage, after checking it against its .sha256 file."""
    p = os.path.join(export_folder, 'index_stage%d.json' % stage)
    with open(p, 'rb') as f:
        raw = f.read()
    sp = os.path.join(export_folder, 'index_stage%d.sha256' % stage)
    if os.path.exists(sp):
        with open(sp) as f:
            want = f.read().split()[0]
        if _sha256_bytes(raw) != want:
            raise ValueError('%s does not have the sha256 its .sha256 file records' % p)
    return json.loads(raw)


def physical_circuit(qc, n):
    """The loaded OpenQASM 3 circuit (physical qubits $k, no quantum register) on one register 'q' of n qubits with
    qubit k at index k, as the transpiler returns it: the scheduler runs on such circuits only.  The instructions,
    their order and the classical registers are unchanged."""
    from qiskit import QuantumCircuit, QuantumRegister
    out = QuantumCircuit(QuantumRegister(n, 'q'), *qc.cregs)
    for ins in qc.data:
        out.append(ins.operation, [out.qubits[qc.find_bit(q).index] for q in ins.qubits], list(ins.clbits))
    return out


def _check_export_matches(idx, snapshot, pair=LAYOUT_LABELS):
    """The export index must name the snapshot's backend and, for the two labels of pair, the snapshot's lines;
    returns those two lines {label: [x, y, z]}."""
    return _export_lines(idx, snapshot, _pair(pair, snapshot))


def _labels(labels, snapshot):
    """One or more different candidate labels, all among the snapshot's lines, in CANDIDATE_LABELS order (the lines
    whose exported files a simulation of every pair reads; R19)."""
    labels = tuple(labels)
    if not labels or len(set(labels)) != len(labels) or not set(labels) <= set(CANDIDATE_LABELS):
        raise ValueError('one or more different candidate labels among %s are needed, got %s'
                         % (', '.join(CANDIDATE_LABELS), list(labels)))
    lost = [k for k in labels if k not in (snapshot.get('lines') or {})]
    if lost:
        raise ValueError('the calibration snapshot holds no line %s (it holds %s)' % (
            ', '.join(lost), ', '.join(sorted(snapshot.get('lines') or {}))))
    return tuple(k for k in CANDIDATE_LABELS if k in labels)


def _export_lines(idx, snapshot, pair):
    """_check_export_matches for any tuple of labels already checked (a pair, or the lines of every pair)."""
    if idx.get('backend') != snapshot['backend']:
        raise ValueError('the export is for %s, the calibration snapshot for %s' % (idx.get('backend'),
                                                                                   snapshot['backend']))
    have = idx.get('lines') or {}
    lost = [lab for lab in pair if lab not in have]
    if lost:
        raise ValueError('the export holds no line %s (it holds %s)' % (', '.join(lost), ', '.join(sorted(have))))
    lines = {lab: [int(q) for q in have[lab]] for lab in pair}
    if lines != {lab: [int(q) for q in snapshot['lines'][lab]] for lab in pair}:
        raise ValueError('the export uses lines %s, the calibration snapshot %s' % (lines, snapshot['lines']))
    return lines


def exported_distributions(snapshot, export_folder, stage, ids=None, asymmetric_readout=False, backend=None,
                           log=None, pair=LAYOUT_LABELS, labels=None):
    """{'lines', 'dists': {layout: {id: {key: p}}}, 'files', 'seconds'}: the exact noisy outcome probabilities of
    every exported circuit of a stage (or of `ids`) on the two lines of pair under the snapshot's errors.  The index
    must name the snapshot's backend and, for the pair, its lines, and every file must have the sha256 its index
    records.  labels (R19): one or more candidate labels in place of the pair (each line is simulated on its own, so
    a line's distributions do not depend on which other lines are simulated with it)."""
    import su3rehearse as R
    from qiskit import qasm3
    t0 = time.time()
    idx = read_index(export_folder, stage)
    lines = (_check_export_matches(idx, snapshot, pair) if labels is None
             else _export_lines(idx, snapshot, _labels(labels, snapshot)))
    be = backend or R.backend_from_snapshot(snapshot, asymmetric_readout)
    dev = R.Device(be, 'faithful')
    want = None if ids is None else set(ids)
    out = {'lines': lines, 'dists': {lab: {} for lab in lines}, 'files': {}}
    for e in idx['circuits']:
        if (want is not None and e['id'] not in want) or e['layout'] not in lines:
            continue
        path = os.path.join(export_folder, e['file'])
        with open(path, 'rb') as f:
            raw = f.read()
        if _sha256_bytes(raw) != e['sha256']:
            raise ValueError('%s does not have the sha256 its index records' % e['file'])
        qc = physical_circuit(qasm3.loads(raw.decode()), int(snapshot['num_qubits']))
        pq = e['physical_qubits']
        layout = [int(pq['q0']), int(pq['q1'])] + ([int(pq['q2'])] if 'q2' in pq else [])
        out['dists'][e['layout']][e['id']] = R.exact_distribution(R.schedule(qc, be), layout, dev)
        out['files']['%s__%s' % (e['id'], e['layout'])] = e['sha256']
    if want is not None:
        for lab in lines:
            lost = want - set(out['dists'][lab])
            if lost:
                raise ValueError('stage %d layout %s: not in the export: %s' % (stage, lab, sorted(lost)[:5]))
    out['seconds'] = time.time() - t0
    if log:
        log('  stage %d: %d exported files simulated (%.0f s)' % (stage, len(out['files']), out['seconds']))
    return out


# ----------------------------------------------------------------------------------------------
# the pass rate
# ----------------------------------------------------------------------------------------------
def _default_seed(snapshot, stage, shots, trials):
    h = hashlib.sha256(('predict_passrate|%s|%s|%d|%d|%d' % (
        snapshot['backend'], snapshot.get('calibration_time'), stage, shots, trials)).encode()).hexdigest()
    return int(h[:15], 16)


def tau_at(D, target=PASS_TARGET, step=TAU_GRID_STEP, slack=None):
    """The smallest tolerance on the `step` grid at which the fraction of trials with D <= tau (+ the rule's slack)
    is at least `target`; None if no finite tolerance does (missing values in more than 1 - target)."""
    import su3analysis as A
    slack = A.RULE_SLACK if slack is None else slack
    D = np.asarray(D, float)
    fin = np.sort(D[np.isfinite(D)])
    k = int(math.ceil(target * len(D))) - 1           # the order statistic that must lie within tau
    if k >= len(fin):
        return None
    j = int(math.ceil((fin[k] - slack) / step - 1e-9))
    tau = round(max(j, 1) * step, 6)
    while np.mean(D <= tau + slack) < target:          # guard against rounding at the grid point
        tau = round(tau + step, 6)
    return tau


# the instructions of an exported OpenQASM 3 file: 'name(args) $a, $b;' and 'reg[i] = measure $q;'
_MEASURE_LINE = re.compile(r'^\s*\w+\[\d+\]\s*=\s*measure\s+\$(\d+)\s*;')
_GATE_LINE = re.compile(r'^\s*([A-Za-z_]\w*)(?:\[[^\]]*\])?(?:\([^;]*\))?\s+(\$\d+(?:\s*,\s*\$\d+)*)\s*;')


def _instructions_of(text):
    """[(name, (physical qubits))] of an exported file, in order; barriers and delays are left out (a delay has no
    numbers of its own on any backend: Aer applies T1 and T2 during it)."""
    out = []
    for ln in text.splitlines():
        m = _MEASURE_LINE.match(ln)
        if m:
            out.append(('measure', (int(m.group(1)),)))
            continue
        m = _GATE_LINE.match(ln)
        if m and m.group(1) not in ('barrier', 'delay'):
            out.append((m.group(1), tuple(int(v) for v in re.findall(r'\$(\d+)', m.group(2)))))
    return out


def simulation_numbers(snapshot, export_folder, stages, ids=None, pair=LAYOUT_LABELS):
    """What the simulation of the exported circuits of `stages` reads from the snapshot, checked before anything is
    simulated (SPEC 12.13).  Returns {'missing': [...], 'broken': [...], 'instructions': {name: [qargs keys]},
    'qubits': [...]}: 'missing' names every number that is null or absent (the error and the length of every
    instruction the files use, on exactly the qubits and in exactly the direction they use it; T1, T2, both kinds of
    readout error, the averaged readout error and the measurement length of every qubit they touch; dt); 'broken'
    names every such error above BROKEN_ERROR (the value 1.0 is how a backend marks a gate that does not work).
    ids: {stage: ids} (default: the circuits the pass-rate rules use, su3passrates.needed_ids).  pair: the two candidate
    labels whose exported files are read (default A and B; round 2: the files of the other candidates are not
    simulated, so their numbers are not asked for)."""
    import su3passrates as SP
    used = {}
    qubits = set()
    for stage in stages:
        idx = read_index(export_folder, stage)
        want = set(ids[stage]) if ids and stage in ids else set(SP.needed_ids(stage))
        for e in idx['circuits']:
            if e['id'] not in want or e['layout'] not in pair:
                continue
            with open(os.path.join(export_folder, e['file'])) as f:
                for name, qa in _instructions_of(f.read()):
                    used.setdefault(name, set()).add(_key(qa))
                    qubits.update(qa)
    missing, broken = [], []
    if _num(snapshot.get('dt')) is None:
        missing.append('dt (the backend\'s time step)')
    ins = snapshot.get('instructions') or {}
    for name in sorted(used):
        for k in sorted(used[name], key=lambda s: [int(v) for v in s.split(',')]):
            where = ('qubit %s' % k) if ',' not in k else ('coupler %s' % k.replace(',', '->'))
            e = ins.get(name, {}).get(k)
            if e is None:
                missing.append('%s on %s (the backend lists no such gate there)' % (name, where))
                continue
            if name == 'measure':
                continue                  # the readout numbers are named below, with the qubit's own numbers
            if e.get('error') is None:
                missing.append('%s error on %s' % (name, where))
            elif e['error'] > BROKEN_ERROR:
                broken.append('%s on %s has error %.3g' % (name, where, e['error']))
            if e.get('duration') is None:
                missing.append('%s length on %s' % (name, where))
    for q in sorted(qubits):
        d = (snapshot.get('qubits') or {}).get(str(q)) or {}
        for k, label in (('t1', 'T1'), ('t2', 'T2'), ('readout_error', 'averaged readout error'),
                         ('prob_meas1_prep0', 'P(1|0)'), ('prob_meas0_prep1', 'P(0|1)'),
                         ('measure_duration', 'measurement length')):
            if d.get(k) is None:
                missing.append('%s of qubit %d' % (label, q))
            elif k in ('readout_error', 'prob_meas1_prep0', 'prob_meas0_prep1') and d[k] > BROKEN_ERROR:
                broken.append('the %s of qubit %d is %.3g' % (label, q, d[k]))
    return {'missing': missing, 'broken': broken, 'instructions': {k: sorted(v) for k, v in used.items()},
            'qubits': sorted(qubits)}


def check_simulation_numbers(snapshot, export_folder, stages, pair=LAYOUT_LABELS):
    """Raise ValueError, naming them, if the snapshot lacks a number the simulation reads, or gives a gate or a read
    an error above BROKEN_ERROR (SPEC 12.13).  The runner turns the ValueError into a refusal; no figure is given."""
    chk = simulation_numbers(snapshot, export_folder, stages, pair=pair)
    msgs = []
    if chk['missing']:
        msgs.append('The calibration snapshot of %s lacks %d number(s) that the simulation of the exported circuits '
                    'reads: %s.  A missing number would be simulated as a perfect gate or read, which gives a pass '
                    'rate that is too high, so no pass rate is given.  Take the snapshot again with "lines '
                    '--backend" once the backend reports these numbers.' % (
                        snapshot.get('backend'), len(chk['missing']), '; '.join(chk['missing'])))
    if chk['broken']:
        msgs.append('The calibration snapshot of %s gives an error above %.1f to what the exported circuits use: %s.  '
                    'A backend marks a gate or a read that does not work with the error 1.0; every circuit through '
                    'it fails, so a pass rate would only say 0 and none is given.  These lines cannot run with '
                    'this calibration: wait for the next calibration, or choose new lines before adoption.' % (
                        snapshot.get('backend'), BROKEN_ERROR, '; '.join(chk['broken'])))
    if msgs:
        raise ValueError('  '.join(msgs))
    return chk


def _readout_models(readout, asymmetric_readout):
    if readout is None:
        return ('separate',) if asymmetric_readout else READOUT_MODELS
    if isinstance(readout, str):
        readout = (readout,)
    readout = tuple(readout)
    if not readout or any(m not in READOUT_MODELS for m in readout) or len(set(readout)) != len(readout):
        raise ValueError('readout must name one or both of %s, got %r' % (READOUT_MODELS, readout))
    return readout


def service_shots(per_line):
    """Shots the service returns for `per_line` asked with gate randomisation at its defaults
    (qiskit_ibm_runtime TwirlingOptions: shots_per_randomization = max(64, ceil(shots/32)), and
    num_randomizations = ceil(shots / shots_per_randomization)): (returned, copies, shots per copy)."""
    spr = max(64, -(-int(per_line) // 32))
    n = -(-int(per_line) // spr)
    return n * spr, n, spr


def predict_passrate(snapshot, export_folder, shots=None, trials=N_TRIALS, seed=None, asymmetric_readout=False,
                     stages=(1, 2), log=None, keep_dists=False, readout=None, pair=LAYOUT_LABELS):
    """How often a device with exactly the snapshot's errors on the two lines of pair (candidate labels, default A
    and B) passes Stage 1 (looked and recorded form) at tau1 and
    Stage 2 at tau2, at `shots` per logical circuit (default: the parameters' shots).  seed: None (derived from
    the snapshot), an int, or {stage: int}.  readout: the readout models simulated, a tuple of 'averaged' (the
    averaged error for both kinds, the stored study's model) and 'separate' (P(1|0) and P(0|1)); default both
    (asymmetric_readout=True alone means ('separate',), as before).  Both models are drawn with the same seed.
    Before anything is simulated, check_simulation_numbers refuses (ValueError) a snapshot that lacks a number the
    simulation reads or marks a gate or a read as not working.  Returns a dict: 'rules' holds the first model's
    rules (the averaged one when it is simulated), 'rules_by_readout' every model's; format_report prints it."""
    import su3rehearse as R
    import su3passrates as SP
    import su3analysis as A
    t0 = time.time()
    models = _readout_models(readout, asymmetric_readout)
    pair = _pair(pair, snapshot)
    for stage in stages:                   # the export must be of this snapshot's backend and lines, first
        _check_export_matches(read_index(export_folder, stage), snapshot, pair)
    check_simulation_numbers(snapshot, export_folder, stages, pair)
    tol = MF.PARAMS['tolerances']
    taus = {'s1_look': float(tol['tau1']), 's1_recorded': float(tol['tau1']), 's2': float(tol['tau2'])}
    out = {'heading': REPORT_HEADING, 'backend': snapshot['backend'],
           'calibration_time': snapshot.get('calibration_time'),
           'lines': {lab: snapshot['lines'][lab] for lab in pair}, 'pair': list(pair),
           'export_folder': os.path.abspath(export_folder), 'trials': int(trials),
           'asymmetric_readout': models == ('separate',), 'readout_models': list(models), 'taus': taus,
           'rules': {}, 'rules_by_readout': {m: {} for m in models},
           'agreement': predicted_agreement(snapshot, labels=pair), 'missing': list(snapshot.get('missing') or [])}
    if keep_dists:
        out['dists'] = {} if len(models) == 1 else {m: {} for m in models}
    for model in models:
        be = R.backend_from_snapshot(snapshot, model == 'separate')
        for stage in stages:
            S = int(shots or MF.PARAMS['shots']['per_logical_circuit']['stage%d' % stage])
            sd = _stage_seed(seed, snapshot, stage, S, trials)
            if log:
                log('  readout model: %s' % READOUT_LABELS[model])
            ed = exported_distributions(snapshot, export_folder, stage, ids=SP.needed_ids(stage),
                                        asymmetric_readout=model == 'separate', backend=be, log=log, pair=pair)
            if keep_dists:
                (out['dists'] if len(models) == 1 else out['dists'][model])[stage] = ed['dists']
            out['rules_by_readout'][model].update(_stage_rules(ed['dists'], stage, S, trials, sd, model, taus))
    out['rules'] = out['rules_by_readout'][models[0]]
    out['seconds'] = time.time() - t0
    return out


def _stage_seed(seed, snapshot, stage, S, trials):
    """The seed of a stage's draws: seed None (derived from the snapshot), an int, or {stage: int}."""
    if isinstance(seed, dict):
        return int(seed[stage])
    if seed is not None:
        return int(seed)
    return _default_seed(snapshot, stage, S, trials)


def _stage_rules(dists, stage, S, trials, sd, model, taus):
    """{rule: summary} of one stage on the lines of dists ({label: {id: {key: p}}}, two lines): the pass-rate study's
    sampling and rules (su3passrates.run_case, on these distributions), drawn with seed sd."""
    import su3passrates as SP
    import su3analysis as A
    out = {}
    forms = ('look', 'recorded') if stage == 1 else ('look',)
    engs = {f: SP.Engine(stage, None, f) for f in forms}
    circuits = sorted(set().union(*[set(e.circuits) for e in engs.values()]))
    regs = {}
    for e in engs.values():
        regs.update(e.regs)
    rng = np.random.default_rng(sd)
    counts = SP.draw_counts(dists, regs, circuits, S // 2, trials, rng)
    for f, eng in engs.items():
        res = eng.evaluate(counts)
        ex = eng.evaluate(SP.exact_freqs(dists, eng.regs, eng.circuits))
        rule = 's2' if stage == 2 else 's1_' + f
        s = SP.summarise_rule(res, eng.scored, trials, exact=[float(x) for x in ex['dev'][0]])
        p = float(np.mean(res['D'] <= taus[rule] + A.RULE_SLACK))
        se = math.sqrt(p * (1 - p) / trials)
        s.update({'stage': stage, 'shots_per_logical_circuit': S, 'shots_per_line': S // 2,
                  'service_shots_per_line': service_shots(S // 2)[0], 'seed': sd, 'tau': taus[rule],
                  'readout_model': model, 'pass_at_tau': p, 'pass_at_tau_sd': se,
                  # where no trial or every trial passed, the 95% bound of the rule of three
                  'pass_at_tau_bound': (['below', 3.0 / trials] if p == 0.0 else
                                        ['above', 1.0 - 3.0 / trials] if p == 1.0 else None),
                  'within_sampling_error_of_95': bool(abs(p - PASS_TARGET) < 2 * se),
                  'tau_grid_95': tau_at(res['D']),
                  'D_exact': float(ex['D'][0]) if np.isfinite(ex['D'][0]) else None,
                  'worst_exact': eng.scored[int(np.nanargmax(np.abs(ex['dev'][0])))]
                  if np.isfinite(ex['D'][0]) else None})
        out[rule] = s
    return out


# ----------------------------------------------------------------------------------------------
# every pair of candidate lines (round 2, DESIGN_FINAL R19; information only)
# ----------------------------------------------------------------------------------------------
PAIRS_HEADING = ('Predicted pass rates of every pair of candidate lines (round 2, R19).  Information only: no rule of '
                 'the pre-registration reads this table; the lines of Stages 1 and 2 are chosen by the check of Stage '
                 '0 alone.')
PAIRS_SHARING_NOTE = ('Each line\'s exact distributions are computed once per readout model and stage and shared by '
                      'the pairs it is in (every exported file runs on its own line); every pair is drawn with the '
                      'same seed, the seed a simulation of that pair alone uses (predict_passrate with pair=), so a '
                      'row equals that simulation exactly.  The two lines of a pair are drawn one after the other in '
                      'the order of their labels, so the draws of a common line are shared only where it is the first '
                      'line of both pairs (A in (A, B) and in (A, C)); everywhere else they differ.')
PAIRS_COLUMNS_NOTE = ('"D exact" is the largest distance of the infinite-shot two-line average from the prediction; '
                      '"tau 95%" is the smallest tolerance on the 0.005 grid at which 95 of 100 trials pass ("none": '
                      'no finite one).  A pass probability marked "~" lies less than twice its sampling error from '
                      '0.95.')


def all_pairs(labels):
    """Every pair of labels, in the order (A, B), (A, C), ..., (E, F)."""
    labels = tuple(labels)
    return [(a, b) for i, a in enumerate(labels) for b in labels[i + 1:]]


def predict_passrate_pairs(snapshot, export_folder, shots=None, trials=N_TRIALS, seed=None, stages=(1, 2), log=None,
                           readout=None):
    """predict_passrate for every pair of the snapshot's candidate lines (15 pairs for six lines; R19), both readout
    models by default.  Each line's exact distributions are computed once per readout model and stage
    (exported_distributions with labels=) and shared by its pairs; each pair is drawn with the seed predict_passrate
    uses (it does not depend on the pair), so every row equals predict_passrate(..., pair=that pair).  A line whose
    numbers check_simulation_numbers refuses gets no figure in any of its pairs, with the reason ('refused_lines');
    ValueError when fewer than two lines are left, or when the export does not hold the snapshot's lines.  Returns
    {'pairs': [{'pair', 'rules_by_readout' or 'refused'}], 'lines', 'labels', 'agreement', ...}; format_pairs_report
    prints it."""
    import su3rehearse as R
    import su3passrates as SP
    t0 = time.time()
    models = _readout_models(readout, False)
    labels = _labels([k for k in CANDIDATE_LABELS if k in (snapshot.get('lines') or {})], snapshot)
    if len(labels) < 2:
        raise ValueError('the calibration snapshot holds fewer than two candidate lines (%s)' % ', '.join(labels))
    for stage in stages:                   # the export must be of this snapshot's backend and lines, first
        _export_lines(read_index(export_folder, stage), snapshot, labels)
    refused = {}
    for lab in labels:
        try:
            check_simulation_numbers(snapshot, export_folder, stages, pair=(lab,))
        except ValueError as e:
            refused[lab] = str(e)
    good = tuple(lab for lab in labels if lab not in refused)
    if len(good) < 2:
        raise ValueError('fewer than two candidate lines can be simulated: %s' % '  '.join(
            'line %s: %s' % kv for kv in refused.items()))
    tol = MF.PARAMS['tolerances']
    taus = {'s1_look': float(tol['tau1']), 's1_recorded': float(tol['tau1']), 's2': float(tol['tau2'])}
    rows = []
    for pr in all_pairs(labels):
        bad = [lab for lab in pr if lab in refused]
        rows.append({'pair': list(pr), 'refused': ('line %s: its calibration numbers are refused (below)'
                                                   % ' and '.join(bad)) if bad else None,
                     'rules_by_readout': None if bad else {m: {} for m in models}})
    out = {'heading': PAIRS_HEADING, 'backend': snapshot['backend'], 'calibration_time': snapshot.get('calibration_time'),
           'lines': {lab: snapshot['lines'][lab] for lab in labels}, 'labels': list(labels),
           'export_folder': os.path.abspath(export_folder), 'trials': int(trials), 'readout_models': list(models),
           'taus': taus, 'pairs': rows, 'refused_lines': refused, 'seeds': {},
           'agreement': predicted_agreement(snapshot, labels=labels), 'missing': list(snapshot.get('missing') or []),
           'seconds_distributions': 0.0}
    for model in models:
        be = R.backend_from_snapshot(snapshot, model == 'separate')
        for stage in stages:
            S = int(shots or MF.PARAMS['shots']['per_logical_circuit']['stage%d' % stage])
            sd = _stage_seed(seed, snapshot, stage, S, trials)
            out['seeds'][str(stage)] = sd
            if log:
                log('  readout model: %s' % READOUT_LABELS[model])
            ed = exported_distributions(snapshot, export_folder, stage, ids=SP.needed_ids(stage),
                                        asymmetric_readout=model == 'separate', backend=be, log=log, labels=good)
            out['seconds_distributions'] += ed['seconds']
            for row in rows:
                if row['refused'] is None:
                    d = {lab: ed['dists'][lab] for lab in row['pair']}
                    row['rules_by_readout'][model].update(_stage_rules(d, stage, S, trials, sd, model, taus))
    out['seconds'] = time.time() - t0
    return out


def _pair_cell(s):
    """'0.9572 +- 0.0020' (or the 95% bound), '~' when within twice the sampling error of 0.95."""
    return _pass_cell(s) + (' ~' if s.get('within_sampling_error_of_95') else '')


def format_pairs_report(r):
    """One plain table of predict_passrate_pairs' result: per pair one row per readout model, with Stage 1 looked,
    Stage 1 recorded and Stage 2 (pass probability +- sampling error, D exact, tau 95%)."""
    names = (('s1_look', 'Stage 1 looked'), ('s1_recorded', 'Stage 1 recorded'), ('s2', 'Stage 2'))
    first = next((row['rules_by_readout'] for row in r['pairs'] if row['rules_by_readout']), {})
    one = next(iter(first.values()), {})
    per_line = sorted({s['shots_per_line'] for s in one.values() if 'shots_per_line' in s}) or [2000]
    ret = [service_shots(n) for n in per_line]
    rules = [(k, n) for k, n in names if k in one]
    L = [r['heading'], REPORT_HEADING,
         SAMPLING_NOTE % ('/'.join('{:,}'.format(n) for n in per_line), '/'.join('{:,}'.format(x[0]) for x in ret),
                          ret[0][1], ret[0][2]),
         'backend %s, calibration %s; candidate lines %s; %d trials per figure.' % (
             r['backend'], r.get('calibration_time') or 'time not given',
             ', '.join('%s %s' % (lab, r['lines'][lab]) for lab in r['labels']), r['trials']),
         'readout models: averaged = %s; separate = %s.' % (READOUT_LABELS['averaged'], READOUT_LABELS['separate']),
         '']
    cell = '%-22s %7s %7s'
    L.insert(-1, 'shots per logical circuit: %s (half on each line of the pair).' % ', '.join(
        '%s %s' % (n, '{:,}'.format(one[k]['shots_per_logical_circuit'])) for k, n in rules))
    L.append('  %-6s %-9s ' % ('pair', 'readout') + '  '.join(
        '%-38s' % ('%s (tau %.3f)' % (n, one[k]['tau'])) for k, n in rules))
    L.append('  %-6s %-9s ' % ('', '') + '  '.join('%-38s' % (cell % ('pass +- sampling error', 'D exact', 'tau 95%'))
                                                   for _k, _n in rules))
    for row in r['pairs']:
        tag = '%s, %s' % tuple(row['pair'])
        if row['refused']:
            L.append('  %-6s no figure: %s' % (tag, row['refused']))
            continue
        for i, m in enumerate(m for m in READOUT_MODELS if m in row['rules_by_readout']):
            by = row['rules_by_readout'][m]
            L.append('  %-6s %-9s ' % (tag if i == 0 else '', m) + '  '.join(
                '%-38s' % (cell % (_pair_cell(by[k]), _f(by[k]['D_exact']),
                                   _f(by[k]['tau_grid_95'], '%.3f') if by[k]['tau_grid_95'] is not None else 'none'))
                for k, _n in rules))
    L += ['', '  ' + PAIRS_COLUMNS_NOTE, '  ' + ERROR_COLUMN_NOTE, '  ' + PAIRS_SHARING_NOTE]
    if len(r['readout_models']) > 1:
        L.append('  ' + READOUT_NOTE)
    ag = r['agreement']
    L.append('')
    L.append('  predicted repeat agreement of a look ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2, marked * below %.2f:'
             % ag['flag_below'])
    for row in ag['rows']:
        L.append('    layout %s %s (qubit %3d): P(1|0) %s  P(0|1) %s  agreement %s%s   (from the averaged error %s)' % (
            row['layout'], row['model_qubit'], row['physical_qubit'], _f(row['e0']), _f(row['e1']),
            _f(row['agreement']), ' *' if row['flag'] else ('  (missing)' if row['flag'] is None else ''),
            _f(row['agreement_averaged'])))
    if r.get('refused_lines'):
        L.append('')
        L.append('  lines without a figure (their calibration numbers are refused before any simulation):')
        for lab, why in r['refused_lines'].items():
            L.append('    line %s: %s' % (lab, why))
    if r.get('missing'):
        L.append('  not given by the backend (left out, not guessed): %s' % '; '.join(r['missing']))
    return '\n'.join(x.rstrip() for x in L) + '\n'


def _f(v, fmt='%.4f'):
    return '--' if v is None else fmt % v


def _pass_cell(s):
    """'0.9526 +- 0.0021', or the 95% bound where no trial or every trial passed (the error would print 0)."""
    b = s.get('pass_at_tau_bound')
    if b:
        return '%-6s %s %.4f' % ('%g' % s['pass_at_tau'], '<' if b[0] == 'below' else '>', b[1])
    return '%.4f +- %.4f' % (s['pass_at_tau'], s['pass_at_tau_sd'])


def format_report(r):
    """A short plain table of predict_passrate's result: one row per rule and readout model."""
    by = r.get('rules_by_readout') or {('separate' if r.get('asymmetric_readout') else 'averaged'): r['rules']}
    first = next(iter(by.values()), {})
    per_line = sorted({s['shots_per_line'] for s in first.values() if 'shots_per_line' in s}) or [2000]
    ret = [service_shots(n) for n in per_line]
    L = [r['heading'],
         SAMPLING_NOTE % ('/'.join('{:,}'.format(n) for n in per_line), '/'.join('{:,}'.format(x[0]) for x in ret),
                          ret[0][1], ret[0][2]),
         'backend %s, calibration %s, lines %s; %d trials per figure.' % (
             r['backend'], r.get('calibration_time') or 'time not given',
             ', '.join('%s %s' % (lab, r['lines'][lab]) for lab in CANDIDATE_LABELS if lab in r['lines']),
             r['trials']),
         '',
         '    %-50s %-20s %9s  %s' % ('readout model in the simulation', 'pass probability', 'D exact',
                                     'smallest tau on the 0.005 grid passing 95%'),
         '    %-50s %-20s' % ('', '+- sampling error'),
         '    %-50s %-20s' % ('', 'of this simulation')]
    names = {'s1_look': 'Stage 1 looked', 's1_recorded': 'Stage 1 recorded', 's2': 'Stage 2'}
    near = False
    for rule in ('s1_look', 's1_recorded', 's2'):
        rows = [(m, by[m][rule]) for m in READOUT_MODELS if rule in by.get(m, {})]
        if not rows:
            continue
        s0 = rows[0][1]
        L.append('  %s (tau %.3f, %s shots per logical circuit):' % (names[rule], s0['tau'],
                                                                     '{:,}'.format(s0['shots_per_logical_circuit'])))
        for model, s in rows:
            mark = ''
            if s.get('within_sampling_error_of_95'):
                mark, near = '  (within sampling error of 95%)', True
            L.append('    %-50s %-20s %9s  %s%s' % (
                READOUT_LABELS[model], _pass_cell(s), _f(s['D_exact']),
                _f(s['tau_grid_95'], '%.3f') if s['tau_grid_95'] is not None else 'none', mark))
    L.append('  ' + ERROR_COLUMN_NOTE)
    if near:
        L.append('  A figure marked "(within sampling error of 95%)" lies less than twice its sampling error from '
                 '0.95: whether it is above or below 0.95, and the grid tolerance beside it, may change by one step '
                 'with another seed or more trials.')
    if len(by) > 1:
        L.append('  ' + READOUT_NOTE)
    ag = r['agreement']
    L.append('')
    L.append('  predicted repeat agreement of a look ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2, marked * below %.2f:'
             % ag['flag_below'])
    for row in ag['rows']:
        L.append('    layout %s %s (qubit %3d): P(1|0) %s  P(0|1) %s  agreement %s%s   (from the averaged error %s)' % (
            row['layout'], row['model_qubit'], row['physical_qubit'], _f(row['e0']), _f(row['e1']),
            _f(row['agreement']), ' *' if row['flag'] else ('  (missing)' if row['flag'] is None else ''),
            _f(row['agreement_averaged'])))
    if r.get('missing'):
        L.append('  not given by the backend (left out, not guessed): %s' % '; '.join(r['missing']))
    return '\n'.join(x.rstrip() for x in L) + '\n'


# ----------------------------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------------------------
def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='calibration snapshot and predicted pass rate (offline; reported only)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    a1 = sub.add_parser('passrate', help='predicted pass rate of a device with exactly the stored calibration')
    a1.add_argument('--lines', required=True, help='lines.json (snapshot under "calibration") or a snapshot file')
    a1.add_argument('--isa', required=True, help='the export folder of that backend, e.g. isa/<backend>')
    a1.add_argument('--trials', type=int, default=N_TRIALS)
    a1.add_argument('--seed', type=int, default=None)
    a1.add_argument('--readout', choices=('both',) + READOUT_MODELS, default='both',
                    help='readout model(s) simulated: both (default), averaged (the stored study\'s model) or '
                         'separate (P(1|0) and P(0|1))')
    a1.add_argument('--asymmetric-readout', action='store_true',
                    help='the same as --readout separate (kept from the first version)')
    a1.add_argument('--json', default=None, help='also write the full result to this file')
    a2 = sub.add_parser('snapshot', help='the snapshot of a stored fake backend on its ranked lines')
    a2.add_argument('--fake', required=True)
    a2.add_argument('--out', default=None)
    a = ap.parse_args(argv)
    if a.cmd == 'snapshot':
        import su3isa as I
        be = I.fake_backend(a.fake)
        snap = snapshot_from_backend(be, [list(ln) for ln in I.rank_lines(be)['lines']])
        text = json.dumps(snap, indent=1, sort_keys=True) + '\n'
        if a.out:
            with open(a.out, 'w') as f:
                f.write(text)
        else:
            sys.stdout.write(text)
        return 0
    if a.trials < 100:
        ap.error('--trials must be at least 100')
    snap = load_snapshot(a.lines)
    readout = 'separate' if a.asymmetric_readout else (None if a.readout == 'both' else a.readout)
    try:
        r = predict_passrate(snap, a.isa, trials=a.trials, seed=a.seed, readout=readout,
                             log=lambda m: print(m, file=sys.stderr, flush=True))
    except ValueError as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 2
    sys.stdout.write(format_report(r))
    if a.json:
        import su3analysis as A
        with open(a.json, 'w') as f:
            json.dump(A._clean(r), f, indent=1, allow_nan=False)
            f.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
