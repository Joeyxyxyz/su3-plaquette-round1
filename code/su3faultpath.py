"""su3faultpath.py -- round 2's stored whole-path rehearsal with planted readout faults (DESIGN_FINAL R18 (i)).

Every arm of the package is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand.  This module asks nothing of a device.  It runs the runner's own command

    run_su3.py rehearse --fake FakeMarrakesh --seed 20261202 [--fault QUBIT:0.3 ...] [--stage 0]

(the ranking of six candidate lines, the six-line export, Stage 0 on 96 pubs in qiskit-ibm-runtime's local mode,
fetch, validate with the check of each line and the selection, then Stages 1 and 2 on the selected lines) in three
scenarios, each in its own work folder, and keeps the deterministic outcome of each:

    clean              no fault                                       expected: Stage 0 PASS, 6 of 6, selection A, B
    fault_q1_A         P(0|1) = 0.30 on q1 of candidate A             expected: A does not pass the check on the
                                                                      readout limit; selection B, C; Stages 1 and 2
                                                                      on B and C only
    faults_q1_A_to_E   P(0|1) = 0.30 on q1 of each of A, B, C, D, E   expected: Stage 0 FAIL, 1 of 6, Stage 1 refused

The fault is put into the simulation AFTER the ranking and the export (run_su3.plant_readout_faults): the ranking,
the export and every calibration number the runner reads still show the stored snapshot, as in round 1, where one
qubit read far worse in the job than the calibration said.  q1 of a candidate is the physical qubit its exported
files place model qubit q1 on (read from the clean scenario's export index; the middle qubit y of the line).

WHAT THIS CANNOT TEST.  The simulator's local mode ignores gate randomisation and the idle pulses (dynamical
decoupling): no offline rehearsal tests them, this one included.  It also has no crosstalk, no drift and no fault
other than the planted reads.  A rehearsal's every result reads "NOT as pre-registered" (it carries the deviations
of a rehearsal and of the draft pre-registration), as in round 1's rehearsals.

STORED (rehearsal/faultpath/summary.json and summary.txt; the text is written from the JSON).  Deterministic fields
only: the snapshot, the seed, the faults (qubit, P(0|1), the stored calibration's numbers of that qubit and what the
simulation's noise model reads), the candidates (label, rank, line, q1), and per scenario: Stage 0's verdict and
label, which candidates passed and why not (the reasons without their measured values: which circuit or which read
of which kind), n of 6, the selection, round 1's three consequences, the sentences the result prints, the lines the
job ran on; Stages 1 and 2: verdict, label, variant, looked arms dropped or not, gate randomisation, the lines the
job ran on, D and the name of its worst scored number with that number's difference from its prediction (deterministic:
the seed fixes every draw; judgement B10 of attack round 1); or the refusal text of Stage 1 (the work folder written
as <workdir>).  No job id, no time, no count.  Beside them, read from the stored study rehearsal/summary_faithful.json
(round 1's, byte-identical to commit 2300201): the exact model's difference of s1_g100_Ustep_n04:A after its correction
by the reference arm on lines A and B of this snapshot (the model behind the predicted pass rates).

THE STAGE 1 AND STAGE 2 VERDICTS OF A REHEARSAL ARE ONE SEEDED DRAW, NOT EVIDENCE ABOUT PASS RATES (judgement B10
and its addendum).  Every rehearsal with the same --seed repeats the same random draws for the
circuit in the same place of a job, whichever line it runs on.  The limits of the stored summary say so, and run
refuses to write a summary whose stored figures do not bear that sentence out: the same scored number is the worst of
Stage 1 (s1_g100_Ustep_n04:A) and of Stage 2 (s2_g150_M:X) in both scenarios that reached them, and the Stage 1 FAIL of
fault_q1_A rests on that Stage 1 number alone.  The same expectations hold the three other stages that ran to the PASS
this seeded run gave (clean's Stages 1 and 2, fault_q1_A's Stage 2) and the stored fields of each stage that was sent
to each other and to the scenario's Stage 0 part (sent_stage_problems; judgement X4 of check round 2).  They describe
this one seeded run of a rehearsal and are no rule of the device test.

COMMANDS (offline; nothing here contacts any service)
    <python> -I -B code/su3faultpath.py run [--work DIR]      every scenario, every stage it reaches; writes the two
                                                              stored files (refuses to write them unless every
                                                              scenario's outcome is the expected one above)
    <python> -I -B code/su3faultpath.py verify [--full] [--work DIR]
                                                              re-derives and compares with the stored files; writes
                                                              nothing into the package.  Without --full: the Stage 0
                                                              part of every scenario (Stage 0 alone in each folder,
                                                              plus the attempt at Stage 1 after the FAIL of
                                                              faults_q1_A_to_E) and every stored top-level field
                                                              (judgement B5), and the expectations applied to the
                                                              STORED document as well (for a stage that was sent
                                                              they tie its stored fields to each other and to the
                                                              Stage 0 part, sent_stage_problems below: what is
                                                              left to --full there is a change of D that stays on
                                                              its side of tau); with --full: everything, and
                                                              the two files byte for byte.  Both: a file in
                                                              rehearsal/faultpath/ other than the two is flagged
                                                              (judgement B6).  Exit 0 = same, 1 = differs.
The export is made once, by the first scenario's rehearse; the later scenarios' folders get a byte copy of it before
their rehearse runs (rehearse skips an export that is there, and its Stage 0 analysis refuses an export whose lines
or hash are not those the job record pins).  The work folders go into --work (default: a new temporary folder,
removed at the end).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)
PKG = os.path.dirname(_HERE)
OUT_DIR = os.path.join(PKG, 'rehearsal', 'faultpath')
OUT_JSON = os.path.join(OUT_DIR, 'summary.json')
OUT_TXT = os.path.join(OUT_DIR, 'summary.txt')

FORMAT = 'su3faultpath summary 2'
SNAPSHOT = 'FakeMarrakesh'
SEED = 20261202                   # the runner's default rehearsal seed, given explicitly
FAULT_P01 = 0.30                  # round 1's line B read P(0|1) = 0.305 on its q1 (physical qubit 6)
LABELS = ('A', 'B', 'C', 'D', 'E', 'F')
SCENARIOS = (
    dict(name='clean', faults_on=(),
         what='no fault'),
    dict(name='fault_q1_A', faults_on=('A',),
         what='P(0|1) = 0.30 on q1 of candidate A, after the ranking and the export'),
    dict(name='faults_q1_A_to_E', faults_on=('A', 'B', 'C', 'D', 'E'),
         what='P(0|1) = 0.30 on q1 of each of candidates A, B, C, D and E, after the ranking and the export'),
)
EXPECTED = {
    'clean': dict(verdict='PASS', n_passed=6, selected=['A', 'B'], not_passing=[], later=['A', 'B'],
                  later_pass=('stage1', 'stage2')),
    'fault_q1_A': dict(verdict='PASS', n_passed=5, selected=['B', 'C'], not_passing=['A'], later=['B', 'C'],
                       later_pass=('stage2',)),
    'faults_q1_A_to_E': dict(verdict='FAIL', n_passed=1, selected=[], not_passing=['A', 'B', 'C', 'D', 'E'],
                             later=None, later_pass=()),
}
# the tolerances of Stages 1 and 2 (su3manifest.PARAMS['tolerances']: tau1, tau2; tests/test_faultpath.py compares them)
TAU = {'stage1': 0.05, 'stage2': 0.04}
USTEP = 's1_g100_Ustep_n04:A'       # Stage 1's worst scored number in both scenarios (the seeded draw; B10, addendum)
S2WORST = 's2_g150_M:X'            # Stage 2's worst scored number in both scenarios (the same seeded draw)
EXACT_SOURCE = os.path.join(PKG, 'rehearsal', 'summary_faithful.json')
STORED_FILES = ('summary.json', 'summary.txt')
LIMITS = ('The simulator\'s local mode ignores gate randomisation and the idle pulses (dynamical decoupling): this '
          'rehearsal tests neither, and no offline rehearsal does.',
          'The fault is a planted readout error of one qubit or of several; the simulation has no crosstalk, no drift '
          'and no other fault.',
          'Every result of a rehearsal reads "NOT as pre-registered": it carries the deviations of a rehearsal and of '
          'the draft pre-registration, as round 1\'s rehearsals did.',
          'The Stage 1 and Stage 2 verdicts of this rehearsal are one seeded draw, not evidence about pass rates.  '
          'Every rehearsal with the same --seed repeats the same random draws for the circuit in the same place of a '
          'job, whichever line it runs on.  So the same scored number is the worst of its stage in both scenarios '
          'above that reached Stages 1 and 2 (Stage 1: %s after its correction by the reference arm; Stage 2: %s; D '
          'and the worst number\'s difference are stored with each), and the Stage 1 FAIL of fault_q1_A rests on %s '
          'alone.  That the same number is the worst in both does not come from a difference between the simulator\'s '
          'local mode and the exact model behind the predicted pass rates; that model puts the same Stage 1 number on '
          'lines A and B of this snapshot a little below its prediction (the line exact_model of this summary).'
          % (USTEP, S2WORST, USTEP))
NOT_A_STUDY_FILE = 'a file the study does not write (only %s are stored here)' % ' and '.join(STORED_FILES)
NOT_RE_DERIVED_BY_DEFAULT = ('verify without --full re-derives the Stage 0 part of every scenario (Stage 0 verdict, '
                             'label, candidates passed and why not, n of 6, selection, consequences, the lines Stage 0 '
                             'ran on, the faults), the refusal of Stage 1 after the FAIL of faults_q1_A_to_E and every '
                             'top-level field, and applies the expectations to the stored document; the Stage 1 and '
                             'Stage 2 parts of clean and fault_q1_A are re-derived by verify --full only')

_READOUT_RE = re.compile(r'^final readout error of (\S+): e0 ([0-9.]+), e1 ([0-9.]+) \(both must be below ([0-9.]+)\)$')
_TIE_RE = re.compile(r'^(\S+): a tie for the most frequent outcome .*$')
_RUNS_RE = re.compile(r'^(\S+) has \S+ runs, fewer than the \S+ sent$')


def norm_reason(text):
    """A reason why a candidate did not pass the check, without its measured values (deterministic fields only):
    'final readout error of fin1: e1 not below 0.050', '<cid>: a tie for the most frequent outcome',
    '<cid>: fewer runs than were sent'; any other reason is kept as written."""
    m = _READOUT_RE.match(text)
    if m:
        lim = float(m.group(4))
        bad = [k for k, v in (('e0', m.group(2)), ('e1', m.group(3))) if not float(v) < lim]
        return 'final readout error of %s: %s not below %s' % (m.group(1), ' and '.join(bad) or 'none', m.group(4))
    m = _TIE_RE.match(text)
    if m:
        return '%s: a tie for the most frequent outcome' % m.group(1)
    m = _RUNS_RE.match(text)
    if m:
        return '%s: fewer runs than were sent' % m.group(1)
    return text


def _read(path):
    with open(path) as f:
        return json.load(f)


def _pub_labels(job_record):
    seen = []
    for _cid, lab, _h in job_record.get('pubs') or []:
        if lab not in seen:
            seen.append(lab)
    return [x for x in LABELS if x in seen] + sorted(x for x in seen if x not in LABELS)


def _rehearse(wd, faults, stage, log):
    """run_su3.py rehearse in wd; returns (exit code, the output text, seconds)."""
    cmd = [sys.executable, '-I', '-B', os.path.join(_HERE, 'run_su3.py'), 'rehearse', '--fake', SNAPSHOT,
           '--workdir', wd, '--seed', str(SEED)]
    for q in faults:
        cmd += ['--fault', '%d:%s' % (q, repr(FAULT_P01))]
    if stage is not None:
        cmd += ['--stage', str(stage)]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=PKG, capture_output=True, text=True)
    out = r.stdout + r.stderr
    with open(log, 'a') as f:
        f.write('$ %s\n%s\n(exit %d)\n' % (' '.join(cmd), out, r.returncode))
    return r.returncode, out, time.time() - t0


_JOB_ID_RE = re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b')


def _refusal(out, wd):
    """The REFUSED text of a refused rehearse (its last line starting with REFUSED), the work folder as <workdir> and a
    job id of the simulator's local mode (a new one in every run) as <job id>: deterministic fields only."""
    lines = [ln.strip() for ln in out.splitlines() if ln.strip().startswith('REFUSED')]
    if not lines:
        return None
    t = _JOB_ID_RE.sub('<job id>', lines[-1])
    for form in (os.path.realpath(wd), os.path.abspath(wd)):
        t = t.replace(form, '<workdir>')
    rel = os.path.relpath(os.path.realpath(wd), PKG)
    return t.replace(rel, '<workdir>')


