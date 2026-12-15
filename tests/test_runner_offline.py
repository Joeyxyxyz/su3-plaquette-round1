"""test_runner_offline.py -- the offline commands of code/run_su3.py, and the local rehearsal end to end.

Plain asserts; no pytest.  Offline: every socket connect, send and name lookup is blocked, HOME points at a
temporary folder, and every file is written into temporary folders that are removed at the end.  Run alone with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_runner_offline.py
or through tests/run_all.py (about 4 minutes, most of it qiskit-ibm-runtime's local mode).

  test_list ............ list: circuit counts, pubs and pinned costs per stage and variant
  test_predict ......... predict: the predictions regenerate to the stored files exactly
  test_params .......... params: deterministic bytes, the whole PARAMS block, code and prediction hashes, and
                         the pinned hashes of a backend export equal to the stored index hashes
  test_lines ........... lines --fake: the ranking's six candidate lines (round 2); six lines by hand are labelled a
                         deviation, any other number is refused
  test_check_prereg .... check-prereg on the package as it is: a verdict, and nothing written
  test_fallback_local .. the pre-registered fallback sampler, built with SPEC 6's options, runs Stage 0 circuits in
                         local mode and returns per-register data
  test_export_and_rehearse  export-isa --fake writes the same index bytes as the stored export; then the whole
                         rehearsal (lines, export, the job as sent, local mode, fetch, conversion, validate,
                         analyses) on FakeMarrakesh for all three stages at 200 shots per layout; the
                         session records are final, the unlocking record's deviations are carried (SPEC
                         11.1), and a re-run of analyze-stage1 with no change rewrites result.json only
  test_noise_free_numbers  the runner's own path (local SamplerV2 on a noise-free simulator of FakeMarrakesh, the
                         runner's conversion of the result, su3analysis) at 2,000 shots per layout: every scored number
                         of Stages 1 and 2 lies within 5 binomial standard deviations of its prediction (clean-
                         regeneration review, finding 5), and both stages pass
  test_lines_fake_and_predict_passrate  lines --fake --workdir stores the calibration snapshot and prints the predicted
                         repeat agreement; predict-passrate reads it and prints one table of the 15 pairs of
                         candidate lines, both readout models, which it also writes beside lines.json as
                         passrate_pairs.txt and .json (SPEC 11.8, DESIGN_FINAL R19)
Like test_runner_guards.py, this file runs under -I -B (check-prereg reports a run without them): started without
them, it starts itself again with them.
Device test only."""
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import socket
import sys
import tempfile
import time

if __name__ == '__main__' and not (sys.flags.isolated and sys.flags.dont_write_bytecode):
    os.execv(sys.executable, [sys.executable, '-I', '-B', os.path.abspath(__file__)] + sys.argv[1:])


def _no_network(*a, **k):
    raise OSError('network access is blocked in test_runner_offline.py')


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network

TMP = tempfile.mkdtemp(prefix='su3-runner-offline-')
os.environ['HOME'] = os.path.join(TMP, 'home')
os.makedirs(os.environ['HOME'])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import run_su3 as R  # noqa: E402
import su3manifest as MF  # noqa: E402
# every variable the runner refuses (SPEC 11.5, 13.7: the analyses refuse them too) is removed
for _k in [k for k in os.environ if R._env_refused(k)]:
    del os.environ[_k]
# SPEC 13.2: the runner refuses unless Python was started on code/run_su3.py; this test file is the program here
R._STATE['main'] = R.__file__

HW = os.path.join(ROOT, 'hardware_run')


def stored_isa():
    """isa/fake_marrakesh as stored, or, while its index files predate SPEC 13.3 (no lines_chosen_by: the integration
    step exports it again), a copy marked as export-isa --fake marks it (its lines came from the ranking)."""
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    if all('lines_chosen_by' in json.load(open(os.path.join(isa, 'index_stage%d.json' % st))) for st in (0, 1, 2)):
        return isa
    cp = os.path.join(TMP, 'stored_isa_marked', 'fake_marrakesh')
    if not os.path.exists(cp):
        shutil.copytree(isa, cp)
        for st in (0, 1, 2):
            R.write_index_chosen(cp, st, R.CHOSEN_RANKING)
        print('  note: the stored isa/fake_marrakesh has no lines_chosen_by yet; a marked copy stands in for it')
    return cp
