"""test_faultpath.py -- round 2's rehearsal-only readout fault (rehearse --fault, DESIGN_FINAL R18 (i)), the stored
whole-path rehearsal with planted faults (code/su3faultpath.py, rehearsal/faultpath/) and the file of predict-passrate's
table of every pair (R19).

Plain asserts; no pytest.  Offline: every socket connect, send and name lookup is blocked, HOME points at a temporary
folder, and every file is written into temporary folders that are removed at the end.  Run alone with
    "<the pinned Python>" -I -B tests/test_faultpath.py
or through tests/run_all.py.  Device test only: nothing here bears on anything but the package's own records.  The
whole rehearsal itself is re-derived by verify.sh (step fault-path), not here.

  test_fault_option_only_in_rehearse ... every command but rehearse refuses --fault (argparse: unrecognized
                                         argument, exit 2, nothing run); rehearse without --fake refuses
  test_parse_faults .................... QUBIT:P01 read in the order given; a malformed text, a qubit the backend
                                         lacks, P01 outside (0, 1], a qubit named twice: refused
  test_plant_readout_faults ............ on FakeMarrakesh, after the ranking: the simulation reads the faulty qubit with
                                         P(0|1) as planted (local mode, 4,000 shots) while the ranking, the target and
                                         properties() still give the stored numbers; the candidates are unchanged; a
                                         qubit without a P(0|1) is refused and the stored numbers are put back
  test_folder_keeps_its_faults ......... a rehearsal folder refuses a later rehearse with other faults (or none, or
                                         some where it had none), before anything is run
  test_fault_is_a_deviation ............ a job record with planted faults carries the deviation 'rehearsal_fault' (the
                                         label reads NOT as pre-registered); one without carries none
  test_norm_reason ..................... the reasons of a candidate without their measured values
  test_stored_summary .................. rehearsal/faultpath/summary.json: every scenario as DESIGN_FINAL R18 (i)
                                         expects (clean: A, B; q1 of A: B, C, Stages 1 and 2 on B and C only; q1 of A
                                         to E: FAIL, 1 of 6, Stage 1 refused); summary.txt is its text; a changed
                                         outcome is caught by the expectations and by verify's comparison; no word of
                                         the stored text says more than a rehearsal can
  test_check2_x3_x4_verify_on_planted_summaries
                                         check round 2, X3 and X4: su3faultpath's verify (without --full) run on planted
                                         copies of the stored summary: a Stage 1 or Stage 2 part whose stored fields do
                                         not agree with each other or with the Stage 0 part ends with exit 1 and a line
                                         STORED SUMMARY NOT AS EXPECTED; a change of D that stays on its side of tau is
                                         left to verify --full; X6: one scenario missing
  test_passrate_pairs_file ............. the table's file names beside the calibration file; refused when the file
                                         exists and the pre-registration is adopted; information only: no rule of the
                                         pre-registration uses these figures; the gate reads this file's
                                         lines_file_sha256 alone, to check that the table belongs to the lines.json in
                                         place
"""
import contextlib
import copy
import io
import json
import os
import re
import shutil
import socket
import sys
import tempfile

if __name__ == '__main__' and not (sys.flags.isolated and sys.flags.dont_write_bytecode):
    os.execv(sys.executable, [sys.executable, '-I', '-B', os.path.abspath(__file__)] + sys.argv[1:])


def _no_network(*a, **k):
    raise OSError('network access is blocked in test_faultpath.py')


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network

TMP = tempfile.mkdtemp(prefix='su3-faultpath-test-')
os.environ['HOME'] = os.path.join(TMP, 'home')
os.makedirs(os.environ['HOME'])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import run_su3 as R  # noqa: E402
import su3faultpath as FP  # noqa: E402
import su3isa as I  # noqa: E402
R._STATE['main'] = R.__file__


def refusal(fn):
    """The text of the SystemExit fn ends with (None if it returns), its printed output kept out of the log."""
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            fn()
    except SystemExit as e:
        return str(e.code)
    return None


class _Be:
    name = 'stub'
    num_qubits = 156