def _result_sentences(path):
    """The two sentences of R17 as the Stage 0 result text prints them ('n of 6 candidates passed the check.' and the
    sentence naming the lines used and not used)."""
    out = []
    with open(path) as f:
        for ln in f:
            s = ln.strip()
            if re.fullmatch(r'\d+ of \d+ candidates passed the check\.', s) or s.startswith('Lines used for Stages 1 and 2') \
                    or s.startswith('No lines for Stages 1 and 2'):
                out.append(s)
    return out


def stage0_part(wd):
    """The deterministic fields of a scenario's Stage 0, from the files the runner wrote in wd."""
    res = _read(os.path.join(wd, 'stage0', 'result.json'))
    rec = _read(os.path.join(wd, 'stage0', 'job_record.json'))
    cands = []
    for c in res.get('candidates') or []:
        cands.append(dict(label=c.get('label'), physical_qubits=c.get('physical_qubits'), passes=c.get('passes'),
                          why_not=[norm_reason(x) for x in c.get('reasons') or []]))
    devs = [d for d in (res.get('runner') or {}).get('deviation_records') or [] if d.get('kind') in
            ('rehearsal', 'rehearsal_fault')]
    return dict(verdict=res.get('verdict'), label=res.get('verdict_label'), n_candidates=res.get('n_candidates'),
                n_passed=res.get('n_passed'), candidates=cands, selected_lines=res.get('selected_lines'),
                consequences=res.get('consequences'), sentences=_result_sentences(os.path.join(wd, 'stage0',
                                                                                            'result.txt')),
                ran_on=_pub_labels(rec), rehearsal_faults=rec.get('rehearsal_faults') or [],
                rehearsal_deviations=[d['text'] for d in devs])


