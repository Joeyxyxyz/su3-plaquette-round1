"""test_round2.py -- what round 2 adds to the package before its Stage 0 path is built (DESIGN_FINAL, stage RUN-1).

Plain asserts; no pytest.  Offline: every socket connect, send and name lookup is blocked, HOME points at a temporary
folder, and every file is written into temporary folders that are removed at the end.  Run alone with
    "<the pinned Python>" -I -B tests/test_round2.py
or through tests/run_all.py.  Device test only: nothing here bears on anything but the package's own records.

  test_constants ............... the round 2 file names, DRAFTED 2026-12-13, the fixed start of the job list, the six
                                 candidate labels (the same in the runner, su3isa, su3devicecheck and the independent
                                 check, which holds its own copy), the labels the stage flows use (A and B until the
                                 Stage 0 path is built), and the exact wording of the new parameter-block lines
  test_verify_round1_record .... verify.sh round1-record, frozen and studies (R1, BC1, BC2, R18) pass on a clone of the
                                 package and each fails on the change it guards against (one byte under round1_record/,
                                 committed or not, an untracked file there; one byte of su3manifest.py; a file under
                                 predictions/; one byte of a stored study or of su3passrates.py); a new file beside the
                                 stored studies is allowed
  test_ranking_six_candidates .. choose_lines on stored snapshots: six candidates labelled A to F in rank order (not a
                                 sort of qubit numbers), the full ranking row of each; on a constructed backend with
                                 fewer than six admissible disjoint lines, a candidate put last, or a missing number:
                                 refused, nothing chosen, and the message says so
  test_export_pins_six_lines ... the parameter document of a six-line export pins 191 files per line, 1,146 in all, the
                                 six lines in order and the round2 block; an export of two lines, of lines that share a
                                 qubit, or of a seventh label cannot be pinned, and export_all takes nothing but six
  test_stored_draft ............ the package's own pre-registration is a well-formed DRAFT of round 2 whose quoted
                                 parameter file and block are what the code writes now (no export named)
"""
import contextlib
import datetime
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile

if __name__ == '__main__' and not (sys.flags.isolated and sys.flags.dont_write_bytecode):
    os.execv(sys.executable, [sys.executable, '-I', '-B', os.path.abspath(__file__)] + sys.argv[1:])


def _no_network(*a, **k):
    raise OSError('network access is blocked in test_round2.py')


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network

TMP = tempfile.mkdtemp(prefix='su3-round2-')
os.environ['HOME'] = os.path.join(TMP, 'home')
os.makedirs(os.environ['HOME'])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import run_su3 as R  # noqa: E402
import su3devicecheck as DC  # noqa: E402
import su3isa as I  # noqa: E402
R._STATE['main'] = R.__file__
_spec = importlib.util.spec_from_file_location('export_independent', os.path.join(ROOT, 'checks', 'export_independent.py'))
EI = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EI)

ROUND1_COMMIT = '230020186ce0246d20d3e48d81fe5276757d3c25'


def refusal(fn):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            fn()
    except SystemExit as e:
        return str(e.code)
    return None


# ------------------------------------------------------------------------------------------------
def test_constants():
    assert R.PREREG_NAME == 'PREREGISTRATION_su3_round2.md' and R.PARAMS_NAME == 'parameters_su3_round2.json'
    assert R.DRAFTED == datetime.date(2026, 12, 13)
    assert R.JOB_LIST_START == '2026-12-13T00:00:00Z'
    assert R.job_list_start() == datetime.datetime(2026, 12, 13, tzinfo=datetime.timezone.utc)
    # round 1's job lies before the fixed start
    assert R._parse_utc('2026-12-12T15:47:31Z') < R.job_list_start()
    assert R.ROUND == 2 and R.N_CANDIDATES == 6 and R.STAGE0_MIN_PASSING == 2
    # attack round 1, A6 (rule/F2): one constant for the minimum of two, the rule's own; the parameter block's line and
    # the parameter file's round2 block are built from it
    import su3analysis as AN
    src = open(os.path.join(ROOT, 'code', 'run_su3.py')).read()
    assert R.STAGE0_MIN_PASSING is AN.CANDIDATES_USED and 'STAGE0_MIN_PASSING = A.CANDIDATES_USED\n' in src
    assert 'Stage 0 passes when at least this many candidates pass the check: %d' % AN.CANDIDATES_USED in \
        R.ROUND2_BLOCK_RULES
    assert R.CANDIDATES == ('A', 'B', 'C', 'D', 'E', 'F') == I.LAYOUT_LABELS == DC.CANDIDATE_LABELS == EI.LAYOUTS
    assert I.N_CANDIDATES == 6 and EI.N_LINES == 6
    # the switch of RUN-1 is gone (RUN-2a): no fixed list of labels for the stage flows; Stage 0 is sent on all six
    # candidates, Stages 1 and 2 on the recorded selection (R.stage_labels); su3devicecheck's default pair stays A, B
    assert not hasattr(R, 'LAYOUTS') and DC.LAYOUT_LABELS == ('A', 'B')
    assert R.stage_labels(0, {'lines': {lab: [3 * i, 3 * i + 1, 3 * i + 2] for i, lab in enumerate('ABCDEF')}}) == \
        list('ABCDEF')
    sel = {'validation': {'selected_lines': ['B', 'D'], 'consequences': {'selected_lines': ['B', 'D']}}}
    assert R.stage_labels(1, sel) == ['B', 'D']
    assert R.CONSEQUENCES == ('stage1_variant', 'stage2_looked_arms', 'gate_randomisation', 'selected_lines')
    assert R.ROUND1_JOB == 'dcemp4torb1c738u539g'
    # the new lines of the parameter block, word for word (DESIGN_FINAL Part 3; the documents use them unchanged)
    assert R.ROUND2_BLOCK_LINES == (
        'round: 2',
        'round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; Stages 1 and 2 not sent',
        'candidate lines checked at Stage 0: 6',
        "check of a line: round 1's Stage 0 rule on that line alone (a tie is not a most frequent outcome)",
        'Stage 0 passes when at least this many candidates pass the check: 2',
        'lines of Stages 1 and 2: the first two candidates in the order above that pass the check',
        "the account's job list is read from: 2026-12-13T00:00:00Z")
    blk = R.parameter_block_lines(R.build_params_doc(None))
    assert blk[:4] == [R.BLOCK_BEGIN, 'round: 2', R.ROUND2_BLOCK_LINES[1], 'backend: none (draft)']
    assert blk[4:11] == ['line %s (x, y, z): none (draft)' % lab for lab in 'ABCDEF'] + ['lines chosen by: none (draft)']
    assert tuple(blk[11:16]) == R.ROUND2_BLOCK_LINES[2:] and blk[16] == 'tau1: 0.050'
    for keep in ('shots per line, Stage 0: 1000', 'Stage 0 sent at most this many days after the adoption date: 14',
                 'a later stage sent at most this many days after the stage before it was fetched: 7'):
        assert keep in blk, keep
    rb = R.build_params_doc(None)['round2']
    assert rb == R.round2_block() and rb['round'] == 2 and rb['n_candidates'] == 6
    assert rb['candidate_labels'] == list('ABCDEF') and rb['stage0_min_passing'] == 2
    assert rb['job_list_start'] == '2026-12-13T00:00:00Z' and rb['round1']['job'] == 'dcemp4torb1c738u539g'
    assert 'layouts_per_stage' in rb['params_superseded_for_stage0'] and 'round 1' in rb['params_superseded_for_stage0']
    print('  constants, the lines of the stage flows (stage_labels), the block lines')