# ------------------------------------------------------------------------------------------------
def test_fault_option_only_in_rehearse():
    ap = R.build_parser()
    sub = [a for a in ap._actions if a.__class__.__name__ == '_SubParsersAction'][0]
    names = sorted(sub.choices)
    assert 'rehearse' in names and len(names) >= 20, names
    needs = {'list': ['--stage', '0'], 'fetch': ['--stage', '0'], 'usage': ['--stage', '0'],
             'resolve-pending': ['--stage', '0', '--none']}
    for name in names:
        if name == 'rehearse':
            continue
        argv = [name] + needs.get(name, []) + ['--fault', '13:0.3']
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                R.main(argv)
            raise AssertionError('%s accepted --fault' % name)
        except SystemExit as e:
            assert e.code == 2, (name, e.code)
        assert 'unrecognized arguments: --fault 13:0.3' in err.getvalue(), (name, err.getvalue())
        # without --fault the same arguments parse (so it is the option that is refused)
        with contextlib.redirect_stderr(io.StringIO()):
            R.build_parser().parse_args(argv[:-2])
    a = R.build_parser().parse_args(['rehearse', '--fake', 'FakeMarrakesh', '--fault', '13:0.3', '--fault', '6:0.2'])
    assert a.fault == ['13:0.3', '6:0.2'], a.fault
    msg = refusal(lambda: R.run(['rehearse', '--fault', '13:0.3', '--workdir', os.path.join(TMP, 'nofake')]))
    assert msg == 'REFUSED: rehearse needs --fake SNAPSHOT', msg
    assert not os.path.exists(os.path.join(TMP, 'nofake'))
    msg = refusal(lambda: R.run(['rehearse', '--fake', 'FakeMarrakesh', '--fault', '13:0.3', '--sampler', 'fallback',
                                 '--workdir', os.path.join(TMP, 'fallback')]))
    assert msg and msg.startswith('REFUSED: --fault is for the primary sampler\'s local mode only'), msg
    assert os.listdir(os.path.join(TMP, 'fallback')) == []
    print('  %d commands refuse --fault; rehearse takes it only with --fake' % (len(names) - 1))


def test_parse_faults():
    be = _Be()
    assert R.parse_faults(None, be) == [] and R.parse_faults([], be) == []
    assert R.parse_faults(['13:0.30', '111:1', '6:.25'], be) == [[13, 0.3], [111, 1.0], [6, 0.25]]
    assert R.fault_text([[13, 0.3], [111, 1.0]]) == 'qubit 13: P(0|1) 0.3; qubit 111: P(0|1) 1'
    for bad, want in ((['13'], 'a fault is QUBIT:P01'), (['a:b'], 'a fault is QUBIT:P01'),
                      (['13:0.3:1'], 'a fault is QUBIT:P01'), (['-1:0.3'], 'a fault is QUBIT:P01'),
                      (['13:-0.3'], 'a fault is QUBIT:P01'), (['13:1e-1'], 'a fault is QUBIT:P01'),
                      (['156:0.3'], 'stub has no qubit 156'), (['13:0'], 'above 0 and at most 1, not 0'),
                      (['13:1.5'], 'above 0 and at most 1, not 1.5'),
                      (['13:0.3', '13:0.2'], 'qubit 13 is named by more than one --fault')):
        msg = refusal(lambda: R.parse_faults(bad, be))
        assert msg and msg.startswith('REFUSED: ') and want in msg, (bad, msg)


def _p01_measured(be, q, shots=4000):
    from qiskit import QuantumCircuit, transpile
    from qiskit_ibm_runtime import SamplerV2
    qc = QuantumCircuit(be.num_qubits, 1)
    qc.x(q)
    qc.measure(q, 0)
    tq = transpile(qc, be, optimization_level=0, initial_layout=list(range(be.num_qubits)))
    s = SamplerV2(mode=be)
    s.options.simulator.seed_simulator = 1234
    r = s.run([tq], shots=shots).result()[0].data.c.get_counts()
    return r.get('0', 0) / shots


def test_plant_readout_faults():
    be = R.fake_backend('FakeMarrakesh')
    cands = I.rank_lines(be)['candidates']
    before = {q: (I.readout_error(be, q), R._p01_of_properties(be, q)) for q in (12, 13, 111)}
    with contextlib.redirect_stdout(io.StringIO()):
        rec = R.plant_readout_faults(be, [[13, 0.3], [111, 0.25]])
    assert rec['text'] == 'qubit 13: P(0|1) 0.3; qubit 111: P(0|1) 0.25' and rec['note'] == R.FAULT_NOTE
    assert [(x['qubit'], x['p01_simulated']) for x in rec['faults']] == [(13, 0.3), (111, 0.25)], rec
    assert all(x['p01_stored_calibration'] < 0.05 and x['readout_error_ranking'] < 0.05 for x in rec['faults']), rec
    # the calibration the runner reads is the stored one; the ranking gives the same candidates
    assert {q: (I.readout_error(be, q), R._p01_of_properties(be, q)) for q in (12, 13, 111)} == before
    assert I.rank_lines(be)['candidates'] == cands
    assert R._p01_of_noise_model(be, 13) == 0.3 and R._p01_of_noise_model(be, 12) == before[12][1]
    # the simulation reads qubit 13 as planted (local mode); qubit 12 as stored
    p13, p12 = _p01_measured(be, 13), _p01_measured(be, 12)
    assert 0.27 < p13 < 0.33 and p12 < 0.03, (p13, p12)
    # a qubit whose stored properties give no P(0|1): refused, and the stored numbers are put back
    be2 = R.fake_backend('FakeMarrakesh')
    be2.properties()
    be2._props_dict['qubits'][5] = [x for x in be2._props_dict['qubits'][5] if x.get('name') != 'prob_meas0_prep1']
    kept = copy.deepcopy(be2._props_dict)
    msg = refusal(lambda: R.plant_readout_faults(be2, [[13, 0.3], [5, 0.3]]))
    assert msg and 'gives qubit 5 no single P(0|1)' in msg, msg
    assert be2._props_dict == kept
    print('  P(0|1) in local mode: qubit 13 %.3f (planted 0.30), qubit 12 %.3f; the ranking unchanged' % (p13, p12))