def later_part(wd, k):
    """Stage k (1 or 2): verdict, label, variant, arms, randomisation and the lines the job ran on; or not sent."""
    p = os.path.join(wd, 'stage%d' % k, 'result.json')
    if not os.path.exists(p):
        return dict(sent=False)
    res = _read(p)
    rec = _read(os.path.join(wd, 'stage%d' % k, 'job_record.json'))
    rule = res.get('rule') or {}
    tau = rule.get('tau')
    scored = {x.get('name'): x for x in res.get('scored') or []}
    w = scored.get(rule.get('worst')) or {}

    def _r(v):
        return None if v is None else round(float(v), 6)
    # judgement B10: D, the worst scored number and its difference, the numbers beyond tau, and Stage 1's USTEP
    return dict(sent=True, verdict=res.get('verdict'), label=res.get('verdict_label'), variant=res.get('variant'),
                dropped_arms=rec.get('dropped_arms'), gate_randomisation=rec.get('gate_randomisation'),
                ran_on=_pub_labels(rec), rehearsal_faults=rec.get('rehearsal_faults') or [],
                D=_r(rule.get('D')), tau=tau, worst=rule.get('worst'), worst_difference=_r(w.get('difference')),
                beyond_tau=[n for n, x in scored.items() if x.get('difference') is not None and tau is not None
                            and abs(float(x['difference'])) > float(tau)],
                **({'ustep_difference': _r((scored.get(USTEP) or {}).get('difference'))} if k == 1 else {}))