# ------------------------------------------------------------------------------------------------
def _git(folder, *args, check=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
    return subprocess.run(['git', '-C', folder, '-c', 'user.name=round2-test', '-c',
                           'user.email=round2-test@example.invalid', '-c', 'commit.gpgsign=false', '-c',
                           'core.hooksPath=/dev/null', *args], capture_output=True, text=True, check=check, env=env)


def _verify(pkg, *steps, caller_env=None):
    """verify.sh of pkg with the named steps; caller_env: further variables of the caller's environment (X1 of check
    round 2: the script itself removes every GIT_* variable before its first git call, these two included)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(SU3_PY=sys.executable, TMPDIR=TMP, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
    env.update(caller_env or {})
    r = subprocess.run(['bash', os.path.join(pkg, 'verify.sh')] + list(steps), cwd=pkg, capture_output=True,
                       text=True, env=env, timeout=600)
    return r.returncode, r.stdout + r.stderr


@contextlib.contextmanager
def _changed(pkg, rel, data=None, append=None, remove=False):
    p = os.path.join(pkg, rel)
    old = open(p, 'rb').read() if os.path.exists(p) else None
    try:
        if remove:
            os.remove(p)
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(data if data is not None else (old or b'') + append)
        yield
    finally:
        if old is None:
            if os.path.exists(p):
                os.remove(p)
        else:
            open(p, 'wb').write(old)


def test_verify_round1_record():
    """R1, BC1, BC2: the three git steps of verify.sh, on a clone of the package (its committed history), with this
    package's verify.sh."""
    if _git(ROOT, 'rev-parse', '--verify', '--quiet', ROUND1_COMMIT + '^{commit}', check=False).returncode:
        raise AssertionError('the package\'s git history does not hold round 1\'s commit')
    pkg = os.path.join(TMP, 'clone')
    _git(TMP, 'clone', '-q', '--no-hardlinks', ROOT, pkg)     # copies: TMP may be on another drive than ROOT

    def this_verify():                     # this package's verify.sh (the clone holds the committed one)
        shutil.copy2(os.path.join(ROOT, 'verify.sh'), os.path.join(pkg, 'verify.sh'))
    this_verify()
    steps = ('round1-record', 'frozen', 'studies')
    rc, out = _verify(pkg, *steps)
    assert rc == 0 and 'OK (only the steps: round1-record frozen studies)' in out, out
    for old in ('hardware_run', 'isa/ibm_marrakesh', 'preregistration/PREREGISTRATION_su3_round1.md',
                'preregistration/parameters_su3_round1.json', 'preregistration/parameter_block.txt'):
        assert '%s (2300201) = round1_record/%s (HEAD)' % (old, old) in out, (old, out)
    rec = 'round1_record/hardware_run/stage0/counts.json'
    cases = [
        ('round1-record', dict(rel=rec, append=b' '), False, 'round1_record/ DIFFERS from HEAD'),
        ('round1-record', dict(rel=rec, append=b' '), True, 'DIFFERS from round1_record/hardware_run (HEAD)'),
        ('round1-record', dict(rel='round1_record/preregistration/parameter_block.txt', remove=True), True,
         'preregistration/parameter_block.txt (2300201)'),
        ('round1-record', dict(rel='round1_record/hardware_run/notes.txt', data=b'x\n'), False,
         'untracked files under round1_record/'),
        ('round1-record', dict(rel='round1_record/hardware_run/session.json', data=b'{}\n'), False,
         'untracked files under round1_record/'),          # an ignored file counts too
        ('frozen', dict(rel='code/su3manifest.py', append=b'# x\n'), False, 'DIFFER from 2300201'),
        ('frozen', dict(rel='code/su3quantities.py', append=b'\n'), True, 'DIFFER from 2300201'),
        ('frozen', dict(rel='predictions/predictions_stage1.json', append=b' '), False, 'DIFFER from 2300201'),
        ('frozen', dict(rel='predictions/extra.json', data=b'{}\n'), False, 'untracked files under predictions/'),
        ('studies', dict(rel='rehearsal/passrates/tables.txt', append=b' '), False, 'DIFFER from 2300201'),
        ('studies', dict(rel='rehearsal/summary_faithful.json', remove=True), True, 'DIFFER from 2300201'),
        ('studies', dict(rel='code/su3passrates.py', append=b'# x\n'), False, 'DIFFER from 2300201'),
        ('studies', dict(rel='code/su3rehearse.py', append=b'# x\n'), True, 'DIFFER from 2300201'),
    ]
    for step, change, commit, want in cases:
        head = _git(pkg, 'rev-parse', 'HEAD').stdout.strip()
        with _changed(pkg, **change):
            if commit:
                _git(pkg, 'add', '-A')
                _git(pkg, 'commit', '-q', '-m', 'case')
            rc, out = _verify(pkg, *steps)
            _git(pkg, 'reset', '-q', '--hard', head)
        this_verify()
        assert rc != 0 and ('FAILED: ' in out) and want in out, (step, change, commit, out[-1500:])
        assert out.count(': FAILED (') == 1, (step, change, out[-1500:])          # that step alone
        assert {'round1-record': "=== round 1's record unchanged in round1_record/ (against commit 2300201): FAILED",
                'frozen': '=== predictions/ and the five frozen code files byte-identical to commit 2300201: FAILED',
                'studies': "=== round 1's stored studies byte-identical to commit 2300201: FAILED"}[step] in out, out
    # a new stored study of round 2 beside round 1's, committed: allowed
    with _changed(pkg, 'rehearsal/round2_study/summary.json', data=b'{}\n'):
        _git(pkg, 'add', '-A')
        _git(pkg, 'commit', '-q', '-m', 'a new study')
        rc, out = _verify(pkg, 'studies', 'frozen', 'round1-record')
    assert rc == 0, out
    this_verify()
    # without round 1's commit in the history the steps cannot pass
    bare = os.path.join(TMP, 'no_history')
    shutil.copytree(pkg, bare, ignore=shutil.ignore_patterns('.git'))
    _git(bare, 'init', '-q')
    _git(bare, 'add', '-A')
    _git(bare, 'commit', '-q', '-m', 'no history')
    rc, out = _verify(bare, *steps)
    assert rc != 0 and 'does not hold round 1\'s commit' in out, out[-800:]
    print('  verify.sh round1-record, frozen, studies: pass on the clone, %d planted changes caught' % len(cases))


def _worktree_clone(name):
    """A clone of the package as it stands in the worktree now (every tracked or new file that git does not ignore,
    copied over a local clone and committed there), with this package's verify.sh."""
    pkg = os.path.join(TMP, name)
    _git(TMP, 'clone', '-q', '--no-hardlinks', ROOT, pkg)     # copies: TMP may be on another drive than ROOT
    for rel in _git(ROOT, 'ls-files', '-z', '-d').stdout.split('\0'):
        if rel and os.path.exists(os.path.join(pkg, rel)):
            os.remove(os.path.join(pkg, rel))
    for rel in _git(ROOT, 'ls-files', '-z', '-co', '--exclude-standard').stdout.split('\0'):
        src = os.path.join(ROOT, rel)
        if rel and os.path.isfile(src):
            os.makedirs(os.path.dirname(os.path.join(pkg, rel)) or pkg, exist_ok=True)
            shutil.copy2(src, os.path.join(pkg, rel))
    _git(pkg, 'add', '-A')
    _git(pkg, 'commit', '-q', '--allow-empty', '-m', 'the worktree as it stands (test copy)')
    return pkg


def _crlf(pkg, rel):
    p = os.path.join(pkg, rel)
    data = open(p, 'rb').read()
    assert b'\r' not in data
    open(p, 'wb').write(data.replace(b'\n', b'\r\n'))


def test_attack1_b4_b6_verify_compares_bytes_and_pins():
    """Judgement B4 of attack round 1 (verify/F3): the steps round1-record, frozen and studies compare bytes themselves
    (the worktree file against git's blob at 2300201) and fail when a .gitattributes file, .git/info/attributes, or a
    skip-worktree or assume-unchanged flag could hide a change; the attacker's plants that git did not see now fail.
    Judgement B6 (verify/F5): the step pins compares code_sha256, predictions_sha256 and launcher_sha256 of the
    parameter file with the files; checks/export_independent.py and checks/predictions_independent.py are pinned
    evidence; a file beside the stored files of rehearsal/checkstudy/ or rehearsal/faultpath/ fails the evidence step.
    Check round 2: X1 (b/B4-1): verify.sh's git calls do not honour a replace ref (a replaced blob, a replaced commit
    2300201: the changed bytes are seen), a replace ref that exists fails the three steps by itself, and no GIT_*
    variable of the caller reaches them.  X2 (b/B4-2): a __pycache__ folder or a *.pyc file under code/, checks/ or
    tests/ stops the script before its first step.  X6 (b/T-1): an index flag alone, no byte changed, fails the step."""
    pkg = _worktree_clone('b4b6')
    steps = ('evidence', 'pins', 'round1-record', 'frozen', 'studies')
    rc, out = _verify(pkg, *steps)
    assert rc == 0 and 'OK (only the steps: %s)' % ' '.join(steps) in out, out[-3000:]
    assert out.count('files compared byte for byte with commit 2300201') == 4, out     # frozen compares twice
    for k in ('code_sha256', 'predictions_sha256'):
        assert '%s: ' % k in out and ' 0 differ' in out, out
    assert 'launcher_sha256: su3.sh same as pinned' in out, out
    rec = 'round1_record/hardware_run/stage0/result.txt'
    attrs = os.path.join(pkg, '.gitattributes')
    info = os.path.join(pkg, '.git', 'info', 'attributes')

    def case(step, plant, want):
        head = _git(pkg, 'rev-parse', 'HEAD').stdout.strip()
        try:
            plant()
            rc, out = _verify(pkg, step)
        finally:
            # the replace refs first: this file's own git calls honour them, and a reset would write the replacement
            for ref in _git(pkg, 'for-each-ref', '--format=%(refname)', 'refs/replace').stdout.split():
                _git(pkg, 'update-ref', '-d', ref)
            for f in _git(pkg, 'ls-files', '-v').stdout.splitlines():
                if f[:1] == 'S' or f[:1].islower():
                    _git(pkg, 'update-index', '--no-skip-worktree', f[2:])
                    _git(pkg, 'update-index', '--no-assume-unchanged', f[2:])
            for f in (attrs, info):
                if os.path.exists(f):
                    os.remove(f)
            _git(pkg, 'reset', '-q', '--hard', head)
            _git(pkg, 'clean', '-q', '-fdx', '--', 'round1_record', 'predictions', 'rehearsal', 'code', 'checks',
                 'tests')
        assert rc != 0 and all(w in out for w in want), (step, want, out[-2500:])
        return out

    def flag(rel, kind):
        def f():
            _git(pkg, 'update-index', kind, rel)
            open(os.path.join(pkg, rel), 'ab').write(b' ')
        return f

    def with_attrs(path, line, rel):
        def f():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w').write(line + '\n')
            _crlf(pkg, rel)
        return f
    hide = 'could hide a change from git'
    # B4: the attacker's four plants that git did not see, and the same kind in the two other steps
    case('round1-record', with_attrs(attrs, 'round1_record/** text eol=lf', rec),
         [hide, '%s: its bytes DIFFER from hardware_run/stage0/result.txt at 2300201' % rec])
    case('round1-record', with_attrs(info, 'round1_record/** text eol=lf', rec),
         [hide, '%s: its bytes DIFFER' % rec])
    case('round1-record', flag('round1_record/hardware_run/stage0/counts.json', '--skip-worktree'),
         ["skip-worktree or assume-unchanged flag", 'round1_record/hardware_run/stage0/counts.json: its bytes DIFFER'])
    case('round1-record', flag('round1_record/hardware_run/stage0/counts.json', '--assume-unchanged'),
         ["skip-worktree or assume-unchanged flag", 'round1_record/hardware_run/stage0/counts.json: its bytes DIFFER'])
    case('frozen', with_attrs(attrs, 'predictions/** text eol=lf', 'predictions/predictions_stage0.json'),
         [hide, 'predictions/predictions_stage0.json: its bytes DIFFER'])
    case('studies', with_attrs(attrs, 'rehearsal/** text eol=lf', 'rehearsal/summary_faithful.txt'),
         [hide, 'rehearsal/summary_faithful.txt: its bytes DIFFER'])
    case('frozen', flag('code/su3manifest.py', '--skip-worktree'), ['code/su3manifest.py: its bytes DIFFER'])
    # an attributes file alone, nothing changed, fails too (it could hide a later change)
    case('studies', lambda: open(attrs, 'w').write('*.json text\n'), [hide])
    case('round1-record', lambda: open(os.path.join(pkg, 'round1_record', 'extra.txt'), 'w').write('x\n'),
         ['round1_record/extra.txt'])
    # B6: the pinned code, predictions and launcher
    case('pins', lambda: open(os.path.join(pkg, 'code', 'su3checkstudy.py'), 'ab').write(b'# x\n'),
         ['code/su3checkstudy.py: DIFFERS from the sha256 the parameter file pins'])
    case('pins', lambda: open(os.path.join(pkg, 'code', 'extra_module.py'), 'w').write('x = 1\n'),
         ['code/extra_module.py: NOT PINNED by the parameter file'])
    case('pins', lambda: open(os.path.join(pkg, 'su3.sh'), 'ab').write(b'# x\n'),
         ['su3.sh: DIFFERS from the launcher_sha256'])
    case('pins', lambda: open(os.path.join(pkg, 'predictions', 'predictions_stage2.json'), 'ab').write(b' '),
         ['predictions/predictions_stage2.json: DIFFERS'])
    # B6: the two checkers are evidence; nothing beside the two stored studies' files
    for rel in ('checks/export_independent.py', 'checks/predictions_independent.py'):
        case('evidence', lambda rel=rel: open(os.path.join(pkg, rel), 'ab').write(b'# x\n'),
             ['%s: DIFFERS from the sha256 the parameter file pins' % rel])
    for rel in ('rehearsal/checkstudy/old_study.txt', 'rehearsal/faultpath/notes.txt'):
        case('evidence', lambda rel=rel: open(os.path.join(pkg, rel), 'w').write('x\n'),
             ['%s: a file the study does not write' % rel])
    # X6 of check round 2 (b/T-1): a flag alone, with no byte changed, fails the step (it could hide a later change)
    counts = 'round1_record/hardware_run/stage0/counts.json'
    for step, rel, kind in (('round1-record', counts, '--skip-worktree'), ('round1-record', counts, '--assume-unchanged'),
                            ('frozen', 'code/su3manifest.py', '--skip-worktree'),
                            ('studies', 'rehearsal/passrates/tables.txt', '--assume-unchanged')):
        out = case(step, lambda rel=rel, kind=kind: _git(pkg, 'update-index', kind, rel),
                   ['%s: carries git\'s skip-worktree or assume-unchanged flag, which hides a change from git' % rel,
                    '1 problem(s)'])
        assert 'DIFFER' not in out and 'MISSING' not in out, out[-1500:]
    # X1 of check round 2 (b/B4-1): replace refs.  (a) the blob of a record file replaced by a changed blob, the same
    # change in the worktree: git with replace refs honoured shows no change; verify.sh sees the changed bytes
    replaced = 'a replace ref (git would show another object under that name); it could hide a change from git'

    def replaced_blob(rel, change=True):
        def f():
            old = _git(pkg, 'rev-parse', 'HEAD:' + rel).stdout.strip()
            if change:
                open(os.path.join(pkg, rel), 'ab').write(b' ')
                new = _git(pkg, 'hash-object', '-w', rel).stdout.strip()
            else:                                   # another blob that git already holds; the worktree is untouched
                new = _git(pkg, 'rev-parse', 'HEAD:su3.sh').stdout.strip()
            _git(pkg, 'replace', old, new)
            if change:                              # what the plant hides from a git that honours the replace ref
                assert _git(pkg, 'diff', '--quiet', 'HEAD', '--', rel, check=False).returncode == 0
        return f

    def replaced_commit(rel, old_rel):
        """rel changed and committed, and commit 2300201 replaced by a doctored commit whose tree holds the changed
        file at old_rel: with replace refs honoured, 2300201 and HEAD agree again."""
        def f():
            open(os.path.join(pkg, rel), 'ab').write(b' ')
            _git(pkg, 'commit', '-q', '-a', '-m', 'the plant: %s changed' % rel)
            blob = _git(pkg, 'rev-parse', 'HEAD:' + rel).stdout.strip()
            index = os.path.join(TMP, 'doctored.index')
            if os.path.exists(index):
                os.remove(index)
            env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_INDEX_FILE=index)
            for args in (['read-tree', ROUND1_COMMIT], ['update-index', '--cacheinfo', '100644,%s,%s' % (blob, old_rel)]):
                subprocess.run(['git', '-C', pkg] + args, capture_output=True, text=True, check=True, env=env)
            tree = subprocess.run(['git', '-C', pkg, 'write-tree'], capture_output=True, text=True, check=True,
                                  env=env).stdout.strip()
            fake = _git(pkg, 'commit-tree', tree, '-m', 'doctored round 1').stdout.strip()
            _git(pkg, 'replace', ROUND1_COMMIT, fake)
            assert _git(pkg, 'rev-parse', ROUND1_COMMIT + ':' + old_rel).stdout.strip() == blob     # what git now shows
        return f
    out = case('round1-record', replaced_blob(counts),
               ['refs/replace/', replaced, 'round1_record/ DIFFERS from HEAD',
                '%s: its bytes DIFFER from hardware_run/stage0/counts.json at 2300201' % counts])
    assert '2 problem(s)' in out and '(it is not part of the package; git replace -d ' in out, out[-1500:]
    out = case('round1-record', replaced_commit(counts, 'hardware_run/stage0/counts.json'),
               ['refs/replace/' + ROUND1_COMMIT, replaced, 'DIFFERS from round1_record/hardware_run (HEAD)',
                'git replace -d %s removes it' % ROUND1_COMMIT,
                '%s: its bytes DIFFER from hardware_run/stage0/counts.json at 2300201' % counts])
    case('frozen', replaced_commit('code/su3manifest.py', 'code/su3manifest.py'),
         [replaced, 'DIFFER from 2300201', 'code/su3manifest.py: its bytes DIFFER from code/su3manifest.py at 2300201'])
    case('studies', replaced_commit('rehearsal/passrates/tables.txt', 'rehearsal/passrates/tables.txt'),
         [replaced, 'DIFFER from 2300201', 'rehearsal/passrates/tables.txt: its bytes DIFFER'])
    case('frozen', replaced_blob('predictions/predictions_stage1.json'),
         [replaced, 'DIFFER from 2300201', 'predictions/predictions_stage1.json: its bytes DIFFER'])
    # (b) a replace ref alone, no byte changed, fails each of the three steps (it could hide a later change)
    for step in ('round1-record', 'frozen', 'studies'):
        out = case(step, replaced_blob(counts, change=False), ['refs/replace/', replaced])
        assert 'DIFFER' not in out and 'MISSING' not in out, (step, out[-1500:])
    # (c) no GIT_* variable of the caller reaches the script's git calls: another repository, index and work tree
    # named in the environment change nothing on the untouched clone
    other = os.path.join(TMP, 'other.git')
    _git(TMP, 'init', '-q', '--bare', other)
    rc, out = _verify(pkg, 'round1-record', 'frozen', 'studies', caller_env=dict(
        GIT_DIR=other, GIT_INDEX_FILE=os.path.join(TMP, 'no_such_index'), GIT_WORK_TREE=os.path.join(TMP, 'no_such_tree'),
        GIT_OBJECT_DIRECTORY=os.path.join(other, 'objects'), GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='core.bare',
        GIT_CONFIG_VALUE_0='true'))
    assert rc == 0 and 'OK (only the steps: round1-record frozen studies)' in out, out[-2500:]
    # X2 of check round 2 (b/B4-2): byte code beside the source stops the script before its first step.  The first
    # plant is real: su3isa compiled from a changed source into code/__pycache__/, which Python imports under -I -B
    not_run = 'remove it; byte code there could run instead of the committed source. No step was run'

    def doctored_bytecode():
        import py_compile
        src = os.path.join(pkg, 'code', 'su3isa.py')
        mod = os.path.join(TMP, 'su3isa_changed.py')
        text = open(src).read()
        assert text.count('\nREADOUT_LIMIT = 0.05') == 1
        open(mod, 'w').write(text.replace('\nREADOUT_LIMIT = 0.05', '\nREADOUT_LIMIT = 0.5'))
        cfile = importlib.util.cache_from_source(src)
        os.makedirs(os.path.dirname(cfile))
        py_compile.compile(mod, cfile=cfile, dfile=src, doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
        r = subprocess.run([sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, "code"); import su3isa; '
                            'print(su3isa.READOUT_LIMIT)'], cwd=pkg, capture_output=True, text=True)
        # the source says 0.05: the byte code is what runs
        assert r.stdout.strip() == '0.5', (r.stdout, r.stderr[-400:])
    for plant, shown in ((doctored_bytecode, 'code/__pycache__'),
                         (lambda: os.makedirs(os.path.join(pkg, 'checks', '__pycache__')), 'checks/__pycache__'),
                         (lambda: open(os.path.join(pkg, 'tests', 'test_isa.pyc'), 'wb').write(b'x'), 'tests/test_isa.pyc')):
        # (named steps only: without the check, a run with no step named would start tests/run_all.py from here)
        out = case('pins', plant, ['FAILED: a __pycache__ folder or a *.pyc file lies under code/, checks/ or tests/ '
                                   '(%s): ' % shown, not_run])
        assert out.startswith('FAILED: ') and '===' not in out and 'OK' not in out and len(out.splitlines()) == 1, out
        head = _git(pkg, 'rev-parse', 'HEAD').stdout.strip()
        try:
            plant()
            rc, out = _verify(pkg, 'evidence', 'pins', 'round1-record', 'frozen', 'studies')
        finally:
            _git(pkg, 'reset', '-q', '--hard', head)
            _git(pkg, 'clean', '-q', '-fdx', '--', 'code', 'checks', 'tests')
        assert rc == 2 and '===' not in out and len(out.splitlines()) == 1 and not_run in out, (shown, rc, out[-1500:])
    # a folder there that cannot be read: it cannot be said that no byte code lies in it, and no step runs either
    locked = os.path.join(pkg, 'tests', 'locked')
    os.makedirs(locked)
    os.chmod(locked, 0)
    try:
        # (not where the plant cannot be made: root reads every folder, and some file systems keep no modes)
        made = not os.access(locked, os.R_OK)
        rc, out = _verify(pkg, 'evidence', 'pins')
    finally:
        os.chmod(locked, 0o700)
        os.rmdir(locked)
    if made:
        assert rc == 2 and out.startswith('FAILED: code/, checks/ and tests/ could not be searched for byte code (') \
            and 'no step was run' in out and '===' not in out, (rc, out[-1500:])
    else:
        assert rc == 0, out[-1500:]
        print('  (the plant of a folder that cannot be read could not be made here: not tested)')
    rc, out = _verify(pkg, *steps)
    assert rc == 0, out[-2000:]
    print('  B4: byte comparisons catch what git attributes and index flags hid; B6: pins, checkers, study folders; '
          'X1: replace refs and the caller\'s GIT_* variables; X2: byte code stops the script; X6: a flag alone')