def test_folder_keeps_its_faults():
    for had, given, want in (([[13, 0.3]], [], 'was started with the readout faults qubit 13: P(0|1) 0.3; a later '
                                                'rehearse in it must give exactly the same --fault options (given: '
                                                'none). Nothing was sent'),
                             (None, ['13:0.3'], 'was started with no readout fault; a later rehearse in it must give '
                                                'exactly the same --fault options (given: qubit 13: P(0|1) 0.3)'),
                             ([[13, 0.3]], ['13:0.3', '111:0.3'], '(given: qubit 13: P(0|1) 0.3; qubit 111: '
                                                                  'P(0|1) 0.3)')):
        wd = tempfile.mkdtemp(dir=TMP)
        s = dict(backend='fake_marrakesh', local=True, lines={k: [0, 1, 2] for k in 'ABCDEF'},
                 lines_chosen_by='ranking')
        if had:
            s['rehearsal_faults'] = had
        R.save_session(wd, s)
        argv = ['rehearse', '--fake', 'FakeMarrakesh', '--workdir', wd]
        for g in given:
            argv += ['--fault', g]
        msg = refusal(lambda: R.run(argv))
        assert msg and msg.startswith('REFUSED: this rehearsal folder') and want in msg, msg
        assert sorted(os.listdir(wd)) == ['session.json'], os.listdir(wd)


def test_fault_is_a_deviation():
    wd = tempfile.mkdtemp(dir=TMP)
    with_f = R.deviation_records(0, dict(local=True, rehearsal_faults=[[13, 0.3]]), {}, wd)
    without = R.deviation_records(0, dict(local=True), {}, wd)
    want = {'kind': 'rehearsal_fault', 'text': R.FAULT_DEVIATION % 'qubit 13: P(0|1) 0.3'}
    assert want in with_f and want['kind'] not in [d['kind'] for d in without], (with_f, without)
    assert with_f[:2] == [{'kind': 'rehearsal', 'text': 'rehearsal: local simulation of a stored snapshot, not a '
                                                        'device result'}, want], with_f
    assert 'rehearsal_fault' not in R.CHANGE_KINDS


def test_norm_reason():
    cases = (('final readout error of fin1: e0 0.0030, e1 0.2990 (both must be below 0.050)',
              'final readout error of fin1: e1 not below 0.050'),
             ('final readout error of fin0: e0 0.0500, e1 0.0700 (both must be below 0.050)',
              'final readout error of fin0: e0 and e1 not below 0.050'),
             ('s0_mcm_flip_1: a tie for the most frequent outcome (354 runs of 01 and of another outcome)',
              's0_mcm_flip_1: a tie for the most frequent outcome'),
             ('s0_cal_fin1 has 999 runs, fewer than the 1000 sent', 's0_cal_fin1: fewer runs than were sent'),
             ('s0_known_a missing (no runs)', 's0_known_a missing (no runs)'),
             ('s0_mcm_flip_1: most frequent outcome 0110, expected 0111',
              's0_mcm_flip_1: most frequent outcome 0110, expected 0111'))
    for text, want in cases:
        assert FP.norm_reason(text) == want, (text, FP.norm_reason(text))