def exact_model():
    """From the stored study rehearsal/summary_faithful.json (round 1's): the exact model's difference of USTEP from its
    prediction after its correction by the reference arm, on lines A and B of SNAPSHOT, Stage 1 (judgement B10)."""
    doc = _read(EXACT_SOURCE)
    hit = [x for x in doc['summaries'] if x.get('snapshot') == SNAPSHOT and x.get('stage') == 1]
    if len(hit) != 1:
        raise SystemExit('su3faultpath: %s holds no single Stage 1 entry of %s' % (EXACT_SOURCE, SNAPSHOT))
    arms = [a for a in hit[0]['look']['step_arms'] if a.get('name') == USTEP]
    if len(arms) != 1:
        raise SystemExit('su3faultpath: %s holds no single %s' % (EXACT_SOURCE, USTEP))
    return dict(source='rehearsal/summary_faithful.json (round 1\'s stored study, the exact model of the pass rates)',
                snapshot=SNAPSHOT, stage=1, lines={k: list(v) for k, v in hit[0]['lines'].items()}, name=USTEP,
                reference_corrected_difference=round(float(arms[0]['reference_corrected_deviation']), 6))


def extra_files():
    """Judgement B6: the files in rehearsal/faultpath/ that the study does not write."""
    if not os.path.isdir(OUT_DIR):
        return []
    return sorted(f for f in os.listdir(OUT_DIR) if f not in STORED_FILES)


def candidates_of(wd):
    """[{label, rank, line, q1}] from the clean scenario's lines.json and export index (q1: the physical qubit the
    exported files place model qubit q1 on)."""
    lj = _read(os.path.join(wd, 'lines.json'))
    rows = {r['label']: r for r in lj.get('candidates') or []}
    idx = _read(os.path.join(wd, 'isa', 'fake_marrakesh', 'index_stage0.json'))
    q1 = {}
    for e in idx['circuits']:
        q1.setdefault(e['layout'], set()).add(int(e['physical_qubits']['q1']))
    out = []
    for lab in LABELS:
        if lab not in rows or len(q1.get(lab, ())) != 1:
            raise SystemExit('su3faultpath: the clean scenario has no single q1 for candidate %s' % lab)
        line = [int(x) for x in lj['lines'][lab]]
        (q,) = q1[lab]
        if q != line[1]:
            raise SystemExit('su3faultpath: q1 of candidate %s is qubit %d, not the middle qubit of %s' % (lab, q, line))
        out.append(dict(label=lab, rank=rows[lab].get('rank'), line=line, q1=q))
    return out


def fault_records(wd):
    """The faults as the rehearsal recorded them: qubit, P(0|1) simulated, the stored calibration's P(0|1) and
    averaged readout error of that qubit."""
    s = _read(os.path.join(wd, 'rehearsal_summary.json'))
    return (s.get('rehearsal_faults') or {}).get('faults') or []