# ------------------------------------------------------------------------------------------------
def _path_backend(n=18, readout=None, cz=None, name='path18'):
    """A constructed BackendV2: qubits 0 - 1 - ... - n-1 on a path, every cz error 0.001 and readout error 0.01 unless
    readout {q: error} or cz {(a, b): error} say otherwise (None: missing)."""
    from qiskit.circuit.library import CZGate, Measure
    from qiskit.providers import BackendV2, Options
    from qiskit.transpiler import Target, InstructionProperties
    readout, cz = readout or {}, cz or {}
    t = Target(num_qubits=n, dt=4e-9)
    t.add_instruction(CZGate(), {(a, a + 1): InstructionProperties(error=cz.get((a, a + 1), 0.001), duration=6.8e-8)
                                 for a in range(n - 1)})
    t.add_instruction(Measure(), {(q,): InstructionProperties(error=readout.get(q, 0.01), duration=2.584e-6)
                                  for q in range(n)})

    class _B(BackendV2):
        def __init__(self):
            super().__init__(name=name)

        @property
        def target(self):
            return t

        @property
        def max_circuits(self):
            return None

        @classmethod
        def _default_options(cls):
            return Options()

        def run(self, *a, **k):
            raise RuntimeError('offline test backend')
    return _B()


def test_ranking_six_candidates():
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh, FakeKingston, FakeAachen
    want = {'fake_marrakesh': [1, 2, 4, 5, 7, 14], 'fake_kingston': [1, 2, 3, 4, 7, 10],
            'fake_aachen': [1, 4, 5, 9, 10, 12]}
    for cls in (FakeMarrakesh, FakeKingston, FakeAachen):
        be = cls()
        with contextlib.redirect_stdout(io.StringIO()):
            lines, chosen, summary = R.choose_lines(be)
        assert chosen == R.CHOSEN_RANKING and list(lines) == list('ABCDEF')
        rows = summary['candidates']
        assert [r['rank'] for r in rows] == want[be.name], (be.name, [r['rank'] for r in rows])
        assert [r['label'] for r in rows] == list('ABCDEF') and [lines[r['label']] for r in rows] == [r['line'] for r in rows]
        assert [lines['A'], lines['B']] == summary['ranked_lines']            # round 1's two lines are A and B
        assert R.candidate_lines_problem(lines) is None
        for r in rows:
            assert set(r) == set(R._RANK_ROW_KEYS) | {'label'} and r['excluded'] is False and r['reasons'] == []
    # the labels follow the rank, never a sort of the qubit numbers: on FakeMarrakesh C (rank 4) is [34, 35, 19] and
    # F (rank 14) is [0, 1, 2]
    with contextlib.redirect_stdout(io.StringIO()):
        lines, _c, _s = R.choose_lines(FakeMarrakesh())
    assert lines['C'] == [34, 35, 19] and lines['F'] == [0, 1, 2]
    # a path of 18 qubits holds exactly six disjoint lines
    with contextlib.redirect_stdout(io.StringIO()):
        lines, _c, s = R.choose_lines(_path_backend())
    assert sorted(q for ln in lines.values() for q in ln) == list(range(18)), lines
    # fewer than six admissible disjoint lines: a bad readout on qubit 13 leaves five
    msg = refusal(lambda: R.choose_lines(_path_backend(readout={13: 0.06})))
    assert msg and 'holds 5 pairwise disjoint line(s) within its own limits' in msg and 'needs 6 candidate lines' in msg \
        and 'nothing was chosen and nothing is exported' in msg, msg
    # the sixth candidate is a line the ranking puts last (readout 0.06 on qubit 17; a missing coupler number)
    msg = refusal(lambda: R.choose_lines(_path_backend(readout={17: 0.06})))
    assert msg and 'holds 5 pairwise disjoint line(s)' in msg and 'put last: F' in msg and 'readout error >= 0.05' in msg, msg
    msg = refusal(lambda: R.choose_lines(_path_backend(cz={(16, 17): None})))
    assert msg and 'put last: F' in msg and 'missing calibration number' in msg, msg
    msg = refusal(lambda: R.choose_lines(_path_backend(n=15)))
    assert msg and 'holds 5 pairwise disjoint line(s)' in msg, msg
    # lines by hand: six (a deviation unless the ranking's own, in its order); any other number refused
    be = _path_backend()
    with contextlib.redirect_stdout(io.StringIO()):
        lines, chosen, s = R.choose_lines(be)
    order = [lines[lab] for lab in 'ABCDEF']
    with contextlib.redirect_stdout(io.StringIO()):
        assert R.choose_lines(be, order)[1] == R.CHOSEN_RANKING
        got, chosen, _s = R.choose_lines(be, order[::-1])
    assert chosen == R.CHOSEN_HAND and got['A'] == order[-1]
    for hand in (order[:2], order[:5], order + [[0, 1, 2]]):
        msg = refusal(lambda: R.choose_lines(be, hand))
        assert msg and 'must be exactly 6 lines' in msg, msg
    print('  six candidates on three snapshots; refusals on constructed backends; lines by hand')