def test_stored_summary():
    doc = json.load(open(FP.OUT_JSON))
    txt = open(FP.OUT_TXT).read()
    assert doc['format'] == FP.FORMAT and doc['snapshot'] == 'FakeMarrakesh' and doc['seed'] == FP.SEED
    assert FP.render(doc) == txt
    assert FP.expectation_problems(doc) == [], FP.expectation_problems(doc)
    assert [s['name'] for s in doc['scenarios']] == ['clean', 'fault_q1_A', 'faults_q1_A_to_E']
    by = {s['name']: s for s in doc['scenarios']}
    assert [(c['label'], c['rank'], c['line'], c['q1']) for c in doc['candidates']] == [
        ('A', 1, [12, 13, 14], 13), ('B', 2, [112, 111, 98], 111), ('C', 4, [34, 35, 19], 35), ('D', 5, [7, 6, 5], 6),
        ('E', 7, [45, 46, 47], 46), ('F', 14, [0, 1, 2], 1)]
    assert by['clean']['stage0']['selected_lines'] == ['A', 'B'] and by['clean']['stage0']['n_passed'] == 6
    assert by['clean']['stage1']['ran_on'] == ['A', 'B'] == by['clean']['stage2']['ran_on']
    f1 = by['fault_q1_A']
    assert f1['stage0']['selected_lines'] == ['B', 'C'] and f1['stage0']['n_passed'] == 5
    assert f1['stage0']['candidates'][0]['why_not'] == ['final readout error of fin1: e1 not below 0.050']
    assert f1['stage1']['ran_on'] == ['B', 'C'] == f1['stage2']['ran_on']
    assert '5 of 6 candidates passed the check.' in f1['stage0']['sentences']
    f5 = by['faults_q1_A_to_E']
    assert f5['stage0']['verdict'] == 'FAIL' and f5['stage0']['n_passed'] == 1 and f5['stage0']['selected_lines'] == []
    assert '1 of 6 candidates passed the check.' in f5['stage0']['sentences']
    assert f5['stage1']['sent'] is False and f5['stage1']['refused'] is True and f5['stage2'] == {'sent': False}
    assert f5['stage1']['refusal'].startswith('REFUSED: ') and TMP not in f5['stage1']['refusal']
    for s in doc['scenarios']:
        for k in ('stage0', 'stage1', 'stage2'):
            lab = s[k].get('label')
            assert lab is None or 'NOT as pre-registered' in lab, (s['name'], k, lab)
        want_dev = [R.FAULT_DEVIATION % R.fault_text([[c['q1'], 0.3] for c in doc['candidates']
                                                      if c['label'] in [f['candidate'] for f in s['faults']]])]
        assert s['stage0']['rehearsal_deviations'] == [
            'rehearsal: local simulation of a stored snapshot, not a device result'] + (want_dev if s['faults'] else []), s
    assert any('gate randomisation and the idle pulses' in t for t in doc['limits'])
    # no deterministic field can hold a job id, a time or a measured value
    flat = json.dumps(doc)
    assert not re.search(r'\d{4}-\d\d-\d\dT\d\d:\d\d', flat)
    assert 'job ' not in (flat + txt).replace('job %s' % R.ROUND1_JOB, '').replace('job <job id>', ''), \
        'a job id other than round 1\'s'
    assert not re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}', flat)
    low = (flat + txt).lower()
    for word in ('mass gap', 'confinement', 'gauge theory', 'verified', ' safe', 'reviewed'):
        assert word not in low, word
    # a changed outcome is caught by the expectations and by verify's comparison
    for name, path, value in (('fault_q1_A', ('stage0', 'selected_lines'), ['A', 'B']),
                              ('clean', ('stage0', 'verdict'), 'FAIL'),
                              ('faults_q1_A_to_E', ('stage1', 'refused'), False),
                              ('fault_q1_A', ('stage2', 'ran_on'), ['B', 'D'])):
        d2 = copy.deepcopy(doc)
        sc = [s for s in d2['scenarios'] if s['name'] == name][0]
        sc[path[0]][path[1]] = value
        assert FP.expectation_problems(d2), (name, path)
        if path[0] != 'stage2' or name == 'faults_q1_A_to_E':
            assert FP._dump(FP.stage0_view(d2)) != FP._dump(FP.stage0_view(doc)), (name, path)
    print('  three scenarios as expected; summary.txt is the text of summary.json')