HW_EXISTED = os.path.exists(HW)


def run(*argv):
    """(output, SystemExit text or None) of run_su3.main(argv)."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            R.main(list(argv))
        return out.getvalue(), None
    except SystemExit as e:
        return out.getvalue(), str(e.code)


def test_list():
    for st, var, n in ((0, 'look', 16), (1, 'look', 101), (1, 'recorded', 103), (1, 'all', 131), (2, 'look', 44)):
        out, err = run('list', '--stage', str(st), '--variant', var)
        assert err is None, err
        # round 2 (R5, R11): Stage 0 on the six candidate lines, Stages 1 and 2 on the two selected lines
        want = 'the 6 candidate lines: %d pubs' % (6 * n) if st == 0 else 'the two selected lines: %d pubs' % (2 * n)
        assert '%d circuits' % n in out and want in out, out[:300]
    out, _ = run('list', '--stage', '0')
    assert 'estimate for the job: 35.6 s (x1.5: 53.4 s)' in out, out[-200:]     # 96,000 shots (R13: 35.6 s)
    out, _ = run('list', '--stage', '2')
    assert 's2_g200_Nstepz_n04' in out and 'two-qubit 57' in out and 'two-qubit 113' in out


def test_predict():
    out, err = run('predict')
    assert err is None, (err, out[-500:])
    assert 'every prediction file is reproduced exactly' in out


def test_params():
    a, b = os.path.join(TMP, 'pa.json'), os.path.join(TMP, 'pb.json')
    isa = stored_isa()
    for p in (a, b):
        out, err = run('params', '--isa', isa, '--out', p)
        assert err is None, err
    assert open(a, 'rb').read() == open(b, 'rb').read(), 'the parameter file is not deterministic'
    doc = json.load(open(a))
    assert MF.canonical_json(doc['parameters']) == MF.canonical_json(MF.PARAMS)
    assert doc['parameters_sha256'] == MF.parameter_hash() and doc['backend'] == 'fake_marrakesh'
    assert set(doc['code_sha256']) >= {'run_su3.py', 'su3analysis.py', 'su3isa.py', 'su3manifest.py'}
    assert set(doc['predictions_sha256']) == {'circuit_list.json', 'predictions_stage0.json', 'predictions_stage1.json',
                                              'predictions_stage2.json'}
    for st in (0, 1, 2):
        e = doc['export']['stages'][str(st)]
        side = open(os.path.join(isa, 'index_stage%d.sha256' % st)).read().split()[0]
        assert e['index_sha256'] == side and len(e['files']) == e['n_files'] == {0: 96, 1: 786, 2: 264}[st]
        assert e['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98], 'C': [34, 35, 19], 'D': [7, 6, 5], 'E': [45, 46, 47], 'F': [0, 1, 2]}, e['lines']
    assert doc['sampler']['gate_twirling'] is True and doc['sampler']['measure_twirling'] is False
    assert R.sha256_file(a) in out
    # SPEC 12.9: the block beside the parameter file, printed last, then the line to quote, alone and last
    block = open(os.path.join(TMP, 'parameter_block.txt')).read()
    assert block == R.parameter_block_text(doc) and out.endswith(block + 'parameters_su3_round2.json sha256: %s\n'
                                                                  % R.sha256_file(b)), out[-300:]
    assert doc['export']['folder'] == R.rel_path(isa)                  # SPEC 12.3: relative to the package
    assert doc['launcher_sha256'] == R.sha256_file(os.path.join(ROOT, 'su3.sh'))     # SPEC 13.2
    assert 'lines chosen by: ranking' in block.split('\n')                           # SPEC 13.3
    # round 2 (Part 3 of the design, BC1): the six lines in rank order and the new lines, and the round2 block
    bl = block.split('\n')
    i = bl.index('line A (x, y, z): 12, 13, 14')
    assert bl[i:i + 6] == ['line A (x, y, z): 12, 13, 14', 'line B (x, y, z): 112, 111, 98',
                           'line C (x, y, z): 34, 35, 19', 'line D (x, y, z): 7, 6, 5', 'line E (x, y, z): 45, 46, 47',
                           'line F (x, y, z): 0, 1, 2'], bl[i:i + 6]
    for ln in R.ROUND2_BLOCK_LINES:
        assert ln in bl, ln
    assert doc['round2'] == R.round2_block() and doc['round2']['candidate_labels'] == list('ABCDEF')
    assert doc['round2']['n_candidates'] == 6 and doc['round2']['stage0_min_passing'] == 2
    assert doc['round2']['job_list_start'] == '2026-12-13T00:00:00Z' and doc['round2']['round1']['job'] == \
        'dcemp4torb1c738u539g'
    out, err = run('params', '--out', os.path.join(TMP, 'pc.json'))
    assert err is None and json.load(open(os.path.join(TMP, 'pc.json')))['backend'] is None
    _o, err = run('params', '--out', os.path.join(HW, 'p.json'))
    assert err and 'not written under hardware_run' in err


def test_lines():
    out, err = run('lines', '--fake', 'FakeMarrakesh')
    assert err is None and ('recorded (ranking): A [12, 13, 14]  B [112, 111, 98]  C [34, 35, 19]  D [7, 6, 5]  '
                            'E [45, 46, 47]  F [0, 1, 2]') in out, out
    # R3: every candidate printed with its rank, and the agreement of the twelve model qubits
    for lab, rank, line in (('A', 1, '[12, 13, 14]'), ('C', 4, '[34, 35, 19]'), ('F', 14, '[0, 1, 2]')):
        assert '  %s  rank %3d  line %-16s' % (lab, rank, line) in out, (lab, out)
    assert sum(1 for ln in out.splitlines() if ln.startswith('  layout ')) == 12, out
    six = ['12,13,14', '112,111,98', '34,35,19', '7,6,5', '45,46,47', '0,1,2']
    args = [x for ln in six for x in ('--line', ln)]
    out, err = run('lines', '--fake', 'FakeMarrakesh', *args)
    assert err is None and 'recorded (ranking)' in out, out          # the ranking's own six, in its order
    swapped = six[1:2] + six[:1] + six[2:]
    out, err = run('lines', '--fake', 'FakeMarrakesh', *[x for ln in swapped for x in ('--line', ln)])
    assert err is None and 'recorded (hand (deviation)): A [112, 111, 98]  B [12, 13, 14]' in out, out
    for n in (2, 5, 7):                   # fewer or more than six lines by hand: refused
        lines = (six + ['20,21,22'])[:n]
        _o, err = run('lines', '--fake', 'FakeMarrakesh', *[x for ln in lines for x in ('--line', ln)])
        assert err and 'must be exactly 6 lines' in err and 'got %d' % n in err, (n, err)
    _o, err = run('lines', '--fake', 'FakeMarrakesh', *[x for ln in six[:5] + ['13,14,15'] for x in ('--line', ln)])
    assert err and 'must share no qubit' in err, err
    _o, err = run('lines', '--fake', 'FakeMarrakesh', '--line', '12,13', '--line', '13,14,15')
    assert err and 'three qubit numbers' in err


def test_check_prereg():
    out, err = run('check-prereg')
    assert ('READY' in out and err is None) or (err and 'NOT READY' in err), (out, err)
    assert os.path.exists(HW) == HW_EXISTED, 'check-prereg wrote hardware_run/'


def test_fallback_local():
    from qiskit import qasm3
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    be = FakeMarrakesh()
    s, rec = R.make_sampler('fallback', be, True, 64)
    assert rec['kind'] == 'fallback' and rec['gate_twirling'] and rec['dd_sequence'] == 'XY4'
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh', 'stage0')
    qcs = [qasm3.loads(open(os.path.join(isa, f)).read()) for f in ('s0_known_a__A.qasm', 's0_mcm_prep1_1__B.qasm')]
    res = s.run([(qc, None, 64) for qc in qcs]).result()
    assert sorted(res[0].data.keys()) == ['fin', 'mid', 'rec'] and res[0].data.fin.num_shots == 64


def test_export_and_rehearse():
    t0 = time.time()
    out_isa = os.path.join(TMP, 'isa_out', 'fake_marrakesh')
    out, err = run('export-isa', '--fake', 'FakeMarrakesh', '--out', out_isa)
    assert err is None, (err, out[-800:])
    for st in (0, 1, 2):
        a = open(os.path.join(out_isa, 'index_stage%d.sha256' % st)).read().split()[0]
        b = open(os.path.join(stored_isa(), 'index_stage%d.sha256' % st)).read().split()[0]
        assert a == b, 'export-isa wrote other index bytes than the stored export (stage %d)' % st
        # SPEC 13.3: every index records how its lines were chosen
        assert json.load(open(os.path.join(out_isa, 'index_stage%d.json' % st)))['lines_chosen_by'] == 'ranking'
    assert '1146 files loaded back and checked' in out, out[-400:]      # round 2: six candidate lines
    t_export = time.time() - t0
    wd = os.path.join(TMP, 'rehearsal')
    os.makedirs(os.path.join(wd, 'isa'))
    shutil.copytree(out_isa, os.path.join(wd, 'isa', 'fake_marrakesh'))     # the export just checked
    out, err = run('rehearse', '--fake', 'FakeMarrakesh', '--shots', '200', '--nboot', '10', '--workdir', wd,
                   '--no-z3', '--continue-after-fail')
    assert err is None, (err, out[-1500:])
    summ = json.load(open(os.path.join(wd, 'rehearsal_summary.json')))
    s = R.load_session(wd)
    assert s['local'] is True and s['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98], 'C': [34, 35, 19], 'D': [7, 6, 5], 'E': [45, 46, 47], 'F': [0, 1, 2]}
    # SPEC 11.8: the rehearsal stores the snapshot's calibration of the six lines in lines.json, as lines does
    lj = json.load(open(os.path.join(wd, 'lines.json')))
    assert lj['calibration']['backend'] == 'fake_marrakesh' and lj['calibration']['lines'] == s['lines']
    assert len(lj['predicted_agreement']['rows']) == 12 and 'predicted repeat agreement of a look' in out
    assert [r['rank'] for r in lj['candidates']] == [1, 2, 4, 5, 7, 14]
    for k in (0, 1, 2):                                     # SPEC 11.7: every fetch wrote the raw result first
        assert s['job_stage%d' % k]['raw_result_sha256'] == R.sha256_file(os.path.join(wd, 'stage%d' % k,
                                                                                         'raw_result.json'))
        assert s['job_stage%d' % k]['preflight']['checks'][-1].startswith('RuntimeEncoder')
    assert s['validation']['verdict'] == 'PASS', s['validation']
    # round 2: Stage 0 on the six candidate lines (ranks from lines.json), Stages 1 and 2 on the recorded selection
    sel = s['validation']['selected_lines']
    assert len(sel) == 2 and sel == [lab for lab in 'ABCDEF' if lab in sel] and s['validation']['n_candidates'] == 6
    assert s['job_stage0']['candidate_ranks'] == dict(zip('ABCDEF', [1, 2, 4, 5, 7, 14]))
    for k, n in ((0, 16), (1, 101), (2, 44)):
        rec = s['job_stage%d' % k]
        labs = list('ABCDEF') if k == 0 else sel
        assert rec['local'] is True and rec['n_logical'] == n and rec['n_pubs'] == len(labs) * n
        assert R.pub_labels(rec) == labs
        assert rec['options']['sampler'] == 'qiskit_ibm_runtime.SamplerV2' and rec['options']['default_shots'] == 200
        data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
        assert list(data['layouts']) == labs
        for lab in labs:
            c = data['layouts'][lab]['counts']
            assert len(c) == n and all(sum(v.values()) == 200 for v in c.values())
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        assert res['verdict'] in ('PASS', 'FAIL', 'NO VERDICT') and 'NOT as pre-registered' in res['verdict_label']
        devs = res['runner']['deviations']
        assert devs[0].startswith('rehearsal: local simulation') and any('shots per layout 200' in d for d in devs)
        if k == 2 and not R.stage1_opens_stage2(s['analysis_stage1']['verdict']):   # SPEC amendment 6 and 18:
            assert any('after a Stage 1 whose verdict does not open it' in d for d in devs), devs  # recorded
        elif k == 2:      # SPEC 18: a Stage 1 PASS or FAIL opens Stage 2 by itself; --continue-after-fail is not used
            assert not any('after a Stage 1 whose verdict does not open it' in d for d in devs), devs
            assert s['job_stage2']['stage2_after_stage1_not_passed'] is False
        txt = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
        assert 'VERDICT: %s' % res['verdict_label'] in txt and res['verdict_label'].endswith(', ' + R.ROUND2_LABEL)
        assert txt.startswith('SU(3) one-plaquette device test, round 2 -- Stage %d\nround 1: ' % k) and res['round'] == 2
        assert (R.STAGE2_OWN_VERDICT in txt) == (k == 2), k       # SPEC 18: Stage 2's head says its verdict is its own
        if k:      # SPEC 12.12: a rehearsal keeps the draft's text beside the tolerance
            assert '(%s)' % MF.PARAMS['tolerances']['status'] in txt and 'pre-registered value' not in txt
    # SPEC 11.1: a rehearsal's records are final (no change since its jobs were sent), and the deviations of the
    # record that unlocked a stage are carried into it (a text the stage lists itself is not repeated)
    assert s['validation']['final'] is True and s['analysis_stage1']['final'] is True
    devs1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))['runner']['deviations']
    assert ('the Stage 0 validation that unlocked this stage was NOT as pre-registered: shots per layout 200, the '
            'parameters fix 1000') in devs1, devs1
    assert sum('bootstrap with 10 replicates' in d for d in devs1) == 1 and sum(d.startswith('rehearsal: local') for d
                                                                             in devs1) == 1, devs1
    v1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))['verdict']
    out, err = run('analyze-stage1', '--workdir', wd, '--no-z3')
    assert err is None and json.load(open(os.path.join(wd, 'stage1', 'result.json')))['verdict'] == v1
    # a run with no change rewrites result.json; nothing is written beside it
    assert not [f for f in os.listdir(os.path.join(wd, 'stage1')) if f.startswith('result.changed-')]
    out, err = run('status', '--workdir', wd)
    assert err is None and 'Stage 2: job' in out and '(rehearsal)' in out
    out, err = run('rehearse', '--fake', 'FakeMarrakesh', '--stage', '0', '--shots', '200', '--workdir', wd)
    assert err and 'already records a Stage 0 job' in err
    _o, err = run('submit-stage1', '--workdir', wd)
    assert err and 'works in hardware_run/' in err
    # SPEC 13.8: no record of the rehearsal holds an absolute path (its gate's problems included); a path relative to the
    # package, with '..' parts, is allowed (SPEC 12.3)
    for dp, _dn, fn in os.walk(wd):
        for f in fn:
            if f.endswith(('.json', '.txt')):
                text = open(os.path.join(dp, f)).read()
                assert text.count(TMP) == text.count('..' + TMP), os.path.join(dp, f)
    assert os.path.exists(HW) == HW_EXISTED, 'the rehearsal wrote hardware_run/'
    print('  export %.0f s; rehearsal %s s (stage seconds %s); verdicts: Stage 0 %s, Stage 1 %s, Stage 2 %s' % (
        t_export, summ['total_seconds'], summ['seconds'], s['validation']['label'], s['analysis_stage1']['label'],
        summ.get('stage2')))


def test_noise_free_numbers():
    """Every scored number within 5 binomial standard deviations of its prediction.  N = 2 x 2,000 shots (both layouts,
    equal weight); a mean of a +-1 reading (second reading, correlation, A, X) has sd sqrt((1 - m^2) / N), a
    probability (P1, P2) sqrt(p (1 - p) / N), the conditional p2_given_p1 the same with N times P(mid = P1); a step-arm
    number is multiplied by (reference predicted / reference measured), whose own sampling error is allowed for by
    doubling its sd.  On a noise-free simulator the readout calibration is exact, so nothing else adds spread."""
    import math
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    import su3analysis as A
    shots = 2000
    isa = stored_isa()
    sim = AerSimulator.from_backend(FakeMarrakesh(), noise_model=None)
    wd = os.path.join(TMP, 'noise_free')
    os.makedirs(wd)
    idx = json.load(open(os.path.join(isa, 'index_stage0.json')))
    R.save_session(wd, dict(backend='fake_marrakesh', lines=idx['lines'], lines_chosen_by='ranking', local=True))
    doc = R.build_params_doc(isa)
    pfile = os.path.join(wd, 'parameters_rehearsal.json')
    open(pfile, 'wb').write(R.params_bytes(doc))
    gate = dict(R.prereg_problems('fake_marrakesh', wd)[0], parameters_sha256=R.sha256_file(pfile),
                parameters_file=R.rel_path(pfile, wd),
                note='rehearsal: the gate is evaluated and recorded, not enforced')
    local = dict(backend=sim, seed=20261202, params_doc=doc, export_folder=isa, gate=gate, shots=shots,
                 continue_after_fail=False)
    t0 = time.time()
    for k in (0, 1, 2):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            job = R.submit_stage(k, wd, local=local)
            R.fetch(k, wd, job=job)
            if k == 0:
                v = R.validate(wd, nboot=0)
            else:
                R.analyze(k, wd, nboot=0, z3=False)
        if k == 0:
            assert v['verdict'] == 'PASS' and v['final'] is True, v
            assert v['consequences'] == dict(stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on',
                                             selected_lines=['A', 'B'])
    worst = {}
    for k in (1, 2):
        preds = A.load_predictions(k, os.path.join(ROOT, 'predictions'))['circuits']
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        assert res['problems'] == [] and len(res['scored']) == {1: 32, 2: 16}[k]
        raw = json.load(open(os.path.join(wd, 'stage%d' % k, 'raw_result.json')))
        assert raw['__type__'] == 'PrimitiveResult'                    # SPEC 11.7: the raw result is on disk
        n = 2 * shots
        zs = []
        for row in res['scored']:
            pred, avg, q = row['predicted'], row['average'], row['quantity']
            assert avg is not None and row['has_value'], row['name']
            n_eff = n
            if q == 'p2_given_p1':
                n_eff = n * sum(p for key, p in preds[row['circuit']]['distribution'].items()
                                if 'mid=00' in key.split(' '))
            if q in ('P1', 'P2', 'p2_given_p1'):
                var = max(pred * (1 - pred), 1.0 / n_eff)
            else:
                var = max(1 - pred * pred, 1.0 / n_eff)
            sd = math.sqrt(var / n_eff) * (2 if row.get('reference') else 1)
            z = abs(avg - pred) / sd
            zs.append((z, row['name']))
            assert z <= 5, (row['name'], avg, pred, sd, z)
        worst[k] = max(zs)
        assert res['verdict'] == 'PASS', (k, res['rule'])
    print('  noise-free simulator, %d shots per layout: largest |measured - predicted| / sd: Stage 1 %.2f (%s), '
          'Stage 2 %.2f (%s); D1 %.4f, D2 %.4f; %.0f s' % (
              shots, worst[1][0], worst[1][1], worst[2][0], worst[2][1],
              json.load(open(os.path.join(wd, 'stage1', 'result.json')))['rule']['D'],
              json.load(open(os.path.join(wd, 'stage2', 'result.json')))['rule']['D'], time.time() - t0))


def test_lines_fake_and_predict_passrate():
    lf = os.path.join(TMP, 'lines_fake')
    out, err = run('lines', '--fake', 'FakeMarrakesh', '--workdir', lf)
    assert err is None, err
    assert 'predicted repeat agreement of a look' in out and 'layout A q1 (qubit  13)' in out, out
    doc = json.load(open(os.path.join(lf, 'lines.json')))
    assert doc['calibration']['backend'] == 'fake_marrakesh' and doc['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98], 'C': [34, 35, 19], 'D': [7, 6, 5], 'E': [45, 46, 47], 'F': [0, 1, 2]}
    # R3: lines.json records the full ranking row of every candidate
    assert [(r['label'], r['rank'], r['line']) for r in doc['candidates']] == [
        ('A', 1, [12, 13, 14]), ('B', 2, [112, 111, 98]), ('C', 4, [34, 35, 19]), ('D', 5, [7, 6, 5]),
        ('E', 7, [45, 46, 47]), ('F', 14, [0, 1, 2])]
    for r in doc['candidates']:
        assert set(r) >= {'rank', 'line', 'couplers', 'readout', 'mean_2q', 'mean_readout', 'score', 'excluded',
                          'reasons'} and r['excluded'] is False, r
    assert doc['calibration']['lines'] == doc['lines'] and doc['local'] is True
    assert all(r['agreement'] is not None and not r['flag'] for r in doc['predicted_agreement']['rows'])
    _o, err = run('lines', '--fake', 'FakeMarrakesh', '--workdir', os.path.join(HW, 'x'))
    assert err and 'may not write under hardware_run' in err and os.path.exists(HW) == HW_EXISTED
    out, err = run('predict-passrate', '--workdir', lf, '--isa', os.path.join(ROOT, 'isa', 'fake_marrakesh'),
                   '--trials', '200')
    assert err is None, (err, out[-800:])
    # (progress lines go to stderr, which run() collects with stdout; the report itself starts with these lines)
    assert '\nPredicted pass rates of every pair of candidate lines (round 2, R19).  Information only: no rule' in \
        '\n' + out, out[:600]
    assert '\nSimulation of a device with exactly the stored calibration numbers (the rehearsal\'s error model)' in \
        '\n' + out, out[:600]
    assert 'Stage 1 looked (tau 0.050)' in out and 'Stage 1 recorded (tau 0.050)' in out and \
        'Stage 2 (tau 0.040)' in out and '200 trials per figure' in out, out
    # R19: the 15 pairs, each with both readout models, in one table; written beside lines.json
    pairs = [(a, b) for i, a in enumerate('ABCDEF') for b in 'ABCDEF'[i + 1:]]
    for a, b in pairs:
        assert re.search(r'\n  %s, %s   averaged  \S.*\n {9}separate  \S' % (a, b), out), ((a, b), out[-3000:])
    txt = open(os.path.join(lf, 'passrate_pairs.txt')).read()
    assert txt.startswith('computed from ') and txt in out, (txt[:300], out[:300])
    doc = json.load(open(os.path.join(lf, 'passrate_pairs.json')))
    assert [tuple(r['pair']) for r in doc['pairs']] == pairs and doc['trials'] == 200
    assert all(sorted(r['rules_by_readout']) == ['averaged', 'separate'] and
               sorted(r['rules_by_readout']['averaged']) == ['s1_look', 's1_recorded', 's2'] for r in doc['pairs'])
    # check round 2, R11: the note says what the gate reads; this table lies outside hardware_run/, where no command
    # reads it
    assert doc['note'] == ('information only (DESIGN_FINAL R19): no rule of the pre-registration uses these figures; no '
                           'command reads this file (the gate reads only the lines_file_sha256 of the table beside '
                           'hardware_run/lines.json)') and doc['lines_file_sha256'] == \
        hashlib.sha256(open(os.path.join(lf, 'lines.json'), 'rb').read()).hexdigest()


TESTS = [test_list, test_predict, test_params, test_lines, test_check_prereg, test_fallback_local,
         test_export_and_rehearse, test_noise_free_numbers, test_lines_fake_and_predict_passrate]

if __name__ == '__main__':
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
    print('test_runner_offline: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