def test_attack1_b1_b3_hand_lines_and_numbers_not_finite():
    """Judgement B1 of attack round 1 (verify/F1): six lines given by hand that include a line the ranking puts last
    are refused exactly as the ranking refuses them, also when they are the ranking's six in its order, in any
    orientation; "chosen by ranking" only when the ranking itself is accepted.  Judgement B3 (verify/F2): a
    calibration number that is not finite (NaN, an infinity) counts as missing."""
    import math
    import su3isa as I
    nan, inf = float('nan'), float('inf')
    # B3: NaN or infinity is a missing number: the line goes last, and the ranking refuses six candidates
    for kw in (dict(readout={13: nan}), dict(readout={13: inf}), dict(cz={(12, 13): nan}), dict(cz={(12, 13): inf})):
        be = _path_backend(**kw)
        rk = I.rank_lines(be, 6)
        bad = [r for r in rk['table'] if 13 in r['line'] and (('readout' in kw) or 12 in r['line'])]
        assert bad and all(r['excluded'] and 'missing calibration number' in r['reasons'] and r['score'] == math.inf
                           for r in bad), (kw, bad)
        assert all(r['score'] == r['score'] for r in rk['table']), kw          # no NaN score anywhere
        msg = refusal(lambda: R.choose_lines(be))
        assert msg and 'holds 5 pairwise disjoint line(s) within its own limits' in msg, (kw, msg)
    assert I.readout_error(_path_backend(readout={3: nan}), 3) is None
    assert I.coupler_error(_path_backend(cz={(3, 4): nan}), 3, 4) is None
    assert I.readout_error(_path_backend(), 3) == 0.01 and I.coupler_error(_path_backend(), 3, 4) == 0.001
    # B1: the ranking's six with F put last (readout 0.06 on 17; a missing coupler number; NaN) typed by hand
    for kw, why in ((dict(readout={17: 0.06}), 'readout error >= 0.05'),
                    (dict(cz={(16, 17): None}), 'missing calibration number'),
                    (dict(readout={17: nan}), 'missing calibration number')):
        be = _path_backend(**kw)
        six = [list(r['line']) for r in I.rank_lines(be, 6)['candidates']]
        assert len(six) == 6 and six[5] == [17, 16, 15], six
        assert refusal(lambda: R.choose_lines(be))                              # the ranking refuses
        for hand in (six, [ln[::-1] for ln in six], six[::-1]):
            msg = refusal(lambda: R.choose_lines(be, hand))
            assert msg and 'a line the ranking puts last is never a candidate' in msg and why in msg \
                and 'nothing was chosen and nothing is exported' in msg, (kw, hand, msg)
            assert '[17, 16, 15]' in msg or '[15, 16, 17]' in msg, msg
    # within the limits: the ranking's six in its order is 'ranking'; any other order or orientation a deviation
    be = _path_backend()
    with contextlib.redirect_stdout(io.StringIO()):
        lines, chosen, _s = R.choose_lines(be)
        six = [lines[lab] for lab in 'ABCDEF']
        assert chosen == R.CHOSEN_RANKING and R.choose_lines(be, six)[1] == R.CHOSEN_RANKING
        assert R.choose_lines(be, [ln[::-1] for ln in six])[1] == R.CHOSEN_HAND
        assert R.choose_lines(be, six[1:] + six[:1])[1] == R.CHOSEN_HAND
    # a hand pool that avoids the line put last (a 21-qubit path, readout 0.06 on qubit 2): accepted as a deviation
    # when its lines are within the limits; refused when one of them is the line put last
    be = _path_backend(n=21, readout={2: 0.06})
    good = [[3 * k + 3, 3 * k + 4, 3 * k + 5] for k in range(6)]
    with contextlib.redirect_stdout(io.StringIO()):
        got, chosen, _s = R.choose_lines(be, good)
    # (X6 of check round 2, b/T-1: a deviation, never "ranking": the ranking's own six are these lines the other way
    # round, [5, 4, 3] to [20, 19, 18])
    assert chosen == R.CHOSEN_HAND and [got[lab] for lab in 'ABCDEF'] == good, (chosen, got)
    msg = refusal(lambda: R.choose_lines(be, [[0, 1, 2]] + good[1:]))
    assert msg and 'puts last' in msg and 'A [0, 1, 2]' in msg, msg
    print('  B1: hand lines put last refused in every order and orientation; B3: NaN and infinity are missing')