def derive(work, full, log=print):
    """Run the scenarios in folders under work; returns the summary document (deterministic fields only)."""
    logf = os.path.join(work, 'rehearse.log')
    doc = dict(format=FORMAT, snapshot=SNAPSHOT, backend='fake_marrakesh', seed=SEED, fault_p01=FAULT_P01,
               command='run_su3.py rehearse --fake %s --seed %d [--fault QUBIT:%s ...]' % (SNAPSHOT, SEED, FAULT_P01),
               limits=list(LIMITS), exact_model=exact_model(), candidates=None, scenarios=[])
    first = None
    times = {}
    for sc in SCENARIOS:
        wd = os.path.join(work, sc['name'])
        if first is not None:
            os.makedirs(os.path.join(wd, 'isa'), exist_ok=True)
            shutil.copytree(os.path.join(first, 'isa', 'fake_marrakesh'), os.path.join(wd, 'isa', 'fake_marrakesh'))
        if sc['faults_on'] and doc['candidates'] is None:
            raise SystemExit('su3faultpath: the clean scenario must run first')
        q1 = {c['label']: c['q1'] for c in doc['candidates'] or []}
        faults = [q1[lab] for lab in sc['faults_on']]
        code, out, sec = _rehearse(wd, faults, None if full else 0, logf)
        times[sc['name']] = round(sec, 1)
        if code != 0:
            raise SystemExit('su3faultpath: rehearse of %s ended with exit %d; see %s' % (sc['name'], code, logf))
        if first is None:
            first = wd
            doc['candidates'] = candidates_of(wd)
        part = dict(name=sc['name'], what=sc['what'],
                    faults=[dict(candidate=lab, model_qubit='q1', qubit=q1[lab], p01=FAULT_P01)
                            for lab in sc['faults_on']],
                    fault_records=fault_records(wd), stage0=stage0_part(wd))
        if part['stage0']['verdict'] != 'PASS':
            # R7: after a FAIL, Stages 1 and 2 are not sent; the runner's own refusal of Stage 1 is kept
            code, out, sec = _rehearse(wd, faults, 1, logf)
            times[sc['name'] + ' (Stage 1 attempt)'] = round(sec, 1)
            part['stage1'] = dict(sent=False, refused=code != 0 and not os.path.exists(
                os.path.join(wd, 'stage1', 'job_record.json')), refusal=_refusal(out, wd))
            part['stage2'] = dict(sent=False)
        elif full:
            part['stage1'] = later_part(wd, 1)
            part['stage2'] = later_part(wd, 2)
        doc['scenarios'].append(part)
        log('%s: %s s' % (sc['name'], times[sc['name']]))
    doc['re_derived_by_verify'] = NOT_RE_DERIVED_BY_DEFAULT
    return doc, times