def test_attack1_b5_b8_b10_stored_summary():
    """Judgement B5 of attack round 1 (verify/F4): verify without --full compares every stored top-level field and
    applies the expectations to the STORED document.  B8 (verify/F8): the limits say "a planted readout error of one
    qubit or of several".  B10 (fullrun/F1): every stage that ran stores D and the name of its worst scored number
    (with its difference), Stage 1 stores s1_g100_Ustep_n04:A's difference, the exact model's figure is read from the
    stored round 1 study, and the limits say that the Stage 1 and Stage 2 verdicts of a rehearsal are not evidence about
    pass rates; the stored figures bear the sentence out.  B6: a file beside the two stored files is flagged."""
    doc = FP._read(FP.OUT_JSON)
    assert doc['format'] == 'su3faultpath summary 2' and doc['limits'] == list(FP.LIMITS)
    assert 'a planted readout error of one qubit or of several' in doc['limits'][1]
    assert any('not evidence about pass rates' in t and FP.USTEP in t for t in doc['limits'])
    # the addendum to judgement B10: the fourth limit names the seeded draw as the cause, not local mode
    assert 'one seeded draw' in doc['limits'][3] and 'same --seed' in doc['limits'][3]
    assert 'well below' not in doc['limits'][3]
    # X5 of check round 2 (docs/D-12 (b)): the last sentence, word for word; it cannot be read as "there is no
    # difference between local mode and the exact model"
    assert 'no difference between' not in doc['limits'][3]
    assert doc['limits'][3].endswith(
        ' alone.  That the same number is the worst in both does not come from a difference between the simulator\'s '
        'local mode and the exact model behind the predicted pass rates; that model puts the same Stage 1 number on '
        'lines A and B of this snapshot a little below its prediction (the line exact_model of this summary).')
    assert ('  - ' + doc['limits'][3] + '\n') in open(FP.OUT_TXT).read()
    assert doc['exact_model'] == FP.exact_model() and doc['exact_model']['reference_corrected_difference'] == -0.007332
    assert doc['exact_model']['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98]}
    by = {sc['name']: sc for sc in doc['scenarios']}
    for name in ('clean', 'fault_q1_A'):
        for k in ('stage1', 'stage2'):
            st = by[name][k]
            assert st['sent'] and st['D'] is not None and st['worst'] and st['worst_difference'] is not None, (name, k)
            assert abs(abs(st['worst_difference']) - st['D']) < 1e-6 and st['tau'] in (0.05, 0.04), (name, k, st)
            assert (st['verdict'] == 'FAIL') == bool(st['beyond_tau']), (name, k, st)
        s1 = by[name]['stage1']
        assert s1['worst'] == FP.USTEP and s1['ustep_difference'] == s1['worst_difference']
        assert by[name]['stage2']['worst'] == FP.S2WORST, by[name]['stage2']   # the same seeded draw (B10 addendum)
    assert by['fault_q1_A']['stage1']['verdict'] == 'FAIL' and by['fault_q1_A']['stage1']['beyond_tau'] == [FP.USTEP]
    assert FP.expectation_problems(doc, full=True) == []
    txt = open(FP.OUT_TXT).read()
    assert 'D1 = %.4f (worst: %s' % (by['fault_q1_A']['stage1']['D'], FP.USTEP) in txt and 'exact_model: ' in txt
    # B5: a changed top-level field is seen without --full; the expectations catch a planted Stage 1
    base = FP._dump(FP.stage0_view(doc))
    for key, value in (('limits', ['This rehearsal tests gate randomisation and the idle pulses.']), ('seed', 1),
                       ('command', 'run_su3.py rehearse --fake FakeFez'), ('fault_p01', 0.05), ('snapshot', 'FakeFez'),
                       ('re_derived_by_verify', 'verify re-derives every stage'), ('format', 'x'),
                       ('exact_model', dict(doc['exact_model'], reference_corrected_difference=-0.05))):
        d2 = copy.deepcopy(doc)
        d2[key] = value
        assert FP._dump(FP.stage0_view(d2)) != base, key
    d2 = copy.deepcopy(doc)
    st = by['fault_q1_A']['stage1']
    sc = [x for x in d2['scenarios'] if x['name'] == 'fault_q1_A'][0]
    sc['stage1'] = dict(st, label=st['label'].replace('NOT as pre-registered', 'as pre-registered'), ran_on=['A', 'B'])
    assert FP._dump(FP.stage0_view(d2)) == base               # not re-derived without --full ...
    assert FP.expectation_problems(d2, full=True)            # ... but the stored document is checked
    for plant in (lambda d: d['scenarios'][0]['stage1'].update(worst='s1_g100_L_t00500:second_reading'),
                  lambda d: d['scenarios'][1]['stage2'].update(worst='s2_g150_T:X'),
                  lambda d: d['scenarios'][1]['stage1'].update(verdict='PASS', beyond_tau=[]),
                  lambda d: d['limits'].pop(), lambda d: d['exact_model'].update(reference_corrected_difference=-0.05),
                  lambda d: d['scenarios'][0]['stage2'].pop('D')):
        d2 = copy.deepcopy(doc)
        plant(d2)
        assert FP.expectation_problems(d2, full=True), plant
    # B6: a file beside the two stored files
    real = FP.OUT_DIR
    try:
        FP.OUT_DIR = os.path.join(TMP, 'fp_out')
        os.makedirs(FP.OUT_DIR)
        for f in FP.STORED_FILES:
            open(os.path.join(FP.OUT_DIR, f), 'w').write('x')
        assert FP.extra_files() == []
        open(os.path.join(FP.OUT_DIR, 'old.txt'), 'w').write('x')
        assert FP.extra_files() == ['old.txt']
    finally:
        FP.OUT_DIR = real
    assert FP.extra_files() == []
    print('  B5, B8, B10: top-level fields compared, the stored document checked, D and the worst number stored')


def _verify_planted(plant=None):
    """su3faultpath's own verify without --full (what verify.sh's step fault-path runs) on a copy of the two stored
    files in a temporary folder, the document changed by plant(doc) and summary.txt written from the changed document
    (so that only the check under test can fail) -> (exit status, what it printed).  derive() is answered from the
    stored summary's own Stage 0 view: the derivation itself (three rehearsals, minutes) is verify.sh's; what is under
    test here is what verify does with a STORED document."""
    stored = FP._read(FP.OUT_JSON)
    derived = FP.stage0_view(stored)
    out_dir = tempfile.mkdtemp(dir=TMP)
    d = copy.deepcopy(stored)
    if plant:
        plant(d)
    with open(os.path.join(out_dir, 'summary.json'), 'w') as f:
        f.write(FP._dump(d))
    with open(os.path.join(out_dir, 'summary.txt'), 'w') as f:
        f.write(FP.render(d))
    real = (FP.OUT_DIR, FP.OUT_JSON, FP.OUT_TXT, FP.derive)
    buf = io.StringIO()
    try:
        FP.OUT_DIR = out_dir
        FP.OUT_JSON, FP.OUT_TXT = os.path.join(out_dir, 'summary.json'), os.path.join(out_dir, 'summary.txt')
        FP.derive = lambda work, full, log=print: (copy.deepcopy(derived), {})
        with contextlib.redirect_stdout(buf):
            rc = FP._main(['verify', '--work', out_dir + '-work'])
    finally:
        FP.OUT_DIR, FP.OUT_JSON, FP.OUT_TXT, FP.derive = real
    return rc, buf.getvalue()


def test_check2_x3_x4_verify_on_planted_summaries():
    """Check round 2.  X3 (b/B5-1): verify without --full applies the expectations to the STORED document: run on a
    planted copy of the stored summary (the attacker's plant: fault_q1_A's Stage 1 reading "as pre-registered" on A, B)
    it ends with exit 1 and a line STORED SUMMARY NOT AS EXPECTED; this test fails when that check is taken out of
    verify.  X4 (b/B5-2): the stored fields of a stage that was sent agree with each other and with the scenario's
    Stage 0 part (the checker's plants p4, p5, p6, p13, p14, the plant of plant_fp_label.sh, and one plant for each
    condition alone); what is left to verify --full is a change of D that the worst number's difference follows and
    that stays on its side of tau (the checker's plants p7 and p8).  X6 (b/T-1): one scenario missing."""
    import su3manifest as MF
    assert FP.TAU == {'stage1': MF.PARAMS['tolerances']['tau1'], 'stage2': MF.PARAMS['tolerances']['tau2']}
    doc = FP._read(FP.OUT_JSON)
    same = ('rehearsal/faultpath/summary.json, every top-level field, the Stage 0 part of every scenario and the '
            'refusal of Stage 1 after the FAIL: same as re-derived')
    left = 'not re-derived here (verify --full does): the Stage 1 and Stage 2 parts of clean and fault_q1_A'
    rc, out = _verify_planted()
    assert rc == 0 and 'NOT AS EXPECTED' not in out and 'DIFFER' not in out, out
    assert same in out and left in out and 'rehearsal/faultpath/summary.txt: the text of summary.json' in out, out

    def st(d, name, k):
        return [s for s in d['scenarios'] if s['name'] == name][0][k]

    def relabel(d, name, k, verdict):                   # the label's verdict word alone
        s = st(d, name, k)
        old = s['label'].split(' (')[0]
        s['label'] = verdict + s['label'][len(old):]

    def fails(d, name, k, D, sign=1):                   # a FAIL in which every stored field agrees with the others
        s = st(d, name, k)
        relabel(d, name, k, 'FAIL')
        s.update(verdict='FAIL', D=D, worst_difference=sign * D, beyond_tau=[s['worst']])
        if k == 'stage1':
            s['ustep_difference'] = sign * D
    pre = 'NOT as pre-registered'
    plants = [
        # X3: the attacker's plant of attack round 1 (verify/F4), seen by the stored-document check alone
        ('F4', lambda d: st(d, 'fault_q1_A', 'stage1').update(
            label=st(d, 'fault_q1_A', 'stage1')['label'].replace(pre, 'as pre-registered'), ran_on=['A', 'B']),
         "fault_q1_A: stage1 ran on ['A', 'B'], expected ['B', 'C']", 1),
        # X4: the checker's plants
        ('p4', lambda d: relabel(d, 'fault_q1_A', 'stage1', 'PASS'),
         'fault_q1_A: the stage1 label does not begin with its verdict FAIL followed by " (" (it reads: PASS (NOT as '
         'pre-registered), round 2,', 1),
        ('p5', lambda d: st(d, 'clean', 'stage1').update(verdict='FAIL', beyond_tau=[FP.USTEP]),
         "clean: stage1 reads FAIL with D 0.040821 against tau 0.05 and ['s1_g100_Ustep_n04:A'] beyond tau; the verdict "
         'is FAIL exactly when a scored number lies beyond tau and exactly when D is above tau', 3),
        ('p6', lambda d: st(d, 'clean', 'stage2').update(verdict='FAIL'), 'clean: stage2 reads FAIL, expected PASS', 3),
        ('p13', lambda d: st(d, 'clean', 'stage1').update(tau=0.5),
         'clean: stage1 stores tau 0.5, not the tolerance of the stage, 0.05', 1),
        ('p14', lambda d: st(d, 'clean', 'stage1').update(variant='recorded', gate_randomisation='off'),
         'clean: stage1 stores variant recorded, looked arms dropped no and gate randomisation off; the scenario\'s '
         'Stage 0 consequences fix variant look, looked arms dropped no and gate randomisation on', 1),
        ('plant_fp_label.sh', lambda d: (relabel(d, 'fault_q1_A', 'stage1', 'PASS'), st(d, 'clean', 'stage1').update(
            D=0.0108, worst_difference=-0.0108, ustep_difference=-0.0108)),
         'fault_q1_A: the stage1 label does not begin with its verdict FAIL followed by " ("', 1),
        # X4: each condition alone (one line each: no other check sees the plant)
        ('the words after the verdict', lambda d: st(d, 'clean', 'stage1').update(
            label='PASS (%s), round 2, a device result' % pre),
         'clean: after its verdict the stage1 label does not read as the scenario\'s Stage 0 label does (it reads: PASS '
         '(NOT as pre-registered), round 2, a device result)', 1),
        ('a FAIL of clean Stage 1 that agrees with itself', lambda d: fails(d, 'clean', 'stage1', 0.0608, -1),
         'clean: stage1 reads FAIL, expected PASS', 1),
        ('a FAIL of clean Stage 2 that agrees with itself', lambda d: fails(d, 'clean', 'stage2', 0.0473),
         'clean: stage2 reads FAIL, expected PASS', 1),
        ('a FAIL of fault_q1_A Stage 2 that agrees with itself', lambda d: fails(d, 'fault_q1_A', 'stage2', 0.0473),
         'fault_q1_A: stage2 reads FAIL, expected PASS', 1),
        ('PASS with D above tau', lambda d: st(d, 'clean', 'stage1').update(
            D=0.0608, worst_difference=-0.0608, ustep_difference=-0.0608),
         'clean: stage1 reads PASS with D 0.0608 against tau 0.05 and [] beyond tau; the verdict is FAIL exactly when',
         1),
        ('PASS with a number beyond tau', lambda d: st(d, 'clean', 'stage2').update(beyond_tau=[FP.S2WORST]),
         "clean: stage2 reads PASS with D 0.017251 against tau 0.04 and ['s2_g150_M:X'] beyond tau; the verdict is FAIL "
         'exactly when', 1),
        ('FAIL with D below tau', lambda d: st(d, 'fault_q1_A', 'stage1').update(
            D=0.0443, worst_difference=-0.0443, ustep_difference=-0.0443),
         'fault_q1_A: stage1 reads FAIL with D 0.0443 against tau 0.05 and', 1),
        ('FAIL with nothing beyond tau', lambda d: st(d, 'fault_q1_A', 'stage1').update(beyond_tau=[]),
         'fault_q1_A: stage1 reads FAIL with D 0.054305 against tau 0.05 and [] beyond tau; the verdict is FAIL exactly '
         'when', 2),
        ('the size of the worst difference', lambda d: st(d, 'clean', 'stage2').update(worst_difference=0.01),
         'clean: stage2 stores the difference 0.01 for its worst scored number; its size is not D 0.017251', 1),
        ('the difference of the Stage 1 number', lambda d: st(d, 'clean', 'stage1').update(ustep_difference=-0.01),
         'clean: stage1 stores the difference -0.01 for s1_g100_Ustep_n04:A, which is its worst scored number with the '
         'difference -0.040821', 1),
        ('tau of Stage 2', lambda d: st(d, 'clean', 'stage2').update(tau=0.05),
         'clean: stage2 stores tau 0.05, not the tolerance of the stage, 0.04', 1),
        ('looked arms dropped', lambda d: st(d, 'clean', 'stage2').update(dropped_arms=['M', 'T']),
         'clean: stage2 stores variant look, looked arms dropped yes and gate randomisation on; the scenario\'s Stage 0 '
         'consequences fix variant look, looked arms dropped no and gate randomisation on', 1),
        ('gate randomisation', lambda d: st(d, 'fault_q1_A', 'stage2').update(gate_randomisation='off'),
         'fault_q1_A: stage2 stores variant look, looked arms dropped no and gate randomisation off;', 1),
        ('the variant at Stage 2', lambda d: st(d, 'clean', 'stage2').update(variant='recorded'),
         'clean: stage2 stores variant recorded, looked arms dropped no and gate randomisation on;', 1),
        ('the faults of a later job', lambda d: st(d, 'fault_q1_A', 'stage1').update(rehearsal_faults=[]),
         "fault_q1_A: the stage1 job records the faults [], the scenario's Stage 0 job [[13, 0.3]]", 1),
        ('a fault on a clean job', lambda d: st(d, 'clean', 'stage2').update(rehearsal_faults=[[13, 0.3]]),
         "clean: the stage2 job records the faults [[13, 0.3]], the scenario's Stage 0 job []", 1),
    ]
    for name, plant, words, n in plants:
        rc, out = _verify_planted(plant)
        lines = [ln for ln in out.splitlines() if ln.startswith('STORED SUMMARY NOT AS EXPECTED: ')]
        assert rc == 1 and any(words in ln for ln in lines) and len(lines) == n, (name, rc, out)
        # nothing else failed: the planted part is not re-derived, and the text is the text of the planted document
        assert same in out and left in out and 'DIFFER' not in out, (name, out)
        d2 = copy.deepcopy(doc)
        plant(d2)
        assert FP._dump(FP.stage0_view(d2)) == FP._dump(FP.stage0_view(doc)), name
    # what verify without --full leaves to verify --full, as its own text says: a change of D that the worst number's
    # difference follows and that stays on its side of tau (the checker's plants p7 and p8; the sign of the difference
    # belongs to it).  Held here so that what the documents say is left stays what the code leaves
    for name, plant in (('p7', lambda d: st(d, 'clean', 'stage1').update(
                             D=0.0108, worst_difference=-0.0108, ustep_difference=-0.0108)),
                        ('p8', lambda d: st(d, 'fault_q1_A', 'stage1').update(
                            D=0.0993, worst_difference=-0.0993, ustep_difference=-0.0993)),
                        ('the sign', lambda d: st(d, 'clean', 'stage2').update(worst_difference=-0.017251))):
        rc, out = _verify_planted(plant)
        assert rc == 0 and 'NOT AS EXPECTED' not in out and left in out, (name, rc, out)
    # X6 (b/T-1): one scenario missing from the stored summary.  The expectations see that the two scenarios the
    # limits speak of are not both there; verify's comparison sees each of the three
    for i, (name, reached) in enumerate((('clean', ['fault_q1_A']), ('fault_q1_A', ['clean']),
                                         ('faults_q1_A_to_E', None))):
        d2 = copy.deepcopy(doc)
        assert d2['scenarios'].pop(i)['name'] == name
        rc, out = _verify_planted(lambda d, i=i: d['scenarios'].pop(i))
        assert rc == 1 and 'DIFFERS from what is re-derived' in out, (name, rc, out)
        if reached is not None:
            want = 'the scenarios that reached Stages 1 and 2 are %s, not the two the limits speak of' % reached
            assert FP.expectation_problems(d2, full=True) == [want], (name, FP.expectation_problems(d2, full=True))
            assert 'STORED SUMMARY NOT AS EXPECTED: ' + want in out, (name, out)
    print('  X3: verify refuses a planted stored summary; X4: %d plants in the Stage 1 and Stage 2 parts seen, a change '
          'of D on its side of tau left to --full; X6: a scenario missing' % len(plants))


def test_passrate_pairs_file():
    P = R.Path
    assert R.passrate_pairs_files(P('/x/lines.json')) == (P('/x/passrate_pairs.txt'), P('/x/passrate_pairs.json'))
    assert R.passrate_pairs_files(P('/x/lines-20261213T101010Z.json')) == (
        P('/x/passrate_pairs-20261213T101010Z.txt'), P('/x/passrate_pairs-20261213T101010Z.json'))
    assert R.passrate_pairs_files(P('/x/cal.json')) == (P('/x/passrate_pairs-cal.txt'), P('/x/passrate_pairs-cal.json'))
    wd = os.path.join(TMP, 'pp')
    assert refusal(lambda: R.run(['lines', '--fake', 'FakeMarrakesh', '--workdir', wd])) is None
    open(os.path.join(wd, 'passrate_pairs.txt'), 'w').write('the table quoted at adoption\n')
    real = R.read_prereg
    try:
        R.read_prereg = lambda: dict(real(), status='ADOPTED')
        msg = refusal(lambda: R.run(['predict-passrate', '--workdir', wd, '--isa',
                                     os.path.join(ROOT, 'isa', 'fake_marrakesh'), '--trials', '100']))
    finally:
        R.read_prereg = real
    assert msg and 'already exists and the pre-registration is adopted' in msg and 'nothing was simulated' in msg, msg
    assert open(os.path.join(wd, 'passrate_pairs.txt')).read() == 'the table quoted at adoption\n'
    assert not os.path.exists(os.path.join(wd, 'passrate_pairs.json'))
    # information only: the file is written by predict-passrate; no rule reads it, and the gate reads only its
    # lines_file_sha256 (judgement B2 of attack round 1: the table belongs to the hardware_run/lines.json committed)
    src = open(os.path.join(ROOT, 'code', 'run_su3.py')).read()
    assert src.count('passrate_pairs_files(') == 2, src.count('passrate_pairs_files(')
    assert src.count("'passrate_pairs.json'") == 1 and src.count("get('lines_file_sha256')") == 1
    for fn in os.listdir(os.path.join(ROOT, 'code')):
        if fn.endswith('.py') and fn != 'run_su3.py':
            t = open(os.path.join(ROOT, 'code', fn)).read()
            assert 'passrate_pairs.' not in t and 'passrate_pairs-' not in t and 'passrate_pairs%' not in t, fn

TESTS = [test_fault_option_only_in_rehearse, test_parse_faults, test_plant_readout_faults, test_folder_keeps_its_faults,
         test_fault_is_a_deviation, test_norm_reason, test_stored_summary, test_attack1_b5_b8_b10_stored_summary,
         test_check2_x3_x4_verify_on_planted_summaries, test_passrate_pairs_file]

if __name__ == '__main__':
    import time
    import traceback
    bad = 0
    try:
        for t in TESTS:
            t0 = time.time()
            try:
                t()
                print('PASS %s (%.1f s)' % (t.__name__, time.time() - t0))
            except Exception as e:  # noqa: BLE001
                bad += 1
                traceback.print_exc()
                print('FAIL', t.__name__, type(e).__name__, str(e)[:300])
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    print('test_faultpath: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