# ------------------------------------------------------------------------------------------------
def _copy_export(name):
    d = os.path.join(TMP, 'exports', name, 'fake_marrakesh')
    shutil.copytree(os.path.join(ROOT, 'isa', 'fake_marrakesh'), d)
    return d


def _rewrite_index(folder, change):
    for st in (0, 1, 2):
        p = os.path.join(folder, 'index_stage%d.json' % st)
        idx = json.load(open(p))
        change(idx)
        with open(p, 'w', newline='\n') as f:
            json.dump(idx, f, indent=1, allow_nan=False, sort_keys=True)
            f.write('\n')
        with open(os.path.join(folder, 'index_stage%d.sha256' % st), 'w') as f:
            f.write('%s  index_stage%d.json\n' % (R.sha256_file(p), st))


def test_export_pins_six_lines():
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    doc = R.build_params_doc(isa)
    lines = R.export_lines(doc)
    assert list(lines) == list('ABCDEF') and lines['A'] == [12, 13, 14] and lines['F'] == [0, 1, 2]
    files = [f for st in doc['export']['stages'].values() for f in st['files']]
    assert len(files) == 1146 and len(set(files)) == 1146
    for lab in 'ABCDEF':
        assert sum(1 for f in files if f.endswith('__' + lab)) == 191, lab
    assert {st['idle_delay_ns'] for st in doc['export']['stages'].values()} == {2584}
    assert doc['round2'] == R.round2_block()
    assert R.export_lines_problem(doc, dict(lines)) is None
    assert R.export_lines_problem(doc, {k: v for k, v in lines.items() if k in 'AB'})
    # an export of round 1's two lines, of lines sharing a qubit, or with a seventh label: not pinned
    for name, change, want in (
            ('two', lambda idx: idx.update(lines={k: v for k, v in idx['lines'].items() if k in 'AB'}),
             'names the lines A, B, not the six candidate lines A, B, C, D, E, F'),
            ('shared', lambda idx: idx['lines'].update(E=[idx['lines']['C'][0], 46, 47]), 'lines that share a qubit'),
            ('seven', lambda idx: idx['lines'].update(G=[100, 101, 102]), 'names the lines A, B, C, D, E, F, G')):
        d = _copy_export(name)
        _rewrite_index(d, change)
        msg = refusal(lambda: R.export_record(d))
        assert msg and 'cannot be pinned' in msg and want in msg, (name, msg)
        msg = refusal(lambda: R.build_params_doc(d))
        assert msg and want in msg, (name, msg)
    # export_all takes the six candidate lines and nothing else (refused before anything is written)
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    out = os.path.join(TMP, 'not_exported')
    for bad in ({k: v for k, v in lines.items() if k in 'AB'}, dict(lines, F=[12, 1, 2])):
        msg = refusal(lambda: R.export_all(FakeMarrakesh(), bad, out, R.CHOSEN_RANKING))
        assert msg and 'the export takes the six candidate lines' in msg and not os.path.exists(out), msg
    print('  a six-line export pins 1,146 files (191 per line); two, shared or seven lines refused')


