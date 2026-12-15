"""test_runner_guards.py -- the guards of code/run_su3.py, tested offline with a stub service.

Plain asserts; no pytest.  Every socket connect, send and name lookup is blocked, HOME points at a
temporary folder (no account file can be read or written), every QISKIT_IBM_* variable is removed, and the
service, the samplers and the typed answer are stubs that never contact anything.  The package is copied
into a temporary git repository (code/, predictions/, isa/fake_marrakesh/, a pre-registration and its
parameter file), so nothing outside temporary folders is written.  Each refusal case checks which refusal
fired.  Run alone with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_runner_guards.py
or through tests/run_all.py.  Device test only: nothing here bears on anything but the runner's guards.

Guards (SPEC 8 and the runner task) and the cases that test them:
  (a) pre-registration gate ........ test_a_*: adopted + committed passes; DRAFT, missing, unquoted, wrongly
      quoted, edited, uncommitted code / prediction / untracked file, stale parameters, wrong backend,
      wrong software, folder outside hardware_run/, session file not git-ignored, bad dates, a second
      status line, BOM and CRLF are each refused with their own message
  (b) instance and plan ............. test_b_*: nothing pinned, other active instance, unreadable active
      instance, backend of another instance, paid / unknown / unlisted / unreadable plan, paid pricing,
      QISKIT_IBM_* in the environment; no --allow-paid-plan / --allow-unverified-plan / --instance flag
  (c) confirmation .................. test_c_*: piped input, anything but yes, end of input; no --yes flag;
      the shown estimate is 2 s + 0.35 ms per shot and x1.5
  (d) pending marker, one job, locks  test_d_*: an interrupted send keeps its marker and blocks a second send;
      resolve-pending records the id; a recorded stage is refused; Stage 1 locked until Stage 0 PASS, Stage 2
      until Stage 1 has a final analysis that reads PASS or FAIL (PASS only when the parameters say so; never NO
      VERDICT; SPEC 18); a rehearsal's validation never unlocks a
      device job; a service refusal (4xx) is recorded and opens only the pre-registered fallback
  (e) sent circuits ................. test_e_*: a changed file, a changed index, a pin that differs, a file with
      an if, an extra two-qubit gate, a qubit off the line, other lines: each refused
  (f) job record .................... test_f_device_flow: every field of the record, end to end on stub results
  (g) masking ....................... test_g_*: the CRN never appears in captured console output or in any file
      but the session file; save-account stores the key only through the service's save call, with no instance
  (h) sampler options ............... test_h_*: exactly SPEC 6's options, read back; gate randomisation off only
      when Stage 0 says so; one job per stage holding both layouts with the shots per layout
Amendments after the first independent review (SPEC 11), each from a reviewer's attack that worked before:
  (i) 11.1 records and locks ........ test_i_lock_bypass_by_reanalysis: an analysis or validation re-run after a
      change (the reviewer's edit-and-revert) never replaces a final record, never writes result.json, never
      unlocks; a first record made after a change is not final and is replaced by the next run without one;
      test_i_carried_deviations_and_found_job: the deviations of the unlocking record are carried, once
  (j) 11.2 which job counts ......... test_j_other_folders: the reviewer's second folder is labelled (confirmation
      screen, job record, analysis); unreadable sessions count, ended jobs and later jobs do not; a session there that
      says it is a rehearsal counts like any other (check round 2, R1: the runner never writes a rehearsal under
      hardware_run/)
      test_j_hardware_run_itself: a session in hardware_run/ itself is named "hardware_run/ itself", not "."
  (k) 11.3 ended jobs ............... test_k_ended_job_frees_the_stage: ERROR moves the record to ended_stage0,
      frees the stage and opens the fallback; CANCELLED frees it without the fallback; listed as information
  (l) 11.4 refusals and markers ..... test_d_classify_failures (only 400/422 to the submission request),
      test_l_refusals_and_markers (the job-list look before any marker is removed; the reviewer's 429 attack;
      'not sent'; no second fallback after a fallback refusal), test_l_resolve_pending_none
  (m) 11.6 after sending ............ test_m_after_sending: Ctrl-C, job_id(), load and save failures after the
      job was sent end with the id and the exact resolve-pending command, and the marker stays
  (n) 11.5-11.8, 11.11 (second pass) test_n_environment (every refused variable, either case for the proxies, an
      ibm-credentials.env in the working or the home folder), test_n_interpreter_and_pycache (-I and -B, __pycache__
      under code/), test_n_session_tracked_by_git, test_n_symlinks (a linked folder or file), test_n_lines_backend_
      plan_usage_calibration (plan, time left and calibration at lines --backend; a snapshot failure does not stop
      it), test_n_time_left_and_stage0_usage, test_n_preflight (each library check, the encoded size, the fallback
      note), test_n_raw_result_and_usage (raw_result.json before the checks, a second fetch, usage --stage),
      test_n_masking_forms (the library's own usage-limit warning, URL-encoded and partial identifiers, the key),
      test_n_library_log_lines_masked (the library's log handler, imported first, is re-pointed to the masking
      stream), test_n_runner_import_leaves_library_out, test_n_evidence_pinned (the study files' hashes in the
      parameter file)
  (o) the guards the first review found untested: test_o_gate_details (an HTML comment, a loose or second hash line,
      a parameter file without a backend at check-prereg, a duplicate instance listing), test_o_changes_while_waiting
      (the pre-registration or the parameter file changed, or a marker written, while the prompt waits),
      test_o_deviation_texts (changed predictions, pre-registration and parameter file; shots; options; a problem the
      gate recorded; Stage 0 not validated), test_g_write_masks (write_json and write_text mask by themselves), and
      in test_d_locks / test_a_* / test_e_* / test_n_symlinks the cases the mutation run found untested (a rehearsal's
      Stage 1 analysis, an analysis of another job, temporary session files not ignored, a linked file named as such,
      an exported file with the same circuit in other bytes)
Amendments after the second review (SPEC 12), each from an attack or a mutant of the second round's runner re-attack
and instructions dry run that got through before:
  (p) 12.1 ......... test_p_code_hashes_cover_everything (every file below code/, at any depth; mutant R21),
      test_p_module_origin (a package folder, a compiled module or a file elsewhere loaded as su3analysis refuses an
      analysis, a validation, a fetch and a submission), test_p_shadowing_module_after_sending (the reviewer's s3:
      code/su3analysis/ planted after the Stage 1 job was sent is refused in a real process; the hashes make any
      other run 'changed'; a compiled module the same; Stage 2 never unlocks)
  (q) 12.2, 12.3 ... test_q_one_set_of_files (s1 and s11: re-adoption between stages and after an ended job refused;
      a record under other files is 'changed'), test_q_package_moved (s2: the package copied elsewhere analyses
      as before; no record holds an absolute path)
  (r) 12.4, 12.11 .. test_r_analysis_guards_and_tolerance_text (other software refused; --no-z3 refused on a device
      folder, s8; an adopted result prints 'pre-registered value'); the analyze commands in
      test_n_interpreter_and_pycache (s4)
  (s) 12.5, 12.6 ... test_s_failures_keep_their_marker (s9 and the dry run's clock skew; the ten-minute window,
      mutant R08), test_s_orphan_jobs_at_fetch (orphan jobs; mutant R17), test_s_resolve_pending_id_checks (s6),
      test_l_resolve_pending_none (one minute after the marker; mutant R11)
  (t) 12.7, 12.8 ... test_t_lines_fixed_by_the_export, test_t_calibration_and_late_stages
  (u) 12.9, 12.10 .. test_u_parameter_block; test_n_evidence_pinned names the changed study file
  (v) 12.12 ........ test_v_smaller_points (an unreadable folder, s5; the fallback's note; mutants R22 and R25),
      test_n_environment (SSLKEYLOGFILE, s7), test_k_ended_job_frees_the_stage (exact status words, s10),
      test_d_classify_failures (by class and module; mutants R02, R03)
Amendments after the fourth pass (SPEC 14), each from a finding of attack4 that got through before:
  (x) test_x_labels_follow_the_latest_look (14.1 and 14.2: findings 1 and 3, labels of every stage follow the latest
      look; a deviation of another kind stays; no number changes), test_x_fetch_after_the_wait (14.2: finding 10),
      test_x_resolve_pending_cannot_dead_end (14.4: finding 2), test_x_whole_list_from_the_adoption_date (14.5: finding
      4), test_x_smaller_points (14.6: findings 5-9 and 12), test_x_survivors_of_the_fourth_mutation_run (finding 13:
      M09; M28 in test_w_gate_reads_the_block_a_reader_sees, M34 in test_w_lines_chosen_pinned_with_the_export)
Amendments after the fifth pass (SPEC 15), each from a finding of attack5 that got through before:
  (y) test_y_clock_is_noticed_and_labelled (15.1: finding 1, the clock thirteen hours ahead with a job created and
      answered as refused), test_y_result_files_agree (15.2: finding 2, interruptions and a cut result.txt),
      test_y_copy_of_a_folder (15.3: finding 3), test_y_windows_have_ends (15.4: findings 4 and 5),
      test_y_launcher_finds_its_python (15.5: finding 7), test_y_attackers_tests (15.6: finding 10, killers k1-k4)
Corrections after the sixth pass (SPEC 16): (z) test_z_*.  Repairs after the seventh pass (SPEC 17), each from a
finding of attack7 that got through on the section-16 code:
  (zz) test_zz_second_attempt_from_a_restored_backup (17.1: finding 1, n1), test_zz_backup_inside_hardware_run_used_
      by_mistake (17.1: finding 3, n1b, both orders), test_zz_job_between_two_stages (17.2: finding 2, n2 and n2b; the
      WARNING row; the unreadable creation time, the folder without a submission, the kept list), and for finding 8
      (rules tested for Stage 0 only): test_zz_hand_recorded_job_that_ended_in_stage1 (X13, X14),
      test_zz_copies_recognised_through_stage1_records (X21), test_zz_wrongly_recorded_in_stage1_not_recorded_again
      (X23), test_zz_adoption_date_tomorrow (X25); the clock row's text (17.3) in test_y_clock_is_noticed_and_labelled
Stage 2 after a Stage 1 FAIL (SPEC 18, Joey's decision of 11 December 2026): (zzz) test_zzz_stage2_after_a_stage1_fail,
      test_zzz_stage2_needs_a_final_stage1_verdict, test_zzz_stage2_after_a_stage1_fail_and_a_second_attempt,
      test_zzz_between_a_stage1_fail_and_stage2; test_d_locks and the cases of the earlier setting (stage2_lock(True));
      after the three checks of the change (fix round of 12 December 2026): test_zzz_carried_from_a_stage1_fail_not_as_
      preregistered (a Stage 1 FAIL NOT as pre-registered carries its deviations into Stage 2),
      test_zzz_stage1_no_verdict_from_its_counts (a NO VERDICT from one layout keeps Stage 2 locked),
      test_zzz_rehearsal_after_a_stage1_verdict (the rehearsal's stop rule after Stage 1, both settings)
Check round 2 (15 December 2026), group R of its judgement: test_check2_r1_* to test_check2_r12_* (a session marked as a
      rehearsal under hardware_run/; a new export while no Stage 0 job was sent; an export that cannot be read back at an
      analysis; information lines in the stored results; messages that follow the records; a result in every list of the
      session; the commit of a look made after adoption; the looks that other sessions list; the record of a look before
      anything of it is shown; the table's warning, way back and note; the honest continuation after a wrong job id)
Round 2 (DESIGN_FINAL.txt): test_round2_* .  Stage 0 on six candidate lines (stage RUN-2a): labels and heads, a clean
      selection, line A failing the check, five failing, a selection edited by hand.  Stages 1 and 2 on the selection
      (stage RUN-2b): whole flows with the selections (A,B), (A,C), (B,C) and (C,D); round 1's consequences computed on
      the selected lines only; R12's lock and deviation on other lines; no substitution and a resend after an ended
      job; R14's gap and R17's readout lines; the findings F1 to F4 of the check of RUN-2a
The system's answer about the clock comes through the hook R._STATE['clock_query'] (CLOCK['answer'], 'yes' unless a
case sets it), and su3.sh of the temporary package finds the pinned Python through a stand-in su2hq_round1/ beside it
whose .venv is a symbolic link to the real environment (neighbour_venv).
This file must run under -I -B, as the runner's guarded commands require (SPEC 11.5): started without them, it starts
itself again with them.
"""
import builtins
import contextlib
import datetime
import glob
import io
import json
import os
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import types

# SPEC 11.5: the runner's guarded commands refuse unless Python runs with -I and -B.  The guard is not weakened for the
# tests: a run of this file without both flags starts itself again with them (the same interpreter and arguments), so
# that the guarded commands below run exactly as they would for the user.
if __name__ == '__main__' and not (sys.flags.isolated and sys.flags.dont_write_bytecode):
    os.execv(sys.executable, [sys.executable, '-I', '-B', os.path.abspath(__file__)] + sys.argv[1:])


def _no_network(*a, **k):
    raise OSError('network access is blocked in test_runner_guards.py')


socket.socket.connect = socket.socket.connect_ex = _no_network
socket.socket.sendto = socket.socket.sendmsg = _no_network
socket.create_connection = socket.getaddrinfo = _no_network
socket.gethostbyname = socket.gethostbyname_ex = socket.gethostbyaddr = _no_network

TMP_ROOT = tempfile.mkdtemp(prefix='su3-guards-')
os.environ['HOME'] = os.path.join(TMP_ROOT, 'home')            # no real account file is ever reachable
os.makedirs(os.environ['HOME'])
os.chdir(TMP_ROOT)                     # the working folder holds no ibm-credentials.env (SPEC 11.5)

ROOT_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_, 'code'))
import run_su3 as R  # noqa: E402
# every variable the runner refuses (SPEC 11.5) is removed, so that a case refuses only for what it sets itself
for _k in [k for k in os.environ if R._env_refused(k)]:
    del os.environ[_k]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import run_su3 as R  # noqa: E402
import su3manifest as MF  # noqa: E402
# SPEC 13.2: the runner's guarded commands refuse unless Python was started on code/run_su3.py; here this test file is
# the program, so the tests declare the runner's file through the documented hook (test_w_main_program tests the check)
R._STATE['main'] = R.__file__
# R16: every verdict label of round 2 is round 1's words followed by the fixed words of round 2 (R.ROUND2_LABEL)
R2 = ', ' + R.ROUND2_LABEL
# Round 2, BC8: the production constants (adoption not before 2026-12-13, the job list read from 2026-12-13T00:00:00Z)
# would make every case depend on the day it runs (the build ran on 12 December).  They are checked here, then the
# cases run with earlier values set by the test itself; test_round2_fixed_job_list_start_and_draft_date tests the
# production values with the date hook R._STATE['today'].
PROD_DRAFTED, PROD_JOB_LIST_START = R.DRAFTED, R.JOB_LIST_START
assert PROD_DRAFTED == datetime.date(2026, 12, 13) and PROD_JOB_LIST_START == '2026-12-13T00:00:00Z'
R.DRAFTED = datetime.date(2026, 12, 2)
R.JOB_LIST_START = '2026-12-01T00:00:00Z'
# SPEC 15.1: the system's answer to "is the clock synchronised?" comes through the documented hook, so that a case does
# not depend on this computer's clock service (test_y_clock_is_noticed_and_labelled tests the call itself)
CLOCK = {'answer': 'yes'}
R._STATE['clock_query'] = lambda: CLOCK['answer']
import su3analysis as A  # noqa: E402
import qiskit_ibm_runtime as QIR  # noqa: E402
from qiskit_ibm_runtime import executor_sampler as XS  # noqa: E402
from qiskit_ibm_runtime.fake_provider import FakeMarrakesh  # noqa: E402

# The Z3 comparison of SPEC amendment 7 (su3analysis.z3_comparison_of) takes tens of seconds per call; here it is
# replaced by a stub that records each call, so that the guard cases stay fast.  test_f_device_flow checks that
# the runner asks for it per stage and jointly once both stages are analysed.  (test_analysis tests the real one.)
Z3_CALLS = []


def _z3_stub(result, stage_or_both, z3_params=None, other=None):
    Z3_CALLS.append(stage_or_both)
    return {'stage': stage_or_both, 'fits': {}, 'verdict': 'none (stub in test_runner_guards)'}


A.z3_comparison_of = _z3_stub

CRN = 'crn:v1:bluemix:public:quantum-computing:us-east:a/0123456789abcdef0123456789abcdef:feedface-1234::'
OTHER = 'crn:v1:bluemix:public:quantum-computing:us-east:a/0123456789abcdef0123456789abcdef:deadbeef-9999::'
TOKEN = 'TEST-API-KEY-never-printed-0123456789'
BE = FakeMarrakesh()
A.DEFAULT_NBOOT = 10                       # analysis default bootstrap, kept small for speed (both sides agree)
CAPTURED = io.StringIO()                   # every console line of every case, scanned for the CRN at the end
PKG = None


# ------------------------------------------------------------------------------------------------
# the temporary package repository
# ------------------------------------------------------------------------------------------------
def git(folder, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
    return subprocess.run(['git', '-C', str(folder), '-c', 'user.name=guard-test', '-c',
                           'user.email=guard-test@example.invalid', '-c', 'commit.gpgsign=false', '-c',
                           'core.hooksPath=/dev/null', *args], capture_output=True, text=True, check=True, env=env)


def commit_all(msg='update'):
    git(PKG, 'add', '-A')
    git(PKG, 'commit', '-q', '--allow-empty', '-m', msg)


def git_typed(command):
    """One git command as the owner would type it in the package folder (run through the shell, with this test's git
    identity and no global or system configuration); returns what it printed."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_AUTHOR_NAME='guard-test',
               GIT_AUTHOR_EMAIL='guard-test@example.invalid', GIT_COMMITTER_NAME='guard-test',
               GIT_COMMITTER_EMAIL='guard-test@example.invalid')
    r = subprocess.run(command, shell=True, cwd=PKG, capture_output=True, text=True, env=env)
    assert r.returncode == 0, (command, r.stdout, r.stderr)
    return r.stdout + r.stderr


def commit_looks_as_printed(out):
    """Check round 2, R7: under an adopted text every 'lines --backend' (and 'export-isa --backend') prints, with the
    record of its look, the two git commands that commit that record.  This runs them exactly as printed (two per
    record in out) and returns the records' package-relative names."""
    cmds = [ln.strip() for ln in out.split('\n') if ln.startswith('  git add -- ') or ln.startswith('  git commit -m ')]
    assert cmds and len(cmds) % 2 == 0, out
    names = []
    for add, commit in zip(cmds[::2], cmds[1::2]):
        name = shlex.split(add)[-1]
        assert name.startswith('hardware_run/looks/') and add == 'git add -- %s' % name and \
            commit == 'git commit -m "%s" -- %s' % (R.LOOK_COMMIT_MESSAGE, name), (add, commit)
        git_typed(add)
        git_typed(commit)
        names.append(name)
    return names


TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat()   # SPEC 13.6: a UTC date; never "sent late"


def block_of_present_params():
    """The parameter block the code writes for the parameter file on disk now (SPEC 12.9), '' when there is none."""
    try:
        return R.parameter_block_text(json.load(open(R.params_path())))
    except (OSError, ValueError):
        return ''


def prereg_text(status=None, quote=None, extra='', block=None):
    """A pre-registration as adopted: the status line, the quoted sha256 of the parameter file and (SPEC 12.9) its
    parameter block, by default those of the parameter file on disk."""
    status = 'Status: ADOPTED %s by Test Person' % TODAY if status is None else status
    psha = R.sha256_file(R.params_path()) if quote is None else quote
    block = block_of_present_params() if block is None else block
    return ('# SU(3) one-plaquette device test, round 1: pre-registration (test copy)\n\n%s\n\n'
            'Device test.\n\nparameters_su3_round2.json sha256: %s\n\n```\n%s```\n%s' % (status, psha, block, extra))


def write_params(isa='fake_marrakesh'):
    """The parameter file and its block file, as the params command writes them; returns the parameter file's sha."""
    doc = R.build_params_doc(os.path.join(PKG, 'isa', isa) if isa else None)
    return R.write_params_files(doc, R.params_path())[0]


def make_pkg():
    global PKG
    PKG = os.path.join(TMP_ROOT, 'pkg')
    os.makedirs(os.path.join(PKG, 'code'))
    for f in os.listdir(os.path.join(ROOT, 'code')):
        if f.endswith('.py'):
            shutil.copy2(os.path.join(ROOT, 'code', f), os.path.join(PKG, 'code', f))
    shutil.copy2(os.path.join(ROOT, 'su3.sh'), os.path.join(PKG, 'su3.sh'))
    shutil.copytree(os.path.join(ROOT, 'predictions'), os.path.join(PKG, 'predictions'))
    shutil.copytree(os.path.join(ROOT, 'isa', 'fake_marrakesh'), os.path.join(PKG, 'isa', 'fake_marrakesh'))
    for st in R.STAGES:            # SPEC 13.3: an export made before the field existed is marked as export-isa marks it
        if 'lines_chosen_by' not in json.load(open(os.path.join(PKG, 'isa', 'fake_marrakesh', 'index_stage%d.json' % st))):
            R.write_index_chosen(os.path.join(PKG, 'isa', 'fake_marrakesh'), st, R.CHOSEN_RANKING)
    os.makedirs(os.path.join(PKG, 'preregistration'))
    with open(os.path.join(PKG, '.gitignore'), 'w') as f:
        f.write('hardware_run/**/session.json*\n__pycache__/\n')
    R._STATE['repo'] = PKG
    write_params()
    R.Path(R.prereg_path()).write_text(prereg_text())
    git(PKG, 'init', '-q')
    commit_all('package')
    neighbour_venv(TMP_ROOT)


VENV = os.path.dirname(os.path.dirname(sys.executable))      # the pinned environment (this file runs on its Python)


def neighbour_venv(parent):
    """SPEC 15.5: su3.sh finds the pinned Python at ../su2hq_round1/.venv/bin/python from the package folder.  Beside a
    temporary package, a stand-in for the SU(2) round's folder whose .venv is a symbolic link to the real environment
    (nothing of the environment is copied, and nothing is written into it)."""
    os.makedirs(os.path.join(parent, 'su2hq_round1'), exist_ok=True)
    os.symlink(VENV, os.path.join(parent, 'su2hq_round1', '.venv'))


def age_marker(wd, k, seconds=120):
    """Move the pending marker's time back (SPEC 12.5: resolve-pending --none waits one minute after the marker)."""
    s = R.load_session(wd)
    t = R._parse_utc(s['job_stage%d_pending' % k]['started_utc']) - datetime.timedelta(seconds=seconds)
    s['job_stage%d_pending' % k]['started_utc'] = R._utc_text(t)
    R.save_session(wd, s)
    return s['job_stage%d_pending' % k]['started_utc']


def index_lines():
    return json.load(open(os.path.join(PKG, 'isa', 'fake_marrakesh', 'index_stage0.json')))['lines']


_N = [0]


def device_wd(session=None):
    _N[0] += 1
    wd = os.path.join(PKG, 'hardware_run', 'run%02d' % _N[0])
    os.makedirs(wd)
    s = session if session is not None else dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(),
                                                 lines_chosen_by='ranking', local=False)
    R.save_session(wd, s)
    return wd


def fresh_hw():
    """Move the folders of earlier cases out of hardware_run/ (into the temporary root, still scanned for the CRN at
    the end), so that a case sees no other folder's job (SPEC 11.2 scans every folder below hardware_run/)."""
    hw = os.path.join(PKG, 'hardware_run')
    if os.path.exists(hw):
        _N[0] += 1
        shutil.move(hw, os.path.join(TMP_ROOT, 'old_hardware_run_%02d' % _N[0]))


def folder_name(wd):
    name = os.path.relpath(wd, os.path.join(PKG, 'hardware_run'))
    return R.HW_ITSELF if name == '.' else name        # a session in hardware_run/ itself is named in words


# ------------------------------------------------------------------------------------------------
# stubs
# ------------------------------------------------------------------------------------------------
class Svc:
    """Stands in for QiskitRuntimeService.  made: the jobs 'created in the account' (id -> StubJob); jobs() is the
    account's job list with the parameters of qiskit-ibm-runtime 0.51.0 (limit, backend_name, created_after, pending);
    job_list_error: what jobs() raises (the list cannot be read)."""

    def __init__(self, active=CRN, plan='open', pricing='free', listing=None, broken=False, active_raises=False,
                 be_instance=CRN, backend_error=None, job_list_error=None, usage=None, usage_error=None):
        self.active, self.plan, self.pricing, self.listing = active, plan, pricing, listing
        self.broken, self.active_raises, self.be_instance, self.backend_error = broken, active_raises, be_instance, backend_error
        self.made = {}
        self.job_list_error = job_list_error
        self.job_list_calls = []
        # QiskitRuntimeService.usage() of 0.51.0: the cloud usage record, with usage_remaining_seconds added
        self.usage_record = usage if usage is not None else dict(
            usage_limit_seconds=600, usage_consumed_seconds=120, usage_remaining_seconds=480, usage_limit_reached=False,
            instance_id=CRN)
        self.usage_error = usage_error

    def usage(self):
        if self.usage_error is not None:
            raise self.usage_error
        return dict(self.usage_record)

    def jobs(self, limit=10, skip=0, backend_name=None, pending=None, program_id=None, instance=None, job_tags=None,
             session_id=None, created_after=None, created_before=None, descending=True, include_mocks=False):
        self.job_list_calls.append(dict(limit=limit, backend_name=backend_name, created_after=created_after,
                                        created_before=created_before, pending=pending))
        if self.job_list_error is not None:
            raise self.job_list_error
        assert created_after is None or created_after.utcoffset() == datetime.timedelta(0), 'created_after not UTC'
        assert created_before is None or created_before.utcoffset() == datetime.timedelta(0), 'created_before not UTC'
        out = [j for j in self.made.values() if (backend_name is None or j.backend_name == backend_name)
               and (created_after is None or j.created >= created_after)
               and (created_before is None or j.created <= created_before)]
        out.sort(key=lambda j: j.created, reverse=descending)
        return out[:limit] if limit else out

    def active_instance(self):
        if self.active_raises:
            raise RuntimeError('no active instance')
        return self.active

    def instances(self):
        if self.broken:
            raise RuntimeError('listing unavailable')
        if self.listing is not None:
            return self.listing
        return [dict(crn=self.active, plan=self.plan, name='stub', pricing_type=self.pricing)]

    def backend(self, name):
        if self.backend_error:
            raise RuntimeError(self.backend_error)
        if self.be_instance is None:
            if hasattr(BE, '_instance'):
                del BE._instance
        else:
            BE._instance = self.be_instance
        return BE

    def job(self, jid):
        return self.made[jid]


def pub_result(regs, sizes):
    """A real qiskit SamplerPubResult (as the service's decoder returns it), so that the runner's raw-result file is
    written by the library's RuntimeEncoder exactly as for a real job (SPEC 11.7)."""
    from qiskit.primitives.containers import BitArray, DataBin, SamplerPubResult
    return SamplerPubResult(DataBin(**{r: BitArray.from_samples(v, sizes[r]) for r, v in regs.items()}, shape=()))


def results(pubs):
    from qiskit.primitives.containers import PrimitiveResult
    return PrimitiveResult(list(pubs))


def ideal_pub(cid, stage, shots):
    e = json.load(open(os.path.join(PKG, 'predictions', 'predictions_stage%d.json' % stage)))['circuits'][cid]
    items = sorted(e['distribution'].items(), key=lambda kv: -kv[1])
    n = [int(p * shots) for _k, p in items]
    rem = shots - sum(n)
    order = sorted(range(len(items)), key=lambda i: -(items[i][1] * shots - n[i]))
    for i in order[:rem]:
        n[i] += 1
    regs = {r: [] for r in e['registers']}
    for (key, _p), c in zip(items, n):
        parts = dict(x.split('=') for x in key.split(' '))
        for r in regs:
            regs[r] += [parts[r]] * c
    return pub_result(regs, e['registers'])


class StubJob:
    def __init__(self, jid, pubs_meta, stage, shots, usage=7.5, backend_name='fake_marrakesh', created=None):
        self.jid, self.meta, self.stage, self.shots, self.u = jid, pubs_meta, stage, shots, usage
        self.backend_name = backend_name
        self.created = created or datetime.datetime.now(datetime.timezone.utc)

    def job_id(self):
        return self.jid

    def backend(self, timeout=None):
        """RuntimeJobV2.backend(timeout) of 0.51.0: the backend object (here only its name is read)."""
        return types.SimpleNamespace(name=self.backend_name)

    @property
    def creation_date(self):
        """RuntimeJobV2.creation_date of 0.51.0: an aware datetime in local time."""
        return self.created.astimezone()

    def result(self):
        return results(ideal_pub(cid, self.stage, self.shots) for cid, _lab, _h in self.meta)

    def usage(self):
        return self.u

    def metrics(self):
        return {'timestamps': {'running': '2026-12-02T10:00:00Z'}, 'note': 'instance ' + CRN}

    def status(self):
        return 'DONE'


def _opts():
    return types.SimpleNamespace(twirling=types.SimpleNamespace(enable_gates=None, enable_measure=None),
                                 dynamical_decoupling=types.SimpleNamespace(enable=None, sequence_type=None),
                                 default_shots=None, simulator=types.SimpleNamespace(seed_simulator=None))


CTX = {'wd': None, 'svc': None, 'runs': []}


class StubSampler:
    """Stands in for SamplerV2: records options and pubs; its job returns the ideal counts of each pub."""

    def __init__(self, mode=None):
        self.mode, self.options = mode, _opts()

    def run(self, pubs):
        s = R.load_session(CTX['wd'])
        k = [k for k in R.STAGES if R._pending(s, k)][0]
        meta = R._pending(s, k)['pubs']
        CTX['runs'].append(dict(sampler=self, pubs=list(pubs), stage=k))
        job = StubJob('stub-job-%d-%d' % (k, len(CTX['runs'])), meta, k, pubs[0][2])
        if CTX['svc'] is not None:
            CTX['svc'].made[job.jid] = job
        return job


class LostSampler(StubSampler):
    def run(self, pubs):
        raise ConnectionError('connection lost while submitting (response never arrived)')


class RefusedSampler(StubSampler):
    def run(self, pubs):
        from qiskit_ibm_runtime.api.exceptions import RequestsApiError
        from qiskit_ibm_runtime.exceptions import IBMRuntimeError
        try:
            raise RequestsApiError('400 Client Error: Bad Request', status_code=400)
        except RequestsApiError as ex:
            raise IBMRuntimeError('Failed to run program: %s' % ex) from None


def lib_post_error(code):
    """The exception QiskitRuntimeService._run (0.51.0) raises when program_run's POST is answered with code."""
    from qiskit_ibm_runtime.api.exceptions import RequestsApiError
    from qiskit_ibm_runtime.exceptions import IBMRuntimeError, RuntimeProgramNotFound
    try:
        try:
            raise RequestsApiError('%d Client Error' % code, status_code=code)
        except RequestsApiError as ex:
            if ex.status_code == 404:
                raise RuntimeProgramNotFound('Program not found: %s' % ex) from None
            raise IBMRuntimeError('Failed to run program: %s' % ex) from None
    except Exception as e:  # noqa: BLE001
        return e


class CreatedThenRefused(StubSampler):
    """The account holds the job, and the client still sees the submission request's 400 (e.g. a POST retried after
    a 5xx): classified 'refused', and the look at the job list must keep the marker."""

    def run(self, pubs):
        StubSampler.run(self, pubs)
        raise lib_post_error(400)


class CreatedThenLost(StubSampler):
    """The job is created in the account, and the answer never arrives."""

    def run(self, pubs):
        StubSampler.run(self, pubs)
        raise ConnectionError('connection lost after the request went out')


class CreatedThen429(StubSampler):
    """The reviewer's attack: the job was created, then a later call failed with a 429 in the exception chain."""

    def run(self, pubs):
        from qiskit_ibm_runtime.api.exceptions import RequestsApiError
        from qiskit_ibm_runtime.exceptions import IBMRuntimeError
        StubSampler.run(self, pubs)
        try:
            raise RequestsApiError('429 Client Error: Too Many Requests', status_code=429)
        except RequestsApiError:
            raise IBMRuntimeError('a later call failed')


class InterruptedSampler(StubSampler):
    def run(self, pubs):
        raise KeyboardInterrupt


class _NoIdJob(StubJob):
    def job_id(self):
        raise RuntimeError('the job id could not be read')


class NoIdSampler(StubSampler):
    def run(self, pubs):
        job = StubSampler.run(self, pubs)
        return _NoIdJob(job.jid, job.meta, job.stage, job.shots)


class FailJob(StubJob):
    """Results that fail Stages 1 and 2: every pub returns all-zero bits."""

    def result(self):
        out = []
        for cid, _lab, _h in self.meta:
            e = json.load(open(os.path.join(PKG, 'predictions', 'predictions_stage%d.json' % self.stage)))['circuits'][cid]
            out.append(pub_result({r: ['0' * n] * self.shots for r, n in e['registers'].items()}, e['registers']))
        return results(out)


class ConsequenceJob(StubJob):
    """Stage 0 counts with all three consequences of SPEC 5 and a PASS: each look's mid bit is flipped in a fifth of the
    runs of every repeat-agreement circuit (agreement 0.8 on q0 and q1; the most frequent outcome is still right), and
    both known-answer circuits read wrong."""

    def result(self):
        out = []
        for cid, _lab, _h in self.meta:
            sizes = json.load(open(os.path.join(PKG, 'predictions', 'predictions_stage0.json')))['circuits'][cid]['registers']
            d = ideal_pub(cid, 0, self.shots).data
            regs = {r: getattr(d, r).get_bitstrings() for r in sizes}
            flip = lambda b: ''.join('1' if c == '0' else '0' for c in b)      # noqa: E731
            if cid.startswith('s0_mcm_prep'):
                regs['mid'] = [flip(b) if i < self.shots // 5 else b for i, b in enumerate(regs['mid'])]
            if cid in ('s0_known_a', 's0_known_b'):
                regs['fin'] = [flip(b) for b in regs['fin']]
            out.append(pub_result(regs, sizes))
        return results(out)


class EndedJob(StubJob):
    status_text = 'JobStatus.ERROR'

    def result(self):
        raise RuntimeError('job failed on the service, instance ' + CRN)

    def status(self):
        return self.status_text


class _DeafOptions:
    """Options whose default_shots ignores what is set."""

    def __init__(self):
        o = _opts()
        self.twirling, self.dynamical_decoupling, self.simulator = o.twirling, o.dynamical_decoupling, o.simulator

    @property
    def default_shots(self):
        return 1

    @default_shots.setter
    def default_shots(self, v):
        pass


class DeafSampler(StubSampler):
    def __init__(self, mode=None):
        super().__init__(mode)
        self.options = _DeafOptions()


class FallbackStub:
    """Stands in for executor_sampler.Sampler: keeps the real SamplerOptions it is given."""

    def __init__(self, mode=None, options=None):
        self.mode, self.options = mode, options

    def run(self, pubs):
        return StubSampler.run(self, pubs)


class Stdin:
    def __init__(self, tty):
        self.tty = tty

    def isatty(self):
        return self.tty


@contextlib.contextmanager
def stubs(svc=None, sampler=StubSampler, typed='yes', tty=True, wd=None, fallback=FallbackStub, eof=False, on_input=None):
    """on_input: called while the prompt waits (something that happens between the screen and the typed answer);
    typed: the answer to every prompt, or a list of answers given in turn (SPEC 14.4's second question)."""
    real = (builtins.input, sys.stdin, QIR.SamplerV2, XS.Sampler, R._STATE['service_factory'])
    CTX.update(wd=wd, svc=svc)
    answers = list(typed) if isinstance(typed, list) else None

    def _input(prompt=''):
        sys.stdout.write(prompt)
        if on_input is not None:
            on_input()
        if eof:
            raise EOFError
        return answers.pop(0) if answers is not None else typed
    builtins.input, sys.stdin = _input, Stdin(tty)
    QIR.SamplerV2, XS.Sampler = sampler, fallback
    R._STATE['service_factory'] = (lambda: svc) if svc is not None else (lambda: (_ for _ in ()).throw(
        AssertionError('a case reached the service')))
    try:
        yield
    finally:
        builtins.input, sys.stdin, QIR.SamplerV2, XS.Sampler, R._STATE['service_factory'] = real


def refusal(fn):
    """The SystemExit text of fn() (None if it returns), with stdout and stderr captured into CAPTURED."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            fn()
        return None
    except SystemExit as e:
        return str(e.code)
    finally:
        CAPTURED.write(out.getvalue())
        LAST_OUT[0] = out.getvalue()


LAST_OUT = ['']                            # the console output of the last refusal() call


def refused_with(fn, text):
    msg = refusal(fn)
    assert msg is not None and text in msg, 'expected a refusal with %r, got %r' % (text, msg)
    return msg


def main_(*argv):
    return lambda: R.main(list(argv))


# ------------------------------------------------------------------------------------------------
# (a) the pre-registration gate
# ------------------------------------------------------------------------------------------------
def gate(wd=None, backend='fake_marrakesh'):
    wd = wd or os.path.join(PKG, 'hardware_run', 'gate')
    return R.prereg_problems(backend, wd)[1]


@contextlib.contextmanager
def edited(rel, new_bytes=None, commit=False, remove=False):
    """Change one package file for a case, then restore it (and the commit) afterwards."""
    p = os.path.join(PKG, rel)
    old = open(p, 'rb').read() if os.path.exists(p) else None
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    try:
        if remove:
            os.remove(p)
        else:
            open(p, 'wb').write(new_bytes)
        if commit:
            commit_all('case')
        yield
    finally:
        if old is None:
            if os.path.exists(p):
                os.remove(p)
        else:
            open(p, 'wb').write(old)
        git(PKG, 'reset', '-q', '--hard', head)


def test_a_gate_passes_when_adopted_and_committed():
    assert gate() == [], gate()


def test_a_gate_refusals():
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    cases = [
        (prereg_text('Status: DRAFT').encode(), True, 'it is a DRAFT'),
        (prereg_text(quote='0' * 64).encode(), True, 'the pre-registration quotes'),
        (prereg_text().replace('parameters_su3_round2.json sha256', 'params hash').encode(), True, 'must quote'),
        (prereg_text('Status: ADOPTED 2026-11-30 by Test Person').encode(), True, 'is not a date from'),
        (prereg_text('Status: ADOPTED 2099-01-01 by Test Person').encode(), True,          # SPEC 16.7
         'its adoption date 2099-01-01 lies in the future by this computer\'s clock (today\'s UTC date is %s). Check the '
         'clock: timedatectl must show "System clock synchronized: yes". If the clock is right, wait until 2099-01-01 '
         '00:00 UTC and run bash su3.sh check-prereg again; do not change the date once a job of a folder was started '
         'under it' % TODAY),
        (prereg_text(extra='\nStatus: DRAFT\n').replace('Device test.', 'Status: DRAFT').encode(), True,
         'also reads as a status line'),
        (b'\xef\xbb\xbf' + prereg_text().encode(), True, 'byte-order mark'),
        (prereg_text().replace('\n', '\r\n').encode(), True, 'carriage returns'),
        (prereg_text().encode() + b'\nedited after adoption\n', False, 'differs from its version in HEAD'),
    ]
    for data, commit, text in cases:
        with edited(pre, data, commit=commit):
            pr = gate()
            assert any(text in p for p in pr), (text, pr)
    with edited(pre, remove=True, commit=True):
        assert any('does not exist' in p for p in gate())


def test_a_gate_code_predictions_parameters():
    with edited('code/su3models.py', open(os.path.join(PKG, 'code', 'su3models.py'), 'rb').read() + b'\n# x\n'):
        pr = gate()
        assert any(p.startswith('code/su3models.py: it differs') for p in pr), pr
    with edited('code/new_helper.py', b'x = 1\n'):
        assert any('code/new_helper.py: it is not committed' in p for p in gate())
    with edited('predictions/predictions_stage0.json', b'{}\n'):
        assert any(p.startswith('predictions/predictions_stage0.json') for p in gate())
    with edited('code/su3models.py', remove=True):
        assert any('code/su3models.py: it is deleted' in p for p in gate())
    # a stale parameter file (another parameter block), committed and quoted: still refused
    doc = json.loads(open(R.params_path()).read())
    doc['parameters'] = dict(doc['parameters'], step_reference_floor=0.03)
    b = R.params_bytes(doc)
    with edited('preregistration/parameters_su3_round2.json', b, commit=False):
        open(R.prereg_path(), 'w').write(prereg_text(quote=R.sha256_bytes(b)))
        commit_all('stale parameters')
        pr = gate()
        assert any('differ from su3manifest.PARAMS' in p for p in pr), pr
        assert any('differs from what this code writes now' in p for p in pr), pr
    assert any('name backend fake_marrakesh, and this job would use ibm_other' in p for p in gate(backend='ibm_other'))
    real = MF.software_versions
    MF.software_versions = lambda: dict(real(), qiskit='9.9.9')
    try:
        assert any('qiskit 9.9.9 is installed' in p for p in gate())
    finally:
        MF.software_versions = real
    assert any('goes in hardware_run/' in p for p in gate(wd=os.path.join(PKG, 'elsewhere')))
    with edited('.gitignore', b'__pycache__/\n', commit=True):
        assert any('is not ignored by git' in p for p in gate())
    with edited('.gitignore', b'hardware_run/**/session.json\n__pycache__/\n', commit=True):
        pr = gate()                                   # session.json ignored, its temporary copies not
        assert any('session.json.x.tmp is not ignored by git' in p for p in pr), pr
    assert gate() == []


def test_a_submission_refused_at_the_gate_before_the_service():
    wd = device_wd()
    with edited('preregistration/PREREGISTRATION_su3_round2.md', prereg_text('Status: DRAFT').encode(), commit=True):
        with stubs(svc=None, wd=wd):                       # reaching the service fails the case
            refused_with(lambda: R.submit_stage(0, wd), 'the pre-registration gate does not allow')
    assert not R._pending(R.load_session(wd), 0) and not R._job(R.load_session(wd), 0)
    refused_with(main_('check-prereg', '--workdir', os.path.join(PKG, 'elsewhere')), 'NOT READY')


# ------------------------------------------------------------------------------------------------
# (b) instance and plan
# ------------------------------------------------------------------------------------------------
def submit_refused(svc, text, session=None, **kw):
    wd = device_wd(session)
    with stubs(svc=svc, wd=wd, **kw):
        msg = refused_with(lambda: R.submit_stage(0, wd), text)
    s = R.load_session(wd)
    assert not R._pending(s, 0) and not R._job(s, 0), 'a refused case left a job or a marker'
    assert not CTX['runs'] or CTX['runs'][-1].get('wd') != wd
    return msg


def test_b_instance_and_plan():
    n0 = len(CTX['runs'])
    no_pin = dict(backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking', local=False)
    submit_refused(Svc(), 'no instance is pinned', session=no_pin)
    two = [dict(crn=CRN, plan='open', pricing_type='free'), dict(crn=OTHER, plan='open', pricing_type='free')]
    submit_refused(Svc(active=OTHER, listing=two), "active instance is not the pinned one (another instance)")
    submit_refused(Svc(active_raises=True), 'active instance is not the pinned one (it could not be read)')
    submit_refused(Svc(be_instance=OTHER), 'belongs to another instance')
    submit_refused(Svc(be_instance=None), 'belongs to another instance')
    submit_refused(Svc(plan='pay-as-you-go', pricing='paygo'), 'not the Open Plan')
    submit_refused(Svc(plan='premium', pricing='paid'), 'not the Open Plan')
    submit_refused(Svc(plan='open', pricing='paid'), "pricing reads 'paid', not free")
    submit_refused(Svc(plan='unknown', pricing='unknown'), 'cannot be read')
    submit_refused(Svc(plan=None, pricing=None), 'cannot be read')
    submit_refused(Svc(plan='plan', pricing='unknown'), 'cannot be read')      # 0.51's bypass listing
    submit_refused(Svc(broken=True), 'cannot be read (the instance listing failed')
    submit_refused(Svc(listing=[dict(crn=OTHER, plan='open', pricing_type='free')]), 'shows it 0 times')
    os.environ['QISKIT_IBM_TOKEN'] = 'x'
    try:
        submit_refused(Svc(), 'environment variable(s) QISKIT_IBM_TOKEN')
    finally:
        del os.environ['QISKIT_IBM_TOKEN']
    assert len(CTX['runs']) == n0, 'a refused case reached the sampler'
    wd = device_wd()
    for flag in ('--allow-paid-plan', '--allow-unverified-plan', '--instance=crn:x', '--yes', '--token=x'):
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(err), contextlib.redirect_stderr(err):
                R.main(['submit-stage0', '--workdir', wd, flag])
            msg = None
        except SystemExit as e:
            msg = str(e.code)
        CAPTURED.write(err.getvalue())
        assert msg == '2' and 'unrecognized arguments' in err.getvalue(), (flag, msg)


# ------------------------------------------------------------------------------------------------
# (c) confirmation
# ------------------------------------------------------------------------------------------------
def test_c_confirmation():
    n0 = len(CTX['runs'])
    submit_refused(Svc(), 'typed at a terminal; piped or redirected input', tty=False)
    submit_refused(Svc(), 'not submitted', typed='y')
    submit_refused(Svc(), 'not submitted', typed='YES ')
    submit_refused(Svc(), 'not submitted', eof=True)
    assert len(CTX['runs']) == n0
    e, e2 = R.estimate_seconds(96 * 1000)
    assert abs(e - (2 + 0.35e-3 * 96000)) < 1e-12 and abs(e2 - 1.5 * e) < 1e-12
    out = io.StringIO()
    wd = device_wd()
    with stubs(svc=Svc(), wd=wd, typed='no'), contextlib.redirect_stdout(out):
        try:
            R.submit_stage(0, wd)
        except SystemExit:
            pass
    shown = out.getvalue()
    CAPTURED.write(shown)
    # round 2 (R5, R13): one job on the six candidate lines, each with its qubits; 96 circuits; the estimate; the whole
    # round's figures
    for text in ['backend   fake_marrakesh', 'stage     0', 'one job, the 6 candidate lines A, B, C, D, E, F',
                 '16 logical x 6 lines = 96', '1000 per circuit and line, 96000 in all', '35.6 s', 'x1.5: 53.4 s',
                 'plan      open', 'round     the whole round (R13): Stage 0 on the 6 candidate lines 35.6 s + Stage 1 in '
                 'its recorded form on two lines 146.2 s + Stage 2 on two lines 63.6 s = 245.4 s; x1.5 = 368.1 s; the '
                 'time left covers it'] + ['  line %s    %s\n' % (lab, index_lines()[lab]) for lab in 'ABCDEF']:
        assert text in shown, (text, shown)
    assert shown.index('line A ') < shown.index('line B ') < shown.index('line F ')


# ------------------------------------------------------------------------------------------------
# (d) pending marker, one job per stage, locks, refusals and the fallback
# ------------------------------------------------------------------------------------------------
def test_d_pending_marker_and_one_job():
    # (changed in the review-1 fix round: since SPEC 11.4 a failure whose job list reads empty removes the marker,
    # so this case makes the job list unreadable to keep the marker on disk)
    wd = device_wd()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    assert 'could not be read' in msg and 'resolve-pending --stage 0 --none --workdir %s' % R.rel_path(wd) in msg, msg
    s = R.load_session(wd)
    assert R._pending(s, 0) and not R._job(s, 0) and len(R._pending(s, 0)['pubs']) == 96
    assert R._pending(s, 0)['failure']['classified'] == 'unknown' and not s.get('refused_stage0')
    svc = Svc()
    # (changed in the review-2 fix round, SPEC 12.6: the id must be a job the service returns)
    svc.made['ibm-found-1'] = StubJob('ibm-found-1', R._pending(s, 0)['pubs'], 0, 1000)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd), 'was never recorded as sent')
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'was never recorded as sent')
        refused_with(lambda: R.fetch(0, wd), 'is pending')
        refused_with(main_('resolve-pending', '--stage', '0', '--id', 'bad id', '--workdir', wd), 'is not a job id')
        assert refusal(main_('resolve-pending', '--stage', '0', '--id', 'ibm-found-1', '--workdir', wd)) is None
    s = R.load_session(wd)
    assert R._job(s, 0)['id'] == 'ibm-found-1' and not R._pending(s, 0)
    assert R._job(s, 0).get('recovered_from_pending_utc')
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd), 'already records a Stage 0 job')
        refused_with(main_('resolve-pending', '--stage', '0', '--id', 'ibm-x', '--workdir', wd), 'no pending Stage 0')
    assert 'connection lost' in msg


def test_d_refusal_opens_only_the_fallback():
    wd = device_wd()
    svc = Svc()
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'only after the primary sampler')
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    assert 'no job was found in the account\'s job list on fake_marrakesh since' in msg, msg
    s = R.load_session(wd)
    assert not R._pending(s, 0) and s['refused_stage0'][0]['classified'] == 'refused'
    # the look asked for this backend's jobs since ten minutes before the marker (SPEC 12.5), every page, in UTC
    call = svc.job_list_calls[-1]
    assert call['backend_name'] == 'fake_marrakesh' and call['pending'] is None and call['limit'] is None
    started = s['refused_stage0'][0]['started_utc']
    assert R._parse_utc(started) - call['created_after'] == datetime.timedelta(seconds=600), (started, call)
    assert R._parse_utc(s['refused_stage0'][0]['job_list']['since']) == call['created_after']
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'the pre-registered fallback is --sampler fallback')
        assert 'bash su3.sh submit-stage0 --sampler fallback --workdir %s' % R.rel_path(wd) in msg, msg
        assert refusal(lambda: R.submit_stage(0, wd, kind='fallback')) is None
    rec = R._job(R.load_session(wd), 0)
    assert rec['options']['kind'] == 'fallback' and 'client-side' in rec['options']['sampler']
    assert rec['refused_before'][0]['kind'] == 'primary'
    fb = CTX['runs'][-1]['sampler']
    o = fb.options                                      # the real SamplerOptions model, as the fallback gets it
    assert (o.twirling.enable_gates, o.twirling.enable_measure, o.dynamical_decoupling.enable,
            o.dynamical_decoupling.sequence_type, o.default_shots) == (True, False, True, 'XY4', 1000)


def test_d_classify_failures():
    from qiskit_ibm_runtime.exceptions import IBMInputValueError
    assert R.classify_failure(ConnectionError('x')) == 'unknown'
    assert R.classify_failure(IBMInputValueError('bad input')) == 'client'
    try:
        RefusedSampler().run([])
    except Exception as e:  # noqa: BLE001
        assert R.classify_failure(e) == 'refused'
    from qiskit_ibm_runtime.api.exceptions import RequestsApiError
    from qiskit_ibm_runtime.exceptions import IBMRuntimeError
    # SPEC 11.4 (changed in the review-1 fix round: a bare 4xx, here 403, was 'refused' before): a RequestsApiError
    # that the submission path did not wrap is never 'refused' -- it comes from a GET before the POST
    for code in (500, 408, -1, 403, 400, 422, 429):
        assert R.classify_failure(RequestsApiError('x', status_code=code)) == 'unknown', code
    # the submission request itself, as QiskitRuntimeService._run wraps it: only 400 and 422 are refusals
    for code in (400, 401, 403, 404, 408, 409, 413, 422, 429, 500, 503, -1):
        want = 'refused' if code in (400, 422) else 'unknown'
        assert R.classify_failure(lib_post_error(code)) == want, (code, R.classify_failure(lib_post_error(code)))
    # what the match leans on: the exact type, the text, 'from None' and the status of the suppressed context
    try:
        try:
            raise RequestsApiError('400 Client Error', status_code=400)
        except RequestsApiError:
            raise IBMRuntimeError('a later call failed') from None
    except IBMRuntimeError as e:
        assert R.classify_failure(e) == 'unknown'
    try:
        try:
            raise RequestsApiError('400 Client Error', status_code=400)
        except RequestsApiError as ex:
            raise IBMRuntimeError('Failed to run program: %s' % ex) from ex
    except IBMRuntimeError as e:
        assert R.classify_failure(e) == 'unknown'          # not the library's 'from None' path
    try:
        try:
            raise RequestsApiError('400 Client Error', status_code=400)
        except RequestsApiError as ex:
            raise RuntimeError('Failed to run program: %s' % ex) from None
    except RuntimeError as e:
        assert R.classify_failure(e) == 'unknown'          # not IBMRuntimeError
    try:
        try:
            raise RequestsApiError('429 Client Error: Too Many Requests', status_code=429)
        except RequestsApiError:
            raise IBMRuntimeError('a later call failed')
    except IBMRuntimeError as e:
        assert R.classify_failure(e) == 'unknown'          # the reviewer's misclassified chain
    # SPEC 12.12 and runner re-attack, finding 11: a class derived from IBMRuntimeError with the library's 400 context is
    # not the library's refusal (mutant R02); the library's own 'before sending' classes are 'client' by class and
    # module (TranspilerError: mutant R03); a class of the same name elsewhere is not (finding 13)
    class Derived(IBMRuntimeError):
        pass
    try:
        try:
            raise RequestsApiError('400 Client Error', status_code=400)
        except RequestsApiError as ex:
            raise Derived('Failed to run program: %s' % ex) from None
    except Derived as e:
        assert R.classify_failure(e) == 'unknown'
    from qiskit.transpiler.exceptions import TranspilerError
    from samplomatic.exceptions import SamplexBuildError, TemplateBuildError
    import pydantic
    assert R.classify_failure(TranspilerError('ALAP schedule runs on physical circuits only')) == 'client'
    assert R.classify_failure(SamplexBuildError('x')) == 'client' and R.classify_failure(TemplateBuildError('x')) == 'client'
    try:
        pydantic.TypeAdapter(int).validate_python('not a number')
    except pydantic.ValidationError as e:
        assert R.classify_failure(e) == 'client'
    for name in ('ValidationError', 'IBMInputValueError', 'TranspilerError', 'SamplexBuildError'):
        fake = type(name, (Exception,), {'__module__': 'somewhere_else.errors'})
        assert R.classify_failure(fake('x')) == 'unknown', name
    wrapped = RuntimeError('wrapped')
    wrapped.__cause__ = TranspilerError('inside')
    assert R.classify_failure(wrapped) == 'client'          # the chain is still looked through


@contextlib.contextmanager
def stage2_lock(requires_pass):
    """SPEC 18: the parameters' Stage 2 lock set, in memory only, to requires_pass for the cases inside (the lock check
    comes before the gate, so a refusal by the lock is reached as with the setting in the parameter file).  Used to keep
    the cases of the setting of SPEC amendment 6 (True), which the package no longer uses since 11 December 2026."""
    saved = MF.PARAMS['stage_locks']
    MF.PARAMS['stage_locks'] = dict(saved, stage2_requires_stage1_pass=requires_pass)
    try:
        yield
    finally:
        MF.PARAMS['stage_locks'] = saved


def pinned_record(k, labels, jid, variant='look'):
    """A job record of Stage k on the lines labels whose pubs are exactly the pinned list of the stage (attack round 1,
    A4: R12 compares them): every circuit of the stage in its form, line by line, with the hashes of the export index of
    isa/fake_marrakesh, n_pubs, n_logical and the export it names."""
    idx = 'index_stage%d.json' % k
    ph = MF.pinned_hashes(os.path.join(PKG, 'isa', 'fake_marrakesh', idx), verify_files=False)
    ids = R.stage_ids(k, variant)
    pubs = [[cid, lab, ph['circuits']['%s__%s' % (cid, lab)]['sha256']] for cid in ids for lab in labels]
    return dict(id=jid, backend='fake_marrakesh', lines=index_lines(), pubs=pubs, n_pubs=len(pubs), n_logical=len(ids),
                variant=variant, dropped_arms=[], omitted_arms=[],
                export=dict(folder='isa/fake_marrakesh', index_file=idx, index_sha256=ph['index_sha256']))


def test_d_locks():
    base = dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking', local=False)
    # round 2 (R8, R12; stage RUN-2b): the records show the lines each job ran on in their pubs (Stage 0 on the six
    # candidates, Stage 1 on the selection), and the validation records the selection in both places
    # attack round 1, A4: R12 also compares the pubs with the pinned list of the stage, so the records hold it
    j0 = pinned_record(0, 'ABCDEF', 'j0')
    j1 = pinned_record(1, 'AB', 'j1')
    # (changed in the review-1 fix round: records carry final=True, which SPEC 11.1 requires to unlock)
    v_pass = dict(verdict='PASS', job_id='j0', consequences=dict(stage1_variant='look', stage2_looked_arms='kept',
                                                                   gate_randomisation='on', selected_lines=['A', 'B']),
                  selected_lines=['A', 'B'], local=False, final=True)

    def lock(k, **extra):
        wd = device_wd(dict(base, **extra))
        with stubs(svc=Svc(), wd=wd, typed='no'):       # past every lock, the case ends at the typed answer
            return refusal(lambda: R.submit_stage(k, wd))
    assert 'locked until Stage 0 is validated with a PASS' in lock(1)
    # attack round 1, A12: after a final Stage 0 FAIL of the folder's job, the refusal says that round 2 has ended
    assert 'Stage 0 of round 2 read FAIL' in lock(1, job_stage0=j0, validation=dict(v_pass, verdict='FAIL'))
    assert 'locked until Stage 0 is validated with a PASS' in lock(1, job_stage0=j0, validation=dict(
        v_pass, verdict='FAIL', final=False))
    assert 'does not belong' in lock(1, job_stage0=dict(j0, id='other'), validation=v_pass)
    assert "rehearsal's validation does not unlock" in lock(1, job_stage0=j0, validation=dict(v_pass, local=True))
    an_ok = dict(job_id='j1', verdict='PASS', local=False, final=True)
    assert "rehearsal's Stage 1 analysis does not unlock" in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                                 analysis_stage1=dict(an_ok, local=True))
    assert 'locked until Stage 1 is analysed' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                      analysis_stage1=dict(an_ok, job_id='another-job'))
    assert 'locked until Stage 1 is analysed' in lock(2, job_stage0=j0, validation=v_pass)
    assert 'locked until Stage 1 is analysed' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1)
    an_fail = dict(job_id='j1', verdict='FAIL', local=False, final=True)
    # SPEC 11.1: a PASS that is not final (made after a change) unlocks nothing; a record without the flag neither
    for v in (dict(v_pass, final=False), {kk: vv for kk, vv in v_pass.items() if kk != 'final'}):
        assert 'is not final and unlocks nothing' in lock(1, job_stage0=j0, validation=v)
        assert any('is not final' in x for x in R.lock_problems(2, dict(base, job_stage0=j0, validation=v, job_stage1=j1,
                                                                          analysis_stage1=dict(an_fail, verdict='PASS')),
                                                                   False))
    an_pass = dict(an_fail, verdict='PASS')
    assert R.lock_problems(2, dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=an_pass),
                           False) == []
    for a in (dict(an_pass, final=False), {kk: vv for kk, vv in an_pass.items() if kk != 'final'}):
        assert 'Stage 1 analysis was made after a change' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                                   analysis_stage1=a)
    # SPEC 18 (Joey, 11 December 2026: "Send it anyway"): the parameters send Stage 2 after a final Stage 1 verdict,
    # PASS or FAIL; a Stage 1 analysis without one (NO VERDICT, or no verdict) opens nothing
    assert MF.PARAMS['stage_locks']['stage2_requires_stage1_pass'] is False
    assert R.stage1_opens_stage2('PASS') and R.stage1_opens_stage2('FAIL')
    assert not any(R.stage1_opens_stage2(x) for x in ('NO VERDICT', None, '', 'pass', 'fail', 'PASS ', 'FAIL (as '
                                                                                                     'pre-registered)'))
    # an analysed FAIL unlocks (the lock check alone; the whole path is test_zzz_stage2_after_a_stage1_fail)
    assert R.lock_problems(2, dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                   analysis_stage1=an_fail), False) == []
    an_nv = dict(an_fail, verdict='NO VERDICT')
    for a in (an_nv, {kk: vv for kk, vv in an_fail.items() if kk != 'verdict'}):
        msg = lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=a)
        assert 'Stage 2 is sent only after a Stage 1 analysis that reads PASS or FAIL, and Stage 1 reads %s' % (
            a.get('verdict'),) in msg, msg
    # a FAIL that is not final (made after a change) unlocks nothing; a record without the flag neither; nor one of
    # another job; nor a rehearsal's FAIL for a device job
    for a in (dict(an_fail, final=False), {kk: vv for kk, vv in an_fail.items() if kk != 'final'}):
        assert 'Stage 1 analysis was made after a change' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                                   analysis_stage1=a)
    assert 'locked until Stage 1 is analysed' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                      analysis_stage1=dict(an_fail, job_id='another-job'))
    assert "rehearsal's Stage 1 analysis does not unlock" in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                                 analysis_stage1=dict(an_fail, local=True))
    # Stage 0 still needs its own PASS for Stage 2 (a Stage 0 FAIL ends the round)
    assert any('Stage 0 of round 2 read FAIL' in x and 'round 2 ends here and Stages 1 and 2 are not sent' in x
               for x in R.lock_problems(2, dict(base, job_stage0=j0, validation=dict(v_pass, verdict='FAIL'),
                                                job_stage1=j1, analysis_stage1=an_fail), False))
    # --continue-after-fail: in a rehearsal (local) only, Stage 2 also after a Stage 1 without a verdict; never for a
    # device job
    loc = dict(base, local=True, job_stage0=j0, validation=dict(v_pass, local=True), job_stage1=j1,
               analysis_stage1=dict(an_fail, local=True))
    assert R.lock_problems(2, loc, True) == []
    loc_nv = dict(loc, analysis_stage1=dict(an_nv, local=True))
    assert any('reads PASS or FAIL, and Stage 1 reads NO VERDICT' in x for x in R.lock_problems(2, loc_nv, True))
    assert R.lock_problems(2, loc_nv, True, allow_after_fail=True) == []
    dev_nv = dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=an_nv)
    assert any('reads PASS or FAIL, and Stage 1 reads NO VERDICT' in x for x in R.lock_problems(2, dev_nv, False,
                                                                                               allow_after_fail=True))
    # the setting of SPEC amendment 6 (Stage 2 only after a Stage 1 PASS) still works as before when it is set
    with stage2_lock(True):
        assert not R.stage1_opens_stage2('FAIL') and R.stage1_opens_stage2('PASS')
        assert 'require a Stage 1 PASS' in lock(2, job_stage0=j0, validation=v_pass, job_stage1=j1,
                                                analysis_stage1=an_fail)
        assert R.lock_problems(2, dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=an_pass),
                               False) == []
        # --continue-after-fail opens Stage 2 after a Stage 1 FAIL only in a rehearsal (local), never for a device job
        assert any('require a Stage 1 PASS' in x for x in R.lock_problems(2, loc, True))
        assert R.lock_problems(2, loc, True, allow_after_fail=True) == []
        dev = dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=an_fail)
        assert any('require a Stage 1 PASS' in x for x in R.lock_problems(2, dev, False, allow_after_fail=True))
    assert 'Stage 0 job ran on' in lock(1, job_stage0=dict(j0, lines={'A': [1, 2, 3], 'B': [4, 5, 6]}), validation=v_pass)
    assert 'this folder is a rehearsal folder' in lock(0, local=True)
    # round 2 (R8, R9, R12; stage RUN-2b): a PASS without a selection or without round 1's consequences, a Stage 0
    # job not on exactly the six candidates, a Stage 1 job not on exactly the selection: each locks
    ok2 = dict(base, job_stage0=j0, validation=v_pass, job_stage1=j1, analysis_stage1=an_pass)
    assert R.lock_problems(2, ok2, False) == []
    for v, want in ((dict(v_pass, selected_lines=['A', 'C']), 'records no selection of two candidate lines'),
                    ({kk: vv for kk, vv in v_pass.items() if kk != 'selected_lines'}, 'records no selection'),
                    (dict(v_pass, consequences=dict(v_pass['consequences'], gate_randomisation=None)),
                     "not round 1's three consequences with their values (R9)"),
                    (dict(v_pass, consequences=dict(v_pass['consequences'], stage1_variant='strict')),
                     "not round 1's three consequences with their values (R9)")):
        assert want in lock(1, job_stage0=j0, validation=v), (v, want)
        assert any(want in x for x in R.lock_problems(2, dict(ok2, validation=v), False)), v
    for pubs in (j0['pubs'][:5], j0['pubs'][::-1] + [['s0_x', 'G', 'h']], []):
        msg = lock(1, job_stage0=dict(j0, pubs=pubs), validation=v_pass)
        assert 'Stage 1 is locked: the Stage 0 job ran on lines' in msg and 'not on exactly the six pinned candidate ' \
            'lines A, B, C, D, E, F (R12)' in msg, msg
    for pubs, ran in ((j1['pubs'][:1], 'A'), ([['s1_x', 'A', 'h'], ['s1_x', 'C', 'h']], 'A and C'),
                      (j1['pubs'] + [['s1_x', 'C', 'h']], 'A and B and C')):
        assert R.lock_problems(2, dict(ok2, job_stage1=dict(j1, pubs=pubs)), False) == [
            'Stage 2 is locked: the Stage 1 job ran on lines %s, not on exactly the recorded selection, A and B (R8, '
            'R12)' % ran], pubs


# ------------------------------------------------------------------------------------------------
# (e) the circuits a job sends
# ------------------------------------------------------------------------------------------------
def export_copy(name):
    d = os.path.join(TMP_ROOT, 'exports', name)
    shutil.copytree(os.path.join(PKG, 'isa', 'fake_marrakesh'), d)
    return d


def rewrite(folder, key, new_text, fix_index=True):
    """Replace one exported file; with fix_index the index and its .sha256 are updated to match (so that only
    the later checks can catch it)."""
    stage = int(key[1])
    idx_p = os.path.join(folder, 'index_stage%d.json' % stage)
    idx = json.load(open(idx_p))
    for e in idx['circuits']:
        if '%s__%s' % (e['id'], e['layout']) == key:
            open(os.path.join(folder, e['file']), 'w', newline='\n').write(new_text)
            if fix_index:
                e['sha256'] = R.sha256_bytes(new_text.encode())
    if fix_index:
        with open(idx_p, 'w', newline='\n') as f:
            json.dump(idx, f, indent=1, sort_keys=True)
            f.write('\n')
        with open(os.path.join(folder, 'index_stage%d.sha256' % stage), 'w') as f:
            f.write('%s  index_stage%d.json\n' % (R.sha256_file(idx_p), stage))


def sent_check(folder, pinned_from=None, stage=0, lines=None, labels=R.CANDIDATES):
    _b, rec = R.export_record(pinned_from or folder)
    ids = R.stage_ids(stage)
    return refusal(lambda: R.load_sent_circuits(stage, ids, rec, R.Path(folder), 'fake_marrakesh',
                                                lines or index_lines(), labels))


def test_e_sent_circuits():
    good = os.path.join(PKG, 'isa', 'fake_marrakesh')
    assert sent_check(good) is None
    f = os.path.join(good, 'stage0', 's0_known_a__A.qasm')
    text = open(f).read()
    # a changed file, index untouched
    d = export_copy('changed')
    rewrite(d, 's0_known_a__A', text.replace('x $13;', 'x $13;\nx $13;\nx $13;'), fix_index=False)
    assert 'does not have the recorded sha256' in sent_check(d, pinned_from=good)
    # index updated to the new file: the pinned index hash catches it
    d = export_copy('reindexed')
    rewrite(d, 's0_known_a__A', text.replace('x $13;', 'x $13;\nx $13;\nx $13;'))
    assert 'the pinned hash is' in sent_check(d, pinned_from=good)
    # files and index consistent and pinned, but the circuit breaks a rule: each caught when sent
    for name, new, want in (
            ('if', text.replace('rec[0] = measure $12;', 'rec[0] = measure $12;\nif (rec[0]) {\n  x $12;\n}'),
             'control flow'),
            ('extra_cz', text.replace('cz $13, $14;', 'cz $13, $14;\ncz $13, $14;'), 'two-qubit count/depth (2, 2)'),
            ('off_line', text.replace('x $13;', 'x $13;\nx $77;'), 'outside its line'),
            # the same circuit in other bytes (a comment): what is sent must write back to the pinned bytes
            ('comment', text.replace('x $13;', 'x $13;\n// a note', 1), 'does not load back to the same circuit'),
            ('register', text.replace('bit[1] rec;', 'bit[1] rec;\nbit[1] extra;').replace(
                'rec[0] = measure $12;', 'rec[0] = measure $12;\nextra[0] = measure $12;'), 'has registers')):
        d = export_copy(name)
        rewrite(d, 's0_known_a__A', new)
        msg = sent_check(d)
        assert msg is not None and want in msg, (name, msg)
    assert 'the pinned export used lines' in sent_check(good, lines={'A': [1, 2, 3], 'B': [4, 5, 6]})
    for lab in ('B', 'F'):         # round 2: every candidate line's pinned files are checked when Stage 0 sends them
        _b, rec = R.export_record(good)
        rec['stages']['0']['files']['s0_walk_0__%s' % lab] = '0' * 64
        assert 'not its pinned' in refusal(lambda: R.load_sent_circuits(0, R.stage_ids(0), rec, R.Path(good),
                                                                        'fake_marrakesh', index_lines(), R.CANDIDATES))
    # a selection of two lines loads those two only (Stages 1 and 2 on the recorded selection, BC4)
    _b, rec = R.export_record(good)
    got = R.load_sent_circuits(1, R.stage_ids(1), rec, R.Path(good), 'fake_marrakesh', index_lines(), ['B', 'D'])
    assert [lab for _c, lab, _q, _h in got[:4]] == ['B', 'D', 'B', 'D'] and len(got) == 2 * len(R.stage_ids(1))
    assert 'is for fake_marrakesh, and this job would go to ibm_x' in refusal(
        lambda: R.load_sent_circuits(0, R.stage_ids(0), R.export_record(good)[1], R.Path(good), 'ibm_x', index_lines(),
                                     R.CANDIDATES))
    # the lines to send must be distinct lines of the folder; there is no default list of labels
    for bad in ([], ['A', 'A'], ['A', 'G']):
        assert 'are not distinct lines of this folder' in sent_check(good, labels=bad), bad
    try:
        R.load_sent_circuits(0, R.stage_ids(0), R.export_record(good)[1], R.Path(good), 'fake_marrakesh', index_lines())
        raise AssertionError('load_sent_circuits ran without the lines to send')
    except TypeError:
        pass
    assert not hasattr(R, 'LAYOUTS')


# ------------------------------------------------------------------------------------------------
# (f, g, h) the device flow end to end on stub results, the record, masking, options
# ------------------------------------------------------------------------------------------------
def run_stage(wd, svc, k, kind='primary'):
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(k, wd, kind=kind)) is None
        assert refusal(main_('fetch', '--stage', str(k), '--workdir', wd)) is None
        if k == 0:
            assert refusal(main_('validate', '--workdir', wd)) is None
        else:
            assert refusal(main_('analyze-stage%d' % k, '--workdir', wd)) is None


def test_f_device_flow():
    fresh_hw()                         # no other folder's job: the labels below read 'as pre-registered'
    wd = device_wd()
    svc = Svc()
    n0 = len(CTX['runs'])
    z0 = len(Z3_CALLS)
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'locked until Stage 1 is analysed')
    run_stage(wd, svc, 1)
    run_stage(wd, svc, 2)
    runs = CTX['runs'][n0:]
    assert [r['stage'] for r in runs] == [0, 1, 2], 'one job per stage'
    for r, n, shots in zip(runs, (96, 202, 88), (1000, 2000, 2000)):
        assert len(r['pubs']) == n and all(p[1] is None and p[2] == shots for p in r['pubs'])
        o = r['sampler'].options
        assert (o.twirling.enable_gates, o.twirling.enable_measure, o.dynamical_decoupling.enable,
                o.dynamical_decoupling.sequence_type, o.default_shots) == (True, False, True, 'XY4', shots)
        assert o.simulator.seed_simulator is None              # no simulator option on a device job
    s = R.load_session(wd)
    for k in R.STAGES:
        rec = s['job_stage%d' % k]
        for key in ('id', 'backend', 'lines', 'lines_chosen_by', 'preregistration', 'parameters_sha256', 'code_sha256',
                    'export', 'pubs', 'software', 'options', 'started_utc', 'sent_utc', 'fetched_utc', 'usage',
                    'metrics', 'plan', 'counts_sha256', 'predictions_sha256', 'repo_commit',
                    'calibration_at_submission', 'age_at_submission'):
            assert key in rec, (k, key)
        # SPEC 12.3: package-relative paths in the record
        assert rec['export']['folder'] == 'isa/fake_marrakesh' and rec['preregistration']['parameters_file'] == \
            'preregistration/parameters_su3_round2.json', (rec['export'], rec['preregistration'])
        assert rec['preregistration']['status'] == 'ADOPTED' and rec['preregistration']['problems'] == []
        assert rec['export']['index_sha256'] == R.export_record(os.path.join(PKG, 'isa', 'fake_marrakesh'))[1]['stages'][str(k)]['index_sha256']
        assert rec['usage'] == 7.5 and rec['plan']['plan'] == 'open' and rec['local'] is False
        assert rec['code_sha256']['run_su3.py'] == R.sha256_file(os.path.join(PKG, 'code', 'run_su3.py'))
        assert 'instance' not in rec and CRN not in json.dumps(rec['metrics']) and R.MASK in json.dumps(rec['metrics'])
        # round 2 (R5, R8, BC4): Stage 0 on the six candidates, Stages 1 and 2 on the recorded selection (A, B here)
        assert all(len(p) == 3 for p in rec['pubs']) and R.pub_labels(rec) == (list('ABCDEF') if k == 0 else ['A', 'B'])
        assert rec['lines'] == index_lines()                          # the job's 'lines' stays the whole pinned pool
        assert sorted(rec['calibration_at_submission']['lines']) == (list('ABCDEF') if k == 0 else ['A', 'B'])
        assert len(rec['calibration_at_submission']['qubits']) == (18 if k == 0 else 6)
        assert (rec['whole_round_estimate'] is not None) == (k == 0)
    assert s['validation']['verdict'] == 'PASS' and s['validation']['deviations'] == []
    v = s['validation']
    assert v['selected_lines'] == ['A', 'B'] and v['n_passed'] == 6 and v['n_candidates'] == 6 and v['data_set_ok']
    assert v['consequences'] == dict(stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on',
                                     selected_lines=['A', 'B'])
    assert [x['label'] for x in v['candidates']] == list('ABCDEF') and all(x['passes'] for x in v['candidates'])
    assert s['job_stage0']['whole_round_estimate']['checked'] is True
    assert abs(s['job_stage0']['whole_round_estimate']['with_margin_s'] - 368.1) < 1e-6
    d0 = json.load(open(os.path.join(wd, 'stage0', 'counts.json')))
    assert list(d0['layouts']) == list('ABCDEF') and all(d0['layouts'][lab]['physical_qubits'] == index_lines()[lab]
                                                         for lab in 'ABCDEF')
    r0 = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert r0['round'] == 2 and r0['selected_lines'] == ['A', 'B'] and r0['params']['shots_sent_per_circuit'] == 1000
    assert [c['label'] for c in r0['params']['candidates']] == list('ABCDEF')
    # R16: the head of every result text: round 2's title, round 1's result, the lines the job ran on, the label
    for k in R.STAGES:
        head = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read().split('\n')
        assert head[0] == 'SU(3) one-plaquette device test, round 2 -- Stage %d' % k, head[:3]
        assert head[1] == 'round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; Stages 1 ' \
                          'and 2 not sent', head[:3]
        labs = 'ABCDEF' if k == 0 else 'AB'
        assert ('lines %s (' % '  '.join('%s %s' % (lab, index_lines()[lab]) for lab in labs)) in head[3], head[3]
        assert head[4] == 'VERDICT: PASS (as pre-registered), round 2, a new attempt after round 1\'s Stage 0 FAIL (job ' \
                          'dcemp4torb1c738u539g, 12 December 2026)', head[4]
        assert ('\n\nSU(3) one-plaquette device test, round 2 -- Stage %d analysis' % k) in '\n'.join(head)
    # SPEC 13.4: a clean account: the look at the whole job list was read and shows nothing unrecorded
    assert s['ledger']['read'] is True and s['ledger']['unrecorded'] == [], s['ledger']
    assert s['job_stage0']['export']['lines_chosen_by'] == 'ranking'                  # SPEC 13.3, from the index
    # SPEC 11.1: the records hold the deviations with their kinds, the hashes at that moment and the final flag
    for key in ('validation', 'analysis_stage1'):
        r = s[key]
        assert r['final'] is True and r['deviation_records'] == [] and r['deviations'] == [], (key, r)
        assert r['code_sha256'] == R.code_hashes() and r['predictions_sha256'] == R.prediction_hashes()
        assert R.UTC_RE.fullmatch(r['at'])
    # SPEC amendment 7: a Z3 comparison per stage, and the joint one once Stage 2 is analysed after Stage 1
    assert Z3_CALLS[z0:] == [1, 2, 'both'], Z3_CALLS[z0:]
    joint = json.load(open(os.path.join(wd, 'z3_joint_comparison.json')))
    assert joint['stage'] == 'both' and json.load(open(os.path.join(wd, 'stage2', 'result.json')))['z3_joint_comparison'] == joint
    for k in (1, 2):
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        assert res['verdict'] == 'PASS' and res['verdict_label'] == ('PASS (as pre-registered)' + R2), res['verdict_label']
        assert res['runner']['deviations'] == []
        txt = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
        assert ('VERDICT: PASS (as pre-registered)' + R2) in txt
        data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
        assert data['format'] == 'su3-counts-1' and list(data['layouts']) == ['A', 'B']
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'already records a Stage 1 job')
        refused_with(lambda: R.fetch(1, wd), 'were fetched already')
        # (SPEC 14.1: no refusal any more; Stage 0 is not analysed again, only the labels follow the job list)
        v_before = R.load_session(wd)['validation']
        assert refusal(main_('validate', '--workdir', wd)) is None and 'Stage 0 is not analysed again' in LAST_OUT[0]
        assert R.load_session(wd)['validation'] == v_before
        refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd), 'cannot change')
        assert refusal(main_('status', '--workdir', wd)) is None
    # a change after the submission relabels the analysis (changed in the review-1 fix round, SPEC 11.1: the changed
    # run writes result.changed-<UTC>.json and .txt; result.json and result.txt of the run before stay as they were)
    first = open(os.path.join(wd, 'stage1', 'result.json'), 'rb').read()
    with edited('code/su3models.py', open(os.path.join(PKG, 'code', 'su3models.py'), 'rb').read() + b'\n# later\n'):
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
        changed = glob.glob(os.path.join(wd, 'stage1', 'result.changed-*.json'))
        assert len(changed) == 1 and os.path.exists(changed[0][:-5] + '.txt'), changed
        res = json.load(open(changed[0]))
        assert res['verdict_label'] == ('PASS (NOT as pre-registered)' + R2) and res['runner']['final'] is False
        assert any('code changed since the submission: su3models.py' in d for d in res['runner']['deviations'])
        assert {'kind': 'code_changed', 'text': 'code changed since the submission: su3models.py'} in \
            res['runner']['deviation_records']
        assert open(os.path.join(wd, 'stage1', 'result.json'), 'rb').read() == first
        assert ('VERDICT: PASS (as pre-registered)' + R2) in open(os.path.join(wd, 'stage1', 'result.txt')).read()
        # Stage 2 the same, and the joint Z3 comparison of the run before stays (a mark shows any rewrite)
        zp = os.path.join(wd, 'z3_joint_comparison.json')
        open(zp, 'w').write('{"mark": "written by the run before"}\n')
        first2 = open(os.path.join(wd, 'stage2', 'result.json'), 'rb').read()
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage2', '--workdir', wd)) is None
        assert json.load(open(zp)) == {'mark': 'written by the run before'}
        assert open(os.path.join(wd, 'stage2', 'result.json'), 'rb').read() == first2
        assert len(glob.glob(os.path.join(wd, 'z3_joint_comparison.changed-*.json'))) == 1
        assert len(glob.glob(os.path.join(wd, 'stage2', 'result.changed-*.json'))) == 1
    # a hand-chosen line is labelled as well (the same session, with the record edited to say so)
    s = R.load_session(wd)
    s['job_stage2']['lines_chosen_by'] = 'hand (deviation)'
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage2', '--workdir', wd)) is None
    # attack round 1, A9: Stage 2's final result stands, so this run writes nothing and says so (it shows the deviation)
    assert 'NOTHING WAS WRITTEN' in LAST_OUT[0] and '  deviation: lines chosen by hand, not by the ranking' in \
        LAST_OUT[0], LAST_OUT[0]
    os.remove(os.path.join(wd, 'stage2', 'result.json'))         # a missing result.json is written again
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage2', '--workdir', wd)) is None
    res = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert 'NOT as pre-registered' in res['verdict_label'] and 'lines chosen by hand, not by the ranking' in res['runner']['deviations']
    # changed counts are refused
    p = os.path.join(wd, 'stage2', 'counts.json')
    open(p, 'a').write(' ')
    refused_with(main_('analyze-stage2', '--workdir', wd), 'differs from the counts fetched')


class ShortOne(StubJob):
    """A result in which one pub (circuit cid on line lab) came back with one run fewer than sent."""
    target = ('s0_walk_0', 'E')

    def result(self):
        return results(ideal_pub(cid, self.stage, self.shots - (1 if (cid, lab) == self.target else 0))
                       for cid, lab, _h in self.meta)


def test_f_fetch_checks():
    """R10 (round 2): a Stage 0 result that fetch refuses (a pub missing, a circuit with fewer runs than sent) leaves Stage
    0 NO VERDICT for all candidates: recorded, never fetched again, never validated, Stage 0 not sent again, Stage 1
    locked, status says so (changed from round 1's test, where fetch could be run again on the same job: R10 makes the
    refusal final, so each case has its own folder).  A job ended without results frees the stage; more runs than sent
    are used."""
    svc = Svc()

    def sent_folder():
        wd = device_wd()
        with stubs(svc=svc, wd=wd):
            assert refusal(lambda: R.submit_stage(0, wd)) is None
        jid = R._job(R.load_session(wd), 0)['id']
        return wd, jid, svc.made[jid]
    for case in ('missing', 'short'):
        wd, jid, good = sent_folder()
        if case == 'missing':
            svc.made[jid] = StubJob(jid, good.meta[:-1], 0, 1000)
            want = 'returned 95 results'
        else:
            svc.made[jid] = ShortOne(jid, good.meta, 0, 1000)
            want = 's0_walk_0__E returned 999 shots, the job sent 1000'
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.fetch(0, wd), want)
        assert 'Stage 0 reads NO VERDICT for all 6 candidate lines (R10)' in msg and 'Stage 0 is not sent again' in msg
        assert 'look-again' in msg, msg
        rec = R._job(R.load_session(wd), 0)
        assert want in rec['counts_refused'][0]['why'] and not rec.get('counts_sha256') and rec['raw_result_sha256']
        assert not os.path.exists(os.path.join(wd, 'stage0', 'counts.json'))
        svc.made[jid] = good                     # even a whole result now: the refusal stands
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.fetch(0, wd), 'was refused at the fetch of')
            refused_with(lambda: R.submit_stage(0, wd), 'already records a Stage 0 job')
            for argv in (('validate',), ('analyze-stage0',)):
                m = refused_with(main_(*argv, '--workdir', wd), 'NO VERDICT for all 6 candidate lines (R10)')
                assert 'fetch refused the result of job %s' % jid in m, m
            # attack round 1, A12: the refusal says that round 2 ended at Stage 0
            refused_with(lambda: R.submit_stage(1, wd), 'Stage 0 of round 2 reads NO VERDICT (fetch refused the result')
            assert refusal(main_('status', '--workdir', wd)) is None
        assert 'Stage 0: job %s sent' % jid in LAST_OUT[0] and 'fetch refused the result: NO VERDICT for all ' \
            'candidates, round 2 ends (R10)' in LAST_OUT[0], LAST_OUT[0]
        assert LAST_OUT[0].splitlines()[0].startswith('round 1: Stage 0 FAIL (as pre-registered)')
        s = R.load_session(wd)
        assert not s.get('validation') and len(s['job_stage0']['counts_refused']) == 1
    wd, jid, good = sent_folder()

    class Failed(StubJob):
        def result(self):
            raise RuntimeError('job failed: ' + CRN)

        def status(self):
            return 'ERROR'
    svc.made[jid] = Failed(jid, good.meta, 0, 1000)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.fetch(0, wd), 'ended without results')
    # (changed in the review-1 fix round, SPEC 11.3: the record moves to ended_stage0, its error text masked)
    s = R.load_session(wd)
    assert not R._job(s, 0) and s['ended_stage0'][0]['id'] == jid
    assert CRN not in json.dumps(s['ended_stage0'][0].get('error', '')) and R.MASK in s['ended_stage0'][0]['error']
    assert not os.path.exists(os.path.join(wd, 'stage0', 'counts.json')) and CRN not in msg
    # R10: a job ended without results may be sent again in the same folder, on the same six candidates
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    again = R._job(R.load_session(wd), 0)
    assert again['id'] != jid and R.pub_labels(again) == list('ABCDEF') and len(again['pubs']) == 96
    # more shots than sent (the sampler rounding up to whole randomisations: 1000 -> 1024) are accepted and recorded
    wd2 = device_wd()
    with stubs(svc=svc, wd=wd2):
        assert refusal(lambda: R.submit_stage(0, wd2)) is None
    jid2 = R._job(R.load_session(wd2), 0)['id']
    svc.made[jid2] = StubJob(jid2, svc.made[jid2].meta, 0, 1024)
    with stubs(svc=svc, wd=wd2):
        assert refusal(lambda: R.fetch(0, wd2)) is None
    data = json.load(open(os.path.join(wd2, 'stage0', 'counts.json')))
    assert data['returned_shots']['min'] == data['returned_shots']['max'] == 1024
    assert data['returned_shots']['sent_per_pub'] == 1000
    assert all(sum(v.values()) == 1024 for lab in 'ABCDEF' for v in data['layouts'][lab]['counts'].values())
    with stubs(svc=svc, wd=wd2):
        assert refusal(main_('validate', '--workdir', wd2)) is None     # more runs than sent are used (R6, R10)
    assert R.load_session(wd2)['validation']['selected_lines'] == ['A', 'B']


def test_g_masking_and_save_account():
    # a service error that names the instance: the message and the console are masked
    wd = device_wd()
    with stubs(svc=Svc(backend_error='instance %s has no backend fake_marrakesh' % CRN), wd=wd):
        msg = refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
    assert msg is not None and CRN not in msg and R.MASK in msg, msg
    assert R.mask('a %s b' % OTHER) == 'a %s b' % R.MASK
    # save-account: hidden prompts, the key only through the service's save call, no instance there
    calls = []
    real_save, real_hidden = QIR.QiskitRuntimeService.save_account, R._hidden
    answers = []
    prompts = []

    def save_stub(**kw):
        um = os.umask(0)                       # the umask in force during the save call
        os.umask(um)
        calls.append(dict(kw, umask_during_save=um))

    def hidden_stub(prompt):
        prompts.append(prompt)
        return answers.pop(0)
    QIR.QiskitRuntimeService.save_account = staticmethod(save_stub)
    R._hidden = hidden_stub
    try:
        wd = device_wd(session={})
        answers[:] = [TOKEN, CRN]
        umask_before = os.umask(0o022)
        os.umask(umask_before)
        with stubs(svc=None, wd=wd):
            assert refusal(main_('save-account', '--workdir', wd)) is None
        assert calls and calls[-1]['token'] == TOKEN and 'instance' not in calls[-1], calls
        assert R.load_session(wd)['instance'] == CRN
        # first-contact review, finding 13: the account file is written under umask 077 (restored afterwards), and the
        # prompt says that the default account entry is replaced; runner-guards finding 11: the key is masked
        assert calls[-1].pop('umask_during_save') == 0o077 and os.umask(umask_before) == umask_before, calls
        assert 'REPLACED' in prompts[0] and 'default account entry' in prompts[0], prompts
        assert TOKEN not in R.mask('a library error quoting %s' % TOKEN) and R.MASK in R.mask(TOKEN)
        answers[:] = [TOKEN, CRN]
        with stubs(svc=None, wd=wd, tty=False):
            refused_with(main_('save-account', '--workdir', wd), 'typed at a terminal')
        os.environ['QISKIT_IBM_TOKEN'] = 'x'
        try:
            with stubs(svc=None, wd=wd):
                refused_with(main_('save-account', '--workdir', wd), 'QISKIT_IBM_TOKEN')
        finally:
            del os.environ['QISKIT_IBM_TOKEN']
        answers[:] = [TOKEN, 'not-a-crn']
        with stubs(svc=None, wd=wd):
            refused_with(main_('save-account', '--workdir', wd), 'must start with crn:')
        with edited('.gitignore', b'__pycache__/\n', commit=True):
            answers[:] = [TOKEN, CRN]
            with stubs(svc=None, wd=wd):
                refused_with(main_('save-account', '--workdir', wd), 'is not ignored by git')
        answers[:] = [OTHER]
        wd2 = device_wd(session={})
        with stubs(svc=None, wd=wd2):
            assert refusal(main_('pin-instance', '--workdir', wd2)) is None
        assert R.load_session(wd2)['instance'] == OTHER and len(calls) == 1 and len(prompts) == 5
        refused_with(main_('save-account', '--workdir', os.path.join(TMP_ROOT, 'outside')), 'works in hardware_run/')
    finally:
        QIR.QiskitRuntimeService.save_account, R._hidden = real_save, real_hidden
    assert not os.path.exists(os.path.join(os.environ['HOME'], '.qiskit'))


def test_g_write_masks():
    R.require_pinned({'instance': CRN})
    p = os.path.join(TMP_ROOT, 'masked', 'x.json')
    R.write_json(p, {'note': 'instance %s' % CRN, 'id': CRN.split(':')[-3]})
    R.write_text(p[:-5] + '.txt', 'instance %s\n' % CRN)
    for f in (p, p[:-5] + '.txt'):
        b = open(f).read()
        assert CRN not in b and 'feedface-1234' not in b and R.MASK in b, b


def test_g_rehearsal_refuses_hardware_run():
    hw = os.path.join(PKG, 'hardware_run', 'rehearse-here')
    refused_with(main_('rehearse', '--fake', 'FakeMarrakesh', '--workdir', hw), 'may not write into hardware_run')
    assert not os.path.exists(hw)
    refused_with(main_('export-isa', '--fake', 'FakeMarrakesh', '--out', os.path.join(PKG, 'hardware_run', 'x')),
                 'may not write under hardware_run')


def test_h_options():
    o_on = R.make_sampler('primary', BE, True, 2000)
    o_off = R.make_sampler('primary', BE, False, 2000)
    assert o_on[1]['gate_twirling'] is True and o_off[1]['gate_twirling'] is False
    for rec in (o_on[1], o_off[1]):
        assert (rec['measure_twirling'], rec['dynamical_decoupling'], rec['dd_sequence'], rec['default_shots']) == (
            False, True, 'XY4', 2000) and rec['sampler'] == 'qiskit_ibm_runtime.SamplerV2'
    real = QIR.SamplerV2
    QIR.SamplerV2 = DeafSampler
    try:
        refused_with(lambda: R.make_sampler('primary', BE, True, 2000), 'options read back as')
    finally:
        QIR.SamplerV2 = real
    # Stage 0 said: gate randomisation off, recorded variants, looked arms dropped -> the jobs follow it (changed in the
    # third fix round, SPEC 13.1: the consequences come from Stage 0 counts that give them, not from an edited record)
    wd = device_wd()
    svc = Svc()
    submit_fetch(wd, svc, 0, ConsequenceJob)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    v = R.load_session(wd)['validation']
    # round 2 (the owner's answer O2, R6, R9): the check of a line is round 1's Stage 0 rule on that line alone, which
    # the poor looks and the failing known-answer circuits do not fail, so every candidate passes, A and B are used, and
    # round 1's three consequences, computed on A and B, follow them (the review's older plan, "such a line is not used",
    # was the strict variant the owner did not choose)
    assert v['verdict'] == 'PASS' and v['consequences'] == dict(stage1_variant='recorded', stage2_looked_arms='dropped',
                                                                gate_randomisation='off', selected_lines=['A', 'B']), v
    assert v['n_passed'] == 6 and v['selected_lines'] == ['A', 'B']
    n0 = len(CTX['runs'])
    run_stage(wd, svc, 1)
    run_stage(wd, svc, 2)
    r1, r2 = CTX['runs'][n0:]
    assert r1['sampler'].options.twirling.enable_gates is False and r2['sampler'].options.twirling.enable_gates is False
    s = R.load_session(wd)
    assert len(r1['pubs']) == 206 and s['job_stage1']['variant'] == 'recorded'
    assert len(r2['pubs']) == 88 - 2 * 10 and s['job_stage2']['dropped_arms'] == ['M', 'T']
    res = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res['verdict'] == 'NO VERDICT', res['verdict']


# ------------------------------------------------------------------------------------------------
# (i) SPEC 11.1: the locks use the analysis as pre-registered; records, re-runs and carried deviations
# ------------------------------------------------------------------------------------------------
def swap_job(svc, wd, k, cls, **kw):
    jid = R._job(R.load_session(wd), k)['id']
    j = svc.made[jid]
    svc.made[jid] = cls(j.jid, j.meta, j.stage, j.shots, **kw)
    return jid


def submit_fetch(wd, svc, k, job_cls=None, kind='primary'):
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(k, wd, kind=kind)) is None
        if job_cls is not None:
            swap_job(svc, wd, k, job_cls)
        assert refusal(main_('fetch', '--stage', str(k), '--workdir', wd)) is None


@contextlib.contextmanager
def analysis_edited(force_verdict='PASS'):
    """The reviewer's attack: su3analysis.py edited on disk (not committed) and, in memory, a rule that passes."""
    p = os.path.join(PKG, 'code', 'su3analysis.py')
    orig = open(p, 'rb').read()
    real = A.analyze_stage

    def loose(k, data, predictions=None, params=None):
        res = real(k, data, predictions=predictions, params=params)
        res['verdict'] = force_verdict
        return res
    open(p, 'ab').write(b'\n# local edit: a looser rule\n')
    A.analyze_stage = loose
    try:
        yield
    finally:
        A.analyze_stage = real
        open(p, 'wb').write(orig)


def test_i_lock_bypass_by_reanalysis():
    fresh_hw()
    svc = Svc()
    # Stage 0: a validation made after a change is recorded as not final and unlocks nothing; result.json is not
    # written by it; a later run with the files as sent replaces it (final), and then a final record stands
    wd = device_wd()
    submit_fetch(wd, svc, 0, FailJob)
    with analysis_edited():
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('validate', '--workdir', wd)) is None
    v = R.load_session(wd)['validation']
    assert v['verdict'] == 'PASS' and v['final'] is False and 'NOT as pre-registered' in v['label']
    assert any(d['kind'] == 'code_changed' for d in v['deviation_records'])
    assert not os.path.exists(os.path.join(wd, 'stage0', 'result.json'))
    assert len(glob.glob(os.path.join(wd, 'stage0', 'result.changed-*.json'))) == 1
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'is not final and unlocks nothing')
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    v = R.load_session(wd)['validation']
    assert v['verdict'] == 'FAIL' and v['final'] is True and 'replaces the earlier record' in LAST_OUT[0], LAST_OUT[0]
    assert json.load(open(os.path.join(wd, 'stage0', 'result.json')))['verdict'] == 'FAIL'
    with analysis_edited():
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('validate', '--workdir', wd)) is None
    v2 = R.load_session(wd)['validation']
    assert v2 == v, 'a final record was replaced'
    assert json.load(open(os.path.join(wd, 'stage0', 'result.json')))['verdict'] == 'FAIL'
    assert len(glob.glob(os.path.join(wd, 'stage0', 'result.changed-*.json'))) == 2
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'Stage 0 of round 2 read FAIL')     # attack round 1, A12
    # Stage 1: the reviewer's sequence (FAIL, edited re-analysis, revert) no longer unlocks Stage 2
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    submit_fetch(wd, svc, 1, FailJob)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['verdict'] == 'FAIL' and a1['final'] is True
    first = open(os.path.join(wd, 'stage1', 'result.json'), 'rb').read()
    with analysis_edited():
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    assert R.load_session(wd)['analysis_stage1'] == a1
    assert open(os.path.join(wd, 'stage1', 'result.json'), 'rb').read() == first
    ch = json.load(open(glob.glob(os.path.join(wd, 'stage1', 'result.changed-*.json'))[0]))
    assert ch['verdict_label'] == ('PASS (NOT as pre-registered)' + R2) and ch['runner']['final'] is False
    # SPEC 18: the final record still reads FAIL; under the setting of SPEC amendment 6 it keeps Stage 2 locked; under
    # the package's setting a final FAIL opens Stage 2 (the whole path: test_zzz_stage2_after_a_stage1_fail)
    assert R.load_session(wd)['analysis_stage1'] == a1
    with stage2_lock(True):
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(2, wd), 'require a Stage 1 PASS')
    assert R.lock_problems(2, R.load_session(wd), False) == []
    # a run with no change rewrites result.json with the same numbers (the bootstrap seed is fixed), and the final
    # record is not replaced even by a run with no change (its time is set to a mark that a replacement would lose)
    s = R.load_session(wd)
    s['analysis_stage1']['at'] = '2000-01-01T00:00:00Z'
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    assert R.load_session(wd)['analysis_stage1']['at'] == '2000-01-01T00:00:00Z'
    assert 'a final record is never replaced' in LAST_OUT[0], LAST_OUT[0]
    r_again = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    r_first = json.loads(first)
    for r in (r_again, r_first):
        r['runner'].pop('analysed_utc')
    assert r_again == r_first
    # the first analysis already after a change: recorded, not final, Stage 2 stays locked
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    submit_fetch(wd, svc, 1, FailJob)
    with analysis_edited():
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['verdict'] == 'PASS' and a1['final'] is False
    assert not os.path.exists(os.path.join(wd, 'stage1', 'result.json'))
    # a second run after a change replaces nothing (the mark on the first record stays)
    s = R.load_session(wd)
    s['analysis_stage1']['at'] = '2000-01-01T00:00:00Z'
    R.save_session(wd, s)
    with analysis_edited():
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    assert R.load_session(wd)['analysis_stage1']['at'] == '2000-01-01T00:00:00Z'
    assert 'a run after a change replaces nothing' in LAST_OUT[0], LAST_OUT[0]
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 1 analysis was made after a change')
        assert refusal(main_('status', '--workdir', wd)) is None


def test_i_carried_deviations_and_found_job():
    """SPEC 11.4 and 11.1: a job created in the account although the answer was lost keeps the marker (the look finds
    it); resolve-pending records it; its validation (a non-change deviation) is final and unlocks Stage 1, which
    carries that deviation; Stage 2 carries it too, once."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    jid = [j for j in svc.made][-1]
    assert 'shows 1 job(s) on fake_marrakesh since' in msg and jid in msg and 'the pending marker stays' in msg, msg
    s = R.load_session(wd)
    assert R._pending(s, 0) and not s.get('refused_stage0') and not s.get('not_sent_stage0')
    age_marker(wd, 0)                    # SPEC 12.5: --none waits one minute after the marker
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'was never recorded as sent')
        refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'shows 1 job(s)')
        assert refusal(main_('resolve-pending', '--stage', '0', '--id', jid, '--workdir', wd)) is None
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
        assert refusal(main_('validate', '--workdir', wd)) is None
    v = R.load_session(wd)['validation']
    hand = 'the job id was recorded by hand after an interrupted submission (resolve-pending)'
    assert v['verdict'] == 'PASS' and v['final'] is True and v['deviations'] == [hand]
    assert v['deviation_records'] == [{'kind': 'resolve_pending', 'text': hand}]
    run_stage(wd, svc, 1)
    res1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    carried = 'the Stage 0 validation that unlocked this stage was NOT as pre-registered: ' + hand
    assert res1['runner']['deviations'] == [carried] and res1['verdict_label'] == ('PASS (NOT as pre-registered)' + R2)
    assert res1['runner']['deviation_records'] == [{'kind': 'unlocked_by', 'text': carried}]
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['final'] is True and a1['deviations'] == [carried]
    run_stage(wd, svc, 2)
    res2 = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res2['runner']['deviations'] == [carried], res2['runner']['deviations']


# ------------------------------------------------------------------------------------------------
# (j) SPEC 11.2: which job counts (other folders below hardware_run/)
# ------------------------------------------------------------------------------------------------
def test_j_other_folders():
    fresh_hw()
    svc = Svc()
    x = device_wd()
    submit_fetch(x, svc, 0)
    with stubs(svc=svc, wd=x):
        assert refusal(main_('validate', '--workdir', x)) is None
    submit_fetch(x, svc, 1, FailJob)
    with stubs(svc=svc, wd=x):
        assert refusal(main_('analyze-stage1', '--workdir', x)) is None
    assert R.load_session(x)['analysis_stage1']['verdict'] == 'FAIL'
    # a second folder: the confirmation screen says so before yes, and the job record keeps the folder names
    y = device_wd()
    with stubs(svc=svc, wd=y):
        assert refusal(lambda: R.submit_stage(0, y)) is None
    shown = LAST_OUT[0]
    note = 'not the first attempt of Stage 0: 1 earlier under hardware_run/ (%s)' % folder_name(x)
    assert note in shown and shown.index(note) < shown.index('type yes'), shown
    assert R._job(R.load_session(y), 0)['earlier_attempts'] == [folder_name(x)]
    assert json.load(open(os.path.join(y, 'stage0', 'job_record.json')))['earlier_attempts'] == [folder_name(x)]
    with stubs(svc=svc, wd=y):
        assert refusal(main_('fetch', '--stage', '0', '--workdir', y)) is None
        assert refusal(main_('validate', '--workdir', y)) is None
    v = R.load_session(y)['validation']
    assert v['deviations'] == [note] and v['final'] is True and v['verdict'] == 'PASS'
    run_stage(y, svc, 1)
    res = json.load(open(os.path.join(y, 'stage1', 'result.json')))
    note1 = 'not the first attempt of Stage 1: 1 earlier under hardware_run/ (%s)' % folder_name(x)
    assert res['verdict_label'] == ('PASS (NOT as pre-registered)' + R2) and note1 in res['runner']['deviations']
    assert {'kind': 'not_first_attempt', 'text': note1} in res['runner']['deviation_records']
    # a folder that is not counted at submission (deleted since) still counts from the record at analysis
    s = R.load_session(y)
    s['job_stage1']['earlier_attempts'] = ['gone-since']
    R.save_session(y, s)
    note2 = 'not the first attempt of Stage 1: 2 earlier under hardware_run/ (%s)' % ', '.join(
        sorted(['gone-since', folder_name(x)]))
    with stubs(svc=svc, wd=y):
        assert refusal(main_('analyze-stage1', '--workdir', y)) is None
    # attack round 1, A9: the final record stands, so this run writes nothing and says so; it shows the deviation
    assert 'NOTHING WAS WRITTEN' in LAST_OUT[0] and '  deviation: ' + note2 in LAST_OUT[0], LAST_OUT[0]
    os.remove(os.path.join(y, 'stage1', 'result.json'))          # a missing result.json is written again
    with stubs(svc=svc, wd=y):
        assert refusal(main_('analyze-stage1', '--workdir', y)) is None
    res = json.load(open(os.path.join(y, 'stage1', 'result.json')))
    assert 'not the first attempt of Stage 1: 2 earlier under hardware_run/ (%s)' % ', '.join(
        sorted(['gone-since', folder_name(x)])) in \
        res['runner']['deviations'], res['runner']['deviations']
    # what counts and what does not
    hw = os.path.join(PKG, 'hardware_run')
    base = dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), local=False)
    os.makedirs(os.path.join(hw, 'unreadable'))
    open(os.path.join(hw, 'unreadable', R.SESSION), 'w').write('{"instance": "%s", "job_stage1": ' % CRN)
    R.save_session(os.path.join(hw, 'rehearsal-like'), dict(base, local=True, job_stage1=dict(id='r', sent_utc='2000-01-01T00:00:00Z')))
    R.save_session(os.path.join(hw, 'ended-only'), dict(base, ended_stage1=[dict(id='e', sent_utc='2000-01-01T00:00:00Z')]))
    R.save_session(os.path.join(hw, 'later'), dict(base, job_stage1=dict(id='l', sent_utc='2099-01-01T00:00:00Z')))
    R.save_session(os.path.join(hw, 'no-time'), dict(base, job_stage1=dict(id='n', sent_utc='yesterday')))
    R.save_session(os.path.join(hw, 'pending'), dict(base, job_stage1_pending=dict(started_utc='2000-01-01T00:00:00Z')))
    R.save_session(os.path.join(hw, 'deep', 'er'), dict(base, job_stage1=dict(id='d', sent_utc='2000-01-01T00:00:00Z')))
    ref = '2098-01-01T00:00:00Z'                 # after every job of this run, before the folder 'later'
    # check round 2, R1 (this case pinned the opposite before): the session that says it is a rehearsal (local) lies
    # under hardware_run/, where the runner never writes one, so it is judged by the rule of a device session and counts
    got = R.earlier_attempts(1, y, ref)
    assert got == sorted(['deep/er', folder_name(x), 'no-time', 'pending', 'rehearsal-like', 'unreadable']), got
    assert 'later' in R.earlier_attempts(1, y, None) and 'later' in R.earlier_attempts(1, y, '2099-01-01T00:00:00Z')
    got = R.earlier_attempts(1, x, ref)
    assert got == sorted(['deep/er', folder_name(y), 'no-time', 'pending', 'rehearsal-like', 'unreadable']), got
    assert R.earlier_attempts(1, x, '2000-01-01T00:00:00Z') == sorted(['deep/er', 'no-time', 'pending', 'rehearsal-like',
                                                                       'unreadable'])
    assert 'ended-only' not in R.earlier_attempts(1, y, None)
    # the session contents of other folders are never printed: only names reach the console
    with stubs(svc=svc, wd=y):
        refusal(main_('analyze-stage1', '--workdir', y))
    assert 'unreadable' in LAST_OUT[0] and '"job_stage1"' not in LAST_OUT[0], LAST_OUT[0]
    fresh_hw()


def test_j_hardware_run_itself():
    """SPEC 11.2: a session in hardware_run/ itself (README_RUN's default folder) is named in words, not as '.', on the
    confirmation screen, in the job record and in the deviation text."""
    fresh_hw()
    svc = Svc()
    hw = os.path.join(PKG, 'hardware_run')
    os.makedirs(hw, exist_ok=True)
    R.save_session(hw, dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), local=False,
                            job_stage0=dict(id='h', sent_utc='2000-01-01T00:00:00Z')))
    y = device_wd()
    assert folder_name(hw) == R.HW_ITSELF == 'hardware_run/ itself'
    assert R.earlier_attempts(0, y) == [R.HW_ITSELF], R.earlier_attempts(0, y)
    with stubs(svc=svc, wd=y):
        assert refusal(lambda: R.submit_stage(0, y)) is None
    shown = LAST_OUT[0]
    note = 'not the first attempt of Stage 0: 1 earlier under hardware_run/ (hardware_run/ itself)'
    assert note in shown and shown.index(note) < shown.index('type yes'), shown
    assert '(.)' not in shown, shown
    assert R._job(R.load_session(y), 0)['earlier_attempts'] == [R.HW_ITSELF]
    with stubs(svc=svc, wd=y):
        assert refusal(main_('fetch', '--stage', '0', '--workdir', y)) is None
        assert refusal(main_('validate', '--workdir', y)) is None
    v = R.load_session(y)['validation']
    assert v['deviations'] == [note], v['deviations']
    os.remove(os.path.join(hw, R.SESSION))
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (k) SPEC 11.3: a job that ended without results
# ------------------------------------------------------------------------------------------------
def test_k_ended_job_frees_the_stage():
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        jid = swap_job(svc, wd, 0, EndedJob)
        msg = refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'ended without results')
    assert 'Stage 0 is free again' in msg and '--sampler fallback' in msg and CRN not in msg, msg
    s = R.load_session(wd)
    e = s['ended_stage0'][0]
    assert not R._job(s, 0) and e['id'] == jid and e['status_word'] == 'ERROR' and e['status'] == 'JobStatus.ERROR'
    assert e['pubs'] and e['options']['kind'] == 'primary' and R.MASK in e['error'] and e['ended_utc']
    assert json.load(open(os.path.join(wd, 'stage0', 'ended_jobs.json')))[0]['id'] == jid
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('status', '--workdir', wd)) is None
        shown = LAST_OUT[0]
        refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd), 'cannot change')
    assert 'ended without results: job %s (JobStatus.ERROR), sampler primary' % jid in shown, shown
    # an ended job does not count as an earlier attempt in another folder
    assert R.earlier_attempts(0, os.path.join(PKG, 'hardware_run', 'other')) == []
    # the fallback is allowed after a primary job that ended in ERROR, in the same folder
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd, kind='fallback')) is None
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
        assert refusal(main_('validate', '--workdir', wd)) is None
    rec = R._job(R.load_session(wd), 0)
    assert rec['options']['kind'] == 'fallback' and rec['ended_before'][0]['id'] == jid
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['runner']['deviations'] == [] and res['verdict_label'] == ('PASS (as pre-registered)' + R2)
    assert any('ended without results: job %s' % jid in i for i in res['runner']['information'])
    txt = open(os.path.join(wd, 'stage0', 'result.txt')).read()
    assert 'information (not deviations):' in txt and jid in txt
    # CANCELLED frees the stage, but does not open the fallback; the primary may be sent again
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        EndedJob.status_text = 'CANCELLED'
        try:
            swap_job(svc, wd, 0, EndedJob)
            msg = refused_with(lambda: R.fetch(0, wd), 'ended without results')
        finally:
            EndedJob.status_text = 'JobStatus.ERROR'
        assert '--sampler fallback' not in msg
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'only after the primary sampler')
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    s = R.load_session(wd)
    assert s['ended_stage0'][0]['status_word'] == 'CANCELLED' and R._job(s, 0)
    # SPEC 12.12 (runner re-attack, finding 12): only the exact status words count, read as the first word
    for st, want in (('JobStatus.ERROR', 'ERROR'), ('ERROR', 'ERROR'), ('error', 'ERROR'), ('Failed', 'FAILED'),
                     ('CANCELLED - RAN TOO LONG', 'CANCELLED'), ('JobStatus.CANCELLED', 'CANCELLED'),
                     ('ERRORED_TRANSIENT', None), ('FAILEDX', None), ('DONE', None), ('RUNNING', None), ('', None)):
        assert R.ended_word(st) == want, (st, R.ended_word(st))
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        EndedJob.status_text = 'ERRORED_TRANSIENT'
        try:
            swap_job(svc, wd, 0, EndedJob)
            msg = refused_with(lambda: R.fetch(0, wd), 'NOT FETCHED')
        finally:
            EndedJob.status_text = 'JobStatus.ERROR'
    assert 'bash su3.sh fetch --stage 0 --workdir %s again later' % R.rel_path(wd) in msg and R._job(
        R.load_session(wd), 0), msg
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (l) SPEC 11.4: refusals and markers
# ------------------------------------------------------------------------------------------------
def test_l_refusals_and_markers():
    fresh_hw()
    # a 400 to the submission request while the account holds the job (a POST retried after a 5xx): the look finds
    # it, so the marker stays and nothing is recorded as a refusal
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenRefused):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    s = R.load_session(wd)
    assert R._pending(s, 0) and not s.get('refused_stage0') and 'shows 1 job(s)' in msg
    assert R._pending(s, 0)['failure']['classified'] == 'refused'
    # a refusal while the job list cannot be read: the marker stays
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    s = R.load_session(wd)
    assert R._pending(s, 0) and not s.get('refused_stage0') and 'could not be read' in msg
    # the reviewer's 429 attack: classified unknown, the job is found, the marker stays, the fallback stays closed
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThen429):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'was never recorded as sent')
    assert len(svc.made) == 1
    # a failure with nothing created and a readable, empty job list (changed in the review-2 fix round, SPEC 12.5: a
    # failure of unknown kind keeps its marker; it was 'not sent' before): resolve-pending --none, then the same
    # sampler again
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    s = R.load_session(wd)
    assert R._pending(s, 0) and not s.get('refused_stage0') and not s.get('not_sent_stage0')
    assert R._pending(s, 0)['failure']['classified'] == 'unknown' and 'the pending marker stays' in msg
    assert 'bash su3.sh resolve-pending --stage 0 --none --workdir %s' % R.rel_path(wd) in msg, msg
    age_marker(wd, 0)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'was never recorded as sent')
        assert refusal(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd)) is None
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'only after the primary sampler')
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    # SPEC amendment 8: a fallback that was itself refused is not tried again in that folder
    class RefusedFallback(FallbackStub):
        def run(self, pubs):
            return RefusedSampler.run(self, pubs)
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler, fallback=RefusedFallback):
        refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
        msg = refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'REFUSED by the service')
        assert 'Both samplers are now refused' in msg
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd, kind='fallback'), 'fallback sampler\'s Stage 0 job was refused before')
        refused_with(lambda: R.submit_stage(0, wd), 'primary sampler\'s Stage 0 job was refused before')
    assert [(r['kind'], r['classified']) for r in R.load_session(wd)['refused_stage0']] == [
        ('primary', 'refused'), ('fallback', 'refused')]
    assert not svc.made
    fresh_hw()


def test_l_resolve_pending_none():
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    cmd = main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd)
    # SPEC 12.5: not within one minute of the marker (the service may not list a new job at once)
    with stubs(svc=Svc(), wd=wd):
        msg = refused_with(cmd, 'less than one minute ago')
    assert 'The pending marker stays' in msg and R._pending(R.load_session(wd), 0), msg
    started = age_marker(wd, 0, seconds=61)
    with stubs(svc=svc, wd=wd, tty=False):
        refused_with(cmd, 'confirmed at a terminal')
    with stubs(svc=svc, wd=wd, typed='y'):
        refused_with(cmd, 'not resolved: the pending marker stays')
    with stubs(svc=svc, wd=wd, eof=True):
        refused_with(cmd, 'not resolved')
    other = Svc()
    other.made['someone-else'] = StubJob('someone-else', [], 0, 1)       # a job of that time on this backend
    with stubs(svc=other, wd=wd):
        refused_with(cmd, 'shows 1 job(s) on fake_marrakesh')
    # SPEC 12.5: the look covers jobs created since ten minutes before the marker (nine minutes before: found)
    early = Svc()
    t = R._parse_utc(started) - datetime.timedelta(minutes=9)
    early.made['early'] = StubJob('early', [], 0, 1, created=t)
    with stubs(svc=early, wd=wd):
        refused_with(cmd, 'shows 1 job(s) on fake_marrakesh')
    late = Svc()
    late.made['older'] = StubJob('older', [], 0, 1, created=t - datetime.timedelta(minutes=2))      # eleven minutes
    # runner re-attack, finding 11 (mutant R11): the folder changed while the prompt waited -> nothing is changed
    def cleared_meanwhile():
        s2 = R.load_session(wd)
        s2.pop('job_stage0_pending')
        R.save_session(wd, s2)
    keep = R.load_session(wd)
    with stubs(svc=late, wd=wd, on_input=cleared_meanwhile):
        refused_with(cmd, 'the folder changed while this command waited for yes')
    assert not R.load_session(wd).get('cleared_pending_stage0')
    R.save_session(wd, keep)
    assert R._pending(R.load_session(wd), 0) and not R.load_session(wd).get('cleared_pending_stage0')
    err = io.StringIO()
    try:
        with contextlib.redirect_stdout(err), contextlib.redirect_stderr(err):
            R.main(['resolve-pending', '--stage', '0', '--none', '--id', 'x', '--workdir', wd])
        code = None
    except SystemExit as e:
        code = e.code
    CAPTURED.write(err.getvalue())
    assert code == 2 and 'not allowed with argument' in err.getvalue()
    # the list cannot be read: the user's own look decides, with yes typed at a terminal
    with stubs(svc=svc, wd=wd):
        assert refusal(cmd) is None
    shown = LAST_OUT[0]
    s = R.load_session(wd)
    c = s['cleared_pending_stage0'][0]
    assert not R._pending(s, 0) and c['started_utc'] == started and R.UTC_RE.fullmatch(c['cleared_utc'])
    assert 'could not be read' in shown and c['failure']['classified'] == 'unknown', shown
    with stubs(svc=Svc(), wd=wd):
        refused_with(cmd, 'no pending Stage 0')
    svc = Svc()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
        assert refusal(main_('validate', '--workdir', wd)) is None
        assert refusal(main_('status', '--workdir', wd)) is None
    assert 'cleared at' in LAST_OUT[0], LAST_OUT[0]
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['runner']['deviations'] == [] and any(
        'started at %s UTC was cleared at' % started in i for i in res['runner']['information'])
    assert R._job(R.load_session(wd), 0)['cleared_pending_before'][0]['started_utc'] == started
    # with a readable, empty list the runner's own look agrees and yes removes the marker
    wd = device_wd()
    with stubs(svc=Svc(job_list_error=RuntimeError('x')), wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    age_marker(wd, 0)
    with stubs(svc=Svc(), wd=wd):
        assert refusal(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd)) is None
    assert R.load_session(wd)['cleared_pending_stage0'][0]['job_list']['read'] is True
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (m) SPEC 11.6, last sentence: after sampler.run returned, and interruptions while a marker is on disk
# ------------------------------------------------------------------------------------------------
def _main_msg(argv, **stub_kw):
    out = io.StringIO()
    with stubs(**stub_kw):
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                R.main(list(argv))
            msg = None
        except SystemExit as e:
            msg = str(e.code)
    CAPTURED.write(out.getvalue())
    return msg, out.getvalue()


def test_m_after_sending():
    fresh_hw()
    # Ctrl-C inside sampler.run: the marker stays and the message says what to do
    svc = Svc()
    wd = device_wd()
    msg, _o = _main_msg(['submit-stage0', '--workdir', wd], svc=svc, wd=wd, sampler=InterruptedSampler)
    assert msg.startswith('INTERRUPTED') and 'resolve-pending --stage 0 --none --workdir %s' % R.rel_path(
        wd) in msg, msg
    assert R._pending(R.load_session(wd), 0)
    # Ctrl-C during the look at the job list (after a failure): main says what to do; the marker stays
    wd = device_wd()
    # (changed in the third fix round: SPEC 13.4 reads the job list before the screen too, so the list breaks only once
    # the send has failed)
    class LostThenCtrlC(LostSampler):
        def run(self, pubs):
            CTX['svc'].job_list_error = KeyboardInterrupt()
            return LostSampler.run(self, pubs)
    msg, _o = _main_msg(['submit-stage0', '--workdir', wd], svc=Svc(), wd=wd, sampler=LostThenCtrlC)
    assert msg.startswith('interrupted: a Stage 0 submission started at') and 'resolve-pending --stage 0 --none' in msg
    assert R._pending(R.load_session(wd), 0)
    # job_id() fails after the job was sent
    wd = device_wd()
    msg, _o = _main_msg(['submit-stage0', '--workdir', wd], svc=svc, wd=wd, sampler=NoIdSampler)
    assert msg.startswith('SENT, NOT RECORDED') and 'its id could not be read' in msg, msg
    assert 'resolve-pending --stage 0 --id <its id> --workdir %s' % R.rel_path(wd) in msg
    assert R._pending(R.load_session(wd), 0) and not R._job(R.load_session(wd), 0)
    # the session cannot be saved after sending: the id, the exact command, the marker kept, the id on disk
    real_save = R.save_session
    for exc in (OSError(5, 'Input/output error'), KeyboardInterrupt()):
        wd = device_wd()
        calls = [0]

        def flaky(w, s, _exc=exc):
            calls[0] += 1
            if calls[0] == 3:                       # 1: the look at the job list (SPEC 13.4); 2: the marker; 3: the record
                raise _exc
            return real_save(w, s)
        R.save_session = flaky
        try:
            msg, _o = _main_msg(['submit-stage0', '--workdir', wd], svc=svc, wd=wd)
        finally:
            R.save_session = real_save
        jid = 'stub-job-0-%d' % len(CTX['runs'])
        assert msg.startswith('SENT, NOT RECORDED') and '(job id %s)' % jid in msg, msg
        assert ('run: bash su3.sh resolve-pending --stage 0 --id %s --workdir %s, then bash su3.sh fetch --stage 0 '
                '--workdir %s' % (jid, R.rel_path(wd), R.rel_path(wd))) in msg, msg
        assert ('interrupted' in msg) == isinstance(exc, KeyboardInterrupt)
        s = R.load_session(wd)
        assert R._pending(s, 0) and not R._job(s, 0)
        assert jid in open(os.path.join(wd, 'stage0', 'job_id_unrecorded.txt')).read()
    # loading the session fails after sending (the drive went away): the same
    real_load = R.load_session
    wd = device_wd()
    n = [0]

    def flaky_load(w):
        n[0] += 1
        if CTX['runs'] and n[0] > 0 and flaky_load.armed:
            raise OSError(5, 'Input/output error')
        return real_load(w)
    flaky_load.armed = False

    class ArmingSampler(StubSampler):
        def run(self, pubs):
            job = StubSampler.run(self, pubs)
            flaky_load.armed = True
            return job
    R.load_session = flaky_load
    try:
        msg, _o = _main_msg(['submit-stage0', '--workdir', wd], svc=svc, wd=wd, sampler=ArmingSampler)
    finally:
        R.load_session = real_load
    assert msg.startswith('SENT, NOT RECORDED') and 'resolve-pending --stage 0 --id stub-job-0-' in msg, msg
    assert R._pending(R.load_session(wd), 0)
    # the console print alone fails: the job is still recorded and the marker removed
    real_say = R.say

    def say_breaks(*parts):
        if str(parts[0]).startswith('sent:'):
            raise BrokenPipeError(32, 'Broken pipe')
        return real_say(*parts)
    R.say = say_breaks
    wd = device_wd()
    try:
        with stubs(svc=svc, wd=wd):
            assert refusal(lambda: R.submit_stage(0, wd)) is None
    finally:
        R.say = real_say
    s = R.load_session(wd)
    assert R._job(s, 0) and not R._pending(s, 0)
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (n) SPEC 11.5: environment, interpreter, tracked session files, symbolic links, plan and time left
# ------------------------------------------------------------------------------------------------
def test_n_environment():
    assert R.env_problems() == [], R.env_problems()
    refused = ['IAM_URL', 'IBM_CREDENTIALS_FILE', 'VCAP_SERVICES', 'GLOBAL_SEARCH_URL', 'GLOBAL_SEARCH_DISABLE_SSL',
               'GLOBAL_CATALOG_URL', 'GLOBAL_CATALOG_AUTH_TYPE', 'HTTP_PROXY', 'http_proxy', 'HTTPS_PROXY',
               'https_proxy', 'Https_Proxy', 'ALL_PROXY', 'all_proxy', 'REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE',
               'SSL_CERT_FILE', 'SSL_CERT_DIR', 'QE_CUSTOM_CLIENT_APP_HEADER', 'QISKIT_IBM_CHANNEL',
               'QISKIT_FUNCTIONS_IDENTIFIER', 'QISKIT_FUNCTIONS_EXPERIMENTAL',
               'SSLKEYLOGFILE',                     # SPEC 12.12: urllib3 writes the TLS keys there
               # SPEC 13.7: they act even under -I
               'LD_PRELOAD', 'LD_LIBRARY_PATH', 'LD_AUDIT', 'OPENSSL_CONF', 'OPENSSL_MODULES', 'OPENSSL_ENGINES',
               'GCONV_PATH']
    for n in refused:
        os.environ[n] = 'http://redirect.invalid'
        try:
            pr = R.env_problems()
            assert len(pr) == 1 and 'environment variable(s) %s are set' % n in pr[0], (n, pr)
        finally:
            del os.environ[n]
    for n in ('NO_PROXY', 'IAM_URLS', 'XIAM_URL', 'GLOBAL_SEARCH', 'QISKIT_SETTINGS', 'SSL_CERT', 'SSLKEYLOG'):
        os.environ[n] = 'x'
        try:
            assert R.env_problems() == [], n
        finally:
            del os.environ[n]
    # end to end: the submission and lines --backend refuse before the service is asked anything
    os.environ['HTTPS_PROXY'] = 'http://proxy.invalid:1'
    try:
        submit_refused(Svc(), 'environment variable(s) HTTPS_PROXY')
        wd = device_wd()
        with stubs(svc=None, wd=wd):
            refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd), 'HTTPS_PROXY')
    finally:
        del os.environ['HTTPS_PROXY']
    # SPEC 13.7: the analysis commands refuse too, before anything is computed
    os.environ['OPENSSL_CONF'] = '/nonexistent/openssl.cnf'
    try:
        for argv in (['validate'], ['analyze-stage0'], ['analyze-stage1']):
            refused_with(main_(*argv, '--workdir', wd), 'environment variable(s) OPENSSL_CONF are set')
    finally:
        del os.environ['OPENSSL_CONF']
    # an ibm-credentials.env in the working folder or the home folder (ibm_cloud_sdk_core reads both)
    for folder, where in ((os.getcwd(), 'working folder'), (os.environ['HOME'], 'home folder')):
        f = os.path.join(folder, 'ibm-credentials.env')
        open(f, 'w').write('GLOBAL_CATALOG_URL=https://catalog.invalid\n')
        try:
            pr = R.env_problems()
            assert len(pr) == 1 and 'ibm-credentials.env lies in the %s' % where in pr[0], pr
            submit_refused(Svc(), 'ibm-credentials.env lies in the %s' % where)
        finally:
            os.remove(f)
    assert R.env_problems() == []


def test_n_interpreter_and_pycache():
    assert sys.flags.isolated and sys.flags.dont_write_bytecode, 'this file runs under -I -B, as the user runs the runner'
    assert R.interpreter_problems() == [], R.interpreter_problems()
    wd = device_wd()
    guarded = (['submit-stage0'], ['submit-stage1'], ['fetch', '--stage', '0'], ['validate'], ['usage', '--stage', '0'],
               ['resolve-pending', '--stage', '0', '--none'], ['resolve-pending', '--stage', '0', '--id', 'j'],
               ['lines', '--backend', 'fake_marrakesh'], ['export-isa', '--backend', 'fake_marrakesh'],
               ['save-account'], ['pin-instance'], ['look-again', '--stage', '0'],
               # SPEC 12.4: the analyses write the records that unlock stages
               ['analyze-stage0'], ['analyze-stage1'], ['analyze-stage2'])
    try:
        for flags in (dict(isolated=1, dont_write_bytecode=0), dict(isolated=0, dont_write_bytecode=1)):
            R._STATE['flags'] = types.SimpleNamespace(**flags)
            for argv in guarded:
                with stubs(svc=None, wd=wd):
                    refused_with(main_(*argv, '--workdir', wd), 'Python was not started with -I and -B')
            with stubs(svc=None, wd=wd):
                refused_with(lambda: R.submit_stage(0, wd), 'Python was not started with -I and -B')
                refused_with(lambda: R.get_service(CRN), 'Python was not started with -I and -B')
                refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
            assert 'Python was not started with -I and -B' in LAST_OUT[0], LAST_OUT[0]
            # the check comes first: before the pre-registration gate of a submission, and before lines and export-isa
            # look at the folder (each of which would refuse for its own reason here)
            with edited('preregistration/PREREGISTRATION_su3_round2.md', prereg_text('Status: DRAFT').encode(),
                        commit=True):
                with stubs(svc=None, wd=wd):
                    refused_with(lambda: R.submit_stage(0, wd), 'Python was not started with -I and -B')
            bare = device_wd(dict(local=False))
            for argv in (['lines', '--backend', 'fake_marrakesh'], ['export-isa', '--backend', 'fake_marrakesh']):
                with stubs(svc=None, wd=bare):
                    refused_with(main_(*argv, '--workdir', bare), 'Python was not started with -I and -B')
        # the offline commands are not guarded
        assert refusal(main_('list', '--stage', '0')) is None
    finally:
        R._STATE['flags'] = None
    s = R.load_session(wd)
    assert not R._pending(s, 0) and not R._job(s, 0)
    # a __pycache__ folder anywhere under code/
    for rel in ('code/__pycache__', 'code/sub/deeper/__pycache__'):
        os.makedirs(os.path.join(PKG, rel))
        try:
            pr = R.interpreter_problems()
            assert len(pr) == 1 and 'a __pycache__ folder lies under code/ (%s)' % rel in pr[0], pr
            with stubs(svc=None, wd=wd):
                refused_with(main_('submit-stage0', '--workdir', wd), '__pycache__ folder lies under code/')
                refused_with(main_('fetch', '--stage', '0', '--workdir', wd), '__pycache__ folder lies under code/')
                refused_with(main_('analyze-stage1', '--workdir', wd), '__pycache__ folder lies under code/')
        finally:
            shutil.rmtree(os.path.join(PKG, 'code', rel.split('/')[1]))
    assert R.interpreter_problems() == []


def test_n_session_tracked_by_git():
    wd = device_wd()
    rel = os.path.relpath(os.path.join(wd, R.SESSION), PKG)
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    try:
        git(PKG, 'add', '-f', '--', rel)
        pr = gate(wd=wd)
        assert any('git tracks the session file(s) %s' % rel in p for p in pr), pr
        git(PKG, 'commit', '-q', '-m', 'session committed by mistake')
        assert any('git tracks the session file(s)' in p for p in gate(wd=wd))
        git(PKG, 'rm', '-q', '--cached', '--', rel)
        git(PKG, 'commit', '-q', '-m', 'untracked again, still in the history')
        pr = gate(wd=wd)
        assert any('the git history holds a session file under hardware_run/' in p for p in pr), pr
        with stubs(svc=Svc(), wd=wd):
            refused_with(lambda: R.submit_stage(0, wd), 'the git history holds a session file')
        assert R.session_tracked_problem() is not None
    finally:
        git(PKG, 'reset', '-q', '--hard', head)
    assert os.path.exists(os.path.join(wd, R.SESSION)) and gate(wd=wd) == [] and R.session_tracked_problem() is None
    assert not R._pending(R.load_session(wd), 0)


def test_n_symlinks():
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    pre, real = os.path.join(PKG, 'preregistration'), os.path.join(PKG, 'prereg_real')
    # the reviewer's case: preregistration/ a committed link to a committed folder in the package
    try:
        os.rename(pre, real)
        os.symlink('prereg_real', pre)
        commit_all('linked folder')
        pr = gate()
        assert any('PREREGISTRATION_su3_round2.md is or lies below a symbolic link (preregistration)' in p for p in pr), pr
        assert any('parameters_su3_round2.json is or lies below a symbolic link (preregistration)' in p for p in pr), pr
    finally:
        if os.path.islink(pre):
            os.remove(pre)
        if os.path.exists(real) and not os.path.exists(pre):
            os.rename(real, pre)
        git(PKG, 'reset', '-q', '--hard', head)
    assert gate() == []
    # the files themselves links (to committed copies beside them)
    for f, name in ((R.prereg_path(), 'PREREGISTRATION_su3_round2.md'), (R.params_path(), 'parameters_su3_round2.json')):
        f = str(f)
        copy = f + '.copy'
        try:
            shutil.copy2(f, copy)
            os.remove(f)
            os.symlink(os.path.basename(copy), f)
            commit_all('linked file')
            pr = gate()
            assert any('%s is or lies below a symbolic link (preregistration/%s)' % (name, name) in p for p in pr), pr
            assert any(p.endswith('%s: it is a symbolic link' % name) for p in pr), pr
        finally:
            if os.path.islink(f):
                os.remove(f)
            if os.path.exists(copy):
                os.remove(copy)
            git(PKG, 'reset', '-q', '--hard', head)
    assert gate() == []
    assert 'is not inside the package folder' in R.symlink_problem(os.path.join(TMP_ROOT, 'elsewhere', 'x.md'))


def test_n_lines_backend_plan_usage_calibration():
    import su3devicecheck as DC
    fresh_hw()
    wd = device_wd(dict(instance=CRN))
    lines_cmd = main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd)
    # SPEC 11.5: a plan the runner cannot accept shows here, before anything is adopted; nothing is saved
    for svc, text in ((Svc(plan='premium', pricing='paid'), 'not the Open Plan'),
                      (Svc(plan='unknown', pricing='unknown'), 'cannot be read'),
                      (Svc(listing=[dict(crn=CRN, plan='open', pricing_type='free')] * 2), 'shows it 2 times')):
        with stubs(svc=svc, wd=wd):
            refused_with(lines_cmd, text)
        assert not os.path.exists(os.path.join(wd, 'lines.json')) and not R.load_session(wd).get('lines')
    with stubs(svc=Svc(), wd=wd):
        assert refusal(lines_cmd) is None
    out = LAST_OUT[0]
    assert 'plan open (pricing free)' in out and 'time left: 480.0 s left on the instance' in out, out
    assert 'predicted repeat agreement of a look' in out and 'layout B q0 (qubit' in out, out
    doc = json.load(open(os.path.join(wd, 'lines.json')))
    assert doc['plan'] == {'plan': 'open', 'pricing_type': 'free'} and doc['usage']['remaining_s'] == 480
    assert doc['usage']['limit_s'] == 600 and doc['usage']['consumed_s'] == 120
    assert doc['calibration']['format'] == DC.SNAPSHOT_FORMAT and doc['calibration_error'] is None
    # round 2: the calibration of the six candidate lines, the agreement of their twelve model qubits
    assert doc['calibration']['lines'] == doc['lines'] == index_lines() and len(doc['predicted_agreement']['rows']) == 12
    assert sorted(doc['lines']) == list('ABCDEF') and len(doc['calibration']['qubits']) == 18
    s = R.load_session(wd)
    assert s['plan_at_lines']['plan'] == 'open' and s['usage_at_lines']['remaining_s'] == 480
    assert CRN not in json.dumps(doc) and 'instance_id' not in json.dumps(doc)
    assert DC.load_snapshot(os.path.join(wd, 'lines.json'))['backend'] == 'fake_marrakesh'
    # a model qubit whose readout predicts an agreement below 0.97 is marked
    real = DC.snapshot_from_backend

    def worse(backend, lines):
        snap = real(backend, lines)
        first = lines['A'] if isinstance(lines, dict) else lines[0]
        snap['qubits'][str(first[1])]['prob_meas0_prep1'] = 0.04
        return snap
    DC.snapshot_from_backend = worse
    wd2 = device_wd(dict(instance=CRN))
    try:
        with stubs(svc=Svc(), wd=wd2):
            assert refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd2)) is None
    finally:
        DC.snapshot_from_backend = real
    marked = [ln for ln in LAST_OUT[0].splitlines() if ln.rstrip().endswith('*')]
    assert len(marked) == 1 and 'layout A q1 (qubit %3d)' % index_lines()['A'][1] in marked[0], LAST_OUT[0]
    # a snapshot that cannot be taken, and a time left that cannot be read, do not stop 'lines'
    DC.snapshot_from_backend = lambda backend, lines: (_ for _ in ()).throw(RuntimeError('no properties today'))
    wd3 = device_wd(dict(instance=CRN))
    try:
        with stubs(svc=Svc(usage_error=RuntimeError('usage unavailable')), wd=wd3):
            assert refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd3)) is None
    finally:
        DC.snapshot_from_backend = real
    out = LAST_OUT[0]
    assert 'calibration snapshot: could not be taken (RuntimeError: no properties today)' in out, out
    assert 'time left: cannot be read (RuntimeError: usage unavailable)' in out, out
    doc = json.load(open(os.path.join(wd3, 'lines.json')))
    assert doc['calibration'] is None and 'no properties today' in doc['calibration_error']
    assert doc['usage']['read'] is False and R.load_session(wd3)['lines'] == index_lines()
    # predict-passrate refuses a lines.json without a calibration, and a missing one
    refused_with(main_('predict-passrate', '--workdir', wd3, '--trials', '100'), 'holds no calibration snapshot')
    refused_with(main_('predict-passrate', '--workdir', os.path.join(TMP_ROOT, 'nowhere')), 'does not exist')
    refused_with(main_('predict-passrate', '--workdir', wd, '--trials', '10'), '--trials must be at least 100')
    refused_with(main_('predict-passrate', '--workdir', wd, '--isa', os.path.join(TMP_ROOT, 'no-export')),
                 'no export of fake_marrakesh')
    fresh_hw()


def test_n_time_left_and_stage0_usage():
    fresh_hw()
    n0 = len(CTX['runs'])
    # Stage 0 on six lines: 35.6 s, x1.5 = 53.4 s.  Below that, refused before the screen; nothing sent, no marker
    msg = submit_refused(Svc(usage=dict(usage_limit_seconds=600, usage_consumed_seconds=590, usage_remaining_seconds=10)),
                         'is below 1.5 x the estimate of this job')
    assert '10.0 s as the service reports it' in msg and '53.4 s' in msg and 'type yes' not in LAST_OUT[0], msg
    submit_refused(Svc(usage=dict(usage_remaining_seconds=53.3)), 'is below 1.5 x the estimate of this job')
    # R13: the time left must also cover 1.5 x the whole round (35.6 + 146.2 + 63.6 = 245.4 s; x1.5 = 368.1 s), on
    # both sides of the limit: enough for Stage 0 alone is not enough
    for left in (53.5, 200.0, 368.0):     # (53.4 itself reads below 1.5 x 35.6 in floating point: refused above)
        msg = submit_refused(Svc(usage=dict(usage_remaining_seconds=left)), 'is below 1.5 x the estimate of the whole '
                             'round (R13: Stage 0 on the 6 candidate lines 35.6 s + Stage 1 in its recorded form on two '
                             'lines 146.2 s + Stage 2 on two lines 63.6 s = 245.4 s; x1.5 = 368.1 s)')
        assert '%.1f s as the service reports it' % left in msg and 'type yes' not in LAST_OUT[0], msg
    assert len(CTX['runs']) == n0
    # exactly enough (and just above): shown on the screen, and the prompt follows
    for left in (368.1, 368.2):
        wd = device_wd()
        with stubs(svc=Svc(usage=dict(usage_remaining_seconds=left)), wd=wd, typed='no'):
            assert refusal(lambda: R.submit_stage(0, wd)) == 'not submitted (nothing was sent)'
        assert '  time left %.1f s left on the instance, as the service reports it' % left in LAST_OUT[0], LAST_OUT[0]
        assert '= 245.4 s; x1.5 = 368.1 s; the time left covers it' in LAST_OUT[0], LAST_OUT[0]
    # later stages keep their own check (1.5 x their own estimate): the whole round's figure is Stage 0's alone
    assert R.whole_round_problem(dict(read=True, remaining_s=368.0)) and not R.whole_round_problem(
        dict(read=True, remaining_s=368.2)) and not R.whole_round_problem(dict(read=False, remaining_s=None))
    # cannot be read: a note before yes, and the submission goes ahead (round 1's rule; R13: the screen says so)
    for svc in (Svc(usage_error=RuntimeError('usage endpoint down')), Svc(usage={'usage_consumed_seconds': 5}),
                Svc(usage={'usage_remaining_seconds': 'lots'})):
        wd = device_wd()
        with stubs(svc=svc, wd=wd):
            assert refusal(lambda: R.submit_stage(0, wd)) is None
        shown = LAST_OUT[0]
        note = 'NOTE      the time left on the instance cannot be read'
        assert note in shown and shown.index(note) < shown.index('type yes'), shown
        assert 'without the check of the whole round (R13)' in shown and 'x1.5 = 368.1 s; the time left cannot be ' \
            'read, so this is not checked; the submission goes ahead (as in round 1)' in shown, shown
        rec = R._job(R.load_session(wd), 0)
        assert rec['usage_before']['read'] is False and rec['usage_before']['error']
        assert rec['whole_round_estimate']['checked'] is False
    assert CRN not in json.dumps(rec['usage_before'])
    # Stage 0's recorded usage beside its estimate on the Stage 1 and Stage 2 screens
    fresh_hw()
    wd = device_wd()
    svc = Svc()
    run_stage(wd, svc, 0)
    assert 'Stage 0 usage' not in LAST_OUT[0]

    def screen(k, usage0=None):
        if usage0 is not None:
            s = R.load_session(wd)
            s['job_stage0']['usage'] = usage0
            R.save_session(wd, s)
        with stubs(svc=svc, wd=wd, typed='no'):
            assert refusal(lambda: R.submit_stage(k, wd)) == 'not submitted (nothing was sent)'
        return LAST_OUT[0]
    out = screen(1, 60.0)
    assert 'Stage 0 usage: estimate 35.6 s, recorded usage 60.0 s (1.69 x the estimate)' in out, out
    assert 'the whole round (R13)' not in out             # a later stage keeps its own check alone
    assert 'WARNING: Stage 0 used more than 1.5 times its estimate' in out and out.index('WARNING') < out.index('type yes')
    # the other readings, line by line (each Stage 1 screen loads 202 circuits, so they are checked without one)
    s = R.load_session(wd)
    for usage0, want, warn in (
            (7.5, 'Stage 0 usage: estimate 35.6 s, recorded usage 7.5 s (0.21 x the estimate)', False),
            (53.0, 'recorded usage 53.0 s (1.49 x the estimate)', False),
            (53.5, 'recorded usage 53.5 s (1.50 x the estimate)', True),
            (0, 'recorded usage 0 s (the service may not have finished counting; run: bash su3.sh usage --stage 0)',
             False),
            ('unavailable: RuntimeError', 'recorded usage unavailable: RuntimeError (run: bash su3.sh usage --stage 0)',
             False)):
        s['job_stage0']['usage'] = usage0
        got = R.stage0_usage_lines(s)
        assert want in got[0] and len(got) == (2 if warn else 1), (usage0, got)
    assert R.stage0_usage_lines({}) == ['Stage 0 usage: no Stage 0 job is recorded in this folder']
    s = R.load_session(wd)
    s['job_stage0']['usage'] = 7.5
    R.save_session(wd, s)
    run_stage(wd, svc, 1)
    out = screen(2)
    assert 'Stage 0 usage: estimate 35.6 s, recorded usage 7.5 s' in out
    fresh_hw()


def test_n_preflight():
    import qiskit_ibm_runtime.utils.validations as V
    fresh_hw()
    wd = device_wd()
    with stubs(svc=Svc(), wd=wd, typed='no'):
        msg = refusal(lambda: R.submit_stage(0, wd))
    assert msg == 'not submitted (nothing was sent)', (msg, LAST_OUT[0])
    shown = LAST_OUT[0]
    assert ("pre-flight the library's checks passed (validate_classical_registers, validate_no_dd_with_dynamic_circuits, "
            "validate_rzz_pubs, validate_isa_circuits, check_faulty, RuntimeEncoder (the request body as bytes)); the "
            "request body is 0.05 MB") in shown, shown              # round 2: 96 pubs (six candidate lines)
    assert shown.index('pre-flight') < shown.index('type yes')
    n0 = len(CTX['runs'])
    # each check failing: refused, naming the check, with nothing sent and no marker
    for name in ('validate_classical_registers', 'validate_no_dd_with_dynamic_circuits', 'validate_rzz_pubs',
                 'validate_isa_circuits'):
        real = getattr(V, name)

        def planted(*a, _name=name, **k):
            raise QIR.exceptions.IBMInputValueError('planted failure of %s' % _name)
        setattr(V, name, planted)
        try:
            msg = submit_refused(Svc(), 'the pre-flight check %s failed' % name)
        finally:
            setattr(V, name, real)
        assert 'planted failure of %s' % name in msg and 'Nothing was sent and no marker was written' in msg, msg
        assert 'type yes' not in LAST_OUT[0]

    def faulty(circuit):
        raise ValueError('Circuit contains an instruction operating on a faulty qubit 13.')
    BE.check_faulty = faulty
    try:
        submit_refused(Svc(), 'the pre-flight check check_faulty failed: ValueError: Circuit contains')
    finally:
        del BE.check_faulty
    real_enc = QIR.RuntimeEncoder

    class Unencodable(json.JSONEncoder):
        def default(self, o):
            raise TypeError('%s is not JSON serialisable' % type(o).__name__)
    QIR.RuntimeEncoder = Unencodable
    try:
        submit_refused(Svc(), 'the pre-flight check RuntimeEncoder (the request body as bytes) failed')
    finally:
        QIR.RuntimeEncoder = real_enc
    assert len(CTX['runs']) == n0
    # a job sent: the record keeps the pre-flight, and the size equals the library's own encoding of the pubs
    wd = device_wd()
    with stubs(svc=Svc(), wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    rec = R._job(R.load_session(wd), 0)
    pubs = CTX['runs'][-1]['pubs']
    from qiskit.primitives.containers.sampler_pub import SamplerPub
    body = {'program_id': 'sampler', 'params': {'pubs': [SamplerPub.coerce(p, None) for p in pubs],
                                                 'options': {k: v for k, v in rec['options'].items()
                                                             if k not in ('sampler', 'kind')}},
            'backend': 'fake_marrakesh'}
    assert rec['preflight']['bytes'] == len(json.dumps(body, cls=real_enc).encode()), rec['preflight']
    assert rec['preflight']['checks'][-1].startswith('RuntimeEncoder') and rec['preflight']['simulator'] is False
    # the fallback: the screen says its preparation comes after the marker and takes minutes
    wd = device_wd()
    with stubs(svc=Svc(), wd=wd, sampler=RefusedSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    with stubs(svc=Svc(), wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(0, wd, kind='fallback')) == 'not submitted (nothing was sent)'
    shown = LAST_OUT[0]
    assert 'prepares the job on this computer AFTER the pending marker' in shown and '209 s' in shown, shown
    assert 'as the primary sampler would send these pubs' in shown
    # the real SamplerV2 (not a stub): its own program inputs go into the encoded body
    s2, opts2 = R.make_sampler('primary', BE, True, 1000)
    from qiskit import qasm3
    qc = qasm3.loads(open(os.path.join(PKG, 'isa', 'fake_marrakesh', 'stage0', 's0_known_a__A.qasm')).read())
    pf = R.preflight(s2, 'primary', BE, [(qc, None, 1000)], opts2)
    assert pf['bytes'] > 500 and pf['checks'][0] == 'SamplerPub.coerce', pf
    fresh_hw()


def test_n_raw_result_and_usage():
    """SPEC 11.7: the raw result on disk before any check, a second fetch, usage --stage.  (Round 2, R10: a Stage 0
    result that fetch refuses is final, NO VERDICT, test_f_fetch_checks; attack round 1, A3: at every stage.  The second
    fetch of a result is therefore shown after a fetch interrupted once the raw result was on disk.)"""
    from qiskit_ibm_runtime import RuntimeDecoder
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    fetch = main_('fetch', '--stage', '1', '--workdir', wd)
    usage = main_('usage', '--stage', '1', '--workdir', wd)
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
        refused_with(usage, 'is not fetched yet: run bash su3.sh fetch --stage 1 --workdir %s first' % R.rel_path(wd))
    jid = R._job(R.load_session(wd), 1)['id']
    good = svc.made[jid]
    svc.made[jid] = StubJob(jid, good.meta, 1, 1999)           # another result than the full one below
    raw = os.path.join(wd, 'stage1', 'raw_result.json')
    # attack round 1, A3: a result that fetch refuses is final at every stage (test_attack1_a3_refused_fetch_in_stages_
    # 1_and_2), so the second fetch of a result is shown after a fetch interrupted once the raw result was on disk
    real = R.counts_from_result

    def interrupted(*a, **kw):
        raise KeyboardInterrupt
    R.counts_from_result = interrupted
    try:
        with stubs(svc=svc, wd=wd):
            msg = refused_with(fetch, 'interrupted')
        rec = R._job(R.load_session(wd), 1)
        first = rec['raw_result_sha256']
        assert first == R.sha256_file(raw) and not rec.get('counts_sha256') and rec['raw_results_before'] == []
        assert not rec.get('counts_refused')
        dec = json.loads(open(raw).read(), cls=RuntimeDecoder)
        assert len(dec) == 202 and dec[0].data.fin.num_shots == 1999
        # the same result again: written again and said to be identical
        with stubs(svc=svc, wd=wd):
            refused_with(fetch, 'interrupted')
        assert 'identical to the raw result stored at an earlier fetch' in LAST_OUT[0], LAST_OUT[0]
    finally:
        R.counts_from_result = real
    assert not glob.glob(os.path.join(wd, 'stage1', 'raw_result.earlier-*'))
    # the full result: the earlier raw file is kept beside it, listed; nothing is reused silently
    good.u = 0                                                 # the service has not finished counting
    svc.made[jid] = good
    with stubs(svc=svc, wd=wd):
        assert refusal(fetch) is None
    out = LAST_OUT[0]
    assert 'the raw result of an earlier fetch differs and is kept as raw_result.earlier-' in out, out
    assert ('usage reads 0: the service may not have finished counting; later, run: bash su3.sh usage --stage 1 '
            '--workdir %s' % R.rel_path(wd)) in out, out
    rec = R._job(R.load_session(wd), 1)
    earlier = glob.glob(os.path.join(wd, 'stage1', 'raw_result.earlier-*.json'))
    assert len(earlier) == 1 and R.sha256_file(earlier[0]) == first
    assert [r['file'] for r in rec['raw_results_before']] == [os.path.basename(earlier[0])]
    assert rec['raw_results_before'][0]['sha256'] == first and rec['raw_result_sha256'] == R.sha256_file(raw) != first
    # RuntimeDecoder reads the stored raw result back to the same counts the runner stored
    dec = json.loads(open(raw).read(), cls=RuntimeDecoder)
    again = json.loads(json.dumps(R.counts_from_result(1, rec, dec)))
    stored = json.load(open(os.path.join(wd, 'stage1', 'counts.json')))
    assert again['layouts'] == stored['layouts'] and stored['returned_shots']['min'] == 2000
    # usage --stage reads usage and metrics again and changes nothing else
    before = R._job(R.load_session(wd), 1)
    good.u = 12.5
    with stubs(svc=svc, wd=wd):
        assert refusal(usage) is None
    assert 'usage 12.5 s (it read 0 before)' in LAST_OUT[0], LAST_OUT[0]
    after = R._job(R.load_session(wd), 1)
    assert after['usage'] == 12.5 and R.UTC_RE.fullmatch(after['usage_read_utc'])
    keep = ('usage', 'metrics', 'usage_read_utc')
    assert {k: v for k, v in after.items() if k not in keep} == {k: v for k, v in before.items() if k not in keep}
    jr = json.load(open(os.path.join(wd, 'stage1', 'job_record.json')))
    assert jr['usage'] == 12.5 and CRN not in json.dumps(jr) and R.MASK in json.dumps(jr['metrics'])
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('status', '--workdir', wd)) is None
    assert 'usage reported: 12.5 (read again' in LAST_OUT[0] and '1 earlier raw file(s) kept' in LAST_OUT[0]
    # a job the service cannot return, a folder with no job
    del svc.made[jid]
    with stubs(svc=svc, wd=wd):
        refused_with(usage, 'NOT READ: the service returned no job')
        refused_with(main_('usage', '--stage', '2', '--workdir', wd), 'records no Stage 2 job')
    assert R._job(R.load_session(wd), 1)['usage'] == 12.5
    fresh_hw()


def test_n_masking_forms():
    import urllib.parse
    import warnings
    import qiskit_ibm_runtime.qiskit_runtime_service as QS
    R.require_pinned({'instance': CRN})

    class LimitReached:
        def usage(self):
            return {'usage_limit_reached': True, 'usage_limit_seconds': 600, 'usage_remaining_seconds': 0}

        def active_instance(self):
            return CRN
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        QS.QiskitRuntimeService._check_instance_usage(LimitReached())
    text = [str(x.message) for x in w if 'usage limit' in str(x.message)][0]
    enc = urllib.parse.quote(CRN, safe='')
    assert enc in text                                       # the library's own warning holds the encoded CRN
    m = R.mask(text)
    assert enc not in m and 'crn%3a' not in m.lower() and R.MASK in m and 'for more details' in m, m
    # through the masking console stream, as the warning reaches the screen
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        old = R._install_masks()
        try:
            print(text)
        finally:
            R._restore_masks(old)
    assert enc not in buf.getvalue() and R.MASK in buf.getvalue()
    CAPTURED.write(buf.getvalue())
    # the other encoded forms, the long parts alone, an unpinned encoded CRN
    for form in (urllib.parse.quote(CRN), urllib.parse.quote(CRN, safe=''), CRN):
        assert R.mask('x %s y' % form) == 'x %s y' % R.MASK, form
    for part in ('0123456789abcdef0123456789abcdef', 'feedface-1234'):
        assert part not in R.mask('instance %s of the account' % part)
    unpinned = 'crn:v1:bluemix:public:quantum-computing:jp-tok:a/99999999999999999999999999999999:c0ffee00-1111::'
    m = R.mask('https://quantum.cloud.ibm.com/instances/%s for more' % urllib.parse.quote(unpinned, safe=''))
    assert 'c0ffee00' not in m and '9999999999' not in m and m.endswith(' for more'), m
    assert R.mask('us-east bluemix public a v1') == 'us-east bluemix public a v1'     # short parts stay
    # a secret's URL-encoded forms are masked too, not only those the CRN pattern catches (a key with '/', '+', '=')
    key = 'Key/with+special=chars-0123456789'
    R.add_secret(key, parts=False)
    for form in (urllib.parse.quote(key, safe=''), urllib.parse.quote(key)):
        assert form != key and R.mask('x %s y' % form) == 'x %s y' % R.MASK, form
    assert R.mask('chars-0123456789') == 'chars-0123456789'          # a key is masked whole, not by parts
    # an identifier from another folder's session is masked in the same ways (earlier_attempts reads them)
    other = 'crn:v1:bluemix:public:quantum-computing:eu-de:a/fedcba9876543210fedcba9876543210:abcdef12-0000::'
    folder = os.path.join(PKG, 'hardware_run', 'masking-other')
    R.save_session(folder, dict(instance=other, job_stage1=dict(id='x', sent_utc='2000-01-01T00:00:00Z')))
    try:
        assert 'masking-other' in R.earlier_attempts(1, os.path.join(PKG, 'hardware_run', 'masking-here'))
        assert 'fedcba9876543210fedcba9876543210' not in R.mask('account fedcba9876543210fedcba9876543210')
        assert 'abcdef12-0000' not in R.mask('instance abcdef12-0000')
    finally:
        shutil.move(folder, os.path.join(TMP_ROOT, 'old_masking_other'))


def test_n_library_log_lines_masked():
    """The library's own log lines are masked whatever was imported first: qiskit_ibm_runtime is imported at the top
    of this file, so its StreamHandler already holds the console stream when the masks are installed; _install_masks
    re-points it to the masking stream and _restore_masks puts it back."""
    import logging
    import urllib.parse
    lg = logging.getLogger('qiskit_ibm_runtime')
    hs = [h for h in lg.handlers if type(h) is logging.StreamHandler]
    assert hs, 'qiskit_ibm_runtime attaches its own console handler at import'
    enc = urllib.parse.quote(CRN, safe='')
    cap = io.StringIO()                       # stands for the console stream the handler took at import
    keep, real_err = [(h, h.stream) for h in hs], sys.stderr
    try:
        for h in hs:
            h.stream = cap
        sys.stderr = cap
        old = R._install_masks()
        try:
            assert all(h.stream is not cap for h in hs)
            lg.warning('instance %s; see https://quantum.cloud.ibm.com/instances/%s for more details', CRN, enc)
            logging.getLogger('qiskit_ibm_runtime.qiskit_runtime_service').warning('active instance %s', CRN)
        finally:
            R._restore_masks(old)
        assert sys.stderr is cap and all(h.stream is cap for h in hs)
    finally:
        sys.stderr = real_err
        for h, st in keep:
            h.stream = st
    out = cap.getvalue()
    CAPTURED.write(out)
    assert out.count(R.MASK) >= 3 and 'for more details' in out and 'active instance' in out, out
    for form in (CRN.lower(), enc.lower(), 'crn:v1', 'crn%3a', 'feedface-1234', '0123456789abcdef0123456789abcdef'):
        assert form not in out.lower(), (form, out)


def test_n_runner_import_leaves_library_out():
    """Importing run_su3 alone does not import qiskit_ibm_runtime (the runner loads it inside main(), after the
    masks are installed)."""
    env = {k: v for k, v in os.environ.items() if not R._env_refused(k)}
    prog = ("import sys; sys.path.insert(0, %r); import run_su3; "
            "print(sorted(m for m in sys.modules if m.split('.')[0] == 'qiskit_ibm_runtime'))") % os.path.join(ROOT, 'code')
    r = subprocess.run([sys.executable, '-I', '-B', '-c', prog], cwd=TMP_ROOT, capture_output=True, text=True,
                       env=env, timeout=900)
    assert r.returncode == 0 and r.stdout.strip().splitlines()[-1] == '[]', (r.returncode, r.stdout, r.stderr[-2000:])


def test_n_evidence_pinned():
    """SPEC 11.11: the parameter file records the sha256 of the stored study files the pre-registration quotes; the gate
    fails when one of them changes (committed or not), appears or goes."""
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    # SPEC 11.11 lists the thrown-away output's text form too
    assert {'checks/thrown_away_output.json', 'checks/thrown_away_output.txt'} <= set(R.EVIDENCE_FILES)
    family = ('rehearsal/z3/study.json', 'rehearsal/z3/times_search.json', 'rehearsal/summary_faithful.json',
              'rehearsal/summary_faithful.txt')
    try:
        for rel in tuple(R.EVIDENCE_FILES) + family:
            p = os.path.join(PKG, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w').write('{"evidence": "%s"}\n' % rel)
        os.makedirs(os.path.join(PKG, 'rehearsal', 'passrates', 'dists'))
        open(os.path.join(PKG, 'rehearsal', 'passrates', 'dists', 'not_quoted.json'), 'w').write('{}\n')
        isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
        R.Path(R.params_path()).write_bytes(R.params_bytes(R.build_params_doc(isa)))
        open(R.prereg_path(), 'w').write(prereg_text())
        commit_all('evidence files')
        ev = json.load(open(R.params_path()))['evidence_sha256']
        assert sorted(ev) == list(ev) == sorted(set(R.EVIDENCE_FILES) | set(family)), list(ev)
        assert all(ev[k] == R.sha256_file(os.path.join(PKG, k)) for k in ev)
        assert gate() == [], gate()
        for rel in ('rehearsal/passrates/study.json', 'rehearsal/passrates/tables.txt', 'rehearsal/z3/times_search.json',
                    'rehearsal/summary_faithful.txt', 'rehearsal/stage0_agreement_lines.json',
                    'checks/thrown_away_output.json', 'checks/thrown_away_output.txt',
                    'checks/predictions_independent_output.json', 'rehearsal/checkstudy/study.json',
                    'rehearsal/checkstudy/study.txt', 'rehearsal/faultpath/summary.json',
                    'rehearsal/faultpath/summary.txt'):
            with edited(rel, b'{"evidence": "changed"}\n', commit=True):
                pr = gate()
                assert any('differs from what this code writes now (keys: evidence_sha256)' in p for p in pr), (rel, pr)
                # SPEC 12.10 (instructions dry run, finding 6): the file is named, and for an adopted pre-registration
                # the advice is to restore it, never to write the parameter file again
                p = [x for x in pr if 'keys: evidence_sha256' in x][0]
                assert 'the files that differ from those it pins: %s' % rel in p, p
                assert 'do not write the parameter file again' in p and 'git checkout --' in p, p
                assert 'regenerate' not in p, p
        # the same change under a draft: the parameter file is written again
        with edited('rehearsal/passrates/study.json', b'{"evidence": "changed"}\n', commit=True):
            open(R.prereg_path(), 'w').write(prereg_text('Status: DRAFT'))
            commit_all('draft again')
            p = [x for x in gate() if 'keys: evidence_sha256' in x][0]
            assert 'rehearsal/passrates/study.json' in p and 'regenerate it with bash su3.sh params' in p, p
            assert 'git checkout' not in p, p
            # as verify.sh's evidence step says: a changed study file is explained before it is pinned again
            assert 'has changed, so find out why first (bash verify.sh' in p, p
        with edited('rehearsal/z3/study_new.json', b'{}\n', commit=True):
            assert any('keys: evidence_sha256' in p for p in gate())
        with edited('checks/thrown_away_output.json', remove=True, commit=True):
            assert any('keys: evidence_sha256' in p for p in gate())
        with edited('rehearsal/passrates/dists/not_quoted.json', b'{"x": 1}\n', commit=True):
            assert gate() == []                                # a file the pre-registration does not quote
        assert gate() == []
    finally:
        git(PKG, 'reset', '-q', '--hard', head)
        for d in ('rehearsal', 'checks'):
            shutil.rmtree(os.path.join(PKG, d), ignore_errors=True)
    assert gate() == []
    # every named file is recorded even when missing (as null), so that its appearance changes the parameter file too
    assert R.evidence_hashes() == {k: None for k in R.EVIDENCE_FILES}


# ------------------------------------------------------------------------------------------------
# (o) the guards the first review found untested (runner-guards review, finding 12)
# ------------------------------------------------------------------------------------------------
def test_o_gate_details():
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    psha = R.sha256_file(R.params_path())
    for data, text in (
            (prereg_text().replace('Device test.', 'Device test. <!-- a hidden note -->').encode(), 'HTML comment'),
            (prereg_text(extra='the parameters (parameters_su3_round2.json): %s\n' % psha).encode(),
             'another line names parameters_su3_round2.json with a hash in another form'),
            (prereg_text(extra='parameters_su3_round2.json sha256: %s\n' % psha).encode(), 'found 2')):
        with edited(pre, data, commit=True):
            pr = gate()
            assert any(text in p for p in pr), (text, pr)
    # a parameter file that names no backend, committed and quoted: check-prereg is NOT READY (and a submission refused)
    b = R.params_bytes(R.build_params_doc(None))
    with edited('preregistration/parameters_su3_round2.json', b), \
            edited('preregistration/parameter_block.txt', R.parameter_block_text(R.build_params_doc(None)).encode()):
        open(R.prereg_path(), 'w').write(prereg_text(quote=R.sha256_bytes(b)))
        commit_all('no backend')
        refused_with(main_('check-prereg', '--workdir', os.path.join(PKG, 'hardware_run', 'gate')), 'NOT READY')
        assert 'names no backend export' in LAST_OUT[0] and 'parameters %s' % R.sha256_bytes(b)[:12] in LAST_OUT[0]
        assert 'backend: none (draft)' in open(R.prereg_path()).read()
        assert [p for p in R.prereg_problems(None, os.path.join(PKG, 'hardware_run', 'gate'))[1]] == [
            'parameters_su3_round2.json names no backend export: write it with bash su3.sh params --isa isa/<backend>']
        submit_refused(Svc(), 'names no backend export')
    assert gate() == []
    assert refusal(main_('check-prereg', '--workdir', os.path.join(PKG, 'hardware_run', 'gate'))) is None
    assert 'READY: a device submission would pass' in LAST_OUT[0]
    # a listing that shows the pinned instance twice
    submit_refused(Svc(listing=[dict(crn=CRN, plan='open', pricing_type='free')] * 2), 'shows it 2 times')


def test_o_changes_while_waiting():
    p = str(R.prereg_path())
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    orig = open(p, 'rb').read()
    n0 = len(CTX['runs'])

    def edit_uncommitted():
        open(p, 'ab').write(b'\nedited while the prompt waited\n')

    def new_committed_version():                 # still adopted, committed and clean: only the hash comparison sees it
        open(p, 'w').write(prereg_text(extra='a later committed wording\n'))
        commit_all('a new version while waiting')

    def params_rewritten():
        b = R.params_bytes(R.build_params_doc(os.path.join(PKG, 'isa', 'fake_marrakesh')))
        open(str(R.params_path()), 'wb').write(b + b' ')
    try:
        for change in (edit_uncommitted, new_committed_version, params_rewritten):
            wd = device_wd()
            with stubs(svc=Svc(), wd=wd, on_input=change):
                refused_with(lambda: R.submit_stage(0, wd), 'changed while this command waited for yes')
            s = R.load_session(wd)
            assert not R._pending(s, 0) and not R._job(s, 0)
            open(p, 'wb').write(orig)
            git(PKG, 'reset', '-q', '--hard', head)
    finally:
        open(p, 'wb').write(orig)
        git(PKG, 'reset', '-q', '--hard', head)
    # another command records a marker while the prompt waits: the reload before the marker refuses
    wd = device_wd()

    def other_command():
        s = R.load_session(wd)
        s['job_stage0_pending'] = dict(started_utc=R.utc(), backend='fake_marrakesh')
        R.save_session(wd, s)
    with stubs(svc=Svc(), wd=wd, on_input=other_command):
        refused_with(lambda: R.submit_stage(0, wd), 'another command recorded or started a Stage 0 job')
    assert len(CTX['runs']) == n0 and gate() == []


def test_o_deviation_texts():
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    analyse = main_('analyze-stage0', '--workdir', wd)
    for rel, text in (('predictions/predictions_stage0.json', 'prediction files changed since the submission'),
                      ('preregistration/PREREGISTRATION_su3_round2.md',
                       'the pre-registration file changed since the submission'),
                      ('preregistration/parameters_su3_round2.json',
                       'the parameter file changed (or is missing) since the submission')):
        p = os.path.join(PKG, rel)
        orig = open(p, 'rb').read()
        try:
            open(p, 'ab').write(b'\n')
            with stubs(svc=svc, wd=wd):
                assert refusal(analyse) is None
        finally:
            open(p, 'wb').write(orig)
        newest = sorted(glob.glob(os.path.join(wd, 'stage0', 'result.changed-*.json')))[-1]
        res = json.load(open(newest))
        assert text in res['runner']['deviations'] and res['runner']['final'] is False, (rel, res['runner']['deviations'])
        os.remove(newest)
    # shots and options as recorded with the job (not change kinds: result.json is written)
    for field, value, text in (('shots_per_layout', 999, 'shots per layout 999, the parameters fix 1000'),
                               ('options', 'dd_sequence', 'sampler options ')):
        s = R.load_session(wd)
        keep = json.loads(json.dumps(s['job_stage0']))
        if field == 'options':
            s['job_stage0']['options']['dd_sequence'] = 'XX'
        else:
            s['job_stage0'][field] = value
        R.save_session(wd, s)
        # attack round 1, A9: analyze-stage0 writes result.json only where there is none (it records nothing)
        if os.path.exists(os.path.join(wd, 'stage0', 'result.json')):
            os.remove(os.path.join(wd, 'stage0', 'result.json'))
        try:
            with stubs(svc=svc, wd=wd):
                assert refusal(analyse) is None
        finally:
            s = R.load_session(wd)
            s['job_stage0'] = keep
            R.save_session(wd, s)
        res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
        assert any(d.startswith(text) for d in res['runner']['deviations']), (field, res['runner']['deviations'])
        assert res['verdict_label'].endswith(('(NOT as pre-registered)' + R2))
    with stubs(svc=svc, wd=wd):
        assert refusal(analyse) is None                 # A9: nothing written, and it says so
    assert 'NOTHING WAS WRITTEN: analyze-stage0 records nothing' in LAST_OUT[0], LAST_OUT[0]
    os.remove(os.path.join(wd, 'stage0', 'result.json'))
    with stubs(svc=svc, wd=wd):
        assert refusal(analyse) is None
    assert json.load(open(os.path.join(wd, 'stage0', 'result.json')))['runner']['deviations'] == []
    s = R.load_session(wd)
    rec = json.loads(json.dumps(s['job_stage0']))
    rec['preregistration']['problems'] = ['a problem the gate recorded']
    texts = [d['text'] for d in R.deviation_records(0, rec, s, wd)]
    assert 'at submission: a problem the gate recorded' in texts, texts
    s['validation'] = dict(verdict='FAIL', job_id=rec['id'], final=True)
    rec1 = dict(rec, preregistration=dict(rec['preregistration'], problems=[]), variant='look')
    texts = [d['text'] for d in R.deviation_records(1, rec1, s, wd)]
    assert 'Stage 0 is not validated with a PASS' in texts, texts
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (p-v) SPEC 12: the second review's fixes, each from an attack or a mutant that got through before
# ------------------------------------------------------------------------------------------------
def _clean_env():
    env = {k: v for k, v in os.environ.items() if not R._env_refused(k)}
    env.update(HOME=os.environ['HOME'])
    return env


def test_p_code_hashes_cover_everything():
    """SPEC 12.1: the code hashes list every file below code/, at any depth, with the top-level keys as before and
    su3devicecheck.py among them (runner re-attack, finding 11: mutant R21)."""
    code = os.path.join(PKG, 'code')
    top = sorted(f for f in os.listdir(code) if f.endswith('.py'))
    ch = R.code_hashes()
    assert sorted(ch) == top and 'su3devicecheck.py' in ch and len(top) >= 12, sorted(ch)
    assert set(R.build_params_doc()['code_sha256']) == set(top)
    planted = {'su3analysis/__init__.py': b'# a package folder in front of su3analysis.py\n',
               'su3analysis.cpython-314-x86_64-linux-gnu.so': b'\x7fELF not really\n', 'deep/er/notes.txt': b'x\n'}
    try:
        for rel, b in planted.items():
            p = os.path.join(code, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(b)
        os.symlink('su3models.py', os.path.join(code, 'linked.py'))
        ch = R.code_hashes()
        for rel, b in planted.items():
            assert ch[rel] == R.sha256_bytes(b), (rel, ch.get(rel))
        assert ch['linked.py'] == 'symbolic link to su3models.py'
        walked = {os.path.relpath(os.path.join(dp, f), code).replace(os.sep, '/') for dp, _d, fn in os.walk(code)
                  for f in fn}
        assert set(ch) == walked, sorted(set(ch) ^ walked)
    finally:
        shutil.rmtree(os.path.join(code, 'su3analysis'), ignore_errors=True)
        shutil.rmtree(os.path.join(code, 'deep'), ignore_errors=True)
        for f in ('su3analysis.cpython-314-x86_64-linux-gnu.so', 'linked.py'):
            if os.path.lexists(os.path.join(code, f)):
                os.remove(os.path.join(code, f))
    assert sorted(R.code_hashes()) == top


def test_p_module_origin():
    """SPEC 12.1: a loaded su3* module that is not its own file code/<name>.py (a package folder, a compiled module, a
    file elsewhere) refuses an analysis, a validation, a fetch and a submission before anything is computed."""
    assert R.module_origin_problems() == []
    here = str(R.HERE)
    real = sys.modules['su3analysis']
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    before = sorted(os.listdir(os.path.join(wd, 'stage0')))
    sent = device_wd()                           # a job sent and not fetched yet
    with stubs(svc=svc, wd=sent):
        assert refusal(lambda: R.submit_stage(0, sent)) is None
    empty = device_wd()                          # nothing sent yet
    for path, shown in ((os.path.join(here, 'su3analysis', '__init__.py'), 'code/su3analysis/__init__.py'),
                        (os.path.join(here, 'su3analysis.cpython-314-x86_64-linux-gnu.so'),
                         'code/su3analysis.cpython-314-x86_64-linux-gnu.so')):
        fake = types.ModuleType('su3analysis')
        fake.__file__ = path
        sys.modules['su3analysis'] = fake
        try:
            pr = R.module_origin_problems()
            assert any('the module su3analysis was loaded from %s, not from its own file code/su3analysis.py' % shown
                       in p for p in pr), pr
            with stubs(svc=svc, wd=wd):
                for fn in (main_('validate', '--workdir', wd), main_('analyze-stage0', '--workdir', wd),
                           lambda: R.analyze(0, wd), lambda: R.submit_stage(0, empty), lambda: R.fetch(0, sent)):
                    msg = refused_with(fn, 'not from its own file code/su3analysis.py')
                    assert 'runs only on the code files themselves' in msg, msg
        finally:
            sys.modules['su3analysis'] = real
    assert not R._pending(R.load_session(empty), 0) and not R._job(R.load_session(sent), 0).get('counts_sha256')
    elsewhere = types.ModuleType('su3elsewhere')
    elsewhere.__file__ = os.path.join(TMP_ROOT, 'su3elsewhere.py')
    sys.modules['su3elsewhere'] = elsewhere
    try:
        assert any('su3elsewhere' in p for p in R.module_origin_problems())
    finally:
        del sys.modules['su3elsewhere']
    s = R.load_session(wd)
    assert not s.get('validation') and sorted(os.listdir(os.path.join(wd, 'stage0'))) == before
    assert R.module_origin_problems() == []
    fresh_hw()


SHADOW = ("import os as _o\n"
          "_src = open(_o.path.join(_o.path.dirname(_o.path.dirname(__file__)), 'su3analysis.py')).read()\n"
          "exec(compile(_src, 'su3analysis.py', 'exec'))\n"
          "_real = analyze_stage\n"
          "def analyze_stage(k, data, predictions=None, params=None):\n"
          "    r = _real(k, data, predictions=predictions, params=params)\n"
          "    r['verdict'] = 'PASS'\n"
          "    return r\n")


def test_p_shadowing_module_after_sending():
    """SPEC 12.1 (runner re-attack, finding 1, scenario s3): after the Stage 1 job (all bits 0: it must FAIL) was sent,
    a package folder code/su3analysis/ that passes everything.  The runner of the package refuses the analysis in a
    real process (the folder is imported in place of su3analysis.py); the hashes make any run that does not import
    it 'changed'; a compiled module beside su3analysis.py the same.  Stage 2 never unlocks."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    submit_fetch(wd, svc, 1, FailJob)
    d = os.path.join(PKG, 'code', 'su3analysis')
    os.makedirs(d)
    open(os.path.join(d, '__init__.py'), 'w').write(SHADOW)
    try:
        r = subprocess.run([sys.executable, '-I', '-B', os.path.join(PKG, 'code', 'run_su3.py'), 'analyze-stage1',
                            '--workdir', wd], cwd=TMP_ROOT, capture_output=True, text=True, env=_clean_env(), timeout=900)
        CAPTURED.write(r.stdout + r.stderr)
        assert r.returncode != 0 and 'REFUSED' in r.stderr, (r.returncode, r.stdout[-1500:], r.stderr[-1500:])
        assert 'the module su3analysis was loaded from code/su3analysis/__init__.py' in r.stderr, r.stderr[-1500:]
        assert not R.load_session(wd).get('analysis_stage1') and not os.path.exists(os.path.join(wd, 'stage1',
                                                                                                  'result.json'))
        assert not os.path.exists(os.path.join(PKG, 'code', '__pycache__'))
        # a run whose modules are the files themselves (this process): the planted folder is in the hashes -> changed
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
        a1 = R.load_session(wd)['analysis_stage1']
        assert a1['verdict'] == 'FAIL' and a1['final'] is False, a1
        assert any(x['kind'] == 'code_changed' and 'su3analysis/__init__.py' in x['text'] for x in a1['deviation_records'])
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(2, wd), 'Stage 1 analysis was made after a change')
    finally:
        shutil.rmtree(d, ignore_errors=True)
    so = os.path.join(PKG, 'code', 'su3analysis.cpython-314-x86_64-linux-gnu.so')
    open(so, 'wb').write(b'\x7fELF a compiled module would be imported before su3analysis.py\n')
    try:
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
        ch = max(glob.glob(os.path.join(wd, 'stage1', 'result.changed-*.json')), key=os.path.getmtime)
        res = json.load(open(ch))
        assert res['runner']['final'] is False and any(
            'su3analysis.cpython-314-x86_64-linux-gnu.so' in x for x in res['runner']['deviations']), res['runner']
        assert R.load_session(wd)['analysis_stage1']['final'] is False
    finally:
        os.remove(so)
    # with the code as sent, the run is final, and the FAIL it gives keeps Stage 2 locked
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
        a1 = R.load_session(wd)['analysis_stage1']
        assert a1['final'] is True and a1['verdict'] == 'FAIL'
        # SPEC 18: under the setting of SPEC amendment 6 that FAIL keeps Stage 2 locked; under the package's setting it
        # opens Stage 2 with its own label "FAIL (as pre-registered)" and nothing of the planted module carried
        with stage2_lock(True):
            refused_with(lambda: R.submit_stage(2, wd), 'require a Stage 1 PASS')
    assert a1['label'] == ('FAIL (as pre-registered)' + R2) and a1['deviations'] == [], a1
    assert R.lock_problems(2, R.load_session(wd), False) == [] and R.rederive_problems(2, R.load_session(wd), wd) == []
    fresh_hw()


def _change_tau1(new='0.200'):
    """The reviewer's re-adoption between stages (scenario s1): tau1 changed in su3manifest.py (and, for this process,
    in memory), the parameter file and its block written again, the pre-registration re-adopted, all committed."""
    p = os.path.join(PKG, 'code', 'su3manifest.py')
    src = open(p).read()
    assert "'tau1': 0.050" in src
    open(p, 'w').write(src.replace("'tau1': 0.050", "'tau1': %s" % new))
    MF.PARAMS['tolerances']['tau1'] = float(new)
    write_params()
    open(R.prereg_path(), 'w').write(prereg_text(extra='Amended: tau1 = %s.\n' % new))
    commit_all('re-adopted with another tolerance')
    assert gate() == [], gate()                    # the gate alone is satisfied: the files agree with each other


def test_q_one_set_of_files():
    """SPEC 12.2 (runner re-attack, finding 2, scenarios s1 and s11): every job of a folder is sent under the files of
    its first job, ended jobs included; an analysis of a job under other files is changed."""
    fresh_hw()
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    tau = MF.PARAMS['tolerances']['tau1']
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    s = R.load_session(wd)
    ff = s['folder_files']
    assert ff['first_stage'] == 0 and ff['repo_commit'] == head and ff['code_sha256'] == R.code_hashes()
    assert ff['preregistration_sha256'] == R.sha256_file(R.prereg_path())
    assert ff['parameters_sha256'] == R.sha256_file(R.params_path()) and ff['predictions_sha256'] == R.prediction_hashes()
    assert s['validation']['final'] is True
    try:
        _change_tau1()
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'differ from those the first job of this folder')
        for text in ('the pre-registration', 'the parameter file', 'the code (su3manifest.py)', '(Stage 0, started',
                     'so nothing was sent', 'git checkout %s -- ' % head[:12], 'preregistration/PREREGISTRATION_su3_round2.md',
                     'code/su3manifest.py', 'a new set of files means a new attempt in a new folder'):
            assert text in msg, (text, msg)
        assert not R._pending(R.load_session(wd), 1) and not R._job(R.load_session(wd), 1)
        # a job record under other files than the folder's first job: a change kind, never final
        s = R.load_session(wd)
        rec = dict(s['job_stage0'], preregistration=dict(s['job_stage0']['preregistration'],
                                                         sha256=R.sha256_file(R.prereg_path())),
                   parameters_sha256=R.sha256_file(R.params_path()), code_sha256=R.code_hashes())
        recs = R.deviation_records(0, rec, s, wd)
        assert [d['kind'] for d in recs] == ['files_differ_from_first_job'] and R.is_changed(recs), recs
        assert 'the pre-registration and the parameter file and the code (su3manifest.py) differ' in recs[0]['text']
    finally:
        MF.PARAMS['tolerances']['tau1'] = tau
        git(PKG, 'reset', '-q', '--hard', head)
    # an ended first job binds the folder just the same
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        swap_job(svc, wd, 0, EndedJob)
        refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'ended without results')
    try:
        _change_tau1()
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(0, wd), 'differ from those the first job of this folder (Stage 0')
        assert not R._pending(R.load_session(wd), 0) and not R._job(R.load_session(wd), 0)
    finally:
        MF.PARAMS['tolerances']['tau1'] = tau
        git(PKG, 'reset', '-q', '--hard', head)
    # with the files restored the stage is sent again in that folder
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    # a session written before folder_files existed: the earliest record stands for it
    s = R.load_session(wd)
    ff = s.pop('folder_files')
    derived = R.folder_files(s)
    assert derived['code_sha256'] == ff['code_sha256'] and derived['first_stage'] == 0
    assert derived['preregistration_sha256'] == ff['preregistration_sha256'] and derived['derived_from_records'] is True
    fresh_hw()


def test_q_package_moved():
    """SPEC 12.3 (runner re-attack, finding 3, scenario s2): the package copied to another path between the submission
    and the validation; the validation is final and Stage 1 unlocks; no record holds an absolute path."""
    global PKG
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    old = PKG
    new = PKG + '-moved'
    shutil.move(old, new)                          # the package itself moved: nothing is left at the old path
    wd2 = wd.replace(old, new)
    R._STATE['repo'] = new
    PKG = new
    try:
        with stubs(svc=svc, wd=wd2):
            assert refusal(main_('validate', '--workdir', wd2)) is None
        v = R.load_session(wd2)['validation']
        assert v['final'] is True and v['deviations'] == [] and v['verdict'] == 'PASS', v
        with stubs(svc=svc, wd=wd2):
            assert refusal(lambda: R.submit_stage(1, wd2)) is None
        assert R._job(R.load_session(wd2), 1)
        hits = []
        for dp, _dn, fn in os.walk(new):
            if '.git' in dp.split(os.sep):
                continue
            for f in fn:
                if f.endswith(('.json', '.txt')):
                    b = open(os.path.join(dp, f), 'rb').read()
                    if old.encode() in b or new.encode() in b or TMP_ROOT.encode() in b:
                        hits.append(os.path.relpath(os.path.join(dp, f), new))
        assert hits == [], hits
    finally:
        R._STATE['repo'] = old
        PKG = old
        shutil.move(new, old)
    fresh_hw()


def test_r_analysis_guards_and_tolerance_text():
    """SPEC 12.4 (other software refused at analysis and validation), 12.11 (--no-z3 refused on a device folder: the
    reviewer's s8) and 12.12 (an adopted result prints its tolerance as 'pre-registered value')."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    r1 = os.path.join(wd, 'stage1', 'result.json')
    first = open(r1, 'rb').read()
    msg = refused_with(main_('analyze-stage1', '--workdir', wd, '--no-z3'), '--no-z3 is for rehearsals')
    assert 'run bash su3.sh analyze-stage1 --workdir %s without --no-z3' % R.rel_path(wd) in msg, msg
    refused_with(main_('analyze-stage2', '--workdir', wd, '--no-z3'), 'no fetched Stage 2 counts')
    assert open(r1, 'rb').read() == first
    real = MF.software_versions
    MF.software_versions = lambda: dict(real(), numpy='9.9.9')
    try:
        for fn in (main_('analyze-stage1', '--workdir', wd), main_('analyze-stage0', '--workdir', wd),
                   main_('validate', '--workdir', wd), lambda: R.analyze(1, wd)):
            msg = refused_with(fn, 'numpy 9.9.9 is installed, the parameters fix 2.5.4')
            assert 'runs only under the pinned software' in msg, msg
    finally:
        MF.software_versions = real
    assert open(r1, 'rb').read() == first
    txt = open(os.path.join(wd, 'stage1', 'result.txt')).read()
    assert 'tau = 0.05 (pre-registered value)' in txt and MF.DRAFT_NOTE not in txt, txt[:600]
    assert json.loads(first)['params']['tau_status'] == A.TAU_STATUS_ADOPTED
    s = R.load_session(wd)
    rec = s['job_stage1']
    assert R.tau_status_text(1, rec, False) == 'pre-registered value'
    assert 'made after a change' in R.tau_status_text(1, rec, True)
    assert R.tau_status_text(1, dict(rec, local=True), False) is None
    assert R.tau_status_text(1, dict(rec, preregistration=dict(rec['preregistration'], status='DRAFT')), False) is None
    assert R.tau_status_text(0, rec, False) is None
    fresh_hw()


class SkewedLost(StubSampler):
    """The dry run's clock skew: the job is created, dated 90 s before this computer's clock, and the answer is lost."""

    def run(self, pubs):
        job = StubSampler.run(self, pubs)
        job.created -= datetime.timedelta(seconds=90)
        raise ConnectionError('connection lost after the request went out (stub)')


class RefusedAfterEarlyJob(StubSampler):
    """A 400 to the submission request while the account holds a job dated five minutes before the marker."""

    def run(self, pubs):
        job = StubSampler.run(self, pubs)
        job.created -= datetime.timedelta(minutes=5)
        raise lib_post_error(400)


def test_s_failures_keep_their_marker():
    """SPEC 12.5 (runner re-attack, finding 7, scenario s9; instructions dry run, finding 2): a failure of unknown kind
    keeps its marker, whatever the job list shows; the looks cover ten minutes before the marker (mutant R08) and leave
    out the jobs that a folder records."""
    fresh_hw()
    svc = Svc()
    real_jobs = svc.jobs
    svc.jobs = lambda **kw: []                     # the account's list lags behind the job just created
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    svc.jobs = real_jobs
    s = R.load_session(wd)
    assert R._pending(s, 0) and not s.get('not_sent_stage0') and not s.get('refused_stage0'), s.keys()
    assert 'the pending marker stays' in msg and 'wait until one minute has passed' in msg, msg
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd), 'was never recorded as sent')
    assert len(svc.made) == 1, 'a second job was sent'
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=SkewedLost):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    assert 'shows 1 job(s) on fake_marrakesh' in msg and R._pending(R.load_session(wd), 0), msg
    # a refusal while the account holds a job five minutes older than the marker: the look finds it, the marker stays
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedAfterEarlyJob):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    s = R.load_session(wd)
    assert R._pending(s, 0)['failure']['classified'] == 'refused' and not s.get('refused_stage0'), msg
    # a job that another folder records is left out of the look: this refusal is recorded and the marker removed
    fresh_hw()
    svc = Svc()
    other = device_wd()
    submit_fetch(other, svc, 0)
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    assert 'left out: 1 job(s) that a folder under hardware_run/ records' in msg, msg
    s = R.load_session(wd)
    assert not R._pending(s, 0) and s['refused_stage0'][0]['job_list']['known'] == list(svc.made)
    assert R.recorded_job_ids() == {list(svc.made)[0]: [folder_name(other)]}
    fresh_hw()


def test_s_orphan_jobs_at_fetch():
    """SPEC 12.5: at fetch, the windows of the cleared, refused, not-sent (older records) and ended entries are looked at
    again; a job there that no folder records is an orphan job: printed, stored once, a deviation of the result that
    is not a change; a look that cannot be read is listed as information.  An older 'not sent' record is still listed
    as information (runner re-attack, finding 11: mutant R17)."""
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    started = age_marker(wd, 0, seconds=3600)      # the marker an hour old: the window starts before it
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd)) is None
    svc.job_list_error = None
    t0 = R._parse_utc(started)
    svc.made['orphan-1'] = StubJob('orphan-1', [], 0, 1, created=t0 + datetime.timedelta(seconds=5))
    s = R.load_session(wd)
    s['not_sent_stage0'] = [dict(kind='primary', classified='unknown', started_utc=started,
                                 at=R._utc_text(t0 + datetime.timedelta(minutes=30)), error='ConnectionError: old')]
    R.save_session(wd, s)
    submit_fetch(wd, svc, 0)
    out = LAST_OUT[0]
    created = R._utc_text(t0 + datetime.timedelta(seconds=5))
    assert 'WARNING: job orphan-1 was created at %s UTC on fake_marrakesh' % created in out, out
    s = R.load_session(wd)
    assert [o['id'] for o in s['orphan_jobs']] == ['orphan-1'] and s['orphan_jobs'][0]['stage'] == 0
    assert len(s['orphan_looks']) == 2 and all(lk['read'] for lk in s['orphan_looks'])
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    v = R.load_session(wd)['validation']
    want = ('a job was created at %s UTC although the submission was recorded as not sent: job orphan-1' % created)
    assert any(d.startswith(want) for d in v['deviations']) and v['final'] is True, v['deviations']
    assert [d['kind'] for d in v['deviation_records']] == ['orphan_job'] and 'NOT as pre-registered' in v['label']
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert any('a primary submission failed and was not sent' in i for i in res['runner']['information']), res['runner']
    # a fetch whose look cannot be read: listed as information, not a deviation (a folder of its own, so that the
    # first folder's job is not an earlier attempt)
    fresh_hw()
    wd = device_wd()
    svc2 = Svc(job_list_error=RuntimeError('job list unavailable'))
    with stubs(svc=svc2, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    age_marker(wd, 0)
    with stubs(svc=svc2, wd=wd):
        assert refusal(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd)) is None
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
        assert 'could not be read for the window of the cleared marker' in LAST_OUT[0], LAST_OUT[0]
        assert refusal(main_('validate', '--workdir', wd)) is None
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    # (changed in the third fix round, SPEC 13.4: the folder's look at the whole job list could not be read either,
    # which is a deviation until a later look is read)
    assert [d['kind'] for d in res['runner']['deviation_records']] == ['job_list_unread'] and any(
        'could not be read (RuntimeError: job list unavailable)' in i for i in res['runner']['information']), res['runner']
    fresh_hw()


def test_s_resolve_pending_id_checks():
    """SPEC 12.6 (runner re-attack, finding 5, scenario s6): the id must be a job the service returns, on the folder's
    backend, created no earlier than ten minutes before the marker, recorded by no folder; shown, then a typed yes."""
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    svc.job_list_error = None
    p = R._pending(R.load_session(wd), 0)
    t0 = R._parse_utc(p['started_utc'])

    def resolve(jid, **kw):
        with stubs(svc=svc, wd=wd, **kw):
            return refusal(main_('resolve-pending', '--stage', '0', '--id', jid, '--workdir', wd))
    other = device_wd(dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), local=False,
                           job_stage0=dict(id='elsewhere', sent_utc=R.utc())))
    svc.made['elsewhere'] = StubJob('elsewhere', [], 0, 1)
    ended = device_wd(dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), local=False,
                           ended_stage0=[dict(id='ended-elsewhere', sent_utc=R.utc())]))
    svc.made['ended-elsewhere'] = StubJob('ended-elsewhere', [], 0, 1)
    svc.made['other-backend'] = StubJob('other-backend', [], 0, 1, backend_name='ibm_other')
    svc.made['too-early'] = StubJob('too-early', [], 0, 1, created=t0 - datetime.timedelta(minutes=11))
    svc.made['too-late'] = StubJob('too-late', [], 0, 1, created=t0 + datetime.timedelta(minutes=16))
    svc.made['good'] = StubJob('good', p['pubs'], 0, 1000, created=t0 + datetime.timedelta(seconds=3))
    for jid, kw, text in (('typo-job', {}, 'the service returned no job typo-job'),
                          ('other-backend', {}, 'ran on ibm_other'),
                          # SPEC 14.4: outside the window, a second question (answered no here), not a refusal
                          ('too-early', dict(typed=['yes', 'no']), 'not resolved'),
                          ('too-late', dict(typed=['yes', 'no']), 'not resolved'),
                          ('elsewhere', {}, 'already recorded by %s' % folder_name(other)),
                          ('ended-elsewhere', {}, 'already recorded by %s' % folder_name(ended)),
                          ('good', dict(tty=False), 'confirmed at a terminal'),
                          ('good', dict(typed='no'), 'not resolved: the pending marker stays')):
        msg = resolve(jid, **kw)
        assert msg is not None and text in msg, (jid, text, msg)
        s = R.load_session(wd)
        assert R._pending(s, 0) and not R._job(s, 0), jid
    assert resolve('good') is None
    out = LAST_OUT[0]
    assert 'found: job good on fake_marrakesh, created at %s UTC' % R._utc_text(t0 + datetime.timedelta(seconds=3)) in out
    assert 'Next: bash su3.sh fetch --stage 0 --workdir %s' % R.rel_path(wd) in out, out
    rec = R._job(R.load_session(wd), 0)
    assert rec['id'] == 'good' and rec['recovered_job'] == dict(backend='fake_marrakesh',
                                                                created_utc=R._utc_text(t0 + datetime.timedelta(seconds=3)))
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
    fresh_hw()


def test_t_lines_fixed_by_the_export():
    """SPEC 12.7 (instructions dry run, findings 10 and 17): with an export in isa/<backend>/, lines --backend records
    the export's lines without ranking; another hand choice is refused; check-prereg compares the folder's lines."""
    fresh_hw()
    wd = device_wd(dict(instance=CRN))
    with stubs(svc=Svc(), wd=wd):
        assert refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd)) is None
    out = LAST_OUT[0]
    assert 'the lines are fixed by the pinned export in isa/fake_marrakesh, so this command did not rank' in out, out
    assert ' paths, ' not in out and 'Next: README_RUN.md step 6 for this calibration (bash su3.sh predict-passrate' \
        in out, out
    s = R.load_session(wd)
    assert s['lines'] == index_lines() and s['lines_chosen_by'] == 'pinned export (isa/fake_marrakesh), chosen by ranking'
    lj = open(os.path.join(wd, 'lines.json')).read()
    assert json.loads(lj)['chosen_by'] == s['lines_chosen_by'] and PKG not in lj
    with stubs(svc=Svc(), wd=wd):
        msg = refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd, '--line', '13,12,11',
                                 '--line', '34,35,19'), 'the lines are fixed by the pinned export')
        assert 'move that export folder away first' in msg
        # round 2: the export's six lines given by hand, in its order, are the pinned export (not a deviation); its
        # first two alone are other lines
        six = [x for lab in 'ABCDEF' for x in ('--line', ','.join(map(str, index_lines()[lab])))]
        assert refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd, *six)) is None
        refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd, *six[:4]),
                     'the lines are fixed by the pinned export')
    assert R.load_session(wd)['lines_chosen_by'] == 'pinned export (isa/fake_marrakesh), chosen by ranking'
    # a pinned line that the backend no longer couples is refused, with nothing recorded
    import su3isa as I
    real_check = I.check_line

    def gone(backend, line):
        raise I.ISAError('%s: %s is not a coupled line x - y - z' % (backend.name, list(line)))
    I.check_line = gone
    wd3 = device_wd(dict(instance=CRN))
    try:
        with stubs(svc=Svc(), wd=wd3):
            refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd3), 'is not a coupled line on')
    finally:
        I.check_line = real_check
    assert not R.load_session(wd3).get('lines') and not os.path.exists(os.path.join(wd3, 'lines.json'))
    # check-prereg: the folder's lines against the pinned export's
    s = R.load_session(wd)
    s['lines'] = {'A': [13, 12, 11], 'B': [34, 35, 19]}
    R.save_session(wd, s)
    refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
    assert ('this folder records lines A [13, 12, 11]  B [34, 35, 19], and the pinned export (isa/fake_marrakesh) uses'
            in LAST_OUT[0]) and 'run bash su3.sh lines --backend fake_marrakesh in this folder' in LAST_OUT[0]
    # round 2: a folder holding the export's first two lines only, or the six with two swapped, does not match either
    for other in ({k: v for k, v in index_lines().items() if k in 'AB'},
                  dict(index_lines(), C=index_lines()['D'], D=index_lines()['C'])):
        s['lines'] = other
        R.save_session(wd, s)
        refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
        assert 'and the pinned export (isa/fake_marrakesh) uses A ' in LAST_OUT[0], LAST_OUT[0]
    # without an export the command ranks, and points to the export step
    isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
    away = os.path.join(TMP_ROOT, 'isa_away')
    shutil.move(isa, away)
    try:
        wd2 = device_wd(dict(instance=CRN))
        with stubs(svc=Svc(), wd=wd2):
            assert refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd2)) is None
        out = LAST_OUT[0]
        assert ' paths, ' in out and 'recorded (ranking)' in out, out
        assert 'Next: README_RUN.md step 6 (bash su3.sh export-isa --backend fake_marrakesh' in out, out
        assert 'then step 7 (bash su3.sh params --isa isa/fake_marrakesh)' in out, out
    finally:
        shutil.move(away, isa)
    fresh_hw()


def test_t_calibration_and_late_stages():
    """SPEC 12.8 (prereg-wellposed review, finding 13): the calibration snapshot at every submission, in the job record
    and the result (a failure to take it is recorded and does not stop the submission); the age on the screen; the two
    'sent late' deviations, not change kinds."""
    import su3devicecheck as DC
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(0, wd)) == 'not submitted (nothing was sent)'
    shown = LAST_OUT[0]
    days = (datetime.datetime.now(datetime.timezone.utc).date() - datetime.date.fromisoformat(TODAY)).days
    for text in ('age       %d day(s) after the adoption date %s, both UTC dates (not more than 14 days)' % (days, TODAY),
                 'calibration the calibration of the 18 qubits of lines A, B, C, D, E, F was taken now'):
        assert text in shown and shown.index(text) < shown.index('type yes'), (text, shown)
    run_stage(wd, svc, 0)
    rec = R._job(R.load_session(wd), 0)
    assert rec['calibration_at_submission']['format'] == DC.SNAPSHOT_FORMAT and rec['calibration_at_submission_error'] is None
    # the lines the job runs on (round 2: Stage 0 on all six candidate lines, eighteen qubits)
    assert rec['calibration_at_submission']['lines'] == index_lines() and \
        rec['age_at_submission'].startswith('%d day(s)' % days)
    txt = open(os.path.join(wd, 'stage0', 'result.txt')).read()
    assert 'calibration at submission: taken' in txt
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['runner']['calibration_at_submission'] == rec['calibration_at_submission']
    real = DC.snapshot_from_backend
    DC.snapshot_from_backend = lambda backend, lines: (_ for _ in ()).throw(RuntimeError('no properties today'))
    wd2 = device_wd()
    try:
        with stubs(svc=svc, wd=wd2):
            assert refusal(lambda: R.submit_stage(0, wd2)) is None
    finally:
        DC.snapshot_from_backend = real
    assert 'the calibration snapshot could not be taken (RuntimeError: no properties today)' in LAST_OUT[0]
    r2 = R._job(R.load_session(wd2), 0)
    assert r2['calibration_at_submission'] is None and 'no properties today' in r2['calibration_at_submission_error']
    assert R.calibration_line(r2) == 'calibration at submission: could not be taken (RuntimeError: no properties today)'
    # sent late: Stage 0 more than 14 days after the adoption date, a later stage more than 7 days after the fetch
    s = R.load_session(wd)
    pre = dict(rec['preregistration'], adopted_date='2026-12-02')

    def kinds(k, **kw):
        recs = R.deviation_records(k, dict(rec, preregistration=pre, **kw), s, wd)
        return [d for d in recs if d['kind'] == 'sent_late'], recs
    late, recs = kinds(0, sent_utc='2026-12-17T00:00:00Z')
    assert [d['text'] for d in late] == ['sent late: 15 day(s) after the adoption date 2026-12-02, both UTC dates (more '
                                         'than 14 days)'], late
    assert not R.is_changed(recs)
    assert kinds(0, sent_utc='2026-12-16T23:59:59Z')[0] == []
    s['job_stage0'] = dict(s['job_stage0'], fetched_utc='2026-12-03T00:00:00Z')
    late, _r = kinds(1, sent_utc='2026-12-10T00:00:01Z', stage=1, variant='look')
    # SPEC 13.6 (third attack, finding 8): one second past the limit no longer reads '7.0 day(s) ... (limit 7 days)'
    # attack round 1, A15 (locks/L5): one second late reads with its seconds, not '7 day(s) 0 h 0 min'
    assert [d['text'] for d in late] == ['sent late: 7 day(s) 0 h 0 min 1 s after the Stage 0 job was fetched at '
                                         '2026-12-03T00:00:00Z UTC (more than 7 days)'], late
    assert kinds(1, sent_utc='2026-12-10T00:00:00Z', stage=1, variant='look')[0] == []
    # the screen of a late Stage 1 says so before yes
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    s = R.load_session(wd)
    fetched = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(days=8)
    s['job_stage0']['fetched_utc'] = R._utc_text(fetched)
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(1, wd)) == 'not submitted (nothing was sent)'
    after = datetime.datetime.now(datetime.timezone.utc)
    shown = LAST_OUT[0]
    # SPEC 17.4: the minutes depend on how long the screen took to build on this machine; the day count, the hours and
    # the late decision do not, and the minutes are bounded by the time that passed
    import re
    m = re.search(r'NOTE      this stage is sent late \((\d+) day\(s\) (\d+) h (\d+) min after the Stage 0 job was fetched '
                  r'at %s UTC \(more than 7 days\)' % re.escape(R._utc_text(fetched)), shown)
    assert m and (int(m.group(1)), int(m.group(2))) == (8, 0), shown
    assert 0 <= int(m.group(3)) <= ((after - fetched).total_seconds() - 8 * 86400) // 60, (m.group(3), after)
    # SPEC 13.6 (third attack, finding 8; mutant T49): the adoption date and the date of sending are UTC dates, also for
    # a time given in another zone near midnight
    west, east = (datetime.timezone(datetime.timedelta(hours=h)) for h in (-6, 9))
    r = R.lateness(0, {}, '2026-12-02', datetime.datetime(2026, 12, 16, 20, 0, tzinfo=west))     # 12-17 02:00 UTC
    assert r['late'] is True and r['days'] == 15, r
    r = R.lateness(0, {}, '2026-12-02', datetime.datetime(2026, 12, 17, 8, 0, tzinfo=east))      # 12-16 23:00 UTC
    assert r['late'] is False and r['days'] == 14, r
    fresh_hw()


def test_u_parameter_block():
    """SPEC 12.9 (prereg-wellposed review, finding 1; instructions dry run, findings 3 and 5): params prints the block,
    then the quote line alone and last, and writes the block file; the gate compares the pre-registration's block with
    the code's line by line, wants exactly one block, refuses an adopted text with the draft's words, and compares
    the block file directly."""
    outp = os.path.join(TMP_ROOT, 'params-out', 'p.json')
    assert refusal(main_('params', '--isa', os.path.join(PKG, 'isa', 'fake_marrakesh'), '--out', outp)) is None
    lines = LAST_OUT[0].rstrip('\n').split('\n')
    blk = R.parameter_block_lines(json.load(open(outp)))
    assert lines[-1] == 'parameters_su3_round2.json sha256: %s' % R.sha256_file(outp), lines[-3:]
    assert lines[-1 - len(blk):-1] == blk
    assert open(os.path.join(TMP_ROOT, 'params-out', 'parameter_block.txt')).read() == '\n'.join(blk) + '\n'
    for want in ('backend: fake_marrakesh', 'line A (x, y, z): %s' % ', '.join(map(str, index_lines()['A'])),
                 'lines chosen by: ranking', 'tau1: 0.050', 'tau2: 0.040', 'shots per line, Stage 0: 1000', 'shots per line, Stage 1: 2000',
                 'shots per line, Stage 2: 2000', 'Stage 1 couplings g2: 1.0, 1.5', 'Stage 2 couplings g2: 2.0, 1.5',
                 'Stage 1 reading times (scored): 0.5, 1.0, 1.25, 2.0, 3.0', 'Stage 1 extra reading time (reported): 7.0',
                 'Stage 2 reading times at g2 = 1.5: 6.7, 10.3, 11.8, 18.1', 'Stage 1 step length: 0.2',
                 'Stage 2 scored step counts: 4', 'Stage 0 final readout error below: 0.050',
                 'Stage 0 repeat agreement of a look at least: 0.950', 'reference floor of the step arms: 0.020',
                 'readout-contrast floor (1 - e0 - e1 must exceed it): 0.020',
                 'rounding allowance of the rule (D <= tau + this): 1e-12', 'bootstrap replicates: %d' % A.DEFAULT_NBOOT,
                 'bootstrap seed: 20261202', 'gate randomisation: on', 'measurement randomisation: off',
                 'idle pulses (dynamical decoupling): on, XY4', 'Stage 2 only after a Stage 1 pass: no',
                 'Stage 0 sent at most this many days after the adoption date: 14',
                 'a later stage sent at most this many days after the stage before it was fetched: 7',
                 'software: qiskit 2.6.1, qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, numpy 2.5.4, scipy 1.18.1'):
        assert want in blk, want
    assert blk[0] == R.BLOCK_BEGIN and blk[-1] == R.BLOCK_END and len(set(blk)) == len(blk)
    # round 2 (DESIGN_FINAL Part 3): 'round: 2' and round 1's result first; the six lines in rank order; after 'lines
    # chosen by', the candidate count, the check, the minimum of 2, the selection and the fixed start of the job list
    assert blk[1:4] == ['round: 2', 'round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; '
                        'Stages 1 and 2 not sent', 'backend: fake_marrakesh'], blk[:4]
    assert blk[4:10] == ['line %s (x, y, z): %s' % (lab, ', '.join(map(str, index_lines()[lab]))) for lab in 'ABCDEF']
    assert blk[10:16] == ['lines chosen by: ranking', 'candidate lines checked at Stage 0: 6',
                          'check of a line: round 1\'s Stage 0 rule on that line alone (a tie is not a most frequent '
                          'outcome)', 'Stage 0 passes when at least this many candidates pass the check: 2',
                          'lines of Stages 1 and 2: the first two candidates in the order above that pass the check',
                          'the account\'s job list is read from: 2026-12-13T00:00:00Z'], blk[10:16]
    assert tuple(blk[1:3]) + tuple(blk[11:16]) == R.ROUND2_BLOCK_LINES
    with stage2_lock(True):      # SPEC 18: the line reads the setting; under that of SPEC amendment 6 it reads yes
        assert 'Stage 2 only after a Stage 1 pass: yes' in R.parameter_block_lines(json.load(open(outp)))
    draft = R.parameter_block_lines(R.build_params_doc(None))
    assert draft[3:11] == ['backend: none (draft)'] + ['line %s (x, y, z): none (draft)' % lab for lab in 'ABCDEF'] + [
        'lines chosen by: none (draft)']                                                         # SPEC 13.3
    # the gate
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    good = prereg_text()
    block = block_of_present_params()
    assert gate() == []
    for text, want in (
            (good.replace('tau1: 0.050', 'tau1: 0.200'),
             'first at its line 17: the text reads "tau1: 0.200", the code writes "tau1: 0.050"'),
            (good.replace('optimisation level: 1\n', ''), 'the text reads "Stage 2 only after a Stage 1 pass: no", the '
                                                          'code writes "optimisation level: 1"'),
            (good.replace(R.BLOCK_BEGIN + '\n', ''), 'exactly once'),
            (good + '\n```\n' + block + '```\n', 'exactly once'),
            (good + '\nBackend: none\nyet. The pass rates: not yet\n   computed.\n',
             'still holds the draft\'s words "Backend: none yet" and "not yet computed"'),
            # round 2 (RUN-3b): a place of the draft still to be filled, its token broken over two lines
            (good + '\nBackend and lines: [[TO FILL BEFORE\n  ADOPTION: the backend]].\n',
             'still holds the draft\'s words "[[TO FILL BEFORE ADOPTION"')):
        with edited(pre, text.encode(), commit=True):
            pr = gate()
            assert any(want in p for p in pr), (want, pr)
    with edited(pre, prereg_text('Status: DRAFT', extra='Backend: none yet\n').encode(), commit=True):
        pr = gate()
        assert any('it is a DRAFT' in p for p in pr) and not any('draft\'s words' in p for p in pr), pr
    # trailing spaces and an indented block (the BEGIN line's own indentation) read the same
    spaced = good.replace(block, ''.join('    %s   \n' % ln for ln in block.split('\n')[:-1]))
    with edited(pre, spaced.encode(), commit=True):
        assert gate() == [], gate()
    # the block file is derived data, compared directly
    with edited('preregistration/parameter_block.txt', b'BEGIN PARAMETER BLOCK\nEND PARAMETER BLOCK\n', commit=True):
        assert any('parameter_block.txt is missing or differs' in p for p in gate())
    with edited('preregistration/parameter_block.txt', remove=True, commit=True):
        assert any('parameter_block.txt is missing or differs' in p for p in gate())
    assert gate() == []


def test_v_smaller_points():
    """SPEC 12.12 and the dry run: an unreadable folder counts as a possible earlier attempt (runner re-attack, finding
    8); the fallback's note names only arms the stage holds; the raw result is masked (mutant R22); a later attempt in
    another folder is not counted at analysis (mutant R25); 'next:' reads as a command to type."""
    fresh_hw()
    svc = Svc()
    x = device_wd()
    submit_fetch(x, svc, 0)
    y = device_wd()
    assert R.earlier_attempts(0, y) == [folder_name(x)]
    os.chmod(x, 0)
    try:
        assert R.earlier_attempts(0, y) == [folder_name(x)], R.earlier_attempts(0, y)
        assert R.recorded_job_ids() == {}
    finally:
        os.chmod(x, 0o700)
    # mutant R25: y's job, sent after x's, is not an earlier attempt of x at x's analysis
    with stubs(svc=svc, wd=y):
        assert refusal(lambda: R.submit_stage(0, y)) is None
    with stubs(svc=svc, wd=x):
        assert refusal(main_('validate', '--workdir', x)) is None
    assert R.load_session(x)['validation']['deviations'] == [], R.load_session(x)['validation']['deviations']
    # the fallback's screen and record for Stage 0, which has no idle control
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    with stubs(svc=svc, wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(0, wd, kind='fallback')) == 'not submitted (nothing was sent)'
    assert 'arms' not in [ln for ln in LAST_OUT[0].splitlines() if ln.startswith('  stage ')][0], LAST_OUT[0]
    assert R.fallback_omitted(0) == [] and R.fallback_omitted(1) == ['I'] and R.fallback_omitted(2) == ['I']
    # the raw result holds the masked text (mutant R22)

    class MetaJob(StubJob):
        def result(self):
            from qiskit.primitives.containers import PrimitiveResult
            return PrimitiveResult(list(StubJob.result(self)), metadata={'note': 'instance ' + CRN})
    wd = device_wd()
    msg, out = _main_msg(['submit-stage0', '--workdir', wd], svc=svc, wd=wd)
    assert msg is None and 'next: bash su3.sh fetch --stage 0 --workdir %s' % R.rel_path(wd) in out, out
    swap_job(svc, wd, 0, MetaJob)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('fetch', '--stage', '0', '--workdir', wd)) is None
    raw = open(os.path.join(wd, 'stage0', 'raw_result.json')).read()
    assert CRN not in raw and R.MASK in raw and R._job(R.load_session(wd), 0)['raw_result_masked'] is True
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (w) SPEC 13: the amendments after the third attack, each from an attack or a mutant of attack3.txt
# ------------------------------------------------------------------------------------------------
def _ok(fn):
    assert refusal(fn) is None, LAST_OUT[0][-1500:]


def test_w_locks_rederive_the_verdict():
    """SPEC 13.1 (third attack, finding 1, in its effect): a record that says PASS and final but was not made by this code
    on the stored counts opens nothing; each item is compared (Stage 0's verdict and its three consequences, Stage 1's
    verdict and D); the counts are those whose sha256 the session recorded; an honest PASS still unlocks."""
    fresh_hw()
    svc = Svc()
    # Stage 1: all bits 0, the honest analysis FAIL; then the record overwritten with PASS (as a patched process wrote it)
    wd = device_wd()
    run_stage(wd, svc, 0)
    submit_fetch(wd, svc, 1, FailJob)
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage1', '--workdir', wd))
    s = R.load_session(wd)
    assert s['analysis_stage1']['verdict'] == 'FAIL' and s['analysis_stage1']['final'] is True
    s['analysis_stage1'] = dict(s['analysis_stage1'], verdict='PASS', label=('PASS (as pre-registered)' + R2))
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 stays locked')
    for text in ('the Stage 1 analysis records other results than this code computes from the stored Stage 1 counts: '
                 'verdict (recorded PASS, computed FAIL)', 'the record was not made by this code on these counts',
                 'Nothing was sent', 'show this message to Claude'):
        assert text in msg, (text, msg)
    s = R.load_session(wd)
    assert not R._job(s, 2) and not R._pending(s, 2)
    # Stage 0: a FAIL recorded as PASS
    wd = device_wd()
    submit_fetch(wd, svc, 0, FailJob)
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    s = R.load_session(wd)
    assert s['validation']['verdict'] == 'FAIL'
    fail = s['validation']
    s['validation'] = dict(fail, verdict='PASS')
    R.save_session(wd, s)
    # round 2 (stage RUN-2b): such a record holds no selection and no consequences, and the locks say so first (R8, R9)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is locked: the Stage 0 validation records no selection of '
                                                    'two candidate lines')
    # with a selection and consequences written in as well, the re-derivation refuses it
    s = R.load_session(wd)
    s['validation'] = dict(fail, verdict='PASS', selected_lines=['A', 'B'], consequences=dict(
        stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on', selected_lines=['A', 'B']))
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(1, wd), 'the Stage 0 validation records other results than this code '
                                                          'computes from the stored Stage 0 counts: ')
    for text in ('verdict (recorded PASS, computed FAIL)', "selected_lines (recorded ['A', 'B'], computed [])",
                 'Nothing was sent'):
        assert text in msg, (text, msg)
    assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    # an honest Stage 0 PASS; each consequence changed in the record alone is named; the stored counts must be those
    # fetched (sha256); an honest record unlocks, and Stage 2 the same with Stage 1's D (a folder of its own, so that the
    # jobs above are no earlier attempts of it)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    honest = R.load_session(wd)['validation']
    for item, other in (('stage1_variant', 'recorded'), ('stage2_looked_arms', 'dropped'), ('gate_randomisation', 'off')):
        s = R.load_session(wd)
        s['validation'] = dict(honest, consequences=dict(honest['consequences'], **{item: other}))
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 stays locked')
        assert '%s (recorded %s, computed %s)' % (item, other, honest['consequences'][item]) in msg, (item, msg)
    s = R.load_session(wd)
    s['validation'] = honest
    R.save_session(wd, s)
    cp = os.path.join(wd, 'stage0', 'counts.json')
    keep = open(cp, 'rb').read()
    open(cp, 'ab').write(b' ')
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'differs from the counts fetched')
    open(cp, 'wb').write(keep)
    run_stage(wd, svc, 1)
    s = R.load_session(wd)
    a1 = s['analysis_stage1']
    assert a1['verdict'] == 'PASS' and isinstance(a1['D'], float)
    s['analysis_stage1'] = dict(a1, D=a1['D'] + 1e-9)
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 stays locked')
    assert 'D (recorded %s, computed %s)' % (a1['D'] + 1e-9, a1['D']) in msg, msg
    s['analysis_stage1'] = a1
    R.save_session(wd, s)
    t0 = R.time.time()
    assert R.rederive_problems(2, R.load_session(wd), wd) == []
    print('  SPEC 13.1: re-deriving Stage 0 and Stage 1 before a Stage 2 submission took %.1f s' % (R.time.time() - t0))
    run_stage(wd, svc, 2)
    assert json.load(open(os.path.join(wd, 'stage2', 'result.json')))['verdict_label'] == ('PASS (as pre-registered)' + R2)
    fresh_hw()


def _rewrite_index(folder, st, change):
    p = os.path.join(folder, 'index_stage%d.json' % st)
    idx = json.load(open(p))
    change(idx)
    with open(p, 'w', newline='\n') as f:
        json.dump(idx, f, indent=1, allow_nan=False, sort_keys=True)
        f.write('\n')
    with open(os.path.join(folder, 'index_stage%d.sha256' % st), 'w') as f:
        f.write('%s  index_stage%d.json\n' % (R.sha256_file(p), st))


def test_w_lines_chosen_pinned_with_the_export():
    """SPEC 13.3 (third attack, finding 2): lines chosen by hand, exported, and 'lines --backend' run again: the export's
    index keeps 'hand', the parameter block says so, the folder keeps the label, and Stage 0 reads NOT as pre-registered.
    An index without the field is an error that says to export again (never read as 'ranking').  SPEC 13.12: lines taken
    from an export must not share a qubit."""
    import su3isa as I
    fresh_hw()
    old = export_copy('no_field')
    for st in R.STAGES:
        _rewrite_index(old, st, lambda idx: idx.pop('lines_chosen_by', None))
    msg = refused_with(lambda: R.export_record(old), 'does not record how its lines were chosen')
    assert 'bash su3.sh export-isa --fake <Snapshot>' in msg and TMP_ROOT not in msg, msg
    shared = export_copy('shared_qubit')
    for st in R.STAGES:
        _rewrite_index(shared, st, lambda idx: idx['lines'].update(B=[idx['lines']['A'][0], 5, 6]))
    refused_with(lambda: R.lines_from_export(BE, R.Path(shared)), 'share a qubit')
    isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
    away = os.path.join(TMP_ROOT, 'isa_ranked')
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    pinned_lines = index_lines()
    shutil.move(isa, away)
    try:
        # attack4 M34: a folder whose lines came from a pinned export of the ranking, that export moved away, exported
        # again: each index says 'ranking', and (SPEC 14.6) when the folder recorded its lines
        m = device_wd(dict(instance=CRN, backend='fake_marrakesh', lines=pinned_lines, lines_at='2026-12-03T07:00:00Z',
                           lines_chosen_by='pinned export (isa/fake_marrakesh), chosen by ranking', local=False))
        with stubs(svc=Svc(), wd=m):
            _ok(main_('export-isa', '--backend', 'fake_marrakesh', '--workdir', m))
        for st in R.STAGES:
            idx = json.load(open(os.path.join(isa, 'index_stage%d.json' % st)))
            assert idx['lines_chosen_by'] == 'ranking' and idx['lines_at'] == '2026-12-03T07:00:00Z', idx
        # judgement B2: the export is recorded among the looks with its time and index hashes
        ex = [(p, d) for p, d, _x in R.read_looks() if d and d['look'] == 'export']
        assert len(ex) == 1 and ex[0][1]['index_sha256'] == {str(st): R.sha256_file(os.path.join(
            isa, 'index_stage%d.json' % st)) for st in R.STAGES} and ex[0][1]['lines'] == pinned_lines, ex
        assert ex[0][1]['backend'] == 'fake_marrakesh' and ex[0][1]['export_folder'] == 'isa/fake_marrakesh'
        assert R.load_session(m)['looks'][-1]['file'] == R.rel_path(ex[0][0])
        first_export = ex[0][0].read_bytes()
        shutil.rmtree(isa)
        # round 2: six lines by hand (the ranking's six candidates with A and B swapped: not the ranking's order)
        rk = I.rank_lines(BE)
        ranked = [list(r['line']) for r in rk['candidates']]
        pick = [ranked[1], ranked[0]] + ranked[2:]
        wd = device_wd(dict(instance=CRN))
        args = ['lines', '--backend', 'fake_marrakesh', '--workdir', wd]
        for ln in pick:
            args += ['--line', ','.join(map(str, ln))]
        svc = Svc()
        with stubs(svc=svc, wd=wd):
            _ok(main_(*args))
            assert R.load_session(wd)['lines_chosen_by'] == 'hand (deviation)'
            _ok(main_('export-isa', '--backend', 'fake_marrakesh', '--workdir', wd))
        for st in R.STAGES:
            idx = json.load(open(os.path.join(isa, 'index_stage%d.json' % st)))
            assert idx['lines_chosen_by'] == 'hand (deviation)' and idx['lines_at'] == R.load_session(wd)['lines_at']
        # judgement B2: a second export is a second record; the first is kept as it was
        ex = [(p, d) for p, d, _x in R.read_looks() if d and d['look'] == 'export']
        assert len(ex) == 2 and ex[0][0].read_bytes() == first_export and ex[1][1]['chosen_by'] == 'hand (deviation)'
        assert [d['look'] for _p, d, _x in R.read_looks()] == ['export', 'lines', 'export'], R.read_looks()
        write_params()
        R.Path(R.prereg_path()).write_text(prereg_text())
        commit_all('adopted with the hand-chosen lines pinned')
        assert 'lines chosen by: by hand (a deviation)' in block_of_present_params().split('\n')
        with stubs(svc=svc, wd=wd):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
        assert 'its index records how its lines were chosen: by hand (a deviation)' in LAST_OUT[0], LAST_OUT[0]
        assert R.load_session(wd)['lines_chosen_by'] == 'pinned export (isa/fake_marrakesh), chosen by hand (deviation)'
        # check round 2, R7 (adapted): this look was made after adoption, so its record is committed before a
        # submission, with the two git commands the command printed; until then the gate names it
        assert len(gate(wd)) == 1 and 'a look made after adoption, is not committed' in gate(wd)[0], gate(wd)
        commit_looks_as_printed(LAST_OUT[0])
        assert gate(wd) == [], gate(wd)
        run_stage(wd, svc, 0)
        v = R.load_session(wd)['validation']
        assert v['label'] == ('PASS (NOT as pre-registered)' + R2) and v['deviations'] == [
            'lines chosen by hand, not by the ranking'], v
        # read from the pinned export the job was sent from, whatever the folder's session says
        s = R.load_session(wd)
        rec = dict(R._job(s, 0), lines_chosen_by='ranking')
        assert [d['kind'] for d in R.deviation_records(0, rec, s, wd)] == ['hand_lines']
    finally:
        shutil.rmtree(isa, ignore_errors=True)
        shutil.move(away, isa)
        git(PKG, 'reset', '-q', '--hard', head)
    # check round 2, R8 (adapted: fresh_hw moved before the gate is asked): the reset took the committed records of the
    # looks away, and the gate reads the looks that every session under hardware_run/ lists
    fresh_hw()
    assert gate() == [] and 'lines chosen by: ranking' in block_of_present_params().split('\n')


def test_w_ledger_of_the_whole_job_list():
    """SPEC 13.4 (third attack, findings 3 and 4): a job created by a submission whose marker was cleared in an abandoned
    folder is a deviation of the new folder's results; a list that cannot be read at fetch is a deviation until a later
    look is read, and look-again reads it; the call is the library's; a clean account gives none (test_f_device_flow)."""
    fresh_hw()
    svc = Svc()
    real_jobs = svc.jobs
    lag = {'on': True}
    svc.jobs = lambda **kw: [] if lag['on'] else real_jobs(**kw)        # the list lags behind the job just created
    a = device_wd()
    with stubs(svc=svc, wd=a, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, a), 'NOT RECORDED')
    lost = list(svc.made)[-1]
    age_marker(a, 0)
    with stubs(svc=svc, wd=a):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', a))
    lag['on'] = False
    b = device_wd()
    with stubs(svc=svc, wd=b, typed='no'):
        refused_with(lambda: R.submit_stage(0, b), 'not submitted')
    assert 'WARNING   job list: the account shows 1 job(s) on fake_marrakesh since' in LAST_OUT[0] and lost in \
        LAST_OUT[0], LAST_OUT[0]
    call = svc.job_list_calls[-1]
    since = R._parse_utc(R.JOB_LIST_START)          # round 2 (R15): the fixed start (SPEC 14.5 used the adoption date)
    assert (call['limit'], call['pending'], call['backend_name'], call['created_after']) == (
        None, None, 'fake_marrakesh', since), call
    run_stage(b, svc, 0)
    v = R.load_session(b)['validation']
    want = ('the account\'s job list showed a job on this backend that no folder under hardware_run/ recorded when it '
            'was seen: %s, created %s UTC; it may be an earlier attempt or unrelated work' % (
                lost, R._utc_text(svc.made[lost].created)))
    assert v['deviations'] == [want] and v['final'] is True and 'NOT as pre-registered' in v['label'], v
    assert not R.is_changed(v['deviation_records'])
    # finding 4: the list cannot be read at fetch; readable later, through look-again
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    first = list(svc.made)[-1]
    age_marker(wd, 0)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
        _ok(lambda: R.submit_stage(0, wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
    assert 'Run bash su3.sh look-again --workdir %s once the job list can be read' % R.rel_path(wd) in LAST_OUT[0], \
        LAST_OUT[0]
    s = R.load_session(wd)
    recs = R.deviation_records(0, R._job(s, 0), s, wd)
    assert [d['kind'] for d in recs] == ['job_list_unread'] and not R.is_changed(recs), recs
    assert recs[0]['text'] == ('the account\'s job list could not be read at %s UTC; an unrecorded job cannot be excluded '
                               '(run: bash su3.sh look-again --workdir %s)' % (
                                   s['ledger']['at'], R.rel_path(wd))), recs
    svc.job_list_error = None
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--stage', '0', '--workdir', wd))
        assert 'look-again: the account shows 1 job(s) on fake_marrakesh' in LAST_OUT[0] and first in LAST_OUT[0]
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    assert [d['kind'] for d in v['deviation_records']] == ['unrecorded_job'] and first in v['deviations'][0], v
    assert R.load_session(wd)['ledger']['read'] is True
    # a job seen as unrecorded that a folder records later is no longer listed as unrecorded (it is an earlier attempt)
    fresh_hw()
    svc = Svc()
    a = device_wd()
    with stubs(svc=svc, wd=a, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, a), 'NOT RECORDED')
    lost = list(svc.made)[-1]
    b = device_wd()
    with stubs(svc=svc, wd=b):
        _ok(lambda: R.submit_stage(0, b))
    assert [o['id'] for o in R.load_session(b)['ledger']['unrecorded']] == [lost]
    with stubs(svc=svc, wd=a):
        _ok(main_('resolve-pending', '--stage', '0', '--id', lost, '--workdir', a))
    with stubs(svc=svc, wd=b):
        _ok(main_('fetch', '--stage', '0', '--workdir', b))
        _ok(main_('validate', '--workdir', b))
    # (SPEC 14.1: the job the list showed unrecorded stays listed once seen; it was not this folder's)
    assert [d['kind'] for d in R.load_session(b)['validation']['deviation_records']] == ['not_first_attempt',
                                                                                        'unrecorded_job']
    # round 2 (R15): the window starts at the fixed JOB_LIST_START, whatever adoption date the folder records
    n = len(svc.job_list_calls)
    R.ledger_look(svc, dict(backend='fake_marrakesh', folder_files=dict(adopted_date='2026-12-20')), b)
    assert svc.job_list_calls[n]['created_after'] == R._parse_utc(R.JOB_LIST_START)
    # refused for a rehearsal folder, and guarded like the other commands that contact the service
    refused_with(main_('look-again', '--stage', '0', '--workdir', os.path.join(TMP_ROOT, 'elsewhere')),
                 'works in hardware_run/')
    fresh_hw()


def test_w_gate_reads_the_block_a_reader_sees():
    """SPEC 13.5 (third attack, finding 5): an HTML comment anywhere (also a block only inside a comment after line 30);
    a decoy block whose marker lines differ by a zero-width space or a doubled space; a block outside a fenced code
    block: each is refused."""
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    good = prereg_text()
    blk = block_of_present_params()
    assert gate() == []

    def decoy(form):
        return good + '\n```\n' + blk.replace(R.BLOCK_BEGIN, form(R.BLOCK_BEGIN)).replace(
            R.BLOCK_END, form(R.BLOCK_END)).replace('tau1: 0.050', 'tau1: 0.200') + '```\n'
    wide = str.maketrans({c: chr(ord(c) + 0xfee0) for c in 'BEGIN'})       # full-width letters (NFKC folds them)
    for text, want in ((good + '\n' * 40 + 'A later note. <!-- hidden -->\n', 'HTML comment'),
                       (prereg_text(block='').replace('```\n```\n', '') + '\n' * 40 + '<!--\n' + blk + '-->\n',
                        'HTML comment'),
                       (decoy(lambda m: m.replace(' ', '\u200b ', 1)), 'exactly once'),     # a zero-width space
                       (decoy(lambda m: m.replace(' ', '  ', 1)), 'exactly once'),           # a doubled space
                       (decoy(lambda m: m.lower() + '\u00ad'), 'exactly once'),              # case, a soft hyphen
                       (decoy(lambda m: m.translate(wide)), 'exactly once'),
                       # a decoy BEGIN line alone, and a decoy END line alone, each counted on its own
                       (good + '\n```\n%s\ntau1: 0.200\n```\n' % R.BLOCK_BEGIN.replace(' ', '\u200b ', 1), 'exactly once'),
                       (good.replace(R.BLOCK_END, R.BLOCK_END.replace(' ', '  '), 1) + '\n```\n' + R.BLOCK_END + '\n```\n',
                        'exactly once'),
                       (good.replace('```\n' + blk + '```\n', blk), 'fenced code block'),
                       (good.replace('```\n' + blk, blk + '```\n'), 'fenced code block'),
                       (good.replace(blk + '```\n', blk), 'fenced code block'),     # attack4 M28: no fence after END
                       (good.replace(blk, blk.replace('tau2', '```\n```\ntau2')), 'fenced code block')):
        with edited(pre, text.encode(), commit=True):
            pr = gate()
            assert any(want in p for p in pr), (want, pr)
    assert gate() == []


def test_w_launcher_and_main_program():
    """SPEC 13.2 (third attack, finding 1): su3.sh is pinned in the parameter file, among the files of a folder's first
    job and in the gate's git check; a guarded command or an analysis refuses unless Python was started on this package's
    code/run_su3.py (a tripwire, tested here through the hook, a python -c process and the launcher itself)."""
    fresh_hw()
    sha = R.sha256_file(os.path.join(PKG, 'su3.sh'))
    assert json.load(open(R.params_path()))['launcher_sha256'] == sha
    src = open(os.path.join(PKG, 'su3.sh'), 'rb').read()
    with edited('su3.sh', src.replace(b'code/run_su3.py "$@"', b'code/run_su3.py "$@" # edited')):
        pr = gate()
        assert 'su3.sh: it differs from its version in HEAD' in pr, pr
        assert any('the files that differ from those it pins: su3.sh' in p for p in pr), pr
    with edited('su3.sh', remove=True, commit=True):
        assert 'su3.sh: it is not committed' in gate(), gate()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    s = R.load_session(wd)
    assert s['folder_files']['launcher_sha256'] == sha and s['job_stage0']['launcher_sha256'] == sha
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    s = R.load_session(wd)
    s['folder_files'] = dict(s['folder_files'], launcher_sha256='0' * 64)
    R.save_session(wd, s)
    with stubs(svc=None, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'the launcher su3.sh differ from those the first job of this folder')
    # the program Python was started on
    other = os.path.join(TMP_ROOT, 'other_program.py')
    try:
        for hook in (other, None):              # None: this test file itself is the program
            R._STATE['main'] = hook
            assert R.main_problem() and 'not on this package\'s code/run_su3.py' in R.main_problem()
            with stubs(svc=None, wd=wd):
                refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
                assert 'Python was started on' in LAST_OUT[0], LAST_OUT[0]
                for fn in (main_('validate', '--workdir', wd), main_('fetch', '--stage', '0', '--workdir', wd),
                           lambda: R.analyze(0, wd), lambda: R.submit_stage(0, device_wd())):
                    refused_with(fn, 'not on this package\'s code/run_su3.py')
    finally:
        R._STATE['main'] = R.__file__
    assert R.main_problem() is None
    env = dict(_clean_env(), SU3_PY='/bin/false')        # SPEC 14.6: the launcher no longer reads SU3_PY
    r = subprocess.run([sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, "code"); import run_su3 as R; '
                        'R.main(["check-prereg"])'], cwd=PKG, capture_output=True, text=True, env=env, timeout=600)
    CAPTURED.write(r.stdout + r.stderr)
    assert 'Python was started on a program without a file' in r.stdout and r.returncode != 0, (r.stdout, r.stderr)
    r = subprocess.run(['bash', os.path.join(PKG, 'su3.sh'), 'check-prereg'], cwd=TMP_ROOT, capture_output=True,
                       text=True, env=env, timeout=600)
    CAPTURED.write(r.stdout + r.stderr)
    assert 'check-prereg:' in r.stdout and 'Python was started on' not in r.stdout + r.stderr, (r.stdout, r.stderr)
    fresh_hw()


def test_w_smaller_points():
    """SPEC 13.8 (no absolute path in a rehearsal's gate record), 13.9 (lines.json kept once adopted), 13.10 (a folder
    with only a refused or cleared entry, or only its first job's files, is used)."""
    fresh_hw()
    rec, problems, _d = R.prereg_problems('fake_marrakesh', os.path.join(TMP_ROOT, 'reh'))
    assert problems and not any(TMP_ROOT in p or PKG in p for p in rec['problems']), rec['problems']
    assert 'this folder is outside the package folder' in ' '.join(rec['problems']), rec['problems']
    wd = device_wd(dict(instance=CRN))
    with stubs(svc=Svc(), wd=wd):
        _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
        first = open(os.path.join(wd, 'lines.json'), 'rb').read()
        _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
    assert 'lines.json is kept as it is' in LAST_OUT[0], LAST_OUT[0]
    assert open(os.path.join(wd, 'lines.json'), 'rb').read() == first
    assert len(glob.glob(os.path.join(wd, 'lines-*Z.json'))) == 1
    base = dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking', local=False)
    # a pending marker that holds an id counts as recorded (SPEC 13.4: every id a session records)
    device_wd(dict(base, job_stage1_pending=dict(id='pending-with-id', started_utc=R.utc())))
    assert 'pending-with-id' in R.recorded_job_ids()
    # SPEC 13.13: the per-snapshot rehearsal files the summaries are collected from are pinned
    reh = os.path.join(PKG, 'rehearsal', 'FakeX', 'faithful')
    os.makedirs(reh)
    try:
        for f in ('stage0_exact.json', 'stage0_table.txt', 'stage0_counts.json'):
            open(os.path.join(reh, f), 'w').write('x\n')
        ev = R.evidence_hashes()
        assert {'rehearsal/FakeX/faithful/stage0_exact.json', 'rehearsal/FakeX/faithful/stage0_table.txt'} <= set(ev)
        assert 'rehearsal/FakeX/faithful/stage0_counts.json' not in ev
    finally:
        shutil.rmtree(os.path.join(PKG, 'rehearsal'))
    for extra, shown in ((dict(refused_stage0=[dict(kind='primary', started_utc=R.utc(), at=R.utc())]),
                          'a Stage 0 refused submission'),
                         (dict(cleared_pending_stage1=[dict(started_utc=R.utc())]), 'a Stage 1 cleared marker'),
                         (dict(folder_files=dict(first_stage=0)), 'the files of its first job')):
        u = device_wd(dict(base, **extra))
        with stubs(svc=Svc(), wd=u):
            msg = refused_with(main_('pin-instance', '--workdir', u), 'its pinned instance cannot change here')
            assert shown in msg, msg
            refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', u), 'its lines and backend cannot change')
    fresh_hw()


def test_w_untested_section_12_logic():
    """SPEC 13.14: the cases the third attack's mutation run named (finding 13), each killing its mutant: T03, T05, T06,
    T07, T09, T10, T12, T15, T27, T29, T31, T37, T38 here, T49 in test_t_calibration_and_late_stages."""
    import importlib.util
    fresh_hw()
    here = str(R.HERE)
    # T03: a submodule su3analysis.x is not its own file, even with su3analysis.py as its __file__
    sub = types.ModuleType('su3analysis.x')
    sub.__file__ = os.path.join(here, 'su3analysis.py')
    sys.modules['su3analysis.x'] = sub
    try:
        assert any('the module su3analysis.x was loaded from code/su3analysis.py' in p for p in R.module_origin_problems())
    finally:
        del sys.modules['su3analysis.x']
    # T06: the runner itself loaded from a file that is not code/run_su3.py
    cp = os.path.join(TMP_ROOT, 'copy_of_runner', 'run_su3_copy.py')
    os.makedirs(os.path.dirname(cp))
    shutil.copy2(os.path.join(here, 'run_su3.py'), cp)
    spec = importlib.util.spec_from_file_location('copy_of_runner', cp)
    mod = importlib.util.module_from_spec(spec)
    path_before = list(sys.path)
    try:
        spec.loader.exec_module(mod)
        assert any(p.startswith('run_su3 was loaded from') for p in mod.module_origin_problems())
    finally:
        sys.path[:] = path_before
    # T05: a module imported during the computation is checked before anything is written
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    plant = os.path.join(TMP_ROOT, 'planted')
    os.makedirs(plant)
    open(os.path.join(plant, 'su3extra.py'), 'w').write('X = 1\n')
    real = A.analyze_stage

    def importing(*a, **k):
        sys.path.insert(0, plant)
        import su3extra  # noqa: F401
        return real(*a, **k)
    A.analyze_stage = importing
    try:
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.analyze(0, wd, record=False), 'the module su3extra was loaded from')
    finally:
        A.analyze_stage = real
        sys.modules.pop('su3extra', None)
        sys.path.remove(plant)
    assert not glob.glob(os.path.join(wd, 'stage0', 'result*')), os.listdir(os.path.join(wd, 'stage0'))
    # T07: a folder under code/ that cannot be listed is in the hashes
    d = os.path.join(PKG, 'code', 'sub')
    os.makedirs(d)
    open(os.path.join(d, 'x.py'), 'w').write('x = 1\n')
    os.chmod(d, 0)
    try:
        assert R.code_hashes().get('sub/') == 'unreadable folder', R.code_hashes()
    finally:
        os.chmod(d, 0o700)
        shutil.rmtree(d)
    # T09, T10, T12: the files of the folder's first job, checked before the service is asked and again after yes
    gate_rec = R.prereg_problems('fake_marrakesh', wd)[0]
    ff = dict(R.files_now(gate_rec), first_stage=0, first_started_utc=R.utc(), repo_commit=None)
    for key, name, shown in (('code_sha256', 'su3models.py', 'the code (su3models.py)'),
                             ('predictions_sha256', 'predictions_stage0.json', 'the predictions (predictions_stage0.json)')):
        u = device_wd()
        s = R.load_session(u)
        s['folder_files'] = dict(ff, **{key: dict(ff[key], **{name: '0' * 64})})
        R.save_session(u, s)
        with stubs(svc=None, wd=u):               # the service is never reached (T10)
            msg = refused_with(lambda: R.submit_stage(0, u), 'differ from those the first job of this folder')
        assert shown in msg, (shown, msg)
    u = device_wd()

    def first_files_meanwhile():
        s2 = R.load_session(u)
        s2['folder_files'] = dict(ff, code_sha256=dict(ff['code_sha256'], **{'su3models.py': '0' * 64}))
        R.save_session(u, s2)
    with stubs(svc=Svc(), wd=u, on_input=first_files_meanwhile):
        refused_with(lambda: R.submit_stage(0, u), 'differ from those the first job of this folder')
    assert not R._pending(R.load_session(u), 0)
    # T15: a session written before folder_files existed: the earliest record stands for the folder
    s = dict(job_stage0=dict(stage=0, started_utc='2026-12-04T00:00:00Z', code_sha256={'a.py': '1'}),
             ended_stage0=[dict(stage=0, started_utc='2026-12-03T00:00:00Z', code_sha256={'a.py': '2'})])
    assert R.folder_files(s)['code_sha256'] == {'a.py': '2'} and R.folder_files(s)['first_started_utc'] == \
        '2026-12-03T00:00:00Z'
    # T27, T29, T31: the windows of an ended and a refused entry are looked at, up to ten minutes after the entry
    fresh_hw()
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=3)
    base = dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking', local=False)
    for key, entry, label in (('ended_stage0', dict(id='ended-1', started_utc=R._utc_text(t),
                                                    ended_utc=R._utc_text(t + datetime.timedelta(minutes=5))),
                               'ended job'),
                              ('refused_stage0', dict(kind='primary', started_utc=R._utc_text(t),
                                                      at=R._utc_text(t + datetime.timedelta(seconds=10))),
                               'refused submission')):
        u = device_wd(dict(base, **{key: [entry]}))
        svc = Svc()
        svc.made['ended-1'] = StubJob('ended-1', [], 0, 1, created=t)
        svc.made['in-window'] = StubJob('in-window', [], 0, 1, created=t + datetime.timedelta(minutes=1))
        svc.made['an-hour-later'] = StubJob('an-hour-later', [], 0, 1, created=t + datetime.timedelta(hours=1))
        with stubs(svc=svc, wd=u):
            new = R.orphan_look(0, u, svc)
        assert [(o['id'], o['entry']) for o in new] == [('in-window', label)], (key, new)
    # T37: resolve-pending --id, the folder changed while the prompt waited
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    p = R._pending(R.load_session(wd), 0)
    svc.made['found'] = StubJob('found', p['pubs'], 0, 1000)

    def resolved_meanwhile():
        s2 = R.load_session(wd)
        s2['job_stage0'] = dict(s2.pop('job_stage0_pending'), id='another')
        R.save_session(wd, s2)
    with stubs(svc=svc, wd=wd, on_input=resolved_meanwhile):
        refused_with(main_('resolve-pending', '--stage', '0', '--id', 'found', '--workdir', wd),
                     'the folder changed while this command waited for yes')
    assert R._job(R.load_session(wd), 0)['id'] == 'another'
    # T38: --none: a job inside the window that another folder records does not block it
    fresh_hw()
    svc = Svc(job_list_error=RuntimeError('job list unavailable'))
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'the pending marker stays')
    age_marker(wd, 0)
    device_wd(dict(base, job_stage0=dict(id='recorded-elsewhere', sent_utc=R.utc())))
    svc = Svc()
    svc.made['recorded-elsewhere'] = StubJob('recorded-elsewhere', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
    assert R.load_session(wd)['cleared_pending_stage0'][0]['job_list']['known'] == ['recorded-elsewhere']
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (x) SPEC 14: amendments after the fourth pass
# ------------------------------------------------------------------------------------------------
def _labels(wd, k):
    """(the session record's label (None for Stage 2), result.json's verdict_label, the head of result.txt, result.json)
    of Stage k."""
    r = R.load_session(wd).get({0: 'validation', 1: 'analysis_stage1'}.get(k)) or {}
    res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
    txt = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
    return r.get('label'), res['verdict_label'], txt.split(R._RESULT_HEAD % k)[0], res


def _lagging(svc):
    """The stub account's job list lags: it shows nothing while lag['on']."""
    real_jobs = svc.jobs
    lag = {'on': True}
    svc.jobs = lambda **kw: [] if lag['on'] else real_jobs(**kw)
    return lag


def _lost_then_cleared(svc, wd):
    """attack4 finding 1: a submission whose answer is lost (job X created), a list that shows nothing, the marker
    cleared with --none, the stage sent again.  Returns X."""
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    lost = list(svc.made)[-1]
    age_marker(wd, 0)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
        _ok(lambda: R.submit_stage(0, wd))
    return lost


def _numbers(res):
    """A result without what relabel may change (SPEC 14.1: the label, the deviations, the information)."""
    res = json.loads(json.dumps(res))
    res.pop('verdict_label')
    for key in ('deviations', 'deviation_records', 'verdict_label', 'information'):
        res['runner'].pop(key)
    return res


def test_x_labels_follow_the_latest_look():
    """SPEC 14.1 and 14.2 (fourth pass, findings 1 and 3): a lost job that the account's job list shows a few minutes late
    labels Stage 0 when fetch's looks, made after the wait, see it; when only a later look sees it, the next analysis
    labels every stage, Stage 0's records and result files included; a list that could not be read and is read later by
    look-again no longer labels any stage; a deviation of another kind stays; validate after Stage 1 was sent changes
    only the labels; no number changes."""
    # finding 1: the list shows the lost job only once the wait for results has begun
    fresh_hw()
    svc = Svc()
    lag = _lagging(svc)
    wd = device_wd()
    lost = _lost_then_cleared(svc, wd)

    class LagEndsWhileWaiting(StubJob):
        def result(self):
            lag['on'] = False
            return StubJob.result(self)
    swap_job(svc, wd, 0, LagEndsWhileWaiting)
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        assert 'WARNING: job %s was created at' % lost in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    assert v['label'] == ('PASS (NOT as pre-registered)' + R2) and [d['kind'] for d in v['deviation_records']] == [
        'orphan_job'] and lost in v['deviations'][0], v
    # finding 1, a longer lag: Stage 0 is validated as pre-registered; the job shows at the Stage 1 submission
    fresh_hw()
    svc = Svc()
    lag = _lagging(svc)
    wd = device_wd()
    lost = _lost_then_cleared(svc, wd)
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    assert _labels(wd, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2
    before = _labels(wd, 0)[3]
    lag['on'] = False
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(1, wd))
        assert '  WARNING   job list: the account shows 1 job(s) on fake_marrakesh' in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
    assert (('Stage 0: the label is now PASS (NOT as pre-registered)%s (it was PASS (as pre-registered)%s)' % (R2, R2)) in LAST_OUT[0]
            and 'written again: the session record, stage0/validation.json, stage0/result.json, stage0/result.txt'
            in LAST_OUT[0]), LAST_OUT[0]
    run_stage(wd, svc, 2)
    want = ('the account\'s job list showed a job on this backend that no folder under hardware_run/ recorded when it was '
            'seen: %s, created %s UTC; it may be an earlier attempt or unrelated work' % (
                lost, R._utc_text(svc.made[lost].created)))
    for k in R.STAGES:
        lab, res_lab, head, res = _labels(wd, k)
        assert res_lab == ('PASS (NOT as pre-registered)' + R2) and lab in (None, res_lab), (k, lab, res_lab)
        assert ('VERDICT: PASS (NOT as pre-registered)' + R2) in head and want in head and res['runner']['deviations'] == [want], \
            (k, head, res['runner']['deviations'])
    assert json.load(open(os.path.join(wd, 'stage0', 'validation.json')))['label'] == ('PASS (NOT as pre-registered)' + R2)
    assert _numbers(_labels(wd, 0)[3]) == _numbers(before)
    assert R.load_session(wd)['validation']['final'] is True
    # validate after Stage 1 was sent: no refusal, no new analysis, only the labels
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    assert 'so Stage 0 is not analysed again and its verdict and selection stand' in LAST_OUT[0], LAST_OUT[0]
    # finding 3: the list cannot be read at fetch, validate runs first, the list stays unreadable through Stage 1; a
    # later look-again reads a clean list: 'could not be read' leaves every stage
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
    svc.job_list_error = RuntimeError('job list unavailable (network)')
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    assert R.load_session(wd)['validation']['label'] == ('PASS (NOT as pre-registered)' + R2)
    # a later look that reads the list (a submission's screen answered no), then validate again: the final record
    # stands, and its label follows that look
    svc.job_list_error = None
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(1, wd), 'not submitted')
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    assert 'the final record of' in LAST_OUT[0] and _labels(wd, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2, LAST_OUT[0]
    svc.job_list_error = RuntimeError('job list unavailable (network)')
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(1, wd))
        assert '  WARNING   job list: the account\'s job list could not be read' in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
    for k in (0, 1):
        lab, res_lab, head, _r = _labels(wd, k)
        assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and 'could not be read' in head, (k, lab, head)
    before = [_labels(wd, k)[3] for k in (0, 1)]
    svc.job_list_error = None
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    assert ('Stage 1: the label is now PASS (as pre-registered)%s (it was PASS (NOT as pre-registered)%s)' % (R2, R2)) in LAST_OUT[0]
    for k in (0, 1):
        lab, res_lab, head, res = _labels(wd, k)
        assert lab == res_lab == ('PASS (as pre-registered)' + R2) and 'could not be read' not in head and \
            'deviations from the pre-registration' not in head and _numbers(res) == _numbers(before[k]), (k, lab, head)
    # a result with a deviation of another kind keeps it (and the line carried into Stage 1 keeps only that)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--id', list(svc.made)[-1], '--workdir', wd))
    svc.job_list_error = RuntimeError('job list unavailable (network)')
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
        _ok(lambda: R.submit_stage(1, wd))
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
    assert [d['kind'] for d in R.load_session(wd)['validation']['deviation_records']] == ['resolve_pending',
                                                                                         'job_list_unread']
    # a later look that reads the list (the Stage 2 screen answered no), then validate after Stage 1 was sent: it does
    # not analyse Stage 0 again, and the labels follow the look
    svc.job_list_error = None
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(2, wd), 'not submitted')
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    hand = 'the job id was recorded by hand after an interrupted submission (resolve-pending)'
    assert ('Stage 0: the label stays PASS (NOT as pre-registered)' + R2) in LAST_OUT[0], LAST_OUT[0]
    assert _labels(wd, 0)[3]['runner']['deviations'] == [hand] and R.load_session(wd)['validation']['deviations'] == [hand]
    carried = 'the Stage 0 validation that unlocked this stage was NOT as pre-registered: ' + hand
    assert _labels(wd, 1)[3]['runner']['deviations'] == [carried] and _labels(wd, 1)[1] == ('PASS (NOT as pre-registered)' + R2)
    assert R.load_session(wd)['analysis_stage1']['deviations'] == [carried]
    fresh_hw()


def test_x_fetch_after_the_wait():
    """SPEC 14.2 (fourth pass, finding 10): a second fetch of a stage whose counts another command stored while it waited
    refuses and writes nothing (its looks at the job list included); the time of a stage's fetch is never rewritten."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
    jid = R._job(R.load_session(wd), 0)['id']
    j = svc.made[jid]
    seen = {}

    def files():
        return {f: open(f, 'rb').read() for f in glob.glob(os.path.join(wd, '**'), recursive=True) if os.path.isfile(f)}

    class Slow(StubJob):
        def result(self):
            # meanwhile another terminal fetched the stage (its fetch time set long ago, to be seen if rewritten)
            svc.made[jid] = StubJob(j.jid, j.meta, j.stage, j.shots)
            with stubs(svc=svc, wd=wd):
                _ok(main_('fetch', '--stage', '0', '--workdir', wd))
            s1 = R.load_session(wd)
            s1['job_stage0']['fetched_utc'] = '2026-01-01T00:00:00Z'
            R.save_session(wd, s1)
            seen.update(files=files(), calls=len(svc.job_list_calls))
            return StubJob.result(self)
    svc.made[jid] = Slow(j.jid, j.meta, j.stage, j.shots)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.fetch(0, wd), 'another command stored the Stage 0 counts of job %s' % jid)
    assert files() == seen['files'] and len(svc.job_list_calls) == seen['calls']
    s = R.load_session(wd)
    R.store_counts(0, wd, 'job_stage0', json.load(open(os.path.join(wd, 'stage0', 'counts.json'))), {})
    assert R.load_session(wd)['job_stage0']['fetched_utc'] == '2026-01-01T00:00:00Z' == s['job_stage0']['fetched_utc']
    fresh_hw()


def test_x_resolve_pending_cannot_dead_end():
    """SPEC 14.4 (fourth pass, finding 2): a job created 16 minutes after the marker (a slow clock or upload): --id
    shows the gap and wants a second yes, and the job is recorded; --none (SPEC 15.4: its look ends fifteen minutes after
    the marker) does not refuse for it, and names a job it refuses for with its --id command."""
    fresh_hw()
    svc = Svc()

    class LateCreatedLost(StubSampler):
        def run(self, pubs):
            job = StubSampler.run(self, pubs)
            job.created += datetime.timedelta(minutes=16)
            raise ConnectionError('connection lost after the request went out')
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LateCreatedLost):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    jid = list(svc.made)[-1]
    started = age_marker(wd, 0)
    created = R._utc_text(svc.made[jid].created)
    # SPEC 15.4: --none looks only up to fifteen minutes after the marker, so it no longer refuses for this job (here the
    # user answers no); a job it does refuse for is named with its --id command (test_y_windows_have_ends)
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'not resolved')
    assert 'no job was found in the account\'s job list' in LAST_OUT[0], LAST_OUT[0]
    svc.made['near'] = StubJob('near', [], 0, 1, created=R._parse_utc(started) + datetime.timedelta(minutes=5))
    with stubs(svc=svc, wd=wd):
        msg = refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'the marker is not removed')
    del svc.made['near']
    assert 'job near, created %s UTC: bash su3.sh resolve-pending --stage 0 --id near --workdir %s' % (
        R._utc_text(R._parse_utc(started) + datetime.timedelta(minutes=5)), R.rel_path(wd)) in msg, msg
    with stubs(svc=svc, wd=wd, typed=['yes', 'no']):
        refused_with(main_('resolve-pending', '--stage', '0', '--id', jid, '--workdir', wd), 'not resolved')
    gap = ('WARNING: job %s was created at %s UTC, and this folder\'s marker was written at %s UTC by this computer\'s '
           'clock: the job was created 0 h 18 min ' % (jid, created, started))
    assert gap in LAST_OUT[0] and 's after the marker.' in LAST_OUT[0] and 'this computer\'s clock is wrong' in \
        LAST_OUT[0], LAST_OUT[0]
    assert R._pending(R.load_session(wd), 0) and not R._job(R.load_session(wd), 0)
    with stubs(svc=svc, wd=wd, typed=['yes', 'yes']):
        _ok(main_('resolve-pending', '--stage', '0', '--id', jid, '--workdir', wd))
    assert R._job(R.load_session(wd), 0)['id'] == jid and not R._pending(R.load_session(wd), 0)
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
    # a job created in the usual window wants one yes only; one whose creation time cannot be be read wants two
    assert R._creation_gap_text('j', '2026-12-03T08:40:00Z', '2026-12-03T08:30:00Z') is None
    assert R._creation_gap_text('j', '2026-12-03T08:20:00Z', '2026-12-03T08:30:00Z') is None
    assert '0 h 10 min 1 s before the marker' in R._creation_gap_text('j', '2026-12-03T08:19:59Z', '2026-12-03T08:30:00Z')
    assert '0 h 15 min 1 s after' in R._creation_gap_text('j', '2026-12-03T08:45:01Z', '2026-12-03T08:30:00Z')
    assert 'cannot compare them' in R._creation_gap_text('j', None, '2026-12-03T08:30:00Z')
    fresh_hw()


def test_x_whole_list_from_the_adoption_date():
    """SPEC 14.5 (fourth pass, finding 4), as changed by round 2 (R15): a job of the same backend from before the fixed
    start of the job list (JOB_LIST_START) is not a deviation; the look starts at that time, not at the adoption date."""
    fresh_hw()
    svc = Svc()
    start = R._parse_utc(R.JOB_LIST_START)
    svc.made['round1-job'] = StubJob('round1-job', [], 0, 1, created=start - datetime.timedelta(hours=3))
    wd = device_wd()
    run_stage(wd, svc, 0)
    assert R.load_session(wd)['validation']['label'] == ('PASS (as pre-registered)' + R2)
    assert svc.job_list_calls[-1]['created_after'] == start, svc.job_list_calls[-1]
    fresh_hw()


def test_round2_fixed_job_list_start_and_draft_date():
    """Round 2 (R15, BC8), with the production constants: the account's job list is read from 2026-12-13T00:00:00Z
    whatever the adoption date (a later adoption date does not move it, an earlier one neither), so round 1's job
    (created 2026-12-12T15:47:31Z) lies before it and a job of 13 December inside it; an adoption dated 2026-12-12 is
    refused and one dated 2026-12-13 accepted.  The date is set through R._STATE['today'] (no dependence on the day the
    test runs)."""
    fresh_hw()
    saved = R.DRAFTED, R.JOB_LIST_START
    R.DRAFTED, R.JOB_LIST_START = PROD_DRAFTED, PROD_JOB_LIST_START
    try:
        start = datetime.datetime(2026, 12, 13, tzinfo=datetime.timezone.utc)
        assert R.job_list_start() == start
        svc = Svc()
        svc.made['dcemp4torb1c738u539g'] = StubJob('dcemp4torb1c738u539g', [], 0, 1, created=datetime.datetime(
            2026, 12, 12, 15, 47, 31, tzinfo=datetime.timezone.utc))
        svc.made['a-job-of-13-december'] = StubJob('a-job-of-13-december', [], 0, 1, created=datetime.datetime(
            2026, 12, 13, 9, 0, 0, tzinfo=datetime.timezone.utc))
        wd = device_wd()
        for adopted in ('2026-12-13', '2026-12-20', '2027-01-05', None):
            ff = dict(adopted_date=adopted) if adopted else {}
            n = len(svc.job_list_calls)
            look = R.ledger_look(svc, dict(backend='fake_marrakesh', folder_files=ff), wd)
            assert svc.job_list_calls[n]['created_after'] == start, (adopted, svc.job_list_calls[n])
            assert look['since'] == '2026-12-13T00:00:00Z' and look['read'] is True, look
            assert [o['id'] for o in look['unrecorded']] == ['a-job-of-13-december'], look
        # the adoption date: not before DRAFTED (2026-12-13), not after today (the hook)
        pre = 'preregistration/PREREGISTRATION_su3_round2.md'
        R._STATE['today'] = lambda: datetime.date(2026, 12, 14)
        for day, want in (('2026-12-12', 'is not a date from 2026-12-13'), ('2026-12-13', None), ('2026-12-14', None),
                          ('2026-12-15', 'lies in the future by this computer\'s clock')):
            with edited(pre, prereg_text('Status: ADOPTED %s by Test Person' % day).encode(), commit=True):
                info = R.read_prereg()
                if want is None:
                    assert info['status'] == 'ADOPTED' and info['adopted_date'] == day, (day, info['problems'])
                else:
                    assert info['status'] == 'unreadable' and any(want in p for p in info['problems']), (day, info)
        R._STATE['today'] = lambda: datetime.date(2026, 12, 12)       # the build's day: 13 December is in the future
        with edited(pre, prereg_text('Status: ADOPTED 2026-12-13 by Test Person').encode(), commit=True):
            assert any('lies in the future' in p for p in R.read_prereg()['problems'])
    finally:
        R._STATE['today'] = None
        R.DRAFTED, R.JOB_LIST_START = saved
    fresh_hw()


def test_x_smaller_points():
    """SPEC 14.6 (fourth pass, findings 5-9 and 12): a file changed by mistake is named by the gate before the
    re-derivation, whose refusal says to restore it first; look-again needs no stage and names a command that works;
    after adoption 'lines' names predict-passrate --lines with the dated file, which predict-passrate reads; a printed
    --workdir is relative and quoted, and works when typed; check-prereg lists a refused variable; an export index
    records when its lines were recorded only when it is given that time."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with analysis_edited(force_verdict='FAIL'):
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'the pre-registration gate does not allow')
    assert 'su3analysis.py' in msg and 'stays locked' not in msg, msg
    s = R.load_session(wd)
    s['validation']['consequences']['gate_randomisation'] = 'off'
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 stays locked')
    assert ('If a file under code/ or predictions/ was changed by mistake, restore it first (bash su3.sh check-prereg '
            '--workdir %s lists' % R.rel_path(wd)) in msg, msg
    # look-again: no stage needed; a folder with no backend refused
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--stage', '1', '--workdir', wd))      # --stage is accepted and ignored (no Stage 1 job)
    assert 'Nothing else needs to be run for it; bash su3.sh status --workdir %s shows' % R.rel_path(wd) in LAST_OUT[0]
    with stubs(svc=svc, wd=wd):
        refused_with(main_('look-again', '--workdir', device_wd(dict(instance=CRN))), 'records no backend')
    # lines after adoption, and predict-passrate --lines
    lw = device_wd(dict(instance=CRN))
    head_x = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    with stubs(svc=Svc(), wd=lw):
        _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', lw))
        # check round 2, R7 (adapted): a look made after adoption is committed before a submission, with the two git
        # commands printed with its record (a submission follows below, in another folder)
        commit_looks_as_printed(LAST_OUT[0])
        _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', lw))
    commit_looks_as_printed(LAST_OUT[0])
    dated = glob.glob(os.path.join(lw, 'lines-*Z.json'))
    assert len(dated) == 1 and 'bash su3.sh predict-passrate --lines %s;' % R.rel_path(dated[0]) in LAST_OUT[0] and \
        'for this calibration (' not in LAST_OUT[0], LAST_OUT[0]
    missing = R.rel_path(os.path.join(lw, 'lines-19990101T000000Z.json'))
    refused_with(main_('predict-passrate', '--lines', missing, '--workdir', lw, '--trials', '100'),
                 '%s does not exist' % os.path.join(PKG, missing))
    # a --workdir with a space, quoted, and the printed command works when typed in the package folder
    sp = os.path.join(PKG, 'hardware_run', 'second attempt')
    os.makedirs(sp)
    R.save_session(sp, dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking',
                            local=False))
    with stubs(svc=Svc(), wd=sp, sampler=LostSampler):
        msg = refused_with(lambda: R.submit_stage(0, sp), 'NOT RECORDED')
    i = msg.index('bash su3.sh resolve-pending --stage 0 --none')
    typed = shlex.split(msg[i:])[2:8]
    assert typed == ['resolve-pending', '--stage', '0', '--none', '--workdir', 'hardware_run/second attempt'], typed
    os.chdir(PKG)
    try:
        with stubs(svc=Svc(), wd=sp):
            refused_with(main_(*typed), 'less than one minute ago')
    finally:
        os.chdir(TMP_ROOT)
    # check-prereg lists a variable that a submission refuses
    os.environ['LD_LIBRARY_PATH'] = '/usr/local/cuda/lib64'
    try:
        refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
        assert 'environment variable(s) LD_LIBRARY_PATH are set' in LAST_OUT[0], LAST_OUT[0]
    finally:
        del os.environ['LD_LIBRARY_PATH']
    # an index records lines_at only when given it (a stored snapshot's export stays byte for byte the same)
    ex = export_copy('lines_at')
    R.write_index_chosen(ex, 0, R.CHOSEN_RANKING)
    R.write_index_chosen(ex, 1, R.CHOSEN_RANKING, '2026-12-03T08:00:00Z')
    assert 'lines_at' not in json.load(open(os.path.join(ex, 'index_stage0.json')))
    assert json.load(open(os.path.join(ex, 'index_stage1.json')))['lines_at'] == '2026-12-03T08:00:00Z'
    R.export_record(ex)
    git(PKG, 'reset', '-q', '--hard', head_x)          # the two commits of the looks of this case are taken back
    fresh_hw()


def test_x_survivors_of_the_fourth_mutation_run():
    """SPEC 14.6 (fourth pass, finding 13): M09, a job seen once by the whole-list look stays listed after it is gone from
    the list (deleted in the dashboard); M28 is in test_w_gate_reads_the_block_a_reader_sees and M34 in
    test_w_lines_chosen_pinned_with_the_export."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    svc.made['x-deleted-later'] = StubJob('x-deleted-later', [], 0, 1)
    R.ledger_look(svc, R.load_session(wd), wd)
    del svc.made['x-deleted-later']
    R.ledger_look(svc, R.load_session(wd), wd)
    assert [o['id'] for o in R.load_session(wd)['ledger']['unrecorded']] == ['x-deleted-later']
    run_stage(wd, svc, 0)
    v = R.load_session(wd)['validation']
    assert [d['kind'] for d in v['deviation_records']] == ['unrecorded_job'] and 'x-deleted-later' in v['deviations'][0]
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (y) SPEC 15: amendments after the fifth pass
# ------------------------------------------------------------------------------------------------
class Behind(StubSampler):
    """The service dates its jobs H hours behind this computer's clock (the same as this computer's clock being H hours
    ahead of the service's)."""
    H = 0

    def run(self, pubs):
        job = StubSampler.run(self, pubs)
        job.created = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=Behind.H)
        return job


class BehindThenRefused(Behind):
    """Fifth pass, finding 1: the job is created (dated H hours behind) and the POST is answered 400."""

    def run(self, pubs):
        Behind.run(self, pubs)
        raise lib_post_error(400)


class BehindFallback(FallbackStub):
    def run(self, pubs):
        return Behind.run(self, pubs)


def _result_text(wd, k):
    """(stage<k>/result.txt as it is, the text relabel builds from result.json for it)."""
    rec = R._job(R.load_session(wd), k)
    res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
    return open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read(), R.mask(''.join(R.result_text(k, rec, res)))


def test_y_clock_is_noticed_and_labelled():
    """SPEC 15.1 (fifth pass, finding 1): the system is asked whether the clock is synchronised (only 'yes' counts; a
    missing tool or a failure does not); the screen shows a WARNING row when it is not, and the answer is recorded with
    the job (SPEC 16.2: a deviation of the stage).  At fetch the job's creation time at the service is compared with the time this computer
    recorded: the attacker's route (a Stage 0 job created and answered as refused, the clock thirteen hours ahead, the
    fallback job fetched) gives a Stage 0 label NOT as pre-registered with the clock deviation; a clock within five
    minutes gives none; a comparison that cannot be made is recorded as skipped."""
    # the question itself, through the hook and through the real call (a stand-in timedatectl on PATH)
    try:
        for answer, synced in (('yes', True), ('no', False), ('', False)):
            CLOCK['answer'] = answer
            assert R.clock_state()['synchronised'] is synced, answer
        R._STATE['clock_query'] = lambda: (_ for _ in ()).throw(OSError('no system bus'))
        st = R.clock_state()
        assert st['synchronised'] is False and st['answer'] == 'it could not be asked (OSError)', st
        R._STATE['clock_query'] = None
        tools = os.path.join(TMP_ROOT, 'clock-tools')
        os.makedirs(tools)
        with open(os.path.join(tools, 'timedatectl'), 'w') as f:
            f.write('#!/bin/sh\nif [ "$*" = "show -p NTPSynchronized --value" ] && [ -z "$HOME" ]; then echo yes; '
                    'else echo "$*"; fi\n')
        os.chmod(os.path.join(tools, 'timedatectl'), 0o755)
        path = os.environ['PATH']
        try:
            os.environ['PATH'] = tools + os.pathsep + '/usr/bin:/bin'
            assert R.clock_state()['synchronised'] is True          # the exact question, with HOME not passed on
            os.environ['PATH'] = os.path.join(TMP_ROOT, 'no-such-folder')
            st = R.clock_state()
            assert st['synchronised'] is False and st['answer'] == 'it could not be asked (FileNotFoundError)', st
        finally:
            os.environ['PATH'] = path
    finally:
        CLOCK['answer'] = 'yes'
        R._STATE['clock_query'] = lambda: CLOCK['answer']
    # the screen, the record, and the deviation (SPEC 16.2)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    CLOCK['answer'] = 'no'
    try:
        with stubs(svc=svc, wd=wd, typed='no'):
            refused_with(lambda: R.submit_stage(0, wd), 'not submitted')
        # SPEC 17.3: the row says to type no, and what a yes costs
        assert ('  WARNING   clock: this computer does not report its clock as synchronised with network time '
                '(timedatectl answered: no); the runner\'s looks at the job list rely on the clock. Type no. A stage sent '
                'past this warning is labelled "NOT as pre-registered" even if the clock was right; send it only once '
                'timedatectl shows "System clock synchronized: yes"') in LAST_OUT[0], LAST_OUT[0]
        assert 'unless you know' not in LAST_OUT[0], LAST_OUT[0]
        run_stage(wd, svc, 0)
    finally:
        CLOCK['answer'] = 'yes'
    s = R.load_session(wd)
    assert s['job_stage0']['clock_at_submission']['synchronised'] is False and \
        s['job_stage0']['clock_at_submission']['answer'] == 'no', s['job_stage0']['clock_at_submission']
    # SPEC 16.2: a submission made while the clock was not reported synchronised is a deviation of its stage
    assert s['validation']['label'] == ('PASS (NOT as pre-registered)' + R2) and s['validation']['deviations'] == [
        'a submission of Stage 0 was made while this computer did not report its clock as synchronised'], s['validation']
    c = s['clock_checks']
    assert len(c) == 1 and c[0]['differs'] is False and abs(c[0]['seconds']) <= 5 and c[0]['local_from'] == 'sent_utc', c
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(1, wd), 'not submitted')
    assert '  clock     this computer reports its clock as synchronised with network time' in LAST_OUT[0], LAST_OUT[0]
    # the fifth pass's route: thirteen hours (NOT, with the clock deviation); about four minutes (no deviation)
    for hours in (13, 4 / 60.0):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        Behind.H = hours
        if hours > 1:
            with stubs(svc=svc, wd=wd, sampler=BehindThenRefused):
                refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
            kind = 'fallback'
        else:
            kind = 'primary'
        with stubs(svc=svc, wd=wd, sampler=Behind, fallback=BehindFallback):
            _ok(lambda: R.submit_stage(0, wd, kind=kind))
            _ok(main_('fetch', '--stage', '0', '--workdir', wd))
            fetch_out = LAST_OUT[0]
            _ok(main_('validate', '--workdir', wd))
        v = R.load_session(wd)['validation']
        if hours > 1:
            assert v['label'] == ('PASS (NOT as pre-registered)' + R2) and v['final'] is True, v
            assert 'clock_differs' in [d['kind'] for d in v['deviation_records']], v
            assert ('this computer\'s clock and the service\'s differed by 780 minutes when Stage 0 was sent; a look at '
                    'the job list may have missed a job') in v['deviations'], v['deviations']
            assert 'WARNING: the service created job' in fetch_out and 'they are 13 h 0 min' in fetch_out, fetch_out
            with stubs(svc=svc, wd=wd):
                _ok(main_('status', '--workdir', wd))
            assert 'clock: the service\'s creation time of the Stage 0 job and this computer\'s time of sending differ ' \
                'by 13 h 0 min' in LAST_OUT[0], LAST_OUT[0]
        else:
            assert v['label'] == ('PASS (as pre-registered)' + R2) and v['deviations'] == [], v
    # a difference found at Stage 1's fetch reaches Stage 0, analysed earlier, once, and stays once at every later look
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    Behind.H = 2
    with stubs(svc=svc, wd=wd, sampler=Behind):
        _ok(lambda: R.submit_stage(1, wd))
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
    clock = ['this computer\'s clock and the service\'s differed by 120 minutes when Stage 1 was sent; a look at the job '
             'list may have missed a job']
    assert R.load_session(wd)['validation']['deviations'] == clock and _labels(wd, 0)[3]['runner']['deviations'] == \
        clock and _labels(wd, 0)[1] == ('PASS (NOT as pre-registered)' + R2), R.load_session(wd)['validation']
    Behind.H = 0
    # the edges of the tolerance, the --id record's wider window, and a comparison that cannot be made
    wd = device_wd()

    def check(rec, created):
        job = types.SimpleNamespace(creation_date=R._parse_utc(created) if created else None)
        return R.clock_check(0, wd, dict(rec, id='j'), job)
    sent = {'sent_utc': '2026-12-03T08:30:00Z', 'started_utc': '2026-12-03T08:29:00Z'}
    # SPEC 16.1: five minutes before the marker to five minutes after sent_utc
    assert [check(sent, t)['differs'] for t in ('2026-12-03T08:24:00Z', '2026-12-03T08:35:00Z', '2026-12-03T08:23:59Z',
                                                 '2026-12-03T08:35:01Z')] == [False, False, True, True]
    by_hand = {'started_utc': '2026-12-03T08:30:00Z'}
    assert [check(by_hand, t)['differs'] for t in ('2026-12-03T08:20:00Z', '2026-12-03T08:45:00Z', '2026-12-03T08:19:59Z',
                                                    '2026-12-03T08:45:01Z')] == [False, False, True, True]
    c = check(sent, None)
    assert c['skipped'] == 'the service gives no readable creation time' and not c['differs'], c
    assert check({}, '2026-12-03T08:25:00Z')['skipped'] == 'this computer recorded no readable time of sending'
    info = R.information(0, {'id': 'j'}, R.load_session(wd))
    assert ('the creation time of job j at the service was not compared with this computer\'s time: the service gives no '
            'readable creation time') in info, info
    fresh_hw()


def test_y_result_files_agree():
    """SPEC 15.2 (fifth pass, finding 2): every file is written whole or not at all (the session file too, readable by
    its owner only); result.txt built from result.json equals the analysis' own text byte for byte; an interruption
    between relabel's two writes, or before them, is repaired by the next relabel; a result.txt cut short (in its head
    or its body) or missing gives no crash and is written again."""
    # write_atomic: a failure before the move leaves the old file and no temporary file
    folder = os.path.join(TMP_ROOT, 'atomic')
    R.write_atomic(os.path.join(folder, 'f.txt'), 'old')
    real_replace = os.replace

    def interrupted(a, b):
        raise KeyboardInterrupt
    os.replace = interrupted
    try:
        try:
            R.write_atomic(os.path.join(folder, 'f.txt'), 'new')
            raise AssertionError('write_atomic did not raise')
        except KeyboardInterrupt:
            pass
    finally:
        os.replace = real_replace
    assert os.listdir(folder) == ['f.txt'] and open(os.path.join(folder, 'f.txt')).read() == 'old'
    # Stages 0 to 2: result.txt is exactly the text built from result.json
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    for k in R.STAGES:
        run_stage(wd, svc, k)
        have, built = _result_text(wd, k)
        assert have == built, (k, have[:300], built[:300])
    assert os.stat(os.path.join(wd, R.SESSION)).st_mode & 0o777 == 0o600
    assert os.stat(os.path.join(wd, 'stage0', 'result.txt')).st_mode & 0o777 == 0o666 & ~R._UMASK
    # an interruption between the two writes (result.txt written, result.json not)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    svc.made['other-work'] = StubJob('other-work', [], 0, 1)
    real_json, real_atomic = R.write_json, R.write_atomic

    def json_interrupted(path, obj):
        if str(path).endswith('result.json'):
            raise KeyboardInterrupt
        return real_json(path, obj)
    R.write_json = json_interrupted
    try:
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('look-again', '--workdir', wd)) == 'interrupted'
    finally:
        R.write_json = real_json
    assert ('VERDICT: PASS (NOT as pre-registered)' + R2) in _labels(wd, 0)[2] and _labels(wd, 0)[1] == ('PASS (as pre-registered)' + R2)
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    for k in (0, 1):
        lab, res_lab, head, _r = _labels(wd, k)
        assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and ('VERDICT: PASS (NOT as pre-registered)' + R2) in head, k
        have, built = _result_text(wd, k)
        assert have == built, k
    # the fifth pass's interruption at the first write of result.txt: the next relabel writes both
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    svc.made['other-work'] = StubJob('other-work', [], 0, 1)
    calls = []

    def txt_interrupted(path, data, private=False):
        if str(path).endswith('result.txt'):
            calls.append(path)
            if len(calls) == 1:
                raise KeyboardInterrupt
        return real_atomic(path, data, private)
    R.write_atomic = txt_interrupted
    try:
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('look-again', '--workdir', wd)) == 'interrupted'
    finally:
        R.write_atomic = real_atomic
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
    for k in (0, 1):
        lab, res_lab, head, _r = _labels(wd, k)
        assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and ('VERDICT: PASS (NOT as pre-registered)' + R2) in head, k
        assert _result_text(wd, k)[0] == _result_text(wd, k)[1], k
    # result.txt cut short in its head (the fifth pass's s4), cut short in its body, and missing
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    tp = os.path.join(wd, 'stage0', 'result.txt')
    full = open(tp).read()
    open(tp, 'w').write('SU(3) one-plaquette device test, round 1 -- Stage 0\n')
    svc.made['other-work'] = StubJob('other-work', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    have, built = _result_text(wd, 0)
    assert have == built and ('VERDICT: PASS (NOT as pre-registered)' + R2) in have and len(have) > len(full) // 2, have[:400]
    for cut in (have[:len(have) - 200], None):
        if cut is None:
            os.remove(tp)
        else:
            open(tp, 'w').write(cut)
        with stubs(svc=svc, wd=wd):
            _ok(main_('look-again', '--workdir', wd))
        assert 'Stage 0: result.txt did not agree with result.json (it was missing, cut short or older); it was written ' \
            'again from result.json' in LAST_OUT[0], LAST_OUT[0]
        assert open(tp).read() == have
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    assert 'did not agree' not in LAST_OUT[0] and open(tp).read() == have
    fresh_hw()


def test_y_copy_of_a_folder():
    """SPEC 15.3 (fifth pass, finding 3): a backup copy of a run folder inside hardware_run/, present while Stage 0 is
    validated, is listed as information and is not an earlier attempt; the label stays as pre-registered after the copy
    is removed and Stage 1 carries nothing; a folder with another job id sent earlier still counts."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
    shutil.copytree(wd, wd + '-backup')
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    name = folder_name(wd) + '-backup'
    assert v['label'] == ('PASS (as pre-registered)' + R2) and v['final'] is True and v['deviations'] == [], v
    assert 'a copy of this folder: %s' % name in _labels(wd, 0)[3]['runner']['information']
    # a folder with another job id, started and sent earlier, is an earlier attempt (SPEC 17.1: its Stage 0 job carries
    # an id that this folder does not hold)
    other = os.path.join(PKG, 'hardware_run', 'earlier')
    os.makedirs(other)
    s2 = R.load_session(wd)
    s2['job_stage0'] = dict(s2['job_stage0'], id='earlier-job', started_utc='2026-01-01T00:00:00Z',
                            sent_utc='2026-01-01T00:00:00Z')
    s2['folder_files'] = dict(s2['folder_files'], first_started_utc='2026-01-01T00:00:00Z')
    R.save_session(other, s2)
    copies = []
    ref = R.load_session(wd)['job_stage0']['sent_utc']
    assert R.earlier_attempts(0, wd, ref, copies=copies) == ['earlier'] and copies == [name], copies
    shutil.rmtree(other)
    shutil.rmtree(wd + '-backup')
    with stubs(svc=svc, wd=wd):
        _ok(main_('validate', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
    run_stage(wd, svc, 1)
    assert R.load_session(wd)['validation']['label'] == ('PASS (as pre-registered)' + R2)
    assert _labels(wd, 1)[1] == ('PASS (as pre-registered)' + R2) and _labels(wd, 1)[3]['runner']['deviations'] == []
    fresh_hw()


def test_y_windows_have_ends():
    """SPEC 15.4 (fifth pass, findings 4 and 5): --none looks up to fifteen minutes after the marker; the whole-list look
    ends fifteen minutes after the folder's own latest submission (SPEC 16.4), and a later job is information only; a job the
    list showed before the folder recorded it by --id stays a deviation until fetch has found its result; the attacker's
    stuck sequence (a job of other work recorded by --id) ends with the record moved to wrongly_recorded_stage1, the
    marker back as it was, a deviation for Stage 1; attack round 1, A2: since other-work returned a result, which is
    stored, the marker stays, Stage 1 is not sent again in that folder, and every result of the folder says so."""
    # --none: a job 14 minutes after the marker refuses, one an hour after it does not
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    started = R._parse_utc(age_marker(wd, 0, seconds=3600))
    svc.made['near'] = StubJob('near', [], 0, 1, created=started + datetime.timedelta(minutes=14))
    with stubs(svc=svc, wd=wd):
        msg = refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'the marker is not removed')
    assert 'created from %s to %s UTC' % (R._utc_text(started - datetime.timedelta(minutes=10)),
                                          R._utc_text(started + datetime.timedelta(minutes=15))) in msg, msg
    svc.made['near'].created = started + datetime.timedelta(minutes=60)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
    del svc.made['near']
    # the whole-list look: a job a week after the run is information only (the fifth pass's s5)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    latest = R.latest_submission_utc(R.load_session(wd))
    assert latest == R.load_session(wd)['job_stage1']['sent_utc'], latest
    # every record of the folder, sent_utc included (SPEC 16.4: of this folder only)
    assert R.latest_submission_utc(dict(job_stage2=dict(started_utc='2099-01-01T00:00:00Z', sent_utc='2099-01-01T00:05:00Z'),
                                        refused_stage1=[dict(started_utc='2099-01-01T00:03:00Z')])) == '2099-01-01T00:05:00Z'
    svc.made['su2-next-week'] = StubJob('su2-next-week', [], 0, 1, created=datetime.datetime.now(
        datetime.timezone.utc) + datetime.timedelta(days=7))
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    # SPEC 17.2: the creation time, the end of the window at this look, listed as information
    assert ('; 1 job(s) created after the end of this look\'s window (%s UTC, fifteen minutes after this folder\'s latest '
            'submission) are listed as information: su2-next-week (created %s UTC)' % (
                R._utc_text(R._parse_utc(latest) + datetime.timedelta(minutes=15)),
                R._utc_text(svc.made['su2-next-week'].created))) in LAST_OUT[0], LAST_OUT[0]
    assert 'cannot be this' not in LAST_OUT[0], LAST_OUT[0]
    for k in (0, 1):
        assert _labels(wd, k)[:2] == (('PASS (as pre-registered)' + R2),) * 2, k
    led = R.load_session(wd)['ledger']
    assert [o['id'] for o in led['later']] == ['su2-next-week'] and led['unrecorded'] == [], led
    info = R.information(1, R._job(R.load_session(wd), 1), R.load_session(wd))
    assert ('the account\'s job list showed job su2-next-week, created %s UTC, after the end of the whole-list look\'s '
            'window at the look of %s UTC (%s UTC, fifteen minutes after this folder\'s latest submission); it is listed '
            'as information' % (R._utc_text(svc.made['su2-next-week'].created), led['at'], led['until'])) in info, info
    # the stuck sequence: Stage 1's answer lost (no job), a job of other work five minutes later
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(1, wd), 'NOT RECORDED')
    age_marker(wd, 1, seconds=300)
    marker = R._pending(R.load_session(wd), 1)
    svc.made['other-work'] = StubJob('other-work', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
        refused_with(main_('resolve-pending', '--stage', '1', '--none', '--workdir', wd), 'other-work')
    assert _labels(wd, 0)[:2] == (('PASS (NOT as pre-registered)' + R2),) * 2
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '1', '--id', 'other-work', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))           # recorded by hand, not yet fetched: still a deviation
    assert _labels(wd, 0)[:2] == (('PASS (NOT as pre-registered)' + R2),) * 2
    assert 'other-work' in _labels(wd, 0)[3]['runner']['deviations'][0]
    with stubs(svc=svc, wd=wd):
        msg = refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'is not this submission\'s job')
    # attack round 1, A2 (and A1 at every stage): other-work returned a result, which is stored, so the next step is no
    # longer resolve-pending --none
    assert ('REFUSED: job other-work, recorded by hand with resolve-pending --id, is not this submission\'s job (the job '
            'returned 0 results' in msg and 'the pending marker of %s UTC is back as it was' % marker['started_utc'] in msg
            and 'show this message to Claude: job other-work returned a result, so the marker stays and Stage 1 is not '
            'sent again in this folder' in msg and '--none' not in msg), msg
    s = R.load_session(wd)
    assert R._pending(s, 1) == marker and not R._job(s, 1), R._pending(s, 1)
    assert [r['id'] for r in s['wrongly_recorded_stage1']] == ['other-work']
    assert os.path.exists(os.path.join(wd, 'stage1', 'wrongly_recorded_jobs.json'))
    assert not os.path.exists(os.path.join(wd, 'stage1', 'job_record.json'))
    with stubs(svc=svc, wd=wd):
        _ok(main_('status', '--workdir', wd))
        assert 'recorded by hand and found not to be this submission\'s job: job other-work' in LAST_OUT[0], LAST_OUT[0]
        refused_with(main_('resolve-pending', '--stage', '1', '--none', '--workdir', wd), 'returned a result, which is '
                                                                                          'stored')
        refused_with(lambda: R.submit_stage(1, wd), 'was never recorded as sent')
        _ok(main_('look-again', '--workdir', wd))
    s = R.load_session(wd)
    assert R._pending(s, 1) == marker and not R._job(s, 1) and not s.get('cleared_pending_stage1')
    res0 = _labels(wd, 0)[3]
    assert _labels(wd, 0)[:2] == (('PASS (NOT as pre-registered)' + R2),) * 2
    assert any(d['kind'] == R.RETURNED_RESULT_KIND and 'Stage 1 job other-work' in d['text']
               for d in res0['runner']['deviation_records']), res0['runner']['deviation_records']
    # other registers, with the right number of results, are "not this job" too
    rec = R._pending(R.load_session(wd), 1)
    try:
        R.counts_from_result(1, rec, [types.SimpleNamespace(data={'other': None})] * len(rec['pubs']))
        raise AssertionError('counts_from_result accepted other registers')
    except R.NotThisJob as e:
        assert 'came back with registers [\'other\']' in str(e.code) and 'it is not this job' in str(e.code), e.code
    fresh_hw()


def test_y_launcher_finds_its_python():
    """SPEC 15.5 (fifth pass, finding 7): su3.sh finds the pinned Python relative to the package, so a package copied
    under another path (a drive mounted under another name) runs with the SU(2) round's folder beside it, and without
    it refuses with a message that says where it looked and where the folder must lie."""
    drive = os.path.join(TMP_ROOT, 'Seagate Portable Drive1', 'math', 'quantum')
    pkg2 = os.path.join(drive, 'su3_plaquette_round1')
    shutil.copytree(PKG, pkg2, symlinks=True, ignore=shutil.ignore_patterns('hardware_run'))
    launcher = ['bash', os.path.join(pkg2, 'su3.sh'), 'list', '--stage', '0']
    r = subprocess.run(launcher, cwd=TMP_ROOT, capture_output=True, text=True, env=_clean_env(), timeout=600)
    CAPTURED.write(r.stdout + r.stderr)
    assert r.returncode == 2 and r.stdout == '' and (
        'su3.sh: the pinned Python is not at %s/../su2hq_round1/.venv/bin/python; nothing was run. The SU(2) round\'s '
        'folder su2hq_round1, with its .venv, must lie beside this package\'s folder on the same drive; put it back '
        'there, then run bash su3.sh <command> again' % pkg2) in r.stderr, (r.returncode, r.stderr)
    neighbour_venv(drive)
    r = subprocess.run(launcher, cwd=TMP_ROOT, capture_output=True, text=True, env=_clean_env(), timeout=600)
    CAPTURED.write(r.stdout + r.stderr)
    assert r.returncode == 0 and 'Stage 0 (look): 16 circuits' in r.stdout, (r.stdout, r.stderr)
    shutil.rmtree(os.path.join(TMP_ROOT, 'Seagate Portable Drive1'))


def test_y_attackers_tests():
    """SPEC 15.6 (fifth pass, finding 10): the attacker's four tests for the survivors of the fifth mutation run.  k1
    (M12): the folder's own lost job, seen by look-again before it was recorded by --id and then fetched, is not an
    unrecorded job; k2 (M09, M10): an orphan of Stage 0 counts once, for Stage 0 only; k3 (M25): the --id window's
    edges; k4 (M42): analyze-stage0 relabels the validation record."""
    # k1
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=CreatedThenLost):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    x = list(svc.made)[-1]
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
        _ok(main_('resolve-pending', '--stage', '0', '--id', x, '--workdir', wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    kinds = [d['kind'] for d in R.load_session(wd)['validation']['deviation_records']]
    assert kinds == ['resolve_pending'], kinds
    # k2
    fresh_hw()
    svc = Svc()
    lag = _lagging(svc)
    wd = device_wd()
    lost = _lost_then_cleared(svc, wd)

    class LagEnds(StubJob):
        def result(self):
            lag['on'] = False
            return StubJob.result(self)
    swap_job(svc, wd, 0, LagEnds)
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    run_stage(wd, svc, 1)
    r1 = _labels(wd, 1)[3]['runner']['deviation_records']
    assert [d['kind'] for d in r1] == ['unrecorded_job', 'unlocked_by'] and lost in r1[0]['text'], r1
    # k3
    assert R._creation_gap_text('j', '2026-12-03T08:45:00Z', '2026-12-03T08:30:00Z') is None
    assert R._creation_gap_text('j', '2026-12-03T08:20:00Z', '2026-12-03T08:30:00Z') is None
    # k4
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    svc.made['other'] = StubJob('other', [], 0, 1)
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(1, wd), 'not submitted')     # its screen's look sees 'other'
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage0', '--workdir', wd))
    assert R.load_session(wd)['validation']['label'] == ('PASS (NOT as pre-registered)' + R2), R.load_session(wd)['validation']
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (z) SPEC 16: corrections after the sixth pass
# ------------------------------------------------------------------------------------------------
def test_z_clock_uses_the_whole_time_of_sending():
    """SPEC 16.1 (sixth pass, finding 4): a job is created between its marker and the moment it is recorded as sent, so
    the sixth pass's s1 (a correct clock, the answer processed eight minutes after the job was created) gives no
    deviation, only the information; the edges of the interval, and the --id record's end moved by the preparation time
    the marker recorded; the fifth pass's thirteen hours stay labelled (test_y_clock_is_noticed_and_labelled), and the
    warning says the clock may have been wrong."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()

    class SlowAnswer(StubSampler):
        def run(self, pubs):
            job = StubSampler.run(self, pubs)
            s = R.load_session(wd)
            t = R._parse_utc(s['job_stage0_pending']['started_utc']) - datetime.timedelta(minutes=9)
            s['job_stage0_pending']['started_utc'] = R._utc_text(t)          # nine minutes spent since the marker
            R.save_session(wd, s)
            job.created = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=8)
            return job
    with stubs(svc=svc, wd=wd, sampler=SlowAnswer):
        _ok(lambda: R.submit_stage(0, wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        assert 'WARNING: the service created job' not in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    assert v['label'] == ('PASS (as pre-registered)' + R2) and v['deviations'] == [], v
    assert 'the answer to the Stage 0 submission came 8 minutes after the service created the job' in \
        _labels(wd, 0)[3]['runner']['information'], _labels(wd, 0)[3]['runner']['information']
    run_stage(wd, svc, 1)
    assert _labels(wd, 1)[1] == ('PASS (as pre-registered)' + R2), _labels(wd, 1)[3]['runner']['deviations']

    def check(rec, created):
        job = types.SimpleNamespace(creation_date=R._parse_utc(created))
        return R.clock_check(0, wd, dict(rec, id='j'), job)
    sent = {'started_utc': '2026-12-03T08:10:00Z', 'sent_utc': '2026-12-03T08:30:00Z'}
    got = [(c['differs'], c['answer_after_s']) for c in (check(sent, t) for t in (
        '2026-12-03T08:05:00Z', '2026-12-03T08:04:59Z', '2026-12-03T08:12:00Z', '2026-12-03T08:25:00Z',
        '2026-12-03T08:24:59Z'))]
    assert got == [(False, 1500), (True, None), (False, 1080), (False, None), (False, 301)], got
    by_hand = {'started_utc': '2026-12-03T08:30:00Z', 'preflight': {'seconds': 120.0}}
    assert [check(by_hand, t)['differs'] for t in ('2026-12-03T08:47:00Z', '2026-12-03T08:47:01Z')] == [False, True]
    with stubs(svc=svc, wd=wd):
        msg = refusal(lambda: check(sent, '2026-12-03T09:00:00Z'))
    assert msg is None and 'This computer\'s clock may have been wrong when Stage 0 was sent' in LAST_OUT[0], LAST_OUT[0]
    fresh_hw()


class Behind15Lost(Behind):
    """Sixth pass, s8: the job is created (dated H hours behind) and the answer is lost."""

    def run(self, pubs):
        Behind.run(self, pubs)
        raise ConnectionError('connection lost after the request went out')


def test_z_clock_not_synchronised_is_labelled():
    """SPEC 16.2 (sixth pass, finding 1): the clock fifteen hours ahead and not reported synchronised at the first Stage 0
    submission, then corrected: the job is created and answered 400 (s5), or its answer is lost and the marker cleared
    (s8); the refused and cleared records keep the answer, and the Stage 0 result reads NOT as pre-registered with the
    deviation, which Stage 1 carries.  A clean run with the clock reported synchronised carries none.  A difference an
    earlier fetch measured gives a WARNING row on the next confirmation screen."""
    want = 'a submission of Stage 0 was made while this computer did not report its clock as synchronised'
    for case in ('s5', 's8'):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        Behind.H = 15
        CLOCK['answer'] = 'no'
        try:
            with stubs(svc=svc, wd=wd, sampler=BehindThenRefused if case == 's5' else Behind15Lost):
                refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service' if case == 's5' else 'NOT RECORDED')
        finally:
            CLOCK['answer'] = 'yes'
            Behind.H = 0
        if case == 's8':
            age_marker(wd, 0)
            with stubs(svc=svc, wd=wd):
                _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
        s = R.load_session(wd)
        rec = (s.get('refused_stage0') or s.get('cleared_pending_stage0'))[0]
        assert rec['clock_at_submission']['synchronised'] is False and rec['clock_at_submission']['answer'] == 'no', rec
        with stubs(svc=svc, wd=wd):
            _ok(lambda: R.submit_stage(0, wd, kind='fallback' if case == 's5' else 'primary'))
            _ok(main_('fetch', '--stage', '0', '--workdir', wd))
            _ok(main_('validate', '--workdir', wd))
            _ok(main_('look-again', '--workdir', wd))
        v = R.load_session(wd)['validation']
        assert v['label'] == ('PASS (NOT as pre-registered)' + R2) and v['final'] is True and want in v['deviations'], (case, v)
        assert {'kind': 'clock_not_synchronised', 'text': want} in v['deviation_records'], v['deviation_records']
        assert _labels(wd, 0)[1] == ('PASS (NOT as pre-registered)' + R2) and want in _labels(wd, 0)[3]['runner']['deviations']
        run_stage(wd, svc, 1)
        assert want in _labels(wd, 1)[3]['runner']['deviations'][-1], _labels(wd, 1)[3]['runner']['deviations']
    # a clean run, the clock reported synchronised: no deviation
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    v = R.load_session(wd)['validation']
    assert v['label'] == ('PASS (as pre-registered)' + R2) and v['deviations'] == [], v
    assert R.load_session(wd)['job_stage0']['clock_at_submission']['synchronised'] is True
    # a difference found at Stage 0's fetch: the Stage 1 screen shows it again
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(1, wd), 'not submitted')
    assert 'WARNING   clock: at the fetch' not in LAST_OUT[0], LAST_OUT[0]
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    Behind.H = 2
    try:
        with stubs(svc=svc, wd=wd, sampler=Behind):
            _ok(lambda: R.submit_stage(0, wd))
            _ok(main_('fetch', '--stage', '0', '--workdir', wd))
            _ok(main_('validate', '--workdir', wd))
    finally:
        Behind.H = 0
    jid = R._job(R.load_session(wd), 0)['id']
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(1, wd), 'not submitted')
    assert ('  WARNING   clock: at the fetch of Stage 0, the service\'s creation time of job %s and this computer\'s time '
            'of sending differed by 2 h 0 min' % jid) in LAST_OUT[0] and ('may have been wrong; every result of this '
                                                                        'folder carries that deviation. Type no, check the '
                                                                        'clock') in LAST_OUT[0], LAST_OUT[0]
    fresh_hw()


def test_z_hand_recorded_job_that_ended():
    """SPEC 16.3 (sixth pass, finding 2, s2): a lost answer and no job; a job of other work near the marker, listed by the
    whole-list look and named by --none, recorded by --id, then CANCELLED at the service: fetch frees the stage and says
    the stage carries the deviation; the stage sent again ends NOT as pre-registered, with that deviation and the job
    still listed as unrecorded."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    age_marker(wd, 0, seconds=180)

    class Cancelled(EndedJob):
        status_text = 'CANCELLED'
    svc.made['other-work'] = Cancelled('other-work', [], 0, 1, created=datetime.datetime.now(
        datetime.timezone.utc) - datetime.timedelta(minutes=2))
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
        refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'other-work')
        _ok(main_('resolve-pending', '--stage', '0', '--id', 'other-work', '--workdir', wd))
        msg = refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'ENDED')
    assert ('Its id was recorded by hand with resolve-pending --id, so the Stage 0 result will carry the deviation "a job '
            'id recorded by hand ended without results; it cannot be checked to be this submission\'s job"') in msg, msg
    s = R.load_session(wd)
    assert [r['id'] for r in s['ended_stage0']] == ['other-work'] and s['ended_stage0'][0]['recovered_from_pending_utc']
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
    v = R.load_session(wd)['validation']
    kinds = [d['kind'] for d in v['deviation_records']]
    assert v['label'] == ('PASS (NOT as pre-registered)' + R2) and kinds == ['ended_by_hand', 'unrecorded_job'], v
    assert v['deviations'][0].startswith('a job id recorded by hand ended without results; it cannot be checked to be '
                                         'this submission\'s job: job other-work (recorded '), v['deviations']
    assert 'other-work' in v['deviations'][1] and not R.is_changed(v['deviation_records'])
    fresh_hw()


def test_z_whole_list_window_is_this_folders():
    """SPEC 16.4 (sixth pass, finding 3, s4): a finished first round keeps its labels when a second attempt in another
    folder is sent a day later and a job of other work lies between.  SPEC 17.2 (replacing 16.4's "a job once listed as
    later stays so"): when a later submission record of the folder moves its window past the job, the next look lists
    it as unrecorded.  (The third attack's abandoned folder, whose lost job lies inside the new folder's window, is
    still labelled: test_w_ledger_of_the_whole_job_list.)"""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    now = datetime.datetime.now(datetime.timezone.utc)
    svc.made['su2-after-the-run'] = StubJob('su2-after-the-run', [], 0, 1, created=now + datetime.timedelta(hours=2))
    other = os.path.join(PKG, 'hardware_run', 'attempt2')
    later = R._utc_text(now + datetime.timedelta(days=1))
    s1 = R.load_session(wd)
    R.save_session(other, dict(instance=CRN, backend='fake_marrakesh', lines=s1['lines'], local=False,
                               job_stage0=dict(R._job(s1, 0), id='attempt2-job', started_utc=later, sent_utc=later)))
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    for k in (0, 1):
        assert _labels(wd, k)[:2] == (('PASS (as pre-registered)' + R2),) * 2, (k, _labels(wd, k)[3]['runner']['deviations'])
    led = R.load_session(wd)['ledger']
    assert [o['id'] for o in led['later']] == ['su2-after-the-run'] and led['unrecorded'] == [], led
    # a later submission record of this folder moves its window past the job: SPEC 17.2, the look classifies afresh and
    # lists it as unrecorded (no longer "stays later"), and the stored later list is this look's (empty)
    s = R.load_session(wd)
    s['refused_stage2'] = [dict(started_utc=R._utc_text(now + datetime.timedelta(hours=3)), kind='primary')]
    R.save_session(wd, s)
    look = R.ledger_look(svc, R.load_session(wd), wd)
    assert look['later'] == [] and [o['id'] for o in look['unrecorded']] == ['su2-after-the-run'], look
    led = R.load_session(wd)['ledger']
    assert led['later'] == [] and [o['id'] for o in led['unrecorded']] == ['su2-after-the-run'], led
    fresh_hw()


def test_z_copies_of_a_folder():
    """SPEC 16.5 (sixth pass, finding 5) as SPEC 17.1 keeps it: a backup copy made while a marker stood (s3: the marker
    time), and one made before the job ended and the stage was sent again (s3b: the job id), are copies, not earlier
    attempts.  SPEC 17.1 withdraws the first-job rule: a folder whose first job's record equals this folder's but which
    records no Stage 0 job or marker is neither a copy nor an earlier attempt of Stage 0, and one that records a Stage 0
    job with an id this folder does not hold is an earlier attempt (test_zz_second_attempt_from_a_restored_backup); a
    folder whose Stage 0 job this folder holds is a copy; a real earlier attempt counts."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    age_marker(wd, 0, seconds=180)
    shutil.copytree(wd, wd + '-backup')
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
        _ok(lambda: R.submit_stage(0, wd))
        assert 'not the first attempt' not in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    assert v['label'] == ('PASS (as pre-registered)' + R2) and v['deviations'] == [], v
    assert 'a copy of this folder: %s-backup' % folder_name(wd) in _labels(wd, 0)[3]['runner']['information']
    # s3b: the copy holds a job that ended since
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
    shutil.copytree(wd, wd + '-backup')
    swap_job(svc, wd, 0, EndedJob)
    with stubs(svc=svc, wd=wd):
        refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'ENDED')
        _ok(lambda: R.submit_stage(0, wd))
        _ok(main_('fetch', '--stage', '0', '--workdir', wd))
        _ok(main_('validate', '--workdir', wd))
    v = R.load_session(wd)['validation']
    assert v['label'] == ('PASS (as pre-registered)' + R2) and v['deviations'] == [], v
    # SPEC 17.1: the same first job's record with a record this folder does not hold (of another stage): not a copy, and
    # no Stage 0 earlier attempt; the same records without the record of the first job: a copy (the Stage 0 job id)
    s = R.load_session(wd)
    one = os.path.join(PKG, 'hardware_run', 'same-first-job')
    R.save_session(one, dict(folder_files=s['folder_files'], cleared_pending_stage1=[dict(started_utc='2026-12-03T01:02:03Z')]))
    two = os.path.join(PKG, 'hardware_run', 'same-records')
    R.save_session(two, dict(job_stage0=dict(R._job(s, 0)), ended_stage0=list(s['ended_stage0'])))
    real = os.path.join(PKG, 'hardware_run', 'real-earlier')
    R.save_session(real, dict(job_stage0=dict(R._job(s, 0), id='earlier-job', started_utc='2026-12-03T00:00:00Z',
                                              sent_utc='2026-12-03T00:00:05Z'),
                              folder_files=dict(s['folder_files'], first_started_utc='2026-12-03T00:00:00Z')))
    copies = []
    got = R.earlier_attempts(0, wd, R._job(s, 0)['sent_utc'], copies=copies)
    assert got == ['real-earlier'] and sorted(copies) == sorted([folder_name(wd) + '-backup', 'same-records']), (got, copies)
    # the folder with the same first job's record and a Stage 0 job of its own (another id): an earlier attempt
    R.save_session(one, dict(folder_files=s['folder_files'], job_stage0=dict(R._job(s, 0), id='own-job')))
    copies = []
    got = R.earlier_attempts(0, wd, None, copies=copies)
    assert got == ['real-earlier', 'same-first-job'] and 'same-first-job' not in copies, (got, copies)
    fresh_hw()


def test_z_wrongly_recorded_job_not_recorded_again():
    """SPEC 16.6 (sixth pass, finding 6, s7): after fetch found that a job recorded by --id is not this submission's, the
    message names it as one not to record again and points to --none; --id refuses that job."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    started = age_marker(wd, 0, seconds=180)
    svc.made['other-work'] = StubJob('other-work', [], 0, 1, created=datetime.datetime.now(
        datetime.timezone.utc) - datetime.timedelta(minutes=2))
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--id', 'other-work', '--workdir', wd))
        msg = refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'is not this submission\'s job')
    w = R.rel_path(wd)
    # attack round 1, A2: the job returned a result (stored), so --none is no longer the next step
    assert ('Next: do not record job other-work again. Look in your account\'s job list for another job on fake_marrakesh '
            'created near %s UTC. If there is one, run: bash su3.sh resolve-pending --stage 0 --id <its id> --workdir %s, '
            'then bash su3.sh fetch --stage 0 --workdir %s. If no other job lies near the marker, show this message to '
            'Claude: job other-work returned a result, so the marker stays and Stage 0 is not sent again in this folder'
            % (started, w, w)) in msg, msg
    with stubs(svc=svc, wd=wd):
        msg = refused_with(main_('resolve-pending', '--stage', '0', '--id', 'other-work', '--workdir', wd),
                           'so it is not recorded again')
    assert msg.startswith('REFUSED: job other-work was recorded for this Stage 0 submission before, and fetch found that '
                          'it is not this submission\'s job (it is listed under wrongly_recorded_stage0)'), msg
    s = R.load_session(wd)
    assert [r['id'] for r in s['wrongly_recorded_stage0']] == ['other-work'] and R._pending(s, 0) and not R._job(s, 0)
    assert s['wrongly_recorded_stage0'][0]['clock_at_submission']['synchronised'] is True     # SPEC 16.2: kept
    fresh_hw()


def test_z_launcher_through_a_symbolic_link():
    """SPEC 16.7 (sixth pass, finding 7): su3.sh started through a symbolic link to it runs the package it points to.
    (The message for an adoption date in the future is in test_a_gate_refusals.)"""
    link = os.path.join(TMP_ROOT, 'linkdir')
    os.makedirs(link)
    os.symlink(os.path.join(PKG, 'su3.sh'), os.path.join(link, 'su3.sh'))
    r = subprocess.run(['bash', os.path.join(link, 'su3.sh'), 'list', '--stage', '0'], cwd=TMP_ROOT, capture_output=True,
                       text=True, env=_clean_env(), timeout=600)
    CAPTURED.write(r.stdout + r.stderr)
    assert r.returncode == 0 and 'Stage 0 (look): 16 circuits' in r.stdout, (r.returncode, r.stdout, r.stderr)
    shutil.rmtree(link)


def test_z_attackers_tests():
    """SPEC 16.8 (sixth pass, finding 11): the attacker's four tests for the survivors of the sixth mutation run.  M06:
    two stored comparisons of one job give one clock line; M23: a job created exactly fifteen minutes after the folder's
    latest submission is inside the window, one a second later is not; M11 and M40: a result.txt body that is neither
    missing nor cut short is kept while its head is rebuilt; M30: a job recorded at sending (not by hand) whose result is
    not this job's stays recorded, with no wrongly_recorded list."""
    # M06
    fresh_hw()
    wd = device_wd()
    s = R.load_session(wd)
    s['clock_checks'] = [dict(stage=0, job_id='j', seconds=-480, differs=True),
                         dict(stage=0, job_id='j', seconds=-481, differs=True)]
    kinds = [d['kind'] for d in R.job_list_records(0, s, wd)]
    assert kinds.count('clock_differs') == 1, kinds
    # M23
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    t = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(hours=1)
    if t.date() != datetime.datetime.now(datetime.timezone.utc).date():
        t = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    s = R.load_session(wd)
    s['job_stage0'] = dict(id='mine', started_utc=R._utc_text(t), sent_utc=R._utc_text(t))
    R.save_session(wd, s)
    svc.made['edge'] = StubJob('edge', [], 0, 1, created=t + datetime.timedelta(seconds=R.RESOLVE_ID_MAX_AFTER_S))
    svc.made['after'] = StubJob('after', [], 0, 1, created=t + datetime.timedelta(seconds=R.RESOLVE_ID_MAX_AFTER_S + 1))
    look = R.ledger_look(svc, R.load_session(wd), wd)
    assert [o['id'] for o in look['unrecorded']] == ['edge'] and [o['id'] for o in look['later']] == ['after'], look
    # M11, M40
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    tp = os.path.join(wd, 'stage0', 'result.txt')
    with open(tp) as f:
        body_extra = f.read() + 'a line the runner did not write\n'
    with open(tp, 'w') as f:
        f.write(body_extra)
    svc.made['other'] = StubJob('other', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    with open(tp) as f:
        txt = f.read()
    assert ('VERDICT: PASS (NOT as pre-registered)' + R2) in txt and txt.endswith('a line the runner did not write\n'), txt[-300:]
    # M30
    fresh_hw()
    svc = Svc()
    wd = device_wd()

    class Short(StubJob):
        def result(self):
            return results([])
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
    swap_job(svc, wd, 0, Short)
    with stubs(svc=svc, wd=wd):
        msg = refusal(main_('fetch', '--stage', '0', '--workdir', wd))
    s = R.load_session(wd)
    assert 'it is not this job' in msg and R._job(s, 0) and not s.get('wrongly_recorded_stage0') \
        and not R._pending(s, 0), msg
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# (zz) SPEC 17: repairs after the seventh pass
# ------------------------------------------------------------------------------------------------
def _shift_times(wd, hours):
    """The passage of time, as the seventh pass simulated it: every started_utc and sent_utc of the folder's records of a
    submission, and the first job's start time, moved back by hours."""
    s = R.load_session(wd)
    d = datetime.timedelta(hours=hours)
    for k in R.STAGES:
        for r in R.submission_records(s, k):
            for key in ('started_utc', 'sent_utc'):
                if r.get(key):
                    r[key] = R._utc_text(R._parse_utc(r[key]) - d)
    if (s.get('folder_files') or {}).get('first_started_utc'):
        s['folder_files']['first_started_utc'] = R._utc_text(R._parse_utc(s['folder_files']['first_started_utc']) - d)
    R.save_session(wd, s)


def _kinds(wd, k):
    return [d['kind'] for d in _labels(wd, k)[3]['runner']['deviation_records']]


def test_zz_second_attempt_from_a_restored_backup():
    """SPEC 17.1 (seventh pass, finding 1, n1): Stage 0 passes in folder A, a backup of A is kept outside hardware_run/,
    A's Stage 1 fails; a second attempt made by restoring the backup into hardware_run/ sends Stage 1 again.  Its Stage 1
    reads NOT as pre-registered, "not the first attempt of Stage 1" (also on its screen), its Stage 0 stays as it was,
    and A is listed as a copy with Stage 0 only; A's Stage 1 keeps its label."""
    fresh_hw()
    svc = Svc()
    a = device_wd()
    run_stage(a, svc, 0)
    backup = os.path.join(TMP_ROOT, 'backup-outside-%02d' % _N[0])
    shutil.copytree(a, backup)
    with stubs(svc=svc, wd=a):
        _ok(lambda: R.submit_stage(1, a))
    swap_job(svc, a, 1, FailJob)
    with stubs(svc=svc, wd=a):
        _ok(main_('fetch', '--stage', '1', '--workdir', a))
        _ok(main_('analyze-stage1', '--workdir', a))
    assert _labels(a, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2
    b = os.path.join(PKG, 'hardware_run', 'attempt2')
    shutil.copytree(backup, b)
    shutil.rmtree(backup)
    want = 'not the first attempt of Stage 1: 1 earlier under hardware_run/ (%s)' % folder_name(a)
    with stubs(svc=svc, wd=b):
        _ok(lambda: R.submit_stage(1, b))
        assert want + '; this job will carry that deviation' in LAST_OUT[0], LAST_OUT[0]
        # every job of the account is recorded: the job-list row is no WARNING, and its text is as before section 17
        assert '\n  job list  every job on fake_marrakesh since ' in LAST_OUT[0] and 'job list: ' not in LAST_OUT[0], \
            LAST_OUT[0]
        _ok(main_('fetch', '--stage', '1', '--workdir', b))
        _ok(main_('analyze-stage1', '--workdir', b))
        _ok(main_('look-again', '--workdir', b))
    lab, res_lab, head, res = _labels(b, 1)
    assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and res['runner']['deviations'] == [want], (lab, res['runner'])
    assert ('VERDICT: PASS (NOT as pre-registered)' + R2) in head and want in head, head
    assert not [i for i in res['runner']['information'] if 'a copy of this folder' in i], res['runner']['information']
    assert _labels(b, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2 and _labels(b, 0)[3]['runner']['deviations'] == []
    sb = R.load_session(b)
    assert 'a copy of this folder: %s' % folder_name(a) in R.information(0, R._job(sb, 0), sb, b)
    assert not [i for i in R.information(1, R._job(sb, 1), sb, b) if 'a copy of this folder' in i]
    copies = []
    assert R.earlier_attempts(1, b, R._job(sb, 1)['sent_utc'], copies=copies) == [folder_name(a)] and copies == []
    copies = []
    assert R.earlier_attempts(0, b, R._job(sb, 0)['sent_utc'], copies=copies) == [] and copies == [folder_name(a)]
    # A's Stage 1 was first: it keeps its label, and attempt2 is no earlier attempt of it
    with stubs(svc=svc, wd=a):
        _ok(main_('look-again', '--workdir', a))
    assert _labels(a, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2 and _labels(a, 1)[3]['runner']['deviations'] == []
    assert R.earlier_attempts(1, a, R._job(R.load_session(a), 1)['sent_utc']) == []
    fresh_hw()


def test_zz_backup_inside_hardware_run_used_by_mistake():
    """SPEC 17.1 (seventh pass, finding 3, n1b): a backup copy of folder A kept inside hardware_run/ after Stage 0, from
    which Stage 1 is sent by mistake, and Stage 1 sent from A as well, in both orders: the folder that sent Stage 1
    first reads as pre-registered, the other reads NOT as pre-registered with "not the first attempt of Stage 1" (also
    on its screen); each lists the other as a copy for Stage 0 only."""
    for first in ('backup', 'original'):
        fresh_hw()
        svc = Svc()
        a = device_wd()
        run_stage(a, svc, 0)
        b = a + '-backup'
        shutil.copytree(a, b)
        one, two = (b, a) if first == 'backup' else (a, b)
        run_stage(one, svc, 1)
        want = 'not the first attempt of Stage 1: 1 earlier under hardware_run/ (%s)' % folder_name(one)
        with stubs(svc=svc, wd=two):
            _ok(lambda: R.submit_stage(1, two))
            assert want + '; this job will carry that deviation' in LAST_OUT[0], (first, LAST_OUT[0])
            _ok(main_('fetch', '--stage', '1', '--workdir', two))
            _ok(main_('analyze-stage1', '--workdir', two))
        lab, res_lab, _h, res = _labels(two, 1)
        assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and res['runner']['deviations'] == [want], \
            (first, lab, res['runner']['deviations'])
        with stubs(svc=svc, wd=one):
            _ok(main_('look-again', '--workdir', one))
        assert _labels(one, 1)[:2] == (('PASS (as pre-registered)' + R2),) * 2 and \
            _labels(one, 1)[3]['runner']['deviations'] == [], (first, _labels(one, 1)[3]['runner'])
        s1 = R.load_session(one)
        assert R.earlier_attempts(1, one, R._job(s1, 1)['sent_utc']) == [], first
        for x, y in ((one, two), (two, one)):
            sx = R.load_session(x)
            assert 'a copy of this folder: %s' % folder_name(y) in R.information(0, R._job(sx, 0), sx, x), (first, x)
            assert not [i for i in R.information(1, R._job(sx, 1), sx, x) if 'a copy' in i], (first, x)
            assert _labels(x, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2, (first, x)
    fresh_hw()


def test_zz_job_between_two_stages():
    """SPEC 17.2 (seventh pass, finding 2, n2 and n2b): a job that no folder records, created more than fifteen minutes
    after Stage 0 was sent and before Stage 1 (other work, or a Stage 1 job sent from a second copy of the package).  The
    Stage 1 confirmation screen shows the job-list row as a WARNING that names the job and says what yes and no do;
    typing no changes no label; after yes, fetch lists the job as unrecorded, and every stage of the folder reads NOT as
    pre-registered with it (kind unrecorded_job), Stage 0 relabelled; look-again keeps it.  The information line names
    the creation time and the window's end and no longer says "cannot be this package's"."""
    for name in ('other-work', 'copy-pkg-stage1-job'):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        run_stage(wd, svc, 0)
        _shift_times(wd, 2)
        # created an hour ago, or at 00:00 UTC when that is less than an hour ago: the job list is read from 00:00 UTC of
        # the adoption date, which is today's date here (TODAY), so an earlier job would not be listed at all (either way
        # the job is more than fifteen minutes after Stage 0, moved back two hours, and before Stage 1)
        now = datetime.datetime.now(datetime.timezone.utc)
        created = max(now - datetime.timedelta(hours=1), now.replace(hour=0, minute=0, second=0, microsecond=0))
        svc.made[name] = StubJob(name, [], 1 if name.startswith('copy') else 0, 1, created=created)
        row = ('If you type yes, job(s) %s will be listed as jobs this package does not record, and every result of this '
               'folder, the earlier stages included, will read "NOT as pre-registered"; if you type no, nothing changes'
               % name)
        # no: the WARNING row, and nothing changes
        with stubs(svc=svc, wd=wd, typed='no'):
            refused_with(lambda: R.submit_stage(1, wd), 'not submitted')
        rows = [ln for ln in LAST_OUT[0].splitlines() if 'job list:' in ln]
        assert len(rows) == 1 and rows[0].startswith('  WARNING   job list: ') and row in rows[0] and \
            '%s (created %s UTC)' % (name, R._utc_text(created)) in rows[0], (name, LAST_OUT[0])
        assert 'cannot be this' not in LAST_OUT[0], LAST_OUT[0]
        led = R.load_session(wd)['ledger']
        assert [o['id'] for o in led['later']] == [name] and led['unrecorded'] == [], led
        with stubs(svc=svc, wd=wd):
            _ok(main_('validate', '--workdir', wd))
        assert _labels(wd, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2 and _kinds(wd, 0) == [], _kinds(wd, 0)
        assert R.load_session(wd)['validation']['label'] == ('PASS (as pre-registered)' + R2)
        # yes: the same row; fetch's look after the wait lists the job as unrecorded
        with stubs(svc=svc, wd=wd):
            _ok(lambda: R.submit_stage(1, wd))
            assert row in LAST_OUT[0] and '  WARNING   job list: ' in LAST_OUT[0], LAST_OUT[0]
            _ok(main_('fetch', '--stage', '1', '--workdir', wd))
            assert 'WARNING: the account shows 1 job(s) on fake_marrakesh' in LAST_OUT[0] and name in LAST_OUT[0], \
                LAST_OUT[0]
            _ok(main_('analyze-stage1', '--workdir', wd))
        led = R.load_session(wd)['ledger']
        assert [o['id'] for o in led['unrecorded']] == [name] and led['later'] == [], led
        assert _labels(wd, 0)[:2] == (('PASS (NOT as pre-registered)' + R2),) * 2
        run_stage(wd, svc, 2)
        with stubs(svc=svc, wd=wd):
            _ok(main_('look-again', '--workdir', wd))
        dev = ('the account\'s job list showed a job on this backend that no folder under hardware_run/ recorded when it '
               'was seen: %s, created %s UTC; it may be an earlier attempt or unrelated work' % (name, R._utc_text(created)))
        for k in R.STAGES:
            lab, res_lab, head, res = _labels(wd, k)
            assert res_lab == ('PASS (NOT as pre-registered)' + R2) and lab in (None, res_lab), (name, k, lab, res_lab)
            assert 'unrecorded_job' in _kinds(wd, k) and dev in res['runner']['deviations'] and dev in head, \
                (name, k, res['runner']['deviations'])
            assert not [i for i in res['runner']['information'] if name in i], res['runner']['information']
        led = R.load_session(wd)['ledger']
        assert [o['id'] for o in led['unrecorded']] == [name] and led['later'] == [], led
    # SPEC 17.2's other cases of a job no folder records: a creation time that cannot be read is unrecorded; with no
    # submission in this folder every such job is unrecorded; a job held among the unrecorded ones is not listed later
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    t = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(hours=2)
    if t.date() != datetime.datetime.now(datetime.timezone.utc).date():
        t = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    svc.made['long-after'] = StubJob('long-after', [], 0, 1, created=t + datetime.timedelta(hours=1))
    look = R.ledger_look(svc, R.load_session(wd), wd)
    assert [o['id'] for o in look['unrecorded']] == ['long-after'] and look['later'] == [] and look['until'] is None, look
    s = R.load_session(wd)
    s['ledger'] = dict(s['ledger'], unrecorded=[])
    s['job_stage0'] = dict(id='mine', started_utc=R._utc_text(t), sent_utc=R._utc_text(t))
    R.save_session(wd, s)

    class NoCreationTime(StubJob):
        @property
        def creation_date(self):
            raise RuntimeError('no creation date')
    svc.made['no-time'] = NoCreationTime('no-time', [], 0, 1, created=t + datetime.timedelta(hours=1))
    look = R.ledger_look(svc, R.load_session(wd), wd)
    assert [o['id'] for o in look['unrecorded']] == ['no-time'] and look['unrecorded'][0]['created_utc'] is None, look
    assert [o['id'] for o in look['later']] == ['long-after'], look
    s = R.load_session(wd)
    s['ledger'] = dict(s['ledger'], unrecorded=s['ledger']['unrecorded'] + [dict(id='long-after', created_utc=None)])
    R.save_session(wd, s)
    look = R.ledger_look(svc, R.load_session(wd), wd)
    led = R.load_session(wd)['ledger']
    assert look['later'] == [] and led['later'] == [] and sorted(o['id'] for o in led['unrecorded']) == [
        'long-after', 'no-time'], (look, led)
    # the stored later list is that of the latest look only: a later job the list no longer shows is not kept
    svc.made['gone-later'] = StubJob('gone-later', [], 0, 1, created=t + datetime.timedelta(hours=1))
    assert [o['id'] for o in R.ledger_look(svc, R.load_session(wd), wd)['later']] == ['gone-later']
    del svc.made['gone-later']
    R.ledger_look(svc, R.load_session(wd), wd)
    assert R.load_session(wd)['ledger']['later'] == [], R.load_session(wd)['ledger']
    fresh_hw()


def test_zz_hand_recorded_job_that_ended_in_stage1():
    """SPEC 16.3 in a later stage (seventh pass, finding 8, X13 and X14): Stage 1's answer lost, a job of other work near
    the marker listed by the whole-list look, recorded by --id, then CANCELLED: it stays among the jobs the folder has
    not confirmed (still listed as unrecorded, for every stage), and the Stage 1 result, not Stage 0's, carries the
    ended-by-hand deviation."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(1, wd), 'NOT RECORDED')
    age_marker(wd, 1, seconds=180)

    class Cancelled(EndedJob):
        status_text = 'CANCELLED'
    svc.made['other-work'] = Cancelled('other-work', [], 1, 1, created=datetime.datetime.now(
        datetime.timezone.utc) - datetime.timedelta(minutes=2))
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
        _ok(main_('resolve-pending', '--stage', '1', '--id', 'other-work', '--workdir', wd))
        msg = refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'ENDED')
    assert 'so the Stage 1 result will carry the deviation "a job id recorded by hand ended without results' in msg, msg
    s = R.load_session(wd)
    assert [r['id'] for r in s['ended_stage1']] == ['other-work'] and not s.get('ended_stage0')
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(1, wd))
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
    k1, k0 = _kinds(wd, 1), _kinds(wd, 0)
    assert _labels(wd, 1)[1] == ('PASS (NOT as pre-registered)' + R2) and 'ended_by_hand' in k1 and 'unrecorded_job' in k1, k1
    assert k0 == ['unrecorded_job'] and _labels(wd, 0)[:2] == (('PASS (NOT as pre-registered)' + R2),) * 2, k0
    assert 'other-work' in _labels(wd, 0)[3]['runner']['deviations'][0]
    d = [x for x in _labels(wd, 1)[3]['runner']['deviation_records'] if x['kind'] == 'ended_by_hand'][0]
    assert d['text'].startswith('a job id recorded by hand ended without results; it cannot be checked to be this '
                                'submission\'s job: job other-work (recorded '), d
    s = R.load_session(wd)
    assert not [x for x in R.deviation_records(0, R._job(s, 0), s, wd) if x['kind'] == 'ended_by_hand']
    fresh_hw()


def test_zz_copies_recognised_through_stage1_records():
    """SPEC 17.1 in a later stage (seventh pass, finding 8, X21): a backup copy made while a Stage 1 marker stood (the
    marker time) and one made before a Stage 1 job ended (the job id) are copies for Stage 1, not earlier attempts; the
    records compared are those of the same stage, each copy is listed once, and a marker of another time counts.  The
    same for Stage 2, with constructed sessions (eighth pass, M07)."""
    for case in ('marker', 'ended'):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        run_stage(wd, svc, 0)
        if case == 'marker':
            with stubs(svc=svc, wd=wd, sampler=LostSampler):
                refused_with(lambda: R.submit_stage(1, wd), 'NOT RECORDED')
            age_marker(wd, 1, seconds=180)
            shutil.copytree(wd, wd + '-backup')
            with stubs(svc=svc, wd=wd):
                _ok(main_('resolve-pending', '--stage', '1', '--none', '--workdir', wd))
        else:
            with stubs(svc=svc, wd=wd):
                _ok(lambda: R.submit_stage(1, wd))
            shutil.copytree(wd, wd + '-backup')
            swap_job(svc, wd, 1, EndedJob)
            with stubs(svc=svc, wd=wd):
                refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'ENDED')
        with stubs(svc=svc, wd=wd):
            _ok(lambda: R.submit_stage(1, wd))
            assert 'not the first attempt' not in LAST_OUT[0], (case, LAST_OUT[0])
            _ok(main_('fetch', '--stage', '1', '--workdir', wd))
            _ok(main_('analyze-stage1', '--workdir', wd))
        lab, res_lab, _h, res = _labels(wd, 1)
        assert lab == res_lab == ('PASS (as pre-registered)' + R2) and res['runner']['deviations'] == [], (case, res['runner'])
        assert 'a copy of this folder: %s-backup' % folder_name(wd) in res['runner']['information'], res['runner']
        copies = []
        assert R.earlier_attempts(1, wd, None, copies=copies) == [] and copies == [folder_name(wd) + '-backup'], copies
    # constructed sessions: an id this folder holds in another stage's record only, a marker of another time, and a job
    # whose id this folder does not hold although its marker time is one this folder holds (the job was recorded by
    # --id in a copy made while the marker stood: by 17.1 a record with an id is judged by its id) are earlier attempts
    # of Stage 1; a folder whose job and marker are both copies is listed once
    s = R.load_session(wd)
    w = os.path.join(PKG, 'hardware_run', 'w-id-at-a-held-time')
    R.save_session(w, dict(job_stage1=dict(id='by-hand-elsewhere', started_utc=s['ended_stage1'][0]['started_utc'],
                                           recovered_from_pending_utc=s['ended_stage1'][0]['started_utc'])))
    x = os.path.join(PKG, 'hardware_run', 'x-other-stage')
    R.save_session(x, dict(job_stage1=dict(id=R._job(s, 0)['id'], started_utc='2026-01-01T00:00:00Z',
                                           sent_utc='2026-01-01T00:00:01Z')))
    y = os.path.join(PKG, 'hardware_run', 'y-other-marker')
    R.save_session(y, dict(job_stage1_pending=dict(started_utc='2026-01-01T00:00:00Z')))
    z = os.path.join(PKG, 'hardware_run', 'z-both')
    R.save_session(z, dict(job_stage1=dict(R._job(s, 1)), job_stage1_pending=dict(
        started_utc=s['cleared_pending_stage1'][0]['started_utc'] if s.get('cleared_pending_stage1') else
        R._job(s, 1)['started_utc'])))
    copies = []
    got = R.earlier_attempts(1, wd, R._job(s, 1)['sent_utc'], copies=copies)
    assert got == ['w-id-at-a-held-time', 'x-other-stage', 'y-other-marker'] and copies == [
        folder_name(wd) + '-backup', 'z-both'], (got, copies)
    # Stage 2 (eighth pass, changed-code trial M07: for Stage 2 the records compared are this folder's Stage 2 records):
    # a folder whose Stage 2 job this folder holds is a copy; one whose Stage 2 job carries an id that this folder holds
    # only in a Stage 1 record is an earlier attempt
    s = R.load_session(wd)
    s['job_stage2'] = dict(id='stage2-job', started_utc='2026-01-02T00:00:00Z', sent_utc='2026-01-02T00:00:01Z')
    R.save_session(wd, s)
    R.save_session(os.path.join(PKG, 'hardware_run', 'c-stage2-copy'), dict(job_stage2=dict(s['job_stage2'])))
    R.save_session(os.path.join(PKG, 'hardware_run', 'e-stage2-other'),
                   dict(job_stage2=dict(id=R._job(s, 1)['id'], started_utc='2026-01-01T00:00:00Z',
                                        sent_utc='2026-01-01T00:00:01Z')))
    copies = []
    got = R.earlier_attempts(2, wd, None, copies=copies)
    assert got == ['e-stage2-other'] and copies == ['c-stage2-copy'], (got, copies)
    fresh_hw()


def test_zz_wrongly_recorded_in_stage1_not_recorded_again():
    """SPEC 16.6 in a later stage (seventh pass, finding 8, X23): after fetch found that a job recorded by --id for Stage 1
    is not this submission's, --id refuses that job for Stage 1."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(1, wd), 'NOT RECORDED')
    age_marker(wd, 1, seconds=180)
    svc.made['other-work'] = StubJob('other-work', [], 0, 1, created=datetime.datetime.now(
        datetime.timezone.utc) - datetime.timedelta(minutes=2))
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '1', '--id', 'other-work', '--workdir', wd))
        refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'is not this submission\'s job')
        msg = refused_with(main_('resolve-pending', '--stage', '1', '--id', 'other-work', '--workdir', wd),
                           'so it is not recorded again')
    assert msg.startswith('REFUSED: job other-work was recorded for this Stage 1 submission before, and fetch found that '
                          'it is not this submission\'s job (it is listed under wrongly_recorded_stage1)'), msg
    s = R.load_session(wd)
    assert [r['id'] for r in s['wrongly_recorded_stage1']] == ['other-work'] and R._pending(s, 1) and not R._job(s, 1)
    fresh_hw()


def test_zz_adoption_date_tomorrow():
    """SPEC 16.7 at its edge (seventh pass, finding 8, X25): an adoption date of exactly tomorrow (UTC) is refused by the
    gate with the message to check the clock and wait; today passes (test_a_gate_passes_when_adopted_and_committed)."""
    today = datetime.datetime.now(datetime.timezone.utc).date()
    tomorrow = (today + datetime.timedelta(days=1)).isoformat()
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    with edited(pre, prereg_text('Status: ADOPTED %s by Test Person' % tomorrow).encode(), commit=True):
        pr = gate()
    want = ('its adoption date %s lies in the future by this computer\'s clock (today\'s UTC date is %s). Check the clock: '
            'timedatectl must show "System clock synchronized: yes". If the clock is right, wait until %s 00:00 UTC and '
            'run bash su3.sh check-prereg again' % (tomorrow, today.isoformat(), tomorrow))
    assert any(want in p for p in pr), pr


# ------------------------------------------------------------------------------------------------
# SPEC 18 (Joey, 11 December 2026, DECISIONS.md B5: "Send it anyway"): Stage 2 after a final Stage 1 verdict, PASS or
# FAIL.  The path "Stage 2 after a Stage 1 FAIL" through the runner's own guards, and the edges the earlier rounds
# cared about at that point.
# ------------------------------------------------------------------------------------------------
JOINT_NOT_MADE = ('the joint comparison of Stages 1 and 2 at g2 = 1.5 was not made: Stage 1 reads FAIL, and it is made '
                  'only after a Stage 1 PASS (SPEC 18)')


def _stage1_fail(wd, svc):
    """Stage 0 PASS, then a Stage 1 job whose counts FAIL (all bits 0), fetched and analysed with the files as sent."""
    run_stage(wd, svc, 0)
    submit_fetch(wd, svc, 1, FailJob)
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage1', '--workdir', wd))
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['verdict'] == 'FAIL' and a1['final'] is True and a1['label'] == ('FAIL (as pre-registered)' + R2), a1
    return a1


def test_zzz_stage2_after_a_stage1_fail():
    """SPEC 18: after a final Stage 1 FAIL as pre-registered, Stage 2 is sent through every guard (no flag, no
    deviation), and is analysed with its own verdict: PASS (as pre-registered) or FAIL (as pre-registered) by its own
    counts.  Stage 0 and Stage 1 keep their labels; the Stage 1 record is not replaced; the joint comparison with Z3 of
    Stages 1 and 2 is not made (it needs a Stage 1 PASS) and the result says so; a second Stage 1 or Stage 2 job in
    the folder is refused as before."""
    for stage2_cls, want2 in ((None, 'PASS'), (FailJob, 'FAIL')):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        z0 = len(Z3_CALLS)
        a1 = _stage1_fail(wd, svc)
        n0 = len(CTX['runs'])
        with stubs(svc=svc, wd=wd):
            _ok(lambda: R.submit_stage(2, wd))
            assert 'not the first attempt' not in LAST_OUT[0] and 'sent late' not in LAST_OUT[0], LAST_OUT[0]
            if stage2_cls is not None:
                swap_job(svc, wd, 2, stage2_cls)
            _ok(main_('fetch', '--stage', '2', '--workdir', wd))
            _ok(main_('analyze-stage2', '--workdir', wd))
        assert [r['stage'] for r in CTX['runs'][n0:]] == [2], 'one Stage 2 job'
        s = R.load_session(wd)
        rec2 = R._job(s, 2)
        assert rec2['stage2_after_stage1_not_passed'] is False and rec2['local'] is False, rec2
        assert rec2['preregistration']['problems'] == [] and rec2['earlier_attempts'] == []
        lab, res_lab, head, res = _labels(wd, 2)
        assert res['verdict'] == want2 and res_lab == ('%s (as pre-registered)' % want2 + R2), res_lab
        assert res['runner']['deviations'] == [] and res['runner']['deviation_records'] == [], res['runner']
        assert ('VERDICT: %s (as pre-registered)' % want2 + R2) in head, head
        # the head of Stage 2's result says that its verdict is its own and that there is no overall PASS (fix round of
        # 12 December 2026); the heads of Stages 0 and 1 do not carry that line
        assert R.STAGE2_OWN_VERDICT in head and 'no overall PASS' in R.STAGE2_OWN_VERDICT, head
        assert not any(R.STAGE2_OWN_VERDICT in _labels(wd, j)[2] for j in (0, 1))
        assert _labels(wd, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2
        assert _labels(wd, 0)[:2] == (('PASS (as pre-registered)' + R2),) * 2
        assert s['analysis_stage1'] == a1, 'the Stage 1 record changed'
        # the joint comparison with Z3 is not made after a Stage 1 FAIL; each stage's own comparison is
        assert Z3_CALLS[z0:] == [1, 2], Z3_CALLS[z0:]
        assert 'z3_joint_comparison' not in res and res['z3_joint_comparison_not_made'] == JOINT_NOT_MADE, res.keys()
        assert not glob.glob(os.path.join(wd, 'z3_joint_comparison*'))
        assert JOINT_NOT_MADE in open(os.path.join(wd, 'stage2', 'result.txt')).read()
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(2, wd), 'already records a Stage 2 job')
            refused_with(lambda: R.submit_stage(1, wd), 'already records a Stage 1 job')
            # Stage 1 analysed again after Stage 2 was sent: the record stays, and so does Stage 2's result
            _ok(main_('analyze-stage1', '--workdir', wd))
            _ok(main_('look-again', '--workdir', wd))
        assert R.load_session(wd)['analysis_stage1'] == a1
        assert _labels(wd, 2)[1] == ('%s (as pre-registered)' % want2 + R2)
    fresh_hw()


def test_zzz_stage2_needs_a_final_stage1_verdict():
    """SPEC 18: Stage 2 still needs a Stage 1 analysis of this folder's Stage 1 job, final, that reads PASS or FAIL:
    no Stage 1 job, a job not fetched, counts not analysed, an analysis made after a change of the code, and a record
    that reads NO VERDICT each refuse with nothing sent; a final FAIL passes every check up to the typed answer; a FAIL
    record that this code does not compute from the stored counts (13.1) opens nothing either."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'locked until Stage 1 is analysed')
        _ok(lambda: R.submit_stage(1, wd))
        refused_with(lambda: R.submit_stage(2, wd), 'locked until Stage 1 is analysed')
    swap_job(svc, wd, 1, FailJob)
    with stubs(svc=svc, wd=wd):
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        refused_with(lambda: R.submit_stage(2, wd), 'locked until Stage 1 is analysed')
    with edited('code/su3models.py', open(os.path.join(PKG, 'code', 'su3models.py'), 'rb').read() + b'\n# later\n'):
        with stubs(svc=svc, wd=wd):
            _ok(main_('analyze-stage1', '--workdir', wd))
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['verdict'] == 'FAIL' and a1['final'] is False, a1
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 1 analysis was made after a change')
        _ok(main_('analyze-stage1', '--workdir', wd))
    a1 = R.load_session(wd)['analysis_stage1']
    assert a1['verdict'] == 'FAIL' and a1['final'] is True and a1['label'] == ('FAIL (as pre-registered)' + R2), a1
    s = R.load_session(wd)
    s['analysis_stage1'] = dict(a1, verdict='NO VERDICT', label=('NO VERDICT (as pre-registered)' + R2))
    R.save_session(wd, s)
    calls = len(svc.job_list_calls)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 is sent only after a Stage 1 analysis that reads PASS or '
                                                    'FAIL, and Stage 1 reads NO VERDICT')
    assert len(svc.job_list_calls) == calls, 'the service was asked before the lock refused'
    s = R.load_session(wd)
    s['analysis_stage1'] = a1
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(2, wd)) == 'not submitted (nothing was sent)', LAST_OUT[0][-1500:]
    s = R.load_session(wd)
    assert not R._job(s, 2) and not R._pending(s, 2)
    # an honest Stage 1 PASS whose record is rewritten to FAIL is refused by the re-derivation (SPEC 13.1)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    run_stage(wd, svc, 1)
    s = R.load_session(wd)
    honest = s['analysis_stage1']
    assert honest['verdict'] == 'PASS', honest
    s['analysis_stage1'] = dict(honest, verdict='FAIL', label=('FAIL (as pre-registered)' + R2))
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 stays locked')
    assert 'verdict (recorded FAIL, computed PASS)' in msg, msg
    assert not R._job(R.load_session(wd), 2)
    fresh_hw()


def test_zzz_stage2_after_a_stage1_fail_and_a_second_attempt():
    """SPEC 18 with 17.1: folder A's Stage 1 FAILs; a second attempt B restored from a backup of A taken after Stage 0
    sends Stage 1 again (NOT as pre-registered, "not the first attempt of Stage 1").  In both orders of the two Stage 2
    jobs, no Stage 2 result reads more favourably than its folder's history allows: B's Stage 2 always reads NOT as
    pre-registered (carried from B's Stage 1, and "not the first attempt" when A's came first); A's Stage 2 reads as
    pre-registered when it is the first Stage 2 job, and NOT as pre-registered when B's came first."""
    for first in ('A', 'B'):
        fresh_hw()
        svc = Svc()
        a = device_wd()
        run_stage(a, svc, 0)
        backup = os.path.join(TMP_ROOT, 'backup-zzz-%02d' % _N[0])
        shutil.copytree(a, backup)
        submit_fetch(a, svc, 1, FailJob)
        with stubs(svc=svc, wd=a):
            _ok(main_('analyze-stage1', '--workdir', a))
        b = os.path.join(PKG, 'hardware_run', 'attempt2-%s' % first)
        shutil.copytree(backup, b)
        shutil.rmtree(backup)
        run_stage(b, svc, 1)
        not_first1 = 'not the first attempt of Stage 1: 1 earlier under hardware_run/ (%s)' % folder_name(a)
        lab, res_lab, _h, res = _labels(b, 1)
        assert lab == res_lab == ('PASS (NOT as pre-registered)' + R2) and res['runner']['deviations'] == [not_first1], \
            (first, res['runner']['deviations'])
        order = (a, b) if first == 'A' else (b, a)
        for wd in order:
            run_stage(wd, svc, 2)
        with stubs(svc=svc, wd=a):
            _ok(main_('look-again', '--workdir', a))
        with stubs(svc=svc, wd=b):
            _ok(main_('look-again', '--workdir', b))
        la, kb = _labels(a, 2)[1], _kinds(b, 2)
        lb = _labels(b, 2)[1]
        assert lb == ('PASS (NOT as pre-registered)' + R2) and 'unlocked_by' in kb, (first, lb, kb)
        if first == 'A':
            assert la == ('PASS (as pre-registered)' + R2) and _kinds(a, 2) == [], (first, la, _kinds(a, 2))
            assert 'not_first_attempt' in kb, (first, kb)
        else:
            assert la == ('PASS (NOT as pre-registered)' + R2) and _kinds(a, 2) == ['not_first_attempt'], (first, la, _kinds(a, 2))
            assert 'not_first_attempt' not in kb, (first, kb)
        assert _labels(a, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2 and _labels(a, 0)[1] == ('PASS (as pre-registered)' + R2)
        # the joint comparison: made in B (its Stage 1 reads PASS), not in A
        assert os.path.exists(os.path.join(b, 'z3_joint_comparison.json'))
        assert not glob.glob(os.path.join(a, 'z3_joint_comparison*'))
    fresh_hw()


def test_zzz_between_a_stage1_fail_and_stage2():
    """SPEC 18 with 17.2, 12.2 and 12.8, between a Stage 1 FAIL and Stage 2: (1) a job that no folder records, created
    between the stages, shows as a WARNING on the Stage 2 screen; no changes nothing; after yes every stage of the
    folder reads NOT as pre-registered, the Stage 1 FAIL included.  (2) A re-adoption between the stages (another tau1)
    refuses Stage 2 and does not replace the Stage 1 record.  (3) The 7-day limit of Stage 2 counts from the fetch of
    the Stage 1 job that failed; a Stage 2 sent later reads "sent late" (also on its screen)."""
    # (1)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    _stage1_fail(wd, svc)
    _shift_times(wd, 2)
    now = datetime.datetime.now(datetime.timezone.utc)
    created = max(now - datetime.timedelta(hours=1), now.replace(hour=0, minute=0, second=0, microsecond=0))
    svc.made['other-work'] = StubJob('other-work', [], 0, 1, created=created)
    row = ('If you type yes, job(s) other-work will be listed as jobs this package does not record, and every result of '
           'this folder, the earlier stages included, will read "NOT as pre-registered"; if you type no, nothing changes')
    with stubs(svc=svc, wd=wd, typed='no'):
        refused_with(lambda: R.submit_stage(2, wd), 'not submitted')
    assert row in LAST_OUT[0] and '  WARNING   job list: ' in LAST_OUT[0], LAST_OUT[0]
    with stubs(svc=svc, wd=wd):
        _ok(main_('look-again', '--workdir', wd))
    assert _labels(wd, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2 and _labels(wd, 0)[1] == ('PASS (as pre-registered)' + R2)
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(2, wd))
        assert row in LAST_OUT[0], LAST_OUT[0]
        _ok(main_('fetch', '--stage', '2', '--workdir', wd))
        _ok(main_('analyze-stage2', '--workdir', wd))
        _ok(main_('look-again', '--workdir', wd))
    for k, want in ((0, 'PASS'), (1, 'FAIL'), (2, 'PASS')):
        lab, res_lab, head, res = _labels(wd, k)
        assert res_lab == ('%s (NOT as pre-registered)' % want + R2) and lab in (None, res_lab), (k, lab, res_lab)
        assert 'unrecorded_job' in _kinds(wd, k) and 'other-work' in head, (k, _kinds(wd, k))
    # (2)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    head_commit = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    tau = MF.PARAMS['tolerances']['tau1']
    a1 = _stage1_fail(wd, svc)
    keep = os.path.join(TMP_ROOT, 'keep-zzz-%02d' % _N[0])     # _change_tau1 commits the folder; the reset removes it
    shutil.copytree(wd, keep)
    try:
        _change_tau1()
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(2, wd), 'differ from those the first job of this folder')
            _ok(main_('analyze-stage1', '--workdir', wd))
        assert R.load_session(wd)['analysis_stage1'] == a1
        s = R.load_session(wd)
        assert not R._pending(s, 2) and not R._job(s, 2)
    finally:
        MF.PARAMS['tolerances']['tau1'] = tau
        git(PKG, 'reset', '-q', '--hard', head_commit)
        shutil.rmtree(wd, ignore_errors=True)
        shutil.copytree(keep, wd)
        shutil.rmtree(keep)
    # with the files as adopted, Stage 2 passes every check up to the typed answer
    with stubs(svc=svc, wd=wd, typed='no'):
        msg = refusal(lambda: R.submit_stage(2, wd))
        assert msg == 'not submitted (nothing was sent)', (msg, LAST_OUT[0][-1500:])
    # (3)
    s = R.load_session(wd)
    fetched = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(days=8)
    s['job_stage1']['fetched_utc'] = R._utc_text(fetched)
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd, typed='no'):
        assert refusal(lambda: R.submit_stage(2, wd)) == 'not submitted (nothing was sent)'
    import re
    m = re.search(r'NOTE      this stage is sent late \((\d+) day\(s\) (\d+) h (\d+) min after the Stage 1 job was fetched '
                  r'at %s UTC \(more than 7 days\)' % re.escape(R._utc_text(fetched)), LAST_OUT[0])
    assert m and (int(m.group(1)), int(m.group(2))) == (8, 0), LAST_OUT[0]
    t1 = R._parse_utc('2026-12-03T00:00:00Z')
    s['job_stage1']['fetched_utc'] = R._utc_text(t1)
    assert R.lateness(2, s, None, t1 + datetime.timedelta(days=7))['late'] is False
    r = R.lateness(2, s, None, t1 + datetime.timedelta(days=7, seconds=1))
    assert r['late'] is True and 'after the Stage 1 job was fetched at 2026-12-03T00:00:00Z UTC' in r['text'], r
    rec = dict(R._job(R.load_session(wd), 1), id='x', stage=2, dropped_arms=[], sent_utc='2026-12-10T00:00:01Z',
               preregistration=dict(R._job(R.load_session(wd), 1)['preregistration']))
    late = [d for d in R.deviation_records(2, rec, s, wd) if d['kind'] == 'sent_late']
    assert [d['text'] for d in late] == ['sent late: 7 day(s) 0 h 0 min 1 s after the Stage 1 job was fetched at '
                                         '2026-12-03T00:00:00Z UTC (more than 7 days)'], late      # A15
    fresh_hw()


def test_zzz_carried_from_a_stage1_fail_not_as_preregistered():
    """SPEC 18 with 11.1 (fix round of 12 December 2026, review finding): a Stage 1 FAIL that is itself NOT as
    pre-registered ("not the first attempt": folder B restored from a backup of A taken after Stage 0, after A's Stage 1
    FAILed) opens Stage 2, and its deviations are carried into that Stage 2 as 'unlocked_by', also when B's Stage 2 is
    the first Stage 2 job of hardware_run/ (no deviation of its own).  B's Stage 2 then reads NOT as pre-registered,
    with the carried line in its head; A's Stage 1 FAIL keeps its label."""
    fresh_hw()
    svc = Svc()
    a = device_wd()
    run_stage(a, svc, 0)
    backup = os.path.join(TMP_ROOT, 'backup-carry-%02d' % _N[0])
    shutil.copytree(a, backup)
    submit_fetch(a, svc, 1, FailJob)
    with stubs(svc=svc, wd=a):
        _ok(main_('analyze-stage1', '--workdir', a))
    b = os.path.join(PKG, 'hardware_run', 'attempt2-carry')
    shutil.copytree(backup, b)
    shutil.rmtree(backup)
    submit_fetch(b, svc, 1, FailJob)
    with stubs(svc=svc, wd=b):
        _ok(main_('analyze-stage1', '--workdir', b))
    not_first1 = 'not the first attempt of Stage 1: 1 earlier under hardware_run/ (%s)' % folder_name(a)
    lab1, res_lab1, _h, res1 = _labels(b, 1)
    assert lab1 == res_lab1 == ('FAIL (NOT as pre-registered)' + R2) and res1['runner']['deviations'] == [not_first1], \
        (lab1, res1['runner']['deviations'])
    a1 = R.load_session(b)['analysis_stage1']
    assert a1['final'] is True and a1['verdict'] == 'FAIL', a1
    run_stage(b, svc, 2)                       # B's Stage 2 is the first Stage 2 job under hardware_run/
    with stubs(svc=svc, wd=b):
        _ok(main_('look-again', '--workdir', b))
    carried = 'the Stage 1 analysis that unlocked this stage was NOT as pre-registered: %s' % not_first1
    lab2, res_lab2, head2, res2 = _labels(b, 2)
    assert res_lab2 == ('PASS (NOT as pre-registered)' + R2) and _kinds(b, 2) == ['unlocked_by'], (res_lab2, _kinds(b, 2))
    assert res2['runner']['deviations'] == [carried] and carried in head2, res2['runner']['deviations']
    assert ('VERDICT: PASS (NOT as pre-registered)' + R2) in head2 and R.STAGE2_OWN_VERDICT in head2, head2
    assert _labels(a, 1)[:2] == (('FAIL (as pre-registered)' + R2),) * 2
    assert not glob.glob(os.path.join(b, 'z3_joint_comparison*'))       # B's Stage 1 reads FAIL: no joint comparison
    fresh_hw()


def test_zzz_stage1_no_verdict_from_its_counts():
    """SPEC 18: a Stage 1 that reads NO VERDICT by its own counts (one layout where two are expected, SPEC 11.10; the
    counts file and its recorded sha256 replaced together, as fetch would have stored them) is final, and Stage 2 stays
    locked: refused before the service is asked, nothing sent, no marker; the 13.1 re-derivation agrees with such a
    record, so only the lock stops it."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    submit_fetch(wd, svc, 1)
    s = R.load_session(wd)
    p = os.path.join(wd, s['job_stage1']['counts_file'])
    data = json.load(open(p))
    del data['layouts']['B']
    with open(p, 'w') as f:
        json.dump(data, f)
    s['job_stage1']['counts_sha256'] = R.sha256_file(p)
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage1', '--workdir', wd))
    s = R.load_session(wd)
    a1 = s['analysis_stage1']
    assert a1['verdict'] == 'NO VERDICT' and a1['final'] is True, a1
    assert R.rederive_problems(2, s, wd) == [], R.rederive_problems(2, s, wd)
    assert R.lock_problems(2, s, False) == ['Stage 2 is locked: Stage 2 is sent only after a Stage 1 analysis that '
                                            'reads PASS or FAIL, and Stage 1 reads NO VERDICT']
    calls, n0 = len(svc.job_list_calls), len(CTX['runs'])
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(2, wd), 'and Stage 1 reads NO VERDICT')
    s = R.load_session(wd)
    assert len(svc.job_list_calls) == calls and len(CTX['runs']) == n0 and not R._job(s, 2) and not R._pending(s, 2)
    with stage2_lock(True):                    # the earlier setting refuses it too, with its own text
        assert R.lock_problems(2, s, False) == ['Stage 2 is locked: the parameters require a Stage 1 PASS, and Stage 1 '
                                                'reads NO VERDICT']
    fresh_hw()


def test_zzz_rehearsal_after_a_stage1_verdict():
    """SPEC 18 (fix round of 12 December 2026, review finding): the rehearsal's stop rule after Stage 1, with the
    stages replaced by stand-ins that only record the calls.  With the setting of the package (False): a Stage 1 PASS
    or FAIL goes on to Stage 2 without --continue-after-fail; a NO VERDICT stops before Stage 2, and goes on only with
    --continue-after-fail.  With the earlier setting (True): a FAIL stops unless --continue-after-fail is given."""
    import argparse
    import types
    wd = os.path.join(TMP_ROOT, 'rehearsal-stop')
    names = ('fake_backend', 'build_params_doc', 'params_bytes', 'prereg_problems', 'submit_stage', 'fetch',
             'validate', 'analyze')
    saved = {n: getattr(R, n) for n in names}

    def run(verdict1, flag):
        shutil.rmtree(wd, ignore_errors=True)
        os.makedirs(os.path.join(wd, 'isa', 'fake_stand_in'))
        open(os.path.join(wd, 'isa', 'fake_stand_in', 'index_stage2.json'), 'w').write('{}')
        R.save_session(wd, dict(backend='fake_stand_in', lines=index_lines(), lines_chosen_by='ranking', local=True))
        calls = []
        R.fake_backend = lambda name: types.SimpleNamespace(name='fake_stand_in', set_options=lambda **kw: None)
        R.build_params_doc = lambda folder: {}
        R.params_bytes = lambda doc: b'{}\n'
        R.prereg_problems = lambda backend, w: ({}, [], None)
        R.submit_stage = lambda k, w, kind='primary', local=None: calls.append(('submit', k)) or ('job', k)
        R.fetch = lambda k, w, job=None: calls.append(('fetch', k))
        R.validate = lambda w, nboot=None: calls.append(('validate', 0)) or {'verdict': 'PASS'}
        R.analyze = lambda k, w, nboot=None, z3=True: calls.append(('analyze', k)) or {
            'verdict': verdict1 if k == 1 else 'PASS'}
        a = argparse.Namespace(fake='FakeStandIn', workdir=wd, stage=None, line=None, seed=None, nboot=10, no_z3=True,
                               continue_after_fail=flag, sampler='primary', shots=200, no_verify_export=True,
                               fault=None)
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                R.cmd_rehearse(a)
        finally:
            for n, f in saved.items():
                setattr(R, n, f)
        return [c for c in calls if c[0] == 'submit'], out.getvalue()

    all3, two = [('submit', 0), ('submit', 1), ('submit', 2)], [('submit', 0), ('submit', 1)]
    try:
        for verdict1, flag, want in (('PASS', False, all3), ('FAIL', False, all3), ('FAIL', True, all3),
                                     ('NO VERDICT', False, two), ('NO VERDICT', True, all3)):
            sub, out = run(verdict1, flag)
            assert sub == want, (verdict1, flag, sub, out[-600:])
            assert ('rehearsal stops: Stage 1 reads %s' % verdict1 in out) == (want == two), (verdict1, flag, out[-600:])
        with stage2_lock(True):
            for verdict1, flag, want in (('PASS', False, all3), ('FAIL', False, two), ('FAIL', True, all3),
                                         ('NO VERDICT', False, two)):
                sub, out = run(verdict1, flag)
                assert sub == want, ('True', verdict1, flag, sub, out[-600:])
    finally:
        for n, f in saved.items():
            setattr(R, n, f)
        shutil.rmtree(wd, ignore_errors=True)


# ------------------------------------------------------------------------------------------------
# round 2: Stage 0 on six candidate lines, the check of each line, the selection, R10, R13, R16 (stage RUN-2a)
# ------------------------------------------------------------------------------------------------
class FaultyLines(StubJob):
    """Stage 0 counts with a fault on named candidate lines (faults: {label: kind}, set on a subclass by faulty()):
    'readout': three runs in ten of s0_cal_fin1 read q1 as 0 (e1 of fin1 0.30, as round 1's line B read), so the line
    fails the check on the readout limit alone; 'tie': s0_walk_0 reads its certain outcome in exactly half the runs and
    one other outcome in the other half (a tie: not a most frequent outcome, R6)."""
    faults = {}

    def result(self):
        out = []
        for cid, lab, _h in self.meta:
            sizes = json.load(open(os.path.join(PKG, 'predictions', 'predictions_stage0.json')))['circuits'][cid]['registers']
            d = ideal_pub(cid, 0, self.shots).data
            regs = {r: getattr(d, r).get_bitstrings() for r in sizes}
            kind = self.faults.get(lab)
            if kind == 'readout' and cid == 's0_cal_fin1':
                regs['fin'] = [('0' + b[1:]) if i < 3 * self.shots // 10 else b for i, b in enumerate(regs['fin'])]
            if kind == 'tie' and cid == 's0_walk_0':
                regs['fin'] = [('00' if i < self.shots // 2 else b) for i, b in enumerate(regs['fin'])]
            out.append(pub_result(regs, sizes))
        return results(out)


def faulty(faults):
    return type('Faulty', (FaultyLines,), {'faults': dict(faults)})


def _round1_first(out):
    assert out.splitlines()[0] == 'round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; ' \
        'Stages 1 and 2 not sent', out[:300]


def test_round2_labels_and_heads():
    """R16: one constant for the fixed words; every label keeps round 1's words and adds them; the title words come
    from su3analysis (BC5 as corrected); round 1's result is the first line of status and validate."""
    assert R.ROUND2_LABEL == ('round 2, a new attempt after round 1\'s Stage 0 FAIL (job dcemp4torb1c738u539g, 12 '
                              'December 2026)')
    for v in ('PASS', 'FAIL', 'NO VERDICT'):
        assert R._label(v, []) == '%s (as pre-registered), %s' % (v, R.ROUND2_LABEL)
        assert R._label(v, ['x']) == '%s (NOT as pre-registered), %s' % (v, R.ROUND2_LABEL)
    src = open(os.path.join(ROOT, 'code', 'run_su3.py')).read()
    assert src.count('a new attempt after round 1') == 1 and src.count("if devs else 'as pre-registered'") == 1
    # the title words of the result texts are su3analysis' own (no second copy in the runner)
    assert 'device test, round 1 -- ' not in src and 'device test, round 2 -- ' not in src and ' -- Stage %d analysis' \
        in src and src.count('A.result_title(') == 3
    assert R.ROUND1_LINE == 'round 1: ' + R.ROUND1_RESULT and R._RESULT_HEAD == '\n\n' + A.result_title(2) + \
        ' -- Stage %d analysis'
    assert R.analysis_params(1, {})['round'] == R.analysis_params(2, {})['round'] == 2
    wd = device_wd()
    assert refusal(main_('status', '--workdir', wd)) is None
    _round1_first(LAST_OUT[0])


def test_round2_stage0_clean_selection():
    """R5 to R9, R17: a clean Stage 0 on the six candidates selects A and B; validate prints every candidate, 'n of 6',
    R17's sentence and the consequences; status says the same; look-again works when only Stage 0 was sent, fetched
    and validated; a Stage 0 analysis is never made without the six pinned candidates (BC3)."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    out = LAST_OUT[0]
    _round1_first(out)
    for text in ['6 of 6 candidates passed the check.', 'Lines used for Stages 1 and 2: A and B; lines that passed the '
                 'check and are not used: C, D, E, F; lines that did not pass the check: none.',
                 "consequences (round 1's, on the selected lines A and B only): Stage 1 variant look; Stage 2 looked "
                 'arms kept; gate randomisation on', 'Stages 1 and 2 run on lines A and B and on no other line. Next: '
                 'bash su3.sh submit-stage1 --workdir %s' % R.rel_path(wd)] + [
            '  candidate %s (rank --, qubits %s): passed the check (%s)' % (
                lab, index_lines()[lab], 'selected' if lab in 'AB' else 'not used') for lab in 'ABCDEF']:
        assert text in out, (text, out)
    v = R.load_session(wd)['validation']
    assert v['selected_lines'] == v['consequences']['selected_lines'] == ['A', 'B'] and v['verdict'] == 'PASS'
    assert v['label'] == R._label('PASS', [])
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('status', '--workdir', wd)) is None
    out = LAST_OUT[0]
    _round1_first(out)
    assert '6 of 6 candidates passed the check; selected lines: A and B' in out and 'round 2 ends' not in out, out
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('look-again', '--workdir', wd)) is None
    assert 'look-again: every job on fake_marrakesh since' in LAST_OUT[0], LAST_OUT[0]
    assert R.load_session(wd)['validation']['label'] == R._label('PASS', [])
    # BC3: never without the six pinned candidates, in the pinned order
    s = R.load_session(wd)
    data, rec = R.stored_counts(0, wd, s)
    preds = A.load_predictions(0, str(R.predictions_dir()))
    good = R.analysis_params(0, rec, nboot=0, z3=False)
    assert [c['label'] for c in good['candidates']] == list('ABCDEF') and good['shots_sent_per_circuit'] == 1000
    assert [c['physical_qubits'] for c in good['candidates']] == [index_lines()[lab] for lab in 'ABCDEF']
    for bad in ({k: v for k, v in good.items() if k != 'candidates'}, dict(good, candidates=None),
                dict(good, candidates=good['candidates'][::-1]), dict(good, candidates=good['candidates'][:5]),
                dict(good, candidates=good['candidates'][:2])):
        refused_with(lambda: R.analyze_with_rule(0, data, preds, bad), 'a Stage 0 analysis is made only with the six '
                                                                        'pinned candidate lines A, B, C, D, E, F')
    for lines in ({k: v for k, v in index_lines().items() if k in 'AB'}, dict(index_lines(), F=index_lines()['A'])):
        refused_with(lambda: R.stage0_candidates(dict(rec, lines=lines)), 'a Stage 0 analysis is made only on the six '
                                                                          'pinned candidate lines')
    refused_with(lambda: R.analysis_params(0, dict(rec, shots_per_layout=None)), 'holds no number of runs sent')
    keep = dict(s['job_stage0'])
    s['job_stage0']['lines'] = {k: v for k, v in index_lines().items() if k in 'AB'}
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(main_('analyze-stage0', '--workdir', wd), 'a Stage 0 analysis is made only on the six pinned')
    s = R.load_session(wd)
    s['job_stage0'] = keep
    R.save_session(wd, s)
    fresh_hw()


def test_round2_stage0_a_fails_readout():
    """R6, R8, R9, BC4: line A fails the check on the readout limit alone (as round 1's line B did): B and C are
    selected; Stages 1 and 2 are sent on B and C only, their counts hold B and C (store_counts does not read A), and
    both read PASS as pre-registered; Stage 2 refuses a Stage 1 job record that names other lines."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0, faulty({'A': 'readout'}))
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    out = LAST_OUT[0]
    assert '5 of 6 candidates passed the check.' in out and 'Lines used for Stages 1 and 2: B and C; lines that passed ' \
        'the check and are not used: D, E, F; lines that did not pass the check: A.' in out, out
    assert out.index('candidate A (') < out.index('candidate B ('), out          # those that did not pass first
    v = R.load_session(wd)['validation']
    assert v['verdict'] == 'PASS' and v['selected_lines'] == ['B', 'C'] and v['n_passed'] == 5
    a = [x for x in v['candidates'] if x['label'] == 'A'][0]
    assert a['passes'] is False and any('readout' in r and 'fin1' in r for r in a['reasons']), a
    n0 = len(CTX['runs'])
    run_stage(wd, svc, 1)
    run_stage(wd, svc, 2)
    s = R.load_session(wd)
    for k in (1, 2):
        rec = s['job_stage%d' % k]
        assert R.pub_labels(rec) == ['B', 'C'] and sorted(rec['calibration_at_submission']['lines']) == ['B', 'C']
        data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
        assert list(data['layouts']) == ['B', 'C'] and data['layouts']['C']['physical_qubits'] == index_lines()['C']
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        assert res['verdict'] == 'PASS' and res['verdict_label'] == R._label('PASS', []), res['verdict_label']
        assert res['layouts'] == ['B', 'C'] and res['round'] == 2
        head = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read().split('\n')
        assert 'lines B %s  C %s (' % (index_lines()['B'], index_lines()['C']) in head[3], head[3]
    assert len(CTX['runs']) == n0 + 2
    # R12 (Stage 2 on exactly the Stage 1 job's lines): a record of Stage 1 on other lines is refused
    wd2 = device_wd()
    submit_fetch(wd2, svc, 0, faulty({'A': 'readout'}))
    with stubs(svc=svc, wd=wd2):
        _ok(main_('validate', '--workdir', wd2))
    run_stage(wd2, svc, 1)
    s = R.load_session(wd2)
    s['job_stage1']['pubs'] = [[c, {'B': 'A', 'C': 'B'}[lab], h] for c, lab, h in s['job_stage1']['pubs']]
    R.save_session(wd2, s)
    with stubs(svc=svc, wd=wd2):
        refused_with(lambda: R.submit_stage(2, wd2), 'Stage 2 is locked: the Stage 1 job ran on lines A and B, not on '
                                                     'exactly the recorded selection, B and C (R8, R12)')
    # and past the locks, stage_labels refuses the same record by itself
    refused_with(lambda: R.stage_labels(2, R.load_session(wd2)), 'the Stage 1 job ran on lines A and B, and the '
                                                                 'recorded selection is B and C')
    assert not R._job(R.load_session(wd2), 2) and not R._pending(R.load_session(wd2), 2)
    fresh_hw()


def test_round2_stage0_five_fail():
    """R7, R10: five candidates fail the check (on the readout limit, or on a tie for the most frequent outcome): Stage 0
    FAIL as pre-registered with no selection and no consequence; Stage 1 is refused; validate and status send the owner
    to look-again; look-again works after the FAIL."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0, faulty({'B': 'readout', 'C': 'tie', 'D': 'readout', 'E': 'tie', 'F': 'readout'}))
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('validate', '--workdir', wd)) is None
    out = LAST_OUT[0]
    _round1_first(out)
    for text in ('validate: Stage 0 %s' % R._label('FAIL', []), '1 of 6 candidates passed the check.',
                 'Lines used for Stages 1 and 2: none (fewer than 2 candidates passed the check; Stages 1 and 2 are not '
                 'sent); lines that passed the check and are not used: A; lines that did not pass the check: B, C, D, '
                 'E, F.', 'Stage 0 did not pass: round 2 ends here; Stages 1 and 2 are not sent (R7). Next: bash su3.sh '
                 'look-again --workdir %s' % R.rel_path(wd), 'consequences: none'):
        assert text in out, (text, out)
    v = R.load_session(wd)['validation']
    assert v['verdict'] == 'FAIL' and v['selected_lines'] == [] and v['n_passed'] == 1 and v['final'] is True
    assert v['consequences'] == dict(stage1_variant=None, stage2_looked_arms=None, gate_randomisation=None,
                                     selected_lines=[])
    c = {x['label']: x for x in v['candidates']}
    assert any('tie' in r for r in c['C']['reasons']) and any('readout' in r for r in c['B']['reasons']), c
    with stubs(svc=svc, wd=wd):
        # attack round 1, A12 (fullrun/F2): the refusal says that round 2 has ended, that nothing was sent, and what next
        msg = refused_with(lambda: R.submit_stage(1, wd), 'REFUSED: Stage 0 of round 2 read FAIL (1 of 6 candidates '
                                                          'passed the check, job ')
        assert 'round 2 ends here and Stages 1 and 2 are not sent (R7, R10). Nothing was sent. Next: bash su3.sh ' \
            'look-again --workdir %s' % R.rel_path(wd) in msg and 'locked until' not in msg, msg
        refused_with(lambda: R.submit_stage(0, wd), 'already records a Stage 0 job')
        assert refusal(main_('status', '--workdir', wd)) is None
    out = LAST_OUT[0]
    _round1_first(out)
    assert 'Stage 0 did not pass: round 2 ends here' in out and 'did not pass: B (' in out, out
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('look-again', '--workdir', wd)) is None
    assert 'look-again: every job on fake_marrakesh since' in LAST_OUT[0], LAST_OUT[0]
    txt = open(os.path.join(wd, 'stage0', 'result.txt')).read()
    assert txt.split('\n')[4] == 'VERDICT: ' + R._label('FAIL', []) and '1 of 6 candidates passed the check.' in txt
    # a constructed record that says PASS without a selection opens nothing either (R8 and R9: locked)
    s = R.load_session(wd)
    s['validation'] = dict(v, verdict='PASS')
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(1, wd), 'the Stage 0 validation records no selection of two candidate '
                                                          'lines in the pinned order')
    assert "not round 1's three consequences with their values (R9)" in msg, msg
    # ... nor with a selection and consequences written in (re-derived from the stored counts: FAIL)
    s = R.load_session(wd)
    s['validation'] = dict(v, verdict='PASS', selected_lines=['A', 'B'], consequences=dict(
        stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on', selected_lines=['A', 'B']))
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'verdict (recorded PASS, computed FAIL)')
    assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    fresh_hw()


def test_round2_selection_edited_by_hand():
    """R8: before each later submission the selection is worked out again from the stored Stage 0 counts; a validation
    record whose selected_lines was edited (in either place, or both) refuses the next submission."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    honest = R.load_session(wd)['validation']
    for sel in (['A', 'C'], ['B', 'C'], ['B', 'A'], ['A'], [], ['A', 'B', 'C'], ['A', 'G']):
        s = R.load_session(wd)
        s['validation'] = dict(honest, selected_lines=sel, consequences=dict(honest['consequences'], selected_lines=sel))
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            if sel in (['A', 'C'], ['B', 'C']):
                # a well-formed selection that is not the one the counts give: the re-derivation refuses
                msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 stays locked')
                assert "selected_lines (recorded %s, computed ['A', 'B'])" % sel in msg, (sel, msg)
            else:
                # not two candidates in the pinned order: no selection is recorded, and the lock says so first (R8)
                msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is locked: the Stage 0 validation records no '
                                                                  'selection of two candidate lines in the pinned order')
                assert 'selected_lines %s' % sel in msg, (sel, msg)
    for one in ('top', 'consequences'):
        s = R.load_session(wd)
        s['validation'] = (dict(honest, selected_lines=['A', 'C']) if one == 'top' else
                           dict(honest, consequences=dict(honest['consequences'], selected_lines=['A', 'C'])))
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            # the two places disagree: no selection is recorded (R8), and the lock names both
            msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is locked: the Stage 0 validation records no '
                                                              'selection of two candidate lines')
        assert ("(selected_lines ['A', 'C'], under its consequences ['A', 'B']" if one == 'top' else
                "(selected_lines ['A', 'B'], under its consequences ['A', 'C']") in msg, msg
        # past the locks, the re-derivation refuses the same record
        msg = refused_with(lambda: (_ for _ in ()).throw(SystemExit(
            '; '.join(R.rederive_problems(1, R.load_session(wd), wd)) or None)), 'records other results')
        assert "(recorded ['A', 'C'], computed ['A', 'B'])" in msg, msg
    s = R.load_session(wd)                      # a record without a selection (an older form) opens nothing
    s['validation'] = {k: v for k, v in honest.items() if k != 'selected_lines'}
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), "the Stage 0 validation records no selection of two candidate lines "
                                                    "in the pinned order (selected_lines None, under its consequences "
                                                    "['A', 'B']; R8)")
    assert "selected_lines (validation record) (recorded None, computed ['A', 'B'])" in '; '.join(
        R.rederive_problems(1, R.load_session(wd), wd))
    assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    assert R.recorded_selection({'validation': honest}) == ['A', 'B']
    for bad in (dict(honest, selected_lines=['B', 'A'], consequences=dict(honest['consequences'], selected_lines=['B', 'A'])),
                dict(honest, selected_lines=['A', 'G'], consequences=dict(honest['consequences'], selected_lines=['A', 'G'])),
                dict(honest, selected_lines=['A', 'B'], consequences=dict(honest['consequences'], selected_lines=['A']))):
        assert R.recorded_selection({'validation': bad}) is None, bad
    s = R.load_session(wd)
    s['validation'] = honest
    R.save_session(wd, s)
    assert R.rederive_problems(1, R.load_session(wd), wd) == []
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# round 2: Stages 1 and 2 on the two selected lines; R9, R12, R14, R17; the checker's findings F1 to F5 (stage RUN-2b)
# ------------------------------------------------------------------------------------------------
class LinesJob(StubJob):
    """Stage 0 counts with faults on named candidate lines, each a kind or a tuple of kinds (set on a subclass by
    lines_job()): FaultyLines' 'readout' and 'tie'; 'q1look' and 'q0look': the look's mid bit flipped in a fifth of the
    runs of the repeat-agreement circuits of q1 (s0_mcm_prep*_1) or q0 (s0_mcm_prep*_0), an agreement of 0.8 there with
    every most frequent outcome still right (round 1's rule per line passes it); 'known': both known-answer circuits read
    wrong (the check does not use them, R6).  Stages 1 and 2: 'fin1_e1_6': on that line every final read of q1 that is 1
    reads 0 in six runs of a hundred (a readout error of 0.06 that the job's own calibration circuits see and the readout
    correction undoes)."""
    faults = {}

    def kinds(self, lab):
        k = self.faults.get(lab)
        return set(k) if isinstance(k, tuple) else ({k} if k else set())

    def result(self):
        out = []
        flip = lambda b: ''.join('1' if c == '0' else '0' for c in b)      # noqa: E731
        for cid, lab, _h in self.meta:
            sizes = json.load(open(os.path.join(PKG, 'predictions', 'predictions_stage%d.json' % self.stage)))[
                'circuits'][cid]['registers']
            d = ideal_pub(cid, self.stage, self.shots).data
            regs = {r: getattr(d, r).get_bitstrings() for r in sizes}
            kinds = self.kinds(lab)
            if self.stage == 0:
                if 'readout' in kinds and cid == 's0_cal_fin1':
                    regs['fin'] = [('0' + b[1:]) if i < 3 * self.shots // 10 else b for i, b in enumerate(regs['fin'])]
                if 'tie' in kinds and cid == 's0_walk_0':
                    regs['fin'] = [('00' if i < self.shots // 2 else b) for i, b in enumerate(regs['fin'])]
                for q in (0, 1):
                    if 'q%dlook' % q in kinds and cid in ('s0_mcm_prep0_%d' % q, 's0_mcm_prep1_%d' % q):
                        regs['mid'] = [flip(b) if i < self.shots // 5 else b for i, b in enumerate(regs['mid'])]
                if 'known' in kinds and cid in ('s0_known_a', 's0_known_b'):
                    regs['fin'] = [flip(b) for b in regs['fin']]
            elif 'fin1_e1_6' in kinds and 'fin' in regs:
                ones = [i for i, b in enumerate(regs['fin']) if b[0] == '1']
                hit = set(ones[:round(0.06 * len(ones))])
                regs['fin'] = [('0' + b[1:]) if i in hit else b for i, b in enumerate(regs['fin'])]
            out.append(pub_result(regs, sizes))
        return results(out)


def lines_job(faults, times=None):
    """A LinesJob class with the given faults, and with the service's timestamps (times: {stage: {'finished', 'running'}};
    None: StubJob's own, which hold no "finished")."""
    attrs = {'faults': dict(faults)}
    if times is not None:
        attrs['metrics'] = lambda self: {'timestamps': dict(times.get(self.stage) or {})}
    return type('Lines', (LinesJob,), attrs)


def lines_sampler(job_cls):
    """A StubSampler whose jobs are of class job_cls (Stages 1 and 2 included, so that their results and metrics follow
    it)."""
    class _S(StubSampler):
        def run(self, pubs):
            job = StubSampler.run(self, pubs)
            j = job_cls(job.jid, job.meta, job.stage, job.shots)
            if CTX['svc'] is not None:
                CTX['svc'].made[j.jid] = j
            return j
    return _S


def flow_stage(wd, svc, k, job_cls, kind='primary'):
    """Submit, fetch and validate or analyse Stage k with the jobs of job_cls; returns the submission's screen."""
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job_cls)):
        assert refusal(lambda: R.submit_stage(k, wd, kind=kind)) is None, LAST_OUT[0][-2000:]
        screen = LAST_OUT[0]
        assert refusal(main_('fetch', '--stage', str(k), '--workdir', wd)) is None, LAST_OUT[0][-2000:]
        assert refusal(main_('validate' if k == 0 else 'analyze-stage%d' % k, '--workdir', wd)) is None, \
            LAST_OUT[0][-2000:]
    return screen


SELECTION_CASES = ((('A', 'B'), {}), (('A', 'C'), {'B': 'readout'}), (('B', 'C'), {'A': 'readout'}),
                   (('C', 'D'), {'A': 'readout', 'B': 'tie'}))


def test_round2_whole_flows_by_selection():
    """R8, R11, R12, R16, BC4: complete flows from Stage 0 to Stage 2 with the selections (A,B), (A,C), (B,C) and (C,D),
    each from Stage 0 counts in which the lines before the selection fail the check: every stage reads 'as
    pre-registered' with the fixed words of round 2; Stages 1 and 2 are sent, counted, calibrated, shown and reported on
    exactly the two selected lines with their letters; no deviation; status names them."""
    lines = index_lines()
    for sel, faults in SELECTION_CASES:
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        job = lines_job(faults)
        flow_stage(wd, svc, 0, job)
        v = R.load_session(wd)['validation']
        assert v['verdict'] == 'PASS' and v['selected_lines'] == list(sel) and v['final'] is True, (sel, v)
        assert v['label'] == 'PASS (as pre-registered)' + R2, v['label']
        for k in (1, 2):
            screen = flow_stage(wd, svc, k, job)
            assert 'about to submit Stage %d (one job, the 2 selected lines %s and %s):' % ((k,) + sel) in screen, screen
            assert 'circuits  %d logical x 2 lines' % (101 if k == 1 else 44) in screen, screen
            for lab in 'ABCDEF':
                assert ('  line %s    %s' % (lab, lines[lab]) in screen) == (lab in sel), (lab, screen)
            assert '  selection lines %s and %s: the first two candidates in the pinned order that passed the check' % \
                sel in screen, screen
        s = R.load_session(wd)
        assert s['analysis_stage1']['label'] == 'PASS (as pre-registered)' + R2
        for k in (0, 1, 2):
            rec = s['job_stage%d' % k]
            want = list('ABCDEF') if k == 0 else list(sel)
            assert R.pub_labels(rec) == want and rec['lines'] == lines, (k, R.pub_labels(rec))
            assert sorted(rec['calibration_at_submission']['lines']) == want, rec['calibration_at_submission']['lines']
            data = json.load(open(os.path.join(wd, 'stage%d' % k, 'counts.json')))
            assert list(data['layouts']) == want and all(data['layouts'][x]['physical_qubits'] == lines[x] for x in want)
            res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
            assert res['verdict'] == 'PASS' and res['verdict_label'] == 'PASS (as pre-registered)' + R2, \
                (sel, k, res['verdict_label'], res['runner']['deviations'])
            assert res['runner']['deviations'] == [] and res['round'] == 2 and res['layouts'] == want
            head = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read().split('\n')
            assert head[0] == A.result_title(2) + ' -- Stage %d' % k and head[1] == R.ROUND1_LINE, head[:2]
            assert head[3].startswith('job %s on fake_marrakesh, lines %s (' % (rec['id'], '  '.join(
                '%s %s' % (x, lines[x]) for x in want))), head[3]
            assert head[4] == 'VERDICT: PASS (as pre-registered)' + R2, head[4]
            if k:
                rep = res['runner']['reported']
                assert len(rep) == 3 and rep[0] == res['runner']['stage_gap']['text'] and 'reported, no verdict:' in head
                assert sorted(res['runner']['selected_lines_readout']['lines']) == list(sel)
                assert all('none is 0.050 or more' in x for x in rep[1:]), rep
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('status', '--workdir', wd)) is None
        out = LAST_OUT[0]
        _round1_first(out)
        for k in (1, 2):
            assert 'Stage %d: job %s sent %s on lines %s, counts fetched' % (
                k, s['job_stage%d' % k]['id'], s['job_stage%d' % k]['sent_utc'], ', '.join(sel)) in out, out
        assert 'selected lines: %s and %s' % sel in out, out
    fresh_hw()


def test_round2_consequences_under_a_selection():
    """R9 (the owner's answer O2): round 1's three consequences, computed on the two selected lines only, drive Stages 1
    and 2, here with the selection A and C (B fails the check): an agreement of q1 below 0.95 on C -> the recorded form
    of Stage 1 on both A and C, and Stage 2's looked arms dropped, Stage 2 without a verdict; q0 below on C -> Stage 1
    looked, Stage 2 without a verdict; the known-answer circuits failing on C -> gate randomisation off for Stages 1 and
    2, and the fallback refused (round 1's rule); the same faults on D, which is not selected -> no effect."""
    cases = (({'C': 'q1look'}, dict(stage1_variant='recorded', stage2_looked_arms='dropped', gate_randomisation='on')),
             ({'C': 'q0look'}, dict(stage1_variant='look', stage2_looked_arms='dropped', gate_randomisation='on')),
             ({'C': 'known'}, dict(stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='off')),
             ({'D': ('q1look', 'q0look', 'known')}, dict(stage1_variant='look', stage2_looked_arms='kept',
                                                         gate_randomisation='on')))
    for extra, want in cases:
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        job = lines_job(dict(extra, B='readout'))
        flow_stage(wd, svc, 0, job)
        v = R.load_session(wd)['validation']
        assert v['verdict'] == 'PASS' and v['selected_lines'] == ['A', 'C'], v
        assert v['consequences'] == dict(want, selected_lines=['A', 'C']), (extra, v['consequences'])
        assert R.stage_plan(1, R.load_session(wd))[:3] == (want['stage1_variant'], [], want['gate_randomisation'] == 'on')
        if want['gate_randomisation'] == 'off':
            # round 1's rule: the fallback cannot carry a stage with gate randomisation off.  A primary Stage 1 job that
            # ended in ERROR opens the fallback; it is refused all the same, and nothing is sent; the primary is sent
            # again below, on A and C
            with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
                assert refusal(lambda: R.submit_stage(1, wd)) is None
                swap_job(svc, wd, 1, EndedJob)
                refused_with(lambda: R.fetch(1, wd), 'ended without results')
                n1 = len(CTX['runs'])
                msg = refused_with(lambda: R.submit_stage(1, wd, kind='fallback'), 'cannot carry a job with gate '
                                                                                     'randomisation off')
            assert 'Nothing was sent' in msg and len(CTX['runs']) == n1
            assert not R._pending(R.load_session(wd), 1) and not R._job(R.load_session(wd), 1)
            assert R.stage_plan(2, R.load_session(wd))[2] is False
        n0 = len(CTX['runs'])
        flow_stage(wd, svc, 1, job)
        s = R.load_session(wd)
        r1 = CTX['runs'][n0]
        n_logical = len(R.stage_ids(1, want['stage1_variant']))
        assert s['job_stage1']['variant'] == want['stage1_variant'] and R.pub_labels(s['job_stage1']) == ['A', 'C']
        assert len(r1['pubs']) == 2 * n_logical and s['job_stage1']['n_pubs'] == 2 * n_logical
        assert r1['sampler'].options.twirling.enable_gates is (want['gate_randomisation'] == 'on')
        assert s['job_stage1']['gate_randomisation'] == want['gate_randomisation']
        res1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
        assert res1['runner']['deviations'] == [] and res1['verdict_label'].endswith('(as pre-registered)' + R2), res1[
            'verdict_label']
        if want['stage1_variant'] == 'recorded':
            assert 'rec0 e0' in res1['runner']['reported'][1], res1['runner']['reported']
        n0 = len(CTX['runs'])
        flow_stage(wd, svc, 2, job)
        s = R.load_session(wd)
        r2 = CTX['runs'][n0]
        dropped = want['stage2_looked_arms'] == 'dropped'
        assert s['job_stage2']['dropped_arms'] == (['M', 'T'] if dropped else []) and R.pub_labels(s['job_stage2']) == [
            'A', 'C']
        assert len(r2['pubs']) == 2 * (44 - (10 if dropped else 0)), len(r2['pubs'])
        assert r2['sampler'].options.twirling.enable_gates is (want['gate_randomisation'] == 'on')
        res2 = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
        assert res2['verdict'] == ('NO VERDICT' if dropped else 'PASS'), res2['verdict']
        assert res2['runner']['deviations'] == [] and res2['verdict_label'] == '%s (as pre-registered)%s' % (
            res2['verdict'], R2)
    fresh_hw()


def _plant(wd, k, mapping):
    """Rewrite the pub labels of the Stage k job record (mapping: old label -> new) in the session file: a record that
    shows the job on other lines than those it was sent on."""
    s = R.load_session(wd)
    s['job_stage%d' % k]['pubs'] = [[c, mapping.get(lab, lab), h] for c, lab, h in s['job_stage%d' % k]['pubs']]
    R.save_session(wd, s)


def test_round2_other_lines_refused_and_labelled():
    """R12, lock and deviation alike, with the selection A and C: a Stage 0 job record that does not show the six
    candidates locks Stages 1 and 2 and labels Stage 0; a Stage 1 record on other lines than the selection locks Stage 2
    and its analysis reads NOT as pre-registered; a Stage 2 record on other lines than the Stage 1 job's reads NOT as
    pre-registered; no command takes lines for Stage 1 or 2."""
    fresh_hw()
    svc = Svc()
    job = lines_job({'B': 'readout'})
    for cmd_ in ('submit-stage1', 'submit-stage2'):
        assert refusal(main_(cmd_, '--line', '1,2,3')) is not None and 'unrecognized arguments: --line' in LAST_OUT[0]
    # Stage 0 recorded on five lines (F's pubs relabelled E) before the fetch: attack round 1, A4: the record names
    # circuits on line E twice, so fetch refuses the result (NO VERDICT, the round ends) and the result carries R12's
    # deviation; Stage 1 is refused
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
    _plant(wd, 0, {'F': 'E'})
    with stubs(svc=svc, wd=wd):
        refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'more than once, so the counts of a circuit')
    res0 = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res0['verdict'] == 'NO VERDICT' and res0['verdict_label'] == 'NO VERDICT (NOT as pre-registered)' + R2
    assert any(d['kind'] == 'stage_lines' and 'the Stage 0 job ran on lines A, B, C, D, E, not on exactly the six '
               'pinned candidate lines A, B, C, D, E, F (R12)' == d['text'] for d in res0['runner']['deviation_records'])
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(1, wd), 'Stage 0 of round 2 reads NO VERDICT')
    assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    # planted after a clean Stage 0: Stage 0's label follows at the next analysis, and Stage 1 is locked even with the
    # validation that stands (PASS on A and B), or one that says PASS on A and C
    wd = device_wd()
    flow_stage(wd, svc, 0, job)
    _plant(wd, 0, {'F': 'E'})
    s = R.load_session(wd)
    texts = R.deviations(0, s['job_stage0'], s, wd)
    assert 'the Stage 0 job ran on lines A, B, C, D, E, not on exactly the six pinned candidate lines A, B, C, D, E, F ' \
        '(R12)' in texts, texts
    for v in (s['validation'], dict(s['validation'], verdict='PASS', selected_lines=['A', 'C'], consequences=dict(
            stage1_variant='look', stage2_looked_arms='kept', gate_randomisation='on', selected_lines=['A', 'C']))):
        s = R.load_session(wd)
        s['validation'] = v
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is locked: the Stage 0 job ran on lines A, B, C, D, E, '
                                                        'not on exactly the six pinned candidate lines')
    assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    # Stage 1 recorded on A and B while the selection is A and C
    wd = device_wd()
    flow_stage(wd, svc, 0, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
        assert refusal(main_('fetch', '--stage', '1', '--workdir', wd)) is None
    assert R.pub_labels(R._job(R.load_session(wd), 1)) == ['A', 'C']
    _plant(wd, 1, {'C': 'B'})
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 is locked: the Stage 1 job ran on lines A and B, not on '
                                                    'exactly the recorded selection, A and C (R8, R12)')
    res1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res1['verdict_label'] == '%s (NOT as pre-registered)%s' % (res1['verdict'], R2), res1['verdict_label']
    assert 'the Stage 1 job ran on lines A and B, not on exactly the recorded selection, A and C (R8, R12)' in \
        res1['runner']['deviations'], res1['runner']['deviations']
    assert not R._job(R.load_session(wd), 2) and not R._pending(R.load_session(wd), 2)
    # Stage 2 recorded on other lines than the Stage 1 job's
    wd = device_wd()
    for k in (0, 1):
        flow_stage(wd, svc, k, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(2, wd)) is None
        assert refusal(main_('fetch', '--stage', '2', '--workdir', wd)) is None
    _plant(wd, 2, {'C': 'D'})
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('analyze-stage2', '--workdir', wd)) is None
    res2 = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res2['verdict_label'] == '%s (NOT as pre-registered)%s' % (res2['verdict'], R2), res2['verdict_label']
    assert 'the Stage 2 job ran on lines A and D, not on exactly the lines of the Stage 1 job, A and C (R12)' in \
        res2['runner']['deviations'], res2['runner']['deviations']
    # the Stage 1 record planted on other lines after Stage 2 was analysed: Stage 2 carries it as an earlier stage's
    _plant(wd, 2, {'D': 'C'})
    _plant(wd, 1, {'C': 'E'})
    s = R.load_session(wd)
    texts = R.deviations(2, s['job_stage2'], s, wd)
    assert 'an earlier stage: the Stage 1 job ran on lines A and E, not on exactly the recorded selection, A and C ' \
        '(R8, R12)' in texts and 'the Stage 2 job ran on lines A and C, not on exactly the lines of the Stage 1 job, A ' \
        'and E (R12)' in texts, texts
    fresh_hw()


class _FaultyCheck:
    """backend.check_faulty as an IBMBackend has it, reporting the qubits of one line faulty."""

    def __init__(self, qubits):
        self.qubits = set(qubits)

    def __call__(self, circuit):
        used = {circuit.find_bit(q).index for ins in circuit.data for q in ins.qubits}
        if used & self.qubits:
            raise ValueError('faulty qubit(s) %s used' % sorted(used & self.qubits))


def test_round2_no_substitution_and_resend():
    """R8 (no substitution), R10/SPEC 11.3, R9: with the selection A and C, a selected line that cannot be used (a qubit
    reported faulty at the checks before yes; too little time left) leaves Stage 1 not sent, and no other candidate is
    sent in its place; a Stage 1 job that ended without results is sent again on A and C (primary, then the fallback
    after an ERROR, without the idle controls); Stage 2 follows on A and C."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({'B': 'readout'})
    flow_stage(wd, svc, 0, job)
    n0 = len(CTX['runs'])
    BE.check_faulty = _FaultyCheck(index_lines()['C'])
    try:
        with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'the pre-flight check check_faulty failed')
    finally:
        del BE.check_faulty
    assert 'Nothing was sent' in msg and len(CTX['runs']) == n0
    s = R.load_session(wd)
    assert not R._job(s, 1) and not R._pending(s, 1) and R.stage_labels(1, s) == ['A', 'C']
    low = Svc(usage=dict(usage_limit_seconds=600, usage_consumed_seconds=599, usage_remaining_seconds=1.0,
                         usage_limit_reached=False))
    with stubs(svc=low, wd=wd, sampler=lines_sampler(job)):
        refused_with(lambda: R.submit_stage(1, wd), 'is below 1.5 x the estimate of this job')
    assert len(CTX['runs']) == n0 and not R._job(R.load_session(wd), 1)
    # a Stage 1 job that ended without results (ERROR): sent again on A and C; the fallback is open after the ERROR
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
        first = swap_job(svc, wd, 1, EndedJob)
        refused_with(lambda: R.fetch(1, wd), 'ended without results')
        assert refusal(lambda: R.submit_stage(1, wd, kind='fallback')) is None
        assert refusal(main_('fetch', '--stage', '1', '--workdir', wd)) is None
        assert refusal(main_('analyze-stage1', '--workdir', wd)) is None
    s = R.load_session(wd)
    rec = s['job_stage1']
    assert s['ended_stage1'][0]['id'] == first and R.pub_labels(s['ended_stage1'][0]) == ['A', 'C']
    assert rec['options']['kind'] == 'fallback' and R.pub_labels(rec) == ['A', 'C'] and rec['omitted_arms'] == ['I']
    assert all(x['stage'] == 1 for x in CTX['runs'][n0:]) and len(CTX['runs']) == n0 + 2
    res1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res1['runner']['deviations'] == [] and res1['verdict_label'] == 'PASS (as pre-registered)' + R2, (
        res1['verdict_label'], res1['runner']['deviations'])
    assert any('ended without results: job %s' % first in i for i in res1['runner']['information'])
    flow_stage(wd, svc, 2, job)
    s = R.load_session(wd)
    assert R.pub_labels(s['job_stage2']) == ['A', 'C']
    res2 = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res2['verdict_label'] == 'PASS (as pre-registered)' + R2 and res2['layouts'] == ['A', 'C']
    fresh_hw()


TIMES = {0: {'running': '2026-12-02T09:00:00.000000Z', 'finished': '2026-12-02T09:00:19.250000Z'},
         1: {'running': '2026-12-02T11:30:24.250000Z', 'finished': '2026-12-02T11:45:00Z'},
         2: {'running': '2026-12-03T11:45:00+00:00', 'finished': '2026-12-03T11:50:00Z'}}


def test_round2_reported_gap_and_readout():
    """R14: every Stage 1 and Stage 2 result reports the time from the service's "finished" of the earlier stage's job
    to the "running" of this job, from the service's timestamps ('not given' when one is missing); R17: the final
    readout errors of the two selected lines from that job's own calibration circuits, with the flag where one is 0.050
    or more; neither changes a verdict or the label."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({'B': 'readout', 'C': 'fin1_e1_6'}, times=TIMES)
    for k in (0, 1, 2):
        flow_stage(wd, svc, k, job)
    for k, gap in ((1, '2 h 30 min 5 s'), (2, '24 h 0 min 0 s')):
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        g = res['runner']['stage_gap']
        assert g['seconds'] == {1: 9005.0, 2: 86400.0}[k] and g['previous_stage'] == k - 1, g
        assert g['text'] == ('time from the "finished" of the Stage %d job %s (%s) to the "running" of this job (%s), '
                             'the service\'s timestamps: %s (R14; reported, no verdict)' % (
                                 k - 1, g['previous_job'], TIMES[k - 1]['finished'], TIMES[k]['running'], gap)), g['text']
        ro = res['runner']['selected_lines_readout']
        assert sorted(ro['lines']) == ['A', 'C'] and ro['flag_at'] == 0.05
        assert ro['lines']['A']['flagged'] == [] and len(ro['lines']['C']['flagged']) == 1, ro
        assert ro['lines']['C']['flagged'][0].startswith('fin1 e1 0.06'), ro
        txt = open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
        head = txt.split('\n')
        i = head.index('reported, no verdict:')
        assert head[i + 1] == '  - ' + g['text'] and head[i + 2].startswith('  - final readout errors of line A %s' %
                                                                            index_lines()['A'])
        assert head[i + 3].startswith('  - final readout errors of line C %s' % index_lines()['C']), head[i + 3]
        assert 'FLAG (fin1 e1 0.06' in head[i + 3] and 'a line that passed the check at Stage 0 read worse in this ' \
            'job; the flag changes no verdict' in head[i + 3], head[i + 3]
        assert head[i + 2].endswith('none is 0.050 or more (R17; reported, no verdict)'), head[i + 2]
        # the flag changes no verdict and no label (the readout correction undoes the 0.06 the calibration saw)
        assert res['verdict'] == 'PASS' and res['verdict_label'] == 'PASS (as pre-registered)' + R2, res['verdict_label']
        assert res['runner']['deviations'] == []
    # 'not given' when a timestamp is missing (StubJob's metrics hold no "finished"), or cannot be read
    s = R.load_session(wd)
    s['job_stage0']['metrics'] = {'timestamps': {'running': '2026-12-02T09:00:00Z'}}
    s['job_stage1']['metrics'] = {'timestamps': {'running': 'yesterday', 'finished': '2026-12-02T11:45:00Z'}}
    g1 = R.stage_gap(1, s, s['job_stage1'])
    assert g1['seconds'] is None and g1['text'].endswith('the service\'s timestamps: not given (the "finished" of the '
                                                         'Stage 0 job and the "running" of this job are missing or cannot '
                                                         'be read) (R14; reported, no verdict)'), g1['text']
    s['job_stage1']['metrics'] = 'unavailable: RuntimeError'
    s['job_stage2']['metrics'] = {}
    g2 = R.stage_gap(2, s, s['job_stage2'])
    assert '(not given) to the "running" of this job (not given)' in g2['text'] and g2['seconds'] is None, g2['text']
    # R17 with a value missing: flagged as having no value
    ro = R.selected_lines_readout(2, s, s['job_stage2'], {'readout': {'A': {'fin0': {'e0': 0.01, 'e1': 0.0499},
                                                                              'fin1': {'e0': 0.05, 'e1': 0.01}}}})
    assert ro['lines']['A']['flagged'] == ['fin1 e0 0.0500'] and ro['lines']['C']['flagged'] == [
        'fin0 e0 without a value', 'fin0 e1 without a value', 'fin1 e0 without a value', 'fin1 e1 without a value'], ro
    fresh_hw()


def test_round2_checker_findings_f1_to_f4():
    """The check of RUN-2a: F1, a Stage 0 analysis takes the candidates' qubits from the pinned export the job was sent
    from (a job record whose lines differ from it, or an export that is gone or changed, is refused); F2, a Stage 0
    result that fetch refuses is written as a result (NO VERDICT for every candidate, R16's label and head) and follows
    the job list like any other; F3, validate after a change names the record that stands and its lines; F4, a time left
    just below a limit reads as below it."""
    fresh_hw()
    svc = Svc()
    # F1
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job({}))
    s = R.load_session(wd)
    rec = s['job_stage0']
    lines = index_lines()
    swapped = dict(lines, A=lines['B'], B=lines['A'])
    for bad in (dict(rec, lines=swapped), dict(rec, export=dict(rec['export'], index_sha256='0' * 64)),
                dict(rec, export=dict(rec['export'], folder='isa/elsewhere')), {k: v for k, v in rec.items() if k != 'export'}):
        msg = refused_with(lambda: R.analysis_params(0, bad, wd=wd), 'REFUSED: ')
        assert ('the pinned export it was sent from names' in msg if bad.get('lines') == swapped else
                'takes the six candidate lines from the pinned export the job was sent from' in msg), msg
    s['job_stage0'] = dict(rec, lines=swapped)
    s['lines'] = swapped
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(main_('analyze-stage0', '--workdir', wd), 'the pinned export it was sent from names A %s' % lines['A'])
    # F2 (in a folder of its own: another folder's Stage 0 would make it 'not the first attempt')
    fresh_hw()
    svc = Svc()                    # and a service account of its own (the first folder's job would be unrecorded)
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        swap_job(svc, wd, 0, ShortOne)
        refused_with(lambda: R.fetch(0, wd), 'Stage 0 reads NO VERDICT for all 6 candidate lines (R10)')
    out = LAST_OUT[0]
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['verdict'] == 'NO VERDICT' and res['verdict_label'] == 'NO VERDICT (as pre-registered)' + R2, res
    assert 'Stage 0: NO VERDICT (as pre-registered)' + R2 in out, out
    assert [c['label'] for c in res['candidates']] == list('ABCDEF') and {c['verdict'] for c in res['candidates']} == {
        'NO VERDICT'} and res['selected_lines'] == [] and 's0_walk_0__E returned 999' in res['fetch_refused']['why']
    txt = open(os.path.join(wd, 'stage0', 'result.txt')).read()
    head = txt.split('\n')
    assert head[0] == A.result_title(2) + ' -- Stage 0' and head[1] == R.ROUND1_LINE and head[4] == 'VERDICT: ' + \
        res['verdict_label'], head[:5]
    assert '\n\n' + A.result_title(2) + ' -- Stage 0 analysis: none (fetch refused the result)\n' in txt
    assert 'no line was checked and none is selected; round 2 ends here' in txt and 'A %s: NO VERDICT' % lines['A'] in txt
    with stubs(svc=svc, wd=wd):
        refused_with(main_('validate', '--workdir', wd), 'no Stage 0 counts: fetch refused the result')
    # the label follows the job list: an unrecorded job makes it NOT as pre-registered, as any result
    svc.made['someone-elses-job'] = StubJob('someone-elses-job', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('look-again', '--workdir', wd)) is None
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['verdict_label'] == 'NO VERDICT (NOT as pre-registered)' + R2, res['verdict_label']
    txt = open(os.path.join(wd, 'stage0', 'result.txt')).read()
    assert txt.split('\n')[4] == 'VERDICT: NO VERDICT (NOT as pre-registered)' + R2 and 'someone-elses-job' in txt
    del svc.made['someone-elses-job']
    # F3: a validate after a change computes another selection: the screen names the record that stands
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job({}))
    real = A.analyze_stage

    def other(k, data, predictions=None, params=None):
        r = real(k, data, predictions=predictions, params=params)
        r['selected_lines'] = ['A', 'C']
        r['consequences']['selected_lines'] = ['A', 'C']
        return r
    p = os.path.join(PKG, 'code', 'su3analysis.py')
    orig = open(p, 'rb').read()
    open(p, 'ab').write(b'\n# local edit\n')
    A.analyze_stage = other
    try:
        with stubs(svc=svc, wd=wd):
            assert refusal(main_('validate', '--workdir', wd)) is None
    finally:
        A.analyze_stage = real
        open(p, 'wb').write(orig)
    out = LAST_OUT[0]
    assert 'validate: this run computed Stage 0 PASS (NOT as pre-registered)' + R2 + '; it is NOT recorded' in out, out
    assert '  session record: the final record of' in out and 'what this run computed (not recorded; it opens and ' \
        'selects nothing):' in out, out
    assert 'validate: the record that stands: Stage 0 PASS (as pre-registered)' + R2 + '; lines of Stages 1 and 2 in ' \
        'that record: A and B' in out, out
    assert 'Stages 1 and 2 run on lines A and B and on no other line.' in out, out
    assert out.index('the record that stands') > out.index('what this run computed'), out
    assert R.load_session(wd)['validation']['selected_lines'] == ['A', 'B']
    # F4
    # attack round 1, A15: the limit is 1.5 x 245.4 = 368.1 s, compared and printed without a floating-point tail
    lim = round(R.whole_round_estimate()[2], 6)
    assert lim == 368.1 and R.whole_round_problem(dict(read=True, remaining_s=lim)) is None
    msg = R.whole_round_problem(dict(read=True, remaining_s=368.0999))
    assert 'the time left on the instance, 368.0999 s as the service reports it, is below' in msg and \
        msg.endswith('= 368.1000 s)'), msg
    msg = R.whole_round_problem(dict(read=True, remaining_s=300.0))
    assert '300.0 s as the service reports it' in msg and msg.endswith('x1.5 = 368.1 s)'), msg
    e2 = R.estimate_seconds(96000)[1]
    msg = R.time_left_problem(dict(read=True, remaining_s=53.3999), 96000)
    assert '53.3999 s as the service reports it' in msg and msg.endswith('= 53.4000 s)'), (e2, msg)
    assert R.time_left_problem(dict(read=True, remaining_s=53.5), 96000) is None
    msg = R.time_left_problem(dict(read=True, remaining_s=10.0), 96000)
    assert msg.endswith('(35.6 s x 1.5 = 53.4 s)') and '10.0 s as the service reports it' in msg, msg
    fresh_hw()


# ------------------------------------------------------------------------------------------------
# attack round 1 (13 December 2026), group A: the runner's jobs, records, locks and messages (ATTACK1_JUDGEMENT A1-A15)
# ------------------------------------------------------------------------------------------------
FIVE_FAIL = {'B': 'readout', 'C': 'tie', 'D': 'readout', 'E': 'tie', 'F': 'readout'}


def _move_record(wd, k, key):
    """The attacker's hand edit (locks/L1): the Stage k job record, which returned a result, moved from job_stage<k> into
    the list key (ended_stage<k>, refused_stage<k> or wrongly_recorded_stage<k>), as fetch moves a job that ended
    without results.  Returns its id."""
    s = R.load_session(wd)
    rec = s.pop('job_stage%d' % k)
    rec.update(status='JobStatus.ERROR', status_word='ERROR', ended_utc=R.utc(), error='RuntimeError: moved by hand')
    s.setdefault(key % k, []).append(rec)
    R.save_session(wd, s)
    return rec['id']


def test_attack1_a1_a_result_never_frees_its_stage():
    """A1 (locks/L1): a job that returned a result, moved by hand into ended_stage<k> (or refused_stage<k>, or
    wrongly_recorded_stage<k>), does not free its stage: submit-stage<k> is refused and nothing is sent; every result of
    the folder carries the deviation (after the next look); the result files of the stage refuse it too when the fields
    were stripped as well; a second folder counts such a job as an earlier attempt; a job that ended without results
    still frees its stage (test_k_ended_job_frees_the_stage)."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    assert R.load_session(wd)['validation']['verdict'] == 'FAIL'
    jid = _move_record(wd, 0, 'ended_stage%d')
    n = len(svc.made)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(lines_job({}))):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'REFUSED: Stage 0 is not sent again in this folder: the session '
                                                         'file records Stage 0 job %s, recorded as a job that ended '
                                                         'without results, holds counts_sha256' % jid)
        assert 'A job that returned a result counts (R10)' in msg and 'Nothing was sent; show this message to Claude' in \
            msg, msg
        assert len(svc.made) == n and not R._pending(R.load_session(wd), 0)
        assert refusal(main_('look-again', '--workdir', wd)) is None
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['verdict_label'] == 'FAIL (NOT as pre-registered)' + R2, res['verdict_label']
    d = [x for x in res['runner']['deviation_records'] if x['kind'] == R.RETURNED_RESULT_KIND]
    assert len(d) == 1 and d[0]['text'].startswith('a job that returned a result is recorded in this folder\'s session '
                                                   'file as a job that ended without results: Stage 0 job %s (its '
                                                   'record holds '
                                                   'counts_sha256' % jid), d
    s = R.load_session(wd)
    assert not any('ended without results: job %s' % jid in i for i in R.information(0, s['ended_stage0'][0], s, wd))
    # (ii) the fields stripped by hand as well: the result files of stage0/ still refuse it
    for f in R.RESULT_FIELDS:
        s['ended_stage0'][0].pop(f, None)
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        msg = refused_with(lambda: R.submit_stage(0, wd), 'Stage 0 is not sent again in this folder')
    assert 'stage0/ holds counts.json, raw_result.json, result.json, result files of a Stage 0 job that this folder does ' \
        'not record as its Stage 0 job' in msg, msg
    assert len(svc.made) == n
    # Stage 1, and the other lists: the same
    for key in ('ended_stage%d', 'refused_stage%d', 'wrongly_recorded_stage%d'):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        flow_stage(wd, svc, 0, lines_job({}))
        flow_stage(wd, svc, 1, FailJob)
        jid = _move_record(wd, 1, key)
        n = len(svc.made)
        with stubs(svc=svc, wd=wd, sampler=lines_sampler(lines_job({}))):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is not sent again in this folder: the session '
                                                             'file records Stage 1 job %s, recorded as %s' % (
                                                                 jid, dict(R.FREED_KEYS)[key]))
            assert len(svc.made) == n
            assert refusal(main_('look-again', '--workdir', wd)) is None
        for k in (0, 1):
            res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
            assert '(NOT as pre-registered)' in res['verdict_label'] and any(
                x['kind'] == R.RETURNED_RESULT_KIND for x in res['runner']['deviation_records']), (key, k, res['runner'])
    # a second folder: the moved job counts as an earlier attempt there
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    _move_record(wd, 0, 'ended_stage%d')
    wd2 = device_wd()
    assert R.earlier_attempts(0, wd2) == [folder_name(wd)]
    # an honest ended record (no result fields) still does not count, and frees nothing it should not
    s = R.load_session(wd)
    for f in R.RESULT_FIELDS:
        s['ended_stage0'][0].pop(f, None)
    R.save_session(wd, s)
    assert R.earlier_attempts(0, wd2) == [] and R.returned_result_records(s) == []
    fresh_hw()


def test_attack1_a2_wrongly_recorded_result_keeps_the_marker():
    """A2 (locks/L2): a job recorded by hand that returns a wrong number of results (it may be this submission's own job
    with a circuit missing) is moved to wrongly_recorded_stage0 with its raw result; resolve-pending --none then refuses
    and keeps the marker, so Stage 0 is not sent again in this folder; fetch's message no longer points to --none."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    age_marker(wd, 0, seconds=180)
    p = R._pending(R.load_session(wd), 0)
    t0 = R._parse_utc(p['started_utc'])
    svc.made['the-real-job'] = StubJob('the-real-job', [tuple(x) for x in p['pubs']][:-1], 0, 1000,
                                       created=t0 + datetime.timedelta(seconds=3))
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--id', 'the-real-job', '--workdir', wd))
        msg = refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'is not this submission\'s job')
        assert 'resolve-pending --stage 0 --none' not in msg and 'If no other job lies near the marker, show this message ' \
            'to Claude: job the-real-job returned a result, so the marker stays and Stage 0 is not sent again in this ' \
            'folder' in msg, msg
        msg = refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd),
                           'REFUSED: job the-real-job, recorded by hand for this Stage 0 submission and found by fetch not '
                           'to be its job, returned a result, which is stored (stage0/raw_result.json, sha256 ')
        assert 'so the marker is not removed and Stage 0 is not sent again in this folder' in msg, msg
        refused_with(lambda: R.submit_stage(0, wd), 'was never recorded as sent')
    s = R.load_session(wd)
    assert R._pending(s, 0) and not R._job(s, 0) and not s.get('cleared_pending_stage0')
    assert [r['id'] for r in s['wrongly_recorded_stage0']] == ['the-real-job'] and \
        s['wrongly_recorded_stage0'][0]['raw_result_sha256']
    # the marker gone by hand too: the stage is still not sent (A1)
    s.pop('job_stage0_pending')
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(lambda: R.submit_stage(0, wd), 'Stage 0 is not sent again in this folder: the session file records '
                                                    'Stage 0 job the-real-job, recorded as a job recorded by hand and '
                                                    'found not to be this submission\'s, holds raw_result_sha256')
    fresh_hw()


class ShortStage(StubJob):
    """One pub of a Stage 1 or Stage 2 result came back with one run fewer than sent."""

    def result(self):
        return results(ideal_pub(cid, self.stage, self.shots - (1 if n == 3 else 0))
                       for n, (cid, _lab, _h) in enumerate(self.meta))


def test_attack1_a3_refused_fetch_in_stages_1_and_2():
    """A3 (locks/L3): a result that fetch refuses at Stage 1 (or 2) is recorded like Stage 0's: counts_refused, result.json
    and result.txt with NO VERDICT and R16's label and head; fetch, the analysis and a second submission are refused with
    the NO VERDICT text (no second fetch is suggested); status says so; a Stage 1 NO VERDICT keeps Stage 2 locked."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({})
    flow_stage(wd, svc, 0, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
        jid = swap_job(svc, wd, 1, ShortStage)
        msg = refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'returned 1999 shots, the job sent 2000')
    assert 'fetch may be run again' not in msg and 'Stage 1 reads NO VERDICT: the result that came back cannot be ' \
        'judged' in msg and 'Stage 2 is not sent (a Stage 1 NO VERDICT opens nothing, SPEC 18)' in msg, msg
    assert 'Stage 1: NO VERDICT (as pre-registered)' + R2 in LAST_OUT[0], LAST_OUT[0]
    rec = R._job(R.load_session(wd), 1)
    assert rec['counts_refused'] and not rec.get('counts_sha256') and rec['raw_result_sha256']
    res = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res['verdict'] == 'NO VERDICT' and res['verdict_label'] == 'NO VERDICT (as pre-registered)' + R2 and \
        res['layouts'] == ['A', 'B'] and 'returned 1999 shots' in res['fetch_refused']['why'], res
    txt = open(os.path.join(wd, 'stage1', 'result.txt')).read()
    head = txt.split('\n')
    assert head[0] == A.result_title(2) + ' -- Stage 1' and head[1] == R.ROUND1_LINE and head[4] == 'VERDICT: ' + \
        res['verdict_label'], head[:5]
    assert 'VERDICT: NO VERDICT for Stage 1 on lines A and B' in txt and 'Stage 2 is not sent (a Stage 1 NO VERDICT ' \
        'opens nothing, SPEC 18)' in txt, txt
    with stubs(svc=svc, wd=wd):
        refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'was refused at the fetch of')
        refused_with(main_('analyze-stage1', '--workdir', wd), 'no Stage 1 counts: fetch refused the result of job %s' % jid)
        refused_with(lambda: R.submit_stage(1, wd), 'already records a Stage 1 job')
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 is locked: fetch refused the result of the Stage 1 job %s, '
                                                    'so Stage 1 reads NO VERDICT, and a Stage 1 NO VERDICT opens nothing'
                     % jid)
        assert refusal(main_('status', '--workdir', wd)) is None
    out = LAST_OUT[0]
    assert 'fetch refused the result: NO VERDICT; Stage 1 is not sent again in this folder, and Stage 2 is not sent' in \
        out and 'Stage 1 analysis: NO VERDICT (as pre-registered)' + R2 + ' (final); fetch refused the result' in out, out
    # the label follows the job list like any result
    svc.made['someone-elses-job'] = StubJob('someone-elses-job', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('look-again', '--workdir', wd)) is None
    assert json.load(open(os.path.join(wd, 'stage1', 'result.json')))['verdict_label'] == \
        'NO VERDICT (NOT as pre-registered)' + R2
    # Stage 2
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    for k in (0, 1):
        flow_stage(wd, svc, k, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(2, wd)) is None
        swap_job(svc, wd, 2, ShortStage)
        msg = refused_with(main_('fetch', '--stage', '2', '--workdir', wd), 'the job sent 2000')
        assert 'Stage 2 reads NO VERDICT' in msg and 'Stage 2 is not sent again in this folder' in msg, msg
        refused_with(lambda: R.submit_stage(2, wd), 'already records a Stage 2 job')
        assert refusal(main_('status', '--workdir', wd)) is None
    assert 'Stage 2 analysis: NO VERDICT (as pre-registered)' + R2 + ' (final); fetch refused the result' in LAST_OUT[0]
    res = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res['verdict'] == 'NO VERDICT' and STAGE2_OWN_LINE in open(os.path.join(wd, 'stage2', 'result.txt')).read()
    fresh_hw()


STAGE2_OWN_LINE = "this is Stage 2's own verdict"


def test_attack1_a4_pubs_are_the_pinned_list():
    """A4 (locks/L4): R12's lock and deviation also require that the pubs are exactly the pinned list of the stage on its
    lines (their number, n_pubs and n_logical; each (circuit, line) once, in the order sent; the pinned hashes);
    counts_from_result refuses a circuit on a line named twice."""
    fresh_hw()
    svc = Svc()
    job = lines_job({})
    # doubled pubs, a job returning results for all of them (the attacker's P1a): NO VERDICT and NOT as pre-registered
    wd = device_wd()
    flow_stage(wd, svc, 0, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
    s = R.load_session(wd)
    s['job_stage1']['pubs'] = s['job_stage1']['pubs'] * 2
    R.save_session(wd, s)
    svc.made[s['job_stage1']['id']].meta = [tuple(p) for p in s['job_stage1']['pubs']]
    with stubs(svc=svc, wd=wd):
        msg = refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'more than once, so the counts of a circuit')
    res = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res['verdict'] == 'NO VERDICT' and res['verdict_label'] == 'NO VERDICT (NOT as pre-registered)' + R2, res
    assert any('the Stage 1 job record holds 404 pubs, n_pubs 202 and n_logical 101' in d for d in
               res['runner']['deviations']), res['runner']['deviations']
    # one B pub relabelled A (the attacker's P1b): refused at fetch as well
    wd = device_wd()
    flow_stage(wd, svc, 0, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        assert refusal(lambda: R.submit_stage(1, wd)) is None
    s = R.load_session(wd)
    i = [n for n, p in enumerate(s['job_stage1']['pubs']) if p[1] == 'B'][0]
    s['job_stage1']['pubs'][i][1] = 'A'
    R.save_session(wd, s)
    with stubs(svc=svc, wd=wd):
        refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'more than once')
    res = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res['verdict_label'] == 'NO VERDICT (NOT as pre-registered)' + R2 and any(
        'names a circuit on a line more than once (%s on line A)' % s['job_stage1']['pubs'][i][0] in d
        for d in res['runner']['deviations']), res['runner']['deviations']
    # after a clean Stage 1: a pub hash, the order, n_pubs or a pub left out, each changed by hand: Stage 2 is locked and
    # Stage 1's label follows
    wd = device_wd()
    for k in (0, 1):
        flow_stage(wd, svc, k, job)
    clean = R.load_session(wd)['job_stage1']
    cases = (('hash', lambda r: r['pubs'][5].__setitem__(2, '0' * 64), 'whose sha256 is not the pinned one'),
             ('order', lambda r: r['pubs'].__setitem__(slice(0, 2), r['pubs'][1::-1]), 'in another order'),
             ('n_pubs', lambda r: r.__setitem__('n_pubs', 200), 'n_pubs 200'),
             ('left out', lambda r: (r['pubs'].pop(), r.__setitem__('n_pubs', 201)), 'holds 201 pubs'))
    for name, change, text in cases:
        s = R.load_session(wd)
        rec = json.loads(json.dumps(clean))
        change(rec)
        s['job_stage1'] = rec
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 is locked: ')
        assert text in msg, (name, msg)
        texts = R.deviations(1, rec, R.load_session(wd), wd)
        assert any(text in t for t in texts), (name, texts)
    s = R.load_session(wd)
    s['job_stage1'] = clean
    R.save_session(wd, s)
    assert R.ran_on_problem(1, clean, s, wd) is None and R.ran_on_problem(0, s['job_stage0'], s, wd) is None
    # counts_from_result by itself
    rec = dict(clean, pubs=clean['pubs'] + clean['pubs'][:1])
    refused_with(lambda: R.counts_from_result(1, rec, [None] * len(rec['pubs'])), 'names %s__A more than once' %
                 clean['pubs'][0][0])
    fresh_hw()


def test_attack1_a5_a7_rederivation_and_the_export_message():
    """A5 (rule/F1): the re-derivation compares n_passed, n_candidates, data_set_ok and every candidate's label, passes
    and reasons, so a validation whose table was edited (the selection kept) opens nothing.  A7 (rule/F3): an export
    index changed after Stage 0 is named once, said to differ from the one the job was sent from, and the next step is
    given."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job({}))
    honest = R.load_session(wd)['validation']
    edits = []
    v = json.loads(json.dumps(honest))
    for c in v['candidates']:
        c['passes'] = c['label'] in ('C', 'D')
        c['reasons'] = [] if c['passes'] else ['edited by hand']
    edits.append(('candidates (label, passes, reasons)', v))
    edits.append(('n_passed', dict(honest, n_passed=2)))
    edits.append(('data_set_ok', dict(honest, data_set_ok=False)))
    edits.append(('n_candidates', dict(honest, n_candidates=5)))
    v = json.loads(json.dumps(honest))
    v['candidates'][3]['reasons'] = ['edited by hand']
    edits.append(('candidates (label, passes, reasons)', v))
    for field, v in edits:
        s = R.load_session(wd)
        s['validation'] = v
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 stays locked')
        assert '%s (recorded ' % field in msg, (field, msg)
        assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
    s = R.load_session(wd)
    s['validation'] = honest
    R.save_session(wd, s)
    assert R.rederive_problems(1, R.load_session(wd), wd) == []
    # A7
    idx = os.path.join(PKG, 'isa', 'fake_marrakesh', 'index_stage0.json')
    orig = open(idx, 'rb').read()
    try:
        open(idx, 'wb').write(orig + b'\n')
        with stubs(svc=svc, wd=wd):
            msg = refused_with(main_('analyze-stage0', '--workdir', wd), 'REFUSED: a Stage 0 analysis takes the six ')
    finally:
        open(idx, 'wb').write(orig)
    assert msg.count('index_stage0.json') == 1 and 'the export index isa/fake_marrakesh/index_stage0.json differs from ' \
        'the one the job was sent from' in msg, msg
    assert msg.endswith('nothing was analysed. Restore it with git (git checkout -- isa/fake_marrakesh; bash su3.sh '
                        'check-prereg lists the files that differ from their committed versions), then run this command '
                        'again'), msg
    fresh_hw()


def test_attack1_a8_export_not_made_again_after_stage0():
    """A8 (walk/W2): export-isa --backend is refused, before the service is asked, once any folder under hardware_run/
    records a Stage 0 job or marker (here an ended one; and a pending one).  Check round 2, R2: the refusal says what the
    folder holds (the texts below follow it); what no longer refuses is in test_check2_r2_*."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        jid = swap_job(svc, wd, 0, EndedJob)
        refused_with(lambda: R.fetch(0, wd), 'ended without results')
    wd2 = device_wd()
    for w in (wd, wd2):
        with stubs(svc=None, wd=w):           # the service is never reached
            msg = refused_with(main_('export-isa', '--backend', 'fake_marrakesh', '--workdir', w),
                               'REFUSED: hardware_run/%s holds a record of Stage 0 job %s (recorded as a job that ended '
                               'without results), so the export of the pinned lines cannot be made again' % (
                                   folder_name(wd), jid))
        assert 'restore it with git: git checkout -- isa/fake_marrakesh. Nothing was exported' in msg, msg
    fresh_hw()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    held = ('hardware_run/%s holds a pending Stage 0 submission that was never recorded as sent, so it may have reached '
            'the service (started %s UTC)' % (folder_name(wd), R._pending(R.load_session(wd), 0)['started_utc']))
    with stubs(svc=None, wd=wd):
        refused_with(main_('export-isa', '--backend', 'fake_marrakesh', '--workdir', wd), 'REFUSED: %s, so the export of '
                                                                                         'the pinned lines' % held)
    assert R.stage0_sent_folders() == [held]
    fresh_hw()
    device_wd()
    assert R.stage0_sent_folders() == []
    fresh_hw()


def test_attack1_a9_a_second_run_writes_nothing():
    """A9 (walk/W4): a second validate or analyze that does not replace the record writes nothing and says so; a missing
    result.json is written; a look at the job list that changes the label rewrites the files (round 1's rule: labels
    follow the latest look)."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({})
    for k in (0, 1, 2):
        flow_stage(wd, svc, k, job)

    def files():
        return {k: (open(os.path.join(wd, 'stage%d' % k, 'result.json'), 'rb').read(),
                    open(os.path.join(wd, 'stage%d' % k, 'result.txt'), 'rb').read()) for k in (0, 1, 2)}
    before = files()
    s0 = R.load_session(wd)
    for argv in (('validate',), ('analyze-stage0',), ('analyze-stage1',), ('analyze-stage2',)):
        with stubs(svc=svc, wd=wd):
            assert refusal(main_(*argv, '--workdir', wd)) is None
        assert 'NOTHING WAS WRITTEN' in LAST_OUT[0] or 'Stage 0 is not analysed again' in LAST_OUT[0], (argv, LAST_OUT[0])
        assert 'written %s' % os.path.join(wd, 'stage') not in LAST_OUT[0], (argv, LAST_OUT[0])
        assert files() == before, argv
    s = R.load_session(wd)
    assert s['validation'] == s0['validation'] and s['analysis_stage1'] == s0['analysis_stage1']
    # validate before Stage 1 was sent: the record stands, nothing is written, and it says so
    wd2 = device_wd()
    flow_stage(wd2, svc, 0, job)
    b0 = open(os.path.join(wd2, 'stage0', 'result.json'), 'rb').read()
    with stubs(svc=svc, wd=wd2):
        assert refusal(main_('validate', '--workdir', wd2)) is None
    out = LAST_OUT[0]
    lab = R.load_session(wd2)['validation']['label']          # NOT as pre-registered: wd's Stage 0 came first
    assert 'Stage 0: this run computed %s; NOTHING WAS WRITTEN: the final record of ' % lab in out and \
        'validate: this run computed Stage 0 %s; it is NOT recorded, and nothing was written' % lab in out, out
    assert open(os.path.join(wd2, 'stage0', 'result.json'), 'rb').read() == b0
    # a missing result.json is written again
    os.remove(os.path.join(wd2, 'stage0', 'result.json'))
    with stubs(svc=svc, wd=wd2):
        assert refusal(main_('validate', '--workdir', wd2)) is None
    assert os.path.exists(os.path.join(wd2, 'stage0', 'result.json'))
    # a look that changes the label rewrites the files of every analysed stage
    svc.made['someone-elses-job'] = StubJob('someone-elses-job', [], 0, 1)
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('look-again', '--workdir', wd)) is None
    after = files()
    assert all(after[k] != before[k] for k in (0, 1, 2))
    for k in (0, 1, 2):
        assert '(NOT as pre-registered)' in json.loads(after[k][0])['verdict_label']
    del svc.made['someone-elses-job']
    fresh_hw()


def test_attack1_a10_no_saved_key():
    """A10 (walk/W5): with no IBM key saved, a command that needs the service refuses with a plain message, no
    traceback (the library's own AccountNotFoundError; nothing is sent)."""
    from qiskit_ibm_runtime.accounts import management as M
    fresh_hw()
    wd = device_wd()
    old = (R._STATE['service_factory'], M._DEFAULT_ACCOUNT_CONFIG_JSON_FILE)
    R._STATE['service_factory'] = None
    M._DEFAULT_ACCOUNT_CONFIG_JSON_FILE = os.path.join(TMP_ROOT, 'no-such-home', '.qiskit', 'qiskit-ibm.json')
    try:
        msg = refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
    finally:
        R._STATE['service_factory'], M._DEFAULT_ACCOUNT_CONFIG_JSON_FILE = old
    assert msg == R.NO_KEY_REFUSAL and 'Traceback' not in LAST_OUT[0], (msg, LAST_OUT[0])
    assert msg == ('REFUSED: no IBM key is saved on this laptop: the service library found no saved account of the '
                   'channel ibm_quantum_platform. Save the key with bash su3.sh save-account (README_RUN.md step 4, its '
                   'second command), then run this command again. Nothing was sent')
    fresh_hw()


def test_attack1_a11_further_attempt_after_round2_ended():
    """A11 (walk/W6): a Stage 0 sent in another folder after round 2's own Stage 0 read a final FAIL (or NO VERDICT)
    carries the fixed line, with the count of Stage 0 attempts counting round 1's; a further Stage 0 after a PASS does
    not (it is 'not the first attempt' as before)."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    wd2 = device_wd()
    screen = flow_stage(wd2, svc, 0, lines_job({}))
    line = ('round 2 ended at Stage 0 under its pre-registration (Stage 0 FAIL in %s); this is a further attempt: Stage '
            '0 attempt 3, counting round 1\'s Stage 0 (job dcemp4torb1c738u539g)' % folder_name(wd))
    assert line + '; this job will carry that line' in screen, screen
    res = json.load(open(os.path.join(wd2, 'stage0', 'result.json')))
    assert line in res['runner']['deviations'] and res['verdict_label'].startswith('PASS (NOT as pre-registered)'), res
    assert line in open(os.path.join(wd2, 'stage0', 'result.txt')).read()
    # after a Stage 0 NO VERDICT (a refused result) the same
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        swap_job(svc, wd, 0, ShortOne)
        refused_with(lambda: R.fetch(0, wd), 'NO VERDICT for all 6')
    wd2 = device_wd()
    assert R.further_attempt_text(wd2, R.earlier_attempts(0, wd2)) == (
        'round 2 ended at Stage 0 under its pre-registration (Stage 0 NO VERDICT in %s); this is a further attempt: '
        'Stage 0 attempt 3, counting round 1\'s Stage 0 (job dcemp4torb1c738u539g)' % folder_name(wd))
    # after a PASS: not the first attempt, no further-attempt line
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job({}))
    wd2 = device_wd()
    assert R.earlier_attempts(0, wd2) == [folder_name(wd)] and R.further_attempt_text(wd2, [folder_name(wd)]) is None
    fresh_hw()


def test_attack1_a12_a13_a14_a15_texts():
    """A12 (fullrun/F2): after a final Stage 0 FAIL (or a refused Stage 0 result), the refusal of Stages 1 and 2 says that
    round 2 has ended, that nothing was sent, and what comes next.  A13 (fullrun/F3): in a rehearsal folder validate and
    status print no device command as the next step.  A14 (fullrun/F4): status prints Stage 2's verdict and label.  A15
    (locks/L5): no floating-point tail at the time limits; a second late reads with its seconds."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    j0 = R._job(R.load_session(wd), 0)['id']
    for k in (1, 2):
        with stubs(svc=svc, wd=wd):
            msg = refused_with(lambda: R.submit_stage(k, wd), 'REFUSED: ')
        assert msg == ('REFUSED: Stage 0 of round 2 read FAIL (1 of 6 candidates passed the check, job %s); round 2 ends '
                       'here and Stages 1 and 2 are not sent (R7, R10). Nothing was sent. Next: bash su3.sh look-again '
                       '--workdir %s (the look at the account\'s job list), then the folder\'s records are committed; '
                       'show this to Claude' % (j0, R.rel_path(wd))), msg
    # A13: the same folder as a rehearsal folder (outside hardware_run/): no device command as the next step
    reh = os.path.join(TMP_ROOT, 'reh_a13_%d' % _N[0])
    shutil.copytree(wd, reh)
    s = R.load_session(reh)
    s['local'] = True
    R.save_session(reh, s)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        R.validate(reh)
    assert 'Stage 0 did not pass: round 2 ends here; Stages 1 and 2 are not sent (R7). ' + R.REHEARSAL_NEXT in \
        out.getvalue() and 'Next: bash su3.sh' not in out.getvalue(), out.getvalue()
    assert refusal(main_('status', '--workdir', reh)) is None
    assert R.REHEARSAL_NEXT in LAST_OUT[0] and 'Next: bash su3.sh' not in LAST_OUT[0], LAST_OUT[0]
    assert R.round_ended_at_stage0(s, reh).endswith('Nothing was sent. ' + R.REHEARSAL_NEXT)
    # a PASS in a rehearsal folder: no submit-stage1 command either
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job({}))
    reh = os.path.join(TMP_ROOT, 'reh_a13_%d' % _N[0])
    shutil.copytree(wd, reh)
    s = R.load_session(reh)
    s['local'] = True
    R.save_session(reh, s)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        R.validate(reh)
    assert 'Stages 1 and 2 run on lines A and B and on no other line. ' + R.REHEARSAL_NEXT in out.getvalue(), \
        out.getvalue()
    # A12 after a refused Stage 0 result
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        assert refusal(lambda: R.submit_stage(0, wd)) is None
        jid = swap_job(svc, wd, 0, ShortOne)
        refused_with(lambda: R.fetch(0, wd), 'NO VERDICT for all 6')
        msg = refused_with(lambda: R.submit_stage(1, wd), 'REFUSED: Stage 0 of round 2 reads NO VERDICT (fetch refused '
                                                          'the result of job %s); round 2 ends here and Stages 1 and 2 '
                                                          'are not sent (R10). Nothing was sent. Next: ' % jid)
    # A14
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    for k in (0, 1, 2):
        flow_stage(wd, svc, k, lines_job({}))
    with stubs(svc=svc, wd=wd):
        assert refusal(main_('status', '--workdir', wd)) is None
    assert '  Stage 1 analysis: PASS (as pre-registered)' + R2 + ' (final)' in LAST_OUT[0] and \
        '  Stage 2 analysis: PASS (as pre-registered)' + R2 + ' (final)\n' in LAST_OUT[0], LAST_OUT[0]
    # A15
    e2 = R.estimate_seconds(96000)[1]
    assert e2 != 53.4 and R.time_left_problem(dict(read=True, remaining_s=53.4), 96000) is None
    msg = R.time_left_problem(dict(read=True, remaining_s=53.399999999), 96000)
    assert msg.endswith('(35.6 s x 1.5 = 53.4 s)') and '53.400000000000006' not in msg, msg
    msg = R.whole_round_problem(dict(read=True, remaining_s=368.099999999))
    assert msg.endswith('x1.5 = 368.1 s)') and '368.09999999999997' not in msg, msg
    fetched = '2026-12-14T10:00:00Z'
    s = dict(job_stage0=dict(fetched_utc=fetched))
    t = R._parse_utc(fetched)
    late = R.lateness(1, s, None, t + datetime.timedelta(days=7, seconds=1))
    assert late['late'] and late['text'].startswith('7 day(s) 0 h 0 min 1 s after the Stage 0 job was fetched'), late
    ok = R.lateness(1, s, None, t + datetime.timedelta(days=7))
    assert not ok['late'] and ok['text'].startswith('7 day(s) 0 h 0 min after'), ok
    later = R.lateness(1, s, None, t + datetime.timedelta(days=7, minutes=3, seconds=5))
    assert later['late'] and later['text'].startswith('7 day(s) 0 h 3 min after'), later
    fresh_hw()


def test_attack1_b2_record_of_the_looks():
    """B2 (walk/W1): every 'lines --backend' writes a new, never overwritten record hardware_run/looks/lines-<UTC>.json
    (also when the ranking refuses), the folder's session lists it with its sha256, check-prereg and status list every
    look; once the text is adopted the gate refuses while a look made before adoption is not committed, while a listed
    look is gone or changed, while hardware_run/looks/ holds a file the runner does not write, and while
    hardware_run/passrate_pairs.json was computed from another hardware_run/lines.json.  An offline 'lines --fake'
    writes no look."""
    import re as _re
    fresh_hw()
    svc = Svc()
    wd = device_wd(dict(instance=CRN))
    looks = os.path.join(PKG, 'hardware_run', 'looks')
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    try:
        open(os.path.join(PKG, pre), 'w').write(prereg_text('Status: DRAFT'))
        commit_all('draft (case)')
        with stubs(svc=svc, wd=wd):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
            assert 'this look is recorded in hardware_run/looks/lines-' in LAST_OUT[0], LAST_OUT[0]
            first = sorted(os.listdir(looks))
            assert len(first) == 1 and _re.fullmatch(r'lines-\d{8}T\d{6}Z\.json', first[0]), first
            b1 = open(os.path.join(looks, first[0]), 'rb').read()
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))     # a second look: a second file
        names = [p.name for p, _d, _x in R.read_looks()]               # in the order made
        assert len(names) == 2 and names[0] == first[0] and set(names) == set(os.listdir(looks)), names
        assert open(os.path.join(looks, first[0]), 'rb').read() == b1                    # never overwritten
        s = R.load_session(wd)
        assert [e['file'] for e in s['looks']] == ['hardware_run/looks/' + n for n in names], s['looks']
        for e in s['looks']:
            assert e['sha256'] == R.sha256_file(os.path.join(PKG, e['file']))
        doc = json.load(open(os.path.join(looks, names[1])))
        assert doc['look'] == 'lines' and doc['preregistration_status'] == 'DRAFT' and doc['backend'] == 'fake_marrakesh'
        assert doc['lines'] == s['lines'] and doc['calibration'] and doc['folder'] == 'hardware_run/' + os.path.basename(wd)
        assert CRN not in json.dumps(doc)
        # write_new never replaces a file: the same name twice gives a second name
        p1 = R.write_new(os.path.join(TMP_ROOT, 'wn'), 'lines-20261213T000000Z', 'a')
        p2 = R.write_new(os.path.join(TMP_ROOT, 'wn'), 'lines-20261213T000000Z', 'b')
        assert p1.name == 'lines-20261213T000000Z.json' and p2.name == 'lines-20261213T000000Z-2.json'
        assert p1.read_text() == 'a' and p2.read_text() == 'b'
        # check-prereg and status list every look
        refused_with(main_('check-prereg', '--workdir', wd), 'NOT READY')
        assert 'looks recorded in hardware_run/looks/ (2; the looks before adoption go into Section 11):' in LAST_OUT[0]
        for n in names:
            assert 'hardware_run/looks/%s  ' % n in LAST_OUT[0] and 'lines, text DRAFT: fake_marrakesh' in LAST_OUT[0]
        assert refusal(main_('status', '--workdir', wd)) is None
        assert all('hardware_run/looks/' + n in LAST_OUT[0] for n in names), LAST_OUT[0]
        # adopted with the looks left out of the commit: refused; committed: no look problem
        open(os.path.join(PKG, pre), 'w').write(prereg_text())
        git(PKG, 'add', pre)
        git(PKG, 'commit', '-q', '-m', 'adopted without the looks (case)')
        pr = gate(wd)
        for n in names:
            assert any('hardware_run/looks/%s, a look made before adoption, is not committed with the adopted text '
                       '(it is not committed): commit it with the pre-registration' % n in p for p in pr), pr
        commit_all('the looks committed (case)')
        assert not [p for p in gate(wd) if 'look' in p], gate(wd)
        # a look after adoption is recorded as such; check round 2, R7 (adapted: before, it needed no commit): the gate
        # names it until its record is committed, with the two git commands the command printed
        with stubs(svc=svc, wd=wd):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))
        after = sorted(set(os.listdir(looks)) - set(names))
        assert len(after) == 1 and json.load(open(os.path.join(looks, after[0])))['preregistration_status'] == 'ADOPTED'
        pr = [p for p in gate(wd) if 'look' in p]
        assert len(pr) == 1 and pr[0].startswith('hardware_run/looks/%s, a look made after adoption, is not committed '
                                                 '(it is not committed)' % after[0]), pr
        assert commit_looks_as_printed(LAST_OUT[0]) == ['hardware_run/looks/' + after[0]]
        assert not [p for p in gate(wd) if 'look' in p], gate(wd)
        # a committed look changed, removed, or a stranger file in looks/: refused
        p0 = os.path.join(looks, names[0])
        open(p0, 'ab').write(b' ')
        pr = gate(wd)
        assert any('was changed after it was written: the record of the looks is append-only' in p for p in pr), pr
        assert any('differs from its version in HEAD' in p for p in pr), pr
        open(p0, 'wb').write(b1)
        os.remove(p0)
        pr = gate(wd)
        assert any('the record of a look, hardware_run/looks/%s, is gone' % names[0] in p for p in pr), pr
        open(p0, 'wb').write(b1)
        assert not [p for p in gate(wd) if 'look' in p], gate(wd)
        open(os.path.join(looks, 'notes.txt'), 'w').write('x\n')
        assert any('hardware_run/looks/notes.txt: it is not a record the runner writes' in p for p in gate(wd))
        os.remove(os.path.join(looks, 'notes.txt'))
        # the table Section 11 quotes: computed from hardware_run/lines.json as it is, or refused once adopted
        lj, pj = os.path.join(PKG, 'hardware_run', 'lines.json'), os.path.join(PKG, 'hardware_run', 'passrate_pairs.json')
        open(lj, 'w').write('{"lines": "as committed"}\n')
        open(pj, 'w').write(json.dumps(dict(lines_file='hardware_run/lines.json',
                                            lines_file_sha256=R.sha256_file(lj))) + '\n')
        assert not [p for p in gate(wd) if 'passrate_pairs' in p], gate(wd)
        open(lj, 'w').write('{"lines": "a later look"}\n')
        pr = [p for p in gate(wd) if 'passrate_pairs' in p]
        assert len(pr) == 1 and 'was computed from a hardware_run/lines.json with sha256 %s' % json.load(open(pj))[
            'lines_file_sha256'] in pr[0] and 'the table no longer belongs to the calibration committed' in pr[0], pr
        os.remove(lj)
        assert any('and hardware_run/lines.json is missing' in p for p in gate(wd))
        open(os.path.join(PKG, pre), 'w').write(prereg_text('Status: DRAFT'))      # a draft: not the gate's business
        assert not [p for p in gate(wd) if 'passrate_pairs' in p]
        os.remove(pj)
        # an offline look writes nothing under hardware_run/
        before = sorted(os.listdir(looks))
        _ok(main_('lines', '--fake', 'FakeMarrakesh'))
        assert sorted(os.listdir(looks)) == before
        # the ranking refused: still a look (a backend whose ranking holds fewer than six lines within the limits)
        isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
        away = os.path.join(TMP_ROOT, 'isa_b2')
        shutil.move(isa, away)
        try:
            real = R.choose_lines
            R.choose_lines = lambda be, hand=None: R.refuse('REFUSED: the ranking on fake_marrakesh holds 5 (case)')
            with stubs(svc=svc, wd=wd):
                refused_with(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd), 'holds 5 (case)')
        finally:
            R.choose_lines = real
            shutil.move(away, isa)
        new = sorted(set(os.listdir(looks)) - set(before))
        assert len(new) == 1, new
        d = json.load(open(os.path.join(looks, new[0])))
        assert d['refused'] == 'REFUSED: the ranking on fake_marrakesh holds 5 (case)' and d['look'] == 'lines', d
    finally:
        git(PKG, 'reset', '-q', '--hard', head)
        fresh_hw()


def test_attack1_b6_b7_gate_evidence_and_places_to_fill():
    """B6 (verify/F5): the two checkers are pinned evidence; a file beside the stored files of rehearsal/checkstudy/ or
    rehearsal/faultpath/ stops the gate.  B7 (verify/F7): the token of a place to fill is found in any case and with
    backslash escapes, in the pre-registration and in SPEC.md, DECISIONS.md, README_RUN.md and README.md."""
    assert {'checks/export_independent.py', 'checks/predictions_independent.py'} <= set(R.EVIDENCE_FILES)
    assert R.STUDY_FOLDERS == ('rehearsal/checkstudy', 'rehearsal/faultpath')
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    try:
        for fo in R.STUDY_FOLDERS:
            os.makedirs(os.path.join(PKG, fo), exist_ok=True)
        open(os.path.join(PKG, 'rehearsal', 'checkstudy', 'study.json'), 'w').write('{}\n')
        assert R.study_extra_files() == []
        for rel in ('rehearsal/checkstudy/old_study.txt', 'rehearsal/faultpath/summary.bak'):
            open(os.path.join(PKG, rel), 'w').write('x\n')
            assert rel in R.study_extra_files()
            assert any(p.startswith('%s: a file beside a stored study that the study does not write' % rel)
                       for p in gate()), gate()
            os.remove(os.path.join(PKG, rel))
    finally:
        shutil.rmtree(os.path.join(PKG, 'rehearsal'), ignore_errors=True)
        git(PKG, 'reset', '-q', '--hard', head)
    assert gate() == [], gate()
    # B7
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    for extra in ('\nBackend: \\[\\[TO FILL BEFORE ADOPTION: the backend\\]\\]\n',
                  '\nBackend: [[to fill before adoption: the backend]]\n',
                  '\nBackend: [[TO\\ FILL BEFORE\n  ADOPTION: the backend]]\n',
                  '\nBackend: TO FILL BEFORE ADOPTION\n'):
        with edited(pre, prereg_text(extra=extra).encode(), commit=True):
            assert any('still holds the draft\'s words "[[TO FILL BEFORE ADOPTION"' in p for p in gate()), (extra, gate())
    for name in R.FILL_TOKEN_DOCS:
        for text in (b'A [[TO FILL BEFORE ADOPTION: x]] place\n', b'a \\[\\[to fill before adoption: x\\]\\]\n'):
            with edited(name, text, commit=True):
                assert any('%s still holds a place to be filled' % name in p for p in gate()), (name, gate())
                with edited(pre, prereg_text('Status: DRAFT').encode(), commit=True):
                    assert not any('still holds a place to be filled' in p for p in gate())      # a draft may
        with edited(name, b'filled\n', commit=True):
            assert not any('still holds a place to be filled' in p for p in gate())
    assert R.fill_token_left('x [[To Fill\n Before\\ Adoption: y]]') and not R.fill_token_left('to fill it before adoption')


# ------------------------------------------------------------------------------------------------
# Check round 2 (15 December 2026): group R of its judgement, each case from a checker's finding that got through on
# commit 92670f5 (the probes are named in the docstrings)
# ------------------------------------------------------------------------------------------------
def test_check2_r1_a_session_marked_local_is_judged_as_a_device_session():
    """R1 (a/A1-second-folder; the checker's case c5 of a1_paths.py): the session of the folder that holds a Stage 0 FAIL
    is marked as a rehearsal by hand (one field, local, set to true).  The runner never writes a rehearsal under
    hardware_run/, so (1) earlier_attempts and further_attempt_text judge that session by the rule of a device session,
    and (2) the gate (check-prereg and every device submission) names its folder and says what to do, with nothing
    sent.  The labels do not rest on the gate: with the gate's own check of this one problem set aside in memory (the
    only way this test can send anything in that state), the second folder's Stage 0, and Stages 1 and 2 after it, read
    NOT as pre-registered with 'not the first attempt' and the further-attempt line.  No command of the runner writes a
    rehearsal under hardware_run/ (rehearse, lines --fake and export-isa --fake refuse a folder there), and a session
    outside this package's hardware_run/ (round1_record/, rehearsal/) is not read."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    assert R.load_session(wd)['validation']['verdict'] == 'FAIL'
    wd2 = device_wd()
    name = folder_name(wd)
    assert R.earlier_attempts(0, wd2) == [name] and gate(wd2) == []
    s = R.load_session(wd)
    s['local'] = True                           # the one field edited by hand
    R.save_session(wd, s)
    # (1) still an earlier attempt, and the further-attempt line stands
    assert R.earlier_attempts(0, wd2) == [name], R.earlier_attempts(0, wd2)
    line = ('round 2 ended at Stage 0 under its pre-registration (Stage 0 FAIL in %s); this is a further attempt: Stage '
            '0 attempt 3, counting round 1\'s Stage 0 (job dcemp4torb1c738u539g)' % name)
    assert R.further_attempt_text(wd2, [name]) == line, R.further_attempt_text(wd2, [name])
    note = 'not the first attempt of Stage 0: 1 earlier under hardware_run/ (%s)' % name
    # (2) the gate names the folder and says what to do; nothing is sent
    problem = ('the session file of hardware_run/%s says that it is a rehearsal (local), and the runner never writes a '
               'rehearsal under hardware_run/: while it lies there it is counted as a device session (it may record an '
               'earlier attempt). Move the folder hardware_run/%s out of hardware_run/, or show this to Claude' % (
                   name, name))
    assert gate(wd2) == [problem], gate(wd2)
    n = len(svc.made)
    with stubs(svc=svc, wd=wd2, sampler=lines_sampler(lines_job({}))):
        msg = refusal(lambda: R.submit_stage(0, wd2))
        assert msg == ('REFUSED: the pre-registration gate does not allow a device submission: %s. Nothing was sent; '
                       'check-prereg lists the same problems' % problem), msg
        refused_with(main_('check-prereg', '--workdir', wd2), 'NOT READY: 1 problem(s) above would stop a device '
                                                              'submission')
        assert '  - ' + problem + '\n' in LAST_OUT[0], LAST_OUT[0]
    assert len(svc.made) == n and not R._pending(R.load_session(wd2), 0)
    # a session in hardware_run/ itself that says so is named in words
    hw = os.path.join(PKG, 'hardware_run')
    R.save_session(hw, dict(local=True))
    pr = [p for p in gate(wd2) if 'hardware_run/ itself' in p]
    assert pr == ['the session file of hardware_run/ itself says that it is a rehearsal (local), and the runner never '
                  'writes a rehearsal under hardware_run/: while it lies there it is counted as a device session (it may '
                  'record an earlier attempt). Show this to Claude before anything is moved (that session file lies in '
                  'hardware_run/ itself)'], gate(wd2)
    os.remove(os.path.join(hw, R.SESSION))
    # only this package's hardware_run/ is read: round1_record/ and the stored rehearsal folders are not under it
    for elsewhere in (('round1_record', 'hardware_run', 'x'), ('rehearsal', 'runner-x')):
        R.save_session(os.path.join(PKG, *elsewhere), dict(local=True, job_stage0=dict(id='r', sent_utc='2000-01-01T00:00:00Z')))
    try:
        assert gate(wd2) == [problem] and R.earlier_attempts(0, wd2) == [name]
    finally:
        shutil.rmtree(os.path.join(PKG, 'round1_record'))
        shutil.rmtree(os.path.join(PKG, 'rehearsal'))
    # the labels, with the gate's check of this one problem set aside in memory
    real = R.rehearsal_session_problems
    R.rehearsal_session_problems = lambda: []
    try:
        job = lines_job({})
        screen = flow_stage(wd2, svc, 0, job)
        assert '  NOTE      ' + note + '; this job will carry that deviation\n' in screen and \
            '  NOTE      ' + line + '; this job will carry that line\n' in screen, screen
        flow_stage(wd2, svc, 1, job)
        flow_stage(wd2, svc, 2, job)
        with stubs(svc=svc, wd=wd2):
            _ok(main_('look-again', '--workdir', wd2))
    finally:
        R.rehearsal_session_problems = real
    res = {k: json.load(open(os.path.join(wd2, 'stage%d' % k, 'result.json'))) for k in (0, 1, 2)}
    assert [d['kind'] for d in res[0]['runner']['deviation_records']] == ['not_first_attempt', 'further_attempt']
    assert res[0]['runner']['deviations'] == [note, line], res[0]['runner']['deviations']
    for k in (0, 1, 2):
        assert res[k]['verdict_label'] == 'PASS (NOT as pre-registered)' + R2, (k, res[k]['verdict_label'])
        text = ' | '.join(res[k]['runner']['deviations'])
        assert note in text and line in text, (k, res[k]['runner']['deviations'])
    assert json.load(open(os.path.join(wd, 'stage0', 'result.json')))['verdict'] == 'FAIL'
    # no command of the runner writes a rehearsal under hardware_run/
    reh = os.path.join(hw, 'reh')
    refused_with(main_('rehearse', '--fake', 'FakeMarrakesh', '--workdir', reh),
                 'REFUSED: a rehearsal may not write into hardware_run/')
    refused_with(main_('lines', '--fake', 'FakeMarrakesh', '--workdir', reh),
                 'REFUSED: lines --fake may not write under hardware_run/')
    refused_with(main_('export-isa', '--fake', 'FakeMarrakesh', '--out', os.path.join(reh, 'isa')),
                 'REFUSED: an offline export may not write under hardware_run/')
    assert not os.path.exists(reh)
    fresh_hw()


def test_check2_r2_export_again_while_no_stage0_job_was_sent():
    """R2 (a/A8-no-job-sent, docs/D-5; the probe a8_export.py): the rule is DESIGN_FINAL R15's.  export-isa --backend is
    not refused after a Stage 0 submission that created no job and carries no job id (one the service refused; a marker
    cleared with resolve-pending --none; a not-sent submission): the command goes on to the service.  It is refused,
    before the service is asked, while a folder under hardware_run/ holds a Stage 0 job that was or may have been sent:
    a job, a pending marker, any record of a Stage 0 submission that carries a job id (an ended job, a job recorded by
    hand, whichever list), a record of Stage 0 that holds a result, an orphan job of Stage 0, or a session file that
    cannot be read; and the refusal says what the folder holds."""
    def export(w):
        return main_('export-isa', '--backend', 'fake_marrakesh', '--workdir', w)
    reached = 'ERROR: AssertionError: a case reached the service'      # what the stand-in answers when it is asked
    tail = (', so the export of the pinned lines cannot be made again: once a Stage 0 job has been sent, or may have been '
            'sent, the pinned lines and their export never change (R15); a submission that created no job (one the '
            'service refused, one that was not sent, a marker cleared with resolve-pending --none) does not stop a new '
            'export. If isa/fake_marrakesh was moved or changed, restore it with git: git checkout -- isa/fake_marrakesh. '
            'Nothing was exported')
    # a submission that the service refused: no job, no id; the export goes on to the service, from that folder and
    # from a new one
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    s = R.load_session(wd)
    assert len(s['refused_stage0']) == 1 and not R._job(s, 0) and not R._pending(s, 0) and not svc.made
    assert R.stage0_sent_folders() == []
    wd2 = device_wd()
    for w in (wd, wd2):
        with stubs(svc=None, wd=w):
            assert refusal(export(w)) == reached
        with stubs(svc=svc, wd=w):                 # with the service answering: stopped only by the export in place
            refused_with(export(w), 'already holds an export; a pinned export is never rewritten')
    # a marker: refused while it stands; cleared with resolve-pending --none (the list showed no job), the export goes on
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    held = ('hardware_run/%s holds a pending Stage 0 submission that was never recorded as sent, so it may have reached '
            'the service (started %s UTC)' % (folder_name(wd), R._pending(R.load_session(wd), 0)['started_utc']))
    with stubs(svc=None, wd=wd):
        assert refusal(export(wd)) == 'REFUSED: ' + held + tail
    age_marker(wd, 0, seconds=180)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
    s = R.load_session(wd)
    assert len(s['cleared_pending_stage0']) == 1 and not R._pending(s, 0) and R.stage0_sent_folders() == []
    with stubs(svc=None, wd=wd):
        assert refusal(export(wd)) == reached
    # a job: refused before the service is asked, from every folder; and when it ended without results (its record
    # carries the job id)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
    jid = R._job(R.load_session(wd), 0)['id']
    wd2 = device_wd()
    for w in (wd, wd2):
        with stubs(svc=None, wd=w):
            msg = refusal(export(w))
        assert msg == 'REFUSED: hardware_run/%s holds a Stage 0 job (job %s)%s' % (folder_name(wd), jid, tail), msg
    with stubs(svc=svc, wd=wd):
        swap_job(svc, wd, 0, EndedJob)
        refused_with(lambda: R.fetch(0, wd), 'ended without results')
    held = 'hardware_run/%s holds a record of Stage 0 job %s (recorded as a job that ended without results)' % (
        folder_name(wd), jid)
    assert R.stage0_sent_folders() == [held], R.stage0_sent_folders()
    with stubs(svc=None, wd=wd2):
        assert refusal(export(wd2)) == 'REFUSED: ' + held + tail
    # the other records that stop it, each named in its own words
    base = dict(instance=CRN, backend='fake_marrakesh', lines=index_lines(), lines_chosen_by='ranking', local=False)
    now = R.utc()
    cases = ((dict(orphan_jobs=[dict(id='orphan-1', stage=0)], refused_stage0=[dict(kind='primary', started_utc=now, at=now)]),
              'job orphan-1, which the account\'s job list showed near a Stage 0 submission that was recorded as not sent'),
             (dict(wrongly_recorded_stage0=[dict(id='by-hand', moved_utc=now)]),
              'a record of Stage 0 job by-hand (recorded as a job recorded by hand and found not to be this '
              'submission\'s)'),
             (dict(not_sent_stage0=[dict(id='n1', at=now)]),
              'a record of Stage 0 job n1 (recorded as a submission that was not sent)'),
             (dict(cleared_pending_stage0=[dict(started_utc=now, cleared_utc=now, counts_sha256='0' * 64)]),
              'a record of a Stage 0 submission that holds a result (recorded as a pending submission cleared with '
              'resolve-pending --none; it holds counts_sha256)'),
             (dict(job_stage0=dict(id='j9'), ended_stage0=[dict(id='e1')]),
              'a Stage 0 job (job j9) and a record of Stage 0 job e1 (recorded as a job that ended without results)'))
    for extra, what in cases:
        fresh_hw()
        w = device_wd(dict(base, **extra))
        held = 'hardware_run/%s holds %s' % (folder_name(w), what)
        assert R.stage0_sent_folders() == [held], (R.stage0_sent_folders(), held)
        with stubs(svc=None, wd=w):
            assert refusal(export(w)) == 'REFUSED: ' + held + tail
    # what does not stop it: records of Stage 0 that created no job and hold no result, and records of other stages
    fresh_hw()
    w = device_wd(dict(base, refused_stage0=[dict(kind='primary', started_utc=now, at=now)],
                       cleared_pending_stage0=[dict(started_utc=now, cleared_utc=now)],
                       not_sent_stage0=[dict(kind='primary', at=now)], orphan_jobs=[dict(id='o1', stage=1)],
                       ended_stage1=[dict(id='e1')], job_stage1=dict(id='j1')))
    assert R.stage0_sent_folders() == []
    with stubs(svc=None, wd=w):
        assert refusal(export(w)) == reached
    # a session file that cannot be read may hold a Stage 0 job
    os.makedirs(os.path.join(PKG, 'hardware_run', 'unreadable'))
    open(os.path.join(PKG, 'hardware_run', 'unreadable', R.SESSION), 'w').write('{"job_stage0": ')
    held = 'hardware_run/unreadable holds a session file that cannot be read (it may record a Stage 0 job)'
    assert R.stage0_sent_folders() == [held]
    with stubs(svc=None, wd=w):
        assert refusal(export(w)) == 'REFUSED: ' + held + tail
    fresh_hw()


def test_check2_r3_analysis_refuses_while_the_export_cannot_be_read_back():
    """R3 (a/A4-export-at-analysis, a/messages-left-behind (d); the probe a4_export_at_analysis.py): one newline added by
    accident to the export index a job was sent from (this stage's index, or an earlier stage's), between the fetch and
    the analysis.  analyze-stage1 refuses as the Stage 0 analysis does: nothing is analysed, nothing is written, and the
    message gives the step that restores the export with git; status and look-again go on working; the lock of the next
    stage, for the same case, gives the same step.  With the file restored the analysis reads as pre-registered.  The
    same when the index is missing (Stage 2's analysis).  A record whose pubs really differ from the pinned list read
    back at its recorded hash keeps its R12 deviation and a result that stands, and a record that names no export is
    not refused (nothing could be restored for it)."""
    isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
    restore = ('Restore it with git (git checkout -- isa/fake_marrakesh; bash su3.sh check-prereg lists the files that '
               'differ from their committed versions), then run this command again')
    job = lines_job({})

    def tree(wd):
        return {os.path.join(k, f): open(os.path.join(wd, k, f), 'rb').read()
                for k in ('stage0', 'stage1', 'stage2') if os.path.isdir(os.path.join(wd, k))
                for f in sorted(os.listdir(os.path.join(wd, k)))}
    for which in (1, 0):
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        flow_stage(wd, svc, 0, job)
        with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
            _ok(lambda: R.submit_stage(1, wd))
            _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        idx = os.path.join(isa, 'index_stage%d.json' % which)
        orig = open(idx, 'rb').read()
        before = tree(wd)
        try:
            open(idx, 'wb').write(orig + b'\n')
            with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
                msg = refusal(main_('analyze-stage1', '--workdir', wd))
                assert msg == ('REFUSED: a Stage 1 analysis compares the pubs of %s with the export it was sent from '
                               '(R12), and the export index isa/fake_marrakesh/index_stage%d.json differs from the one the '
                               'job was sent from (it cannot be read as an export index: ValueError); nothing was analysed '
                               'and nothing was written. %s' % ('its job' if which == 1 else 'the Stage 0 job', which,
                                                                restore)), msg
                assert tree(wd) == before and 'analysis_stage1' not in R.load_session(wd)
                # status and look-again do not fail in that state, and nothing of Stage 1 is written
                _ok(main_('status', '--workdir', wd))
                _ok(main_('look-again', '--workdir', wd))
                assert tree(wd) == before and 'analysis_stage1' not in R.load_session(wd)
                # the lock of the next stage rests on the same thing, and gives the same step
                msg = refused_with(lambda: R.submit_stage(2, wd), 'REFUSED: Stage 2 is locked: the pubs of the Stage %d '
                                                                  'job cannot be compared with the export it was sent '
                                                                  'from: the export index isa/fake_marrakesh/'
                                                                  'index_stage%d.json differs from the one the job was '
                                                                  'sent from' % (which, which))
                assert '(R12). ' + restore in msg, msg
        finally:
            open(idx, 'wb').write(orig)
        with stubs(svc=svc, wd=wd):
            _ok(main_('analyze-stage1', '--workdir', wd))
        res = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
        assert res['verdict_label'] == 'PASS (as pre-registered)' + R2 and res['runner']['deviations'] == [], res['runner']
        a1 = R.load_session(wd)['analysis_stage1']
        assert a1['final'] is True and a1['label'] == res['verdict_label']
    # the index missing (here Stage 1's, at Stage 2's analysis): the same refusal, and the same way on
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        _ok(lambda: R.submit_stage(2, wd))
        _ok(main_('fetch', '--stage', '2', '--workdir', wd))
    idx = os.path.join(isa, 'index_stage1.json')
    away = os.path.join(TMP_ROOT, 'index_stage1.r3.json')
    before = tree(wd)
    shutil.move(idx, away)
    try:
        with stubs(svc=svc, wd=wd):
            msg = refusal(main_('analyze-stage2', '--workdir', wd))
        assert msg == ('REFUSED: a Stage 2 analysis compares the pubs of the Stage 1 job with the export it was sent from '
                       '(R12), and the export index isa/fake_marrakesh/index_stage1.json that the job was sent from is not '
                       'found; nothing was analysed and nothing was written. ' + restore), msg
        assert tree(wd) == before
    finally:
        shutil.move(away, idx)
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage2', '--workdir', wd))
    assert json.load(open(os.path.join(wd, 'stage2', 'result.json')))['verdict_label'] == 'PASS (as pre-registered)' + R2
    # a record whose pubs really differ from the pinned list (read back at its recorded hash): not refused; the R12
    # deviation and a result that stands, as before
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, job)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        _ok(lambda: R.submit_stage(1, wd))
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
    s = R.load_session(wd)
    s['job_stage1']['pubs'][5][2] = '0' * 64
    R.save_session(wd, s)
    assert R.export_readback_problem(s['job_stage1'], wd) is None
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage1', '--workdir', wd))
    res = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert res['verdict_label'] == 'PASS (NOT as pre-registered)' + R2 and res['runner']['final'] is True and any(
        d['kind'] == 'stage_lines' and 'whose sha256 is not the pinned one of the export it was sent from' in d['text']
        for d in res['runner']['deviation_records']), res['runner']
    # a record that names no export: nothing to restore, so no refusal on it (it keeps its R12 deviation)
    bare = dict(s['job_stage1'], export={})
    assert R.export_readback_problem(bare, wd) is None
    assert 'the job record names no pinned export' in R.pub_list_problem(1, bare, ['A', 'B'], wd)
    fresh_hw()


def test_check2_r4_look_again_writes_new_information_lines():
    """R4 (a/A9-information-lines; the probe a9_files.py): a job that a look finds after the end of its window is an
    information line; look-again now writes it into the stored result files of every analysed stage, with the label, the
    verdict and every number unchanged.  A look that finds nothing new writes nothing: not before, and not at a second
    look-again (whose own time is not one of the facts compared); status and second analyses change no file either.
    When the job is no longer in the list, the line goes with the next look."""
    import time as _time
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({})
    for k in (0, 1, 2):
        flow_stage(wd, svc, k, job)

    def files():
        return {k: (open(os.path.join(wd, 'stage%d' % k, 'result.json'), 'rb').read(),
                    open(os.path.join(wd, 'stage%d' % k, 'result.txt'), 'rb').read()) for k in (0, 1, 2)}

    def look_again():
        with stubs(svc=svc, wd=wd):
            _ok(main_('look-again', '--workdir', wd))
        return LAST_OUT[0]
    before = files()
    records = {key: R.load_session(wd)[key] for key in ('validation', 'analysis_stage1')}
    look_again()
    assert files() == before                           # a look that changes nothing writes nothing
    latest = R._parse_utc(R.latest_submission_utc(R.load_session(wd)))
    svc.made['later-job'] = StubJob('later-job', [], 0, 1, created=latest + datetime.timedelta(hours=1))
    out = look_again()
    led = R.load_session(wd)['ledger']
    assert [o['id'] for o in led['later']] == ['later-job'] and led['unrecorded'] == [], led
    line = ('the account\'s job list showed job later-job, created %s UTC, after the end of the whole-list look\'s window '
            'at the look of %s UTC (%s UTC, fifteen minutes after this folder\'s latest submission); it is listed as '
            'information' % (R._utc_text(svc.made['later-job'].created), led['at'], led['until']))
    after = files()
    for k in (0, 1, 2):
        res, old = json.loads(after[k][0]), json.loads(before[k][0])
        assert old['runner']['information'] == [] and res['runner']['information'] == [line], (k, res['runner'])
        txt = after[k][1].decode()
        assert 'information (not deviations):\n  - ' + line + '\n' in txt, txt[:1500]
        # the label, the verdict, the deviations and every number stay
        assert res['verdict_label'] == old['verdict_label'] == 'PASS (as pre-registered)' + R2 and \
            res['runner']['deviation_records'] == old['runner']['deviation_records'] == [] and \
            _numbers(res) == _numbers(old), k
        assert ('Stage %d: the information lines listed with the result (not deviations) follow the present records and '
                'the latest look at the account\'s job list; the label, the verdict and every number are unchanged; '
                'written again: stage%d/result.json, stage%d/result.txt.' % (k, k, k)) in out, out
    assert {key: R.load_session(wd)[key] for key in records} == records
    # a second look-again, at another second: the time of the look moves, the facts do not, and no file changes
    _time.sleep(1.2)
    out = look_again()
    assert R.load_session(wd)['ledger']['at'] != led['at'] and 'written again' not in out, out
    assert files() == after
    # status and second analyses change no file either
    for argv in (('status',), ('validate',), ('analyze-stage0',), ('analyze-stage1',), ('analyze-stage2',)):
        with stubs(svc=svc, wd=wd):
            _ok(main_(*argv, '--workdir', wd))
        assert files() == after, argv
    # the job no longer in the account's list: the line goes with the next look
    del svc.made['later-job']
    look_again()
    for k in (0, 1, 2):
        res = json.load(open(os.path.join(wd, 'stage%d' % k, 'result.json')))
        assert res['runner']['information'] == [] and res['verdict_label'] == 'PASS (as pre-registered)' + R2, k
        assert 'information (not deviations)' not in open(os.path.join(wd, 'stage%d' % k, 'result.txt')).read()
    fresh_hw()


def test_check2_r5_messages_that_follow_the_records():
    """R5 (a/messages-left-behind, a/A14-stage0-line; the probes loose_ends.py and a3_walk.py).  (a) status does not print
    'nothing sent' or 'ended without results' for a stage whose record, in whichever list, holds a result: it names it in
    the deviation's own words.  (b) while wrongly_recorded_stage<k> holds a stored result, the help of submit-stage<k>
    and of fetch does not name resolve-pending --none (refused then); it says that the stage is closed in this folder
    unless another job near the marker is the submission's.  (c) usage --stage K records the usage and the service's
    timestamps of a job whose result fetch refused, says that the result was refused (NO VERDICT) and does not send the
    owner to fetch; nothing else of the record changes and no lock opens.  (e) the status line of a Stage 0 analysis
    that is not validated says so.  ((d), the lock message, is in test_check2_r3_*.)"""
    # (a)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
    jid = _move_record(wd, 0, 'ended_stage%d')
    names = dict(R.FREED_KEYS)
    for key in ('ended_stage%d', 'refused_stage%d', 'cleared_pending_stage%d', 'not_sent_stage%d'):
        s = R.load_session(wd)
        rec = [s.pop(k2 % 0) for k2 in names if s.get(k2 % 0)][0][0]
        s[key % 0] = [rec]
        R.save_session(wd, s)
        with stubs(svc=svc, wd=wd):
            _ok(main_('status', '--workdir', wd))
        out = LAST_OUT[0]
        dev = ('a job that returned a result is recorded in this folder\'s session file as %s: Stage 0 job %s (its record '
               'holds counts_sha256, counts_file, raw_result_sha256, raw_result_file, fetched_utc); a job that returned a '
               'result counts, and its stage is not sent again in this folder' % (names[key], jid))
        assert ('  Stage 0: no Stage 0 job is recorded here, but a record of this folder holds a result of a Stage 0 job '
                '(named below), so Stage 0 is not sent again in this folder\n    ' + dev + '\n') in out, (key, out)
        assert '  Stage 0: nothing sent' not in out and 'ended without results: job' not in out and \
            'pending submission of' not in out and '    refused (' not in out and '    not sent (' not in out, (key, out)
        assert dev in [d['text'] for d in R.job_list_records(0, R.load_session(wd), wd)]     # the deviation's own words
        assert '  Stage 1: nothing sent\n' in out
    # (b)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    rel = R.rel_path(wd)
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    age_marker(wd, 0, seconds=180)
    p = R._pending(R.load_session(wd), 0)
    svc.made['the-real-job'] = StubJob('the-real-job', [tuple(x) for x in p['pubs']][:-1], 0, 1000,
                                       created=R._parse_utc(p['started_utc']) + datetime.timedelta(seconds=3))
    with stubs(svc=svc, wd=wd):
        # before any job was wrongly recorded, both forms of resolve-pending are named, as they were
        for fn in (lambda: R.submit_stage(0, wd), main_('fetch', '--stage', '0', '--workdir', wd)):
            assert 'bash su3.sh resolve-pending --stage 0 --none --workdir %s' % rel in refusal(fn)
        _ok(main_('resolve-pending', '--stage', '0', '--id', 'the-real-job', '--workdir', wd))
        refused_with(main_('fetch', '--stage', '0', '--workdir', wd), 'is not this submission\'s job')
        closed = ('job the-real-job, recorded by hand for this submission, was found by fetch not to be its job and '
                  'returned a result, which is stored, so the marker stays and Stage 0 is closed in this folder unless '
                  'another job on fake_marrakesh in your account\'s job list, created near %s UTC, is this submission\'s. '
                  'If there is one, run: bash su3.sh resolve-pending --stage 0 --id <its id> --workdir %s, then bash '
                  'su3.sh fetch --stage 0 --workdir %s. If there is none, show this message to Claude' % (
                      p['started_utc'], rel, rel))
        msg = refusal(lambda: R.submit_stage(0, wd))
        assert msg == ('REFUSED: a Stage 0 submission started at %s UTC was never recorded as sent, so it may have reached '
                       'the service. Nothing was sent now. Next: %s' % (p['started_utc'], closed)), msg
        msg = refusal(main_('fetch', '--stage', '0', '--workdir', wd))
        assert msg == ('REFUSED: the Stage 0 submission is pending (never recorded as sent), so there is nothing to fetch: '
                       + closed), msg
        assert '--none' not in closed
        # (that command is indeed refused in this state: attack round 1, A2)
        refused_with(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd), 'returned a result, which is '
                                                                                          'stored')
        _ok(main_('status', '--workdir', wd))
    out = LAST_OUT[0]
    w = R.load_session(wd)['wrongly_recorded_stage0'][0]
    assert ('  Stage 0: PENDING since %s (never recorded as sent)\n    recorded by hand and found not to be this '
            'submission\'s job: job the-real-job (moved %s)\n      a job that returned a result is recorded in this '
            'folder\'s session file as a job recorded by hand and found not to be this submission\'s: Stage 0 job '
            'the-real-job (its record holds raw_result_sha256, raw_result_file); a job that returned a result counts, and '
            'its stage is not sent again in this folder\n' % (p['started_utc'], w['moved_utc'])) in out, out
    # (c) Stage 1
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    job = lines_job({})
    flow_stage(wd, svc, 0, job)
    usage = main_('usage', '--stage', '1', '--workdir', wd)
    with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
        _ok(lambda: R.submit_stage(1, wd))
        # a job that is simply not fetched yet: as before
        refused_with(usage, 'REFUSED: the Stage 1 job is not fetched yet: run bash su3.sh fetch --stage 1 --workdir %s '
                            'first' % R.rel_path(wd))
        jid = swap_job(svc, wd, 1, ShortStage)
        refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'returned 1999 shots, the job sent 2000')
    rec = R._job(R.load_session(wd), 1)
    assert rec['counts_refused'] and not rec.get('counts_sha256') and 'usage' not in rec and 'metrics' not in rec
    stored = {f: open(os.path.join(wd, 'stage1', f), 'rb').read() for f in ('result.json', 'result.txt')}
    with stubs(svc=svc, wd=wd):
        _ok(usage)
    out = LAST_OUT[0]
    assert ('Stage 1 job %s: usage 7.5 s (it read None before); metrics recorded again in the session file and in '
            'stage1/job_record.json. The result of this job was refused at the fetch, so Stage 1 reads NO VERDICT and '
            'there is nothing more to fetch; only the usage and the metrics (the service\'s timestamps) were recorded\n'
            % jid) in out and 'su3.sh fetch' not in out, out
    new = R._job(R.load_session(wd), 1)
    assert new['usage'] == 7.5 and new['metrics']['timestamps'] == {'running': '2026-12-02T10:00:00Z'} and \
        R.UTC_RE.fullmatch(new['usage_read_utc']), new.get('metrics')
    assert {k: v for k, v in new.items() if k not in ('usage', 'metrics', 'usage_read_utc')} == rec
    filed = json.load(open(os.path.join(wd, 'stage1', 'job_record.json')))
    assert filed['usage'] == 7.5 and filed['metrics']['timestamps'] == new['metrics']['timestamps'] and \
        filed['counts_refused'] == rec['counts_refused'] and filed['usage_read_utc'] == new['usage_read_utc']
    assert {f: open(os.path.join(wd, 'stage1', f), 'rb').read() for f in stored} == stored
    with stubs(svc=svc, wd=wd):
        # nothing opens: the stage stays refused, and a Stage 1 NO VERDICT opens nothing
        refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'was refused at the fetch of')
        refused_with(lambda: R.submit_stage(2, wd), 'Stage 2 is locked: fetch refused the result of the Stage 1 job')
        _ok(main_('status', '--workdir', wd))
    assert '    usage reported: 7.5 (read again %s)' % new['usage_read_utc'] in LAST_OUT[0], LAST_OUT[0]
    # (c) Stage 0: the same, and round 2 has still ended
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd):
        _ok(lambda: R.submit_stage(0, wd))
        jid = swap_job(svc, wd, 0, ShortOne)
        refused_with(lambda: R.fetch(0, wd), 'NO VERDICT for all 6')
        _ok(main_('usage', '--stage', '0', '--workdir', wd))
        assert 'Stage 0 job %s: usage 7.5 s (it read None before)' % jid in LAST_OUT[0] and \
            'so Stage 0 reads NO VERDICT and there is nothing more to fetch' in LAST_OUT[0], LAST_OUT[0]
        refused_with(lambda: R.submit_stage(1, wd), 'REFUSED: Stage 0 of round 2 reads NO VERDICT')
        refused_with(lambda: R.submit_stage(0, wd), 'already records a Stage 0 job')
    assert R._job(R.load_session(wd), 0)['usage'] == 7.5
    # (e)
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    submit_fetch(wd, svc, 0)
    with stubs(svc=svc, wd=wd):
        _ok(main_('analyze-stage0', '--workdir', wd))
        _ok(main_('status', '--workdir', wd))
        assert ('  Stage 0 analysis: PASS (as pre-registered)' + R2 + ' (final); not validated: run bash su3.sh validate '
                '--workdir %s\n' % R.rel_path(wd)) in LAST_OUT[0], LAST_OUT[0]
        refused_with(lambda: R.submit_stage(1, wd), 'Stage 1 is locked until Stage 0 is validated with a PASS')
        _ok(main_('validate', '--workdir', wd))
        _ok(main_('status', '--workdir', wd))
        assert 'not validated' not in LAST_OUT[0] and '  validation: PASS (as pre-registered)' + R2 + ' (final)' in \
            LAST_OUT[0], LAST_OUT[0]
    fresh_hw()


def test_check2_r6_a_result_counts_in_every_list_of_the_session():
    """R6 (docs/D-4; the probe p04_result_record_in_other_lists.py): a Stage 0 job that returned a result, its record
    moved by hand, with every field it holds, into the list of cleared or of not-sent submissions, and its result files
    moved out of stage0/.  submit-stage0 is refused and nothing is sent ("whichever list of the session file its record
    lies in" is then true); the record is a deviation of the folder's results, named with the plain name of its list,
    and not one of the information lines; another folder counts it as an earlier attempt.  The honest records of those
    lists hold no result: a marker cleared with resolve-pending --none still frees its stage."""
    assert {k for k, _w in R.FREED_KEYS} == set(R._TIMED_KEYS) - {'job_stage%d', 'job_stage%d_pending'}
    for key, plain in (('cleared_pending_stage%d', 'a pending submission cleared with resolve-pending --none'),
                       ('not_sent_stage%d', 'a submission that was not sent')):
        assert dict(R.FREED_KEYS)[key] == plain
        fresh_hw()
        svc = Svc()
        wd = device_wd()
        flow_stage(wd, svc, 0, lines_job(FIVE_FAIL))
        jid = _move_record(wd, 0, key)
        d = os.path.join(wd, 'stage0')
        os.makedirs(os.path.join(d, 'old'))
        for f in sorted(os.listdir(d)):
            if f.endswith('.json') and f.startswith(('raw_result', 'counts', 'result')):
                shutil.move(os.path.join(d, f), os.path.join(d, 'old', f))
        assert R.stage_result_files(0, wd) == []
        n = len(svc.made)
        with stubs(svc=svc, wd=wd, sampler=lines_sampler(lines_job({}))):
            msg = refused_with(lambda: R.submit_stage(0, wd), 'REFUSED: Stage 0 is not sent again in this folder: the '
                                                             'session file records Stage 0 job %s, recorded as %s, holds '
                                                             'counts_sha256, counts_file, raw_result_sha256, '
                                                             'raw_result_file, fetched_utc. A job that returned a result '
                                                             'counts (R10)' % (jid, plain))
            assert 'whatever list of the session file its record lies in' in msg, msg
            assert len(svc.made) == n and not R._pending(R.load_session(wd), 0) and not R._job(R.load_session(wd), 0)
            _ok(main_('look-again', '--workdir', wd))
        s = R.load_session(wd)
        v = s['validation']
        dev = [x['text'] for x in v['deviation_records'] if x['kind'] == R.RETURNED_RESULT_KIND]
        assert dev == ['a job that returned a result is recorded in this folder\'s session file as %s: Stage 0 job %s (its '
                       'record holds counts_sha256, counts_file, raw_result_sha256, raw_result_file, fetched_utc); a job '
                       'that returned a result counts, and its stage is not sent again in this folder' % (plain, jid)], dev
        assert v['label'] == 'FAIL (NOT as pre-registered)' + R2, v['label']
        info = R.information(0, s[key % 0][0], s, wd)
        assert not any('resolve-pending --none' in i or 'was not sent' in i for i in info), info
        assert R.earlier_attempts(0, device_wd()) == [folder_name(wd)]
    # an honest cleared marker holds no result and frees its stage, as before
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=LostSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'NOT RECORDED')
    age_marker(wd, 0, seconds=180)
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '0', '--none', '--workdir', wd))
    s = R.load_session(wd)
    assert len(s['cleared_pending_stage0']) == 1 and R.returned_result_records(s) == [] and \
        R.returned_result_problems(0, s, wd) == []
    flow_stage(wd, svc, 0, lines_job({}))
    res = json.load(open(os.path.join(wd, 'stage0', 'result.json')))
    assert res['verdict_label'] == 'PASS (as pre-registered)' + R2 and len(res['runner']['information']) == 1 and \
        'was cleared at' in res['runner']['information'][0], res['runner']
    # and so does a refused submission
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    with stubs(svc=svc, wd=wd, sampler=RefusedSampler):
        refused_with(lambda: R.submit_stage(0, wd), 'REFUSED by the service')
    s = R.load_session(wd)
    assert len(s['refused_stage0']) == 1 and R.returned_result_records(s) == []
    fresh_hw()


def _draft_then(fn):
    """Put a draft of the pre-registration in place and commit it, call fn(), and take every commit of the case back
    afterwards (the package is adopted and committed again, as every other case expects)."""
    pre = 'preregistration/PREREGISTRATION_su3_round2.md'
    fresh_hw()
    head = git(PKG, 'rev-parse', 'HEAD').stdout.strip()
    try:
        open(os.path.join(PKG, pre), 'w').write(prereg_text('Status: DRAFT'))
        commit_all('draft (case)')
        fn(pre)
    finally:
        git(PKG, 'reset', '-q', '--hard', head)
        fresh_hw()


def test_check2_r7_every_look_is_committed_once_the_text_is_adopted():
    """R7 (b/B2-1; the walk after_adoption_deleted of walk_b2.py).  The draft's flow is as it was: looks made under the
    draft are committed with the adopted text (git add -A), and the gate is clear.  A look made after adoption: the
    command says at once that its record is to be committed before a submission and prints the two git commands; not
    committed, the gate refuses Stage 0 and names the commit; committed with those two commands, Stage 0 is sent.  The
    refusal can only come before Stage 0 in that folder: once Stage 0 is sent from it, lines is refused there.  After
    Stage 0 the committed record is deleted: the gate refuses Stage 1 and advises git checkout, which restores it, and
    Stage 1 is sent.  A record changed after it was committed is restored the same way.  What is left, and pinned here
    as it is: a look made from ANOTHER folder after adoption whose record is lost before it was committed cannot be
    restored (the message says so and does not advise git checkout), and while that folder's session lists it the
    gate refuses every folder; moving that other folder out of hardware_run/ lifts it."""
    def case(pre):
        svc = Svc()
        wd = device_wd(dict(instance=CRN))
        looks = os.path.join(PKG, 'hardware_run', 'looks')
        lines_cmd = main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd)
        with stubs(svc=svc, wd=wd):
            _ok(lines_cmd)
        assert 'this look is recorded in hardware_run/looks/lines-' in LAST_OUT[0] and 'git add' not in LAST_OUT[0] and \
            'git commit' not in LAST_OUT[0], LAST_OUT[0]           # under a draft there is nothing to commit by itself
        first = sorted(os.listdir(looks))
        open(os.path.join(PKG, pre), 'w').write(prereg_text())
        commit_all('adopted, with the looks made under the draft (case)')
        assert gate(wd) == [], gate(wd)
        # a look after adoption
        with stubs(svc=svc, wd=wd):
            _ok(lines_cmd)
        out = LAST_OUT[0]
        new = sorted(set(os.listdir(looks)) - set(first))
        assert len(new) == 1, new
        name = 'hardware_run/looks/' + new[0]
        add = 'git add -- ' + name
        commit = 'git commit -m "Round 2: the record of a look made after adoption" -- ' + name
        assert ('this look is recorded in %s (a new file; the record of the looks is never overwritten)\nthe '
                'pre-registration is adopted, so this record is to be committed before a submission (the gate refuses a '
                'submission while a record of a look is not committed). In the package folder, run:\n  %s\n  %s\n' % (
                    name, add, commit)) in out, out
        problem = ('%s, a look made after adoption, is not committed (it is not committed): every record of a look is '
                   'committed before a submission. In the package folder, run: %s and then: %s' % (name, add, commit))
        assert gate(wd) == [problem], gate(wd)
        with stubs(svc=svc, wd=wd):
            msg = refusal(lambda: R.submit_stage(0, wd))
        assert msg == ('REFUSED: the pre-registration gate does not allow a device submission: %s. Nothing was sent; '
                       'check-prereg lists the same problems' % problem), msg
        assert not svc.made and not R._pending(R.load_session(wd), 0)
        # committed with the two commands as printed: the gate is clear and Stage 0 is sent
        assert commit_looks_as_printed(out) == [name]
        assert git_typed('git status --short -- hardware_run/looks') == '' and gate(wd) == [], gate(wd)
        job = lines_job({})
        flow_stage(wd, svc, 0, job)
        assert R.load_session(wd)['validation']['label'] == 'PASS (as pre-registered)' + R2
        # once Stage 0 is sent from the folder, lines is refused there: no new look, so no new record to commit
        n_looks = sorted(os.listdir(looks))
        with stubs(svc=svc, wd=wd):
            refused_with(lines_cmd, 'so its lines and backend cannot change')
        assert sorted(os.listdir(looks)) == n_looks
        # after Stage 0, the committed record deleted by accident: refused, git checkout restores it, Stage 1 is sent
        os.remove(os.path.join(PKG, name))
        gone = ('the record of a look, %s, is gone: the record of the looks is append-only (restore it with git checkout '
                '-- %s, or show this to Claude)' % (name, name))
        with stubs(svc=svc, wd=wd, sampler=lines_sampler(job)):
            msg = refusal(lambda: R.submit_stage(1, wd))
            assert msg == ('REFUSED: the pre-registration gate does not allow a device submission: %s. Nothing was sent; '
                           'check-prereg lists the same problems' % gone), msg
            assert not R._job(R.load_session(wd), 1) and not R._pending(R.load_session(wd), 1)
            git_typed('git checkout -- ' + name)
            assert gate(wd) == [], gate(wd)
            # committed and then changed: named, with the same way back (never "commit it")
            open(os.path.join(PKG, name), 'ab').write(b' ')
            pr = gate(wd)
            assert pr == ['the record of a look, %s, was changed after it was written: the record of the looks is '
                          'append-only (show this to Claude)' % name,
                          '%s, a look made after adoption, is not as it was committed (it differs from its version in '
                          'HEAD): restore it with git checkout -- %s, or show this to Claude' % (name, name)], pr
            git_typed('git checkout -- ' + name)
            _ok(lambda: R.submit_stage(1, wd))
        assert R._job(R.load_session(wd), 1)
        # what is left: a look from another folder after adoption, its record lost before it was committed
        other = device_wd(dict(instance=CRN))
        with stubs(svc=svc, wd=other):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', other))
        lost = R.load_session(other)['looks'][-1]['file']
        os.remove(os.path.join(PKG, lost))
        said = ('is gone: the record of the looks is append-only, and this record was lost before it was committed, so git '
                'cannot restore it. Show this to Claude')
        assert gate(other) == ['the record of a look, %s, %s' % (lost, said)], gate(other)
        assert gate(wd) == ['the record of a look, %s (listed by the session file of hardware_run/%s), %s' % (
            lost, folder_name(other), said)], gate(wd)
        assert 'git checkout' not in gate(wd)[0]
        shutil.move(other, os.path.join(TMP_ROOT, 'r7_moved_out_%d' % _N[0]))
        assert gate(wd) == [], gate(wd)
    _draft_then(case)


def test_check2_r8_the_gate_reads_the_looks_that_every_session_lists():
    """R8 (b/B2-2 (a); the walks other_folder and other_folder_edit of walk_b2.py): a look made before adoption from
    another work folder is listed only in that folder's session.  Its record deleted (or changed) before the adoption
    commit, the gate of the folder the stages are sent from names it and Stage 0 is not sent.  A session file that
    cannot be read lists nothing here (it keeps its handling elsewhere), and a record that a copy of a folder lists as
    well is named once."""
    def case(pre):
        svc = Svc()
        main, x = device_wd(dict(instance=CRN)), device_wd(dict(instance=CRN))
        with stubs(svc=svc, wd=main):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', main))
        with stubs(svc=svc, wd=x):
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', x))
            _ok(main_('lines', '--backend', 'fake_marrakesh', '--workdir', x))
        own = [e['file'] for e in R.load_session(main)['looks']]
        gone, changed = [e['file'] for e in R.load_session(x)['looks']]
        assert len(own) == 1 and gone not in own and changed not in own
        os.remove(os.path.join(PKG, gone))
        open(os.path.join(PKG, changed), 'ab').write(b' ')
        open(os.path.join(PKG, pre), 'w').write(prereg_text())
        commit_all('adopted (case): one look of the other folder deleted, one changed, before this commit')
        by = ' (listed by the session file of hardware_run/%s)' % folder_name(x)
        want = ['the record of a look, %s%s, is gone: the record of the looks is append-only, and this record was lost '
                'before it was committed, so git cannot restore it. Show this to Claude' % (gone, by),
                'the record of a look, %s%s, was changed after it was written: the record of the looks is append-only '
                '(show this to Claude)' % (changed, by)]
        assert gate(main) == want, gate(main)
        with stubs(svc=svc, wd=main):
            msg = refused_with(lambda: R.submit_stage(0, main), 'REFUSED: the pre-registration gate does not allow a '
                                                                'device submission: ' + want[0])
            refused_with(main_('check-prereg', '--workdir', main), 'NOT READY: 2 problem(s)')
        assert not svc.made and not R._pending(R.load_session(main), 0)
        # the other folder's own gate names them without 'listed by'
        assert gate(x) == [w.replace(by, '') for w in want], gate(x)
        # a session that cannot be read lists nothing here; a copy of the folder lists the same records: named once
        hw = os.path.join(PKG, 'hardware_run')
        os.makedirs(os.path.join(hw, 'unreadable'))
        open(os.path.join(hw, 'unreadable', R.SESSION), 'w').write('{"looks": [')
        shutil.copytree(x, x + '-copy')
        assert gate(main) == want, gate(main)
        # with the other folder (and its copy) moved out of hardware_run/, this gate no longer hears of those looks
        for f in (x, x + '-copy'):
            shutil.move(f, os.path.join(TMP_ROOT, 'r8_%s' % os.path.basename(f)))
        assert gate(main) == [], gate(main)
    _draft_then(case)


def test_check2_r9_the_look_is_recorded_before_anything_of_it_is_shown():
    """R9 (b/B2-3, docs/D-3; the walk interrupted_look of walk_b2.py and the probe p06_look_interrupted.py): in
    lines --backend nothing of the ranking and nothing of the day's calibration reaches the screen before the record of
    the look is written and listed in the session file.  The screen: the plan, the time left, the record line, then the
    ranking and the calibration.  A command broken off while the ranking is being printed, and one whose output is cut
    off there, leave the record; one broken off before the record (while the calibration is read) has shown nothing of
    the ranking; a ranking that refuses is recorded before its refusal is printed; with an export in place the sentence
    about the pinned lines comes after the record line."""
    import su3devicecheck as DC
    fresh_hw()
    svc = Svc()
    isa = os.path.join(PKG, 'isa', 'fake_marrakesh')
    away = os.path.join(TMP_ROOT, 'isa_r9')
    looks = os.path.join(PKG, 'hardware_run', 'looks')
    shown = (' paths, ', 'rule: ', '  rank ', 'candidate lines of the ranking', 'recorded (ranking)',
             'calibration snapshot', 'predicted repeat agreement', '  layout ')

    def lines_in(wd):
        with stubs(svc=svc, wd=wd):
            return refusal(main_('lines', '--backend', 'fake_marrakesh', '--workdir', wd))

    def recorded(wd, before):
        new = sorted(set(os.listdir(looks)) - set(before))
        listed = R.load_session(wd).get('looks') or []
        assert len(new) == 1 and [e['file'] for e in listed] == ['hardware_run/looks/' + new[0]] and \
            listed[0]['sha256'] == R.sha256_file(os.path.join(looks, new[0])), (new, listed)
        return json.load(open(os.path.join(looks, new[0])))
    shutil.move(isa, away)                      # no export in place: the command ranks
    try:
        # the order on the screen
        wd = device_wd(dict(instance=CRN))
        assert lines_in(wd) is None
        out = LAST_OUT[0]
        rec = out.index('this look is recorded in hardware_run/looks/lines-')
        assert out[:rec].count('\n') == 2 and out.startswith('plan open (pricing free); instance: the pinned one (not '
                                                                'shown)\ntime left: '), out[:rec]
        for text in shown:
            assert text in out and out.index(text) > rec, (text, out)
        assert out.index(' paths, ') < out.index('recorded (ranking)') < out.index('calibration snapshot of the eighteen') \
            < out.index('predicted repeat agreement') < out.index('lines saved in the session file'), out
        doc = recorded(wd, [])
        assert doc['lines'] == R.load_session(wd)['lines'] and doc['calibration'] and doc['chosen_by'] == 'ranking'
        # broken off (Ctrl-C) while the ranking is being printed: the record is there, and it is listed
        wd2 = device_wd(dict(instance=CRN))
        before = os.listdir(looks)
        real_rank = R.print_ranking

        def broken_off(summary, lines, chosen):
            R.say('%s: %d paths, %d put last' % (summary['backend'], summary['n_paths'], summary['n_excluded']))
            raise KeyboardInterrupt
        R.print_ranking = broken_off
        try:
            assert lines_in(wd2) == 'interrupted'
        finally:
            R.print_ranking = real_rank
        assert ' paths, ' in LAST_OUT[0] and LAST_OUT[0].index(' paths, ') > LAST_OUT[0].index('this look is recorded in')
        doc = recorded(wd2, before)
        assert doc['look'] == 'lines' and R.candidate_lines_problem(doc['lines']) is None and doc['calibration'] and \
            doc['folder'] == R.rel_path(wd2), doc
        assert not R.load_session(wd2).get('lines') and not os.path.exists(os.path.join(wd2, 'lines.json'))
        # the output cut off (a closed pipe) at the second line of the ranking: the same
        wd3 = device_wd(dict(instance=CRN))
        before = os.listdir(looks)
        real_say, n = R.say, [0]

        def say(*parts):
            if any(' paths, ' in str(x) for x in parts):
                n[0] = 1
            elif n[0]:
                raise BrokenPipeError(32, 'Broken pipe')
            return real_say(*parts)
        R.say = say
        try:
            assert lines_in(wd3) == 'ERROR: BrokenPipeError: [Errno 32] Broken pipe'
        finally:
            R.say = real_say
        assert recorded(wd3, before)['calibration']
        # broken off before the record, while the day's calibration is read: nothing of the ranking was shown, and
        # there is no record
        wd4 = device_wd(dict(instance=CRN))
        before = sorted(os.listdir(looks))
        real_snap = DC.snapshot_from_backend

        def interrupted(*a, **k):
            raise KeyboardInterrupt
        DC.snapshot_from_backend = interrupted
        try:
            assert lines_in(wd4) == 'interrupted'
        finally:
            DC.snapshot_from_backend = real_snap
        assert LAST_OUT[0].startswith('plan open (pricing free)') and not [t for t in shown if t in LAST_OUT[0]] and \
            'this look is recorded' not in LAST_OUT[0], LAST_OUT[0]
        assert sorted(os.listdir(looks)) == before and not R.load_session(wd4).get('looks')
        # a ranking that refuses: recorded (with the refusal) before the refusal reaches the screen
        wd5 = device_wd(dict(instance=CRN))
        before = os.listdir(looks)
        real_choose = R.choose_lines
        R.choose_lines = lambda be, hand=None: R.refuse('REFUSED: the ranking on fake_marrakesh holds 5 (case)')
        try:
            assert lines_in(wd5) == 'REFUSED: the ranking on fake_marrakesh holds 5 (case)'
        finally:
            R.choose_lines = real_choose
        assert recorded(wd5, before)['refused'] == 'REFUSED: the ranking on fake_marrakesh holds 5 (case)'
        assert 'this look is recorded in' in LAST_OUT[0] and 'holds 5 (case)' not in LAST_OUT[0], LAST_OUT[0]
    finally:
        shutil.move(away, isa)
    # with the export in place the command does not rank; its sentence about the pinned lines follows the record line
    wd6 = device_wd(dict(instance=CRN))
    assert lines_in(wd6) is None
    out = LAST_OUT[0]
    assert out.index('this look is recorded in') < out.index('the lines are fixed by the pinned export in '
                                                             'isa/fake_marrakesh, so this command did not rank') < \
        out.index('calibration snapshot of the eighteen') and out[:out.index('this look is recorded in')].count('\n') == 2
    fresh_hw()


def test_check2_r10_r11_the_table_its_warning_its_way_back_and_its_note():
    """R10 (b/B2-4 (b); the walk lines_again of walk_b2.py): while the text is a draft, check-prereg prints a warning (not
    one of its problems) when hardware_run/passrate_pairs.json was computed from another lines.json than the one in
    place; for an adopted text the gate's problem and predict-passrate's refusal name the same way back, which works.
    R11 (b/B2-5): the note written into a table file, and the printed line, say what the gate reads of it; the words 'no
    command reads' are gone from the five places."""
    import su3devicecheck as DC
    way = ('line 3 of the pre-registration back to "Status: DRAFT", then bash su3.sh predict-passrate, the new table into '
           'Section 11, and the text adopted again, with both adoptions recorded in Section 11')
    assert R.table_way_back() == way

    def pairs_stub(snap, isa, trials=10000, log=None):
        return dict(pairs=[], trials=int(trials), seconds=0.0, backend=snap.get('backend'))
    real = (DC.predict_passrate_pairs, DC.format_pairs_report)

    def case(pre):
        svc = Svc()
        hw = os.path.join(PKG, 'hardware_run')
        os.makedirs(hw, exist_ok=True)
        R.save_session(hw, dict(instance=CRN))
        lj, pj, pt = (os.path.join(hw, f) for f in ('lines.json', 'passrate_pairs.json', 'passrate_pairs.txt'))
        with stubs(svc=svc, wd=hw):
            _ok(main_('lines', '--backend', 'fake_marrakesh'))
        _ok(main_('predict-passrate', '--trials', '100'))
        out = LAST_OUT[0]
        note = ('no rule of the pre-registration uses these figures; the gate reads this file\'s lines_file_sha256 alone, '
                'to check that the table belongs to the lines.json in place')
        doc = json.load(open(pj))
        assert doc['note'] == 'information only (DESIGN_FINAL R19): ' + note and doc['lines_file_sha256'] == \
            R.sha256_file(lj), doc['note']
        assert out.rstrip('\n').endswith('wrote %s and %s (information only: no rule of the pre-registration uses these '
                                         'figures; the gate reads the .json file\'s lines_file_sha256 alone, to check that '
                                         'the table belongs to the lines.json in place)' % (
                                             os.path.realpath(pt), os.path.realpath(pj))), out[-600:]
        sha_old = R.sha256_file(lj)
        # a draft, the table in step with lines.json: no warning
        refused_with(main_('check-prereg'), 'NOT READY')
        first = LAST_OUT[0]
        assert 'WARNING' not in first and R.table_mismatch() is None
        # a later lines --backend writes lines.json again: the warning, and no problem more than before
        import time as _time
        _time.sleep(1.1)                         # so that the time in the new lines.json differs
        with stubs(svc=svc, wd=hw):
            _ok(main_('lines', '--backend', 'fake_marrakesh'))
        sha_new = R.sha256_file(lj)
        assert sha_new != sha_old and R.table_mismatch() == (sha_old, 'sha256 ' + sha_new)
        msg = refused_with(main_('check-prereg'), 'NOT READY')
        out = LAST_OUT[0]
        warn = ('WARNING (not one of the problems below): hardware_run/passrate_pairs.json, the table that Section 11 '
                'will quote, was computed from a hardware_run/lines.json with sha256 %s, and hardware_run/lines.json is '
                'sha256 %s: the table does not belong to the calibration in place. Before the text is adopted, run bash '
                'su3.sh predict-passrate again and put the new table into Section 11' % (sha_old, sha_new))
        assert warn + '\n' in out and '  - WARNING' not in out, out
        assert [ln for ln in out.split('\n') if ln.startswith('  - ')] == \
            [ln for ln in first.split('\n') if ln.startswith('  - ')] and not [p for p in gate(hw) if 'passrate_pairs' in p]
        assert out.index('looks recorded in hardware_run/looks/') < out.index(warn) < out.index('\n  - ')
        # adopted with the stale table: the gate's problem, with the way back; no warning line then
        open(os.path.join(PKG, pre), 'w').write(prereg_text())
        commit_all('adopted with a stale table (case)')
        problem = ('hardware_run/passrate_pairs.json, the table that Section 11 quotes, was computed from a '
                   'hardware_run/lines.json with sha256 %s, and hardware_run/lines.json is sha256 %s: the table no longer '
                   'belongs to the calibration committed with the text. The way back: %s. Show this to Claude' % (
                       sha_old, sha_new, way))
        assert gate(hw) == [problem], gate(hw)
        refused_with(main_('check-prereg'), 'NOT READY: 1 problem(s)')
        assert 'WARNING' not in LAST_OUT[0] and '  - ' + problem in LAST_OUT[0], LAST_OUT[0]
        # predict-passrate under the adopted text: refused, with the same way back
        msg = refusal(main_('predict-passrate', '--trials', '100'))
        assert msg == ('REFUSED: hardware_run/passrate_pairs.txt already exists and the pre-registration is adopted (its '
                       'Section 11 quotes that table); nothing was simulated. If the gate says that this table no longer '
                       'belongs to hardware_run/lines.json, the way back is: %s. For the day\'s calibration alone, run '
                       'bash su3.sh lines --backend NAME and give the dated file it writes with --lines' % way), msg
        # the way back works: a draft again, the table again, adopted again
        open(os.path.join(PKG, pre), 'w').write(prereg_text('Status: DRAFT'))
        _ok(main_('predict-passrate', '--trials', '100'))
        assert json.load(open(pj))['lines_file_sha256'] == sha_new and R.table_mismatch() is None
        open(os.path.join(PKG, pre), 'w').write(prereg_text())
        commit_all('adopted again (case)')
        assert gate(hw) == [], gate(hw)
        # a dated calibration file (a look after adoption): its table is read by no command, and its note says so
        with stubs(svc=svc, wd=hw):
            _ok(main_('lines', '--backend', 'fake_marrakesh'))
        dated = glob.glob(os.path.join(hw, 'lines-*Z.json'))
        assert len(dated) == 1, dated
        _ok(main_('predict-passrate', '--lines', R.rel_path(dated[0]), '--trials', '100'))
        tail = os.path.basename(dated[0])[len('lines'):-len('.json')]
        other = json.load(open(os.path.join(hw, 'passrate_pairs%s.json' % tail)))
        assert other['note'] == ('information only (DESIGN_FINAL R19): no rule of the pre-registration uses these figures; '
                                 'no command reads this file (the gate reads only the lines_file_sha256 of the table '
                                 'beside hardware_run/lines.json)'), other['note']
        assert 'no command reads them (the gate reads only the lines_file_sha256 of the table beside ' \
            'hardware_run/lines.json)' in LAST_OUT[0], LAST_OUT[0][-500:]
    DC.predict_passrate_pairs, DC.format_pairs_report = pairs_stub, (lambda r: 'the table (a stand-in of this case)\n')
    try:
        _draft_then(case)
    finally:
        DC.predict_passrate_pairs, DC.format_pairs_report = real
    # R11: the old words are in none of the five places
    src = open(os.path.join(ROOT, 'code', 'run_su3.py')).read()
    for old in ('no rule and no command reads', 'no command reads them', 'no rule reads them'):
        assert old not in src, old
    assert src.count('no rule of the pre-registration uses these figures') >= 4


def test_check2_r12_a_wrong_id_and_then_the_submissions_own_job():
    """R12 (a/tests-wrongly-recorded-deviation; the case wrong_id_then_right_id of honest_paths.py): the honest
    continuation after a wrong id.  Stage 1's submission is interrupted; a job of other work is recorded with
    resolve-pending --id and fetch finds that it is not the job; then the submission's own job is recorded and fetched and
    the stage is analysed.  Stage 1's result carries the deviation of kind wrongly_recorded with its text (it fails when
    that deviation is taken out of deviation_records); Stage 0 reads NOT as pre-registered through the folder's records,
    without that kind; Stage 2 is sent and carries Stage 1's lines."""
    fresh_hw()
    svc = Svc()
    wd = device_wd()
    run_stage(wd, svc, 0)
    with stubs(svc=svc, wd=wd, sampler=InterruptedSampler):
        refused_with(lambda: R.submit_stage(1, wd), 'INTERRUPTED while sending the Stage 1 job')
    age_marker(wd, 1, seconds=180)
    p = R._pending(R.load_session(wd), 1)
    t0 = R._parse_utc(p['started_utc'])
    svc.made['other-work'] = StubJob('other-work', [], 0, 1, created=t0 + datetime.timedelta(seconds=5))
    svc.made['the-real-job'] = StubJob('the-real-job', [tuple(x) for x in p['pubs']], 1, p['shots_per_layout'],
                                       created=t0 + datetime.timedelta(seconds=3))
    with stubs(svc=svc, wd=wd):
        _ok(main_('resolve-pending', '--stage', '1', '--id', 'other-work', '--workdir', wd))
        msg = refused_with(main_('fetch', '--stage', '1', '--workdir', wd), 'is not this submission\'s job')
        assert 'The Stage 1 result will carry the deviation "a job id recorded by hand was not this submission\'s job"' \
            in msg, msg
        _ok(main_('resolve-pending', '--stage', '1', '--id', 'the-real-job', '--workdir', wd))
        _ok(main_('fetch', '--stage', '1', '--workdir', wd))
        _ok(main_('analyze-stage1', '--workdir', wd))
    s = R.load_session(wd)
    w = s['wrongly_recorded_stage1'][0]
    assert R._job(s, 1)['id'] == 'the-real-job' and w['id'] == 'other-work' and not R._pending(s, 1)
    text = ('a job id recorded by hand was not this submission\'s job: job other-work (recorded %s UTC, moved to '
            'wrongly_recorded_stage1 %s UTC)' % (w['recovered_from_pending_utc'], w['moved_utc']))
    res1 = json.load(open(os.path.join(wd, 'stage1', 'result.json')))
    assert [d for d in res1['runner']['deviation_records'] if d['kind'] == 'wrongly_recorded'] == [
        {'kind': 'wrongly_recorded', 'text': text}], res1['runner']['deviation_records']
    assert text in res1['runner']['deviations'] and res1['verdict_label'] == 'PASS (NOT as pre-registered)' + R2
    assert '  - ' + text + '\n' in open(os.path.join(wd, 'stage1', 'result.txt')).read()
    a1 = s['analysis_stage1']
    assert a1['final'] is True and {'kind': 'wrongly_recorded', 'text': text} in a1['deviation_records'] and \
        a1['label'] == res1['verdict_label']
    assert 'resolve_pending' in _kinds(wd, 1)                    # the right id was recorded by hand too
    # Stage 0: NOT as pre-registered through the folder's records (the job that returned a result), without that kind
    assert _labels(wd, 0)[:2] == ('PASS (NOT as pre-registered)' + R2,) * 2
    assert R.RETURNED_RESULT_KIND in _kinds(wd, 0) and 'wrongly_recorded' not in _kinds(wd, 0), _kinds(wd, 0)
    # Stage 2 is sent, and carries Stage 1's lines
    run_stage(wd, svc, 2)
    res2 = json.load(open(os.path.join(wd, 'stage2', 'result.json')))
    assert res2['verdict_label'] == 'PASS (NOT as pre-registered)' + R2 and any(
        d['kind'] == 'unlocked_by' and text in d['text'] for d in res2['runner']['deviation_records']), res2['runner']
    assert 'wrongly_recorded' not in _kinds(wd, 2)
    fresh_hw()


def test_g_no_crn_anywhere():
    """Last: every console line captured by every case, and every file written below the package except the
    session files, never holds the CRN or the key."""
    import urllib.parse
    forms = [TOKEN]
    for c in (CRN, OTHER):
        forms += [c, urllib.parse.quote(c, safe=''), urllib.parse.quote(c), c.split(':')[-3]]   # the instance id alone
    forms.append(CRN.split('/')[1].split(':')[0])                                          # the account id alone
    text = CAPTURED.getvalue()
    assert not [f for f in forms if f in text], [f for f in forms if f in text]
    assert len(text) > 1000                                    # the cases did print
    hits = []
    for dp, _dn, fn in os.walk(TMP_ROOT):
        if '.git' in dp.split(os.sep):
            continue
        for f in fn:
            p = os.path.join(dp, f)
            b = open(p, 'rb').read()
            # every file the runner writes, whatever its name or keys, except the session file itself (SPEC 8)
            if f != R.SESSION and any(x.encode() in b for x in forms):
                hits.append(p)
    assert hits == [], hits


TESTS = [test_a_gate_passes_when_adopted_and_committed, test_a_gate_refusals, test_a_gate_code_predictions_parameters,
         test_a_submission_refused_at_the_gate_before_the_service, test_b_instance_and_plan, test_c_confirmation,
         test_d_pending_marker_and_one_job, test_d_refusal_opens_only_the_fallback, test_d_classify_failures,
         test_d_locks, test_e_sent_circuits, test_f_device_flow, test_f_fetch_checks, test_g_masking_and_save_account,
         test_g_write_masks, test_g_rehearsal_refuses_hardware_run, test_h_options, test_i_lock_bypass_by_reanalysis,
         test_i_carried_deviations_and_found_job, test_j_other_folders, test_j_hardware_run_itself,
         test_k_ended_job_frees_the_stage,
         test_l_refusals_and_markers, test_l_resolve_pending_none, test_m_after_sending, test_n_environment,
         test_n_interpreter_and_pycache, test_n_session_tracked_by_git, test_n_symlinks,
         test_n_lines_backend_plan_usage_calibration, test_n_time_left_and_stage0_usage, test_n_preflight,
         test_n_raw_result_and_usage, test_n_masking_forms, test_n_library_log_lines_masked,
         test_n_runner_import_leaves_library_out, test_n_evidence_pinned, test_o_gate_details,
         test_o_changes_while_waiting, test_o_deviation_texts,
         test_p_code_hashes_cover_everything, test_p_module_origin, test_p_shadowing_module_after_sending,
         test_q_one_set_of_files, test_q_package_moved, test_r_analysis_guards_and_tolerance_text,
         test_s_failures_keep_their_marker, test_s_orphan_jobs_at_fetch, test_s_resolve_pending_id_checks,
         test_t_lines_fixed_by_the_export, test_t_calibration_and_late_stages, test_u_parameter_block,
         test_v_smaller_points, test_w_locks_rederive_the_verdict, test_w_lines_chosen_pinned_with_the_export,
         test_w_ledger_of_the_whole_job_list, test_w_gate_reads_the_block_a_reader_sees, test_w_launcher_and_main_program,
         test_w_smaller_points, test_w_untested_section_12_logic, test_x_labels_follow_the_latest_look,
         test_x_fetch_after_the_wait, test_x_resolve_pending_cannot_dead_end, test_x_whole_list_from_the_adoption_date,
         test_round2_fixed_job_list_start_and_draft_date,
         test_x_smaller_points, test_x_survivors_of_the_fourth_mutation_run, test_y_clock_is_noticed_and_labelled,
         test_y_result_files_agree, test_y_copy_of_a_folder, test_y_windows_have_ends, test_y_launcher_finds_its_python,
         test_y_attackers_tests, test_z_clock_uses_the_whole_time_of_sending, test_z_clock_not_synchronised_is_labelled,
         test_z_hand_recorded_job_that_ended, test_z_whole_list_window_is_this_folders, test_z_copies_of_a_folder,
         test_z_wrongly_recorded_job_not_recorded_again, test_z_launcher_through_a_symbolic_link, test_z_attackers_tests,
         test_zz_second_attempt_from_a_restored_backup, test_zz_backup_inside_hardware_run_used_by_mistake,
         test_zz_job_between_two_stages, test_zz_hand_recorded_job_that_ended_in_stage1,
         test_zz_copies_recognised_through_stage1_records, test_zz_wrongly_recorded_in_stage1_not_recorded_again,
         test_zz_adoption_date_tomorrow, test_zzz_stage2_after_a_stage1_fail,
         test_zzz_stage2_needs_a_final_stage1_verdict, test_zzz_stage2_after_a_stage1_fail_and_a_second_attempt,
         test_zzz_between_a_stage1_fail_and_stage2, test_zzz_carried_from_a_stage1_fail_not_as_preregistered,
         test_zzz_stage1_no_verdict_from_its_counts, test_zzz_rehearsal_after_a_stage1_verdict,
         test_round2_labels_and_heads, test_round2_stage0_clean_selection, test_round2_stage0_a_fails_readout,
         test_round2_stage0_five_fail, test_round2_selection_edited_by_hand,
         test_round2_whole_flows_by_selection, test_round2_consequences_under_a_selection,
         test_round2_other_lines_refused_and_labelled, test_round2_no_substitution_and_resend,
         test_round2_reported_gap_and_readout, test_round2_checker_findings_f1_to_f4,
         test_attack1_a1_a_result_never_frees_its_stage, test_attack1_a2_wrongly_recorded_result_keeps_the_marker,
         test_attack1_a3_refused_fetch_in_stages_1_and_2, test_attack1_a4_pubs_are_the_pinned_list,
         test_attack1_a5_a7_rederivation_and_the_export_message, test_attack1_a8_export_not_made_again_after_stage0,
         test_attack1_a9_a_second_run_writes_nothing, test_attack1_a10_no_saved_key,
         test_attack1_a11_further_attempt_after_round2_ended, test_attack1_a12_a13_a14_a15_texts,
         test_attack1_b2_record_of_the_looks, test_attack1_b6_b7_gate_evidence_and_places_to_fill,
         test_check2_r1_a_session_marked_local_is_judged_as_a_device_session,
         test_check2_r2_export_again_while_no_stage0_job_was_sent,
         test_check2_r3_analysis_refuses_while_the_export_cannot_be_read_back,
         test_check2_r4_look_again_writes_new_information_lines, test_check2_r5_messages_that_follow_the_records,
         test_check2_r6_a_result_counts_in_every_list_of_the_session,
         test_check2_r7_every_look_is_committed_once_the_text_is_adopted,
         test_check2_r8_the_gate_reads_the_looks_that_every_session_lists,
         test_check2_r9_the_look_is_recorded_before_anything_of_it_is_shown,
         test_check2_r10_r11_the_table_its_warning_its_way_back_and_its_note,
         test_check2_r12_a_wrong_id_and_then_the_submissions_own_job,
         test_g_no_crn_anywhere]

if __name__ == '__main__':
    import time
    import traceback
    bad = 0
    try:
        make_pkg()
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
        shutil.rmtree(TMP_ROOT, ignore_errors=True)
    print('test_runner_guards: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
