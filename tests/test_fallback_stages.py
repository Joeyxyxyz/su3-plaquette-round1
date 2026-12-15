"""test_fallback_stages.py -- SPEC amendment 8: the pre-registered fallback (client-side) sampler carries a full
Stage 1 job and a full Stage 2 job, without the idle controls (arm I), with gate randomisation on, end to end
through the runner (code/run_su3.py submit_stage in local mode, fetch, conversion, analysis); and it is refused
for a stage whose Stage 0 switched gate randomisation off.

Plain asserts; no pytest.  Offline: every socket connect, send and name lookup is blocked, HOME points at a
temporary folder, and every file is written into a temporary folder removed at the end.  Run alone with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_fallback_stages.py
or through tests/run_all.py.

The jobs run in qiskit-ibm-runtime's local mode on a noise-free Aer simulator built from FakeMarrakesh's
target (AerSimulator.from_backend(..., noise_model=None)), so that a full Stage 1 job takes seconds instead of
about 20 minutes; what is tested is the client-side build of every exported circuit (twirling, dynamical
decoupling), the run, the per-register results and the analysis, not the noise.  The same exported Stage 2
circuits (I arms left out) were also run through the fallback with FakeMarrakesh's full noise model, outside
this test (84 pubs, accepted).

Local mode has a defect that limits what this test can show (test_local_randomisation_defect).  Its cause, found by
the first-contact review (finding 11), is in qiskit-aer 0.18.2, not in qiskit-ibm-runtime: with gate randomisation
on, the client-side sampler splits a pub into randomisations of at least 64 shots, and for a circuit with no
two-qubit gate the randomised template has no parameters; Aer's SamplerV2 then runs it once for the whole array of
randomisations and returns all bits 0 for the others.  Circuits with a two-qubit gate come back right in every
randomisation.  It is not code the service runs.  The jobs here therefore run at 64 shots per layout (one
randomisation), and the runner refuses a local fallback rehearsal above that.

  test_fallback_cannot_build ..... why amendment 8 is needed: with gate randomisation on, the fallback refuses
                                   the idle controls (SamplexBuildError); with it off, every circuit
                                   ('ALAP schedule runs on physical circuits only')
  test_fallback_full_stages ...... Stage 0 (16 circuits x 6 candidate lines), then a full Stage 1 job (97 circuits x
                                   the 2 selected lines) and a full Stage 2
                                   job (42 x 2) with the fallback: I arms left out and recorded as a
                                   pre-registered consequence, never as missing or as a deviation; Stage 0, which
                                   holds no idle control, leaves nothing out (SPEC 12.12)
  test_fallback_refused_without_randomisation   Stage 0 said 'gate randomisation off': the runner refuses to send
                                   Stages 1 and 2 with the fallback, and says why
  test_local_randomisation_defect  the local-mode defect above, as observed (a circuit with no two-qubit gate wrong
                                   after the first randomisation, a circuit with one right in every randomisation),
                                   and the runner's refusal of a local fallback rehearsal above 64 shots per layout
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


def _no_network(*a, **k):
    raise OSError('network access is blocked in test_fallback_stages.py')


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network

for _k in [k for k in os.environ if k.startswith('QISKIT_IBM_')]:
    del os.environ[_k]
TMP = tempfile.mkdtemp(prefix='su3-fallback-')
os.environ['HOME'] = os.path.join(TMP, 'home')
os.makedirs(os.environ['HOME'])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import run_su3 as R  # noqa: E402
import su3analysis as A  # noqa: E402
for _k in [k for k in os.environ if R._env_refused(k)]:     # SPEC 13.7: the analyses refuse them too
    del os.environ[_k]
R._STATE['main'] = R.__file__              # SPEC 13.2: this test file is the program; it declares the runner's file

# the stored export, marked as export-isa marks it while its index files predate SPEC 13.3 (no lines_chosen_by)
ISA = os.path.join(TMP, 'isa', 'fake_marrakesh')
shutil.copytree(os.path.join(ROOT, 'isa', 'fake_marrakesh'), ISA)
for _st in (0, 1, 2):
    if 'lines_chosen_by' not in json.load(open(os.path.join(ISA, 'index_stage%d.json' % _st))):
        R.write_index_chosen(ISA, _st, R.CHOSEN_RANKING)
HW = os.path.join(ROOT, 'hardware_run')
HW_EXISTED = os.path.exists(HW)
SHOTS = 64                        # per layout: one randomisation (see the docstring); the verdicts are not the point
_SIM = {}


def simulator():
    if 'sim' not in _SIM:
        from qiskit_aer import AerSimulator
        from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
        _SIM['fake'] = FakeMarrakesh()
        _SIM['sim'] = AerSimulator.from_backend(_SIM['fake'], noise_model=None)
    return _SIM['sim']


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        return fn(*a, **k), out.getvalue()


def refusal(fn):
    try:
        quiet(fn)
    except SystemExit as e:
        return str(e.code)
    return None


def rehearsal_folder(name, consequences=None):
    """A local (rehearsal) folder set up as run_su3.py rehearse sets one up, on the stored FakeMarrakesh export."""
    wd = os.path.join(TMP, name)
    os.makedirs(wd)
    idx = json.load(open(os.path.join(ISA, 'index_stage0.json')))
    s = R.load_session(wd)
    s.update(backend='fake_marrakesh', lines=idx['lines'], lines_chosen_by='ranking', local=True)
    R.save_session(wd, s)
    doc = R.build_params_doc(ISA)
    pfile = os.path.join(wd, 'parameters_rehearsal.json')
    open(pfile, 'wb').write(R.params_bytes(doc))
    gate, _problems, _d = R.prereg_problems('fake_marrakesh', wd)
    gate = dict(gate, parameters_sha256=R.sha256_file(pfile), parameters_file=R.rel_path(pfile, wd),
                note='rehearsal: the gate is evaluated and recorded, not enforced')
    local = dict(backend=simulator(), seed=None, params_doc=doc, export_folder=ISA, gate=gate, shots=SHOTS,
                 continue_after_fail=True)
    if consequences is not None:            # a Stage 0 validation already recorded (constructed for the test)
        s = R.load_session(wd)
        s['job_stage0'] = dict(id='local-stage0', backend='fake_marrakesh', lines=idx['lines'], local=True)
        # final=True: SPEC 11.1 lets only a final record unlock a stage (this one stands for a run with no change)
        s['validation'] = dict(verdict='PASS', job_id='local-stage0', local=True, consequences=consequences, final=True,
                               selected_lines=consequences.get('selected_lines'))
        R.save_session(wd, s)
    return wd, local


def arm_of(cid):
    return A.load_predictions(int(cid[1]))['circuits'][cid]['arm']


def test_fallback_cannot_build():
    from qiskit import qasm3
    sim = simulator()
    i_arm = qasm3.loads(open(os.path.join(ISA, 'stage2', 's2_g150_I__A.qasm')).read())
    other = qasm3.loads(open(os.path.join(ISA, 'stage2', 's2_g150_T_t06700__A.qasm')).read())
    on, _ = R.make_sampler('fallback', sim, True, 16)
    try:
        on.run([(i_arm, None, 16)]).result()
        raise AssertionError('the fallback built an idle control with randomised gates')
    except Exception as e:  # noqa: BLE001
        assert type(e).__name__ == 'SamplexBuildError' and R.classify_failure(e) == 'client', repr(e)
    res = on.run([(other, None, 64)]).result()
    assert sorted(res[0].data.keys()) == ['fin', 'mid'] and res[0].data.fin.num_shots == 64
    # with randomisation, the sampler rounds the shots up to whole randomisations (at least 64 shots each)
    res = on.run([(other, None, 1000)]).result()
    assert res[0].data.fin.num_shots == 1024, res[0].data.fin.num_shots
    off, _ = R.make_sampler('fallback', sim, False, 16)
    try:
        off.run([(other, None, 16)]).result()
        raise AssertionError('the fallback ran a circuit with gate randomisation off')
    except Exception as e:  # noqa: BLE001
        assert 'ALAP schedule runs on physical circuits only' in str(e) and R.classify_failure(e) == 'client', repr(e)


def test_fallback_full_stages():
    from qiskit_ibm_runtime import RuntimeDecoder
    t0 = time.time()
    wd, local = rehearsal_folder('full')
    seconds = {}
    for k in (0, 1, 2):
        t = time.time()
        job, _ = quiet(R.submit_stage, k, wd, kind='fallback', local=local)
        quiet(R.fetch, k, wd, job=job)
        if k == 0:
            v, _ = quiet(R.validate, wd, nboot=0)
            assert v['verdict'] == 'PASS', v
            assert v['consequences']['gate_randomisation'] == 'on'
        else:
            res, _ = quiet(R.analyze, k, wd, nboot=0, z3=False)
            assert res['verdict'] in ('PASS', 'FAIL'), res['verdict']
        seconds[k] = round(time.time() - t, 1)
    s = R.load_session(wd)
    # round 2: Stage 0 on the six candidate lines, Stages 1 and 2 on the two selected (A and B on this snapshot)
    assert s['validation']['selected_lines'] == ['A', 'B'], s['validation']
    for k, n_all, n_idle in ((0, 16, 0), (1, 101, 4), (2, 44, 2)):
        rec = s['job_stage%d' % k]
        labs = list('ABCDEF') if k == 0 else ['A', 'B']
        assert rec['local'] is True and rec['options']['kind'] == 'fallback' and rec['options']['gate_twirling'] is True
        assert rec['options']['dd_sequence'] == 'XY4' and rec['options']['measure_twirling'] is False
        assert rec['n_logical'] == n_all - n_idle and rec['n_pubs'] == len(labs) * (n_all - n_idle), (k, rec['n_pubs'])
        assert R.pub_labels(rec) == labs
        # SPEC 12.12: the fallback leaves out only the arms the stage holds (Stage 0 has no idle control)
        if n_idle:
            assert rec['omitted_arms'] == ['I'] and 'amendment 8' in rec['omitted_reason']
        else:
            assert rec['omitted_arms'] == [] and rec['omitted_reason'] is None, rec['omitted_arms']
        assert not any(arm_of(cid) == 'I' for cid, _lab, _h in rec['pubs'])
        data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
        # SPEC 11.7: the raw result is on disk; RuntimeDecoder reads it back to the same counts.  0.51.0's encoder
        # cannot write the client-side sampler's result metadata: it is written by its fields, and its class listed
        raw = json.loads(open(os.path.join(wd, 'stage%d' % k, 'raw_result.json')).read(), cls=RuntimeDecoder)
        assert rec['raw_result_sha256'] == R.sha256_file(os.path.join(wd, 'stage%d' % k, 'raw_result.json'))
        assert rec['raw_result_unencoded'] == ['qiskit_ibm_runtime.results.quantum_program.Metadata'], rec
        assert json.loads(json.dumps(R.counts_from_result(k, rec, raw)))['layouts'] == data['layouts']
        assert data['returned_shots']['sent_per_pub'] == SHOTS and data['returned_shots']['min'] == SHOTS, data['returned_shots']
        assert list(data['layouts']) == labs
        for lab in labs:
            c = data['layouts'][lab]['counts']
            assert len(c) == n_all - n_idle and all(sum(v.values()) >= SHOTS for v in c.values())
        if k == 0:
            # SPEC 12.12: no arm is left out of Stage 0 under the fallback, and none is reported as left out
            devs0 = json.load(open(os.path.join(wd, 'stage0', 'result.json')))['runner']['deviations']
            assert not any('arms left out' in d for d in devs0), devs0
            continue
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        idle = sorted(cid for cid in A.load_predictions(k)['circuits'] if arm_of(cid) == 'I')
        assert len(idle) == n_idle and sorted(res['dropped_circuits']['ids']) == idle, res.get('dropped_circuits')
        assert 'amendment 8' in res['dropped_circuits']['reason']
        assert res['problems'] == [], res['problems']                       # nothing missing
        assert res['rule']['missing'] == [] and res['rule']['n_scored'] == {1: 32, 2: 16}[k]
        devs = res['runner']['deviations']
        # (the gate's problems at submission are carried as 'at submission: ...' lines; they are not about arms)
        assert not any(('left out' in d or 'missing' in d) and not d.startswith('at submission:') for d in devs), devs
        assert not any(d.startswith('sampler options') for d in devs), devs
        txt = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
        assert 'dropped (not missing' in txt
    assert os.path.exists(HW) == HW_EXISTED
    print('  fallback, local mode, noise-free simulator of FakeMarrakesh, %d shots per layout: seconds per stage %s '
          '(total %.0f s); verdicts Stage 1 %s, Stage 2 %s' % (
              SHOTS, seconds, time.time() - t0, s['analysis_stage1']['verdict'],
              json.load(open(os.path.join(wd, 'stage2', 'result.json')))['verdict']))


def test_fallback_refused_without_randomisation():
    off = dict(stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='off', selected_lines=['A', 'B'])
    wd, local = rehearsal_folder('no_twirl', consequences=off)
    msg = refusal(lambda: R.submit_stage(1, wd, kind='fallback', local=local))
    assert msg and 'cannot carry a job with gate randomisation off' in msg and 'amendment 8' in msg, msg
    assert 'Nothing was sent' in msg
    s = R.load_session(wd)
    assert not R._job(s, 1) and not R._pending(s, 1)
    # the primary sampler is not affected: its Stage 1 plan follows Stage 0 (randomisation off)
    assert R.stage_plan(1, s)[2] is False


def test_local_randomisation_defect():
    from qiskit import qasm3
    walk = qasm3.loads(open(os.path.join(ISA, 'stage0', 's0_walk_0__A.qasm')).read())      # X on q0: fin = 01 always
    on, _ = R.make_sampler('fallback', simulator(), True, 64)
    r = [on.run([(walk, None, n)]).result()[0] for n in (64, 256)]     # one shot count per job
    assert r[0].metadata['num_randomizations'] == 1 and r[1].metadata['num_randomizations'] == 4
    b1 = r[0].data.fin.get_bitstrings()
    assert b1 == ['01'] * 64, 'one randomisation is read correctly'
    b4 = r[1].data.fin.get_bitstrings()
    per = [b4[64 * i:64 * (i + 1)] for i in range(4)]
    assert per[0] == ['01'] * 64 and all(x == ['00'] * 64 for x in per[1:]), (
        'the local-mode randomisation defect has changed: %s' % [sorted(set(x)) for x in per])
    # the cause (first-contact review, finding 11): only circuits without a two-qubit gate are hit.  known_a has one
    # CZ and a deterministic outcome (mid=1 fin=11 rec=0): it reads right in every randomisation
    known = qasm3.loads(open(os.path.join(ISA, 'stage0', 's0_known_a__A.qasm')).read())
    assert sum(1 for ins in known.data if ins.operation.name == 'cz') == 1
    rk = on.run([(known, None, 256)]).result()[0]
    assert rk.metadata['num_randomizations'] == 4
    for reg, want in (('fin', '11'), ('mid', '1'), ('rec', '0')):
        got = getattr(rk.data, reg).get_bitstrings()
        assert got == [want] * 256, (reg, [sorted(set(got[64 * i:64 * (i + 1)])) for i in range(4)])
    assert 'qiskit-aer 0.18.2' in R.LOCAL_FALLBACK_NOTE and 'no two-qubit gate' in R.LOCAL_FALLBACK_NOTE
    assert 'not code the service runs' in R.LOCAL_FALLBACK_NOTE and R.LOCAL_FALLBACK_MAX_SHOTS == 64
    wd, local = rehearsal_folder('defect')
    msg = refusal(lambda: R.submit_stage(0, wd, kind='fallback', local=dict(local, shots=65)))
    assert msg and 'limited to 64 shots per layout' in msg, msg
    assert not R._job(R.load_session(wd), 0)


TESTS = [test_fallback_cannot_build, test_fallback_full_stages, test_fallback_refused_without_randomisation,
         test_local_randomisation_defect]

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
    print('test_fallback_stages: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