def sent_stage_problems(name, k, st, s0, must_pass):
    """Judgement X4 of check round 2 (b/B5-2).  The stored fields of a stage that was sent (k: 'stage1' or 'stage2',
    st: its part of the scenario name) against each other and against the scenario's Stage 0 part s0; [] when they
    agree.  verify without --full does not re-derive st, and summary.txt prints its label, not its verdict field; so:
    the label is the verdict followed by what follows the verdict in the scenario's Stage 0 label (every result of a
    rehearsal reads "NOT as pre-registered", and run_su3._label puts the same fixed words after it at every stage; the
    Stage 0 label is re-derived); the verdict is FAIL exactly when a scored number lies beyond tau and exactly when D
    is above tau (as stored, to six decimals; a stage with a scored number missing would not fit, and this seeded run
    has none); the size of the worst number's difference is D (at Stage 1 the stored difference of USTEP is that same
    difference when USTEP is the worst); tau is the stage's tolerance; the variant, whether looked arms were dropped
    and the gate randomisation are what the scenario's Stage 0 consequences fix (run_su3.stage_plan), and the job's
    faults are those of the Stage 0 job; must_pass: the stage reads PASS.  What is then left to verify --full is a
    change of D that stays on its side of tau, with the worst number's difference following it (the sign of that
    difference is not held to anything)."""
    out = []

    def num(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    verdict, label = st.get('verdict'), st.get('label') or ''
    D, tau, wd, beyond = st.get('D'), st.get('tau'), st.get('worst_difference'), st.get('beyond_tau')
    l0, v0 = s0.get('label') or '', s0.get('verdict') or ''
    if not isinstance(verdict, str) or not label.startswith(verdict + ' ('):
        out.append('%s: the %s label does not begin with its verdict %s followed by " (" (it reads: %s)'
                   % (name, k, verdict, label))
    elif not v0 or not l0.startswith(v0) or label[len(verdict):] != l0[len(v0):]:
        out.append('%s: after its verdict the %s label does not read as the scenario\'s Stage 0 label does (it reads: '
                   '%s)' % (name, k, label))
    fail = verdict == 'FAIL'
    if not num(D) or not num(tau) or not isinstance(beyond, list) or fail != bool(beyond) or fail != (D > tau):
        out.append('%s: %s reads %s with D %s against tau %s and %s beyond tau; the verdict is FAIL exactly when a '
                   'scored number lies beyond tau and exactly when D is above tau' % (name, k, verdict, D, tau, beyond))
    if not num(wd) or not num(D) or abs(wd) != D:
        out.append('%s: %s stores the difference %s for its worst scored number; its size is not D %s'
                   % (name, k, wd, D))
    if k == 'stage1' and st.get('worst') == USTEP and st.get('ustep_difference') != wd:
        out.append('%s: stage1 stores the difference %s for %s, which is its worst scored number with the difference %s'
                   % (name, st.get('ustep_difference'), USTEP, wd))
    if not num(tau) or tau != TAU[k]:
        out.append('%s: %s stores tau %s, not the tolerance of the stage, %s' % (name, k, tau, TAU[k]))
    if must_pass and verdict != 'PASS':
        out.append('%s: %s reads %s, expected PASS' % (name, k, verdict))
    cq = s0.get('consequences') or {}
    want = (cq.get('stage1_variant') if k == 'stage1' else 'look',
            k == 'stage2' and cq.get('stage2_looked_arms') == 'dropped', cq.get('gate_randomisation'))
    got = (st.get('variant'), bool(st.get('dropped_arms')), st.get('gate_randomisation'))
    if got != want:
        out.append('%s: %s stores variant %s, looked arms dropped %s and gate randomisation %s; the scenario\'s Stage 0 '
                   'consequences fix variant %s, looked arms dropped %s and gate randomisation %s'
                   % ((name, k) + tuple('yes' if x is True else 'no' if x is False else x for x in got + want)))
    if st.get('rehearsal_faults') != s0.get('rehearsal_faults'):
        out.append('%s: the %s job records the faults %s, the scenario\'s Stage 0 job %s'
                   % (name, k, st.get('rehearsal_faults'), s0.get('rehearsal_faults')))
    return out


def expectation_problems(doc, full=True):
    """The scenarios' outcomes against the expected ones (DESIGN_FINAL R18 (i)); [] when every one is as expected.
    full: the Stage 1 and Stage 2 parts too, with sent_stage_problems for each stage that was sent on the expected
    lines and stores its D and worst number."""
    out = []
    lines = {c['label']: c['line'] for c in doc['candidates']}
    for sc in doc['scenarios']:
        e, s0 = EXPECTED[sc['name']], sc['stage0']
        if s0['verdict'] != e['verdict']:
            out.append('%s: Stage 0 %s, expected %s' % (sc['name'], s0['verdict'], e['verdict']))
        if s0['n_passed'] != e['n_passed'] or s0['n_candidates'] != 6:
            out.append('%s: %s of %s passed, expected %d of 6' % (sc['name'], s0['n_passed'], s0['n_candidates'],
                                                                   e['n_passed']))
        if list(s0['selected_lines'] or []) != e['selected']:
            out.append('%s: selection %s, expected %s' % (sc['name'], s0['selected_lines'], e['selected']))
        notp = [c['label'] for c in s0['candidates'] if not c['passes']]
        if notp != e['not_passing']:
            out.append('%s: not passing %s, expected %s' % (sc['name'], notp, e['not_passing']))
        for c in s0['candidates']:
            if c['physical_qubits'] != lines[c['label']]:
                out.append('%s: candidate %s on %s, not %s' % (sc['name'], c['label'], c['physical_qubits'],
                                                                 lines[c['label']]))
            if not c['passes'] and c['why_not'] != ['final readout error of fin1: e1 not below 0.050']:
                out.append('%s: candidate %s did not pass for %s, expected the readout limit of fin1 (e1) only'
                           % (sc['name'], c['label'], c['why_not']))
        if s0['ran_on'] != list(LABELS):
            out.append('%s: Stage 0 ran on %s' % (sc['name'], s0['ran_on']))
        if 'NOT as pre-registered' not in (s0['label'] or ''):
            out.append('%s: the Stage 0 label does not read NOT as pre-registered' % sc['name'])
        want_f = sorted([c['q1'], FAULT_P01] for c in doc['candidates'] if c['label'] in [f['candidate'] for f in
                                                                                          sc['faults']])
        if sorted(s0['rehearsal_faults']) != want_f:
            out.append('%s: the job records the faults %s, expected %s' % (sc['name'], s0['rehearsal_faults'], want_f))
        for r in sc['fault_records']:
            if abs(r['p01_simulated'] - FAULT_P01) > 1e-12 or not r['p01_stored_calibration'] < 0.05:
                out.append('%s: fault record %s' % (sc['name'], r))
        if e['later'] is None:
            st1 = sc.get('stage1') or {}
            if st1.get('sent') or not st1.get('refused') or not (st1.get('refusal') or '').startswith('REFUSED'):
                out.append('%s: Stage 1 was not refused after the FAIL (%s)' % (sc['name'], st1))
        elif full:
            for k in ('stage1', 'stage2'):
                st = sc.get(k) or {}
                if not st.get('sent') or st.get('ran_on') != e['later']:
                    out.append('%s: %s ran on %s, expected %s' % (sc['name'], k, st.get('ran_on'), e['later']))
                elif 'NOT as pre-registered' not in (st.get('label') or ''):
                    out.append('%s: the %s label does not read NOT as pre-registered' % (sc['name'], k))
                elif st.get('D') is None or st.get('worst') is None:
                    out.append('%s: %s stores no D or no worst scored number' % (sc['name'], k))
                else:
                    # judgement X4 of check round 2: the stored fields of the stage agree with each other
                    out += sent_stage_problems(sc['name'], k, st, s0, k in e['later_pass'])
            # judgement B10 and its addendum: the limits say that the same scored number is the worst of Stage 1
            # (USTEP) and of Stage 2 (S2WORST) in both scenarios that reached them, and that the Stage 1 FAIL of
            # fault_q1_A rests on USTEP alone
            for k, want in (('stage1', USTEP), ('stage2', S2WORST)):
                st = sc.get(k) or {}
                if st.get('sent') and st.get('worst') != want:
                    out.append('%s: the worst scored number of %s is %s (%s), not %s, as the limits say'
                               % (sc['name'], k, st.get('worst'), st.get('worst_difference'), want))
            st1 = sc.get('stage1') or {}
            if sc['name'] == 'fault_q1_A' and (st1.get('verdict') != 'FAIL' or st1.get('beyond_tau') != [USTEP]):
                out.append('fault_q1_A: Stage 1 reads %s with %s beyond tau, not FAIL on %s alone, as the limits '
                           'say' % (st1.get('verdict'), st1.get('beyond_tau'), USTEP))
    if full:
        reached = [sc['name'] for sc in doc['scenarios'] if (sc.get('stage1') or {}).get('sent')
                   and (sc.get('stage2') or {}).get('sent')]
        if reached != ['clean', 'fault_q1_A']:
            out.append('the scenarios that reached Stages 1 and 2 are %s, not the two the limits speak of' % reached)
        ex = doc.get('exact_model') or {}
        d = ex.get('reference_corrected_difference')
        if ex.get('name') != USTEP or d is None or not -0.01 < d <= 0:
            out.append('exact_model: %s, not a little below its prediction, as the limits say' % ex)
        if list(doc.get('limits') or []) != list(LIMITS):
            out.append('the limits are not the module\'s LIMITS')
    return out


def render(doc):
    """summary.txt, written from summary.json."""
    L = ['Round 2: the whole-path rehearsal with planted readout faults (DESIGN_FINAL R18 (i))',
         'A rehearsal of the runner on a stored snapshot in the simulator\'s local mode; not a device result.',
         'command: %s' % doc['command'],
         'snapshot %s (backend %s), seed %d; a fault sets P(0|1) = %s for one physical qubit in the simulation after the '
         'ranking and the export; the ranking, the export and the calibration the runner reads show the stored '
         'snapshot.' % (doc['snapshot'], doc['backend'], doc['seed'], doc['fault_p01']),
         '',
         'candidates (pinned order):']
    for c in doc['candidates']:
        L.append('  %s  rank %-3s line %-16s q1 on qubit %d' % (c['label'], c['rank'], c['line'], c['q1']))
    for sc in doc['scenarios']:
        s0 = sc['stage0']
        L += ['', 'scenario %s: %s' % (sc['name'], sc['what'])]
        for r in sc['fault_records']:
            L.append('  fault: qubit %d, simulated P(0|1) %s; the stored calibration: P(0|1) %.6f, averaged readout '
                     'error %.6f (the ranking\'s number)' % (r['qubit'], r['p01_simulated'],
                                                              r['p01_stored_calibration'],
                                                              r['readout_error_ranking']))
        L.append('  Stage 0 (ran on %s): %s' % (', '.join(s0['ran_on']), s0['label']))
        for c in s0['candidates']:
            L.append('    %s %s: %s' % (c['label'], c['physical_qubits'], 'passed the check' if c['passes'] else
                                        'did not pass the check: ' + '; '.join(c['why_not'])))
        for t in s0['sentences']:
            L.append('    ' + t)
        cq = s0.get('consequences') or {}
        if s0['selected_lines']:
            L.append('    consequences on the selected lines %s: Stage 1 variant %s; Stage 2 looked arms %s; gate '
                     'randomisation %s' % (' and '.join(s0['selected_lines']), cq.get('stage1_variant'),
                                           cq.get('stage2_looked_arms'), cq.get('gate_randomisation')))
        for d in s0['rehearsal_deviations']:
            L.append('    deviation: ' + d)
        for k in ('stage1', 'stage2'):
            st = sc.get(k)
            name = 'Stage %s' % k[-1]
            if st is None:
                L.append('  %s: not stored' % name)
            elif not st.get('sent'):
                L.append('  %s: not sent%s' % (name, (': ' + st['refusal']) if st.get('refusal') else ''))
            else:
                L.append('  %s (ran on %s; variant %s; looked arms dropped: %s; gate randomisation %s): %s' % (
                    name, ', '.join(st['ran_on']), st['variant'], ', '.join(st['dropped_arms']) or 'none',
                    st['gate_randomisation'], st['label']))
                if st.get('D') is not None:
                    L.append('    D%s = %.4f (worst: %s, difference %+.4f) against tau %s%s%s' % (
                        k[-1], st['D'], st['worst'], st['worst_difference'], st['tau'],
                        '; beyond tau: %s' % ', '.join(st['beyond_tau']) if st.get('beyond_tau') else '',
                        '; %s difference %+.4f' % (USTEP, st['ustep_difference'])
                        if st.get('ustep_difference') is not None and st['worst'] != USTEP else ''))
    ex = doc.get('exact_model')
    if ex:
        L += ['', 'exact_model: Stage 1 on lines %s of %s: %s after its correction by the reference arm differs from '
                  'its prediction by %+.4f (from %s)' % (
                      ', '.join('%s %s' % kv for kv in sorted(ex['lines'].items())), ex['snapshot'], ex['name'],
                      ex['reference_corrected_difference'], ex['source'])]
    L += ['', 'limits:'] + ['  - ' + t for t in doc['limits']]
    L += ['', 're-derived: ' + doc['re_derived_by_verify'] + '.']
    return '\n'.join(L) + '\n'


def _dump(doc):
    return json.dumps(doc, indent=1, sort_keys=True) + '\n'


def stage0_view(doc):
    """What verify without --full compares (judgement B5): every top-level field, and every field of every scenario
    except the Stage 1 and Stage 2 parts of a scenario whose Stage 0 passed (those are re-derived by --full only)."""
    out = {k: v for k, v in doc.items() if k != 'scenarios'}
    out['scenarios'] = [{k: v for k, v in s.items()
                         if not (k in ('stage1', 'stage2') and (s.get('stage0') or {}).get('verdict') == 'PASS')}
                        for s in doc.get('scenarios') or []]
    return out


def _main(argv):
    ap = argparse.ArgumentParser(description='the stored whole-path rehearsal with planted readout faults (offline)')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run')
    r.add_argument('--work', default=None)
    v = sub.add_parser('verify')
    v.add_argument('--full', action='store_true')
    v.add_argument('--work', default=None)
    a = ap.parse_args(argv)
    full = a.cmd == 'run' or a.full
    t0 = time.time()
    tmp = None
    if a.work:
        work = os.path.abspath(a.work)
        if os.path.exists(work) and os.listdir(work):
            print('su3faultpath: --work %s is not empty' % work)
            return 2
        os.makedirs(work, exist_ok=True)
    else:
        tmp = work = tempfile.mkdtemp(prefix='su3-faultpath-')
    try:
        doc, times = derive(work, full)
        probs = expectation_problems(doc, full)
        for p in probs:
            print('NOT AS EXPECTED: %s' % p)
        if a.cmd == 'run':
            if probs:
                print('su3faultpath: nothing written (an outcome is not the expected one)')
                return 1
            os.makedirs(OUT_DIR, exist_ok=True)
            with open(OUT_JSON, 'w') as f:
                f.write(_dump(doc))
            with open(OUT_TXT, 'w') as f:
                f.write(render(doc))
            print('wrote %s and %s' % (OUT_JSON, OUT_TXT))
            ok = True
        else:
            stored = _read(OUT_JSON)
            with open(OUT_TXT) as f:
                stored_txt = f.read()
            same_txt_of_json = stored_txt == render(stored)
            print('rehearsal/faultpath/summary.txt: %s' % ('the text of summary.json' if same_txt_of_json else
                                                            'DIFFERS from the text written from summary.json'))
            # judgement B5: the expectations are applied to the STORED document too (every stage it holds)
            sprobs = expectation_problems(stored, full=True)
            for p in sprobs:
                print('STORED SUMMARY NOT AS EXPECTED: %s' % p)
            # judgement B6: nothing beside the two stored files
            extra = extra_files()
            for f in extra:
                print('rehearsal/faultpath/%s: %s' % (f, NOT_A_STUDY_FILE))
            if full:
                same = _dump(doc) == _dump(stored) and render(doc) == stored_txt
                print('rehearsal/faultpath/summary.json and summary.txt: %s' % (
                    'same as re-derived (every scenario, every stage)' if same else 'DIFFER from what is re-derived'))
            else:
                same = _dump(stage0_view(doc)) == _dump(stage0_view(stored))
                print('rehearsal/faultpath/summary.json, every top-level field, the Stage 0 part of every scenario and '
                      'the refusal of Stage 1 after the FAIL: %s' % ('same as re-derived' if same else
                                                                     'DIFFERS from what is re-derived'))
                print('not re-derived here (verify --full does): the Stage 1 and Stage 2 parts of clean and '
                      'fault_q1_A')
            ok = same and same_txt_of_json and not probs and not sprobs and not extra
        print('%.0f s (%s)' % (time.time() - t0, ', '.join('%s %s s' % kv for kv in times.items())))
        return 0 if ok else 1
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