# ------------------------------------------------------------------------------------------------
def test_stored_draft():
    """The package's own pre-registration of round 2, in its draft form (the prose of the documents' stage, RUN-3b): a
    DRAFT, quoting the parameter file beside it; that file, its block file and the text's block are what the code writes
    now for a parameter document without an export.  After a change of code only the sha256 line and the block are
    brought up to date, from what 'bash su3.sh params' writes; the prose is not generated."""
    info = R.read_prereg()
    assert info['status'] == 'DRAFT', info
    assert open(R.prereg_path()).readline().startswith('# Pre-registration, round 2:')
    doc = R.build_params_doc(None)
    assert open(R.params_path(), 'rb').read() == R.params_bytes(doc), 'the stored parameter file is not what the code writes'
    assert info['quoted_parameters_sha256'] == R.sha256_file(R.params_path())
    assert R.block_problems(info, doc) == [], R.block_problems(info, doc)
    assert info['parameter_block'] == R.parameter_block_lines(doc)
    probs = [p for p in info['problems'] if 'not committed' not in p and 'differs from its version in HEAD' not in p]
    assert len(probs) == 1 and 'it is a DRAFT' in probs[0], info['problems']
    print('  the stored draft: well formed, its parameter file and block are the code\'s')


TESTS = [test_constants, test_verify_round1_record, test_ranking_six_candidates, test_export_pins_six_lines,
         test_stored_draft, test_attack1_b1_b3_hand_lines_and_numbers_not_finite,
         test_attack1_b4_b6_verify_compares_bytes_and_pins]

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
    print('test_round2: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
