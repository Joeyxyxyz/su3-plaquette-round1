"""test_runner_offline.py -- the offline commands of code/run_su3.py, and the local rehearsal end to end.

Plain asserts; no pytest.  Offline: every socket connect, send and name lookup is blocked, HOME points at a
temporary folder, and every file is written into temporary folders that are removed at the end.  Run alone with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_runner_offline.py
or through tests/run_all.py (about 4 minutes, most of it qiskit-ibm-runtime's local mode).

  test_list ............ list: circuit counts, pubs and pinned costs per stage and variant
  test_predict ......... predict: the predictions regenerate to the stored files exactly
  test_params .......... params: deterministic bytes, the whole PARAMS block, code and prediction hashes, and
                         the pinned hashes of a backend export equal to the stored index hashes
  test_lines ........... lines --fake: the ranking's two lines; a hand choice is labelled a deviation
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
                         repeat agreement; predict-passrate reads it (SPEC 11.8)
Like test_runner_guards.py, this file runs under -I -B (check-prereg reports a run without them): started without
them, it starts itself again with them.
Device test only."""
import contextlib
import io
import json
import os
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
        assert '%d circuits' % n in out and 'both layouts: %d pubs' % (2 * n) in out, out[:300]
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
        assert e['index_sha256'] == side and len(e['files']) == e['n_files'] == {0: 32, 1: 262, 2: 88}[st]
    assert doc['sampler']['gate_twirling'] is True and doc['sampler']['measure_twirling'] is False
    assert R.sha256_file(a) in out
    # SPEC 12.9: the block beside the parameter file, printed last, then the line to quote, alone and last
    block = open(os.path.join(TMP, 'parameter_block.txt')).read()
    assert block == R.parameter_block_text(doc) and out.endswith(block + 'parameters_su3_round1.json sha256: %s\n'
                                                                  % R.sha256_file(b)), out[-300:]
    assert doc['export']['folder'] == R.rel_path(isa)                  # SPEC 12.3: relative to the package
    assert doc['launcher_sha256'] == R.sha256_file(os.path.join(ROOT, 'su3.sh'))     # SPEC 13.2
    assert 'lines chosen by: ranking' in block.split('\n')                           # SPEC 13.3
    out, err = run('params', '--out', os.path.join(TMP, 'pc.json'))
    assert err is None and json.load(open(os.path.join(TMP, 'pc.json')))['backend'] is None
    _o, err = run('params', '--out', os.path.join(HW, 'p.json'))
    assert err and 'not written under hardware_run' in err


def test_lines():
    out, err = run('lines', '--fake', 'FakeMarrakesh')
    assert err is None and 'chosen (ranking): A [12, 13, 14]  B [112, 111, 98]' in out, out
    out, err = run('lines', '--fake', 'FakeMarrakesh', '--line', '112,111,98', '--line', '12,13,14')
    assert err is None and 'chosen (hand (deviation))' in out, out
    _o, err = run('lines', '--fake', 'FakeMarrakesh', '--line', '12,13,14', '--line', '13,14,15')
    assert err and 'two disjoint lines' in err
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
    assert '382 files loaded back and checked' in out, out[-400:]
    t_export = time.time() - t0
    wd = os.path.join(TMP, 'rehearsal')
    os.makedirs(os.path.join(wd, 'isa'))
    shutil.copytree(out_isa, os.path.join(wd, 'isa', 'fake_marrakesh'))     # the export just checked
    out, err = run('rehearse', '--fake', 'FakeMarrakesh', '--shots', '200', '--nboot', '10', '--workdir', wd,
                   '--no-z3', '--continue-after-fail')
    assert err is None, (err, out[-1500:])
    summ = json.load(open(os.path.join(wd, 'rehearsal_summary.json')))
    s = R.load_session(wd)
    assert s['local'] is True and s['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98]}
    # SPEC 11.8: the rehearsal stores the snapshot's calibration of the six qubits in lines.json, as lines does
    lj = json.load(open(os.path.join(wd, 'lines.json')))
    assert lj['calibration']['backend'] == 'fake_marrakesh' and lj['calibration']['lines'] == s['lines']
    assert len(lj['predicted_agreement']['rows']) == 4 and 'predicted repeat agreement of a look' in out
    for k in (0, 1, 2):                                     # SPEC 11.7: every fetch wrote the raw result first
        assert s['job_stage%d' % k]['raw_result_sha256'] == R.sha256_file(os.path.join(wd, 'stage%d' % k,
                                                                                         'raw_result.json'))
        assert s['job_stage%d' % k]['preflight']['checks'][-1].startswith('RuntimeEncoder')
    assert s['validation']['verdict'] == 'PASS', s['validation']
    for k, n in ((0, 16), (1, 101), (2, 44)):
        rec = s['job_stage%d' % k]
        assert rec['local'] is True and rec['n_logical'] == n and rec['n_pubs'] == 2 * n
        assert rec['options']['sampler'] == 'qiskit_ibm_runtime.SamplerV2' and rec['options']['default_shots'] == 200
        data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
        for lab in ('A', 'B'):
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
        assert 'VERDICT: %s' % res['verdict_label'] in txt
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
            assert v['consequences'] == dict(stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on')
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
    assert doc['calibration']['backend'] == 'fake_marrakesh' and doc['lines'] == {'A': [12, 13, 14], 'B': [112, 111, 98]}
    assert doc['calibration']['lines'] == doc['lines'] and doc['local'] is True
    assert all(r['agreement'] is not None and not r['flag'] for r in doc['predicted_agreement']['rows'])
    _o, err = run('lines', '--fake', 'FakeMarrakesh', '--workdir', os.path.join(HW, 'x'))
    assert err and 'may not write under hardware_run' in err and os.path.exists(HW) == HW_EXISTED
    out, err = run('predict-passrate', '--workdir', lf, '--isa', os.path.join(ROOT, 'isa', 'fake_marrakesh'),
                   '--trials', '200')
    assert err is None, (err, out[-800:])
    # (progress lines go to stderr, which run() collects with stdout; the report itself starts with this line)
    assert '\nSimulation of a device with exactly the stored calibration numbers (the rehearsal\'s error model)' in \
        '\n' + out, out[:600]
    assert 'Stage 1 looked' in out and 'Stage 2' in out and '200 trials' in out, out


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
