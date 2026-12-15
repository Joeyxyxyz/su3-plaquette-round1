"""run_su3.py -- the runner of the SU(3) one-plaquette device test, round 2 (round 1's runner, SPEC.md section 8, with
the six candidate lines of round 2: the ranking, the export, the parameter block and the round2 block of the parameter
file; Stage 0 on all six candidates, the check of each line and the selection of two (su3analysis), Stages 1 and 2 on
the two selected lines; see CANDIDATES, stage_labels and ROUND2_LABEL below).

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand.  This runner chooses the lines, exports the transpiled circuits, sends exactly the exported
files, fetches the counts and turns them into verdicts with su3analysis.  Patterns copied from
su2hq_round1/code/run_on_ibm.py (never edited there), with the lessons of the SU(2) round applied: no
option allows a paid or unread plan, the instance is never printed, the hashes a pre-registration pins
are those of the exported files, and a hand-chosen line or any other change is labelled.

Usage:  "<su2hq venv>/bin/python" -I -B code/run_su3.py <command> [options]

The launcher su3.sh in the package folder starts exactly that (the pinned Python, -I -B, from the package folder), so
every command is typed as  bash su3.sh <command> [options] .  Every "run: X" or "next: X" the runner prints is written
in that form, ready to be typed.

OFFLINE COMMANDS (no account, no network)
  list --stage K [--variant look|recorded|all]   the circuits of a stage, their pinned costs and shots
  predict                                          regenerate the predictions into a temporary folder and
                                                   compare them with predictions/
  params [--isa isa/<backend>] [--out PATH]        write preregistration/parameters_su3_round2.json: the
                                                   whole su3manifest.PARAMS block, the sha256 of every
                                                   file under code/ and of every prediction file and, for a
                                                   named backend export, the pinned hashes of its exported
                                                   circuits; beside it parameter_block.txt (SPEC 12.9: the
                                                   plain "name: value" block that Section 11 of the
                                                   pre-registration holds word for word); it prints the block
                                                   and, alone on the last line, the line the pre-registration
                                                   quotes: parameters_su3_round2.json sha256: <hex>
  lines --fake SNAPSHOT [--workdir DIR]            the line ranking of SPEC section 6 on a stored snapshot and
                                                   its six candidate lines A to F (round 2), the
                                                   calibration snapshot of the six lines and each model qubit's
                                                   predicted repeat agreement (SPEC 11.8); with --workdir (not
                                                   under hardware_run/) also written to DIR/lines.json
  predict-passrate [--workdir DIR] [--lines FILE] [--isa isa/<backend>] [--trials N]   from DIR/lines.json
                                                   (default hardware_run/), or from the dated calibration file FILE
                                                   that lines --backend writes after adoption (SPEC 14.6; relative to
                                                   the package folder), and the export of its backend: how often a device
                                                   with exactly those calibration numbers passes Stage 1 (looked and
                                                   recorded form) and Stage 2, for each of the 15 pairs of candidate
                                                   lines, in one table (both readout models), with the rehearsal's error
                                                   model (su3devicecheck.predict_passrate_pairs); printed and written
                                                   beside the calibration file as passrate_pairs.txt and .json
                                                   (passrate_pairs-<UTC>.* beside lines-<UTC>.json; refused when that
                                                   file exists and the pre-registration is adopted).  Information
                                                   only: no rule of the pre-registration uses these figures; the gate
                                                   reads the lines_file_sha256 of the table file of hardware_run/
                                                   alone, to check that the table belongs to the lines.json in place
                                                   (SPEC 11.8, DESIGN_FINAL R19; check round 2, R11)
  export-isa --fake SNAPSHOT [--out DIR]           su3isa.export_stage for Stages 0-2, then every file is
                                                   loaded back and its costs asserted again
  check-prereg [--workdir DIR]                     the pre-registration gate of a device submission, alone (it
                                                   refuses, as the guarded commands do, unless Python runs with -I
                                                   and -B and no __pycache__ folder lies under code/)
  rehearse --fake SNAPSHOT [--stage K] [--shots N] the whole path with a stored snapshot in place of the
                                                   device and qiskit-ibm-runtime's local mode in place of
                                                   the service (refuses to write under hardware_run/);
                                                   --sampler fallback rehearses the client-side sampler
                                                   (allowed without a recorded refusal only in a rehearsal);
                                                   --continue-after-fail sends Stage 2 after a Stage 1 whose
                                                   verdict does not open it (NO VERDICT; SPEC 18: a FAIL opens
                                                   it) (rehearsal only, recorded as a deviation);
                                                   --no-z3 leaves the Z3 comparison out (faster);
                                                   --fault QUBIT:P01 (rehearsal only, repeatable; DESIGN_FINAL
                                                   R18 (i)) puts a readout fault into the simulation AFTER the
                                                   ranking and the export: the simulated reads of that qubit give 0
                                                   for a prepared 1 with chance P01, while the ranking, the export
                                                   and the calibration the runner reads show the stored snapshot
                                                   (recorded as a deviation; no other command has the option; the
                                                   local mode ignores gate randomisation and the idle pulses)
  analyze-stage0 | analyze-stage1 | analyze-stage2 [--workdir DIR] [--no-z3]   on stored counts; Stage 2's
                                                   analysis also writes the joint Z3 comparison of Stages 1
                                                   and 2 at g2 = 1.5 (reported, no verdict; SPEC amendment 7),
                                                   after a Stage 1 PASS only (SPEC 18).
                                                   Guarded like validate (SPEC 12.4: -I -B, no __pycache__ under
                                                   code/, the pinned software); --no-z3 is refused on a device
                                                   folder (SPEC 12.11), it is for rehearsals
  status [--workdir DIR]                           what the folder records (the instance masked)

GUARDED COMMANDS (only the user runs these, at a terminal; never from a script)
  save-account                     API key and instance CRN at hidden prompts; the key goes only to the
                                   service's own account file, the CRN only to the session file
  pin-instance                     the CRN alone, at a hidden prompt (a new folder under hardware_run/)
  lines --backend NAME [--line x,y,z (six times)]   ranking from the real calibration (no processor
                                   time) and its six candidate lines A to F; six --line are a hand choice and are
                                   recorded as a deviation (any other number is refused).  Once
                                   isa/NAME/ holds an export, it does not rank: the folder records the export's
                                   lines ("pinned export"), and --line lines other than those are refused (SPEC
                                   12.7; to rank afresh before adoption the export folder is moved away first).  It also
                                   checks the plan (SPEC 11.5: a plan the runner cannot accept shows before
                                   adoption), shows the time the service says is left, and stores the day's
                                   calibration of the eighteen qubits in lines.json with each model qubit's predicted
                                   repeat agreement (SPEC 11.8); once the pre-registration is adopted and lines.json
                                   exists, in lines-<UTC>.json instead (SPEC 13.9)
  export-isa --backend NAME        export for the real backend and the recorded lines into isa/NAME/
  submit-stage0 | submit-stage1 | submit-stage2 [--sampler primary|fallback]
                                   runs the library's own pre-sending checks on the exact pubs first (SPEC 11.6:
                                   a failure refuses with nothing sent and no marker), shows the time left and
                                   refuses when it can be read and is below 1.5 x the stage's estimate (SPEC 11.5);
                                   refuses unless the pre-registration, the parameter file, the code and the
                                   predictions are those of the folder's first job (SPEC 12.2: session field
                                   folder_files, written with the first marker); takes the calibration snapshot of
                                   the qubits of the lines sent again and stores it with the job (SPEC 12.8; Stage 0:
                                   the eighteen qubits of the six candidates), and shows how many
                                   days have passed since the adoption date (Stage 0) or since the stage before it
                                   was fetched (beyond 14 or 7 days the result carries the deviation "sent late")
  fetch --stage K                  wait for and store a job's counts under <workdir>/stage<K>/; the raw result
                                   is written first, as the service returned it (stage<K>/raw_result.json, its
                                   sha256 in the session; SPEC 11.7); a job the service ended without results
                                   (status ERROR, FAILED or CANCELLED, exactly) is moved to the session list
                                   ended_stage<K> and the stage is free again in this folder (SPEC 11.3).  Once the
                                   results are back (SPEC 14.2: after the wait; it refuses, writing nothing, when
                                   another command stored the counts meanwhile, and a fetch time is never rewritten) it
                                   looks at the account's job list in the time window of every refused, not-sent,
                                   cleared or ended entry of the stage (SPEC 12.5): a job there that no folder under
                                   hardware_run/ records is stored under orphan_jobs, printed, and becomes a
                                   deviation of the stage's result; then it makes the look of look-again (SPEC 13.4)
  usage --stage K                  read the usage and the metrics of a fetched job again (the service counts
                                   usage after the job ends) and record only those (SPEC 11.7); also for a job
                                   whose result fetch refused (check round 2, R5)
  validate                         Stage 0's verdict: the check of each of the six candidate lines (round 1's Stage 0
                                   rule on that line alone), the two lines Stages 1 and 2 use (the first two that pass,
                                   in the pinned order) and round 1's three consequences on those two (round 2, R6-R9);
                                   a Stage 0 result that fetch refused reads NO VERDICT for all candidates (R10)
  resolve-pending --stage K --id JOB_ID   record the id of a job found in the account's job list after an
                                   interrupted submission.  SPEC 12.6: the service must return the job, on the
                                   folder's backend, and no folder under hardware_run/ may record that id; what was
                                   found is shown and a typed yes at a terminal records it (otherwise the marker
                                   stays).  SPEC 14.4: a job created outside ten minutes before to fifteen minutes
                                   after the marker is shown with the gap and wants a second typed yes
  resolve-pending --stage K --none        remove a pending marker after the user has looked at the account's
                                   job list and found no job (typed yes at a terminal; recorded in the session
                                   list cleared_pending_stage<K> and listed with later results; SPEC 11.4).  SPEC
                                   12.5: refused until one minute has passed since the marker; the runner's own
                                   look covers jobs created since ten minutes before the marker; when it refuses
                                   because the list shows jobs, it names each with its resolve-pending --id command
  look-again                       SPEC 13.4: look at the account's job list again (the same look as at every device
                                   submission and every fetch: every job on the folder's backend created since the
                                   fixed time JOB_LIST_START, 2026-12-13T00:00:00Z (round 2, R15; round 1 read it from
                                   00:00 UTC of the adoption date, SPEC 14.5), against the ids every session under
                                   hardware_run/ records); stored under session['ledger'], then SPEC 14.1's relabel
                                   (--stage K is accepted and ignored, for older instructions)

State lives in <workdir>/session.json (default workdir: hardware_run/).  The session file is the only
place the instance CRN is written; every console line is filtered so that no CRN is ever shown.

Records and re-runs (SPEC 11.1).  Every analysis lists its deviations, each with a kind; the kinds in
CHANGE_KINDS (code, predictions, parameter file or pre-registration changed since the job was sent) make a
run "changed".  validate keeps one record per Stage 0 job in session['validation'], analyze-stage1 one per
Stage 1 job in session['analysis_stage1'] (until a Stage 2 job is sent or started); each record holds the
verdict, the label, the deviations (texts and kinds), the time, the sha256 of every code and prediction file
at that moment and final = (the run was not changed).  A final record is never replaced; a record that is
not final is replaced only by a later run that is not changed; a record that is not final unlocks nothing.
Stage 1 is unlocked only by a final Stage 0 validation with verdict PASS, Stage 2 only by a final Stage 1
analysis whose verdict opens it (stage1_opens_stage2: PASS, or FAIL unless the parameters require a PASS; never
NO VERDICT; SPEC 18), and the deviations of those records are carried into the unlocked stage's deviations.  Result files: a run that is not changed writes stage<K>/result.json and
result.txt (the analysis is deterministic, the bootstrap seed is fixed, so a re-run rewrites the same
numbers); a changed run never writes them and writes stage<K>/result.changed-<UTC>.json and .txt beside them
(and z3_joint_comparison.changed-<UTC>.json for Stage 2).  This holds for analyze-stage0, validate,
analyze-stage1 and analyze-stage2 alike.

Environment and interpreter (SPEC 11.5).  Every command that may contact the service, and check-prereg, refuses
unless Python was started with -I and -B (sys.flags.isolated and sys.flags.dont_write_bytecode: without -I a
PYTHONPATH could put another qiskit-ibm-runtime in front of the pinned one, and with -B Python still reads an
existing .pyc) and when a __pycache__ folder lies anywhere under code/.  The service is never contacted while a
variable that redirects it, its catalogue, its sign-in or its network path is set (ENV_REFUSED, ENV_REFUSED_ANY_CASE)
or while a file ibm-credentials.env lies in the working folder or the home folder.  A session file that git tracks
(or that is in the git history) is refused, and so is a pre-registration or parameter file that is, or lies below,
a symbolic link inside the package.

Left as they are, and said so (SPEC 11.13): a program that drives a pseudo-terminal can type "yes" (the rule that
only the user runs guarded commands is what stands against that), and two terminals typing "yes" within the same
fraction of a second in one folder could both send (nothing locks the folder between the last reload and the
marker).

The second review (SPEC 12).  12.1: the code hashes list every file below code/, at any depth (keyed by the path
relative to code/), and before an analysis, a validation, a fetch or a submission computes anything, every loaded
module named su3* and run_su3 itself must come from its own file code/<name>.py (module_origin_problems): a package
folder or a compiled module that shadows a .py file is refused.  12.2: every job of a folder, of any stage, ended
jobs included, is sent under the files of the folder's first job (session field folder_files); an analysis of a job
sent under other files is "changed".  12.3: no record holds an absolute path; the parameter file that decides
"changed since the submission" is the package's present one, so a moved package analyses as before.  12.5: a failed
submission of unknown kind always keeps its marker; only a refusal of the request itself or an error of the
library's own classes before sending (CLIENT_FAILURE_CLASSES, by class and module) removes it, after the job list
showed no job.  Every look at the account's job list leaves out the ids that a folder under hardware_run/ records.
12.9: the pre-registration's parameter block is read and compared line by line with the block the code writes.

What the locks and labels are for (SPEC 12.17).  They guard against mistakes, and against changes made through the
runner's commands or by editing the package's files: each such change is refused or labelled.  They are not proof
against a person who edits a session file by hand or sends jobs with another program; no program on this computer
can be, since the session file and the account are in that person's hands.

The third attack (SPEC 13).  13.1: a lock no longer rests on a stored verdict alone: every submission of Stage 1 or 2
computes Stage 0's verdict and its three consequences (and, for Stage 2, Stage 1's verdict and D) again from the stored
counts, with the rule alone, and refuses unless they equal the records.  13.2: the launcher su3.sh is pinned (its
sha256 in the parameter file and among the files of a folder's first job; the gate's git check covers it), and a
guarded command or an analysis refuses unless Python was started on this package's code/run_su3.py (main_problem).
That last check is a tripwire against mistakes, not a defence: a program that imports the runner can change any check
in it.  The locks and labels hold for commands started through the committed launcher, not for a changed launcher or
another program.  13.3: each export index records how its lines were chosen (lines_chosen_by), and the deviation
"lines chosen by hand" is read from the pinned export.  13.4: one look at the account's whole job list (ledger_look).
13.5: the gate counts the block's marker lines after normalising them and wants the block in a fenced code block.
13.6: days are counted in UTC.  13.10: a folder counts as used once it holds any record of a submission (folder_used).

The fourth pass (SPEC 14).  14.1: the deviations that follow the account's job list (JOB_LIST_KINDS) are computed again
for every analysed stage whenever validate, analyze-stage<K> or look-again runs (relabel); the verdict, D, the
consequences, 'final' and every number of a record never change, only its label and those deviations (and the carried
lines that hold them).  14.2: fetch looks at the job list after the wait.  14.4: resolve-pending --id asks a second yes
outside its usual window instead of refusing.  14.5: the whole-list look started at 00:00 UTC of the adoption date; in
round 2 it starts at the fixed time JOB_LIST_START (R15), which a later adoption date does not move.  14.6:
every printed command goes through cmd(), with --workdir relative to the package and quoted.

Amendments after the fifth pass (SPEC 15): 15.1 clock_state() asks the system whether its clock is synchronised before
every confirmation screen (a WARNING row when it is not known to be), and fetch compares the job's creation time at the
service with the time this computer recorded for sending it (clock_check; a difference beyond CLOCK_TOLERANCE_S is a
deviation that follows the folder's records, kind clock_differs).  15.2 write_atomic writes every file; relabel writes
result.txt before result.json and rebuilds the text from result.json whenever its head disagrees or it was cut short.
15.3 a folder recording the same job id is a copy of this folder (information), not an earlier attempt.  15.4 the
windows of resolve-pending --none and of the whole-list look have ends; fetch moves a job recorded by hand that is not
this submission's to wrongly_recorded_stage<k> and puts the marker back.

Corrections after the sixth pass (SPEC 16): 16.1 the clock comparison uses the whole time of sending (clock_check);
16.2 the clock answer is kept in every record a submission becomes, and a stage with a submission made while the clock
was not reported synchronised carries a deviation (kind clock_not_synchronised); 16.3 a job recorded by hand that ended
stays unconfirmed (kind ended_by_hand); 16.4 the whole-list window ends with this folder's own latest submission; 16.5
(withdrawn by 17.1) copies were recognised folder by folder; 16.6 resolve-pending --id refuses a job already found not
to be this submission's.

Repairs after the seventh pass (SPEC 17): 17.1 copies are recognised stage by stage, record by record (earlier_attempts:
a job id, or for a marker without one its time, held in this folder's records of the same stage); 17.2 every look at the
whole job list classifies afresh (no "once later, stays later"), and a confirmation screen whose look lists a later job
shows a WARNING row saying what a yes costs; 17.3 the clock row says to type no.

Round 2, Stages 1 and 2 (DESIGN_FINAL R8, R9, R12, R14, R17; BC4).  The lines of a Stage 1 or Stage 2 job are the two
lines of the selection the Stage 0 validation records (recorded_selection: the same two candidate labels, in the pinned
order, in selected_lines and under its consequences), worked out again from the stored Stage 0 counts before each
submission (rederive_problems); no command takes lines for them, and no other candidate ever takes the place of a
selected line that cannot be used (the stage is then not sent).  The letters are kept (A and C stay A and C) in the
circuits sent, the pubs, the counts, the calibration taken at submission, the confirmation screen, the result heads and
status.  Round 1's three consequences, recorded with the validation, fix the plan (stage_plan; a validation without
valid consequences locks Stages 1 and 2), and the fallback cannot carry a stage with gate randomisation off.  R12, lock
and deviation alike (ran_on_problem, on the labels of a job's recorded pubs; a job's 'lines' stays the whole pinned
pool): the Stage 0 job ran on exactly the six pinned candidates, the Stage 1 job on exactly the recorded selection, the
Stage 2 job on exactly the Stage 1 job's lines; a record that shows anything else is refused before a later stage and
labelled in its own result (kind stage_lines).  Reported without a verdict in every Stage 1 and Stage 2 result (result
head, 'reported, no verdict:'): the time from the service's "finished" of the earlier stage's job to the "running" of
this job (stage_gap; "not given" when a timestamp is missing), and the final readout errors of the two selected lines
from that job's own calibration circuits, flagged where one is 0.050 or more (selected_lines_readout; the flag changes
no verdict).  A Stage 0 result that fetch refuses is written as stage0/result.json and result.txt with NO VERDICT for
every candidate (R10, write_refused_result).

Attack round 1 of round 2 (13 December 2026), group A.  A1: a job that returned a result counts whatever list of the
session its record lies in: a record under ended_stage<k>, refused_stage<k> or wrongly_recorded_stage<k> holding a
field of RESULT_FIELDS, or result files in stage<k>/ with no Stage k job recorded, refuse submit-stage<k> in that folder
(returned_result_problems); such a record is a deviation of every result of the folder (kind returned_result_freed,
computed again at every relabel) and counts as an earlier attempt in other folders.  A2: resolve-pending --none refuses
while wrongly_recorded_stage<k> holds a job whose raw result was stored.  A3: a result that fetch refuses at Stage 1 or 2
is recorded and written as at Stage 0 (NO VERDICT; a Stage 1 NO VERDICT keeps Stage 2 locked).  A4: R12 also compares
a job's pubs with the pinned list of its stage (pub_list_problem); counts_from_result refuses a circuit on a line named
twice.  A5: the re-derivation also compares the candidates' table, n_passed, n_candidates and data_set_ok.  A6: one
constant for the minimum of two.  A7: an export that differs from the one a job was sent from is named once, with the
next step.  A8: export-isa --backend is refused once a folder records a Stage 0 job or marker.  A9: a run that does not
replace the record writes no result file (result_files_decision).  A10: no saved key is a plain refusal.  A11: a
further Stage 0 after round 2 ended at Stage 0 carries a fixed line (further_attempt_text).  A12: after a Stage 0 FAIL or
NO VERDICT the refusal of Stages 1 and 2 says that round 2 has ended (round_ended_at_stage0).  A13: no device command as
the next step in a rehearsal folder (next_step).  A14: status prints Stage 2's verdict.  A15: the time limits compared
and printed without floating-point tails; a late stage by seconds reads with its seconds.

Check round 2 of round 2 (15 December 2026), group R.  R1: a session file under hardware_run/ that says it is a
rehearsal (local) is not passed over: earlier_attempts and further_attempt_text judge it by the rule of a device session,
and the gate names its folder (rehearsal_session_problems).  R2: export-isa --backend is refused only when a folder holds
a Stage 0 job that was or may have been sent (stage0_sent_folders: a job, a marker, a record with a job id or a result,
an orphan job, a session that cannot be read), not after a submission that created no job (R15).  R3: an analysis of
Stage 1 or 2 refuses, as Stage 0's does, when an export index that a job of the folder was sent from cannot be read back
at its recorded hash (export_readback_problem), and the lock message for the same case gives the step that restores it.
R4: relabel also writes a stage's result files again when the information lines differ from the stored ones
(_info_facts).  R5: status names a record that holds a result as the deviation does, and says when a Stage 0 analysis is
not validated; the pending help does not name resolve-pending --none while a wrongly recorded job holds a stored result;
usage --stage records the usage of a job whose result fetch refused.  R6: returned_result_records reads every list that
can hold a record of a submission (FREED_KEYS).  R7: once the text is adopted, every record in hardware_run/looks/ is
committed before a submission, a look made after adoption too (record_look prints the two git commands); a record that
is gone is restored with git checkout only when git holds it.  R8: the gate reads the looks that every readable session
file under hardware_run/ lists.  R9: lines --backend records the look before it prints anything of the ranking or of the
day's calibration.  R10: check-prereg warns, under a draft, about a table computed from another lines.json, and the
gate's message and predict-passrate's refusal name the same way back (table_way_back).  R11: the note of a table file
says what the gate reads of it (pairs_note).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
import traceback
import types
import unicodedata
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
_UMASK = os.umask(0o022)                   # read once (os.umask can only be read by setting it), and put back
os.umask(_UMASK)
if str(HERE) not in sys.path:               # python -I does not put the script's folder on the path
    sys.path.insert(0, str(HERE))

import su3manifest as MF                      # noqa: E402  (no qiskit)
import su3analysis as A                       # noqa: E402  (no qiskit; its title words are the runner's too, BC5)

REPO = HERE.parent
PREREG_NAME = 'PREREGISTRATION_su3_round2.md'
PARAMS_NAME = 'parameters_su3_round2.json'
PARAMS_FORMAT = 'su3-parameters-1'
DRAFTED = datetime.date(2026, 12, 13)         # an adoption cannot be dated before the draft (round 2: R15)
SESSION = 'session.json'
STAGES = (0, 1, 2)
# ---- round 2 (DESIGN_FINAL R3, R4, R15, R16, BC1) ----
ROUND = 2
# the labels of the six candidate lines, in rank order (the pinned list's order: never a sort of strings or of a
# dictionary).  The ranking, the export, the parameter block, the parameter file's round2 block, lines.json and the
# calibration at 'lines' use all of them.
CANDIDATES = ('A', 'B', 'C', 'D', 'E', 'F')
N_CANDIDATES = len(CANDIDATES)
# Stage 0 passes when at least this many candidates pass the check (R7); attack round 1, A6: one constant, the rule's own
STAGE0_MIN_PASSING = A.CANDIDATES_USED
# R15: the account's job list is read from this fixed time (not from the adoption date); round 1's job
# (created 2026-12-12T15:47:31Z) lies before it
JOB_LIST_START = '2026-12-13T00:00:00Z'
ROUND1_JOB = 'dcemp4torb1c738u539g'
ROUND1_RESULT = ('Stage 0 FAIL (as pre-registered), job %s, 2026-12-12; Stages 1 and 2 not sent' % ROUND1_JOB)
# the new lines of round 2's parameter block (DESIGN_FINAL Part 3), word for word: ROUND2_BLOCK_HEAD right after the
# BEGIN line, ROUND2_BLOCK_RULES right after 'lines chosen by: ...' (parameter_block_lines)
ROUND2_BLOCK_HEAD = ('round: %d' % ROUND,
                     'round 1: %s' % ROUND1_RESULT)
ROUND2_BLOCK_RULES = ('candidate lines checked at Stage 0: %d' % N_CANDIDATES,
                      'check of a line: round 1\'s Stage 0 rule on that line alone (a tie is not a most frequent outcome)',
                      'Stage 0 passes when at least this many candidates pass the check: %d' % STAGE0_MIN_PASSING,
                      'lines of Stages 1 and 2: the first two candidates in the order above that pass the check',
                      'the account\'s job list is read from: %s' % JOB_LIST_START)
ROUND2_BLOCK_LINES = ROUND2_BLOCK_HEAD + ROUND2_BLOCK_RULES
# R16: the fixed words every verdict label of round 2 adds after round 1's words "as pre-registered" or "NOT as
# pre-registered" (written by the runner, not as a deviation; one constant, used by _label alone)
ROUND2_LABEL = ('round 2, a new attempt after round 1\'s Stage 0 FAIL (job %s, 12 December 2026)' % ROUND1_JOB)
# R16: the line that states round 1's result at the head of every result text and of what status and validate print
ROUND1_LINE = 'round 1: %s' % ROUND1_RESULT
# The lines a job is sent on (BC4): Stage 0 on all six candidates (CANDIDATES, the pinned export's order), Stages 1 and
# 2 on the two lines of the recorded selection (stage_labels); a job's record lists them in its pubs (pub_labels).
SECONDS_FIXED, SECONDS_PER_SHOT, MARGIN = 2.0, 0.35e-3, 1.5
CHANNEL = 'ibm_quantum_platform'
SAMPLER_CLASSES = {'primary': 'qiskit_ibm_runtime.SamplerV2',
                   'fallback': 'qiskit_ibm_runtime.executor_sampler.Sampler (client-side)'}
LOOKED_ARMS_STAGE2 = ('M', 'T')               # SPEC 5: the looked arms dropped by a poor repeat agreement
FALLBACK_OMITTED_ARMS = ('I',)                # SPEC amendment 8: the idle controls are left out under the fallback
FALLBACK_OMITTED_REASON = ('the fallback (client-side) sampler cannot build the idle controls with randomised gates '
                           'as installed; under the fallback they are left out of the job (SPEC amendment 8: a '
                           'pre-registered consequence, not a deviation)')
LOCAL_FALLBACK_MAX_SHOTS = 64                 # see LOCAL_FALLBACK_NOTE
# first-contact review, finding 11: the cause is in qiskit-aer 0.18.2, not in qiskit-ibm-runtime, and only in local
# mode.  A circuit with no two-qubit gate gives the client-side sampler a randomised template with no parameters;
# Aer's SamplerV2 then runs it once for the whole array of randomisations and returns zeros for the others.
LOCAL_FALLBACK_NOTE = ('in local mode, qiskit-aer 0.18.2\'s SamplerV2 runs a circuit without parameters once for a '
                       'whole array of randomisations and returns all bits 0 for the others; with gate randomisation '
                       'on, the client-side sampler gives every circuit with no two-qubit gate such a template (one '
                       'randomisation per 64 shots), so those circuits come back wrong above 64 shots, while circuits '
                       'with a two-qubit gate come back right. This is not code the service runs. A local rehearsal '
                       'with the fallback is therefore limited to 64 shots per layout (one randomisation)')
FALLBACK_PREP_NOTE = ('the fallback (client-side) sampler prepares the job on this computer AFTER the pending marker '
                      'is written and before anything is sent; this takes minutes (a reviewer measured 209 s and a '
                      '50.5 MB request for Stage 1 on FakeMarrakesh). Do not interrupt it: an interruption leaves the '
                      'marker, which then needs resolve-pending')
FALLBACK_NO_TWIRL_REFUSAL = ('the fallback (client-side) sampler cannot carry a job with gate randomisation off as '
                             'installed (every circuit fails client-side: "ALAP schedule runs on physical circuits '
                             'only"), so this stage is not sent with it (SPEC amendment 8)')
FORBIDDEN_OPS = ('if_else', 'while_loop', 'for_loop', 'switch_case', 'box', 'reset')
# SPEC 11.5 (runner-guards review, finding 3): variables that redirect the service, its catalogue (the plan check
# reads the plan from IBM's Global Catalog and Global Search through ibm_cloud_sdk_core), its sign-in (IAM_URL sends
# the API key elsewhere) or its network path.  Names ending in '_' are prefixes (families); the others are exact.
# SPEC 12.12 (runner re-attack, finding 6): SSLKEYLOGFILE does not redirect anything, but urllib3 (util/ssl_.py)
# reads it even under -I and writes the TLS session keys of every connection to that file, which with a capture of
# the traffic reveals the API key and the instance in the requests.
ENV_REFUSED = ('QISKIT_IBM_', 'QISKIT_FUNCTIONS_', 'GLOBAL_SEARCH_', 'GLOBAL_CATALOG_', 'IAM_URL',
               'IBM_CREDENTIALS_FILE', 'VCAP_SERVICES', 'REQUESTS_CA_BUNDLE', 'CURL_CA_BUNDLE', 'SSL_CERT_FILE',
               'SSL_CERT_DIR', 'QE_CUSTOM_CLIENT_APP_HEADER', 'SSLKEYLOGFILE',
               # SPEC 13.7: these act even under -I (the dynamic loader, OpenSSL's providers and engines, glibc's iconv)
               'LD_PRELOAD', 'LD_LIBRARY_PATH', 'LD_AUDIT', 'OPENSSL_CONF', 'OPENSSL_MODULES', 'OPENSSL_ENGINES',
               'GCONV_PATH')
# the proxy variables are read in any case (urllib's getproxies_environment lower-cases every name)
ENV_REFUSED_ANY_CASE = ('http_proxy', 'https_proxy', 'all_proxy')
CREDENTIALS_FILE = 'ibm-credentials.env'      # ibm_cloud_sdk_core reads it from the working folder and the home folder
USAGE_REMAINING_KEY = 'usage_remaining_seconds'   # QiskitRuntimeService.usage() in 0.51.0 (computed from the limit)
STAGE0_USAGE_WARN = 1.5                        # Stage 0's usage above this times its estimate gets a plain warning
# SPEC 11.11: the stored study files the pre-registration quotes; their sha256 goes into the parameter file, so that
# the gate fails when one of them changes.  Exact names, and glob families (sorted).
EVIDENCE_FILES = ('rehearsal/passrates/study.json', 'rehearsal/passrates/tables.txt',
                  'rehearsal/stage0_agreement_lines.json', 'checks/thrown_away_output.json',
                  'checks/thrown_away_output.txt', 'checks/predictions_independent_output.json',
                  # round 2 (DESIGN_FINAL R18): the study of the check of a line, and the whole-path rehearsal with
                  # planted readout faults
                  'rehearsal/checkstudy/study.json', 'rehearsal/checkstudy/study.txt',
                  'rehearsal/faultpath/summary.json', 'rehearsal/faultpath/summary.txt',
                  # judgement B6 of attack round 1: the two independent checkers of the package
                  'checks/export_independent.py', 'checks/predictions_independent.py')
# judgement B6: the folders of round 2's stored studies hold only the files the study writes (named above); any other
# file there is flagged by the gate and by verify.sh
STUDY_FOLDERS = ('rehearsal/checkstudy', 'rehearsal/faultpath')
EVIDENCE_GLOBS = ('rehearsal/z3/*', 'rehearsal/summary_*',
                  # SPEC 13.13: the per-snapshot files the summaries are collected from
                  'rehearsal/*/*/stage*_exact.json', 'rehearsal/*/*/stage*_table.txt')
HW_ITSELF = 'hardware_run/ itself'             # SPEC 11.2: how a session in hardware_run/ itself is named
FRAMING = ('device test: every outcome on a perfect device is fixed by the circuit and computed beforehand; '
           'this runner sends exactly the exported circuits and compares counts with those outcomes')
MASK = 'crn:<masked>'
CRN_RE = re.compile(r'crn:[^\s\'"<>,;()\[\]{}]*', re.I)
# a URL-encoded CRN, as the library prints the active instance in its usage-limit warnings
# (quote(active_instance, safe='') in a quantum.cloud.ibm.com/instances/ link; first-contact review, finding 9)
CRN_URL_RE = re.compile(r'crn%3A[^\s\'"<>,;()\[\]{}]*', re.I)
SECRET_PART_MIN = 8                           # parts of the pinned CRN this long or longer are masked on their own
# SPEC 11.1: the deviation kinds that mean "a file the job was judged by changed since the job was sent".  A run
# with one of them is "changed": it never writes result.json / result.txt, its session record is not final, and
# a record that is not final unlocks nothing.
# SPEC 12.2: 'files_differ_from_first_job' (the job was sent under other files than the folder's first job) is a
# change kind too: such a run is never final and opens nothing.
CHANGE_KINDS = ('code_changed', 'predictions_changed', 'parameters_changed', 'preregistration_changed',
                'files_differ_from_first_job')
# SPEC 11.3: the end states of a job without results; after a primary job ended in one of ENDED_OPENS_FALLBACK the
# fallback sampler is allowed as after a refusal (CANCELLED frees the stage but does not open the fallback).
# SPEC 12.12: a job counts as ended only when the first word of its status is exactly one of these.
ENDED_STATUSES = ('ERROR', 'CANCELLED', 'FAILED')
ENDED_OPENS_FALLBACK = ('ERROR', 'FAILED')
# SPEC 11.4: the only answers of the service that count as "the job was refused"
REFUSED_STATUS_CODES = (400, 422)
# SPEC 12.12 (runner re-attack, finding 13): a failure counts as raised by the library before anything was sent only
# for these classes, matched by class name AND module (a class of the same name elsewhere does not count), and for
# every class of samplomatic.exceptions (the client-side preparation library).  The modules are those of the pinned
# versions (qiskit-ibm-runtime 0.51.0, pydantic-core 2.50.2, qiskit 2.6.1, samplomatic 0.21.0).
CLIENT_FAILURE_CLASSES = (('IBMInputValueError', 'qiskit_ibm_runtime.exceptions'),
                          ('ValidationError', 'pydantic_core._pydantic_core'),
                          ('TranspilerError', 'qiskit.transpiler.exceptions'))
CLIENT_FAILURE_MODULES = ('samplomatic.exceptions',)
# SPEC 12.5: every look at the account's job list covers jobs created since ten minutes before the marker (a job that
# the service dates earlier than this computer's clock, or a list that lags behind, is not missed as easily as with
# one minute); 'resolve-pending --none' is refused until one minute has passed since the marker; the look at fetch
# covers each entry's window up to ten minutes after the entry's own time.
JOB_LIST_MARGIN_S = 600
NONE_MIN_AGE_S = 60
# SPEC 13.11 and 14.4: resolve-pending --id asks a second yes for a job created later than this after the marker (or
# earlier than JOB_LIST_MARGIN_S before it)
RESOLVE_ID_MAX_AFTER_S = 900
# SPEC 14.1: the deviation kinds that follow the account's job list; relabel() computes them again for every analysed
# stage whenever validate, analyze-stage<K> or look-again runs (with the carried 'unlocked_by' lines that hold them)
JOB_LIST_KINDS = ('orphan_job', 'unrecorded_job', 'job_list_unread', 'clock_differs', 'clock_not_synchronised')
# Attack round 1, A1: a job that returned a result counts (R10), whatever list of the session its record lies in.  A
# record under one of FREED_KEYS (the lists whose records do not hold the stage's job; each with the plain name a
# message gives it) that holds one of RESULT_FIELDS
# is such a job: its stage is never sent again in that folder (returned_result_problems), and every result of the folder
# carries the deviation of kind RETURNED_RESULT_KIND, computed again from the present records like those of the job list
FREED_KEYS = (('ended_stage%d', 'a job that ended without results'), ('refused_stage%d', 'a refused submission'),
              ('wrongly_recorded_stage%d', 'a job recorded by hand and found not to be this submission\'s'),
              # check round 2, R6: every list of the session file that can hold a record of a submission of a stage
              # (submission_records knows them), so the lists of cleared and not-sent submissions too
              ('cleared_pending_stage%d', 'a pending submission cleared with resolve-pending --none'),
              ('not_sent_stage%d', 'a submission that was not sent'))
RESULT_FIELDS = ('counts_sha256', 'counts_file', 'raw_result_sha256', 'raw_result_file', 'fetched_utc', 'counts_refused')
RETURNED_RESULT_KIND = 'returned_result_freed'
RECOMPUTED_KINDS = JOB_LIST_KINDS + (RETURNED_RESULT_KIND,)
# Attack round 1, A1 (ii): files of stage<k>/ that only a job that returned a result leaves there
RESULT_FILE_GLOBS = ('raw_result*.json', 'counts*.json', 'result*.json')
# SPEC 15.1: the question put to the system before every confirmation screen ('yes' means synchronised; anything else,
# a missing tool or a failure means "not known to be synchronised"), and the largest difference between a job's creation
# time at the service and the time this computer recorded for sending it that is not a deviation
CLOCK_QUERY = ('timedatectl', 'show', '-p', 'NTPSynchronized', '--value')
CLOCK_TOLERANCE_S = 300
# SPEC 12.8: the "sent late" limits
LATE_STAGE0_DAYS = 14                         # Stage 0 after the adoption date of the pre-registration
LATE_NEXT_STAGE_DAYS = 7                      # a later stage after the stage before it was fetched
UTC_RE = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z')
# the launcher in the package folder (it starts the pinned Python with -I -B): every command the runner tells the
# user to type is printed in this form (instructions dry run, finding 9)
LAUNCHER = 'bash su3.sh'
LAUNCHER_FILE = 'su3.sh'                      # SPEC 13.2: pinned in the parameter file and among a folder's files
# SPEC 13.3: how the lines of an export were chosen, recorded in every index file (key lines_chosen_by)
CHOSEN_RANKING, CHOSEN_HAND = 'ranking', 'hand (deviation)'
CHOSEN_BLOCK = {CHOSEN_RANKING: 'ranking', CHOSEN_HAND: 'by hand (a deviation)'}
# SPEC 12.9: the parameter block, its first and last lines, and the derived file beside the parameter file
BLOCK_BEGIN, BLOCK_END = 'BEGIN PARAMETER BLOCK', 'END PARAMETER BLOCK'
BLOCK_NAME = 'parameter_block.txt'
# SPEC 12.9: sentences of the draft's Section 11 that an adopted text may not hold any more (compared with every run
# of white space, line breaks included, read as one space).  Round 2 (stage RUN-3b): the draft of round 2 marks every
# place still to be filled with a token that begins '[[TO FILL BEFORE ADOPTION'; an adopted text that still holds one
# is refused too (SPEC 19.4: such a text is not ready to adopt)
DRAFT_SENTENCES = ('Backend: none yet', 'not yet computed', '[[TO FILL BEFORE ADOPTION')
# judgement B7 of attack round 1: the token's words are looked for in any case and with backslash escapes removed, in
# the pre-registration and in these documents of the package as well (a document that is not there holds none)
FILL_TOKEN_WORDS = 'to fill before adoption'
FILL_TOKEN_DOCS = ('SPEC.md', 'DECISIONS.md', 'README_RUN.md', 'README.md')


def fill_token_left(text):
    """True when text holds the words of the token of a place still to be filled (judgement B7): compared in lower
    case, with every backslash removed and every run of white space (line breaks included) read as one space."""
    return FILL_TOKEN_WORDS in ' '.join(str(text).replace('\\', '').split()).lower()

# 'main': the test hook of main_problem (SPEC 13.2): the file the tests declare as the program Python was started on;
# 'clock_query': the test hook of clock_state (SPEC 15.1): a function that returns the system's answer in place of it;
# 'today': the test hook of today_utc (round 2, BC8): a function that returns the UTC date in place of the clock's
_STATE = {'repo': REPO, 'service_factory': None, 'secrets': set(), 'pending_marker': None, 'flags': None, 'main': None,
          'clock_query': None, 'today': None}


# ================================================================================================
# masking: no account identifier ever reaches the console or a file other than the session file
# ================================================================================================
def add_secret(v, parts=True):
    """Mask v from now on, with its URL-encoded forms; for a CRN (parts=True) also every part of it of
    SECRET_PART_MIN or more characters (split on ':' and '/'), so that the account id or the instance id alone is
    masked too (runner-guards review, finding 11).  The API key is added with parts=False: it is masked whole."""
    v = str(v or '')
    if not v:
        return
    forms = {v, urllib.parse.quote(v, safe=''), urllib.parse.quote(v)}
    if parts:
        forms.update(p for p in re.split(r'[:/]', v) if len(p) >= SECRET_PART_MIN)
    _STATE['secrets'].update(f for f in forms if f)


def mask(obj):
    # whole CRNs first (plain and URL-encoded), then the known secrets and their parts: a part replaced first would
    # cut a CRN in two, and the pattern would then stop at the '<' of the inserted mask
    s = CRN_URL_RE.sub(MASK, CRN_RE.sub(MASK, str(obj)))
    for v in sorted(_STATE['secrets'], key=len, reverse=True):
        if v:
            s = s.replace(v, MASK)
    return s


class _MaskingStream:
    """Line-buffered filter in front of a text stream: every line goes through mask()."""

    def __init__(self, raw):
        self._raw, self._buf = raw, ''

    def write(self, s):
        self._buf += str(s)
        if '\n' in self._buf:
            head, self._buf = self._buf.rsplit('\n', 1)
            self._raw.write(mask(head + '\n'))
        return len(s)

    def flush(self):
        if self._buf:
            self._raw.write(mask(self._buf))
            self._buf = ''
        self._raw.flush()

    def isatty(self):
        return bool(getattr(self._raw, 'isatty', lambda: False)())

    def __getattr__(self, name):
        return getattr(self._raw, name)


def _stream_handlers():
    """Every logging.StreamHandler on the root logger and on every logger that exists now (qiskit_ibm_runtime's
    loggers among them, when it is imported), each once."""
    import logging
    loggers = [logging.getLogger()] + [lg for lg in list(logging.Logger.manager.loggerDict.values())
                                       if isinstance(lg, logging.Logger)]
    out, seen = [], set()
    for lg in loggers:
        for h in list(getattr(lg, 'handlers', [])):
            if isinstance(h, logging.StreamHandler) and id(h) not in seen:
                seen.add(id(h))
                out.append(h)
    return out


def _install_masks():
    """Put masking streams in front of stdout and stderr, and re-point every logging.StreamHandler whose stream is
    the real stdout or stderr to a masking stream in front of that same stream, so that a library's log lines are
    masked whatever was imported first.  Returns what _restore_masks needs."""
    old = sys.stdout, sys.stderr
    if not isinstance(sys.stdout, _MaskingStream):
        sys.stdout = _MaskingStream(sys.stdout)
    if not isinstance(sys.stderr, _MaskingStream):
        sys.stderr = _MaskingStream(sys.stderr)
    masked = {}                    # id(real stream) -> its masking stream
    for real, m in ((old[0], sys.stdout), (old[1], sys.stderr)):
        if not isinstance(real, _MaskingStream):
            masked.setdefault(id(real), m)
    for real in (sys.__stdout__, sys.__stderr__):
        if real is not None and id(real) not in masked:
            masked[id(real)] = _MaskingStream(real)
    repointed = []
    for h in _stream_handlers():
        st = getattr(h, 'stream', None)
        if st is not None and id(st) in masked:
            h.acquire()
            try:
                h.stream = masked[id(st)]
            finally:
                h.release()
            repointed.append((h, st))
    return old[0], old[1], repointed


def _restore_masks(old):
    for h, st in old[2] if len(old) > 2 else ():
        h.acquire()
        try:
            m = h.stream
            if isinstance(m, _MaskingStream):
                m.flush()
            h.stream = st
        finally:
            h.release()
    for st in (sys.stdout, sys.stderr):
        if isinstance(st, _MaskingStream):
            st.flush()
    sys.stdout, sys.stderr = old[0], old[1]


def say(*parts):
    print(mask(' '.join(str(p) for p in parts)))


def refuse(msg):
    raise SystemExit(mask(msg))


class NotThisJob(SystemExit):
    """SPEC 15.4: a refusal of counts_from_result because the result is not this job's (another number of results,
    other registers); a refusal like any other, which fetch also reads for a job recorded by hand."""

    def __init__(self, msg):
        super().__init__(mask(msg))


# ================================================================================================
# paths, hashing, session
# ================================================================================================
def repo():
    return Path(_STATE['repo'])


def hw_root():
    return repo() / 'hardware_run'


def prereg_path():
    return repo() / 'preregistration' / PREREG_NAME


def params_path():
    return repo() / 'preregistration' / PARAMS_NAME


def predictions_dir():
    return repo() / 'predictions'


def code_dir():
    return repo() / 'code'


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def today_utc():
    """Today's UTC date (SPEC 13.6), or what the test hook _STATE['today'] returns (round 2, BC8: the tests set the
    date themselves, so that none depends on the day it runs)."""
    f = _STATE.get('today')
    return f() if f is not None else datetime.datetime.now(datetime.timezone.utc).date()


def utc():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def under(path, root):
    p, r = Path(path).resolve(), Path(root).resolve()
    return p == r or r in p.parents


def load_session(wd):
    f = Path(wd) / SESSION
    s = json.loads(f.read_text()) if f.exists() else {}
    if s.get('instance'):
        add_secret(s['instance'])
    return s


def write_atomic(path, data, private=False):
    """SPEC 15.2: every file the runner writes goes through here: a temporary file in the same folder, flushed to the
    disk, then moved into place with os.replace, so that a file is either as before or wholly new, never half written.
    data: bytes, or text written as UTF-8.  The file gets the usual permissions (as open() would give it), or, with
    private (the session file), those of the temporary file: readable by its owner only."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + '.', suffix='.tmp')
    try:
        if not private:
            os.chmod(tmp, 0o666 & ~_UMASK)
        with os.fdopen(fd, 'wb') as out:
            out.write(data if isinstance(data, bytes) else data.encode('utf-8'))
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def save_session(wd, s):
    """The session file (it holds the instance, so it is not masked)."""
    write_atomic(Path(wd) / SESSION, json.dumps(s, indent=1, default=str), private=True)


def write_json(path, obj):
    """Every file but the session file: the text is masked before it is written."""
    write_atomic(path, mask(json.dumps(obj, indent=1, sort_keys=True, default=str, allow_nan=False)) + '\n')


def write_text(path, text):
    write_atomic(path, mask(text))


# ================================================================================================
# the record of the looks (judgement B2 of attack round 1, R3 and R15): append-only, under hardware_run/looks/
# ================================================================================================
LOOKS_DIR_NAME = 'looks'
LOOK_KINDS = ('lines', 'export')
_LOOK_NAME_RE = re.compile(r'^(lines|export)-(\d{8}T\d{6}Z)(?:-(\d+))?\.json$')


def looks_dir():
    return hw_root() / LOOKS_DIR_NAME


def write_new(folder, stem, data):
    """Write data into folder/<stem>.json, or <stem>-2.json, -3, ... when that name is taken: a new file every time,
    never an existing one replaced (the temporary file is linked to its name, which fails when the name exists).
    Returns the path."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix='.%s.' % stem, suffix='.tmp')
    try:
        os.chmod(tmp, 0o666 & ~_UMASK)
        with os.fdopen(fd, 'wb') as out:
            out.write(data if isinstance(data, bytes) else data.encode('utf-8'))
            out.flush()
            os.fsync(out.fileno())
        n = 1
        while True:
            p = folder / ('%s%s.json' % (stem, '' if n == 1 else '-%d' % n))
            try:
                os.link(tmp, p)
                return p
            except FileExistsError:
                n += 1
    finally:
        Path(tmp).unlink(missing_ok=True)


def record_look(wd, kind, doc):
    """Judgement B2: every 'lines --backend' (kind 'lines', the ranking or the pinned export's lines with the day's
    calibration, or the refusal the ranking printed) and every 'export-isa --backend' (kind 'export', its time and
    index hashes) writes a new file hardware_run/looks/<kind>-<UTC>.json, never overwritten, and the folder's session
    lists it with its sha256.  The record is made by the runner itself, before anything else is written, and also when
    the ranking refuses.  A rehearsal never comes here (lines --fake, export-isa --fake and rehearse do not write under
    hardware_run/).  Check round 2, R9: lines --backend comes here before it prints anything of the ranking or of the
    day's calibration; R7: under an adopted text the two git commands that commit the record are printed with it."""
    if kind not in LOOK_KINDS:
        raise ValueError(kind)
    try:
        status = read_prereg().get('status')
    except Exception as e:        # noqa: BLE001 -- the record is still made
        status = 'not read (%s)' % type(e).__name__
    body = dict(doc, look=kind, recorded_utc=utc(), preregistration_status=status, folder=rel_path(wd),
                note='a look recorded by the runner (judgement B2 of attack round 1): never overwritten; the looks '
                     'made before adoption are committed with the adopted pre-registration and copied into its '
                     'Section 11')
    try:
        text = json.dumps(body, indent=1, sort_keys=True, default=str, allow_nan=False)
    except ValueError:             # a number that is not finite: kept as written rather than lose the record
        text = json.dumps(body, indent=1, sort_keys=True, default=str)
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    p = write_new(looks_dir(), '%s-%s' % (kind, stamp), mask(text) + '\n')
    s = load_session(wd)
    s.setdefault('looks', []).append(dict(file=rel_path(p), sha256=sha256_file(p)))
    save_session(wd, s)
    say('this look is recorded in %s (a new file; the record of the looks is never overwritten)' % rel_path(p))
    if status == 'ADOPTED':
        # check round 2, R7: once the text is adopted the gate wants every record of a look committed; said at once
        add, commit = look_commit_commands(rel_path(p))
        say('the pre-registration is adopted, so this record is to be committed before a submission (the gate refuses '
            'a submission while a record of a look is not committed). In the package folder, run:')
        say('  ' + add)
        say('  ' + commit)
    return p


# check round 2, R7: the message of the commit that holds the record of a look made after adoption
LOOK_COMMIT_MESSAGE = 'Round 2: the record of a look made after adoption'


def look_commit_commands(rel):
    """Check round 2, R7: the two git commands, typed in the package folder, that commit the record rel of a look made
    after adoption; the second commits that file alone, whatever else is staged."""
    q = shlex.quote(str(rel))
    return 'git add -- %s' % q, 'git commit -m "%s" -- %s' % (LOOK_COMMIT_MESSAGE, q)


def git_can_restore(path):
    """Check round 2, R7: True when the index of this package's git repository holds the file path, so that
    'git checkout -- <path>' puts it back; False when it does not, or when git cannot be asked."""
    top = git_toplevel(repo())
    if top is None or top != repo().resolve():
        return False
    try:
        rel = Path(path).resolve().relative_to(top).as_posix()
        return _git(top, 'ls-files', '--error-unmatch', '--', rel).returncode == 0
    except (ValueError, OSError, subprocess.SubprocessError):
        return False


def read_looks():
    """[(path, doc or None, problem or None)] of every file in hardware_run/looks/, in the order they were made (the time
    in the name, then the number added to a name already taken; other files last)."""
    d = looks_dir()
    out = []
    if not d.is_dir():
        return out
    def _order(x):                # the time in the name, then the number added to a name already taken
        m = _LOOK_NAME_RE.match(x.name)
        return (m.group(2), int(m.group(3) or 1), m.group(1)) if m else ('~', 0, x.name)
    for p in sorted(d.iterdir(), key=_order):
        if p.name.startswith('.') and p.name.endswith('.tmp'):
            continue
        if not p.is_file() or p.is_symlink() or not _LOOK_NAME_RE.match(p.name):
            out.append((p, None, 'it is not a record the runner writes'))
            continue
        try:
            out.append((p, json.loads(p.read_text()), None))
        except (OSError, ValueError) as e:
            out.append((p, None, 'it cannot be read (%s)' % type(e).__name__))
    return out


def look_text(p, doc):
    """One line for the listing of the looks (check-prereg and status)."""
    if doc is None:
        return '%s: cannot be read' % rel_path(p)
    head = '%s  %s  %s, text %s' % (rel_path(p), doc.get('recorded_utc'), doc.get('look'),
                                     doc.get('preregistration_status'))
    if doc.get('look') == 'export':
        return '%s: export of %s (%s) on %s; index sha256 %s' % (
            head, doc.get('backend'), doc.get('chosen_by'), _lines_text(doc.get('lines') or {}),
            ', '.join('Stage %s %s' % (k, v) for k, v in sorted((doc.get('index_sha256') or {}).items())))
    if doc.get('refused'):
        return '%s: %s, refused: %s' % (head, doc.get('backend'), doc['refused'])
    return '%s: %s, lines %s (%s)' % (head, doc.get('backend'), _lines_text(doc.get('lines') or {}),
                                      doc.get('chosen_by'))


def say_looks():
    """check-prereg and status: every recorded look, for Section 11 of the pre-registration."""
    looks = read_looks()
    say('looks recorded in hardware_run/%s/ (%d; the looks before adoption go into Section 11):' % (
        LOOKS_DIR_NAME, len(looks)))
    for p, doc, prob in looks:
        say('  ' + (look_text(p, doc) if prob is None else '%s: %s' % (rel_path(p), prob)))


def table_mismatch():
    """Judgement B2 (4) of attack round 1 and check round 2, R10: None when the table file of hardware_run/ (the table
    Section 11 quotes) is not there, or was computed from hardware_run/lines.json as it is; else a pair: the sha256 of
    the lines.json it was computed from (None when the file does not say), and 'missing' or 'sha256 <hex>' for the
    lines.json in place.  Nothing else of the table file is read."""
    pj, lj = hw_root() / 'passrate_pairs.json', hw_root() / 'lines.json'
    if not pj.exists():
        return None
    try:
        want = json.loads(pj.read_text()).get('lines_file_sha256')
    except (OSError, ValueError, AttributeError):
        want = None
    have = sha256_file(lj) if lj.is_file() else None
    if want is None or want != have:
        return want, 'missing' if have is None else 'sha256 %s' % have
    return None


def table_way_back():
    """Check round 2, R10: the way back from a table that no longer belongs to hardware_run/lines.json once the text is
    adopted, in the same words in the gate's message and in predict-passrate's refusal."""
    return ('line 3 of the pre-registration back to "Status: DRAFT", then %s, the new table into Section 11, and the '
            'text adopted again, with both adoptions recorded in Section 11' % cmd('predict-passrate'))


def look_problems(wd, adopted):
    """Judgement B2, for the gate: (1) every look that a session file lists is there, unchanged (check round 2, R8: the
    session of the folder wd and every other session file under hardware_run/ that can be read; R7: for a record that
    is gone the message advises git checkout only when git holds the file); (2) every file in hardware_run/looks/ is a
    record the runner writes; (3) once the text is adopted, every record there is committed and unchanged (R7: a look
    made after adoption too, which lines --backend says at once; one commit lifts it); (4) once the text is adopted,
    the table file of hardware_run/ (the table Section 11 quotes) was computed from hardware_run/lines.json as it is
    (table_mismatch)."""
    out = []
    here = Path(wd).resolve()
    sessions = [(None, load_session(wd) if (Path(wd) / SESSION).exists() else {})]
    for folder, name, s2 in _hw_sessions():
        try:
            other = folder.resolve() != here
        except OSError:
            other = True
        if other and s2 is not None:          # a session that cannot be read lists nothing here (handled elsewhere)
            sessions.append((name, s2))
    seen = set()
    for name, s in sessions:
        listed = s.get('looks')
        for e in listed if isinstance(listed, list) else []:
            if not isinstance(e, dict) or (e.get('file'), e.get('sha256')) in seen:
                continue                      # a copy of a folder lists the same record: named once
            seen.add((e.get('file'), e.get('sha256')))
            what = '%s%s' % (e.get('file'), '' if name is None else ' (listed by the session file of %s)' % _hw_shown(name))
            p = repo() / str(e.get('file'))
            if not p.is_file():
                if git_can_restore(p):
                    out.append('the record of a look, %s, is gone: the record of the looks is append-only (restore it with '
                               'git checkout -- %s, or show this to Claude)' % (what, e.get('file')))
                else:
                    out.append('the record of a look, %s, is gone: the record of the looks is append-only, and this '
                               'record was lost before it was committed, so git cannot restore it. Show this to Claude'
                               % what)
            elif sha256_file(p) != e.get('sha256'):
                out.append('the record of a look, %s, was changed after it was written: the record of the looks is '
                           'append-only (show this to Claude)' % what)
    for p, doc, prob in read_looks():
        if prob is not None:
            out.append('%s: %s; hardware_run/%s/ holds only the records of the looks' % (rel_path(p), prob,
                                                                                         LOOKS_DIR_NAME))
        elif adopted:
            commit, why = git_file_state(p)
            if not why:
                continue
            if doc.get('preregistration_status') != 'ADOPTED':
                out.append('%s, a look made before adoption, is not committed with the adopted text (%s): commit it '
                           'with the pre-registration' % (rel_path(p), why))
            elif commit:
                # check round 2, R7: committed, and then changed
                out.append('%s, a look made after adoption, is not as it was committed (%s): restore it with git '
                           'checkout -- %s, or show this to Claude' % (rel_path(p), why, rel_path(p)))
            else:
                add, com = look_commit_commands(rel_path(p))
                out.append('%s, a look made after adoption, is not committed (%s): every record of a look is committed '
                           'before a submission. In the package folder, run: %s and then: %s' % (
                               rel_path(p), why, add, com))
    if adopted:
        bad = table_mismatch()
        if bad:
            out.append('hardware_run/passrate_pairs.json, the table that Section 11 quotes, was computed from a '
                       'hardware_run/lines.json with sha256 %s, and hardware_run/lines.json is %s: the table no '
                       'longer belongs to the calibration committed with the text. The way back: %s. Show this to '
                       'Claude' % (bad[0], bad[1], table_way_back()))
    return out


def _job(s, k):
    return s.get('job_stage%d' % k)


def _pending(s, k):
    return s.get('job_stage%d_pending' % k)


def _ended(s, k):
    return s.get('ended_stage%d' % k) or []


_USED_KEYS = (('job_stage%d', 'job'), ('job_stage%d_pending', 'pending marker'), ('ended_stage%d', 'ended job'),
              ('refused_stage%d', 'refused submission'), ('cleared_pending_stage%d', 'cleared marker'),
              ('not_sent_stage%d', 'not-sent submission'))


def folder_used(s):
    """SPEC 13.10: the records of a submission this folder holds (['a Stage 0 refused submission', ...]): a job, a
    marker, an ended, refused, not-sent or cleared entry, or the files of its first job.  Once there is one, the folder's
    instance, backend and lines stay as they are."""
    out = ['a Stage %d %s' % (k, what) for k in STAGES for key, what in _USED_KEYS if s.get(key % k)]
    return out + (['the files of its first job'] if s.get('folder_files') else [])


def _status_word(status):
    """'ERROR' from 'ERROR', 'JobStatus.ERROR' or 'error'; the last dotted part, upper case."""
    return str(status).rsplit('.', 1)[-1].strip().upper()


def _shown_folder(wd):
    """SPEC 13.8: a folder as a record names it: relative to the package, or only 'outside the package folder'."""
    return rel_path(wd) if under(wd, repo()) else 'outside the package folder'


def cmd(text, wd=None):
    """Every runner command the runner prints, as the user types it: through the launcher su3.sh, which changes to the
    package folder.  SPEC 14.6: a work folder wd other than hardware_run/ itself is given as --workdir relative to the
    package folder (so no record holds an absolute path, SPEC 13.8), quoted for the shell when it needs quoting."""
    try:
        default = wd is None or Path(wd).resolve() == hw_root().resolve()
    except OSError:
        default = False
    return '%s %s%s' % (LAUNCHER, text, '' if default else ' --workdir ' + shlex.quote(rel_path(wd)))


def rel_path(p, base=None):
    """SPEC 12.3: a path as a record holds it, never absolute: relative to the package folder when it lies there,
    else relative to base (the work folder of a rehearsal) when it lies there, else relative to the package folder
    with '..' parts (only an export or a rehearsal outside the package gets such a path; no device record does)."""
    p = Path(p).resolve()
    for b in (repo(), base):
        if b is None:
            continue
        b = Path(b).resolve()
        if p == b or b in p.parents:
            return p.relative_to(b).as_posix() or '.'
    return Path(os.path.relpath(p, repo().resolve())).as_posix()


def pending_help(k, wd, started, backend=None, job_id=None):
    """What to type after a submission whose sending is not recorded (SPEC 11.4, 11.6 and 12.5)."""
    if job_id:
        return ('run: %s, then %s' % (cmd('resolve-pending --stage %d --id %s' % (k, job_id), wd),
                                      cmd('fetch --stage %d' % k, wd)))
    return ('look in your account\'s job list for a job on %s created near %s UTC. If there is one, run: %s, then %s. '
            'If there is none, wait until one minute has passed since %s UTC and run: %s' % (
                backend or 'the backend', started, cmd('resolve-pending --stage %d --id <its id>' % k, wd),
                cmd('fetch --stage %d' % k, wd), started,
                cmd('resolve-pending --stage %d --none' % k, wd)))


def wrong_with_result(s, k):
    """The records of wrongly_recorded_stage<k> that hold a stored result (attack round 1, A2: while there is one,
    resolve-pending --none is refused for the stage's marker)."""
    return [r for r in (s or {}).get('wrongly_recorded_stage%d' % k) or [] if _holds_result(r)]


def closed_after_wrong_help(k, wd, p, r):
    """Check round 2, R5 (b): what to do about the pending marker p of Stage k while wrongly_recorded_stage<k> holds a
    job r whose result was stored.  Removing the marker without a job is refused then (attack round 1, A2), so that
    command is not named: the stage is closed in this folder unless another job near the marker is the submission's."""
    return ('job %s, recorded by hand for this submission, was found by fetch not to be its job and returned a result, '
            'which is stored, so the marker stays and Stage %d is closed in this folder unless another job on %s in your '
            'account\'s job list, created near %s UTC, is this submission\'s. If there is one, run: %s, then %s. If '
            'there is none, show this message to Claude' % (
                r.get('id'), k, p.get('backend') or 'the backend', p.get('started_utc'),
                cmd('resolve-pending --stage %d --id <its id>' % k, wd), cmd('fetch --stage %d' % k, wd)))


# ================================================================================================
# environment and software
# ================================================================================================
def _env_refused(name):
    if name.lower() in ENV_REFUSED_ANY_CASE:
        return True
    return any(name.startswith(p) if p.endswith('_') else name == p for p in ENV_REFUSED)


def env_problems():
    """SPEC 11.5: the service is contacted only with none of ENV_REFUSED / ENV_REFUSED_ANY_CASE set and no
    ibm-credentials.env in the working folder or the home folder (ibm_cloud_sdk_core reads it from both)."""
    out = []
    bad = sorted(k for k in os.environ if _env_refused(k))
    if bad:
        out.append('environment variable(s) %s are set: the account is read only from the service\'s own account '
                   'file and the session file, never from the environment, and nothing may redirect the service, its '
                   'catalogue, its sign-in or its network path, record its TLS keys (SSLKEYLOGFILE), or load other code '
                   'into this program (LD_PRELOAD, LD_LIBRARY_PATH, LD_AUDIT, the OPENSSL_ variables, GCONV_PATH); unset '
                   'them and run the command again' % ', '.join(bad))
    for where, folder in (('working folder', Path.cwd), ('home folder', Path.home)):
        try:
            found = (folder() / CREDENTIALS_FILE).exists()
        except (OSError, RuntimeError, KeyError):
            found = False
        if found:
            out.append('a file %s lies in the %s (%s): the service\'s sign-in library reads account settings from '
                       'it; move it away' % (CREDENTIALS_FILE, where, folder()))
    return out


def interpreter_problems():
    """SPEC 11.5 (runner-guards review, finding 10): -I keeps PYTHONPATH and the user's site folder from putting other
    modules in front of the pinned ones; -B with no __pycache__ under code/ makes sure the code that runs is the
    source on disk (Python still reads a matching .pyc under -B).  _STATE['flags'] stands in for sys.flags only in
    tests that check the refusal itself."""
    out = []
    f = _STATE.get('flags') or sys.flags
    if not (f.isolated and f.dont_write_bytecode):
        out.append('Python was not started with -I and -B (start the runner as %s, which does both)'
                   % cmd('<command>'))
    d = code_dir()
    caches = sorted(p.relative_to(repo()).as_posix() for p in d.rglob('__pycache__')) if d.is_dir() else []
    if caches:
        out.append('a __pycache__ folder lies under code/ (%s): remove it; byte code there could run instead of the '
                   'committed source' % ', '.join(caches))
    mp = main_problem()
    if mp:
        out.append(mp)
    return out


def main_problem():
    """SPEC 13.2: None when the program Python was started on (sys.modules['__main__'].__file__) is this package's
    code/run_su3.py, else the problem.  A tripwire against mistakes (a changed launcher, python -c), not a defence: a
    program that imports the runner can change this check too.  _STATE['main'] stands in for that file only in tests."""
    f = _STATE.get('main') or getattr(sys.modules.get('__main__'), '__file__', None)
    try:
        ok = f is not None and Path(f).resolve() == (HERE / 'run_su3.py').resolve()
    except (OSError, TypeError):
        ok = False
    if ok:
        return None
    return ('Python was started on %s, not on this package\'s code/run_su3.py: start every command as %s' % (
        rel_path(f) if f else 'a program without a file (python -c or an interactive session)', cmd('<command>')))


def guard_runtime():
    """Every command that may contact the service, and check-prereg, starts here."""
    pr = interpreter_problems()
    if pr:
        refuse('REFUSED: ' + '; '.join(pr) + '. Nothing was sent')


def software_problems():
    got, want = MF.software_versions(), MF.PARAMS['software']
    return ['%s %s is installed, the parameters fix %s' % (k, got.get(k), v) for k, v in want.items()
            if got.get(k) != v]


def module_origin_problems():
    """SPEC 12.1 (runner re-attack, finding 1): every loaded module whose name begins 'su3', and run_su3 itself, must
    have been loaded from its own file <code folder>/<name>.py.  Python imports a package folder code/su3analysis/
    (or a compiled module su3analysis.cpython-*.so) in front of code/su3analysis.py, and such a module would run in
    place of the committed source; this finds it by the module's own __file__.  The code folder is the one this
    runner was loaded from (HERE, which is code/ of the package; the tests load the runner from the package and work
    on a copy of it, so the folder is not taken from _STATE['repo'])."""
    here = HERE.resolve()
    out = []

    def _shown(p):                # relative to the package this runner belongs to
        try:
            return Path(p).resolve().relative_to(here.parent).as_posix()
        except (OSError, ValueError):
            return str(p)
    me = Path(__file__)
    if me.name != 'run_su3.py' or me.resolve().parent != here:
        out.append('run_su3 was loaded from %s, not from its own file code/run_su3.py' % _shown(me))
    for name, m in sorted(list(sys.modules.items()), key=lambda kv: kv[0]):
        top = name.split('.')[0]
        if not (top.startswith('su3') or top == 'run_su3') or m is None:
            continue
        f = getattr(m, '__file__', None)
        want = here / (top + '.py')
        try:
            ok = '.' not in name and f is not None and Path(f).resolve() == want.resolve()
        except OSError:
            ok = False
        if not ok:
            out.append('the module %s was loaded from %s, not from its own file code/%s.py' % (
                name, _shown(f) if f else 'no file', top))
    return out


def guard_origin(what, modules=()):
    """Import the code modules the command will use (so that they are checked too), then refuse, with nothing
    written, when module_origin_problems finds a module that is not its own file."""
    import importlib
    for name in modules:
        importlib.import_module(name)
    mp = main_problem()                       # SPEC 13.2, for every caller of this guard
    if mp:
        refuse('REFUSED: %s. %s runs only when Python was started on that file, so nothing was computed, sent or '
               'written' % (mp, what))
    pr = module_origin_problems()
    if pr:
        refuse('REFUSED: %s. %s runs only on the code files themselves (SPEC 12.1), so nothing was computed or '
               'written. Remove what shadows the file (a folder or a compiled module of that name under code/) and run '
               'the command again' % ('; '.join(pr), what))


SUBMIT_MODULES = ('su3manifest', 'su3circuits', 'su3isa')     # what a submission computes its record with
FETCH_MODULES = ('su3manifest', 'su3analysis')                # the conversion of a result into counts
ANALYSIS_MODULES = ('su3manifest', 'su3quantities', 'su3models', 'su3analysis')


def guard_software(what):
    """SPEC 12.4 and 13.7: an analysis or a validation runs only under the pinned software, and with none of the
    refused environment variables set."""
    sw = env_problems() + software_problems()
    if sw:
        refuse('REFUSED: %s. %s runs only under the pinned software and with none of the refused environment variables '
               'set (SPEC 12.4 and 13.7), so nothing was computed or written. Run it with the pinned Python, as %s' % (
                   '; '.join(sw), what, cmd('<command>')))


# ================================================================================================
# git (plumbing only, as in the SU(2) runner)
# ================================================================================================
def _git_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env['GIT_NO_REPLACE_OBJECTS'] = '1'
    return env


def _git(where, *args, timeout=60):
    return subprocess.run(['git', '-C', str(where), *args], capture_output=True, timeout=timeout, env=_git_env())


def clock_state():
    """SPEC 15.1: {'synchronised': bool, 'answer': text, 'asked_utc'}: whether the system reports its clock as
    synchronised with network time (CLOCK_QUERY; only the answer 'yes' counts; a missing tool, a failure or any other
    answer is 'not known to be synchronised').  Run without a shell, with a short timeout and only PATH in its
    environment.  _STATE['clock_query'] (a function returning the answer's text) stands in for the call only in tests."""
    hook = _STATE.get('clock_query')
    try:
        if hook is not None:
            answer = str(hook())
        else:
            r = subprocess.run(list(CLOCK_QUERY), capture_output=True, timeout=10,
                               env={'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'LC_ALL': 'C'})
            answer = (r.stdout.decode('utf-8', 'replace').strip() if r.returncode == 0
                      else 'exit status %d' % r.returncode)
    except Exception as e:         # noqa: BLE001 -- the tool is missing or failed: not known to be synchronised
        answer = 'it could not be asked (%s)' % type(e).__name__
    return dict(synchronised=answer == 'yes', answer=answer[:200], asked_utc=utc())


def clock_row(state):
    """The confirmation screen's row for clock_state()'s answer (SPEC 15.1; SPEC 17.3: when the clock is not reported
    as synchronised, the row says to type no, and that a stage sent past it is labelled "NOT as pre-registered" even if
    the clock was right, since SPEC 16.2 labels every such submission)."""
    if state['synchronised']:
        return ('clock', 'this computer reports its clock as synchronised with network time (timedatectl)')
    return ('WARNING', 'clock: this computer does not report its clock as synchronised with network time (timedatectl '
                       'answered: %s); the runner\'s looks at the job list rely on the clock. Type no. A stage sent past '
                       'this warning is labelled "NOT as pre-registered" even if the clock was right; send it only once '
                       'timedatectl shows "System clock synchronized: yes"' % state['answer'])


def git_toplevel(path):
    try:
        r = _git(path if Path(path).is_dir() else Path(path).parent, 'rev-parse', '--show-toplevel')
    except (OSError, subprocess.SubprocessError):
        return None
    return Path(r.stdout.decode().strip()).resolve() if r.returncode == 0 else None


def git_file_state(path, data=None):
    """(commit, problem) for one file of this package's repository: tracked, a regular file, and
    byte-identical to its version in HEAD.  problem is None when it is committed and clean."""
    f = Path(path)
    if f.is_symlink():
        return None, 'it is a symbolic link'
    top = git_toplevel(repo())
    if top is None:
        return None, 'the package folder is not a git repository'
    if top != repo().resolve():
        return None, 'the package is inside the git repository at %s, not its own' % rel_path(top)
    try:
        rel = f.resolve().relative_to(top).as_posix()
    except ValueError:
        return None, 'it is outside the package repository'
    try:
        tracked = _git(top, 'ls-files', '--error-unmatch', '--', rel).returncode == 0
        last = _git(top, 'rev-list', '-1', 'HEAD', '--', rel)
        blob = _git(top, 'cat-file', 'blob', 'HEAD:%s' % rel)
    except (OSError, subprocess.SubprocessError) as e:
        return None, 'git could not be run (%s)' % type(e).__name__
    commit = last.stdout.decode().strip() if last.returncode == 0 else ''
    if not tracked:
        return None, 'it is not committed'
    if blob.returncode or not commit:
        return None, 'it is staged but not committed'
    if not f.exists():
        return commit, 'it is deleted from the working tree'
    if (f.read_bytes() if data is None else data) != blob.stdout:
        return commit, 'it differs from its version in HEAD'
    return commit, None


def symlink_problem(path):
    """SPEC 11.5 (runner-guards review, finding 13): the file and every folder between it and the package root must not
    be a symbolic link (git_file_state checks the file alone).  None, or the problem."""
    f = Path(path)
    root = repo()
    chain = [f]
    for p in f.parents:
        if p == root:
            break
        chain.append(p)
    else:
        return '%s is not inside the package folder' % f.name
    links = [p for p in chain if p.is_symlink()]
    if links:
        return '%s is or lies below a symbolic link (%s)' % (
            f.name, ', '.join(p.relative_to(root).as_posix() for p in links))
    return None


def git_tree_problems(folders=('code', 'predictions'), single=(LAUNCHER_FILE,)):
    """Every file under the folders (on disk or tracked) committed and clean; __pycache__ and .pyc skipped; and each
    file of single (SPEC 13.2: the launcher su3.sh), which must exist."""
    out = []
    top = git_toplevel(repo())
    if top is None or top != repo().resolve():
        return ['the package folder is not the top of its own git repository']
    files = set(single)
    for fo in folders:
        d = repo() / fo
        if d.exists():
            for p in d.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc':
                    files.add(p.resolve().relative_to(top).as_posix())
        r = _git(top, 'ls-files', '-z', '--', fo)
        files.update(x for x in r.stdout.decode().split('\0') if x)
    for rel in sorted(files):
        _c, why = git_file_state(top / rel)
        if why:
            out.append('%s: %s' % (rel, why))
    return out


def session_ignored_problem(wd):
    """The session file (and its temporary files) must be kept out of the repository by .gitignore."""
    top = git_toplevel(repo())
    if top is None:
        return 'the package folder is not a git repository, so nothing keeps %s out of it' % SESSION
    for name in (SESSION, SESSION + '.x.tmp'):
        p = (Path(wd) / name).resolve()
        try:
            rel = p.relative_to(top).as_posix()
        except ValueError:
            return 'the folder %s is outside the package repository' % _shown_folder(wd)
        r = _git(top, 'check-ignore', '-q', '--no-index', '--', rel)
        if r.returncode != 0:
            return ('%s is not ignored by git: add a .gitignore line such as "hardware_run/**/session.json*" '
                    'and commit it' % rel)
    return session_tracked_problem(top)


def session_tracked_problem(top=None):
    """SPEC 11.5 (runner-guards review, finding 6): the ignore patterns do not untrack a file.  A session file that
    git tracks (added with -f, or committed before the .gitignore line), or that the history holds, carries the CRN
    into the repository."""
    top = top or git_toplevel(repo())
    if top is None:
        return 'the package folder is not a git repository'
    try:
        hw = hw_root().resolve().relative_to(top).as_posix()
    except ValueError:
        return 'hardware_run/ is outside the package repository'
    try:
        r = _git(top, 'ls-files', '-z', '--', hw)
        h = _git(top, 'log', '--all', '--format=%H', '-1', '--', ':(glob)%s/**/%s*' % (hw, SESSION),
                 ':(glob)%s/%s*' % (hw, SESSION))
    except (OSError, subprocess.SubprocessError) as e:
        return 'git could not be run (%s)' % type(e).__name__
    tracked = sorted(x for x in r.stdout.decode(errors='replace').split('\0') if x
                     and Path(x).name.startswith(SESSION))
    if tracked:
        return ('git tracks the session file(s) %s, which hold the instance identifier: run git rm --cached on them '
                '(and consider the identifier exposed if it was ever pushed)' % ', '.join(tracked))
    if h.returncode == 0 and h.stdout.strip():
        return ('the git history holds a session file under hardware_run/ (commit %s), which holds an instance '
                'identifier: remove it from the history and consider that identifier exposed' % h.stdout.decode()[:12])
    return None


def head_commit():
    try:
        r = _git(repo(), 'rev-parse', '--verify', '-q', 'HEAD')
    except (OSError, subprocess.SubprocessError):
        return None
    h = r.stdout.decode().strip()
    return h if r.returncode == 0 and re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', h) else None


# ================================================================================================
# the parameter file
# ================================================================================================
def code_hashes():
    """SPEC 12.1: {path relative to code/: sha256} of every file below code/, of any kind and at any depth (so a
    package folder code/su3analysis/ or a compiled module beside su3analysis.py changes the hashes, not only the
    top-level .py files; the top-level files keep their plain names as keys).  A symbolic link is recorded as such
    (not followed), anything that is neither a file nor a folder as 'not a regular file', and a folder that cannot be
    listed as 'unreadable folder'.  __pycache__ folders are left out: the guarded commands refuse when one exists."""
    d = code_dir()
    out = {}
    if not d.is_dir():
        return out
    unreadable = []
    for root, dirs, files in os.walk(d, onerror=lambda e: unreadable.append(e.filename)):
        dirs[:] = sorted(x for x in dirs if x != '__pycache__')
        for name in sorted(files) + [x for x in dirs if os.path.islink(os.path.join(root, x))]:
            p = Path(root) / name
            key = p.relative_to(d).as_posix()
            if p.is_symlink():
                out[key] = 'symbolic link to %s' % os.readlink(p)
            elif p.is_file():
                out[key] = sha256_file(p)
            else:
                out[key] = 'not a regular file'
    for u in unreadable:
        out[Path(u).relative_to(d).as_posix() + '/'] = 'unreadable folder'
    return dict(sorted(out.items()))


def prediction_hashes():
    return {p.name: sha256_file(p) for p in sorted(predictions_dir().glob('*.json'))}


def launcher_sha256():
    """SPEC 13.2: the sha256 of the launcher su3.sh in the package folder (None when it is missing)."""
    p = repo() / LAUNCHER_FILE
    return sha256_file(p) if p.is_file() else None


def evidence_hashes():
    """SPEC 11.11: {package-relative path: sha256} of the stored study files the pre-registration quotes (EVIDENCE_FILES
    by name, EVIDENCE_GLOBS as families, sorted).  A named file that is missing is recorded as null, so that its
    appearance, too, changes the parameter file; a family records the files it holds."""
    out = {}
    for rel in EVIDENCE_FILES:
        p = repo() / rel
        out[rel] = sha256_file(p) if p.is_file() else None
    for pat in EVIDENCE_GLOBS:
        for p in sorted(repo().glob(pat)):
            if p.is_file():
                out[p.relative_to(repo()).as_posix()] = sha256_file(p)
    return dict(sorted(out.items()))


def study_extra_files():
    """Judgement B6: the package-relative names of files in STUDY_FOLDERS that are not among EVIDENCE_FILES (a file
    beside a stored study that the study does not write)."""
    out = []
    for fo in STUDY_FOLDERS:
        d = repo() / fo
        if d.is_dir():
            out += sorted('%s/%s' % (fo, p.name) for p in d.iterdir() if '%s/%s' % (fo, p.name) not in EVIDENCE_FILES)
    return out


def stage_ids(stage, variant='look'):
    import su3circuits as C
    return [s.id for s in C.build_stage(stage, variant)]


def export_record(folder):
    """The pinned hashes of one exported backend folder (isa/<backend>): per stage the index file, its
    sha256, the lines and the sha256 of every exported file (su3manifest.pinned_hashes, files verified)."""
    folder = Path(folder)
    try:
        ph = MF.pinned_hashes_for_backend(str(folder))
    except (ValueError, OSError, KeyError) as e:
        refuse('REFUSED: the export in %s cannot be pinned: %s' % (rel_path(folder), str(e).replace(
            str(folder), rel_path(folder))))
    backends = {v['backend'] for v in ph.values()}
    if len(backends) != 1:
        refuse('REFUSED: the export in %s names several backends: %s' % (rel_path(folder), sorted(map(str, backends))))
    stages = {}
    for st, v in sorted(ph.items()):
        idx = json.loads((folder / v['index_file']).read_text())
        bad = candidate_lines_problem(idx.get('lines'))
        if bad:
            # round 2 (R3, R4): an export pins the six candidate lines A to F, pairwise disjoint, in rank order
            refuse('REFUSED: the export in %s cannot be pinned: %s names %s. Round 2 exports the six candidate lines; '
                   'export it again: %s for a stored snapshot, or, for a real backend, move the folder away and run %s' % (
                       rel_path(folder), v['index_file'], bad, cmd('export-isa --fake <Snapshot>'),
                       cmd('export-isa --backend <name>')))
        if idx.get('lines_chosen_by') not in CHOSEN_BLOCK:
            # SPEC 13.3: an index without the field (made before it existed) is not read as 'ranking'
            refuse('REFUSED: the export in %s does not record how its lines were chosen (%s has no valid '
                   'lines_chosen_by; an export made before SPEC 13.3). Export it again: %s for a stored snapshot, or, for '
                   'a real backend, move the folder away and run %s' % (
                       rel_path(folder), v['index_file'], cmd('export-isa --fake <Snapshot>'),
                       cmd('export-isa --backend <name>')))
        stages[str(st)] = dict(index_file=v['index_file'], index_sha256=v['index_sha256'], variant=v['variant'],
                               lines_chosen_by=idx['lines_chosen_by'],
                               idle_delay_ns=v['idle_delay_ns'], n_files=v['n_files'], lines=idx.get('lines'),
                               seed=idx.get('seed'), optimization_level=idx.get('optimization_level'),
                               files={k: c['sha256'] for k, c in sorted(v['circuits'].items())})
    # SPEC 12.3: relative to the package folder (with '..' parts for an export outside it), never absolute
    return backends.pop(), dict(folder=rel_path(folder), stages=stages)


def build_params_doc(isa_folder=None):
    backend, export = (None, None)
    if isa_folder is not None:
        backend, export = export_record(isa_folder)
    dev = MF.PARAMS['device_options']
    return {
        'format': PARAMS_FORMAT,
        'framing': FRAMING,
        'parameters': MF.PARAMS,
        'parameters_sha256': MF.parameter_hash(),
        'predictions_sha256': prediction_hashes(),
        'code_sha256': code_hashes(),
        'launcher_sha256': launcher_sha256(),
        'evidence_sha256': evidence_hashes(),
        'backend': backend,
        'export': export,
        'shots_per_layout': MF.PARAMS['shots']['per_layout'],
        'sampler': {'primary': SAMPLER_CLASSES['primary'], 'fallback': SAMPLER_CLASSES['fallback'],
                    'fallback_rule': ('only after the service refused the primary sampler\'s job (an answer 400 or '
                                      '422 to the submission request, or a library error before sending; recorded '
                                      'after the account\'s job list showed no job), or after a primary job that '
                                      'ended in ERROR or FAILED; never again after the fallback itself was refused'),
                    'gate_twirling': dev['gate_twirling'], 'measure_twirling': dev['measure_twirling'],
                    'dynamical_decoupling': dev['dynamical_decoupling'],
                    'one_job_per_stage': ('one job per stage, every pub with the shots per layout: Stage 0 on the six '
                                          'candidate lines, Stages 1 and 2 on the two selected lines')},
        'stage_locks': {'stage1': 'a final Stage 0 validation with a PASS in the same folder (final: made with no '
                                  'change of the code, the predictions, the parameter file or the pre-registration '
                                  'since the job was sent)',
                        'stage2': 'a final Stage 1 analysis in the same folder' + (
                            ' with a PASS' if stage2_requires_pass() else
                            ' with a PASS or a FAIL (SPEC 18: not one that reads NO VERDICT)')},
        'time_estimate': '%g s + %g ms per shot, shown with a margin x%g' % (
            SECONDS_FIXED, SECONDS_PER_SHOT * 1e3, MARGIN),
        'notes': params_notes(backend),
        'round2': round2_block(),
    }


def round2_block():
    """BC1 (round 2): what su3manifest.PARAMS (frozen: every prediction file pins its hash) cannot say, written into the
    parameter file beside it.  PARAMS' name ('... round 1'), placement.layouts_per_stage (2) and Stage 0's
    per_logical_circuit (2000) describe round 1's two-line layout; for Stage 0 they are superseded by this block, and
    layouts_per_stage 2 still holds for Stages 1 and 2."""
    return {
        'round': ROUND,
        'n_candidates': N_CANDIDATES,
        'candidate_labels': list(CANDIDATES),
        'candidates_chosen_by': ('round 1\'s ranking rule (score, limits and tie order unchanged), carried on greedily: '
                                 'the best line, then the best line sharing no qubit with any line already taken, '
                                 'until six are taken; labelled A to F in rank order; each within the ranking\'s '
                                 'own limits'),
        'stage0_job': ('one job: round 1\'s sixteen Stage 0 circuits on each of the six candidate lines, with the '
                       'shots per layout of Stage 0 on each line'),
        'check_of_a_line': ('round 1\'s Stage 0 rule applied to that line alone; a tie for the most frequent outcome '
                            'is not a most frequent outcome; a circuit missing or with fewer runs than sent, or a '
                            'readout error without a value, does not pass'),
        'stage0_min_passing': STAGE0_MIN_PASSING,
        'stage0_verdict': ('PASS when at least %d candidates pass the check, on a data set whose layout names are '
                           'exactly the six pinned labels on their pinned lines; otherwise FAIL' % STAGE0_MIN_PASSING),
        'selection': ('Stages 1 and 2 run on the first two candidates, in the pinned order, that pass the check, and on '
                      'no other line; no substitution'),
        'consequences': ('round 1\'s three consequences, computed on the two selected lines only'),
        'job_list_start': JOB_LIST_START,
        'round1': {'stage0': 'FAIL (as pre-registered)', 'job': ROUND1_JOB, 'date': '2026-12-12',
                   'stages_1_and_2': 'not sent', 'text': ROUND1_RESULT},
        'params_superseded_for_stage0': ('su3manifest.PARAMS (unchanged since round 1, so that the predictions stay '
                                         'byte-identical) keeps its name "... round 1", placement.layouts_per_stage 2 '
                                         'and Stage 0\'s shots.per_logical_circuit 2000: these describe round 1\'s '
                                         'two-line layout; for Stage 0 this block governs; layouts_per_stage 2 still '
                                         'holds for Stages 1 and 2'),
    }


def candidate_lines_problem(lines):
    """None when lines is {label: [x, y, z]} with exactly the labels CANDIDATES (six lines of three distinct qubits,
    pairwise disjoint); else what is wrong, in words."""
    if not isinstance(lines, dict):
        return 'no lines'
    if sorted(lines) != sorted(CANDIDATES):
        return 'the lines %s, not the six candidate lines %s' % (', '.join(sorted(map(str, lines))), ', '.join(CANDIDATES))
    try:
        got = {lab: [int(q) for q in lines[lab]] for lab in CANDIDATES}
    except (TypeError, ValueError):
        return 'lines that are not lists of qubit numbers'
    if any(len(ln) != 3 or len(set(ln)) != 3 for ln in got.values()):
        return 'a line that is not three different qubits'
    if len({q for ln in got.values() for q in ln}) != 3 * N_CANDIDATES:
        return 'lines that share a qubit (%s)' % ', '.join('%s %s' % (lab, got[lab]) for lab in CANDIDATES)
    return None


def params_notes(backend):
    """Plain statements carried in the parameter file (part of its pinned bytes)."""
    out = []
    if backend is None:
        out.append('no backend export: this file names no backend and pins no exported circuit; it cannot pass the '
                   'pre-registration gate.  After lines --backend NAME and export-isa --backend NAME it is written '
                   'again with params --isa isa/NAME, and the pre-registration quotes that file\'s sha256')
    out.append('shots and tolerances (tau1, tau2) are the draft values of SPEC amendment 6 from the pass-rate study, '
               'and the Stage 2 lock (SPEC 18: Stage 2 after a final Stage 1 verdict, PASS or FAIL) is the draft\'s '
               'value; they become binding only when the pre-registration is adopted')
    out.append('fallback sampler (SPEC amendment 8): ' + FALLBACK_OMITTED_REASON + '; ' + FALLBACK_NO_TWIRL_REFUSAL)
    out.append('a pub may return more shots than sent (the sampler rounds up to whole randomisations); more are '
               'accepted and recorded with the counts, fewer are refused')
    return out


def params_bytes(doc):
    return (json.dumps(doc, indent=1, sort_keys=True, allow_nan=False) + '\n').encode()


# ================================================================================================
# the parameter block (SPEC 12.9)
# ================================================================================================
def _num(v, places=None):
    """A number as it reads naturally: with places, fixed decimals (0.05 -> 0.050); else the shortest form that reads
    back to the same float (0.5, 1.25, 7.0, 20261202)."""
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if isinstance(v, int):
        return str(v)
    if places is not None:
        return '%.*f' % (places, v)
    return repr(float(v))


def _nums(vs, places=None):
    return ', '.join(_num(v, places) for v in vs)


def export_lines(doc):
    """{'A': [x, y, z], ..., 'F': [...]} of the export a parameter document pins (every stage must name the same six
    candidate lines, candidate_lines_problem), in CANDIDATES order, or None when it pins none."""
    stages = ((doc or {}).get('export') or {}).get('stages') or {}
    got = [st.get('lines') for _k, st in sorted(stages.items())]
    if not got or any(g != got[0] for g in got) or candidate_lines_problem(got[0]):
        return None
    return {lab: [int(q) for q in got[0][lab]] for lab in CANDIDATES}


def export_chosen(doc):
    """SPEC 13.3: how the lines of the export a parameter document pins were chosen (CHOSEN_RANKING or CHOSEN_HAND), or
    None when it pins none or its stages disagree."""
    stages = ((doc or {}).get('export') or {}).get('stages') or {}
    got = {st.get('lines_chosen_by') for st in stages.values()}
    return got.pop() if len(got) == 1 else None


def parameter_block_lines(doc):
    """SPEC 12.9: the plain 'name: value' lines of the parameter block, in a fixed order, from su3manifest.PARAMS, the
    analysis' own constants (su3analysis), the runner's round 2 constants and the export record of the parameter
    document doc (the backend and the six candidate lines read 'none (draft)' when doc names no backend).  First line
    BEGIN PARAMETER BLOCK, last END PARAMETER BLOCK.  Section 11 of the pre-registration holds these lines word for
    word; read_prereg reads them and the gate compares.  Round 2 (DESIGN_FINAL Part 3): the lines 'round: 2' and
    'round 1: ...' after BEGIN, six lines 'line A (x, y, z)' to 'line F (x, y, z)', and after 'lines chosen by' the
    candidate count, the check, the Stage 0 minimum, the selection and the fixed start of the job list."""
    import su3analysis as A        # the analysis' constants: the floors, the slack of the rule and the bootstrap
    P = MF.PARAMS
    backend = (doc or {}).get('backend')
    lines = export_lines(doc) if backend else None
    t, st, dev = P['times'], P['steps'], P['device_options']
    shots = P['shots']['per_layout']
    out = [BLOCK_BEGIN] + list(ROUND2_BLOCK_HEAD) + [
           'backend: %s' % (backend if backend else 'none (draft)')]
    for lab in CANDIDATES:
        out.append('line %s (x, y, z): %s' % (lab, _nums(lines[lab]) if lines else 'none (draft)'))
    out.append('lines chosen by: %s' % (CHOSEN_BLOCK.get(export_chosen(doc), 'none (draft)') if backend
                                        else 'none (draft)'))
    out += list(ROUND2_BLOCK_RULES)
    out += ['tau1: %s' % _num(P['tolerances']['tau1'], 3),
            'tau2: %s' % _num(P['tolerances']['tau2'], 3)]
    out += ['shots per line, Stage %d: %s' % (k, _num(shots['stage%d' % k])) for k in STAGES]
    out += ['Stage 1 couplings g2: %s' % _nums(P['couplings']['stage1']),
            'Stage 2 couplings g2: %s' % _nums(P['couplings']['stage2']),
            'Stage 1 reading times (scored): %s' % _nums(t['stage1_T5']),
            'Stage 1 extra reading time (reported): %s' % _num(t['stage1_extra'])]
    for g2 in P['couplings']['stage2']:
        out.append('Stage 2 reading times at g2 = %s: %s' % (_num(g2), _nums(t['stage2_T']['%.1f' % g2])))
    out += ['Stage 1 step length: %s' % _num(st['stage1_dt']),
            'Stage 1 scored step counts: %s' % _nums(st['stage1_scored_counts']),
            'Stage 2 step length: %s' % _num(st['stage2_dt']),
            'Stage 2 scored step counts: %s' % _nums(st['stage2_scored_counts']),
            'Stage 0 final readout error below: %s' % _num(P['stage0_rule']['final_readout_error_max'], 3),
            'Stage 0 repeat agreement of a look at least: %s' % _num(P['stage0_rule']['look_repeat_agreement_min'], 3),
            'reference floor of the step arms: %s' % _num(P['step_reference_floor'], 3),
            'readout-contrast floor (1 - e0 - e1 must exceed it): %s' % _num(A.MIN_READOUT_CONTRAST, 3),
            'rounding allowance of the rule (D <= tau + this): %g' % A.RULE_SLACK,
            'bootstrap replicates: %s' % _num(A.DEFAULT_NBOOT),
            'bootstrap seed: %s' % _num(A.DEFAULT_SEED),
            'gate randomisation: %s' % ('on' if dev['gate_twirling'] else 'off'),
            'measurement randomisation: %s' % ('on' if dev['measure_twirling'] else 'off'),
            'idle pulses (dynamical decoupling): %s' % (
                'on, %s' % dev['dynamical_decoupling']['sequence_type'] if dev['dynamical_decoupling']['enable']
                else 'off'),
            'sampler: SamplerV2 (primary); the client-side sampler (fallback, only after a refusal or an ended job)',
            'optimisation level: %s' % _num(dev['optimization_level']),
            'Stage 2 only after a Stage 1 pass: %s' % _num(stage2_requires_pass()),
            'Stage 0 sent at most this many days after the adoption date: %d' % LATE_STAGE0_DAYS,
            'a later stage sent at most this many days after the stage before it was fetched: %d' % LATE_NEXT_STAGE_DAYS,
            'software: %s' % ', '.join('%s %s' % kv for kv in P['software'].items()),
            BLOCK_END]
    return out


def parameter_block_text(doc):
    return '\n'.join(parameter_block_lines(doc)) + '\n'


def write_params_files(doc, out):
    """Write the parameter file out and, beside it, the block file parameter_block.txt (SPEC 12.9; derived data, which
    the gate compares directly with the block the code writes).  Returns (sha256 of the parameter file, block path)."""
    out = Path(out)
    b = params_bytes(doc)
    write_atomic(out, b)
    bp = out.parent / BLOCK_NAME
    write_atomic(bp, parameter_block_text(doc))
    return sha256_bytes(b), bp


def _marker_form(line):
    """SPEC 13.5: a line as the marker count reads it: compatibility forms folded (NFKC), invisible format characters
    (category Cf, zero-width spaces among them) removed, runs of white space collapsed, case ignored."""
    t = ''.join(c for c in unicodedata.normalize('NFKC', line) if unicodedata.category(c) != 'Cf')
    return ' '.join(t.split()).casefold()


def extract_block(text):
    """(lines, problem) of the parameter block in a text: exactly one BEGIN line and one END line after it, counted in
    _marker_form (SPEC 13.5: a decoy marker that differs by an invisible character or a doubled space counts too), and
    the block inside a fenced code block (a fence line before BEGIN and after END, none between); the lines from BEGIN
    to END, each with the BEGIN line's own indentation removed and trailing spaces stripped."""
    lines = text.split('\n')
    begins = [i for i, ln in enumerate(lines) if _marker_form(ln) == _marker_form(BLOCK_BEGIN)]
    ends = [i for i, ln in enumerate(lines) if _marker_form(ln) == _marker_form(BLOCK_END)]
    if len(begins) != 1 or len(ends) != 1 or ends[0] < begins[0]:
        return None, ('it must hold the parameter block exactly once, from a line "%s" to a line "%s" (found %d and %d, '
                      'counting lines that read the same once invisible characters, doubled spaces and case are set '
                      'aside); copy %s into its Section 11 word for word' % (
                          BLOCK_BEGIN, BLOCK_END, len(begins), len(ends), 'preregistration/' + BLOCK_NAME))
    b, e = begins[0], ends[0]
    fences = [i for i, ln in enumerate(lines) if ln.strip().startswith('```')]
    if (len([i for i in fences if i < b]) % 2 != 1 or any(b < i < e for i in fences)
            or not any(i > e for i in fences)):
        return None, ('its parameter block must stand inside a fenced code block: a line of three backticks before '
                      '"%s" and after "%s", and no other such line between, so that the block reads as written; put it '
                      'in one' % (BLOCK_BEGIN, BLOCK_END))
    indent = lines[b][:len(lines[b]) - len(lines[b].lstrip())]
    out = []
    for ln in lines[b:e + 1]:
        if indent and ln.startswith(indent):
            ln = ln[len(indent):]
        out.append(ln.rstrip())
    return out, None


def stage2_requires_pass():
    return bool((MF.PARAMS.get('stage_locks') or {}).get('stage2_requires_stage1_pass', False))


def stage1_opens_stage2(verdict):
    """SPEC 18: whether a final Stage 1 analysis with this verdict opens Stage 2 (the other locks apart): a PASS always;
    a FAIL unless the parameters require a Stage 1 PASS (SPEC amendment 6, until 11 December 2026); a NO VERDICT, or
    no verdict at all, never."""
    return verdict == 'PASS' or (verdict == 'FAIL' and not stage2_requires_pass())


# ================================================================================================
# the pre-registration gate (guard a)
# ================================================================================================
_PARAM_QUOTE = re.compile(r'^\s*`?' + re.escape(PARAMS_NAME) + r'`?\s+sha256:\s*`?([0-9a-f]{64})`?\s*$')


def read_prereg():
    f = prereg_path()
    # the path as named (a symbolic link is not followed: the gate names the file itself); package-relative
    info = dict(path=f.relative_to(repo()).as_posix(), exists=f.exists(), sha256=None,
                status='missing', adopted_date=None, adopted_by=None, quoted_parameters_sha256=None, commit=None,
                parameter_block=None, problems=[])
    if not f.exists():
        info['problems'].append('%s does not exist' % info['path'])
        return info
    data = f.read_bytes()
    info['sha256'] = sha256_bytes(data)
    if data.startswith(b'\xef\xbb\xbf'):
        info['status'] = 'unreadable'
        info['problems'].append('it starts with a byte-order mark')
        return info
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        info['status'] = 'unreadable'
        info['problems'].append('it is not UTF-8 text')
        return info
    if '\r' in text:
        info['problems'].append('it has carriage returns: save it with LF line endings')
    lines = text.split('\n')
    st = lines[2].rstrip(' ') if len(lines) > 2 else ''
    m = re.fullmatch(r'Status: ADOPTED (\d{4}-\d{2}-\d{2}) by ([^<>\s][^<>]*[^<>\s]|[^<>\s])', st)
    today = today_utc()                     # SPEC 13.6: the adoption date is a UTC date
    if len(lines) < 3 or not lines[0].startswith('# ') or lines[1] != '':
        info['status'] = 'unreadable'
        info['problems'].append("its status line must be line 3, after a '# ' title line and an empty line")
    elif m:
        try:
            day = datetime.date.fromisoformat(m.group(1))
        except ValueError:
            day = None
        if day is not None and day > today:
            # SPEC 16.7: after a clock was corrected, waiting is the way on
            info['status'] = 'unreadable'
            info['problems'].append('its adoption date %s lies in the future by this computer\'s clock (today\'s UTC date '
                                    'is %s). Check the clock: timedatectl must show "System clock synchronized: yes". If '
                                    'the clock is right, wait until %s 00:00 UTC and run bash su3.sh check-prereg again; '
                                    'do not change the date once a job of a folder was started under it' % (
                                        m.group(1), today.isoformat(), m.group(1)))
        elif day is None or not DRAFTED <= day:
            info['status'] = 'unreadable'
            info['problems'].append('its adoption date %s is not a date from %s to today\'s UTC date (the adoption '
                                    'date is a UTC date)' % (m.group(1), DRAFTED))
        else:
            info.update(status='ADOPTED', adopted_date=m.group(1), adopted_by=m.group(2))
    elif st == 'Status: DRAFT':
        info['status'] = 'DRAFT'
        info['problems'].append("it is a DRAFT: adopting it means replacing line 3 with 'Status: ADOPTED "
                                "<YYYY-MM-DD> by <name>' and committing it")
    else:
        info['status'] = 'unreadable'
        info['problems'].append('its status line reads %r' % st)
    if '<!--' in text:
        # SPEC 13.5: a comment hides text from a reader of the rendered file, so none is allowed anywhere
        info['problems'].append("it holds an HTML comment ('<!--'), which a reader of the rendered text does not see; "
                                "remove every comment and commit it again")
    others = [i + 1 for i, ln in enumerate(lines[:30]) if i != 2
              and re.sub(r'^[\W\d_]+', '', re.sub(r'<[^>]*>', '', ln)).lower().startswith('status')]
    if others:
        info['problems'].append('line %d also reads as a status line; only line 3 may' % others[0])
    quotes = [mm.group(1) for mm in (_PARAM_QUOTE.match(ln) for ln in lines) if mm]
    loose = [ln for ln in lines if PARAMS_NAME in ln and re.search(r'[0-9a-f]{64}', ln) and not _PARAM_QUOTE.match(ln)]
    if len(quotes) != 1:
        info['problems'].append("it must quote the parameter file's sha256 once, on a line '%s sha256: <64 hex>' "
                                "(found %d)" % (PARAMS_NAME, len(quotes)))
    else:
        info['quoted_parameters_sha256'] = quotes[0]
    if loose:
        info['problems'].append('another line names %s with a hash in another form' % PARAMS_NAME)
    # SPEC 12.9: the parameter block (compared with the code's block in prereg_problems), and no draft sentence left
    # in an adopted text (prereg-wellposed review, finding 1; instructions dry run, finding 5)
    info['parameter_block'], bp = extract_block(text)
    if bp:
        info['problems'].append(bp)
    if info['status'] == 'ADOPTED':
        flat = ' '.join(text.split())
        left = [x for x in DRAFT_SENTENCES if x in flat]
        if fill_token_left(text) and DRAFT_SENTENCES[2] not in left:
            left.append(DRAFT_SENTENCES[2])
        if left:
            info['problems'].append('it is adopted but still holds the draft\'s words %s: replace them as README_RUN.md '
                                    'step 8 says, then commit it again' % ' and '.join('"%s"' % x for x in left))
        for name in FILL_TOKEN_DOCS:
            dp = repo() / name
            try:
                held = dp.is_file() and fill_token_left(dp.read_bytes().decode('utf-8', 'replace'))
            except OSError:
                held = True
            if held:
                info['problems'].append('the pre-registration is adopted, and %s still holds a place to be filled (the '
                                        'words "TO FILL BEFORE ADOPTION", in any case): fill it, then commit it '
                                        'again. Show this to Claude' % name)
    info['commit'], why = git_file_state(f, data)
    if why:
        info['problems'].append('%s: %s' % (info['path'], why))
    sl = symlink_problem(f)
    if sl:
        info['problems'].append(sl)
    return info


_PINNED_FILE_KEYS = (('code_sha256', 'code/'), ('predictions_sha256', 'predictions/'), ('evidence_sha256', ''))


def _pinned_differences(doc, want):
    """{key: [package-relative file names]} of the files whose sha256 in the parameter document doc differs from what
    the code computes now (want), for the three pinned file lists."""
    out = {}
    for key, prefix in _PINNED_FILE_KEYS:
        a, b = doc.get(key) or {}, want.get(key) or {}
        if not isinstance(a, dict):
            a = {}
        names = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))
        if names:
            out[key] = [prefix + n for n in names]
    if doc.get('launcher_sha256') != want.get('launcher_sha256'):
        out['launcher_sha256'] = [LAUNCHER_FILE]
    return out


def read_params_file(adopted=False):
    """(doc, sha256, problems) of preregistration/parameters_su3_round1.json and its comparison with what
    this code would write now.  SPEC 12.10: when files that the parameter file pins differ, they are named; for an
    adopted pre-registration the advice is to restore them, never to write the parameter file again."""
    p = params_path()
    if not p.exists():
        return None, None, ['%s does not exist: write it with %s' % (PARAMS_NAME, cmd('params --isa isa/<backend>'))]
    data = p.read_bytes()
    probs = []
    try:
        doc = json.loads(data)
    except ValueError:
        return None, sha256_bytes(data), ['%s is not JSON' % PARAMS_NAME]
    if doc.get('format') != PARAMS_FORMAT:
        probs.append('%s has format %r' % (PARAMS_NAME, doc.get('format')))
    if MF.canonical_json(doc.get('parameters')) != MF.canonical_json(MF.PARAMS):
        probs.append('the parameters in %s differ from su3manifest.PARAMS' % PARAMS_NAME)
    folder = (doc.get('export') or {}).get('folder')
    try:
        want = build_params_doc(repo() / folder if folder else None)
    except SystemExit as e:
        probs.append(str(e))
        want = None
    if want is not None and params_bytes(want) != data:
        keys = sorted(k for k in set(want) | set(doc) if MF.canonical_json(want.get(k)) != MF.canonical_json(doc.get(k)))
        files = _pinned_differences(doc, want)
        named = [f for key in sorted(files) for f in files[key]]
        others = [k for k in keys if k not in files]
        text = '%s differs from what this code writes now (keys: %s)' % (PARAMS_NAME, ', '.join(keys) or 'formatting')
        if named:
            text += '; the files that differ from those it pins: %s' % ', '.join(named)
        if adopted:
            # the adopted pre-registration pins this parameter file: the files go back, the parameter file stays
            text += ('. The pre-registration is adopted, so do not write the parameter file again: restore %s as '
                     'they were at the adoption (git checkout -- <file> for each; a file that is new must be moved '
                     'away) and run %s again' % ('those files' if named and not others else 'every changed file',
                                                 cmd('check-prereg')))
        else:
            if 'evidence_sha256' in files:
                # as verify.sh's evidence step says: a changed study file is explained before it is pinned again
                text += ('; a stored study file the pre-registration quotes has changed, so find out why first (bash '
                         'verify.sh re-derives most of them)')
            text += '; regenerate it with %s, then quote the new sha256' % cmd('params --isa isa/<backend>')
        probs.append(text)
    p2 = git_file_state(p, data)[1]
    if p2:
        probs.append('%s: %s' % (PARAMS_NAME, p2))
    sl = symlink_problem(p)
    if sl:
        probs.append(sl)
    return doc, sha256_bytes(data), probs


def block_problems(info, doc):
    """SPEC 12.9: the block in the pre-registration and the block file beside the parameter file, each against the
    block the code writes for the present parameter file doc (the block file is derived data: compared directly)."""
    out = []
    want = parameter_block_lines(doc)
    got = info.get('parameter_block')
    if got is not None and got != want:
        n = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        a = got[n] if n < len(got) else '(the block ends here)'
        b = want[n] if n < len(want) else '(the block ends here)'
        out.append('the parameter block in the pre-registration differs from the block the code writes for the present '
                   'parameter file, first at its line %d: the text reads "%s", the code writes "%s"; Section 11 must hold '
                   'preregistration/%s word for word' % (n + 1, a, b, BLOCK_NAME))
    bf = params_path().parent / BLOCK_NAME
    try:
        ok = bf.read_text() == parameter_block_text(doc)
    except (OSError, UnicodeDecodeError):
        ok = False
    if not ok:
        out.append('preregistration/%s is missing or differs from the block the code writes for the present parameter '
                   'file: it is derived data, written by %s together with the parameter file; restore it with git '
                   'checkout -- preregistration/%s' % (BLOCK_NAME, cmd('params'), BLOCK_NAME))
    return out


def export_lines_problem(doc, lines):
    """SPEC 12.7: the folder's lines against the pinned export's (None when they agree or there is nothing to
    compare)."""
    pinned = export_lines(doc)
    if not doc or not doc.get('backend') or not lines:
        return None
    if pinned is None:
        return ('the pinned export names different lines for different stages, or not the six candidate lines, so no '
                'folder can match it')
    try:
        mine = {lab: [int(q) for q in v] for lab, v in lines.items()}
    except (AttributeError, TypeError, ValueError):
        mine = None
    if mine != pinned:
        return ('this folder records lines %s, and the pinned export (%s) uses %s: run %s in this folder, which records '
                'the export\'s lines, or use a folder whose lines match' % (
                    _lines_text(lines), doc['export'].get('folder'), _lines_text(pinned),
                    cmd('lines --backend %s' % doc['backend'])))
    return None


def _lines_text(lines):
    """'A [x, y, z]  B [...] ...' in CANDIDATES order (labels outside CANDIDATES after them), or the value as it is."""
    if not isinstance(lines, dict):
        return str(lines)
    labs = [k for k in CANDIDATES if k in lines] + sorted(str(k) for k in lines if k not in CANDIDATES)
    return '  '.join('%s %s' % (k, lines[k]) for k in labs)


def prereg_problems(backend_name, wd, lines=None):
    """(record, problems): everything that stops a device submission at the pre-registration gate.  lines: the
    folder's lines, compared with the pinned export's (SPEC 12.7)."""
    info = read_prereg()
    problems = list(info['problems'])
    doc, psha, pprobs = read_params_file(adopted=info['status'] == 'ADOPTED')
    problems += pprobs
    if psha and info['quoted_parameters_sha256'] and psha != info['quoted_parameters_sha256']:
        problems.append('the pre-registration quotes %s... for %s, whose sha256 is %s...' % (
            info['quoted_parameters_sha256'][:12], PARAMS_NAME, psha[:12]))
    if doc is not None:
        problems += block_problems(info, doc)
        if not doc.get('backend') or not doc.get('export'):
            problems.append('%s names no backend export: write it with %s' % (PARAMS_NAME,
                                                                              cmd('params --isa isa/<backend>')))
        elif backend_name is not None and doc['backend'] != backend_name:
            problems.append('the parameters name backend %s, and this job would use %s' % (doc['backend'], backend_name))
        lp = export_lines_problem(doc, lines)
        if lp:
            problems.append(lp)
    problems += software_problems()
    problems += git_tree_problems()
    problems += look_problems(wd, info['status'] == 'ADOPTED')
    problems += rehearsal_session_problems()      # check round 2, R1
    problems += ['%s: a file beside a stored study that the study does not write; move it out of the package (judgement '
                 'B6)' % x for x in study_extra_files()]
    if not under(wd, hw_root()):
        problems.append('a device job goes in hardware_run/ or a folder below it; this folder is %s' % _shown_folder(wd))
    ig = session_ignored_problem(wd)
    if ig:
        problems.append(ig)
    record = {k: info[k] for k in ('path', 'sha256', 'status', 'adopted_date', 'adopted_by', 'commit')}
    # SPEC 12.3: package-relative, never absolute
    record.update(parameters_sha256=psha, parameters_file=rel_path(params_path()),
                  parameters_backend=(doc or {}).get('backend'), problems=list(problems))
    return record, problems, doc


# ================================================================================================
# lines (SPEC 6) and export
# ================================================================================================
def fake_backend(name, seed=None):
    from qiskit_ibm_runtime import fake_provider
    if not hasattr(fake_provider, name):
        refuse('REFUSED: %s is not a qiskit-ibm-runtime fake backend' % name)
    return getattr(fake_provider, name)()


# DESIGN_FINAL R18 (i): the rehearsal-only readout fault ('rehearse --fake SNAPSHOT --fault QUBIT:P01').  Only the
# rehearse command has the option (every other command's parser refuses it), and rehearse runs only on a stored snapshot
# in local mode.
FAULT_FORM = ('a fault is QUBIT:P01, a physical qubit of the stored snapshot and the probability that the simulation '
              'reads 0 when that qubit was prepared in 1 (for example 13:0.30)')
FAULT_DEVIATION = ('rehearsal: a readout fault was put into the simulation after the ranking and the export (%s); the '
                   'ranking, the export and the calibration the runner reads show the stored snapshot (DESIGN_FINAL '
                   'R18 (i))')
FAULT_NOTE = ('rehearsal only: the simulated reads of these qubits are worse than the stored calibration says; the '
              'ranking, the export and every calibration number the runner reads are the stored snapshot\'s. The '
              'simulator\'s local mode ignores gate randomisation and the idle pulses, so a rehearsal tests neither')


def parse_faults(texts, backend):
    """[[qubit, p01], ...] in the order given, from the --fault options of rehearse (DESIGN_FINAL R18 (i)).  Refused:
    a text not of the form QUBIT:P01, a qubit the backend does not have, a probability outside (0, 1], a qubit named
    twice."""
    out = []
    for t in texts or []:
        m = re.fullmatch(r'(\d+):([0-9]*\.?[0-9]+)', str(t).strip())
        if not m:
            refuse('REFUSED: %s, not %r' % (FAULT_FORM, t))
        q, p = int(m.group(1)), float(m.group(2))
        if not 0 <= q < int(backend.num_qubits):
            refuse('REFUSED: %s has no qubit %d (--fault %s)' % (backend.name, q, t))
        if not 0.0 < p <= 1.0:
            refuse('REFUSED: the P(0|1) of a fault must be above 0 and at most 1, not %s (--fault %s)' % (m.group(2), t))
        if q in [x[0] for x in out]:
            refuse('REFUSED: qubit %d is named by more than one --fault' % q)
        out.append([q, p])
    return out


def fault_text(faults):
    """'qubit 13: P(0|1) 0.3; qubit 111: P(0|1) 0.3' (the faults in the order given)."""
    return '; '.join('qubit %d: P(0|1) %g' % (int(q), float(p)) for q, p in faults)


def _p01_of_properties(backend, q):
    try:
        return float(backend.properties().qubit_property(int(q), 'prob_meas0_prep1')[0])
    except Exception:              # noqa: BLE001 -- not given: recorded as None
        return None


def _p01_of_noise_model(backend, q):
    try:
        return float(backend.options.noise_model._local_readout_errors[(int(q),)].probabilities[1][0])
    except Exception:              # noqa: BLE001 -- no noise model or no readout error on that qubit
        return None


def plant_readout_faults(backend, faults):
    """DESIGN_FINAL R18 (i), rehearsal only, called after the ranking and the export.  For each [qubit, p01] the stored
    snapshot's P(0|1) of that qubit is set to p01, the simulator's noise model is built again from it (the fake
    backend's own _setup_sim, as a review measured: P(0|1) 0.005 -> 0.305 in local mode), and the snapshot's properties
    are then put back as they were.  So the ranking, the export and every calibration number the runner reads still
    show the stored snapshot, and only the simulated reads of those qubits are worse: round 1's situation (a qubit read
    far worse in the job than the calibration said).  Returns the record kept with the rehearsal.  Refuses unless the
    noise model read back carries every fault and the calibration read back (the ranking's averaged readout error and
    the properties' P(0|1)) is what it was before."""
    import copy
    import su3isa as I
    backend.properties()                        # loads the stored properties
    backend.target                              # noqa: B018 -- builds (and caches) the target from them, first
    before = {q: (I.readout_error(backend, q), _p01_of_properties(backend, q)) for q, _p in faults}
    stored = copy.deepcopy(backend._props_dict)
    try:
        for q, p in faults:
            hit = [x for x in backend._props_dict['qubits'][int(q)] if x.get('name') == 'prob_meas0_prep1']
            if len(hit) != 1:
                refuse('REFUSED: the stored snapshot gives qubit %d no single P(0|1) (prob_meas0_prep1), so no fault can '
                       'be put into it' % q)
            hit[0]['value'] = float(p)
        backend._setup_sim()
    finally:
        backend._props_dict = stored
    rows = []
    for q, p in faults:
        sim = _p01_of_noise_model(backend, q)
        after = (I.readout_error(backend, q), _p01_of_properties(backend, q))
        if sim is None or abs(sim - float(p)) > 1e-12:
            refuse('REFUSED: the simulation\'s noise model reads qubit %d with P(0|1) %s, not the fault %g; nothing was '
                   'sent' % (q, sim, p))
        if after != before[q]:
            refuse('REFUSED: putting the fault into qubit %d changed the calibration the runner reads (%s -> %s); '
                   'nothing was sent' % (q, before[q], after))
        rows.append(dict(qubit=int(q), p01_simulated=sim, p01_stored_calibration=before[q][1],
                         readout_error_ranking=before[q][0]))
    return dict(text=fault_text(faults), faults=rows, note=FAULT_NOTE)


def parse_line(text):
    try:
        v = [int(x) for x in text.split(',')]
    except ValueError:
        refuse('REFUSED: a line is three qubit numbers x,y,z, not %r' % text)
    if len(v) != 3:
        refuse('REFUSED: a line is three qubit numbers x,y,z, not %r' % text)
    return v


_RANK_ROW_KEYS = ('rank', 'line', 'couplers', 'readout', 'mean_2q', 'mean_readout', 'score', 'excluded', 'reasons')


def choose_lines(backend, hand=None):
    """(lines {'A':.., ..., 'F':..}, chosen_by, ranking summary): round 2's six candidate lines (R3), the ranking's
    greedy pairwise-disjoint lines in rank order (su3isa.rank_lines(...)['candidates']), labelled CANDIDATES.  Refused,
    with nothing chosen, when the ranking holds fewer than six such lines or one of them is a line the ranking puts last
    (outside its limits or with a missing number).  hand: six lines given by hand, in the order given (a deviation,
    unless the ranking itself is accepted and they are exactly its six in its order); any other number is refused, and
    so is a hand line that the ranking puts last (judgement B1).  The summary holds the full
    ranking row of every candidate ('candidates', each with its 'label') and, as in round 1, the top rows."""
    import su3isa as I
    rk = I.rank_lines(backend, N_CANDIDATES)
    cands = [dict({k: r[k] for k in _RANK_ROW_KEYS}, label=lab) for lab, r in zip(CANDIDATES, rk['candidates'])]
    summary = dict(backend=rk['backend'], two_qubit_gate=rk['two_qubit_gate'], rule=rk['rule'],
                   n_paths=rk['n_paths'], n_excluded=rk['n_excluded'], warnings=rk['warnings'],
                   top=[{k: r[k] for k in ('rank', 'line', 'couplers', 'readout', 'score', 'excluded', 'reasons')}
                        for r in rk['table'][:10]],
                   ranked_lines=[list(x) if x else None for x in rk['lines']],
                   n_candidates=N_CANDIDATES, candidates=cands,
                   ranked_candidates=[list(r['line']) for r in rk['candidates']])
    if hand:
        if len(hand) != N_CANDIDATES:
            refuse('REFUSED: lines given by hand must be exactly %d lines x,y,z (the candidate lines %s, in this order), '
                   'got %d; nothing was chosen' % (N_CANDIDATES, ', '.join(CANDIDATES), len(hand)))
        lines = [list(I.check_line(backend, ln)) for ln in hand]
        if len({q for ln in lines for q in ln}) != 3 * N_CANDIDATES:
            refuse('REFUSED: the %d lines given by hand must share no qubit, got %s; nothing was chosen' % (
                N_CANDIDATES, lines))
        # judgement B1 of attack round 1: a line the ranking puts last is never a candidate, by hand or not.  Each
        # hand line is looked up in the ranking's full table whatever its orientation (the same middle qubit y and the
        # same two ends) and refused, as the ranking path refuses it, when the ranking puts it last.
        rows = {(r['line'][1], frozenset((r['line'][0], r['line'][2]))): r for r in rk['table']}
        last = []
        for lab, ln in zip(CANDIDATES, lines):
            r = rows.get((ln[1], frozenset((ln[0], ln[2]))))
            if r is None:
                last.append((lab, dict(line=ln, reasons=['not in the ranking'])))
            elif r['excluded']:
                last.append((lab, dict(line=ln, reasons=r['reasons'])))
        if last:
            refuse('REFUSED: %d of the lines given by hand %s a line the ranking on %s puts last (outside its own '
                   'limits: readout error below %.2f, coupler error below %.2f, no missing number), and a line the '
                   'ranking puts last is never a candidate (put last: %s); nothing was chosen and nothing is exported'
                   % (len(last), 'is' if len(last) == 1 else 'are', backend.name, I.READOUT_LIMIT, I.COUPLER_LIMIT,
                      '; '.join('%s %s: %s' % (lab, r['line'], ', '.join(r['reasons'])) for lab, r in last)))
        # "chosen by ranking" only when the ranking itself would be accepted (six candidates, none put last) and the
        # hand lines are exactly its six in its order and orientation
        ranking_ok = len(cands) == N_CANDIDATES and not any(r['excluded'] for r in cands)
        chosen = CHOSEN_RANKING if ranking_ok and lines == summary['ranked_candidates'] else CHOSEN_HAND
    else:
        last = [(lab, r) for lab, r in zip(CANDIDATES, cands) if r['excluded']]
        if len(cands) < N_CANDIDATES or last:
            refuse('REFUSED: the ranking on %s holds %d pairwise disjoint line(s) within its own limits (readout error '
                   'below %.2f, coupler error below %.2f, no missing number), and round 2 needs %d candidate lines%s; '
                   'nothing was chosen and nothing is exported' % (
                       backend.name, len(cands) - len(last), I.READOUT_LIMIT, I.COUPLER_LIMIT, N_CANDIDATES,
                       (' (put last: %s)' % '; '.join('%s %s: %s' % (lab, r['line'], ', '.join(r['reasons']))
                                                      for lab, r in last)) if last else ''))
        lines, chosen = [list(r['line']) for r in cands], CHOSEN_RANKING
    return {lab: [int(q) for q in ln] for lab, ln in zip(CANDIDATES, lines)}, chosen, summary


def _rank_row_text(r):
    return 'rank %3d  line %-16s couplers x-y %s y-z %s  readout %s  score %s%s' % (
        r['rank'], r['line'], *['%.5f' % v if v is not None else '--' for v in (r['couplers']['x-y'],
                                                                                 r['couplers']['y-z'])],
        ' '.join('%.4f' % v if v is not None else '--' for v in r['readout'].values()),
        '%.5f' % r['score'] if r['score'] is not None and r['score'] == r['score'] and abs(r['score']) != float('inf')
        else '--', '  LAST: ' + '; '.join(r['reasons']) if r['excluded'] else '')


def print_ranking(summary, lines, chosen):
    """The ranking's top five rows, then every candidate line (R3: label, rank and its ranking row), then the lines
    recorded and how they were chosen."""
    say('%s: %d paths, %d put last; two-qubit gate %s' % (summary['backend'], summary['n_paths'],
                                                         summary['n_excluded'], summary['two_qubit_gate']))
    say('rule:', summary['rule'])
    for r in summary['top'][:5]:
        say('  ' + _rank_row_text(r))
    say('the %d candidate lines of the ranking (greedy, pairwise disjoint, in rank order):' % summary.get(
        'n_candidates', N_CANDIDATES))
    for r in summary.get('candidates') or []:
        say('  %s  %s' % (r['label'], _rank_row_text(r)))
    say('recorded (%s): %s' % (chosen, _lines_text(lines)))
    for w in summary['warnings']:
        say('  WARNING', w)


def index_chosen(chosen):
    """SPEC 13.3: CHOSEN_HAND or CHOSEN_RANKING for an export index, from how a folder records its lines ('ranking',
    'hand (deviation)' or, after lines_from_export, 'pinned export (isa/X), chosen by ...'); None when it cannot be told."""
    c = str(chosen or '')
    if CHOSEN_HAND in c:
        return CHOSEN_HAND
    if c == CHOSEN_RANKING or c.endswith('chosen by ' + CHOSEN_RANKING):
        return CHOSEN_RANKING
    return None


def write_index_chosen(folder, stage, chosen, lines_at=None):
    """SPEC 13.3: put lines_chosen_by into index_stage<stage>.json, written exactly as su3isa.export_stage writes the
    index, and its sha256 into index_stage<stage>.sha256.  SPEC 14.6: with lines_at (the time the folder recorded the
    lines, export-isa --backend) also that time, as lines_at; an export of a stored snapshot has none, so that it is
    reproduced byte for byte, and an index without it is read as before.  Returns the new sha256."""
    p = Path(folder) / ('index_stage%d.json' % stage)
    idx = json.loads(p.read_text())
    idx['lines_chosen_by'] = chosen
    if lines_at:
        idx['lines_at'] = lines_at
    write_atomic(p, json.dumps(idx, indent=1, allow_nan=False, sort_keys=True) + '\n')
    h = sha256_file(p)
    write_atomic(Path(folder) / ('index_stage%d.sha256' % stage), '%s  index_stage%d.json\n' % (h, stage))
    return h


def export_all(backend, lines, folder, chosen, verify=True, lines_at=None):
    """Export Stages 0-2 and record in every index how the lines were chosen (chosen: CHOSEN_RANKING or CHOSEN_HAND)
    and, for a real backend, when they were recorded (lines_at)."""
    import su3isa as I
    if chosen not in CHOSEN_BLOCK:
        refuse('REFUSED: it cannot be told how the lines %s were chosen (%r), so nothing was exported; run %s first' % (
            lines, chosen, cmd('lines --backend <name>')))
    bad = candidate_lines_problem(lines)
    if bad:
        refuse('REFUSED: the export takes the six candidate lines %s, and was given %s; nothing was exported' % (
            ', '.join(CANDIDATES), bad))
    folder = Path(folder)
    out = {}
    for st in STAGES:
        # round 2 (R4): every stage on all six candidate lines, in CANDIDATES order (su3isa labels them A to F)
        I.export_stage(st, backend, [lines[lab] for lab in CANDIDATES], str(folder), verify=verify)
        out[st] = write_index_chosen(folder, st, chosen, lines_at)
    return out


def verify_export(folder, backend_name):
    """Load every exported file back and assert what a submission asserts (guard e), for every stage."""
    _b, rec = export_record(folder)
    if _b != backend_name:
        refuse('REFUSED: the export in %s is for %s, not %s' % (folder, _b, backend_name))
    n = 0
    for st in STAGES:
        lines = rec['stages'][str(st)]['lines']
        variant = rec['stages'][str(st)]['variant']
        ids = stage_ids(st, variant if st == 1 else 'look')
        # round 2: every candidate line's files are loaded back
        n += len(load_sent_circuits(st, ids, rec, Path(folder), backend_name, lines, labels=CANDIDATES))
    return n


# ================================================================================================
# the circuits a job sends (guard e)
# ================================================================================================
def _pred_entries(stage):
    return json.loads((predictions_dir() / ('predictions_stage%d.json' % stage)).read_text())['circuits']


def load_sent_circuits(stage, ids, export, folder, backend_name, lines, labels):
    """[(id, layout, circuit, sha256)] for every layout of labels (the lines the job is sent on: stage_labels; no
    default) of every id, in the order id by id, label by label: each is the exported file whose sha256
    equals the index entry and the pinned hash, whose index hash equals the pinned one, loaded back to a
    circuit that writes back to the same bytes, with no if anywhere, only the line's qubits, the predicted
    registers and the pinned two-qubit cost."""
    import su3isa as I
    from qiskit import qasm3
    pin = (export.get('stages') or {}).get(str(stage))
    if not pin:
        refuse('REFUSED: the pinned export has no Stage %d' % stage)
    idx_path = Path(folder) / pin['index_file']
    try:
        ph = MF.pinned_hashes(str(idx_path), verify_files=True)
    except (ValueError, OSError, KeyError) as e:
        refuse('REFUSED: Stage %d export index: %s' % (stage, e))
    if ph['index_sha256'] != pin['index_sha256']:
        refuse('REFUSED: the Stage %d export index hashes to %s..., the pinned hash is %s...' % (
            stage, ph['index_sha256'][:12], pin['index_sha256'][:12]))
    if ph['backend'] != backend_name:
        refuse('REFUSED: the Stage %d export is for %s, and this job would go to %s' % (stage, ph['backend'], backend_name))
    if (pin.get('lines') or {}) != lines:
        refuse('REFUSED: the pinned export used lines %s, and this folder records %s' % (pin.get('lines'), lines))
    labels = list(labels)
    if not labels or len(set(labels)) != len(labels) or any(lab not in lines for lab in labels):
        refuse('REFUSED: the lines to send (%s) are not distinct lines of this folder (%s); nothing was sent' % (
            ', '.join(map(str, labels)) or 'none', ', '.join(map(str, lines))))
    preds = _pred_entries(stage)
    out = []
    for cid in ids:
        e = preds.get(cid)
        if e is None:
            refuse('REFUSED: %s has no prediction' % cid)
        spec = types.SimpleNamespace(id=cid, stage=stage, arm=e['arm'], param=e['param'], meta=e['meta'])
        for lab in labels:
            key = '%s__%s' % (cid, lab)
            ent = ph['circuits'].get(key)
            if ent is None or key not in pin['files']:
                refuse('REFUSED: %s is not among the pinned exported files' % key)
            data = (Path(folder) / ent['file']).read_bytes()
            h = sha256_bytes(data)
            if h != ent['sha256'] or h != pin['files'][key]:
                refuse('REFUSED: %s hashes to %s..., not its pinned %s...' % (ent['file'], h[:12], pin['files'][key][:12]))
            text = data.decode()
            if re.search(r'^\s*(if|while|for|switch|reset)\b', text, flags=re.M):
                refuse('REFUSED: %s contains control flow or a reset in its text: no circuit may hold an if' % key)
            qc = qasm3.loads(text)
            for ins in qc.data:
                op = ins.operation
                if op.name in FORBIDDEN_OPS or getattr(op, 'condition', None) is not None:
                    refuse('REFUSED: %s contains %s: no circuit may hold an if or other control flow' % (key, op.name))
            if qasm3.dumps(qc) != text:
                refuse('REFUSED: %s does not load back to the same circuit (OpenQASM 3 bytes differ)' % ent['file'])
            x, y, z = lines[lab]
            allowed = {z, y, x}
            used = {qc.find_bit(q).index for ins in qc.data for q in ins.qubits if ins.operation.name != 'barrier'}
            if not used <= allowed:
                refuse('REFUSED: %s acts on qubits %s outside its line %s' % (key, sorted(used - allowed), lines[lab]))
            regs = {c.name: c.size for c in qc.cregs}
            if regs != e['registers']:
                refuse('REFUSED: %s has registers %s, the prediction %s' % (key, regs, e['registers']))
            got, want = I.isa_cost(qc), I.pinned_cost(spec)
            if tuple(got) != tuple(want):
                refuse('REFUSED: %s has two-qubit count/depth %s, pinned %s' % (key, got, want))
            out.append((cid, lab, qc, h))
    return out


# ================================================================================================
# service, instance and plan (guard b); confirmation (guard c)
# ================================================================================================
NO_KEY_REFUSAL = ('REFUSED: no IBM key is saved on this laptop: the service library found no saved account of the '
                  'channel %s. Save the key with %s (README_RUN.md step 4, its second command), then run this command '
                  'again. Nothing was sent' % (CHANNEL, LAUNCHER + ' save-account'))


def get_service(pinned):
    guard_runtime()
    pr = env_problems()
    if pr:
        refuse('REFUSED: ' + '; '.join(pr))
    if _STATE['service_factory'] is not None:
        return _STATE['service_factory']()
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime.accounts.exceptions import AccountNotFoundError
    try:
        return QiskitRuntimeService(channel=CHANNEL, instance=pinned)
    except AccountNotFoundError:
        # attack round 1, A10: no saved key is a plain message, not a traceback (nothing was asked of the service)
        refuse(NO_KEY_REFUSAL)


def require_pinned(s):
    pinned = s.get('instance')
    if not pinned:
        refuse('REFUSED: no instance is pinned in this folder\'s session file. Run save-account (or pin-instance) '
               'first, so that no instance is ever used by default')
    add_secret(pinned)
    return pinned


def instance_checks(svc, backend, pinned):
    try:
        active = svc.active_instance()
    except Exception:          # noqa: BLE001
        active = None
    if active != pinned:
        refuse('REFUSED: the service\'s active instance is not the pinned one (%s)' % (
            'it could not be read' if active is None else 'another instance'))
    if getattr(backend, '_instance', None) != pinned:
        refuse('REFUSED: the backend %s belongs to another instance than the pinned one (or reports none)' % backend.name)


def plan_checks(svc, pinned):
    """The pinned instance's plan, as the service reports it, must be the free Open Plan.  There is no option to
    allow another plan or to skip this check; a plan that cannot be read stops the command."""
    try:
        listing = list(svc.instances())
    except Exception as e:     # noqa: BLE001
        refuse('REFUSED: the plan of the pinned instance cannot be read (the instance listing failed: %s). '
               'Nothing was sent' % type(e).__name__)
    mine = [i for i in listing if isinstance(i, dict) and i.get('crn') == pinned]
    if len(mine) != 1:
        refuse('REFUSED: the plan of the pinned instance cannot be read (the listing shows it %d times). '
               'Nothing was sent' % len(mine))
    plan, pricing = mine[0].get('plan'), mine[0].get('pricing_type')
    pl = str(plan or '').strip().lower()
    if pl in ('', 'unknown', 'none', 'plan'):
        refuse('REFUSED: the plan of the pinned instance cannot be read (it reads %r). Nothing was sent' % (plan,))
    if pl != 'open':
        refuse('REFUSED: the pinned instance\'s plan is %r, not the Open Plan. This runner never sends to another '
               'plan. Nothing was sent' % (plan,))
    pr = str(pricing or 'unknown').strip().lower()
    if pr not in ('free', 'unknown'):
        refuse('REFUSED: the pinned instance\'s pricing reads %r, not free. Nothing was sent' % (pricing,))
    return {'plan': plan, 'pricing_type': pricing}


def estimate_seconds(total_shots):
    e = SECONDS_FIXED + SECONDS_PER_SHOT * total_shots
    return e, MARGIN * e


def usage_info(svc):
    """SPEC 11.5: the time the service says is left on the instance.  QiskitRuntimeService.usage() (0.51.0) returns the
    cloud usage record and adds 'usage_remaining_seconds' = max(limit (or allocation) - consumed, 0) only when the
    record holds a limit or an allocation.  Only the numbers are kept (the record may hold other fields; none is
    stored or printed).  {'read': bool, 'remaining_s', 'limit_s', 'consumed_s', 'limit_reached', 'error'}; read is
    False when the call raises or the remaining time is missing or not a number."""
    out = dict(read=False, remaining_s=None, limit_s=None, consumed_s=None, limit_reached=None, error=None)
    fn = getattr(svc, 'usage', None)
    if fn is None:
        out['error'] = 'the service object has no usage()'
        return out
    try:
        u = fn()
    except Exception as e:         # noqa: BLE001 -- unreadable: the caller prints a note and goes on
        out['error'] = mask('%s: %s' % (type(e).__name__, e))[:300]
        return out
    if not isinstance(u, dict):
        out['error'] = 'usage() returned %s, not a record' % type(u).__name__
        return out

    def num(key):
        v = u.get(key)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v in (float('inf'), float('-inf')):
            return None
        return float(v)
    out.update(remaining_s=num(USAGE_REMAINING_KEY),
               limit_s=num('usage_limit_seconds') if num('usage_limit_seconds') is not None
               else num('usage_allocation_seconds'),
               consumed_s=num('usage_consumed_seconds'),
               limit_reached=u.get('usage_limit_reached') if isinstance(u.get('usage_limit_reached'), bool) else None)
    if out['remaining_s'] is None:
        out['error'] = 'the usage record holds no number under %s' % USAGE_REMAINING_KEY
    else:
        out['read'] = True
    return out


def usage_text(u):
    if not u['read']:
        return 'cannot be read (%s)' % u['error']
    extra = [x for x in ('limit %.0f s' % u['limit_s'] if u['limit_s'] is not None else None,
                         'used %.0f s' % u['consumed_s'] if u['consumed_s'] is not None else None) if x]
    return '%.1f s left on the instance, as the service reports it%s%s' % (
        u['remaining_s'], ' (%s)' % ', '.join(extra) if extra else '',
        '; the service says the usage limit is reached' if u['limit_reached'] else '')


def _below_texts(left, limit):
    """(left, limit) as the refusals print them: to 0.1 s, or with as many more decimals as make a time left that is
    below the limit read as below it (check of RUN-2a, finding F4: 368.0999 s against 368.1 s)."""
    for d in range(1, 7):
        a, b = '%.*f' % (d, left), '%.*f' % (d, limit)
        if a != b:
            return a, b
    return repr(float(left)), repr(float(limit))


def time_left_problem(u, total_shots):
    """SPEC 11.5: a submission is refused when the time left can be read and is below MARGIN x the stage's estimate."""
    e, e2 = estimate_seconds(total_shots)
    e2 = round(e2, 6)              # attack round 1, A15: 1.5 x 35.6 is 53.4, not 53.400000000000006
    if u['read'] and u['remaining_s'] < e2:
        left, lim = _below_texts(u['remaining_s'], e2)
        return ('the time left on the instance, %s s as the service reports it, is below %.1f x the estimate of '
                'this job (%.1f s x %.1f = %s s)' % (left, MARGIN, e, MARGIN, lim))
    return None


def whole_round_estimate(parameters=None):
    """R13: the estimate of the whole round, by round 1's formula (estimate_seconds), from the shots per line of the
    parameters given (the pinned parameter file's 'parameters'; default su3manifest.PARAMS) and the circuits of each
    stage: Stage 0 on the six candidate lines, Stage 1 in its recorded form (its larger form) on two lines, Stage 2 on
    two lines.  ([(what, seconds)], total seconds, MARGIN x total)."""
    shots = (parameters or MF.PARAMS)['shots']['per_layout']
    parts = (('Stage 0 on the %d candidate lines' % N_CANDIDATES, N_CANDIDATES * len(stage_ids(0)) * int(shots['stage0'])),
             ('Stage 1 in its recorded form on two lines', 2 * len(stage_ids(1, 'recorded')) * int(shots['stage1'])),
             ('Stage 2 on two lines', 2 * len(stage_ids(2)) * int(shots['stage2'])))
    rows = [(what, estimate_seconds(n)[0]) for what, n in parts]
    total = sum(e for _w, e in rows)
    return rows, total, MARGIN * total


def whole_round_text(rows, total, total2):
    return '%s = %.1f s; x%.1f = %.1f s' % (' + '.join('%s %.1f s' % (w, e) for w, e in rows), total, MARGIN, total2)


def whole_round_problem(u, parameters=None):
    """R13: before Stage 0, the time left that the service reports must also cover MARGIN x the whole round's estimate;
    None when it does, or when the time left cannot be read (the screen says so and the submission goes ahead, as in
    round 1)."""
    rows, total, total2 = whole_round_estimate(parameters)
    total2 = round(total2, 6)      # attack round 1, A15: no floating-point tail in the comparison or the text
    if u['read'] and u['remaining_s'] < total2:
        left, lim = _below_texts(u['remaining_s'], total2)
        return ('the time left on the instance, %s s as the service reports it, is below %.1f x the estimate of the '
                'whole round (R13: %s%s)' % (left, MARGIN, whole_round_text(rows, total, total2),
                                             '' if lim == '%.1f' % total2 else ' = %s s' % lim))
    return None


def stage0_usage_lines(s, wd=None):
    """SPEC 11.5: Stage 0's recorded usage beside its estimate, for the Stage 1 and Stage 2 confirmation screens (a plain
    warning when it was more than STAGE0_USAGE_WARN times the estimate)."""
    r = _job(s, 0)
    if not r:
        return ['Stage 0 usage: no Stage 0 job is recorded in this folder']
    e, _e2 = estimate_seconds(int(r.get('shots_per_layout') or 0) * int(r.get('n_pubs') or 0))
    u = r.get('usage')
    if isinstance(u, bool) or not isinstance(u, (int, float)):
        return ['Stage 0 usage: estimate %.1f s, recorded usage %s (run: %s)' % (e, u, cmd('usage --stage 0', wd))]
    if u == 0:
        return ['Stage 0 usage: estimate %.1f s, recorded usage 0 s (the service may not have finished counting; '
                'run: %s)' % (e, cmd('usage --stage 0', wd))]
    out = ['Stage 0 usage: estimate %.1f s, recorded usage %.1f s (%.2f x the estimate)' % (e, u, u / e)]
    if u > STAGE0_USAGE_WARN * e:
        out.append('WARNING: Stage 0 used more than %.1f times its estimate, so this stage\'s estimate (2 s + 0.35 ms '
                   'per shot) is probably too low as well' % STAGE0_USAGE_WARN)
    return out


def _which_lines(stage, labels):
    """How a screen names the lines of a job: Stage 0's six candidates or the two selected lines."""
    if stage == 0:
        return 'the %d candidate lines %s' % (len(labels), ', '.join(labels))
    return 'the %d selected lines %s' % (len(labels), ' and '.join(labels))


def confirm(stage, backend_name, lines, labels, chosen, n_logical, n_pubs, shots, variant_text, plan, notes=(),
            screen=()):
    """The confirmation screen and the typed yes.  labels: the lines the job is sent on (stage_labels), each shown with
    its qubits.  screen: (label, text) rows shown after the plan (time left, the whole round's estimate at Stage 0,
    Stage 0 usage, pre-flight; SPEC 11.5 and 11.6, R13); notes: lines shown before the prompt (for example SPEC 11.2's
    'not the first attempt' note)."""
    total = shots * n_pubs
    e, e2 = estimate_seconds(total)
    say('\nabout to submit Stage %d (one job, %s):' % (stage, _which_lines(stage, labels)))
    say('  backend   %s' % backend_name)
    for lab in labels:
        say('  line %s    %s' % (lab, lines[lab]))
    say('  lines     chosen by %s' % chosen)
    say('  stage     %d%s' % (stage, variant_text))
    say('  circuits  %d logical x %d lines = %d' % (n_logical, len(labels), n_pubs))
    say('  shots     %d per circuit and line, %d in all' % (shots, total))
    say('  estimate  %.1f s of processor time (2 s + 0.35 ms per shot); with margin x%.1f: %.1f s' % (e, MARGIN, e2))
    say('  plan      %s (pricing %s); instance: the pinned one (not shown)' % (plan.get('plan'), plan.get('pricing_type')))
    for label, text in screen:
        say('  %-9s %s' % (label, text))
    for n in notes:
        say('  NOTE      %s' % n)
    stdin = sys.stdin
    if stdin is None or not stdin.isatty():
        refuse('REFUSED: the confirmation must be typed at a terminal; piped or redirected input is not accepted. '
               'Nothing was sent')
    try:
        ans = input('type yes to submit (this uses processor time on the pinned instance): ')
    except EOFError:
        ans = ''
    if ans.strip() != 'yes':
        refuse('not submitted (nothing was sent)')


# ================================================================================================
# samplers and options (guard h)
# ================================================================================================
def expected_options(gate_twirling, shots):
    return {'gate_twirling': bool(gate_twirling), 'measure_twirling': False, 'dynamical_decoupling': True,
            'dd_sequence': 'XY4', 'default_shots': int(shots)}


def make_sampler(kind, backend, gate_twirling, shots, seed=None, local=False):
    """(sampler, options record read back from the sampler).  kind 'primary' = SamplerV2 (the SU(2) round's),
    'fallback' = the client-side sampler; the options are those of SPEC 6 and nothing else."""
    import qiskit_ibm_runtime as QIR
    if kind == 'primary':
        s = QIR.SamplerV2(mode=backend)
        o = s.options
    elif kind == 'fallback':
        from qiskit_ibm_runtime import executor_sampler
        from qiskit_ibm_runtime.options_models import SamplerOptions
        o = SamplerOptions()
        s = None
    else:
        refuse('REFUSED: unknown sampler %r' % kind)
    o.default_shots = int(shots)
    o.twirling.enable_gates = bool(gate_twirling)
    o.twirling.enable_measure = False
    o.dynamical_decoupling.enable = True
    o.dynamical_decoupling.sequence_type = 'XY4'
    if local and seed is not None and kind == 'primary':
        o.simulator.seed_simulator = int(seed)
    if kind == 'fallback':
        s = executor_sampler.Sampler(mode=backend, options=o)
        o = s.options
    got = {'gate_twirling': bool(o.twirling.enable_gates), 'measure_twirling': bool(o.twirling.enable_measure),
           'dynamical_decoupling': bool(o.dynamical_decoupling.enable),
           'dd_sequence': str(o.dynamical_decoupling.sequence_type), 'default_shots': int(o.default_shots)}
    want = expected_options(gate_twirling, shots)
    if got != want:
        refuse('REFUSED: the sampler options read back as %s, not %s' % (got, want))
    return s, dict(got, sampler=SAMPLER_CLASSES[kind], kind=kind)


PREFLIGHT_PROGRAM_ID = 'sampler'               # the program id SamplerV2 sends (sampler.py: _program_id)


def preflight(sampler, kind, backend, pubs, opts):
    """SPEC 11.6: the checks qiskit-ibm-runtime 0.51.0 runs on a job before sending it, run here on the exact pubs that
    would be sent, before the confirmation screen and before any marker.  As SamplerV2.run and BasePrimitiveV2._run
    do them: SamplerPub.coerce on every pub; validate_classical_registers(pubs); validate_no_dd_with_dynamic_circuits
    (circuits, options); for a backend that is not a simulator, validate_rzz_pubs(pubs) and validate_isa_circuits
    ([circuit], backend.target) per pub; backend.check_faulty(circuit) per pub where the backend has it (an IBMBackend
    reads the day's faulty qubits and couplers from the service); then the request body turned into bytes with the
    library's RuntimeEncoder, as api/rest/runtime.py program_run does (json.dumps(payload, cls=RuntimeEncoder)).
    For the primary sampler the body is built as the sampler builds it ({'pubs': ..., plus the options' program
    inputs}); for the fallback (client-side) sampler, whose own body is built after the marker by its preparation
    step, the same pubs are encoded as the primary sampler would send them.  A failure refuses with nothing sent and
    no marker, naming the check.  Returns {'checks': [...], 'bytes': n, 'seconds': s}."""
    from qiskit.primitives.containers.sampler_pub import SamplerPub
    from qiskit_ibm_runtime import RuntimeEncoder
    from qiskit_ibm_runtime.utils.utils import is_simulator
    from qiskit_ibm_runtime.utils.validations import (validate_classical_registers, validate_isa_circuits,
                                                      validate_no_dd_with_dynamic_circuits, validate_rzz_pubs)
    t0 = time.time()
    done = []

    def step(name, fn):
        try:
            r = fn()
        except Exception as e:     # noqa: BLE001 -- any failure here stops the submission before anything is sent
            refuse('REFUSED: the pre-flight check %s failed: %s. Nothing was sent and no marker was written; this is '
                   'the check the library runs before sending (SPEC 11.6)' % (name, mask('%s: %s' % (
                       type(e).__name__, e))[:500]))
        done.append(name)
        return r
    coerced = step('SamplerPub.coerce', lambda: [SamplerPub.coerce(p, None) for p in pubs])
    circuits = [p.circuit for p in coerced]
    step('validate_classical_registers', lambda: validate_classical_registers(coerced))
    options = getattr(sampler, 'options', None)
    step('validate_no_dd_with_dynamic_circuits', lambda: validate_no_dd_with_dynamic_circuits(circuits, options))
    simulator = bool(is_simulator(backend))
    if not simulator:
        step('validate_rzz_pubs', lambda: validate_rzz_pubs(coerced))
        if getattr(backend, 'target', None):
            step('validate_isa_circuits', lambda: [validate_isa_circuits([c], backend.target) for c in circuits])
    if hasattr(backend, 'check_faulty'):
        step('check_faulty', lambda: [backend.check_faulty(c) for c in circuits])

    def body():
        inputs = {'pubs': coerced}
        try:
            from dataclasses import asdict
            from qiskit_ibm_runtime.base_primitive import BasePrimitiveV2
            if kind == 'primary' and isinstance(sampler, BasePrimitiveV2):
                inputs.update(sampler._options_class._get_program_inputs(asdict(sampler.options)))
            else:
                inputs['options'] = {k: v for k, v in opts.items() if k not in ('sampler', 'kind')}
        except ImportError:        # pragma: no cover -- the pinned library has both
            inputs['options'] = dict(opts)
        payload = {'program_id': PREFLIGHT_PROGRAM_ID, 'params': inputs, 'backend': getattr(backend, 'name', None)}
        return len(json.dumps(payload, cls=RuntimeEncoder).encode('utf-8'))
    n = step('RuntimeEncoder (the request body as bytes)', body)
    return {'checks': done, 'bytes': n, 'seconds': round(time.time() - t0, 1), 'simulator': simulator}


def _is_submission_refusal(exc):
    """True only for the error qiskit-ibm-runtime 0.51.0 raises when the submission request itself (the POST of
    program_run) is answered 400 or 422.  Both samplers send through QiskitRuntimeService._run, which does

        except RequestsApiError as ex:
            if ex.status_code == 404: raise RuntimeProgramNotFound(...) from None
            raise IBMRuntimeError(f"Failed to run program: {ex}") from None

    so the match is: the exception sampler.run raised is exactly an IBMRuntimeError (not a subclass), its message
    (args[0]) starts 'Failed to run program: ', it was raised 'from None' (no __cause__, context suppressed), and its
    __context__ is a RequestsApiError with status_code 400 or 422.  The earlier GETs of _run (usage, backend
    status) raise a bare RequestsApiError or another text, and a 4xx from anywhere else in the chain is not
    looked at (SPEC 11.4: a 403, 404, 413 or 429 does not open the fallback)."""
    try:
        from qiskit_ibm_runtime.exceptions import IBMRuntimeError
        from qiskit_ibm_runtime.api.exceptions import RequestsApiError
    except ImportError:            # pragma: no cover -- the pinned library is always installed
        return False
    ctx = exc.__context__
    # the message as raised (QiskitError.__str__ returns its repr, in quotes, so str(exc) is not used)
    text = exc.args[0] if exc.args and isinstance(exc.args[0], str) else ''
    return (type(exc) is IBMRuntimeError and text.startswith('Failed to run program: ')
            and exc.__cause__ is None and bool(exc.__suppress_context__)
            and isinstance(ctx, RequestsApiError) and getattr(ctx, 'status_code', None) in REFUSED_STATUS_CODES)


def classify_failure(exc):
    """'refused' (the service answered 400 or 422 to the submission request itself: _is_submission_refusal),
    'client' (raised by the library before anything was sent: input validation or client-side preparation), or
    'unknown' (everything else: the job may exist).  Whatever the class, a marker is removed only after the
    account's job list was read and showed no job (submit_stage)."""
    if _is_submission_refusal(exc):
        return 'refused'
    seen, e = set(), exc
    chain = []
    while e is not None and id(e) not in seen:
        seen.add(id(e))
        chain.append(e)
        e = e.__cause__ or e.__context__
    for e in chain:
        if _is_client_class(type(e)):
            return 'client'
    return 'unknown'


def _is_client_class(cls):
    """SPEC 12.12: the library's own 'before sending' classes, by class name and module (CLIENT_FAILURE_CLASSES), or
    any class of a module in CLIENT_FAILURE_MODULES.  A class of the same name from another module does not count."""
    name, mod = cls.__name__, cls.__module__ or ''
    return (name, mod) in CLIENT_FAILURE_CLASSES or mod in CLIENT_FAILURE_MODULES


def _parse_utc(text):
    """A time the runner itself wrote with utc() as an aware datetime, or None when it cannot be read."""
    if not isinstance(text, str) or not UTC_RE.fullmatch(text):
        return None
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def _utc_text(t):
    return t.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _created_utc(job):
    """The creation time of a job of the service as '<UTC>' (RuntimeJobV2.creation_date in 0.51.0: an aware local
    datetime, from the job record the list or job() returned), or None when it cannot be read."""
    try:
        c = job.creation_date
        if isinstance(c, datetime.datetime):
            if c.tzinfo is None:          # read as UTC, as the library's own converters read a naive server time
                c = c.replace(tzinfo=datetime.timezone.utc)
            return _utc_text(c)
    except Exception:              # noqa: BLE001 -- unreadable: the caller says so
        pass
    return None


def account_job_look(svc, backend_name, started_utc, until_utc=None, exclude=(), after_s=JOB_LIST_MARGIN_S):
    """SPEC 11.4 and 12.5: the account's job list, jobs on this backend created since JOB_LIST_MARGIN_S (ten minutes)
    before the marker and, with until_utc, up to after_s (ten minutes unless given) after until_utc.  QiskitRuntimeService.jobs
    (0.51.0) takes limit (None: every page), backend_name, created_after and created_before (datetimes; one with a zero
    UTC offset is sent as UTC by utils.converters.local_to_utc) and returns the active instance's jobs, pending and
    finished alike (pending=None).  Ids in exclude (the jobs that a folder under hardware_run/ records) are left out
    of 'ids' and listed under 'known'.  {'read': bool, 'ids': [...], 'known': [...], 'created': {id: '<UTC>'},
    'since', 'until', 'error'}; read is False when a time cannot be read or the call raises (then a marker stays)."""
    t = _parse_utc(started_utc)
    out = dict(read=False, ids=[], known=[], created={}, since=None, until=None, error=None)
    if t is None:
        out['error'] = 'the marker\'s time %r cannot be read' % (started_utc,)
        return out
    t = t - datetime.timedelta(seconds=JOB_LIST_MARGIN_S)
    out['since'] = _utc_text(t)
    kw = dict(limit=None, backend_name=backend_name, created_after=t, pending=None)
    if until_utc is not None:
        u = _parse_utc(until_utc)
        if u is None:
            out['error'] = 'the time %r cannot be read' % (until_utc,)
            return out
        u = u + datetime.timedelta(seconds=after_s)
        out['until'] = _utc_text(u)
        kw['created_before'] = u
    try:
        found = list(svc.jobs(**kw))
        for j in found:
            jid = str(j.job_id())
            (out['known'] if jid in exclude else out['ids']).append(jid)
            out['created'][jid] = _created_utc(j)
    except Exception as e:         # noqa: BLE001 -- any failure: the list was not read
        out.update(ids=[], known=[], created={}, error=mask('%s: %s' % (type(e).__name__, e))[:300])
        return out
    out['read'] = True
    return out


def _look_text(look, backend_name):
    if not look['read']:
        return 'the account\'s job list could not be read (%s)' % look['error']
    known = (' (left out: %d job(s) that a folder under hardware_run/ records)' % len(look['known'])
             if look.get('known') else '')
    if look['ids']:
        return 'the account\'s job list shows %d job(s) on %s since %s UTC that no folder records: %s%s' % (
            len(look['ids']), backend_name, look['since'], ', '.join(look['ids']), known)
    return 'no job was found in the account\'s job list on %s since %s UTC that a folder does not record%s' % (
        backend_name, look['since'], known)


# ================================================================================================
# submission (guards a-h together)
# ================================================================================================
# R9: the values each of round 1's three consequences can take in a validation that reads PASS (su3analysis)
CONSEQUENCE_VALUES = {'stage1_variant': ('look', 'recorded'), 'stage2_looked_arms': ('kept', 'dropped'),
                      'gate_randomisation': ('on', 'off')}


def recorded_consequences(s):
    """R9: round 1's three consequences as the folder's Stage 0 validation records them ({name: value}), or None when
    the record holds no validation or any of the three is not one of its values (a FAIL records None for each)."""
    cons = ((s or {}).get('validation') or {}).get('consequences')
    if not isinstance(cons, dict):
        return None
    out = {c: cons.get(c) for c in CONSEQUENCE_VALUES}
    if any(out[c] not in vals for c, vals in CONSEQUENCE_VALUES.items()):
        return None
    return out


def stage_plan(k, s):
    """(variant, dropped arms, gate_twirling, notes) of the Stage k job, fixed by Stage 0's validation (R9: round 1's
    three consequences, computed on the two selected lines).  When the validation records no valid consequences (no
    validation, a FAIL, or an edited record) the plan is round 1's plain one and notes says why; such a folder is
    locked (lock_problems), and a record of a job sent under it carries a deviation (deviation_records)."""
    if k == 0:
        return 'look', [], True, []
    cons = recorded_consequences(s)
    if cons is None:
        return 'look', [], True, ['the Stage 0 validation of this folder records no valid consequences']
    variant = cons['stage1_variant'] if k == 1 else 'look'
    dropped = list(LOOKED_ARMS_STAGE2) if (k == 2 and cons['stage2_looked_arms'] == 'dropped') else []
    twirl = cons['gate_randomisation'] == 'on'
    return variant, dropped, twirl, []


def pub_labels(rec):
    """The lines a job ran on: the labels of its recorded pubs, in the pinned order (CANDIDATES), any other label after
    them.  [] for a record without pubs."""
    seen = []
    for p in (rec or {}).get('pubs') or []:
        if isinstance(p, (list, tuple)) and len(p) >= 2 and p[1] not in seen:
            seen.append(p[1])
    return [lab for lab in CANDIDATES if lab in seen] + sorted(str(x) for x in seen if x not in CANDIDATES)


def recorded_selection(s):
    """R8: the two lines of the selection that the folder's Stage 0 validation records (selected_lines, also under its
    consequences), or None when it records no such selection: two different candidate labels in the pinned order,
    the same in both places."""
    v = (s or {}).get('validation') or {}
    sel, again = v.get('selected_lines'), (v.get('consequences') or {}).get('selected_lines')
    if not isinstance(sel, list) or sel != again or len(sel) != 2 or len(set(map(str, sel))) != 2:
        return None
    if any(x not in CANDIDATES for x in sel) or [x for x in CANDIDATES if x in sel] != sel:
        return None
    return list(sel)


def stage_labels(k, s):
    """The lines the Stage k job is sent on (BC4, R5, R8): Stage 0 on the six candidate lines of the folder, in the
    pinned order (CANDIDATES, the export's order); Stages 1 and 2 on the two lines of the recorded selection and on no
    other line (no command accepts lines for them; the selection was worked out again from the stored Stage 0 counts
    by rederive_problems before this is called); Stage 2 only on exactly the lines the Stage 1 job ran on (R12).
    Refuses when there is no such list."""
    if k == 0:
        bad = candidate_lines_problem(s.get('lines'))
        if bad:
            refuse('REFUSED: Stage 0 is sent on the six candidate lines %s of the pinned export, and this folder records %s; '
                   'nothing was sent' % (', '.join(CANDIDATES), bad))
        return list(CANDIDATES)
    sel = recorded_selection(s)
    if sel is None:
        refuse('REFUSED: the Stage 0 validation of this folder records no selection of two candidate lines, so Stage %d '
               'has no lines to run on (R8: Stages 1 and 2 run on the first two candidates that pass the check, as '
               'validate records them; no command accepts lines for them). Nothing was sent' % k)
    if k == 2:
        ran = pub_labels(_job(s, 1))
        if ran != sel:
            refuse('REFUSED: the Stage 1 job ran on lines %s, and the recorded selection is %s; Stage 2 runs on exactly '
                   'the lines of the Stage 1 job (R12). Nothing was sent' % (' and '.join(ran) or 'none',
                                                                               ' and '.join(sel)))
    return sel


def _and(labels):
    return ' and '.join(map(str, labels)) if labels else 'none'


def sent_export_index(rec, wd=None):
    """(path, pinned hashes, problem) of the export index a job was sent from: the index its record names
    (export.folder, relative to the package folder, or for a rehearsal to its work folder wd; export.index_file), read
    with su3manifest.pinned_hashes, which must hash to the index sha256 the record holds.  When it cannot be read back at
    that hash: (None, None, the reason in words, naming the file once and saying that it differs from the export the job
    was sent from).  Attack round 1, A7."""
    ex = (rec or {}).get('export') or {}
    folder, name, want = ex.get('folder'), ex.get('index_file'), ex.get('index_sha256')
    if not folder or not name or not want:
        return None, None, 'the job record names no pinned export (export folder, index file and index sha256)'
    tried = []
    for base in (repo(), Path(wd) if wd is not None else None):
        if base is None:
            continue
        p = (Path(base) / folder / name)
        if not p.is_file():
            continue
        try:
            ph = MF.pinned_hashes(str(p), verify_files=False)
        except (ValueError, OSError, KeyError) as e:
            tried.append('the export index %s differs from the one the job was sent from (it cannot be read as an export '
                         'index: %s)' % (rel_path(p, wd), type(e).__name__))
            continue
        if ph['index_sha256'] != want:
            tried.append('the export index %s differs from the one the job was sent from (it hashes to %s..., the job '
                         'record holds %s...)' % (rel_path(p, wd), ph['index_sha256'][:12], str(want)[:12]))
            continue
        return p, ph, None
    return None, None, ('; '.join(tried) if tried else 'the export index %s/%s that the job was sent from is not found'
                        % (folder, name))


def _restore_text(rec):
    """Attack round 1, A7: the next step after an export that differs from (or is missing beside) the one a job was sent
    from."""
    folder = ((rec or {}).get('export') or {}).get('folder') or 'isa/<backend>'
    return ('Restore it with git (git checkout -- %s; %s lists the files that differ from their committed versions), '
            'then run this command again' % (folder, cmd('check-prereg')))


def export_readback_problem(rec, wd=None):
    """Check round 2, R3: the reason, in words, when the export index that the job record rec names (its export folder,
    index file and index sha256, all three) is missing or cannot be read back at the hash recorded at submission
    (sent_export_index); None when it reads back, and None for a record that names no export (nothing could be restored
    for such a record: it keeps its R12 deviation).  An analysis of Stage 1 or 2 refuses on it, as the Stage 0 analysis
    does, and a lock message that rests on it gives the step that restores the export."""
    ex = (rec or {}).get('export') or {}
    if not (ex.get('folder') and ex.get('index_file') and ex.get('index_sha256')):
        return None
    _p, ph, why = sent_export_index(rec, wd)
    return why if ph is None else None


def _cannot_compare_text(j, why):
    """R12's words for a Stage j job whose export index cannot be read back (why: sent_export_index's reason)."""
    return 'the pubs of the Stage %d job cannot be compared with the export it was sent from: %s (R12)' % (j, why)


def pub_list_problem(j, rec, labels, wd=None):
    """Attack round 1, A4 (R12, lock and deviation alike): None when the pubs of the Stage j job record rec are exactly
    the pinned list of the stage on the lines labels: n_pubs equals the number of pubs equals n_logical times the number
    of lines; n_logical equals the number of circuits of the stage in the job's form (variant), less its dropped arms and
    the arms left out under the fallback; every (circuit, line) once, in the order the runner sends them (circuit by
    circuit, line by line); each with the sha256 of the export index the job was sent from.  Else the problem."""
    pubs = (rec or {}).get('pubs') or []
    entries = _pred_entries(j)
    left_out = set(rec.get('dropped_arms') or []) | set(rec.get('omitted_arms') or [])
    try:
        ids = [i for i in stage_ids(j, rec.get('variant') if j == 1 else 'look') if entries[i]['arm'] not in left_out]
    except (KeyError, ValueError, TypeError) as e:
        return 'the Stage %d job record names a form %r that has no list of circuits (%s) (R12)' % (
            j, rec.get('variant'), type(e).__name__)
    want = [(cid, lab) for cid in ids for lab in labels]
    n_pubs, n_logical = rec.get('n_pubs'), rec.get('n_logical')
    if not (isinstance(n_logical, int) and n_logical == len(ids) and len(pubs) == n_pubs == n_logical * len(labels)):
        return ('the Stage %d job record holds %d pubs, n_pubs %s and n_logical %s; the stage in its form sends %d '
                'circuits on each of %d lines, %d pubs (R12)' % (j, len(pubs), n_pubs, n_logical, len(ids), len(labels),
                                                                  len(want)))
    got = [(p[0], p[1]) if isinstance(p, (list, tuple)) and len(p) >= 3 else None for p in pubs]
    if None in got or len(set(got)) != len(got):
        dup = sorted({'%s on line %s' % x for x in got if x and got.count(x) > 1})
        return 'the Stage %d job record names a circuit on a line more than once (%s) (R12)' % (
            j, ', '.join(dup) or 'a pub without circuit and line')
    if got != want:
        miss = [x for x in want if x not in got]
        extra = [x for x in got if x not in want]
        parts = (['missing %s' % ', '.join('%s on line %s' % x for x in miss[:4])] if miss else []) + \
                (['not pinned %s' % ', '.join('%s on line %s' % x for x in extra[:4])] if extra else []) + \
                (['in another order'] if not miss and not extra else [])
        return 'the Stage %d job record\'s pubs are not the pinned list of the stage (%s) (R12)' % (j, '; '.join(parts))
    _p, ph, why = sent_export_index(rec, wd)
    if ph is None:
        return _cannot_compare_text(j, why)
    bad = [p for p in pubs if (ph['circuits'].get('%s__%s' % (p[0], p[1])) or {}).get('sha256') != p[2]]
    if bad:
        return ('the Stage %d job record holds %d pub(s) whose sha256 is not the pinned one of the export it was sent '
                'from (%s) (R12)' % (j, len(bad), ', '.join('%s on line %s' % (p[0], p[1]) for p in bad[:4])))
    return None


def ran_on_problem(j, rec, s, wd=None):
    """R12: None when the Stage j job rec ran on exactly its lines (the labels of its recorded pubs, pub_labels):
    Stage 0 on the six pinned candidates in the pinned order; Stage 1 on the two lines of the recorded selection; Stage
    2 on exactly the lines of the folder's Stage 1 job, which are the recorded selection; and (attack round 1, A4) when
    its pubs are exactly the pinned list of the stage on those lines (pub_list_problem).  Else the text of the
    problem (a lock before a submission, a deviation of a record that shows it)."""
    return _ran_on_lines_problem(j, rec, s) or pub_list_problem(j, rec, pub_labels(rec), wd)


def _ran_on_lines_problem(j, rec, s):
    ran = pub_labels(rec)
    if j == 0:
        if ran != list(CANDIDATES):
            return ('the Stage 0 job ran on lines %s, not on exactly the six pinned candidate lines %s (R12)' % (
                ', '.join(ran) or 'none', ', '.join(CANDIDATES)))
        return None
    sel = recorded_selection(s)
    if sel is None:
        return ('the Stage %d job ran on lines %s, and the Stage 0 validation of this folder records no selection of two '
                'candidate lines (R8, R12)' % (j, _and(ran)))
    if j == 2:
        ran1 = pub_labels(_job(s, 1))
        if ran != ran1:
            return 'the Stage 2 job ran on lines %s, not on exactly the lines of the Stage 1 job, %s (R12)' % (
                _and(ran), _and(ran1))
    if ran != sel:
        return 'the Stage %d job ran on lines %s, not on exactly the recorded selection, %s (R8, R12)' % (
            j, _and(ran), _and(sel))
    return None


def round_ended_at_stage0(s, wd=None):
    """Attack round 1, A12: the text of the refusal of Stages 1 and 2 when round 2 has ended at Stage 0 in this folder (a
    final validation of the folder's Stage 0 job that reads FAIL, or a Stage 0 result that fetch refused: NO VERDICT);
    None otherwise."""
    j0 = _job(s, 0) or {}
    v = s.get('validation') or {}
    nxt = next_step(s, '%s (the look at the account\'s job list), then the folder\'s records are committed; show this '
                       'to Claude' % cmd('look-again', wd))
    if j0.get('counts_refused') and not j0.get('counts_sha256'):
        return ('Stage 0 of round 2 reads NO VERDICT (fetch refused the result of job %s); round 2 ends here and Stages 1 '
                'and 2 are not sent (R10). Nothing was sent. %s' % (j0.get('id'), nxt))
    if v.get('verdict') == 'FAIL' and v.get('final') is True and j0 and v.get('job_id') == j0.get('id'):
        return ('Stage 0 of round 2 read FAIL (%s of %s candidates passed the check, job %s); round 2 ends here and '
                'Stages 1 and 2 are not sent (R7, R10). Nothing was sent. %s' % (
                    v.get('n_passed'), v.get('n_candidates') or N_CANDIDATES, j0.get('id'), nxt))
    return None


def lock_problems(k, s, local, allow_after_fail=False, wd=None):
    """allow_after_fail (a rehearsal only): Stage 2 may follow a Stage 1 whose verdict does not open it
    (stage1_opens_stage2; SPEC 18).  Round 2 (R8, R9, R12): Stages 1 and 2 are also locked unless the validation
    records a selection of two candidate lines and round 1's three consequences, and unless every earlier job of the
    folder ran on exactly its lines (ran_on_problem)."""
    out = []
    if k >= 1:
        ended = round_ended_at_stage0(s, wd)
        if ended:
            # attack round 1, A12: after a final Stage 0 FAIL (or a Stage 0 result that fetch refused) round 2 has ended;
            # the refusal says so, and what comes next, alone
            return [ended]
        v = s.get('validation') or {}
        if v.get('verdict') == 'PASS':
            if recorded_selection(s) is None:
                out.append('Stage %d is locked: the Stage 0 validation records no selection of two candidate lines in '
                           'the pinned order (selected_lines %s, under its consequences %s; R8)' % (
                               k, v.get('selected_lines'), (v.get('consequences') or {}).get('selected_lines')))
            if recorded_consequences(s) is None:
                out.append('Stage %d is locked: the Stage 0 validation records consequences %s, not round 1\'s three '
                           'consequences with their values (R9)' % (k, v.get('consequences')))
        for j in range(k):
            rec = _job(s, j)
            bad = ran_on_problem(j, rec, s, wd) if rec else None
            if bad:
                # check round 2, R3: when the lock rests on an export that cannot be read back as it was at the
                # submission, the message gives the step that restores it (as the analysis' refusal does)
                why = export_readback_problem(rec, wd)
                out.append('Stage %d is locked: %s%s' % (
                    k, bad, '. ' + _restore_text(rec) if why and bad == _cannot_compare_text(j, why) else ''))
    if k >= 1:
        v = s.get('validation')
        j0 = _job(s, 0)
        if not v or v.get('verdict') != 'PASS':
            out.append('Stage %d is locked until Stage 0 is validated with a PASS in this folder' % k)
        elif v.get('final') is not True:
            # SPEC 11.1: only a record made with the files as they were when the job was sent unlocks anything
            out.append('Stage %d is locked: the Stage 0 validation was made after a change of the code, the predictions, '
                       'the parameter file or the pre-registration since the Stage 0 job was sent, so it is not final '
                       'and unlocks nothing (run %s again with the files as sent)' % (k, cmd('validate', wd)))
        elif not j0 or v.get('job_id') != j0.get('id'):
            out.append('the validation does not belong to this folder\'s Stage 0 job')
        elif not local and v.get('local'):
            out.append('a rehearsal\'s validation does not unlock a device job')
    if k == 2:
        a = s.get('analysis_stage1')
        j1 = _job(s, 1)
        if j1 and j1.get('counts_refused') and not j1.get('counts_sha256'):
            # attack round 1, A3: a Stage 1 result that fetch refused is a NO VERDICT, which opens nothing (SPEC 18)
            out.append('Stage 2 is locked: fetch refused the result of the Stage 1 job %s, so Stage 1 reads NO VERDICT, '
                       'and a Stage 1 NO VERDICT opens nothing (SPEC 18)' % j1.get('id'))
        elif not a or not j1 or a.get('job_id') != j1.get('id'):
            out.append('Stage 2 is locked until Stage 1 is analysed in this folder')
        elif a.get('final') is not True:
            out.append('Stage 2 is locked: the Stage 1 analysis was made after a change of the code, the predictions, '
                       'the parameter file or the pre-registration since the Stage 1 job was sent, so it is not final '
                       'and unlocks nothing (run %s again with the files as sent)' % cmd('analyze-stage1', wd))
        elif not stage1_opens_stage2(a.get('verdict')) and not (local and allow_after_fail):
            if stage2_requires_pass():
                out.append('Stage 2 is locked: the parameters require a Stage 1 PASS, and Stage 1 reads %s' % a.get('verdict'))
            else:
                # SPEC 18: Stage 2 follows a final Stage 1 verdict, PASS or FAIL; a Stage 1 without one opens nothing
                out.append('Stage 2 is locked: Stage 2 is sent only after a Stage 1 analysis that reads PASS or FAIL, '
                           'and Stage 1 reads %s' % a.get('verdict'))
        elif not local and a.get('local'):
            out.append('a rehearsal\'s Stage 1 analysis does not unlock a device job')
    for j in range(k):
        rec = _job(s, j)
        if rec and (rec.get('backend'), rec.get('lines')) != (s.get('backend'), s.get('lines')):
            out.append('the Stage %d job ran on %s lines %s, and this folder now records %s lines %s' % (
                j, rec.get('backend'), rec.get('lines'), s.get('backend'), s.get('lines')))
    return out


def _hw_name(folder, root):
    try:
        name = Path(folder).relative_to(root).as_posix()
    except ValueError:
        return str(folder)
    return HW_ITSELF if name in ('', '.') else name       # a session in hardware_run/ itself is named in words


def _hw_shown(name):
    """A folder under hardware_run/ as a message of check round 2 names it, from its name relative to hardware_run/
    (_hw_name): 'hardware_run/<name>', or 'hardware_run/ itself'."""
    return name if name == HW_ITSELF else 'hardware_run/%s' % name


def rehearsal_session_problems():
    """Check round 2, R1, for the gate: one problem for every session file under this package's hardware_run/
    (hw_root(); round1_record/ and the stored rehearsal folders are not under it) that says it is a rehearsal (local).
    The runner never writes a rehearsal there (rehearse, lines --fake and export-isa --fake refuse a folder under
    hardware_run/), and earlier_attempts and further_attempt_text judge such a session by the rule of a device session;
    the gate names its folder, so that it is moved out before anything is sent."""
    out = []
    for _folder, name, s2 in _hw_sessions():
        if s2 and s2.get('local'):
            out.append('the session file of %s says that it is a rehearsal (local), and the runner never writes a '
                       'rehearsal under hardware_run/: while it lies there it is counted as a device session (it may '
                       'record an earlier attempt). %s' % (
                           _hw_shown(name), 'Show this to Claude before anything is moved (that session file lies in '
                           'hardware_run/ itself)' if name == HW_ITSELF else
                           'Move the folder %s out of hardware_run/, or show this to Claude' % _hw_shown(name)))
    return out


def _hw_sessions():
    """[(folder, name, session dict or None)] for every session file below hardware_run/ (None: it cannot be read or
    is not a JSON object) and, SPEC 12.12 (runner re-attack, finding 8), for every folder there that cannot be listed
    (None: it may hold a session; pathlib's rglob passes over such a folder in silence, os.walk reports it).  Names are
    relative to hardware_run/; an identifier read from another session is masked from then on."""
    root = hw_root()
    out = []
    if not root.is_dir():
        return out
    unreadable = []
    for dp, dn, fn in os.walk(root, onerror=lambda e: unreadable.append(e.filename)):
        dn.sort()
        if SESSION not in fn:
            continue
        folder = Path(dp)
        try:
            s2 = json.loads((folder / SESSION).read_text())
            if not isinstance(s2, dict):
                raise ValueError('not a JSON object')
        except (OSError, ValueError):
            s2 = None
        if s2 is not None and s2.get('instance'):
            add_secret(s2['instance'])
        out.append((folder, _hw_name(folder, root), s2))
    for u in unreadable:
        out.append((Path(u), _hw_name(u, root), None))
    return sorted(out, key=lambda x: x[1])


def _job_ids_of(s2):
    """The job ids a session records as jobs (every stage, ended jobs and a pending marker with an id included; orphan
    jobs are not its own)."""
    ids = []
    for k in STAGES:
        for r in [s2.get('job_stage%d' % k), s2.get('job_stage%d_pending' % k)] + list(s2.get('ended_stage%d' % k) or []):
            if isinstance(r, dict) and r.get('id'):
                ids.append(str(r['id']))
    return ids


def recorded_job_ids(wd=None):
    """{job id: [folder names]} of every job that a session under hardware_run/ records, and the session of wd (where
    it lies elsewhere).  SPEC 12.5 and 12.6: the looks at the account's job list leave these out (a job that another
    folder records is not this folder's lost submission), and resolve-pending --id refuses an id found here."""
    out = {}
    seen = set()
    for folder, name, s2 in _hw_sessions():
        seen.add(str(folder.resolve()))
        for jid in _job_ids_of(s2 or {}):
            out.setdefault(jid, []).append(name)
    if wd is not None and str(Path(wd).resolve()) not in seen and (Path(wd) / SESSION).exists():
        for jid in _job_ids_of(load_session(wd)):
            out.setdefault(jid, []).append('this folder')
    return out


def earlier_attempts(k, wd, ref_utc=None, copies=None):
    """SPEC 11.2: the folders below hardware_run/ (other than wd) whose session records a device job of Stage k,
    or a pending submission of it, started at or before ref_utc (None: at any time), or at a time that cannot be
    read; a session file that cannot be read counts.  Jobs moved to ended_stage<k> do not count, unless such a record
    holds a result (attack round 1, A1: returned_result_records).  Check round 2, R1: a session file under
    hardware_run/ that says it is a rehearsal (local) is not passed over: the runner never writes a rehearsal there, so
    it is judged by this same rule of a device session (and the gate names it: rehearsal_session_problems).  SPEC 17.1
    (replacing 15.3 and 16.5): copies are recognised stage by stage, record by record.  A
    Stage k job or pending marker of another folder is the same submission as one of wd's when it carries a job id that
    wd holds in a record of a Stage k submission (submission_records(wd's session, k): job, marker, ended, refused,
    cleared, not sent, wrongly recorded), or, when it carries no job id, when its marker time (started_utc) is one that
    wd holds in such a record.  Such a record is not an earlier attempt, and its folder's name is appended once to the
    list copies when one is given ("a copy of this folder", information); every other Stage k job or marker of that
    folder is judged by the rule of 11.2 above, whatever else the two folders share.  Only folder names relative to
    hardware_run/ are returned: the contents of another folder's session are never printed.  Times are compared as the
    UTC strings the runner itself writes."""
    out = []
    here = Path(wd).resolve()
    mine = load_session(wd) if (Path(wd) / SESSION).exists() else {}
    own = submission_records(mine, k)
    ids = {str(r['id']) for r in own if r.get('id')}
    times = {str(r['started_utc']) for r in own if r.get('started_utc')}
    for folder, name, s2 in _hw_sessions():
        try:
            if folder.resolve() == here:
                continue
        except OSError:
            pass
        if s2 is None:
            out.append(name)       # unreadable (the session file or the folder itself): it may record an earlier job
            continue
        # check round 2, R1: a session here that says 'local' is judged like every other session under hardware_run/
        recs = [r for r in (s2.get('job_stage%d' % k), s2.get('job_stage%d_pending' % k)) if r]
        # attack round 1, A1: a job that returned a result counts there too, whatever list its record lies in
        recs += [r for _j, _w, r in returned_result_records(s2, k)]
        earlier = False
        for rec in recs:
            if isinstance(rec, dict) and (str(rec['id']) in ids if rec.get('id') else
                                          bool(rec.get('started_utc')) and str(rec['started_utc']) in times):
                # SPEC 17.1: the same submission as one of wd's (a copy of this folder's record)
                if copies is not None and name not in copies:
                    copies.append(name)
                continue
            t = rec.get('sent_utc') or rec.get('started_utc') if isinstance(rec, dict) else None
            if ref_utc is None or _parse_utc(t) is None or t <= ref_utc:
                earlier = True
        if earlier:
            out.append(name)
    return out


def stage0_sent_folders():
    """Check round 2, R2 (attack round 1, A8; the rule is DESIGN_FINAL R15's): ['<folder> holds <what>'] for every folder
    under hardware_run/ whose session holds a Stage 0 job that was or may have been sent: a job (job_stage0), a pending
    marker (job_stage0_pending), any other record of a Stage 0 submission that carries a job id (an ended job, a job
    recorded by hand, whichever list), a record of Stage 0 that holds a result (returned_result_records' lists and
    fields), or an orphan job of Stage 0 (orphan_jobs); and for every session file there that cannot be read (it may hold
    one).  A submission that created no job and carries no job id (one the service refused, one that was not sent, a
    marker cleared with resolve-pending --none) is not among them: before any Stage 0 job has been sent, the export may
    be made again."""
    out = []
    for _folder, name, s2 in _hw_sessions():
        if s2 is None:
            out.append('%s holds a session file that cannot be read (it may record a Stage 0 job)' % _hw_shown(name))
            continue
        what = []
        j, p = s2.get('job_stage0'), s2.get('job_stage0_pending')
        if j:
            what.append('a Stage 0 job (job %s)' % (j.get('id') if isinstance(j, dict) else j))
        if p:
            what.append('a pending Stage 0 submission that was never recorded as sent, so it may have reached the service '
                        '(started %s UTC)' % (p.get('started_utc') if isinstance(p, dict) else p))
        for key, plain in FREED_KEYS:
            v = s2.get(key % 0)
            for r in (v if isinstance(v, list) else [v]):
                if not isinstance(r, dict):
                    continue
                if r.get('id'):
                    what.append('a record of Stage 0 job %s (recorded as %s)' % (r.get('id'), plain))
                elif _holds_result(r):
                    what.append('a record of a Stage 0 submission that holds a result (recorded as %s; it holds %s)' % (
                        plain, ', '.join(_holds_result(r))))
        orphans = s2.get('orphan_jobs')
        for o in orphans if isinstance(orphans, list) else []:
            if isinstance(o, dict) and o.get('stage') == 0:
                what.append('job %s, which the account\'s job list showed near a Stage 0 submission that was recorded as '
                            'not sent' % o.get('id'))
        if what:
            out.append('%s holds %s' % (_hw_shown(name), ' and '.join(what)))
    return out


FURTHER_ATTEMPT_TEXT = ('round 2 ended at Stage 0 under its pre-registration (%s); this is a further attempt: Stage 0 '
                        'attempt %d, counting round 1\'s Stage 0 (job ' + ROUND1_JOB + ')')


def further_attempt_text(wd, earlier):
    """Attack round 1, A11: the fixed line of a further Stage 0 when another folder under hardware_run/ (not wd) holds a
    Stage 0 of round 2 that ended the round under its pre-registration (a final validation that reads FAIL, or a result
    that fetch refused: NO VERDICT), else None.  earlier: the folders earlier_attempts names for this Stage 0; the count
    of Stage 0 attempts is round 1's, those folders and this one.  Check round 2, R1: a session there that says it is a
    rehearsal (local) is read like any other (the runner never writes a rehearsal under hardware_run/)."""
    here = Path(wd).resolve()
    ended = []
    for folder, name, s2 in _hw_sessions():
        try:
            if folder.resolve() == here:
                continue
        except OSError:
            pass
        if not s2:
            continue
        j0, v = s2.get('job_stage0') or {}, s2.get('validation') or {}
        if not isinstance(j0, dict) or not isinstance(v, dict):
            continue
        if j0.get('counts_refused') and not j0.get('counts_sha256'):
            ended.append('Stage 0 NO VERDICT in %s' % name)
        elif v.get('verdict') == 'FAIL' and v.get('final') is True and v.get('job_id') == j0.get('id'):
            ended.append('Stage 0 FAIL in %s' % name)
    if not ended:
        return None
    return FURTHER_ATTEMPT_TEXT % ('; '.join(ended), 1 + len(set(earlier) | {e.split(' in ', 1)[1] for e in ended}) + 1)


def _not_first_text(k, names):
    return 'not the first attempt of Stage %d: %d earlier under hardware_run/ (%s)' % (k, len(names), ', '.join(names))


def fallback_omitted(k):
    """SPEC amendment 8 and 12.12: the arms of FALLBACK_OMITTED_ARMS that Stage k holds (none in Stage 0)."""
    arms = {e.get('arm') for e in _pred_entries(k).values()}
    return [a for a in FALLBACK_OMITTED_ARMS if a in arms]


# ------------------------------------------------------------------------------------------------
# SPEC 12.2: one set of files for a folder
# ------------------------------------------------------------------------------------------------
_FILE_LABELS = (('preregistration_sha256', 'the pre-registration'), ('parameters_sha256', 'the parameter file'),
                ('code_sha256', 'the code'), ('predictions_sha256', 'the predictions'),
                ('launcher_sha256', 'the launcher su3.sh'))         # SPEC 13.2
_FILE_PATHS = {'preregistration_sha256': 'preregistration/' + PREREG_NAME,
               'parameters_sha256': 'preregistration/' + PARAMS_NAME, 'launcher_sha256': LAUNCHER_FILE}


def _files_of(rec):
    """The four file fingerprints of a job record (or pending marker): the pre-registration's and the parameter file's
    sha256, the code and prediction hashes."""
    return dict(preregistration_sha256=(rec.get('preregistration') or {}).get('sha256'),
                parameters_sha256=rec.get('parameters_sha256'),
                code_sha256=dict(rec.get('code_sha256') or {}), predictions_sha256=dict(rec.get('predictions_sha256') or {}),
                launcher_sha256=rec.get('launcher_sha256'))


def files_now(gate, code=None, preds=None):
    return dict(preregistration_sha256=gate.get('sha256'), parameters_sha256=gate.get('parameters_sha256'),
                code_sha256=code if code is not None else code_hashes(),
                predictions_sha256=preds if preds is not None else prediction_hashes(), launcher_sha256=launcher_sha256())


def folder_files(s):
    """The files of the first job this folder records: session['folder_files'] (written with the first marker), or,
    for a session written before it existed, those of the earliest job record of any stage (ended and pending ones
    included).  None when the folder records no job."""
    ff = s.get('folder_files')
    if isinstance(ff, dict) and ff:
        return ff
    recs = []
    for k in STAGES:
        recs += [r for r in [_job(s, k), _pending(s, k)] + list(_ended(s, k)) if isinstance(r, dict)]
    recs = [r for r in recs if r.get('code_sha256') is not None]
    if not recs:
        return None
    first = min(recs, key=lambda r: str(r.get('started_utc') or r.get('sent_utc') or ''))
    return dict(_files_of(first), first_stage=first.get('stage'), first_started_utc=first.get('started_utc'),
                repo_commit=first.get('repo_commit'), derived_from_records=True)


def files_differences(files, ff):
    """[(label, [package-relative paths])] of what differs between the fingerprints files and the folder's ff."""
    out = []
    for key, label in _FILE_LABELS:
        a, b = files.get(key), ff.get(key)
        if key in _FILE_PATHS and a != b:
            out.append((label, [_FILE_PATHS[key]]))
        elif key in ('code_sha256', 'predictions_sha256'):
            a, b = a or {}, b or {}
            names = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))
            if names:
                prefix = 'code/' if key == 'code_sha256' else 'predictions/'
                out.append(('%s (%s)' % (label, ', '.join(names)), [prefix + n for n in names]))
    return out


def refuse_other_files(k, s, files):
    """SPEC 12.2 (runner re-attack, finding 2): a submission of any stage is refused unless its files are those of the
    folder's first job."""
    ff = folder_files(s)
    if not ff:
        return
    diff = files_differences(files, ff)
    if not diff:
        return
    paths = [p for _l, ps in diff for p in ps]
    commit = ff.get('repo_commit')
    restore = ('git checkout %s -- %s' % (commit[:12], ' '.join(paths)) if commit
               else 'git checkout <the commit of the first job> -- %s' % ' '.join(paths))
    refuse('REFUSED: %s differ from those the first job of this folder (Stage %s, started %s UTC) was sent with. Every '
           'job of a folder, of any stage and ended jobs included, is sent under the files of its first job (SPEC '
           '12.2), so nothing was sent. Restore those files (%s) and run the Stage %d submission again; a new set of '
           'files means a new attempt in a new folder' % (
               ' and '.join(l for l, _p in diff), ff.get('first_stage'), ff.get('first_started_utc'), restore, k))


# ------------------------------------------------------------------------------------------------
# SPEC 12.8: the calibration at every submission, and late stages
# ------------------------------------------------------------------------------------------------
def calibration_snapshot(backend, lines, labels):
    """{'snapshot', 'error', 'text'}: the calibration of the qubits of the lines labels (the lines the job is sent on:
    Stage 0's six candidates, eighteen qubits; the two selected lines of Stages 1 and 2, six qubits) and their couplers
    (su3devicecheck.snapshot_from_backend, as 'lines' takes it).  A failure is recorded, never raised."""
    try:
        import su3devicecheck as DC
        snap = DC.snapshot_from_backend(backend, {lab: lines[lab] for lab in labels})
    except Exception as e:         # noqa: BLE001 -- recorded with the job; the submission goes on without it
        err = mask('%s: %s' % (type(e).__name__, e))[:300]
        return dict(snapshot=None, error=err,
                    text='the calibration snapshot could not be taken (%s); the job record says so' % err)
    return dict(snapshot=snap, error=None,
                text='the calibration of the %d qubits of lines %s was taken now (calibration time %s) and is stored '
                     'with the job' % (3 * len(labels), ', '.join(labels), snap.get('calibration_time') or 'not given'))


def lateness(k, s, adopted_date, when):
    """SPEC 12.8: {'late', 'days', 'text'} of a Stage k submission at the aware datetime when: Stage 0 against the
    adoption date of the pre-registration (late beyond LATE_STAGE0_DAYS whole days), a later stage against the time
    the stage before it was fetched (late beyond LATE_NEXT_STAGE_DAYS days).  late is False when a time is missing."""
    if when is None:
        return dict(late=False, days=None, text='the sending time cannot be read, so the age cannot be computed')
    if k == 0:
        try:
            day = datetime.date.fromisoformat(str(adopted_date))
        except ValueError:
            return dict(late=False, days=None, text='the pre-registration records no adoption date, so the age cannot '
                                                     'be computed')
        # SPEC 13.6: the adoption date is a UTC date, and so is the date of sending
        days = (when.astimezone(datetime.timezone.utc).date() - day).days
        late = days > LATE_STAGE0_DAYS
        return dict(late=late, days=days,
                    text='%d day(s) after the adoption date %s, both UTC dates (%s %d days)' % (
                        days, day.isoformat(), 'more than' if late else 'not more than', LATE_STAGE0_DAYS))
    prev = _job(s, k - 1) or {}
    t = _parse_utc(prev.get('fetched_utc'))
    if t is None:
        return dict(late=False, days=None, text='the Stage %d job records no fetch time, so the age cannot be '
                                                 'computed' % (k - 1))
    sec = (when - t).total_seconds()
    late = sec > LATE_NEXT_STAGE_DAYS * 86400
    m = int(abs(sec) // 60)
    # attack round 1, A15: when the whole minutes alone would hide the excess ("7 day(s) 0 h 0 min ... more than 7
    # days"), the seconds are printed too
    rest = abs(sec) - m * 60
    secs = ((' %d s' % rest if float(rest).is_integer() else ' %.3f s' % rest)
            if (late and m * 60 <= LATE_NEXT_STAGE_DAYS * 86400) else '')
    return dict(late=late, days=round(sec / 86400.0, 2),
                text='%s%d day(s) %d h %d min%s after the Stage %d job was fetched at %s UTC (%s %d days)' % (
                    '-' if sec < 0 else '', m // 1440, m // 60 % 24, m % 60, secs, k - 1, prev.get('fetched_utc'),
                    'more than' if late else 'not more than', LATE_NEXT_STAGE_DAYS))


# ------------------------------------------------------------------------------------------------
# SPEC 13.1: the locks re-derive the verdict
# ------------------------------------------------------------------------------------------------
# what a re-derivation compares (R8, BC3): round 1's three consequences and, in round 2, the selection of two lines
CONSEQUENCES = ('stage1_variant', 'stage2_looked_arms', 'gate_randomisation', 'selected_lines')


REDERIVED_STAGE0_FIELDS = ('n_passed', 'n_candidates', 'data_set_ok')


def _candidate_rows(cands):
    """Attack round 1, A5: [[label, passes, reasons]] of a candidates' table, as the re-derivation compares it (None
    when it is not a list of records)."""
    if not isinstance(cands, list):
        return None
    return [[x.get('label'), x.get('passes'), list(x.get('reasons') or [])] if isinstance(x, dict) else None
            for x in cands]


def rederive_problems(k, s, wd):
    """SPEC 13.1: before a Stage k >= 1 submission, Stage 0's verdict and its three consequences (and for k == 2 Stage
    1's verdict and D) computed again from the stored counts (stored_counts: the sha256 the session recorded at fetch)
    with the rule alone (round 2, R8: also the selection of two lines, recorded in the validation's selected_lines and
    under its consequences): su3analysis.analyze_stage with the bootstrap off and no comparison with Z3, under the
    parameters of the recorded analysis (analysis_params of the job record: the Stage 1 form and the dropped arms fixed
    by Stage 0, the arms left out under the fallback).  [] when every item equals the record, else the problems; that
    the recorded verdicts open the next stage (Stage 0: PASS; Stage 1: PASS, or FAIL unless the parameters require a
    PASS, SPEC 18) is lock_problems' check, so equal items do too."""
    if k < 1:
        return []
    guard_origin('A submission', ANALYSIS_MODULES)
    import su3analysis as A
    out = []
    for j, key, name in ((0, 'validation', 'the Stage 0 validation'), (1, 'analysis_stage1', 'the Stage 1 analysis'))[:k]:
        r = s.get(key) or {}
        data, rec = stored_counts(j, wd, s)
        res = analyze_with_rule(j, data, A.load_predictions(j, str(predictions_dir())),
                                analysis_params(j, rec, nboot=0, z3=False, wd=wd))
        if j == 0:
            # R8: the verdict, the selection and the three consequences; the selection as the record holds it in both
            # places (selected_lines and consequences.selected_lines)
            got = dict({c: (res.get('consequences') or {}).get(c) for c in CONSEQUENCES}, verdict=res.get('verdict'))
            want = dict({c: (r.get('consequences') or {}).get(c) for c in CONSEQUENCES}, verdict=r.get('verdict'))
            got['selected_lines (validation record)'] = res.get('selected_lines')
            want['selected_lines (validation record)'] = r.get('selected_lines')
            # attack round 1, A5: every other field of the record that status prints (the candidates' table: label,
            # passes and reasons of each, in the pinned order; n_passed, n_candidates, data_set_ok)
            for key in REDERIVED_STAGE0_FIELDS:
                got[key], want[key] = res.get(key), r.get(key)
            got['candidates (label, passes, reasons)'] = _candidate_rows(res.get('candidates'))
            want['candidates (label, passes, reasons)'] = _candidate_rows(r.get('candidates'))
        else:
            got = dict(verdict=res.get('verdict'), D=(res.get('rule') or {}).get('D'))
            want = dict(verdict=r.get('verdict'), D=r.get('D'))
        diff = ['%s (recorded %s, computed %s)' % (x, want[x], got[x]) for x in sorted(got) if got[x] != want[x]]
        if diff:
            out.append('%s records other results than this code computes from the stored Stage %d counts: %s; the record '
                       'was not made by this code on these counts' % (name, j, ', '.join(diff)))
    return out


# ------------------------------------------------------------------------------------------------
# SPEC 13.4: one look at the account's whole job list
# ------------------------------------------------------------------------------------------------
_TIMED_KEYS = ('job_stage%d', 'job_stage%d_pending', 'ended_stage%d', 'refused_stage%d', 'cleared_pending_stage%d',
               'not_sent_stage%d', 'wrongly_recorded_stage%d')


def submission_records(s, k):
    """Every record of a Stage k submission in the session s: the job, the marker, and the ended, refused, not-sent,
    cleared and wrongly-recorded entries."""
    out = []
    for key in _TIMED_KEYS:
        v = (s or {}).get(key % k)
        out += [r for r in (v if isinstance(v, list) else [v]) if isinstance(r, dict)]
    return out


def _holds_result(r):
    """A1: the fields of RESULT_FIELDS that the record r holds (a job that returned a result left them there)."""
    return [f for f in RESULT_FIELDS if isinstance(r, dict) and r.get(f) not in (None, '', [], {})]


def returned_result_records(s, k=None):
    """Attack round 1, A1 (i): [(stage, what, record)] of every record of the session s under FREED_KEYS (ended, refused,
    wrongly recorded and, check round 2, R6, cleared and not sent: every list that can hold a record of a submission;
    of Stage k, or of every stage when k is None) that holds a field of RESULT_FIELDS: a job that
    returned a result, whatever list its record lies in.  fetch never puts such a record there itself (a job that
    ended without results holds none of these fields; a result that fetch refuses stays the stage's job with
    counts_refused; a marker cleared with resolve-pending --none, a refusal and a submission that was not sent are
    written without them); a job recorded by hand that fetch found not to be this submission's holds its raw result."""
    out = []
    for j in (STAGES if k is None else (k,)):
        for key, what in FREED_KEYS:
            v = (s or {}).get(key % j)
            for r in (v if isinstance(v, list) else [v]):
                if _holds_result(r):
                    out.append((j, what, r))
    return out


def _returned_result_text(j, what, r):
    return 'Stage %d job %s, recorded as %s, holds %s' % (j, r.get('id'), what, ', '.join(_holds_result(r)))


def stage_result_files(k, wd):
    """Attack round 1, A1 (ii): the files of stage<k>/ that only a job that returned a result leaves there
    (RESULT_FILE_GLOBS: raw results, counts, result files)."""
    folder = Path(wd) / ('stage%d' % k)
    if not folder.is_dir():
        return []
    return sorted({p.name for g in RESULT_FILE_GLOBS for p in folder.glob(g)})


def returned_result_problems(k, s, wd):
    """Attack round 1, A1 (i) and (ii): why Stage k may not be sent in the folder wd, whose session s records no Stage k
    job: a record of a job that returned a result under ended_stage<k>, refused_stage<k>, wrongly_recorded_stage<k> or
    (check round 2, R6) cleared_pending_stage<k> or not_sent_stage<k>,
    or result files in stage<k>/ (they belong to a job other than a current one: there is none).  [] when neither."""
    out = ['the session file records %s' % _returned_result_text(j, what, r) for j, what, r in returned_result_records(s, k)]
    files = stage_result_files(k, wd)
    if files:
        out.append('stage%d/ holds %s, result files of a Stage %d job that this folder does not record as its Stage %d '
                   'job' % (k, ', '.join(files), k, k))
    return out


def latest_submission_utc(s):
    """SPEC 15.4 and 16.4: the latest started_utc or sent_utc that the session s records, in any record of a submission
    (submission_records); None when there is none."""
    times = [t for k in STAGES for r in submission_records(s, k)
             for t in (_parse_utc(r.get('started_utc')), _parse_utc(r.get('sent_utc'))) if t]
    return _utc_text(max(times)) if times else None


def job_list_start():
    """R15 (round 2): the aware UTC datetime from which the account's job list is read, the fixed JOB_LIST_START (a
    constant of the runner, not the adoption date: a later adoption date does not move it)."""
    return _parse_utc(JOB_LIST_START)


def ledger_look(svc, s, wd):
    """SPEC 13.4: the account's job list, svc.jobs(backend_name=<the folder's backend>, created_after=<the fixed time
    JOB_LIST_START, 2026-12-13T00:00:00Z (round 2, R15; round 1 used the adoption date as UTC midnight, SPEC 14.5)>,
    limit=None, pending=None) (every page, pending and finished jobs alike, in qiskit-ibm-runtime 0.51.0), less every id that a
    session under hardware_run/ records (recorded_job_ids).  SPEC 15.4 and 16.4: the window ends RESOLVE_ID_MAX_AFTER_S
    (fifteen minutes) after this folder's own latest submission (latest_submission_utc; other folders do not move it).
    SPEC 17.2: every look classifies afresh every job that no folder records: it is 'unrecorded' (a deviation) when it
    was created no later than the end of the window, when its creation time cannot be read, or when this folder records
    no submission (the window has no end); otherwise it is 'later' (information).  Stored under session['ledger']: the
    time, whether the list was read, the window, the unrecorded jobs (id, creation time, backend; kept from earlier looks,
    so that a job stays listed once seen) and the later jobs of this look only, less any job held among the unrecorded
    ones.  Returns this look (its 'later' list less those jobs too)."""
    look = dict(at=utc(), read=False, since=None, until=None, backend=s.get('backend'), error=None, unrecorded=[],
                later=[])
    s2 = load_session(wd)
    since = job_list_start()
    if since is None:
        look['error'] = 'the fixed start of the job list, %r, cannot be read' % JOB_LIST_START
    else:
        look['since'] = _utc_text(since)
        latest = _parse_utc(latest_submission_utc(s2))
        until = latest + datetime.timedelta(seconds=RESOLVE_ID_MAX_AFTER_S) if latest else None
        look['until'] = _utc_text(until) if until else None
        try:
            known = recorded_job_ids(wd)
            for j in list(svc.jobs(backend_name=look['backend'], created_after=since, limit=None, pending=None)):
                jid = str(j.job_id())
                if jid not in known:
                    o = dict(id=jid, created_utc=_created_utc(j), backend=look['backend'])
                    t = _parse_utc(o['created_utc'])
                    # SPEC 17.2: later only with a window end and a readable creation time past it
                    look['later' if until is not None and t is not None and t > until else 'unrecorded'].append(o)
            look['read'] = True
        except Exception as e:     # noqa: BLE001 -- the list was not read: a deviation until a later look is read
            look.update(unrecorded=[], later=[], error=mask('%s: %s' % (type(e).__name__, e))[:300])
    s2 = load_session(wd)
    seen = {o.get('id'): o for o in (s2.get('ledger') or {}).get('unrecorded') or [] if isinstance(o, dict)}
    for o in look['unrecorded']:
        seen.setdefault(o['id'], o)
    look['later'] = [o for o in look['later'] if o['id'] not in seen]
    s2['ledger'] = dict(look, unrecorded=[seen[i] for i in sorted(seen, key=str)], later=list(look['later']))
    save_session(wd, s2)
    return look


def ledger_text(look):
    """One line for the screen and the console.  SPEC 17.2: a later job is named with its creation time and the end of
    the window at this look, and is said to be listed as information."""
    if not look['read']:
        return ('the account\'s job list could not be read (%s); an unrecorded job cannot be excluded, and the results '
                'of this folder say so until a later look is read' % look['error'])
    later = ('; %d job(s) created after the end of this look\'s window (%s UTC, fifteen minutes after this folder\'s '
             'latest submission) are listed as information: %s' % (
                 len(look['later']), look['until'], ', '.join('%s (created %s UTC)' % (o['id'], o.get('created_utc'))
                                                             for o in look['later']))
             if look.get('later') else '')
    if look['unrecorded']:
        return ('the account shows %d job(s) on %s since %s UTC that no folder under hardware_run/ records (%s); each '
                'is listed as a deviation of every result of this folder%s' % (
                    len(look['unrecorded']), look['backend'], look['since'],
                    ', '.join(o['id'] for o in look['unrecorded']), later))
    return ('every job on %s since %s UTC in the account\'s job list is recorded by a folder under hardware_run/%s'
            % (look['backend'], look['since'], later))


def look_again(wd):
    """SPEC 13.4 and 14.1, look-again: the same look at the job list (ledger_look), stored under session['ledger'];
    then relabel() brings the label of every analysed stage of the folder up to date with it."""
    s = load_session(wd)
    if s.get('local'):
        refuse('REFUSED: a rehearsal folder has no account job list to look at')
    if not s.get('backend'):
        refuse('REFUSED: this folder records no backend, so there is no job list to look at; run %s first'
               % cmd('lines --backend NAME', wd))
    guard_origin('A look at the job list', FETCH_MODULES)      # relabel rebuilds result.txt with su3analysis
    look = ledger_look(get_service(require_pinned(s)), s, wd)
    say('look-again: %s.' % ledger_text(look))
    relabel(load_session(wd), wd)
    say('Stored in the session file; the label of every analysed stage of this folder follows this look (a change is '
        'listed above). Nothing else needs to be run for it; %s shows what the folder records.' % cmd('status', wd))
    return look


def submit_stage(k, wd, kind='primary', local=None):
    """Send Stage k's job.  local = None for the device (every guard) or a dict(backend, seed, params_doc,
    export_folder, gate) for a rehearsal on a stored snapshot in qiskit-ibm-runtime's local mode."""
    s = load_session(wd)
    if _job(s, k):
        refuse('REFUSED: this folder already records a Stage %d job (%s). One job per stage per folder: a new '
               'attempt goes in a new folder' % (k, _job(s, k).get('id')))
    if _pending(s, k):
        p = _pending(s, k)
        wrong = wrong_with_result(s, k)        # check round 2, R5 (b): --none is refused then, so it is not named
        refuse('REFUSED: a Stage %d submission started at %s UTC was never recorded as sent, so it may have reached '
               'the service. Nothing was sent now. Next: %s' % (
                   k, p.get('started_utc'), closed_after_wrong_help(k, wd, p, wrong[-1]) if wrong else
                   pending_help(k, wd, p.get('started_utc'), p.get('backend'))))
    freed = returned_result_problems(k, s, wd)
    if freed:
        # attack round 1, A1: a job that returned a result counts (R10), whatever list its record was moved to
        refuse('REFUSED: Stage %d is not sent again in this folder: %s. A job that returned a result counts (R10): its '
               'stage is never sent again in the same folder, whatever list of the session file its record lies in, and '
               'every result of this folder says so. Nothing was sent; show this message to Claude' % (
                   k, '; '.join(freed)))
    refused_before = s.get('refused_stage%d' % k) or []
    ended_before = _ended(s, k)
    if kind == 'fallback' and any(r.get('kind') == 'fallback' for r in refused_before):
        # SPEC 11.4 and amendment 8: if the fallback cannot carry the stage, the stage is not sent
        refuse('REFUSED: the fallback sampler\'s Stage %d job was refused before in this folder (recorded); it is not '
               'tried again here (SPEC amendment 8: if the fallback cannot carry a stage, the stage is not sent). '
               'Nothing was sent' % k)
    primary_failed = any(r.get('kind') == 'primary' and r.get('classified') in ('refused', 'client')
                         for r in refused_before) or any(
        (r.get('options') or {}).get('kind') == 'primary' and r.get('status_word') in ENDED_OPENS_FALLBACK
        for r in ended_before)
    if kind == 'fallback' and local is None and not primary_failed:
        refuse('REFUSED: the client-side sampler is the pre-registered fallback only after the primary sampler\'s '
               'job was refused, or after a primary job that ended in ERROR or FAILED; this folder records neither '
               'for Stage %d' % k)
    if kind == 'primary' and any(r.get('kind') == 'primary' for r in refused_before):
        refuse('REFUSED: the primary sampler\'s Stage %d job was refused before (recorded); the pre-registered '
               'fallback is --sampler fallback (%s). Nothing was sent' % (
                   k, cmd('submit-stage%d --sampler fallback' % k, wd)))
    if not s.get('backend') or not s.get('lines'):
        refuse('REFUSED: no backend and lines are recorded in this folder, so nothing was sent: run %s first'
               % cmd('lines --backend NAME', wd))
    is_local = local is not None
    if bool(s.get('local')) != is_local:
        refuse('REFUSED: this folder is a %s folder' % ('rehearsal' if s.get('local') else 'device'))
    backend_name, lines = s['backend'], s['lines']
    variant, dropped, twirl, _ = stage_plan(k, s)
    # SPEC 12.12: the fallback leaves out only the arms this stage holds (Stage 0 has no idle control)
    omitted = fallback_omitted(k) if kind == 'fallback' else []
    if kind == 'fallback' and not twirl:
        # before the locks: this refusal holds whatever the locks say (the fallback cannot build such a job)
        refuse('REFUSED: ' + FALLBACK_NO_TWIRL_REFUSAL + '. Nothing was sent')
    allow_after_fail = bool(is_local and local.get('continue_after_fail'))
    locks = lock_problems(k, s, is_local, allow_after_fail, wd)
    if locks:
        refuse('REFUSED: ' + '; '.join(locks))
    if is_local:
        guard_origin('A submission', SUBMIT_MODULES)
        gate, doc, folder = local['gate'], local['params_doc'], Path(local['export_folder'])
    else:
        if not under(wd, hw_root()):
            refuse('REFUSED: a device job goes in hardware_run/ or a folder below it')
        guard_runtime()
        guard_origin('A submission', SUBMIT_MODULES)
        pinned = require_pinned(s)
        gate, problems, doc = prereg_problems(backend_name, wd, lines)
        if problems:
            refuse('REFUSED: the pre-registration gate does not allow a device submission: ' + '; '.join(problems)
                   + '. Nothing was sent; check-prereg lists the same problems')
        # SPEC 12.2: the files of the folder's first job, before anything else is asked of the service
        refuse_other_files(k, s, files_now(gate))
        folder = repo() / doc['export']['folder']
    # SPEC 13.1: the records that unlock this stage must be what this code computes from the stored counts (SPEC 14.6:
    # after the gate's checks of the files, so that a file changed by mistake is named first)
    locks = rederive_problems(k, s, wd)
    if locks:
        refuse('REFUSED: Stage %d stays locked: %s. Nothing was sent. If a file under code/ or predictions/ was changed '
               'by mistake, restore it first (%s lists the files that differ from their committed versions) and run '
               'this command again; otherwise this folder\'s records cannot open Stage %d (a final record is never '
               'replaced): show this message to Claude before anything else is sent' % (
                   k, '; '.join(locks), cmd('check-prereg', wd), k))
    if doc.get('backend') != backend_name:
        refuse('REFUSED: the parameters name backend %s, this folder records %s' % (doc.get('backend'), backend_name))
    # BC4, R5, R8: the lines this job is sent on (Stage 0: the six candidates; Stages 1 and 2: the recorded selection,
    # just worked out again from the stored Stage 0 counts)
    labels = stage_labels(k, s)
    entries = _pred_entries(k)
    ids = [i for i in stage_ids(k, variant) if entries[i]['arm'] not in dropped and entries[i]['arm'] not in omitted]
    sent = load_sent_circuits(k, ids, doc['export'], folder, backend_name, lines, labels)
    shots = int(doc['parameters']['shots']['per_layout']['stage%d' % k])
    if is_local and local.get('shots'):
        shots = int(local['shots'])
    if is_local and kind == 'fallback' and shots > LOCAL_FALLBACK_MAX_SHOTS:
        refuse('REFUSED: a local rehearsal with the fallback sampler is limited to %d shots per layout: %s'
               % (LOCAL_FALLBACK_MAX_SHOTS, LOCAL_FALLBACK_NOTE))
    plan = {'plan': 'local mode (no service)', 'pricing_type': None}
    svc = None
    if is_local:
        backend = local['backend']
    else:
        svc = get_service(pinned)
        backend = svc.backend(backend_name)
        if backend.name != backend_name:
            refuse('REFUSED: the service returned backend %s for %s' % (backend.name, backend_name))
        instance_checks(svc, backend, pinned)
        plan = plan_checks(svc, pinned)
    calibration = None
    if not is_local:
        # SPEC 12.8: the day's calibration of the qubits of the lines sent, stored with the job; a failure does not
        # stop it
        calibration = calibration_snapshot(backend, lines, labels)
    sampler, opts = make_sampler(kind, backend, twirl, shots, seed=(local or {}).get('seed'), local=is_local)
    pubs = [(qc, None, shots) for _cid, _lab, qc, _h in sent]
    # SPEC 11.6: the library's own checks on the exact pubs, before the screen and before any marker (device and
    # rehearsal alike); a failure refuses here with nothing sent
    pf = preflight(sampler, kind, backend, pubs, opts)
    vtext = (' (variant %s)' % variant if k == 1 else '') + (' (looked arms %s dropped)' % ', '.join(dropped) if dropped else '') \
        + ('' if twirl else ' (gate randomisation off, from Stage 0)') \
        + (' (fallback sampler: arms %s left out, SPEC amendment 8)' % ', '.join(omitted) if omitted else '')
    # SPEC 11.2: other folders below hardware_run/ that record a Stage k job or a pending one (a rehearsal is not
    # scanned: it is never under hardware_run/ and never a device result)
    earlier = [] if is_local else earlier_attempts(k, wd)
    notes = ([_not_first_text(k, earlier) + '; this job will carry that deviation'] if earlier else [])
    further = further_attempt_text(wd, earlier) if (k == 0 and earlier) else None
    if further:
        notes.append(further + '; this job will carry that line')
    usage = None
    age = clock = whole = None
    if not is_local:
        # SPEC 11.5: the time the service says is left; refused when it can be read and is below MARGIN x the estimate
        usage = usage_info(svc)
        tl = time_left_problem(usage, shots * len(sent))
        if tl:
            refuse('REFUSED: %s. Nothing was sent' % tl)
        if k == 0:
            # R13: before Stage 0 the time left must also cover MARGIN x the whole round's estimate (later stages keep
            # their own check above)
            tw = whole_round_problem(usage, doc['parameters'])
            if tw:
                refuse('REFUSED: %s. Nothing was sent' % tw)
            rows, total, total2 = whole_round_estimate(doc['parameters'])
            whole = dict(rows=[[w, round(e, 3)] for w, e in rows], total_s=round(total, 3), with_margin_s=round(total2, 3),
                         checked=bool(usage['read']))
        if not usage['read']:
            notes.append('the time left on the instance cannot be read (%s); the submission goes ahead without that '
                         'check (SPEC 11.5)%s' % (usage['error'], ' and without the check of the whole round (R13)'
                                                  if k == 0 else ''))
        # SPEC 15.1: is this computer's clock synchronised? (the answer is recorded with the job)
        clock = clock_state()
        screen = [clock_row(clock)]
        # SPEC 16.2: a difference that an earlier fetch of this folder measured is shown again
        screen += [('WARNING', 'clock: at the fetch of Stage %s, the service\'s creation time of job %s and this '
                               'computer\'s time of sending differed by %s, so this computer\'s clock may have been '
                               'wrong; every result of this folder carries that deviation. Type no, check the clock '
                               '(timedatectl must show "System clock synchronized: yes"), and show this to Claude' % (
                                   c.get('stage'), c.get('job_id'), _span(c.get('seconds') or 0)))
                   for c in s.get('clock_checks') or [] if isinstance(c, dict) and c.get('differs')][-1:]
        screen.append(('time left', usage_text(usage)))
        if k == 0:
            screen.append(('round', 'the whole round (R13): %s; %s' % (
                whole_round_text(*whole_round_estimate(doc['parameters'])),
                'the time left covers it' if usage['read'] else 'the time left cannot be read, so this is not '
                'checked; the submission goes ahead (as in round 1)')))
        if k >= 1:
            screen += [('', t) for t in stage0_usage_lines(s, wd)]
            # R8: the lines of this job are the recorded selection, and no other line (no command takes lines)
            screen.append(('selection', 'lines %s: the first two candidates in the pinned order that passed the check, '
                                        'as the Stage 0 validation (job %s) records them and as worked out again just now '
                                        'from the stored Stage 0 counts; no other line is used (R8)%s' % (
                                            _and(labels), (s.get('validation') or {}).get('job_id'),
                                            '; Stage 2 runs on exactly the lines of the Stage 1 job (R12)' if k == 2
                                            else '')))
        # SPEC 12.8: the age of this submission against its limit, and the calibration taken now
        age = lateness(k, s, gate.get('adopted_date'), datetime.datetime.now(datetime.timezone.utc))
        screen.append(('age', age['text']))
        if age['late']:
            notes.append('this stage is sent late (%s); its result will carry the deviation "sent late" (SPEC 12.8)'
                         % age['text'])
        screen.append(('calibration', calibration['text']))
        # SPEC 13.4: the account's whole job list against the ids the folders record
        look = ledger_look(svc, s, wd)
        # SPEC 14.6: the row begins with WARNING when it names a job or the list could not be read; SPEC 17.2: also when
        # the look lists a later job, which lies inside the window as soon as this stage is sent (nothing more is
        # stored for it here: the look that fetch makes after the wait lists it as unrecorded)
        row = ledger_text(look)
        if look['later']:
            row += ('. If you type yes, job(s) %s will be listed as jobs this package does not record, and every result '
                    'of this folder, the earlier stages included, will read "NOT as pre-registered"; if you type no, '
                    'nothing changes' % ', '.join(o['id'] for o in look['later']))
        screen.append(('WARNING', 'job list: ' + row) if look['unrecorded'] or not look['read'] or look['later']
                      else ('job list', row))
        screen.append(('pre-flight', 'the library\'s checks passed (%s); the request body is %.2f MB (%d bytes)%s' % (
            ', '.join(pf['checks'][1:]), pf['bytes'] / 1e6, pf['bytes'],
            '' if kind == 'primary' else ', as the primary sampler would send these pubs')))
        if kind == 'fallback':
            notes.append(FALLBACK_PREP_NOTE)
        confirm(k, backend_name, lines, labels, s.get('lines_chosen_by'), len(ids), len(sent), shots, vtext, plan,
                notes=notes, screen=screen)
        g2, p2, _d = prereg_problems(backend_name, wd, lines)
        if p2 or g2['sha256'] != gate['sha256'] or g2['parameters_sha256'] != gate['parameters_sha256']:
            refuse('REFUSED: the pre-registration or the parameters changed while this command waited for yes; '
                   'nothing was sent')
    s = load_session(wd)          # read last: the check and the marker as close together as they can be
    if _job(s, k) or _pending(s, k):
        refuse('REFUSED: another command recorded or started a Stage %d job in this folder meanwhile; nothing was sent' % k)
    code_now, preds_now = code_hashes(), prediction_hashes()
    if not is_local:
        # SPEC 12.2, again with the files as they are now (the code or the predictions may have changed while the
        # prompt waited), and the session as reloaded
        refuse_other_files(k, s, files_now(gate, code_now, preds_now))
    meta = dict(stage=k, variant=variant, dropped_arms=dropped, gate_randomisation='on' if twirl else 'off',
                omitted_arms=omitted, omitted_reason=FALLBACK_OMITTED_REASON if omitted else None,
                # SPEC 18: only a Stage 1 verdict that does not open Stage 2 by itself is a rehearsal's deviation
                stage2_after_stage1_not_passed=bool(k == 2 and allow_after_fail and not stage1_opens_stage2(
                    (s.get('analysis_stage1') or {}).get('verdict'))),
                backend=backend_name, lines=lines, lines_chosen_by=s.get('lines_chosen_by'), local=is_local,
                shots_per_layout=shots, n_logical=len(ids), n_pubs=len(sent), options=opts,
                pubs=[[cid, lab, h] for cid, lab, _qc, h in sent],
                # SPEC 12.3: relative to the package (a rehearsal's own export: relative to its work folder)
                export=dict(folder=rel_path(folder, wd), index_file=doc['export']['stages'][str(k)]['index_file'],
                            index_sha256=doc['export']['stages'][str(k)]['index_sha256'],
                            # SPEC 13.3: how the pinned export's lines were chosen, from its index
                            lines_chosen_by=doc['export']['stages'][str(k)].get('lines_chosen_by')),
                preregistration=gate, parameters_sha256=gate.get('parameters_sha256'),
                code_sha256=code_now, predictions_sha256=preds_now, launcher_sha256=launcher_sha256(),
                repo_commit=head_commit(),
                software=MF.software_versions(), plan=plan,
                calibration_at_submission=(calibration or {}).get('snapshot'),
                calibration_at_submission_error=(calibration or {}).get('error'),
                age_at_submission=(age or {}).get('text'), clock_at_submission=clock, whole_round_estimate=whole,
                # R17 (reported only): the candidates' ranks in the ranking, from the folder's lines.json
                candidate_ranks=candidate_ranks(wd, lines) if k == 0 else None,
                instance_check=('local mode: no service' if is_local else
                                'the service\'s active instance and the backend\'s instance equal the pinned one'),
                refused_before=refused_before,
                ended_before=[_ended_summary(r) for r in ended_before],
                cleared_pending_before=list(s.get('cleared_pending_stage%d' % k) or []),
                earlier_attempts=earlier, preflight=pf,
                usage_before=({k2: usage[k2] for k2 in ('read', 'remaining_s', 'limit_s', 'consumed_s', 'error')}
                              if usage else None))
    if is_local and local.get('faults'):
        meta['rehearsal_faults'] = [[int(q), float(p)] for q, p in local['faults']]     # R18 (i), rehearsal only
    started = utc()
    s['job_stage%d_pending' % k] = dict(meta, started_utc=started)
    if not is_local and not s.get('folder_files'):
        # SPEC 12.2: the folder's first job fixes its files, written with the first marker and kept for good (a
        # refused, ended or cleared first job binds the folder just the same)
        s['folder_files'] = dict(_files_of(meta), first_stage=k, first_started_utc=started,
                                 repo_commit=meta['repo_commit'], adopted_date=gate.get('adopted_date'))
    save_session(wd, s)
    _STATE['pending_marker'] = (Path(wd), k)          # main() prints what to do if interrupted from here on
    t0 = time.time()
    try:
        job = sampler.run(pubs)
    except KeyboardInterrupt:
        # the request may have gone out: nothing clears the marker here (SPEC 11.6)
        refuse('INTERRUPTED while sending the Stage %d job: it may have reached the service, so the pending marker '
               'stays. Next: %s' % (k, pending_help(k, wd, started, backend_name)))
    except Exception as e:         # noqa: BLE001
        _send_failed(k, wd, kind, opts, svc, backend_name, started, e, is_local)
    return _record_sent(k, wd, job, meta, started, t0)


def _ended_summary(r):
    return {key: r.get(key) for key in ('id', 'status', 'status_word', 'sent_utc', 'ended_utc')} | {
        'sampler': (r.get('options') or {}).get('kind')}


def _send_failed(k, wd, kind, opts, svc, backend_name, started, e, is_local):
    """sampler.run raised (SPEC 11.4 and 12.5).  Only a refusal of the submission request itself (400/422, 'refused')
    or an error of the library's own classes before anything was sent ('client') lets the runner remove the marker by
    itself, and only after the account's job list was read and shows no job on this backend that no folder records
    (since ten minutes before the marker): it is then recorded under refused_stage<k> (with the marker's time) and
    opens the fallback.  After any other failure ('unknown': the request may have gone out, or the list may lag
    behind the job) the marker always stays, with the failure noted in it: the user looks at the account's job list
    and runs resolve-pending with --id or --none (runner re-attack, finding 7; instructions dry run, finding 2).  A
    rehearsal has no account job list: local mode sends nothing anywhere, so its look counts as read and empty."""
    cls = classify_failure(e)
    err = mask('%s: %s' % (type(e).__name__, e))[:1000]
    if is_local:
        look = dict(read=True, ids=[], known=[], created={}, since=None, until=None, error=None,
                    note='rehearsal: local mode, no account job list')
    else:
        look = account_job_look(svc, backend_name, started, exclude=recorded_job_ids(wd))
    try:
        s = load_session(wd)
        if cls in ('client', 'refused') and look['read'] and not look['ids']:
            seen = ('local mode: nothing was sent anywhere' if is_local else _look_text(look, backend_name))
            # SPEC 16.2: the marker's answer about the clock is kept in the record it becomes
            rec = dict(kind=kind, sampler=opts['sampler'], classified=cls, at=utc(), started_utc=started, error=err,
                       job_list=look, clock_at_submission=(s.get('job_stage%d_pending' % k) or {}).get(
                           'clock_at_submission'))
            s.setdefault('refused_stage%d' % k, []).append(rec)
            s.pop('job_stage%d_pending' % k, None)
            save_session(wd, s)
            _STATE['pending_marker'] = None
            refuse('REFUSED by %s: %s (recorded in the session file; %s). %s' % (
                'the service' if cls == 'refused' else 'the client before sending', err[:300], seen,
                'The pre-registered fallback is --sampler fallback: %s.' % cmd(
                    'submit-stage%d --sampler fallback' % k, wd) if kind == 'primary' else
                'Both samplers are now refused for this stage in this folder; the stage is not sent from it '
                '(SPEC amendment 8).'))
        p = s.get('job_stage%d_pending' % k)
        if p is not None:          # the marker stays; what happened is kept in it
            p['failure'] = dict(classified=cls, at=utc(), error=err, job_list=look)
            save_session(wd, s)
    except SystemExit:
        raise
    except Exception as e2:        # noqa: BLE001 -- bookkeeping failed: the marker is on disk and stays
        err += ' (and the session file could not be updated: %s)' % type(e2).__name__
    if is_local:
        refuse('NOT RECORDED: the rehearsal\'s submission failed with %s; the pending marker stays, and this rehearsal '
               'folder cannot go on. Start the rehearsal again in a new folder' % err[:300])
    refuse('NOT RECORDED: the submission failed with %s. It may have reached the service (%s): the pending marker '
           'stays. Next: %s' % (err[:300], _look_text(look, backend_name), pending_help(k, wd, started, backend_name)))


def _record_sent(k, wd, job, meta, started, t0):
    """sampler.run returned: record the job.  Any failure of job_id(), loading or saving the session ends with
    the job id (if known) and the exact resolve-pending command; nothing here clears the marker (SPEC 11.6).  A
    failure of the console print alone does not stop the record (the session is what matters)."""
    jid = None
    try:
        jid = job.job_id()
        try:
            say('sent: Stage %d job id %s at %s UTC' % (k, jid, utc()))
        except Exception:          # noqa: BLE001 -- e.g. a closed terminal: the record below still holds the id
            pass
        s = load_session(wd)
        rec = dict(s.get('job_stage%d_pending' % k) or dict(meta, started_utc=started), id=jid, sent_utc=utc(),
                   submit_seconds=round(time.time() - t0, 1))
        s['job_stage%d' % k] = rec
        s.pop('job_stage%d_pending' % k, None)
        save_session(wd, s)
    except BaseException as e:     # noqa: BLE001 -- KeyboardInterrupt included
        _sent_not_recorded(k, wd, jid, started, meta.get('backend'), e)
    _STATE['pending_marker'] = None
    try:
        write_json(Path(wd) / ('stage%d' % k) / 'job_record.json', rec)
    except Exception as e:         # noqa: BLE001 -- the session holds the record; fetch writes this file again
        try:
            say('note: stage%d/job_record.json could not be written (%s); the session file records the job, and '
                'fetch writes the file again' % (k, type(e).__name__))
        except Exception:          # noqa: BLE001
            pass
    return job


def _sent_not_recorded(k, wd, jid, started, backend_name, e):
    """The job was sent and the session could not record it: say so, with the id and the command (SPEC 11.6)."""
    if jid:
        try:                       # a second place for the id, if the drive still takes a small file
            write_text(Path(wd) / ('stage%d' % k) / 'job_id_unrecorded.txt',
                       'Stage %d job %s was sent at about %s UTC and is not recorded in the session file\n'
                       % (k, jid, started))
        except BaseException:      # noqa: BLE001
            pass
    why = 'interrupted' if isinstance(e, KeyboardInterrupt) else '%s: %s' % (type(e).__name__, str(e)[:200])
    refuse('SENT, NOT RECORDED: the Stage %d job was sent%s, but the runner could not record it (%s). The pending '
           'marker stays. Next: %s' % (k, ' (job id %s)' % jid if jid else ' (its id could not be read)', why,
                                       pending_help(k, wd, started, backend_name, job_id=jid)))


def _typed_yes(prompt):
    try:
        ans = input(prompt)
    except EOFError:
        ans = ''
    return ans.strip() == 'yes'


def _span(sec):
    """'1 h 6 min 0 s' for a number of seconds (its size; the caller says before or after)."""
    m, s_ = divmod(int(round(abs(sec))), 60)
    return '%d h %d min %d s' % (m // 60, m % 60, s_)


def _creation_gap_text(job_id, created, started):
    """SPEC 14.4: None when the job was created from JOB_LIST_MARGIN_S (ten minutes) before the marker to
    RESOLVE_ID_MAX_AFTER_S (fifteen minutes) after it, else the text resolve-pending --id shows before its second
    question: the two times, the difference, and what could explain it."""
    t, t0 = _parse_utc(created), _parse_utc(started)
    if t is None or t0 is None:
        return ('the creation time of job %s (%s) or the time of this folder\'s marker (%s) cannot be read, so the runner '
                'cannot compare them. ' % (job_id, created, started) + _GAP_HINT)
    d = (t - t0).total_seconds()
    if -JOB_LIST_MARGIN_S <= d <= RESOLVE_ID_MAX_AFTER_S:
        return None
    return ('job %s was created at %s UTC, and this folder\'s marker was written at %s UTC by this computer\'s clock: '
            'the job was created %s %s the marker. A submission\'s job is usually created between ten minutes before '
            'its marker and fifteen minutes after it, so this is unusual. ' % (
                job_id, created, started, _span(d), 'after' if d > 0 else 'before') + _GAP_HINT)


_GAP_HINT = ('It can happen when this computer\'s clock is wrong, or when the upload of the job was slow (the fallback '
             'sampler prepares the job on this computer after the marker). Record it only if you are sure that it is '
             'the job of that submission.')


def resolve_pending(k, wd, job_id):
    """SPEC 12.6 (runner re-attack, finding 5): resolve-pending --stage K --id JOB_ID.  The service must return the
    job (svc.job), on the folder's backend, and no folder under hardware_run/ (this one included) may record that id.
    The runner shows what it found and wants yes typed at a terminal; otherwise it refuses and the marker stays.  SPEC
    14.4: a job created outside the usual window (from ten minutes before the marker to fifteen minutes after it), or
    whose creation time cannot be read, is not refused: the gap is shown and a second yes is wanted, so that every job
    that resolve-pending --none refuses for can be recorded here.  The job's backend is read with
    RuntimeJobV2.backend() (set from the job record when the service returns the job, so no wait) and its creation time
    with RuntimeJobV2.creation_date (an aware local time, from the same record)."""
    if not job_id or job_id != job_id.strip() or any(c.isspace() for c in job_id):
        refuse('REFUSED: %r is not a job id; give the id exactly as the account\'s job list shows it' % job_id)
    s = load_session(wd)
    p = _pending(s, k)
    if not p:
        refuse('REFUSED: this folder has no pending Stage %d submission, so there is nothing to resolve' % k)
    if _job(s, k):
        refuse('REFUSED: this folder already records a Stage %d job' % k)
    if job_id in {str(r.get('id')) for r in s.get('wrongly_recorded_stage%d' % k) or [] if isinstance(r, dict)}:
        # SPEC 16.6: fetch has already found that this job is not this submission's
        refuse('REFUSED: job %s was recorded for this Stage %d submission before, and fetch found that it is not this '
               'submission\'s job (it is listed under wrongly_recorded_stage%d), so it is not recorded again. The pending '
               'marker stays. Next: %s' % (job_id, k, k, _after_wrong_help(k, wd, p, job_id)))
    if sys.stdin is None or not sys.stdin.isatty():
        refuse('REFUSED: resolve-pending --id is confirmed at a terminal; piped or redirected input is not accepted. '
               'The pending marker stays')
    backend_name, started = p.get('backend'), p.get('started_utc')
    stay = 'The pending marker stays; check the id in the account\'s job list and run this command again'
    svc = get_service(require_pinned(s))
    try:
        job = svc.job(job_id)
    except Exception as e:         # noqa: BLE001 -- no such job (or the service could not be asked)
        refuse('REFUSED: the service returned no job %s (%s). %s' % (job_id, mask('%s: %s' % (type(e).__name__, e))[:200],
                                                                     stay))
    try:
        b = job.backend(timeout=30)
        got_backend = getattr(b, 'name', None)
    except Exception as e:         # noqa: BLE001
        got_backend, berr = None, mask('%s: %s' % (type(e).__name__, e))[:200]
    else:
        berr = 'the service gives no backend'
    if got_backend != backend_name:
        refuse('REFUSED: job %s ran on %s, and this folder\'s Stage %d submission went to %s, so it is not this '
               'submission. %s' % (job_id, got_backend if got_backend else 'a backend that cannot be read (%s)' % berr,
                                   k, backend_name, stay))
    created = _created_utc(job)
    unusual = _creation_gap_text(job_id, created, started)
    where = recorded_job_ids(wd).get(job_id)
    if where:
        refuse('REFUSED: job %s is already recorded by %s; one job is the result of one folder only. %s' % (
            job_id, ', '.join(sorted(set(where))), stay))
    say('Stage %d: the marker of %s UTC (sampler %s) is not recorded as sent.' % (
        k, started, (p.get('options') or {}).get('kind')))
    say('found: job %s on %s, created at %s UTC; no folder under hardware_run/ records it.' % (
        job_id, got_backend, created))
    say('Recording an id by hand is a deviation the pre-registration lists: this stage\'s result and those of the '
        'stages after it are labelled NOT as pre-registered.')
    if not _typed_yes('type yes if this is the job of that submission (it is then recorded as the Stage %d job of '
                      'this folder): ' % k):
        refuse('not resolved: the pending marker stays')
    if unusual:
        # SPEC 14.4: outside the usual window the job is not refused (a refusal here could leave the folder with no
        # command that leads on); the gap is shown and a second yes is wanted
        say('WARNING: ' + unusual)
        if not _typed_yes('type yes a second time if job %s is the job of that submission even so: ' % job_id):
            refuse('not resolved: the pending marker stays; nothing was recorded. If job %s is not the job of that '
                   'submission, look in the account\'s job list for another one, or show this message to Claude' % job_id)
    s = load_session(wd)
    if _pending(s, k) is None or _pending(s, k).get('started_utc') != started or _job(s, k):
        refuse('REFUSED: the folder changed while this command waited for yes; nothing was changed')
    s['job_stage%d' % k] = dict(_pending(s, k), id=job_id, recovered_from_pending_utc=utc(),
                                recovered_job=dict(backend=got_backend, created_utc=created))
    s.pop('job_stage%d_pending' % k)
    save_session(wd, s)
    write_json(Path(wd) / ('stage%d' % k) / 'job_record.json', s['job_stage%d' % k])
    say('Stage %d: job %s recorded from the pending submission. Next: %s' % (
        k, job_id, cmd('fetch --stage %d' % k, wd)))


def resolve_pending_none(k, wd):
    """SPEC 11.4: resolve-pending --stage K --none.  The user has looked at the account's job list and found no
    job of the marker's time; he confirms with yes typed at a terminal.  The runner first looks at the job list
    itself: a job found there refuses (it may be this submission); a list that cannot be read leaves the decision
    to the user's own look.  Recorded in cleared_pending_stage<k> (with the time) and listed with later results.
    SPEC 12.5: refused until NONE_MIN_AGE_S (one minute) has passed since the marker, so that the service has had
    time to list a job; the runner's own look covers jobs created since ten minutes before the marker and leaves out
    the jobs that a folder under hardware_run/ records."""
    s = load_session(wd)
    p = _pending(s, k)
    if not p:
        refuse('REFUSED: this folder has no pending Stage %d submission, so there is nothing to resolve' % k)
    if _job(s, k):
        refuse('REFUSED: this folder already records a Stage %d job' % k)
    kept = [r for r in s.get('wrongly_recorded_stage%d' % k) or [] if _holds_result(r)]
    if kept:
        # attack round 1, A2 (and A1 for every stage): the runner cannot tell a job of other work from this submission's
        # own job whose result cannot be used (a circuit missing, other registers); a job that returned a result counts
        r = kept[0]
        refuse('REFUSED: job %s, recorded by hand for this Stage %d submission and found by fetch not to be its job, '
               'returned a result, which is stored (%s, sha256 %s...). It may be this submission\'s own job with a result '
               'that cannot be used, and a job that returned a result counts (R10), so the marker is not removed and '
               'Stage %d is not sent again in this folder. The pending marker stays and the raw result is kept. If '
               'another job in the account\'s job list near %s UTC is this submission\'s, record it with %s. Otherwise '
               'show this message to Claude' % (
                   r.get('id'), k, r.get('raw_result_file') or 'its raw result',
                   str(r.get('raw_result_sha256') or '')[:12], k, p.get('started_utc'),
                   cmd('resolve-pending --stage %d --id <its id>' % k, wd)))
    if sys.stdin is None or not sys.stdin.isatty():
        refuse('REFUSED: resolve-pending --none is confirmed at a terminal; piped or redirected input is not accepted. '
               'The pending marker stays')
    backend_name, started = p.get('backend'), p.get('started_utc')
    t0 = _parse_utc(started)
    now = datetime.datetime.now(datetime.timezone.utc)
    if t0 is None:
        refuse('REFUSED: the marker\'s time %r cannot be read, so the runner cannot tell how old it is. The pending '
               'marker stays; show this folder\'s session.json to Claude' % (started,))
    if (now - t0).total_seconds() < NONE_MIN_AGE_S:
        refuse('REFUSED: the marker was written at %s UTC, less than one minute ago, and the service may not list a new '
               'job at once. The pending marker stays; look at the account\'s job list again after %s UTC and run this '
               'command then' % (started, _utc_text(t0 + datetime.timedelta(seconds=NONE_MIN_AGE_S))))
    try:
        svc = get_service(require_pinned(s))
        # SPEC 15.4: the look ends fifteen minutes after the marker (later jobs are the whole-list look's business), and
        # a job that fetch found was not this submission's (wrongly_recorded_stage<k>) is known not to be it
        wrong = {str(r.get('id')) for r in s.get('wrongly_recorded_stage%d' % k) or [] if isinstance(r, dict)}
        look = account_job_look(svc, backend_name, started, until_utc=started,
                                exclude=set(recorded_job_ids(wd)) | wrong, after_s=RESOLVE_ID_MAX_AFTER_S)
    except SystemExit:
        raise
    except Exception as e:         # noqa: BLE001 -- the service could not be reached: the user's own look decides
        look = dict(read=False, ids=[], known=[], created={}, since=None, until=None,
                    error=mask('%s: %s' % (type(e).__name__, e))[:300])
    if look['read'] and look['ids']:
        # SPEC 14.4: each job is named with the command that records it (resolve-pending --id accepts each of them)
        refuse('REFUSED: the account\'s job list shows %d job(s) on %s created from %s to %s UTC that no folder records, '
               'so the marker is not removed: %s. If one of them is this submission, record it with the command named '
               'after it. If none of them is, show this message to Claude. The pending marker stays' % (
                   len(look['ids']), backend_name, look['since'], look['until'], '; '.join(
                       'job %s, created %s UTC: %s' % (j, look['created'].get(j), cmd(
                           'resolve-pending --stage %d --id %s' % (k, j), wd)) for j in look['ids'])))
    say('Stage %d: a submission started at %s UTC (sampler %s) is not recorded as sent.' % (
        k, started, (p.get('options') or {}).get('kind')))
    say('the runner\'s own look: %s' % _look_text(look, backend_name))
    try:
        ans = input('type yes if your account\'s job list shows no job of that time on %s (the marker is then '
                    'removed and Stage %d may be sent again here): ' % (backend_name, k))
    except EOFError:
        ans = ''
    if ans.strip() != 'yes':
        refuse('not resolved: the pending marker stays')
    s = load_session(wd)
    if _pending(s, k) is None or _pending(s, k).get('started_utc') != started or _job(s, k):
        refuse('REFUSED: the folder changed while this command waited for yes; nothing was changed')
    s.setdefault('cleared_pending_stage%d' % k, []).append(dict(
        started_utc=started, cleared_utc=utc(), sampler=(p.get('options') or {}).get('kind'),
        how='resolve-pending --none: the user looked at the account\'s job list, found no job and typed yes',
        job_list=look, failure=p.get('failure'), clock_at_submission=p.get('clock_at_submission')))     # SPEC 16.2
    s.pop('job_stage%d_pending' % k)
    save_session(wd, s)
    say('Stage %d: the pending marker is removed (recorded under cleared_pending_stage%d); Stage %d may be sent '
        'again in this folder with %s' % (k, k, k, cmd('submit-stage%d' % k, wd)))


# ================================================================================================
# fetch and conversion
# ================================================================================================
def counts_from_result(k, rec, res):
    """su3analysis input (format su3-counts-1) from a sampler result, per register, with every check.
    A pub may come back with MORE shots than sent: with gate randomisation on and the number of randomisations
    and the shots per randomisation left at 'auto', the sampler rounds the shots up to a whole number of shots
    per randomisation (seen in local mode with the client-side sampler: 500 -> 512, 1000 -> 1024, 2000 -> 2048;
    the SU(2) round's runner accepted more shots for the same reason).  More shots are accepted and recorded in
    the counts file ('returned_shots'); fewer are refused.  BC4: the layouts are the lines the job's recorded pubs name
    (pub_labels: Stage 0's six candidates, the two selected lines of Stages 1 and 2), each with its qubits from the job
    record; never a fixed list of labels."""
    import su3analysis as A
    pubs = rec['pubs']
    if len(res) != len(pubs):
        raise NotThisJob('REFUSED: the job returned %d results, its record names %d circuits: it is not this job'
                         % (len(res), len(pubs)))
    preds = _pred_entries(k)
    labels = pub_labels(rec)
    lines = rec.get('lines') or {}
    if not labels or any(lab not in lines for lab in labels):
        refuse('REFUSED: the job record names lines %s for its circuits, and records the qubits of %s' % (
            ', '.join(map(str, labels)) or 'none', ', '.join(map(str, lines)) or 'none'))
    per = {lab: {} for lab in labels}
    returned = []
    pairs = [(p[0], p[1]) for p in pubs]
    twice = sorted({'%s__%s' % x for x in pairs if pairs.count(x) > 1})
    if twice:
        # attack round 1, A4: a circuit on a line twice would silently overwrite its counts
        refuse('REFUSED: the job record names %s%s more than once, so the counts of a circuit on a line would be written '
               'over (R12)' % (', '.join(twice[:4]), ' (and %d more)' % (len(twice) - 4) if len(twice) > 4 else ''))
    for (cid, lab, _h), r in zip(pubs, res):
        regs = preds[cid]['registers']
        data = r.data
        try:
            names = sorted(data.keys())
        except Exception:          # noqa: BLE001
            refuse('REFUSED: %s__%s came back without per-register data' % (cid, lab))
        if set(names) != set(regs):
            raise NotThisJob('REFUSED: %s__%s came back with registers %s, expected %s: it is not this job' % (
                cid, lab, names, sorted(regs)))
        bits = {}
        for reg, size in regs.items():
            ba = getattr(data, reg)
            if int(ba.num_shots) < int(rec['shots_per_layout']):
                refuse('REFUSED: %s__%s returned %s shots, the job sent %s' % (cid, lab, ba.num_shots, rec['shots_per_layout']))
            if reg == 'fin':
                returned.append(int(ba.num_shots))
            elif 'fin' not in regs:
                returned.append(int(ba.num_shots))
            if len({int(getattr(data, r).num_shots) for r in regs}) != 1:
                refuse('REFUSED: %s__%s returned registers with different shot counts' % (cid, lab))
            if int(ba.num_bits) != int(size):
                refuse('REFUSED: %s__%s register %s has %s bits, expected %s' % (cid, lab, reg, ba.num_bits, size))
            bits[reg] = ba.get_bitstrings()
        per[lab][cid] = A.counts_from_register_bitstrings(bits, sizes=regs)
    layouts = {lab: {'physical_qubits': lines[lab], 'counts': per[lab]} for lab in labels}
    data = A.make_data(k, layouts, rec.get('variant') if k == 1 else None)
    data['returned_shots'] = {'sent_per_pub': int(rec['shots_per_layout']), 'min': min(returned) if returned else None,
                              'max': max(returned) if returned else None,
                              'note': 'more shots than sent are the sampler rounding up to whole randomisations'}
    return data


def store_counts(k, wd, rec_key, data, extra):
    path = Path(wd) / ('stage%d' % k) / 'counts.json'
    write_json(path, data)
    s = load_session(wd)
    # SPEC 14.2: the time of a stage's fetch is never overwritten (the lateness of the next stage is measured from it)
    s[rec_key].update(extra, counts_file=str(path.relative_to(wd)), counts_sha256=sha256_file(path),
                      fetched_utc=s[rec_key].get('fetched_utc') or utc())
    save_session(wd, s)
    write_json(Path(wd) / ('stage%d' % k) / 'job_record.json', s[rec_key])
    n = {len(lay['counts']) for lay in data['layouts'].values()}
    say('wrote %s (%s circuits x %d lines: %s)' % (path, '/'.join(str(x) for x in sorted(n)), len(data['layouts']),
                                                   ', '.join(data['layouts'])))


def ended_word(status):
    """SPEC 12.12 (runner re-attack, finding 12): the status word of an ended job, or None.  Only the exact words of
    ENDED_STATUSES count, read as the first word of the status ('JobStatus.ERROR' -> ERROR, 'CANCELLED - RAN TOO LONG'
    -> CANCELLED); a word that merely begins with one of them ('ERRORED_TRANSIENT') does not."""
    words = _status_word(status).split()
    word = words[0].rstrip('-:,;') if words else ''
    return word if word in ENDED_STATUSES else None


_ENTRY_KINDS = (('refused_stage%d', 'refused submission', 'started_utc', 'at'),
                ('not_sent_stage%d', 'not-sent submission', 'started_utc', 'at'),
                ('cleared_pending_stage%d', 'cleared marker', 'started_utc', 'cleared_utc'),
                ('ended_stage%d', 'ended job', 'started_utc', 'ended_utc'))


def orphan_look(k, wd, svc):
    """SPEC 12.5 (runner re-attack, finding 7): at every fetch of Stage k, a look at the account's job list in the time
    window of every refused, not-sent (older records), cleared and ended entry of the stage, from ten minutes before
    the entry's marker to ten minutes after its own recorded time.  A job found there that no folder under
    hardware_run/ records is stored under session['orphan_jobs'] (once), printed, and becomes a deviation of the
    stage's result; a look that cannot be read is stored under session['orphan_looks'] as 'could not be read' and
    listed with the result as information.  Returns the new orphan records."""
    s = load_session(wd)
    entries = []
    for key, label, start_key, end_key in _ENTRY_KINDS:
        for r in s.get(key % k) or []:
            if not isinstance(r, dict):
                continue
            start = r.get(start_key) or r.get('sent_utc') or r.get(end_key)
            if start is None and isinstance(r.get('job_list'), dict) and _parse_utc(r['job_list'].get('since')):
                # an older refusal record: its look began one margin before the marker
                start = _utc_text(_parse_utc(r['job_list']['since']) + datetime.timedelta(seconds=JOB_LIST_MARGIN_S))
            entries.append(dict(entry=label, started_utc=start, entry_utc=r.get(end_key) or start))
    if not entries:
        return []
    known = recorded_job_ids(wd)
    backend_name = s.get('backend')
    looks, new = [], []
    have = {o.get('id') for o in s.get('orphan_jobs') or []}
    for e in entries:
        look = account_job_look(svc, backend_name, e['started_utc'], until_utc=e['entry_utc'], exclude=known)
        looks.append(dict(e, stage=k, at=utc(), read=look['read'], error=look['error'], ids=look['ids'],
                          since=look['since'], until=look['until']))
        if not look['read']:
            say('note: the account\'s job list could not be read for the window of the %s of %s UTC (%s); the result '
                'lists this as information' % (e['entry'], e['entry_utc'], look['error']))
            continue
        for jid in look['ids']:
            if jid in have:
                continue
            have.add(jid)
            o = dict(id=jid, stage=k, backend=backend_name, created_utc=look['created'].get(jid), entry=e['entry'],
                     entry_started_utc=e['started_utc'], entry_utc=e['entry_utc'], found_utc=utc())
            new.append(o)
            say('WARNING: job %s was created at %s UTC on %s, near the %s of %s UTC, and no folder under hardware_run/ '
                'records it. It is stored under orphan_jobs in the session file and becomes a deviation of the Stage %d '
                'result; look at it in the account\'s job list and show this to Claude' % (
                    jid, o['created_utc'], backend_name, e['entry'], e['entry_utc'], k))
    s = load_session(wd)
    s.setdefault('orphan_looks', []).extend(looks)
    s.setdefault('orphan_jobs', []).extend(new)
    save_session(wd, s)
    return new


def clock_check(k, wd, rec, job):
    """SPEC 15.1 and 16.1: the job's creation time at the service (RuntimeJobV2.creation_date, as resolve-pending --id
    reads it) against the times this computer recorded.  A job is created between its marker (started_utc) and the
    moment the runner recorded it as sent (sent_utc), so a difference is flagged only when the creation time lies more
    than CLOCK_TOLERANCE_S (five minutes) before the marker or after sent_utc; seconds is the creation time less
    sent_utc.  A job recorded by resolve-pending --id has no sent_utc: its creation time is compared with the marker's
    (seconds), flagged when earlier than JOB_LIST_MARGIN_S before it or later than RESOLVE_ID_MAX_AFTER_S plus the
    preparation time the marker recorded (preflight seconds) after it.  A creation time inside the interval but more
    than CLOCK_TOLERANCE_S before sent_utc is a slow answer: stored as answer_after_s and listed as information.  Every
    comparison is stored under session['clock_checks'] ({stage, job_id, service_utc, local_utc, local_from, seconds,
    differs, answer_after_s, skipped, at}); one that cannot be made is stored as skipped.  A flagged difference is
    printed and becomes a deviation of every result of the folder (job_list_records, kind clock_differs)."""
    created = _created_utc(job)
    start = _parse_utc(rec.get('started_utc'))
    if rec.get('sent_utc'):
        local, what = rec['sent_utc'], 'sent_utc'
    else:
        local, what = rec.get('started_utc'), 'the marker\'s time'
    c = dict(stage=k, job_id=rec.get('id'), service_utc=created, local_utc=local, local_from=what, seconds=None,
             differs=False, answer_after_s=None, skipped=None, at=utc())
    t, t0 = _parse_utc(created), _parse_utc(local)
    if t is None or t0 is None:
        c['skipped'] = ('the service gives no readable creation time' if t is None else
                        'this computer recorded no readable time of sending')
    else:
        c['seconds'] = int((t - t0).total_seconds())
        if rec.get('sent_utc'):
            before = (t - start).total_seconds() if start else c['seconds']
            c['differs'] = before < -CLOCK_TOLERANCE_S or c['seconds'] > CLOCK_TOLERANCE_S
            if not c['differs'] and c['seconds'] < -CLOCK_TOLERANCE_S:
                c['answer_after_s'] = -c['seconds']
        else:
            prep = (rec.get('preflight') or {}).get('seconds') or 0
            c['differs'] = not -JOB_LIST_MARGIN_S <= c['seconds'] <= RESOLVE_ID_MAX_AFTER_S + prep
    s = load_session(wd)
    s.setdefault('clock_checks', []).append(c)
    save_session(wd, s)
    if c['differs']:
        say('WARNING: the service created job %s at %s UTC, and this computer recorded %s as %s UTC: they are %s apart. '
            'This computer\'s clock may have been wrong when Stage %d was sent, so a look at the job list may have missed '
            'a job; every result of this folder carries this as a deviation. Check the clock (timedatectl shows whether '
            'it is synchronised) before anything else is sent, and show this message to Claude.' % (
                rec.get('id'), created, what, local, _span(c['seconds']), k))
    return c


_RESOLVE_KEYS = ('id', 'recovered_from_pending_utc', 'recovered_job')     # what resolve-pending --id adds to a marker


def wrongly_recorded(k, wd, rec, why, raw):
    """SPEC 15.4: fetch found that the job recorded by resolve-pending --id is not this submission's job.  Its record moves
    to the list wrongly_recorded_stage<k> (and stage<k>/wrongly_recorded_jobs.json), the pending marker is put back as it
    was (the record less what resolve-pending and the raw result added), and the command refuses with what to do next.
    The stage carries the deviation 'a job id recorded by hand was not this submission's job' (deviation_records)."""
    s = load_session(wd)
    cur = _job(s, k)
    if not cur or cur.get('id') != rec.get('id') or _pending(s, k):
        return                     # the folder changed meanwhile: the caller's refusal stands
    marker = {key: v for key, v in cur.items() if key not in _RESOLVE_KEYS and not key.startswith('raw_result')}
    s.setdefault('wrongly_recorded_stage%d' % k, []).append(dict(cur, moved_utc=utc(), why=str(why)[:500]))
    s['job_stage%d_pending' % k] = marker
    s.pop('job_stage%d' % k)
    save_session(wd, s)
    folder = Path(wd) / ('stage%d' % k)
    write_json(folder / 'wrongly_recorded_jobs.json', s['wrongly_recorded_stage%d' % k])
    (folder / 'job_record.json').unlink(missing_ok=True)
    refuse('REFUSED: job %s, recorded by hand with resolve-pending --id, is not this submission\'s job (%s). Its record '
           'was moved to wrongly_recorded_stage%d in the session file (and stage%d/wrongly_recorded_jobs.json; its raw '
           'result stays in %s), and the pending marker of %s UTC is back as it was. The Stage %d result will carry the '
           'deviation "a job id recorded by hand was not this submission\'s job". Next: %s' % (
               rec.get('id'), str(why).replace('REFUSED: ', ''), k, k, raw['file'], marker.get('started_utc'), k,
               _after_wrong_help(k, wd, marker, rec.get('id'))))


def _after_wrong_help(k, wd, marker, job_id):
    """SPEC 16.6: what to do after fetch found that job_id, recorded by hand, is not the submission's job.  Attack round 1,
    A2: that job returned a result, which is stored, so resolve-pending --none is refused for the marker and the stage is
    not sent again in this folder (a job that returned a result counts)."""
    return ('do not record job %s again. Look in your account\'s job list for another job on %s created near %s UTC. If '
            'there is one, run: %s, then %s. If no other job lies near the marker, show this message to Claude: job %s '
            'returned a result, so the marker stays and Stage %d is not sent again in this folder' % (
                job_id, marker.get('backend') or 'the backend', marker.get('started_utc'),
                cmd('resolve-pending --stage %d --id <its id>' % k, wd), cmd('fetch --stage %d' % k, wd), job_id, k))


def fetch(k, wd, job=None):
    s = load_session(wd)
    rec = _job(s, k)
    if rec is None:
        if _pending(s, k):
            wrong = wrong_with_result(s, k)    # check round 2, R5 (b): --none is refused then, so it is not named
            if wrong:
                refuse('REFUSED: the Stage %d submission is pending (never recorded as sent), so there is nothing to '
                       'fetch: %s' % (k, closed_after_wrong_help(k, wd, _pending(s, k), wrong[-1])))
            refuse('REFUSED: the Stage %d submission is pending (never recorded as sent), so there is nothing to fetch: '
                   'run %s or %s first' % (k, cmd('resolve-pending --stage %d --id <its id>' % k, wd),
                                           cmd('resolve-pending --stage %d --none' % k, wd)))
        refuse('REFUSED: this folder records no Stage %d job' % k)
    if rec.get('counts_sha256'):
        refuse('REFUSED: the Stage %d counts were fetched already (%s)' % (k, rec.get('counts_file')))
    if rec.get('counts_refused'):
        # R10 (attack round 1, A3: every stage): a result that fetch refused stays refused; the job returned a result,
        # so it counts
        refuse('REFUSED: the result of Stage %d job %s was refused at the fetch of %s UTC (%s). %s' % (
            k, rec.get('id'), rec['counts_refused'][0].get('at'), rec['counts_refused'][0].get('why'),
            no_verdict_text(k, wd, s)))
    if rec.get('local') and job is None:
        refuse('REFUSED: a local rehearsal job is fetched by rehearse itself; it cannot be fetched by id')
    guard_origin('A fetch', FETCH_MODULES)
    svc = None
    if job is None:
        svc = get_service(require_pinned(s))
        try:
            job = svc.job(rec['id'])
        except Exception as e:     # noqa: BLE001
            refuse('NOT FETCHED: the service returned no job %s (%s). Nothing was recorded' % (rec['id'], type(e).__name__))
    try:
        res = job.result()
    except Exception as e:         # noqa: BLE001
        try:
            status = str(job.status())
        except Exception as e2:    # noqa: BLE001
            status = 'unreadable (%s)' % type(e2).__name__
        word = ended_word(status)
        ended = [word] if word else []
        if not ended:
            refuse('NOT FETCHED: no results for job %s yet (%s; status %s). Nothing was recorded: run %s again later'
                   % (rec['id'], type(e).__name__, status, cmd('fetch --stage %d' % k, wd)))
        # SPEC 11.3: the record moves to ended_stage<k> with everything it holds (the error text masked), and the
        # stage is free again in this folder (same lines, same pinned files)
        s = load_session(wd)
        moved = dict(s['job_stage%d' % k], error=mask('%s: %s' % (type(e).__name__, e))[:1000], status=status,
                     status_word=ended[0], ended_utc=utc())
        s.setdefault('ended_stage%d' % k, []).append(moved)
        s.pop('job_stage%d' % k)
        save_session(wd, s)
        write_json(Path(wd) / ('stage%d' % k) / 'ended_jobs.json', s['ended_stage%d' % k])
        opens = ((moved.get('options') or {}).get('kind') == 'primary' and ended[0] in ENDED_OPENS_FALLBACK)
        # SPEC 16.3: a job recorded by hand (recovered_from_pending_utc, kept in the moved record) frees the stage too,
        # but cannot be checked to be this submission's job: the stage carries a deviation (deviation_records)
        refuse('ENDED: job %s ended without results (%s). Its record is kept under ended_stage%d in the session file '
               '(and in stage%d/ended_jobs.json), and Stage %d is free again in this folder: it may be sent again here '
               'with %s, on the same lines and the same pinned files%s. %s' % (
                   rec['id'], status, k, k, k, cmd('submit-stage%d' % k, wd),
                   ' (after a primary job that ended in %s the pre-registered fallback, --sampler fallback, is allowed '
                   'as after a refusal: %s)' % (ended[0], cmd('submit-stage%d --sampler fallback' % k, wd)) if opens
                   else '',
                   'Its id was recorded by hand with resolve-pending --id, so the Stage %d result will carry the deviation '
                   '"a job id recorded by hand ended without results; it cannot be checked to be this submission\'s job"'
                   % k if rec.get('recovered_from_pending_utc') else
                   'An ended job is listed with later results, not as a deviation'))
    # SPEC 14.2: the wait may have taken hours; another command may have stored this stage's counts meanwhile
    s = load_session(wd)
    if (_job(s, k) or {}).get('id') != rec['id'] or _job(s, k).get('counts_sha256'):
        refuse('REFUSED: while this fetch waited, another command stored the Stage %d counts of job %s (or changed this '
               'folder\'s record of it); this fetch wrote nothing. The record that stands is shown by %s' % (
                   k, rec['id'], cmd('status', wd)))
    if svc is not None:
        # SPEC 12.5, 13.4 and 14.2: both looks at the job list after the results came back, when a job the list showed
        # late has had the whole wait to appear
        orphan_look(k, wd, svc)
        look = ledger_look(svc, s, wd)
        say('%s: %s' % ('WARNING' if look['unrecorded'] or not look['read'] else 'job list', ledger_text(look)))
        if not look['read']:
            say('Run %s once the job list can be read again; the labels of this folder\'s results follow that look.'
                % cmd('look-again', wd))
    # SPEC 11.7: the raw result goes to disk (and its sha256 into the session) before any check of it, so that a
    # refusal below leaves the data on disk
    raw = store_raw_result(k, wd, res)
    try:
        data = counts_from_result(k, rec, res)
    except SystemExit as e:
        if isinstance(e, NotThisJob) and rec.get('recovered_from_pending_utc'):
            wrongly_recorded(k, wd, rec, e.code, raw)
        # R10 (attack round 1, A3: every stage, as at Stage 0): a result that fetch refuses (a circuit missing or with
        # fewer runs than sent, wrong registers, a record naming a circuit twice) leaves the stage NO VERDICT; recorded,
        # so that it is never fetched or sent again (a Stage 1 NO VERDICT opens nothing, SPEC 18)
        s = load_session(wd)
        cur = _job(s, k)
        if cur and cur.get('id') == rec.get('id') and not cur.get('counts_sha256'):
            cur.setdefault('counts_refused', []).append(dict(at=utc(), why=mask(str(e.code))[:500],
                                                             raw_result_sha256=raw['sha256']))
            save_session(wd, s)
            write_json(Path(wd) / ('stage%d' % k) / 'job_record.json', cur)
            # F2 (check of RUN-2a): the NO VERDICT is written down as a result, with the label and head of R16
            resk = write_refused_result(k, wd, cur, e.code, raw)
            say('Stage %d: %s; written %s and %s' % (k, resk['verdict_label'], Path(wd) / ('stage%d' % k) / 'result.json',
                                                      Path(wd) / ('stage%d' % k) / 'result.txt'))
        refuse('%s. The raw result is kept in %s (sha256 %s... in the session file). %s' % (
            e.code, raw['file'], raw['sha256'][:12], no_verdict_text(k, wd, load_session(wd))))
    if svc is not None:
        clock_check(k, wd, rec, job)          # SPEC 15.1, once the result is known to be this job's
    extra = job_usage_fields(job)
    store_counts(k, wd, 'job_stage%d' % k, data, extra)
    if not rec.get('local'):
        if isinstance(extra.get('usage'), (int, float)) and not isinstance(extra.get('usage'), bool) \
                and extra['usage'] > 0:
            say('usage recorded: %s s of processor time' % extra['usage'])
        else:
            say('usage reads %s: the service may not have finished counting; later, run: %s'
                % (extra.get('usage'), cmd('usage --stage %d' % k, wd)))
    return data


REHEARSAL_NEXT = ('rehearsal: no next command is printed (look-again and the submissions are device commands; a '
                  'rehearsal goes on only through rehearse)')


def next_step(s, text):
    """Attack round 1, A13: 'Next: <text>' in a device folder; in a rehearsal folder (s['local']) REHEARSAL_NEXT, since the
    device commands are refused there."""
    return REHEARSAL_NEXT if (s or {}).get('local') else 'Next: ' + text


def no_verdict_text(k, wd, s=None):
    """R10 (attack round 1, A3: every stage): what a result that fetch refused means for Stage k, and what comes next."""
    s = s if s is not None else (load_session(wd) if (Path(wd) / SESSION).exists() else {})
    nxt = next_step(s, '%s, then show this to Claude' % cmd('look-again', wd))
    if k == 0:
        return ('Stage 0 reads NO VERDICT for all %d candidate lines (R10): the result that came back cannot be judged, so '
                'no line is checked and none is selected; round 2 ends here: Stages 1 and 2 are not sent, and Stage 0 is '
                'not sent again (the job returned a result, so it counts). %s' % (N_CANDIDATES, nxt))
    if k == 1:
        return ('Stage 1 reads NO VERDICT: the result that came back cannot be judged, so no scored number is computed; '
                'Stage 1 is not sent again in this folder (the job returned a result, so it counts), and Stage 2 is not '
                'sent (a Stage 1 NO VERDICT opens nothing, SPEC 18). %s' % nxt)
    return ('Stage 2 reads NO VERDICT: the result that came back cannot be judged, so no scored number is computed; Stage '
            '2 is not sent again in this folder (the job returned a result, so it counts); Stage 1\'s verdict stands as '
            'its own. %s' % nxt)


def stage0_no_verdict_text(wd):
    """R10: what a Stage 0 result that fetch refused means, and what comes next."""
    return no_verdict_text(0, wd)


def read_usage_again(k, wd):
    """SPEC 11.7, usage --stage K: job.usage() reads 0 until the service has finished counting (runtime_job_v2.py), and
    fetch records whatever it reads.  This reads the usage and the metrics of a fetched job again and updates only
    those fields (with the time of this reading, usage_read_utc) in the session and in stage<k>/job_record.json.
    Check round 2, R5 (c): it does the same for a job whose result fetch refused (fetch records no usage for such a job,
    and it is not fetched again): the usage and the metrics (the service's timestamps among them) are recorded in the
    job record, nothing else of the record changes, and the message says that the result was refused (NO VERDICT)."""
    s = load_session(wd)
    rec = _job(s, k)
    if rec is None:
        refuse('REFUSED: this folder records no Stage %d job' % k)
    if rec.get('local'):
        refuse('REFUSED: a local rehearsal job has no usage on the service')
    refused = bool(rec.get('counts_refused')) and not rec.get('counts_sha256')
    if not rec.get('counts_sha256') and not refused:
        refuse('REFUSED: the Stage %d job is not fetched yet: run %s first' % (k, cmd('fetch --stage %d' % k, wd)))
    svc = get_service(require_pinned(s))
    try:
        job = svc.job(rec['id'])
    except Exception as e:         # noqa: BLE001
        refuse('NOT READ: the service returned no job %s (%s). Nothing was recorded' % (rec['id'], type(e).__name__))
    extra = job_usage_fields(job)
    s = load_session(wd)
    r = s['job_stage%d' % k]
    before = r.get('usage')
    r.update(extra, usage_read_utc=utc())
    save_session(wd, s)
    write_json(Path(wd) / ('stage%d' % k) / 'job_record.json', r)
    say('Stage %d job %s: usage %s s (it read %s before); metrics recorded again in the session file and in '
        'stage%d/job_record.json%s' % (
            k, rec['id'], extra.get('usage'), before, k,
            '. The result of this job was refused at the fetch, so Stage %d reads NO VERDICT and there is nothing more to '
            'fetch; only the usage and the metrics (the service\'s timestamps) were recorded' % k if refused else ''))
    return extra


def job_usage_fields(job):
    """{'usage': ..., 'metrics': ...} read from the job (masked; 'unavailable: <error type>' when a call fails)."""
    extra = {}
    for name in ('usage', 'metrics'):
        try:
            v = getattr(job, name)()
            extra[name] = json.loads(mask(json.dumps(v, default=str)))
        except Exception as e:     # noqa: BLE001
            extra[name] = 'unavailable: %s' % type(e).__name__
    return extra


def store_raw_result(k, wd, res):
    """SPEC 11.7: stage<k>/raw_result.json = the result as the service returned it, encoded with the library's
    RuntimeEncoder (RuntimeDecoder reads it back), and its sha256, file name and time in the job record of the session
    (raw_result_file, raw_result_sha256, raw_result_utc).  Nothing is reused silently: a raw file of an earlier fetch
    that differs is moved to raw_result.earlier-<UTC>.json and listed in raw_results_before; an identical one is said
    to be identical.  A result never holds an account identifier; if its text ever matched a masked form, the masked
    text is written and the record says so (raw_result_masked).  Objects the library's encoder cannot write (the
    client-side sampler's result metadata in 0.51.0) are written by their fields or repr and their classes listed
    under raw_result_unencoded; the counts are always written by the library's encoder."""
    import dataclasses
    from qiskit_ibm_runtime import RuntimeEncoder

    class _RawEncoder(RuntimeEncoder):
        """RuntimeEncoder, except that an object it cannot write does not stop the fetch: 0.51.0's encoder cannot
        write the result metadata of the client-side (executor) sampler (qiskit_ibm_runtime.results.quantum_program.
        Metadata).  Such an object is written as {'__type__': 'runner_unencoded', '__class__', '__value__'} (its
        fields for a dataclass, else its repr), which RuntimeDecoder leaves as a plain dict; its class is recorded.
        The counts (BitArrays) are always written by the library's own encoder."""
        unencoded = set()

        def default(self, obj):
            try:
                return super().default(obj)
            except TypeError:
                name = '%s.%s' % (type(obj).__module__, type(obj).__qualname__)
                self.unencoded.add(name)
                if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
                    value = {f.name: getattr(obj, f.name) for f in dataclasses.fields(obj)}
                else:
                    value = repr(obj)
                return {'__type__': 'runner_unencoded', '__class__': name, '__value__': value}
    enc = _RawEncoder()
    enc.unencoded = set()
    try:
        text = enc.encode(res)
    except Exception as e:         # noqa: BLE001
        refuse('NOT FETCHED: the result of the Stage %d job could not be encoded to be stored as it was returned (%s). '
               'Nothing was recorded: the result stays with the service; report this before fetching again'
               % (k, mask('%s: %s' % (type(e).__name__, e))[:300]))
    masked = mask(text)
    data = (masked + '\n').encode('utf-8')
    folder = Path(wd) / ('stage%d' % k)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'raw_result.json'
    s = load_session(wd)
    rec = s['job_stage%d' % k]
    before = list(rec.get('raw_results_before') or [])
    note = None
    if path.exists():
        old = path.read_bytes()
        if old == data:
            note = 'identical to the raw result stored at an earlier fetch of this job (%s UTC)' % rec.get('raw_result_utc')
        else:
            name = _changed_name(folder, 'raw_result', ('.json',), tag='earlier')
            os.replace(path, folder / (name + '.json'))
            before.append(dict(file=name + '.json', sha256=sha256_bytes(old), utc=rec.get('raw_result_utc')))
            note = 'the raw result of an earlier fetch differs and is kept as %s' % (name + '.json')
    write_atomic(path, data)
    out = dict(raw_result_file=str(path.relative_to(wd)), raw_result_sha256=sha256_bytes(data), raw_result_utc=utc(),
               raw_result_bytes=len(data), raw_results_before=before)
    out.update(raw_result_masked=masked != text, raw_result_unencoded=sorted(enc.unencoded))
    rec.update(out)
    save_session(wd, s)
    say('wrote %s (the raw result, %.2f MB, sha256 %s...)%s' % (path, len(data) / 1e6, out['raw_result_sha256'][:12],
                                                                 '; ' + note if note else ''))
    return {'file': out['raw_result_file'], 'sha256': out['raw_result_sha256'], 'note': note}


def stored_counts(k, wd, s):
    rec = _job(s, k)
    if rec and rec.get('counts_refused') and not rec.get('counts_sha256'):
        refuse('REFUSED: no Stage %d counts: fetch refused the result of job %s (%s). %s' % (
            k, rec.get('id'), rec['counts_refused'][0].get('why'), no_verdict_text(k, wd, s)))
    if not rec or not rec.get('counts_sha256'):
        refuse('REFUSED: no fetched Stage %d counts in this folder' % k)
    p = Path(wd) / rec['counts_file']
    if not p.exists() or sha256_file(p) != rec['counts_sha256']:
        refuse('REFUSED: %s is missing or differs from the counts fetched for job %s' % (p, rec.get('id')))
    return json.loads(p.read_text()), rec


# ================================================================================================
# deviations, analysis, validation
# ================================================================================================
def deviation_records(k, rec, s, wd, extra=()):
    """[{'kind': ..., 'text': ...}] of the Stage k job rec, at this moment.  The texts are the user-visible
    deviation lines; the kinds in CHANGE_KINDS mark a change since the job was sent (SPEC 11.1).  extra: records of
    the analysis run itself (the bootstrap size), listed before those that follow the job list (job_list_records) and
    the carried ones (carried_records)."""
    out = []

    def add(kind, text):
        out.append({'kind': kind, 'text': text})
    if rec.get('local'):
        add('rehearsal', 'rehearsal: local simulation of a stored snapshot, not a device result')
    if rec.get('rehearsal_faults'):
        add('rehearsal_fault', FAULT_DEVIATION % fault_text(rec['rehearsal_faults']))
    pr = rec.get('preregistration') or {}
    for p in pr.get('problems') or []:
        add('submission_gate', 'at submission: ' + p)
    now = read_prereg()
    if pr.get('sha256') and now.get('sha256') != pr.get('sha256'):
        add('preregistration_changed', 'the pre-registration file changed since the submission')
    # SPEC 12.3 (runner re-attack, finding 3): the package's present parameter file decides, never a stored path, so a
    # moved or remounted package analyses as before (a rehearsal's own parameter file lies in its work folder)
    pf = Path(wd) / 'parameters_rehearsal.json' if rec.get('local') else params_path()
    if rec.get('parameters_sha256') and (not pf.exists() or sha256_file(pf) != rec.get('parameters_sha256')):
        add('parameters_changed', 'the parameter file changed (or is missing) since the submission')
    ch = code_hashes()
    changed = sorted(f for f in set(ch) | set(rec.get('code_sha256') or {}) if ch.get(f) != (rec.get('code_sha256') or {}).get(f))
    if changed:
        add('code_changed', 'code changed since the submission: %s' % ', '.join(changed))
    ph = prediction_hashes()
    if ph != (rec.get('predictions_sha256') or ph):
        add('predictions_changed', 'prediction files changed since the submission')
    if not rec.get('local'):
        # SPEC 12.2 (runner re-attack, finding 2): a job sent under other files than the folder's first job
        ff = folder_files(s)
        diff = files_differences(_files_of(rec), ff) if ff else []
        if diff:
            add('files_differ_from_first_job', 'this job was sent under other files than the first job of this folder '
                '(Stage %s, started %s UTC): %s differ' % (ff.get('first_stage'), ff.get('first_started_utc'),
                                                          ' and '.join(lb for lb, _p in diff)))
    # SPEC 13.3: read from the pinned export the job was sent from (its index records it), and from the folder
    if (rec.get('export') or {}).get('lines_chosen_by') == CHOSEN_HAND or 'deviation' in str(rec.get('lines_chosen_by')):
        add('hand_lines', 'lines chosen by hand, not by the ranking')
    want_shots = MF.PARAMS['shots']['per_layout']['stage%d' % k]
    if rec.get('shots_per_layout') != want_shots:
        add('shots', 'shots per layout %s, the parameters fix %s' % (rec.get('shots_per_layout'), want_shots))
    v = s.get('validation') or {}
    variant, dropped, twirl, _ = stage_plan(k, s) if k else ('look', [], True, [])
    exp = expected_options(twirl, rec.get('shots_per_layout') or 0)
    got = {kk: (rec.get('options') or {}).get(kk) for kk in exp}
    if got != exp:
        add('options', 'sampler options %s, pre-registered %s' % (got, exp))
    # R12, lock and deviation alike: this job and every earlier job of the folder ran on exactly its lines (Stage 0 on
    # the six pinned candidates, Stage 1 on the recorded selection, Stage 2 on the Stage 1 job's lines)
    bad = ran_on_problem(k, rec, s, wd)
    if bad:
        add('stage_lines', bad)
    for j in range(k):
        r = _job(s, j)
        bad = ran_on_problem(j, r, s, wd) if r else None
        if bad:
            add('stage_lines', 'an earlier stage: ' + bad)
    if k >= 1:
        if v.get('verdict') != 'PASS':
            add('lock', 'Stage 0 is not validated with a PASS')
        elif recorded_consequences(s) is None:
            add('lock', 'the Stage 0 validation records no valid consequences (R9): %s' % (v.get('consequences'),))
        if k == 1 and rec.get('variant') != variant:
            add('variant', 'Stage 1 variant %s, Stage 0 fixed %s' % (rec.get('variant'), variant))
        if k == 2 and list(rec.get('dropped_arms') or []) != list(dropped):
            add('dropped_arms', 'Stage 2 dropped arms %s, Stage 0 fixed %s' % (rec.get('dropped_arms'), dropped))
    if not rec.get('local') and not under(wd, hw_root()):
        add('folder', 'the folder is not under hardware_run/')
    for j in range(k):
        r = _job(s, j)
        if r and (r.get('backend'), r.get('lines')) != (rec.get('backend'), rec.get('lines')):
            add('other_stage_lines', 'Stage %d ran on other qubits or another backend' % j)
    if rec.get('recovered_from_pending_utc'):
        add('resolve_pending', 'the job id was recorded by hand after an interrupted submission (resolve-pending)')
    wrong = [r for r in s.get('wrongly_recorded_stage%d' % k) or [] if isinstance(r, dict)]
    if wrong:
        # SPEC 15.4: a job recorded by hand that fetch found was not this submission's job (one line for the stage)
        add('wrongly_recorded', 'a job id recorded by hand was not this submission\'s job: %s' % ', '.join(
            'job %s (recorded %s UTC, moved to wrongly_recorded_stage%d %s UTC)' % (
                r.get('id'), r.get('recovered_from_pending_utc'), k, r.get('moved_utc')) for r in wrong))
    by_hand = [r for r in _ended(s, k) if isinstance(r, dict) and r.get('recovered_from_pending_utc')]
    if by_hand:
        # SPEC 16.3: a job recorded by hand that ended without results (one line for the stage)
        add('ended_by_hand', 'a job id recorded by hand ended without results; it cannot be checked to be this '
            'submission\'s job: %s' % ', '.join('job %s (recorded %s UTC, ended %s UTC)' % (
                r.get('id'), r.get('recovered_from_pending_utc'), r.get('ended_utc')) for r in by_hand))
    if rec.get('stage2_after_stage1_not_passed'):
        # SPEC 18: the field keeps its old name (stage2_after_stage1_not_passed) so that stored records stay readable
        add('continue_after_fail', 'rehearsal: Stage 2 was sent after a Stage 1 whose verdict does not open it '
            '(--continue-after-fail)')
    want_omit = fallback_omitted(k) if (rec.get('options') or {}).get('kind') == 'fallback' else []
    if list(rec.get('omitted_arms') or []) != want_omit:
        add('omitted_arms', 'arms left out %s, the sampler used fixes %s' % (rec.get('omitted_arms') or [], want_omit))
    if not rec.get('local'):
        # SPEC 12.8: sent late (not a change kind: the files are those as sent)
        when = _parse_utc(rec.get('sent_utc') or rec.get('started_utc'))
        age = lateness(k, s, (rec.get('preregistration') or {}).get('adopted_date'), when)
        if age['late']:
            add('sent_late', 'sent late: %s' % age['text'])
    if not rec.get('local'):
        # SPEC 11.2: the folders found at submission (kept in the record, so a folder deleted since still counts)
        # and those found now, with a job of this stage started at or before this one was sent
        ref = rec.get('sent_utc') or rec.get('started_utc')
        names = sorted(set(rec.get('earlier_attempts') or []) |
                       set(earlier_attempts(k, wd, ref if _parse_utc(ref) else None)))
        if names:
            add('not_first_attempt', _not_first_text(k, names))
            further = further_attempt_text(wd, names) if k == 0 else None
            if further:
                add('further_attempt', further)
    out += [dict(d) for d in extra]
    if not rec.get('local'):
        out += job_list_records(k, s, wd)
    return out + carried_records(k, s, {d['text'] for d in out})


def job_list_records(k, s, wd):
    """SPEC 14.1: the deviations of Stage k that follow the account's job list (kinds JOB_LIST_KINDS), from the folder's
    present records: the orphan jobs of this stage (SPEC 12.5), every job that a look at the whole job list showed
    unrecorded (SPEC 13.4; kept once seen, also when a folder records it later: it was not this folder's), a latest
    look that could not be read, a clock difference found at any fetch (SPEC 15.1), and a Stage k submission made while
    the clock was not reported synchronised (SPEC 16.2)."""
    out = []
    for o in s.get('orphan_jobs') or []:
        if o.get('stage') == k:
            out.append(dict(kind='orphan_job', text='a job was created at %s UTC although the submission was recorded as '
                            'not sent: job %s (found in the account\'s job list near the %s of %s UTC)' % (
                                o.get('created_utc'), o.get('id'), o.get('entry'), o.get('entry_utc'))))
    led = s.get('ledger') or {}
    # a job listed above as an orphan of this stage, or one this folder records, is not repeated; SPEC 15.4: except a
    # job recorded by hand (resolve-pending --id) whose counts were not fetched yet: until fetch has found its result to
    # be this submission's, a job the list showed before it was recorded stays a deviation; SPEC 16.3: so does one recorded
    # by hand that ended without results (it was never found to be this submission's)
    unconfirmed = {str(r.get('id')) for j in STAGES for r in [_job(s, j)] + list(_ended(s, j))
                   if isinstance(r, dict) and r.get('recovered_from_pending_utc') and not r.get('counts_sha256')}
    skip = (set(_job_ids_of(s)) - unconfirmed) | {o.get('id') for o in s.get('orphan_jobs') or [] if o.get('stage') == k}
    for o in led.get('unrecorded') or []:
        if o.get('id') not in skip:
            out.append(dict(kind='unrecorded_job', text='the account\'s job list showed a job on this backend that no '
                            'folder under hardware_run/ recorded when it was seen: %s, created %s UTC; it may be an '
                            'earlier attempt or unrelated work' % (o.get('id'), o.get('created_utc'))))
    if led and not led.get('read'):
        out.append(dict(kind='job_list_unread', text='the account\'s job list could not be read at %s UTC; an unrecorded '
                        'job cannot be excluded (run: %s)' % (led.get('at'), cmd('look-again', wd))))
    # SPEC 15.1: a difference between the service's clock and this computer's, found at a fetch of any stage
    seen = set()
    for c in s.get('clock_checks') or []:
        if isinstance(c, dict) and c.get('differs') and (c.get('stage'), c.get('job_id')) not in seen:
            seen.add((c.get('stage'), c.get('job_id')))
            out.append(dict(kind='clock_differs', text='this computer\'s clock and the service\'s differed by %d minutes '
                            'when Stage %s was sent; a look at the job list may have missed a job' % (
                                round(abs(c.get('seconds') or 0) / 60.0), c.get('stage'))))
    # SPEC 16.2: any record of a Stage k submission made while the clock was not reported synchronised (one line)
    if any(isinstance(r.get('clock_at_submission'), dict) and r['clock_at_submission'].get('synchronised') is not True
           for r in submission_records(s, k)):
        out.append(dict(kind='clock_not_synchronised', text='a submission of Stage %d was made while this computer did '
                        'not report its clock as synchronised' % k))
    # attack round 1, A1 (i): a job that returned a result, recorded under ended, refused or wrongly recorded jobs or
    # (check round 2, R6) under cleared or not-sent submissions (of any stage): a deviation of every result of the folder,
    # computed again at every relabel like the lines above
    for j, what, r in returned_result_records(s):
        out.append(dict(kind=RETURNED_RESULT_KIND, text=returned_result_deviation_text(j, what, r)))
    return out


def returned_result_deviation_text(j, what, r):
    """Attack round 1, A1: the deviation's words for a record r of Stage j that holds a result and lies in the list with
    the plain name what (FREED_KEYS); status names such a record in the same words (check round 2, R5 (a))."""
    return ('a job that returned a result is recorded in this folder\'s session file as %s: Stage %d job %s (its record '
            'holds %s); a job that returned a result counts, and its stage is not sent again in this folder' % (
                what, j, r.get('id'), ', '.join(_holds_result(r))))


def carried_records(k, s, own):
    """SPEC 11.1: the deviations of the records that unlocked Stage k (s['validation'], and for Stage 2 also
    s['analysis_stage1']) carried into its own list, one 'unlocked_by' line per record; a text in own (this stage's own
    texts, such as the rehearsal line or a job the list showed) is not repeated."""
    out = []
    for name, key in (('Stage 0 validation', 'validation'), ('Stage 1 analysis', 'analysis_stage1'))[:k]:
        texts = [d.get('text') for d in _record_deviations(s.get(key) or {})
                 if d.get('kind') != 'unlocked_by' and d.get('text') not in own]
        if texts:
            out.append(dict(kind='unlocked_by', text='the %s that unlocked this stage was NOT as pre-registered: %s' % (
                name, '; '.join(texts))))
    return out


def _record_deviations(r):
    """The deviation records of a session record ('deviation_records'; a record holding texts only is read with
    kind 'unknown', which is not a change kind)."""
    if r.get('deviation_records') is not None:
        return list(r['deviation_records'])
    return [{'kind': 'unknown', 'text': t} for t in (r.get('deviations') or [])]


def deviations(k, rec, s, wd):
    """The deviation texts (deviation_records without the kinds)."""
    return [d['text'] for d in deviation_records(k, rec, s, wd)]


def is_changed(dev_records):
    """SPEC 11.1: True when a deviation says that a file the job was judged by changed since the job was sent."""
    return any(d.get('kind') in CHANGE_KINDS for d in dev_records)


def information(k, rec, s, wd=None):
    """Things a result lists that are not deviations (SPEC 11.3 and 11.4): earlier jobs of this stage in this
    folder that ended without results, pending markers removed with resolve-pending --none, refusals and
    submissions that were not sent.  SPEC 15.1, 15.4, 16.1 and 17: a comparison of the clocks that was skipped, a slow
    answer, the folders holding a copy of a Stage k record of this folder (wd; SPEC 17.1), and the jobs that the latest
    look at the whole job list found after the end of its window (SPEC 17.2)."""
    out = []
    for c in s.get('clock_checks') or []:
        if isinstance(c, dict) and c.get('stage') == k and c.get('job_id') == rec.get('id') and c.get('skipped'):
            out.append('the creation time of job %s at the service was not compared with this computer\'s time: %s'
                       % (c.get('job_id'), c.get('skipped')))
    slow = [c for c in s.get('clock_checks') or [] if isinstance(c, dict) and c.get('stage') == k
            and c.get('job_id') == rec.get('id') and c.get('answer_after_s')]
    if slow:
        # SPEC 16.1: a slow answer, the creation time inside the time of sending (not a clock difference); the latest
        out.append('the answer to the Stage %d submission came %d minutes after the service created the job' % (
            k, round(slow[-1]['answer_after_s'] / 60.0)))
    if wd is not None and not rec.get('local'):
        copies = []
        earlier_attempts(k, wd, copies=copies)
        out += ['a copy of this folder: %s' % name for name in copies]
    for o in (s.get('ledger') or {}).get('later') or []:
        # SPEC 17.2: the creation time, the end of the window at that look, and that the job is listed as information
        out.append('the account\'s job list showed job %s, created %s UTC, after the end of the whole-list look\'s window '
                   'at the look of %s UTC (%s UTC, fifteen minutes after this folder\'s latest submission); it is listed '
                   'as information' % (o.get('id'), o.get('created_utc'), (s.get('ledger') or {}).get('at'),
                                       (s.get('ledger') or {}).get('until')))
    # attack round 1, A1: a record under ended_stage<k> that holds a result is not a job that ended without results (it
    # is a deviation, job_list_records); its summary in a later job record is left out with it
    returned = {r.get('id') for _j, _w, r in returned_result_records(s, k)} - {None}
    ended = {(r.get('id'), r.get('ended_utc')): r for r in list(rec.get('ended_before') or []) + _ended(s, k)
             if r.get('id') not in returned and not _holds_result(r)}
    for r in ended.values():
        out.append('an earlier Stage %d job in this folder ended without results: job %s (%s), sampler %s, ended '
                   '%s UTC' % (k, r.get('id'), r.get('status'), r.get('sampler') or (r.get('options') or {}).get('kind'),
                               r.get('ended_utc')))
    # check round 2, R6: in the lists of cleared, refused and not-sent submissions too, a record that holds a result is a
    # deviation (job_list_records), not one of these information lines
    cleared = {r.get('started_utc'): r for r in list(rec.get('cleared_pending_before') or [])
               + list(s.get('cleared_pending_stage%d' % k) or []) if not _holds_result(r)}
    for r in cleared.values():
        out.append('a pending Stage %d submission started at %s UTC was cleared at %s UTC with resolve-pending --none '
                   '(the user found no job in the account\'s job list)' % (k, r.get('started_utc'), r.get('cleared_utc')))
    for r in rec.get('refused_before') or []:
        if _holds_result(r):
            continue
        out.append('before this job, the %s sampler was refused (%s) at %s UTC' % (r.get('kind'), r.get('classified'),
                                                                                  r.get('at')))
    # records of the first review's runner (SPEC 11.4); since SPEC 12.5 no failure is recorded as 'not sent'
    for r in s.get('not_sent_stage%d' % k) or []:
        if _holds_result(r):
            continue
        if r.get('at') and rec.get('started_utc') and r['at'] <= rec['started_utc']:
            out.append('before this job, a %s submission failed and was not sent (the account\'s job list showed no '
                       'job) at %s UTC' % (r.get('kind'), r.get('at')))
    # SPEC 12.5: a look for orphan jobs that could not be read (each window once, the latest result counts)
    latest = {}
    for lk in s.get('orphan_looks') or []:
        if lk.get('stage') == k:
            latest[(lk.get('entry'), lk.get('entry_utc'))] = lk
    for (entry, at), lk in sorted(latest.items(), key=lambda kv: str(kv[0])):
        if not lk.get('read'):
            out.append('the look at the account\'s job list for jobs that no folder records, in the window of the %s of '
                       '%s UTC, could not be read (%s)' % (entry, at, lk.get('error')))
    return out


def _label(verdict, devs):
    """The verdict label: round 1's words, 'as pre-registered' or 'NOT as pre-registered', and R16's fixed words of round
    2 (ROUND2_LABEL) after them.  The only place that builds a label."""
    return '%s (%s), %s' % (verdict, 'NOT as pre-registered' if devs else 'as pre-registered', ROUND2_LABEL)


STAGE2_OWN_VERDICT = ('this is Stage 2\'s own verdict: each stage has its own verdict and there is no overall PASS '
                      '(pre-registration, Section 6); Stage 1\'s verdict is in stage1/result.txt')


def _service_time(rec, name):
    """(text, aware datetime) of the service's own timestamp name ('finished', 'running') in a job record's metrics
    (job.metrics()['timestamps'], recorded at fetch and by usage --stage); (None, None) when it is missing, and (text,
    None) when it cannot be read as a time with its zone."""
    m = (rec or {}).get('metrics')
    ts = m.get('timestamps') if isinstance(m, dict) else None
    v = ts.get(name) if isinstance(ts, dict) else None
    if not isinstance(v, str) or not v.strip():
        return None, None
    try:
        t = datetime.datetime.fromisoformat(v.strip().replace('Z', '+00:00'))
    except ValueError:
        return v, None
    return v, (t if t.tzinfo is not None else None)


def stage_gap(k, s, rec):
    """R14 (reported, no verdict): for a Stage 1 or 2 job rec, the time from the service's "finished" of the folder's
    Stage k-1 job to the service's "running" of this job, from the service's own timestamps.  {'previous_stage',
    'previous_job', 'previous_finished', 'running', 'seconds' (None: not given), 'text'}."""
    prev = _job(s, k - 1) or {}
    f_text, f = _service_time(prev, 'finished')
    r_text, r = _service_time(rec, 'running')
    sec = (r - f).total_seconds() if (f is not None and r is not None) else None
    if sec is None:
        missing = [w for w, x in (('the "finished" of the Stage %d job' % (k - 1), f), ('the "running" of this job', r))
                   if x is None]
        what = 'not given (%s %s)' % (' and '.join(missing), 'is missing or cannot be read' if len(missing) == 1
                                       else 'are missing or cannot be read')
    else:
        what = '%s%s' % ('-' if sec < 0 else '', _span(sec))
    text = ('time from the "finished" of the Stage %d job %s (%s) to the "running" of this job (%s), the service\'s '
            'timestamps: %s (R14; reported, no verdict)' % (k - 1, prev.get('id'), f_text or 'not given',
                                                           r_text or 'not given', what))
    return dict(previous_stage=k - 1, previous_job=prev.get('id'), previous_finished=f_text, running=r_text,
                seconds=None if sec is None else round(sec, 3), text=text)


READOUT_FLAG_AT = MF.PARAMS['stage0_rule']['final_readout_error_max']    # 0.05: Stage 0's own limit (R17), no copy
READOUT_FLAG_TEXT = 'a line that passed the check at Stage 0 read worse in this job'


def _num_or_none(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v


def selected_lines_readout(k, s, rec, res):
    """R17 (reported, no verdict): the final readout errors (su3analysis.FINAL_BITS of the stage; the spare's rec0 only
    in Stage 1's recorded form) of each line of the recorded selection, from this job's own calibration circuits
    (res['readout']), with a flag where one is READOUT_FLAG_AT or more, or has no value.  The flag changes no verdict.
    {'lines': {label: {'physical_qubits', 'errors': {bit: {'e0', 'e1'}}, 'flagged': [..]}}, 'flag_at', 'text': [..]}."""
    import su3analysis as A
    sel = recorded_selection(s) or pub_labels(rec)
    bits = [b for b in A.FINAL_BITS[k] if b != 'rec0' or (k == 1 and rec.get('variant') == 'recorded')]
    lines = rec.get('lines') or {}
    out, text = {}, []
    for lab in sel:
        ro = (res.get('readout') or {}).get(lab) or {}
        errs, flagged = {}, []
        for b in bits:
            e = ro.get(b) or {}
            errs[b] = {'e0': e.get('e0'), 'e1': e.get('e1')}
            for kind in ('e0', 'e1'):
                v = errs[b][kind]
                if not _num_or_none(v):
                    flagged.append('%s %s without a value' % (b, kind))
                elif v >= READOUT_FLAG_AT:
                    flagged.append('%s %s %.4f' % (b, kind, v))
        out[lab] = dict(physical_qubits=lines.get(lab), errors=errs, flagged=flagged)
        shown = '; '.join('%s e0 %s, e1 %s' % ((b,) + tuple('%.4f' % x if _num_or_none(x) else 'no value'
                                                            for x in (errs[b]['e0'], errs[b]['e1']))) for b in bits)
        text.append('final readout errors of line %s %s from this job\'s calibration circuits (e0 = P(1|0), e1 = P(0|1)): '
                    '%s; %s (R17; reported, no verdict)' % (
                        lab, lines.get(lab), shown,
                        'FLAG (%s): %s; the flag changes no verdict' % (', '.join(flagged), READOUT_FLAG_TEXT)
                        if flagged else 'none is %.3f or more' % READOUT_FLAG_AT))
    return dict(lines=out, flag_at=READOUT_FLAG_AT, text=text)


def reported_lines(k, s, rec, res):
    """R14 and R17: what a Stage 1 or Stage 2 result reports without a verdict ({} for Stage 0), kept in result.json
    under runner['reported'] (its lines of text), runner['stage_gap'] and runner['selected_lines_readout']."""
    if k not in (1, 2):
        return {}
    gap, ro = stage_gap(k, s, rec), selected_lines_readout(k, s, rec, res)
    return dict(stage_gap=gap, selected_lines_readout=ro, reported=[gap['text']] + ro['text'])


def _header(k, rec, devs, label, info=(), reported=()):
    """The head of stage<k>/result.txt: the title (su3analysis.result_title, the words of format_result's first line),
    round 1's result (R16), the job and the lines it ran on (its pubs' labels, with their qubits), the VERDICT line;
    for Stages 1 and 2, what they report without a verdict (R14 and R17) after the calibration line."""
    lines = rec.get('lines') or {}
    L = [A.result_title(ROUND) + ' -- Stage %d' % k,
         ROUND1_LINE,
         'device test: every number is compared with the exact outcome of the circuit as built',
         'job %s on %s, lines %s (%s), sampler %s, sent %s UTC' % (
             rec.get('id'), rec.get('backend'), '  '.join('%s %s' % (lab, lines.get(lab)) for lab in pub_labels(rec)),
             rec.get('lines_chosen_by'), (rec.get('options') or {}).get('sampler'), rec.get('sent_utc')),
         'VERDICT: %s' % label]
    if k == 2:
        # SPEC 18: Stage 2 is sent after a Stage 1 PASS or FAIL; its verdict is its own, and the round has none
        L.append(STAGE2_OWN_VERDICT)
    cal = calibration_line(rec)
    if cal:
        L.append(cal)
    if reported:
        L.append('reported, no verdict:')
        L += ['  - %s' % d for d in reported]
    if devs:
        L.append('deviations from the pre-registration (%d):' % len(devs))
        L += ['  - %s' % d for d in devs]
    if info:
        L.append('information (not deviations):')
        L += ['  - %s' % d for d in info]
    return '\n'.join(L) + '\n\n'


def calibration_line(rec):
    """SPEC 12.8: the calibration taken at the submission, as the result lists it (None for a rehearsal)."""
    if rec.get('local'):
        return None
    snap, err = rec.get('calibration_at_submission'), rec.get('calibration_at_submission_error')
    if snap:
        return ('calibration at submission: taken (calibration time %s); the numbers of the qubits of the lines sent '
                'are in the job record under calibration_at_submission, beside those of lines.json' % (
                    snap.get('calibration_time') or 'not given'))
    if err:
        return 'calibration at submission: could not be taken (%s)' % err
    return 'calibration at submission: not recorded'


def tau_status_text(k, rec, changed):
    """SPEC 12.12 (instructions dry run, finding 7): the text printed beside the tolerance.  A device job sent under an
    adopted pre-registration reads 'pre-registered value' (su3analysis.TAU_STATUS_ADOPTED); a run made after a change
    says that the value is the code's at this run; anything else keeps su3manifest's draft text (None: the analysis'
    default)."""
    import su3analysis as A
    if k not in (1, 2) or rec.get('local') or (rec.get('preregistration') or {}).get('status') != 'ADOPTED':
        return None
    if changed:
        return ('the value of the code at this run, which was made after a change since the job was sent (see the '
                'deviations)')
    return A.TAU_STATUS_ADOPTED


def candidate_ranks(wd, lines):
    """R17 (reported only): {label: rank in the ranking} of the six candidate lines, read from the folder's lines.json
    (written by 'lines' or a rehearsal) where its candidate rows name exactly these lines; {} when it holds none."""
    try:
        doc = json.loads((Path(wd) / 'lines.json').read_text())
        rows = {r.get('label'): r for r in doc.get('candidates') or [] if isinstance(r, dict)}
        return {lab: int(rows[lab]['rank']) for lab in CANDIDATES
                if lab in rows and [int(q) for q in rows[lab].get('line') or []] == [int(q) for q in lines[lab]]}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}


def sent_export_lines(rec, wd=None):
    """BC3 (check of RUN-2a, finding F1): (lines, problem) of the pinned export a job was sent from, read from the
    export index its record names (sent_export_index: export.folder, relative to the package folder, or for a rehearsal
    to its work folder wd; export.index_file), which must hash to the index sha256 the record holds (the pinned one,
    load_sent_circuits).  lines is {label: [x, y, z]} in the pinned order, or None with problem the reason in words."""
    p, _ph, why = sent_export_index(rec, wd)
    if p is None:
        return None, why
    try:
        lines = json.loads(p.read_text()).get('lines')
    except (ValueError, OSError, AttributeError) as e:
        return None, 'the export index %s cannot be read (%s)' % (rel_path(p, wd), type(e).__name__)
    bad = candidate_lines_problem(lines)
    if bad:
        return None, 'the pinned export the job was sent from (%s) holds %s' % (rel_path(p, wd), bad)
    return {lab: [int(q) for q in lines[lab]] for lab in CANDIDATES}, None


def stage0_candidates(rec, wd=None):
    """BC3: params['candidates'] of a Stage 0 analysis, validation or re-derivation: the six pinned candidate lines in
    the pinned order (CANDIDATES, the order of the pinned export; never an order read from the data), each with the
    physical qubits of the pinned export the job was sent from (sent_export_lines; check of RUN-2a, F1) and its rank
    when the submission recorded it.  Refuses when the record does not hold the six candidate lines, when that export
    cannot be read back at its pinned hash, or when its lines differ from the record's: a Stage 0 analysis is never made
    without the pinned lines."""
    lines = rec.get('lines')
    bad = candidate_lines_problem(lines)
    if bad:
        refuse('REFUSED: a Stage 0 analysis is made only on the six pinned candidate lines %s (BC3), and the Stage 0 job '
               'record holds %s; nothing was analysed' % (', '.join(CANDIDATES), bad))
    pinned, why = sent_export_lines(rec, wd)
    if pinned is None:
        # attack round 1, A7: the file named once, said to differ from the export the job was sent from, and the next step
        refuse('REFUSED: a Stage 0 analysis takes the six candidate lines from the pinned export the job was sent from '
               '(BC3), and %s; nothing was analysed. %s' % (why, _restore_text(rec)))
    if any([int(q) for q in lines[lab]] != pinned[lab] for lab in CANDIDATES):
        refuse('REFUSED: the Stage 0 job record names lines %s, and the pinned export it was sent from names %s (BC3); '
               'nothing was analysed' % (_lines_text(lines), _lines_text(pinned)))
    lines = pinned
    ranks = rec.get('candidate_ranks') or {}
    return [{'label': lab, 'physical_qubits': [int(q) for q in lines[lab]],
             'rank': ranks.get(lab) if isinstance(ranks.get(lab), int) else None} for lab in CANDIDATES]


def _stage0_params_problem(k, params):
    """BC3: the runner never makes a Stage 0 analysis without the six pinned candidates."""
    c = (params or {}).get('candidates')
    if k == 0 and (not isinstance(c, list) or [x.get('label') for x in c if isinstance(x, dict)] != list(CANDIDATES)):
        return ('a Stage 0 analysis is made only with the six pinned candidate lines %s in the pinned order (BC3); it '
                'was asked without them' % ', '.join(CANDIDATES))
    return None


def analyze_with_rule(k, data, preds, params):
    """su3analysis.analyze_stage, refused for a Stage 0 analysis without the pinned candidates (BC3)."""
    bad = _stage0_params_problem(k, params)
    if bad:
        refuse('REFUSED: %s. Nothing was analysed' % bad)
    return A.analyze_stage(k, data, predictions=preds, params=params)


def analysis_params(k, rec, nboot=None, z3=True, tau_status=None, wd=None):
    """The parameters of the analysis of the Stage k job rec: the round (R16: every result of the runner carries round
    2 and its title), for Stage 0 the pinned candidates (stage0_candidates) and the runs sent per circuit per line (the
    job's shots per layout, R6), for Stage 1 its form, for Stage 2 the dropped arms, the arms left out under the
    fallback, the bootstrap size and the Z3 comparison."""
    p = {'z3_comparison': bool(z3), 'round': ROUND}
    if k == 0:
        p['candidates'] = stage0_candidates(rec, wd)
        sent = rec.get('shots_per_layout')
        if isinstance(sent, bool) or not isinstance(sent, int) or sent < 1:
            refuse('REFUSED: the Stage 0 job record holds no number of runs sent per circuit (shots_per_layout %r), so '
                   'the check of a line (R6) cannot be made; nothing was analysed' % (sent,))
        p['shots_sent_per_circuit'] = sent
    if tau_status is not None:
        p['tau_status'] = tau_status
    if k == 1:
        p['stage1_variant'] = rec.get('variant', 'look')
    if k == 2:
        p['stage2_looked_dropped'] = bool(rec.get('dropped_arms'))
    if rec.get('omitted_arms'):
        p['omitted_arms'] = list(rec['omitted_arms'])
        p['omitted_reason'] = rec.get('omitted_reason')
    if nboot is not None:
        p['nboot'] = int(nboot)
    return p


def _changed_name(folder, stem, suffixes, tag='changed'):
    """'<stem>.<tag>-<UTC>' not yet used in folder for any of the suffixes (a second run in the same second gets
    -2, -3, ...)."""
    base = '%s.%s-%s' % (stem, tag, time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
    name, n = base, 1
    while any((Path(folder) / (name + suf)).exists() for suf in suffixes):
        n += 1
        name = '%s-%d' % (base, n)
    return name


def _would_store(old, job_id, final):
    """SPEC 11.1: (stored, note) of a new record of job job_id (final or not) against the record old that stands (None:
    none), by the rules of _store_record, without storing anything."""
    if not old or old.get('job_id') != job_id:
        return True, None
    if old.get('final') is True:
        return False, ('the final record of %s UTC stands (%s); a final record is never replaced'
                       % (old.get('at'), old.get('label')))
    if not final:
        return False, ('the earlier record of %s UTC (made after a change, not final) stays; a run after a change '
                       'replaces nothing' % old.get('at'))
    return True, 'it replaces the earlier record of %s UTC, which was made after a change' % old.get('at')


def _store_record(s, key, new):
    """SPEC 11.1: put the record new under s[key] unless the rules keep the old one.  (stored, note)."""
    stored, note = _would_store(s.get(key), new.get('job_id'), bool(new.get('final')))
    if stored:
        s[key] = new
    return stored, note


def _standing_record(k, s, wd):
    """Attack round 1, A9: the record of Stage k that stands in the folder ({job_id, final, at, label} at least), or
    None: the session record of Stages 0 and 1 (validation, analysis_stage1); for Stage 2, which has no session record,
    its stage2/result.json."""
    if k in _ANALYSED:
        return s.get(_ANALYSED[k])
    try:
        r = json.loads((Path(wd) / ('stage%d' % k) / 'result.json').read_text())
        run = r['runner']
        return dict(job_id=run.get('job_id'), final=run.get('final'), at=run.get('analysed_utc'),
                    label=r.get('verdict_label'))
    except (OSError, ValueError, KeyError, TypeError):
        return None


def result_files_decision(k, s, wd, rec, validating):
    """Attack round 1, A9: (write, note) for a run of Stage k made with no change since the job was sent: whether it
    writes stage<k>/result.json and result.txt.  The stored result files change only when the record changes (or, by
    relabel, when a look at the account's job list changes the label): written when result.json is missing, or when the
    run's record will be stored (validate for Stage 0; analyze-stage1 for Stage 1 until a Stage 2 job is sent or
    started; Stage 2's result.json is its record).  analyze-stage0 stores no record: it writes only a missing file."""
    if not (Path(wd) / ('stage%d' % k) / 'result.json').exists():
        return True, None
    standing = _standing_record(k, s, wd)
    if k == 0 and not validating:
        return False, ('analyze-stage0 records nothing (validate makes the record of Stage 0)%s' % (
            '; the record that stands is that of %s UTC (%s)' % (standing.get('at'), standing.get('label'))
            if standing else ''))
    if k == 1 and (_job(s, 2) or _pending(s, 2)):
        return False, ('a Stage 2 job was sent (or started) on the Stage 1 analysis that stands (%s UTC, %s), so it is '
                       'not replaced' % ((standing or {}).get('at'), (standing or {}).get('label')))
    return _would_store(standing, rec.get('id'), True)


_ANALYSED = {0: 'validation', 1: 'analysis_stage1'}     # the session record of an analysed stage (Stage 2 has none)

def _result_head(round_):
    """'\\n\\n' + the first words of format_result for a result of round round_ (None: a result without a round), with
    the place of the stage number: where the analysis' text begins in result.txt."""
    return '\n\n' + A.result_title(round_) + ' -- Stage %d analysis'


_RESULT_HEAD = _result_head(ROUND)        # BC5 as corrected: built from su3analysis' title words, no second copy


def _relabelled(k, old, s, wd):
    """SPEC 14.1: the deviation records old of Stage k with those that follow the job list, and the carried lines, made
    again from the folder's present records; every other deviation is kept as it is, in its place."""
    keep = [dict(d) for d in old if d.get('kind') not in RECOMPUTED_KINDS + ('unlocked_by',)]
    keep += job_list_records(k, s, wd)
    return keep + carried_records(k, s, {d['text'] for d in keep})


def result_text(k, rec, res):
    """(head, body) of stage<k>/result.txt as analyze writes it, built from res (result.json) and the job record.  A
    Stage 0 result that fetch refused (R10; res['fetch_refused']) has no analysis: its body is refused_result_body."""
    import su3analysis as A
    run = res['runner']
    head = _header(k, rec, run['deviations'], res['verdict_label'], run.get('information') or (),
                   run.get('reported') or ())
    return head, (refused_result_body(res) if res.get('fetch_refused') else A.format_result(res))


def refused_result_body(res):
    """R10 (check of RUN-2a, finding F2): the body of stage0/result.txt for a Stage 0 result that fetch refused.  It
    begins with the words of format_result's first line (so that result_text_repaired finds it) and says that no line
    was checked or selected."""
    fr = res['fetch_refused']
    k = res['stage']
    L = [A.result_title(res.get('round')) + ' -- Stage %d analysis: none (fetch refused the result)' % k]
    if k == 0:
        L.append('VERDICT: %s for all %d candidate lines (R10)' % (res['verdict'], len(res.get('candidates') or [])))
    else:
        L.append('VERDICT: %s for Stage %d on lines %s' % (res['verdict'], k, _and(res.get('layouts') or [])))
    L += ['fetch refused the result that came back (%s UTC): %s' % (fr.get('at'), fr.get('why')),
          'raw result kept: %s (sha256 %s)' % (fr.get('raw_result_file'), fr.get('raw_result_sha256'))]
    if k == 0:
        L += ['no line was checked and none is selected; round 2 ends here: Stages 1 and 2 are not sent, and Stage 0 is '
              'not sent again (the job returned a result, so it counts)',
              'candidate lines (pinned order): ' + '; '.join('%s %s: %s' % (c['label'], c['physical_qubits'], c['verdict'])
                                                             for c in res.get('candidates') or [])]
    elif k == 1:
        L.append('no scored number was computed; Stage 1 is not sent again in this folder (the job returned a result, so '
                 'it counts), and Stage 2 is not sent (a Stage 1 NO VERDICT opens nothing, SPEC 18)')
    else:
        L.append('no scored number was computed; Stage 2 is not sent again in this folder (the job returned a result, so '
                 'it counts); Stage 1\'s verdict stands as its own')
    return '\n'.join(L) + '\n'


def write_refused_result(k, wd, rec, why, raw):
    """R10 (check of RUN-2a, finding F2; attack round 1, A3: Stages 1 and 2 alike): a result that fetch refused is written
    down like any result: stage<k>/result.json and result.txt with the verdict NO VERDICT (at Stage 0 for every
    candidate; at Stages 1 and 2 on the lines the job ran on), the label of R16 (round
    1's words and ROUND2_LABEL, with this job's deviations) and the head of every result text (round 1's result first).
    relabel keeps its label up to date with the account's job list like any other result."""
    s = load_session(wd)
    dev_records = deviation_records(k, rec, s, wd)
    devs = [d['text'] for d in dev_records]
    label = _label('NO VERDICT', devs)
    lines = rec.get('lines') or {}
    res = dict(stage=k, round=ROUND, verdict='NO VERDICT', verdict_label=label,
               fetch_refused=dict(at=utc(), why=mask(str(why))[:500], raw_result_file=raw.get('file'),
                                  raw_result_sha256=raw.get('sha256')))
    if k == 0:
        res.update(candidates=[dict(label=lab, physical_qubits=lines.get(lab), verdict='NO VERDICT') for lab in CANDIDATES],
                   selected_lines=[], n_candidates=N_CANDIDATES, n_passed=None)
    else:
        # attack round 1, A3: a Stage 1 or Stage 2 result that fetch refused, on the lines its job ran on
        res.update(layouts=pub_labels(rec))
    res.update(runner=dict(job_id=rec.get('id'), backend=rec.get('backend'), lines=rec.get('lines'),
                           lines_chosen_by=rec.get('lines_chosen_by'), sampler=(rec.get('options') or {}).get('sampler'),
                           options=rec.get('options'), local=rec.get('local'), deviations=devs,
                           deviation_records=dev_records, final=not is_changed(dev_records),
                           information=information(k, rec, s, wd), verdict_label=label, counts_sha256=None,
                           analysed_utc=utc()))
    out = Path(wd) / ('stage%d' % k)
    jpath, tpath = out / 'result.json', out / 'result.txt'
    write_json(jpath, res)
    write_text(tpath, ''.join(result_text(k, rec, json.loads(jpath.read_text()))))
    return res


def result_text_repaired(k, rec, res, wd):
    """SPEC 15.2: stage<k>/result.txt against res (result.json).  Its head (everything before the analysis, with the
    VERDICT line and the deviation lines) is built from res and compared with the file's; the file's body is kept unless
    it is missing or cut short (a part of the body built from res).  The file is written again when the two differ.
    True when it was written."""
    tp = Path(wd) / ('stage%d' % k) / 'result.txt'
    head, body = result_text(k, rec, res)
    have = tp.read_text(encoding='utf-8', errors='replace') if tp.exists() else None
    mark = _result_head(res.get('round')) % k       # every result of this runner carries round 2 (_RESULT_HEAD)
    kept = None
    if have is not None and mark in have:
        kept = have[have.index(mark) + 2:]
        if kept != mask(body) and mask(body).startswith(kept):
            kept = None            # cut short
    text = mask(head) + (kept if kept is not None else mask(body))
    if text == have:
        return False
    write_atomic(tp, text)
    return True


def _moved_record_of_results(k, s, wd):
    """Attack round 1, A1: when the folder records no Stage k job, the record of the job whose results the stage's
    session record or stage<k>/result.json hold, if it lies among the records of a job that returned a result under
    ended, refused or wrongly recorded jobs (moved there by hand); relabel follows it like the stage's job.  None
    otherwise."""
    ids = {(s.get(_ANALYSED[k]) or {}).get('job_id') if k in _ANALYSED else None}
    try:
        ids.add(json.loads((Path(wd) / ('stage%d' % k) / 'result.json').read_text())['runner'].get('job_id'))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    ids.discard(None)
    for _j, _w, r in returned_result_records(s, k):
        if r.get('id') in ids:
            return r
    return None


_LOOK_TIME_RE = re.compile(r'at the look of ' + UTC_RE.pattern + r' UTC')


def _info_facts(info):
    """Check round 2, R4: the information lines info as relabel compares them.  The time of the look in the line of a
    job found after the end of the window is set aside: it moves with every look, while the job, its creation time and
    the end of the window are what the line reports, so a look that finds nothing new writes nothing."""
    return [_LOOK_TIME_RE.sub('at the look of <time> UTC', str(x)) for x in (info or [])]


def relabel(s, wd):
    """SPEC 14.1: for every analysed stage of the folder (a session record or stage<k>/result.json; Stage 0 first, so
    that the lines carried into Stages 1 and 2 follow), the deviations that follow the account's job list are computed again from the
    present ledger and orphan records, and the session record (with stage0/validation.json) and stage<k>/result.json and
    the head of result.txt are written again with the present label.  The verdict, D, the consequences, 'final' and
    every number stay as they are.  One line is printed per stage whose deviations changed.  SPEC 15.2: result.txt is
    written before result.json, and at every relabel it is compared with result.json and written again when it
    disagrees (result_text_repaired; a line is printed when only that was done).  Check round 2, R4: stage<k>/result.json
    and result.txt are also written again when the information list that information() gives now differs from the
    stored one (_info_facts); the label, the verdict and every number stay; a look that changes nothing writes nothing.
    Returns the stages written."""
    changed = []
    for k in STAGES:
        rec = _job(s, k) or _moved_record_of_results(k, s, wd)
        if not rec:
            continue
        written, labels = [], []
        r = s.get(_ANALYSED.get(k))
        if r:
            new = _relabelled(k, _record_deviations(r), s, wd)
            if new != _record_deviations(r):
                labels.append(r.get('label'))
                r.update(deviation_records=new, deviations=[d['text'] for d in new], label=_label(r.get('verdict'), new))
                written.append('the session record')
                if k == 0:
                    write_json(Path(wd) / 'stage0' / 'validation.json', r)
                    written.append('stage0/validation.json')
        jp = Path(wd) / ('stage%d' % k) / 'result.json'
        res = json.loads(jp.read_text()) if jp.exists() else None
        new = _relabelled(k, _record_deviations(res['runner']), s, wd) if res else None
        relabelled = bool(res) and new != _record_deviations(res['runner'])
        # check round 2, R4: the information lines listed with the result follow the present records too (a job that a
        # look found after the end of its window, a copy of the folder): when the list information() gives now differs
        # from the stored one in more than the time of the look, the files are written again with it
        info = information(k, rec, s, wd) if res else None
        informed = bool(res) and not relabelled and _info_facts(info) != _info_facts(res['runner'].get('information'))
        if relabelled:
            devs = [d['text'] for d in new]
            label = _label(res['verdict'], devs)
            labels.append(res['verdict_label'])
            res['runner'].update(deviations=devs, deviation_records=new, verdict_label=label, information=info)
            res['verdict_label'] = label
        elif informed:
            res['runner']['information'] = info
        # SPEC 15.2: result.txt first, built from result.json whenever it disagrees with it; result.json last
        repaired = bool(res) and result_text_repaired(k, rec, res, wd)
        if relabelled or informed:
            write_json(jp, res)
            written += ['stage%d/result.json' % k, 'stage%d/result.txt' % k]
            if informed:
                say('Stage %d: the information lines listed with the result (not deviations) follow the present '
                    'records and the latest look at the account\'s job list; the label, the verdict and every number are '
                    'unchanged; written again: stage%d/result.json, stage%d/result.txt.' % (k, k, k))
        elif repaired:
            written.append('stage%d/result.txt' % k)
            say('Stage %d: result.txt did not agree with result.json (it was missing, cut short or older); it was '
                'written again from result.json. Nothing else needs to be run for it.' % k)
        if relabelled or 'the session record' in written:
            now = r.get('label') if 'the session record' in written else label
            say('Stage %d: %s; the deviations that follow the account\'s job list were computed again from the present '
                'records, and the verdict and every number are unchanged; written again: %s.' % (
                    k, 'the label stays %s' % now if labels[0] == now else 'the label is now %s (it was %s)' % (
                        now, labels[0]), ', '.join(written)))
        if written:
            changed.append(k)
    if changed:
        save_session(wd, s)
    return changed


def analyze(k, wd, nboot=None, record=True, z3=True, validating=False):
    """Analyse the stored Stage k counts and write the result files (SPEC 11.1: a changed run writes
    result.changed-<UTC>.* and never result.json / result.txt).  For Stage 1 (record=True) the session record
    analysis_stage1 is kept by the rules of _store_record, until a Stage 2 job is sent or started.  Attack round 1, A9: a
    run with no change writes result.json and result.txt only when result_files_decision says so (the record changes, or
    the file is missing); otherwise it says plainly that nothing was written.  validating: called by validate, which
    stores the record of Stage 0 by the same rules.  res['runner']['written'] says whether the files were written."""
    # SPEC 12.4 and 12.1: the pinned software, and every code module its own file, before anything is computed (the
    # Z3 module too when the comparison runs: it is imported here so that it is checked)
    guard_software('An analysis or a validation')
    guard_origin('An analysis or a validation', ANALYSIS_MODULES + (('su3z3',) if z3 and k in (1, 2) else ()))
    import su3analysis as A
    s = load_session(wd)
    data, rec = stored_counts(k, wd, s)
    if k in (1, 2) and not z3 and not rec.get('local'):
        # SPEC 12.11 (runner re-attack, finding 10): the result of a device stage always holds the comparison
        refuse('REFUSED: --no-z3 is for rehearsals: the result of a device stage always holds the comparison with Z3 '
               'of Section 7 of the pre-registration. Nothing was written; run %s without --no-z3'
               % cmd('analyze-stage%d' % k, wd))
    if k in (1, 2):
        # check round 2, R3: when the export index that this stage's job or an earlier stage's job was sent from is
        # missing, or cannot be read back at the hash recorded at submission, the analysis refuses as the Stage 0
        # analysis does (stage0_candidates): a final record with an R12 deviation could not be put right once the export
        # is restored.  A record whose pubs really differ from the pinned list read back keeps its R12 deviation.
        for j in range(k + 1):
            rj = _job(s, j)
            why = export_readback_problem(rj, wd) if rj else None
            if why:
                refuse('REFUSED: a Stage %d analysis compares the pubs of %s with the export it was sent from (R12), and '
                       '%s; nothing was analysed and nothing was written. %s' % (
                           k, 'its job' if j == k else 'the Stage %d job' % j, why, _restore_text(rj)))
    extra = []
    if nboot is not None and int(nboot) != A.DEFAULT_NBOOT:
        extra.append({'kind': 'bootstrap', 'text': 'bootstrap with %d replicates, not %d' % (int(nboot), A.DEFAULT_NBOOT)})
    # the deviations first (they do not depend on the numbers): the tolerance's text depends on them
    dev_records = deviation_records(k, rec, s, wd, extra=extra)
    devs = [d['text'] for d in dev_records]
    changed = is_changed(dev_records)
    preds = A.load_predictions(k, str(predictions_dir()))
    res = analyze_with_rule(k, data, preds, analysis_params(k, rec, nboot, z3, tau_status_text(k, rec, changed), wd=wd))
    # SPEC 12.1 once more before anything is written: a module imported during the computation is checked too
    guard_origin('An analysis or a validation')
    out = Path(wd) / ('stage%d' % k)
    write, kept_note = True, None
    if changed:
        name = _changed_name(out, 'result', ('.json', '.txt'))
        jpath, tpath = out / (name + '.json'), out / (name + '.txt')
    else:
        jpath, tpath = out / 'result.json', out / 'result.txt'
        write, kept_note = result_files_decision(k, s, wd, rec, validating)
    if k == 2 and z3 and write:
        r1 = Path(wd) / 'stage1' / 'result.json'
        r1_res = json.loads(r1.read_text()) if r1.exists() else None
        if r1_res is not None and r1_res.get('verdict') == 'PASS':
            # SPEC amendment 7b: Stages 1 and 2 at g2 = 1.5 together, once both are analysed; SPEC 18: only after a
            # Stage 1 PASS, the condition under which Stage 2 could be sent until 11 December 2026
            res['z3_joint_comparison'] = A.z3_comparison_of(r1_res, 'both', other=res)
            zname = (_changed_name(wd, 'z3_joint_comparison', ('.json',)) if changed else 'z3_joint_comparison')
            write_json(Path(wd) / (zname + '.json'), res['z3_joint_comparison'])
        elif r1_res is not None:
            res['z3_joint_comparison_not_made'] = (
                'the joint comparison of Stages 1 and 2 at g2 = 1.5 was not made: Stage 1 reads %s, and it is made only '
                'after a Stage 1 PASS (SPEC 18)' % r1_res.get('verdict'))
    label = _label(res['verdict'], devs)
    info = information(k, rec, s, wd)
    res['runner'] = dict(job_id=rec.get('id'), backend=rec.get('backend'), lines=rec.get('lines'),
                         lines_chosen_by=rec.get('lines_chosen_by'), sampler=(rec.get('options') or {}).get('sampler'),
                         options=rec.get('options'), local=rec.get('local'), deviations=devs,
                         deviation_records=dev_records, final=not changed, information=info, verdict_label=label,
                         counts_sha256=rec.get('counts_sha256'), analysed_utc=utc(),
                         calibration_at_submission=rec.get('calibration_at_submission'),
                         calibration_at_submission_error=rec.get('calibration_at_submission_error'),
                         age_at_submission=rec.get('age_at_submission'))
    # R14 and R17 (Stages 1 and 2; reported, no verdict)
    res['runner'].update(reported_lines(k, s, rec, res))
    res['verdict_label'] = label
    # SPEC 15.2: result.txt is built from result.json as written (so that relabel, which builds it from that file,
    # writes the same text); a result.txt missing after an interruption here is written by relabel
    if write:
        write_json(jpath, res)
        write_text(tpath, ''.join(result_text(k, rec, json.loads(jpath.read_text()))))
    res['runner']['written'] = bool(write)        # for the caller only: never in a stored file
    note = None
    if record and k == 1 and write:
        s = load_session(wd)
        if not (_job(s, 2) or _pending(s, 2)):
            new = dict(job_id=rec.get('id'), verdict=res['verdict'], D=(res.get('rule') or {}).get('D'), label=label,
                       local=bool(rec.get('local')), at=res['runner']['analysed_utc'], deviations=devs,
                       deviation_records=dev_records, final=not changed, code_sha256=code_hashes(),
                       predictions_sha256=prediction_hashes(), result_file=jpath.name)
            stored, note = _store_record(s, 'analysis_stage1', new)
            if stored:
                save_session(wd, s)
    if write:
        say('Stage %d: %s; written %s and %s' % (k, label, jpath, tpath))
    else:
        # attack round 1, A9: a run that does not replace the record writes nothing
        say('Stage %d: this run computed %s; NOTHING WAS WRITTEN: %s. stage%d/result.json and result.txt stay as they '
            'are; their label follows the account\'s job list' % (k, label, kept_note, k))
    for d in devs:
        say('  deviation:', d)
    for d in info:
        say('  information:', d)
    if changed:
        say('  this run was made after a change of the code, the predictions, the parameter file or the '
            'pre-registration since the job was sent: result.json and result.txt are not written, and this run '
            'unlocks nothing')
    if note:
        say('  session record: %s' % note)
    if record:
        # SPEC 14.1 (validate, which calls this with record=False, does it itself once its record is stored)
        relabel(load_session(wd), wd)
    return res


_CANDIDATE_KEYS = ('label', 'rank', 'physical_qubits', 'passes', 'reasons', 'verdict_alone')


def candidate_lines_text(res):
    """R17, as validate prints it: every candidate (those that did not pass the check first, the pinned order within
    each), 'n of 6 candidates passed the check', the sentence naming the lines used, and the consequences."""
    rows = [x for x in res['candidates'] if not x['passes']] + [x for x in res['candidates'] if x['passes']]
    out = ['  candidate %s (rank %s, qubits %s): %s' % (
        x['label'], x['rank'] if x.get('rank') is not None else '--', x['physical_qubits'],
        ('passed the check' + (' (selected)' if x['label'] in res['selected_lines'] else ' (not used)')
         if res['data_set_ok'] else 'passed the check on its own numbers (cannot be used: the data set is not the '
                                    'pinned candidates)') if x['passes'] else
        'did not pass the check: ' + '; '.join(x['reasons'])) for x in rows]
    out.append('  %d of %d candidates passed the check%s.' % (
        res['n_passed'], res['n_candidates'], '' if res['data_set_ok'] else ' on their own numbers (the data set is '
                                                                             'not the pinned candidates: none can be used)'))
    out.append('  ' + A.lines_sentence(res))
    c = res['consequences']
    if res['selected_lines']:
        out.append("  consequences (round 1's, on the selected lines %s only): Stage 1 variant %s; Stage 2 looked arms "
                   '%s; gate randomisation %s' % (' and '.join(res['selected_lines']), c['stage1_variant'],
                                                 c['stage2_looked_arms'], c['gate_randomisation']))
    else:
        out.append('  consequences: none (%s)' % c.get('note', 'no line selected'))
    return out


def validate(wd, nboot=None):
    """Stage 0's verdict, the check of each candidate line, the selection and the consequences (analyze(0)), and the
    session record 'validation' by the rules of _store_record: the verdict, the label, the candidates' table
    (_CANDIDATE_KEYS of each), n_candidates, n_passed, data_set_ok, selected_lines and the consequences (CONSEQUENCES:
    round 1's three and the selection).  Returns the record that stands in the session after this run."""
    # SPEC 12.4 and 12.1 (analyze checks both again before it computes)
    guard_software('An analysis or a validation')
    guard_origin('An analysis or a validation', ANALYSIS_MODULES)
    say(ROUND1_LINE)                       # R16: the first line of what validate prints
    s = load_session(wd)
    if _job(s, 1) or _pending(s, 1):
        # SPEC 14.1: the record that opened Stage 1 is not analysed again; only its label follows the job list (round
        # 1's rule: the validation, and with it the selection, is frozen once a Stage 1 job or marker exists)
        relabel(s, wd)
        say('validate: a Stage 1 job was sent (or started) on this validation, so Stage 0 is not analysed again and its '
            'verdict and selection stand; only the labels follow the account\'s job list (a change is listed above). '
            'Nothing else needs to be run for it.')
        return s.get('validation')
    res = analyze(0, wd, nboot=nboot, record=False, validating=True)
    s = load_session(wd)
    rec = _job(s, 0)
    run = res['runner']
    cons = {k: res['consequences'][k] for k in CONSEQUENCES}
    new = dict(verdict=res['verdict'], label=res['verdict_label'], consequences=cons,
               selected_lines=list(res['selected_lines']), n_candidates=res['n_candidates'], n_passed=res['n_passed'],
               data_set_ok=res['data_set_ok'],
               candidates=[{key: x.get(key) for key in _CANDIDATE_KEYS} for x in res['candidates']],
               job_id=rec.get('id'), backend=rec.get('backend'), lines=rec.get('lines'), local=bool(rec.get('local')),
               deviations=run['deviations'], deviation_records=run['deviation_records'], final=run['final'],
               code_sha256=code_hashes(), predictions_sha256=prediction_hashes(), at=run['analysed_utc'])
    stored, note = _store_record(s, 'validation', new)
    if stored:
        save_session(wd, s)
        write_json(Path(wd) / 'stage0' / 'validation.json', s['validation'])
    v = s['validation']
    if stored:
        say('validate: Stage 0 %s' % res['verdict_label'])
        for ln in candidate_lines_text(res):
            say(ln)
        if note:
            say('  session record: %s' % note)
    else:
        # check of RUN-2a, finding F3: this run's numbers are not the record; the record that stands is named with its
        # selection, so that the screen never presents lines that will not be used as the lines of Stages 1 and 2
        say('validate: this run computed Stage 0 %s; it is NOT recorded%s' % (
            res['verdict_label'], '' if res['runner'].get('written') else ', and nothing was written'))
        say('  session record: %s' % note)
        say('  what this run computed (not recorded; it opens and selects nothing):')
        for ln in candidate_lines_text(res):
            say('  ' + ln)
        say('validate: the record that stands: Stage 0 %s; lines of Stages 1 and 2 in that record: %s' % (
            v.get('label'), _and(v.get('selected_lines') or [])))
    if v.get('verdict') != 'PASS':
        say('Stage 0 did not pass: round 2 ends here; Stages 1 and 2 are not sent (R7). %s' % next_step(
            s, '%s (the look at the account\'s job list), then the folder\'s records are committed; show this to Claude'
            % cmd('look-again', wd)))
    elif not v.get('final'):
        say('the validation that stands was made after a change: it is not final, and Stages 1 and 2 stay locked')
    else:
        # attack round 1, A13: in a rehearsal folder no device command is printed as the next step
        say('Stages 1 and 2 run on lines %s and on no other line. %s' % (
            ' and '.join(v.get('selected_lines') or []), next_step(s, cmd('submit-stage1', wd))))
    relabel(load_session(wd), wd)          # SPEC 14.1
    return load_session(wd).get('validation')


# ================================================================================================
# commands
# ================================================================================================
def _wd_device(a):
    wd = Path(a.workdir).resolve() if a.workdir else hw_root().resolve()
    if not under(wd, hw_root()):
        refuse('REFUSED: this command works in hardware_run/ or a folder below it, not %s' % wd)
    return wd


def _wd_any(a):
    return Path(a.workdir).resolve() if a.workdir else hw_root().resolve()


def _hidden(prompt):
    import getpass
    return getpass.getpass(prompt)


def cmd_save_account(a, pin_only=False):
    wd = _wd_device(a)
    if env_problems():
        refuse('REFUSED: ' + env_problems()[0])
    if sys.stdin is None or not sys.stdin.isatty():
        refuse('REFUSED: the key and the CRN are typed at a terminal; piped or redirected input is not accepted')
    s = load_session(wd)
    if folder_used(s):
        # SPEC 13.10: any record of a submission ties the folder to its instance
        refuse('REFUSED: this folder holds %s, so its pinned instance cannot change here; another instance means a new '
               'folder under hardware_run/' % ', '.join(folder_used(s)))
    ig = session_ignored_problem(wd)
    if ig:
        refuse('REFUSED: ' + ig)
    if not pin_only:
        # first-contact review, finding 13: save_account(overwrite=True, set_as_default=True) replaces the entry of the
        # channel's default name, which an earlier round may have used; the prompt says so
        token = _hidden('IBM Cloud API key (hidden; it is saved in %s as the default account entry of the channel %s, '
                        'and an existing default entry of that name is REPLACED): '
                        % (Path.home() / '.qiskit' / 'qiskit-ibm.json', CHANNEL)).strip()
        if not token:
            refuse('not saved: no key typed')
        add_secret(token, parts=False)          # masked from here on, should any message ever quote it
    crn = _hidden('CRN of the Open-plan instance (hidden): ').strip()
    if not crn.startswith('crn:') or any(c.isspace() for c in crn):
        refuse('not saved: the CRN must start with crn: and hold no spaces')
    add_secret(crn)
    if not pin_only:
        from qiskit_ibm_runtime import QiskitRuntimeService
        old_umask = os.umask(0o077)             # the account file and its folder are created private, not chmod-ed later
        try:
            QiskitRuntimeService.save_account(channel=CHANNEL, token=token, set_as_default=True, overwrite=True)
        finally:
            os.umask(old_umask)
        del token
        acct = Path.home() / '.qiskit' / 'qiskit-ibm.json'
        if acct.exists():
            os.chmod(acct, 0o600)
    s = load_session(wd)
    s['instance'] = crn
    save_session(wd, s)
    say(('key saved in the service\'s account file; ' if not pin_only else '') + 'instance pinned in %s (not shown)'
        % (Path(wd) / SESSION))


def calibration_block(backend, lines):
    """SPEC 11.8: the day's calibration of the eighteen qubits of the six candidate lines and their couplers
    (su3devicecheck.snapshot_from_backend; round 2, R3), and the repeat agreement those numbers predict for each of the
    twelve model qubits,
    printed and marked when below su3devicecheck.AGREEMENT_FLAG (0.97).  A failure never stops 'lines': it is printed
    with its reason and recorded.  Returns the fields for lines.json: calibration (the snapshot or None),
    calibration_error, predicted_agreement.  (calibration_fields works them out, say_calibration prints them.)"""
    cal = calibration_fields(backend, lines)
    say_calibration(cal)
    return cal


def calibration_fields(backend, lines):
    """Check round 2, R9: the fields of calibration_block worked out with nothing printed (lines --backend records the
    look before it prints anything of the day's calibration).  A failure is recorded in calibration_error."""
    try:
        import su3devicecheck as DC
        snap = DC.snapshot_from_backend(backend, {lab: lines[lab] for lab in CANDIDATES})
        ag = DC.predicted_agreement(snap)
    except Exception as e:         # noqa: BLE001 -- reported only (no rule uses it): 'lines' goes on without it
        err = mask('%s: %s' % (type(e).__name__, e))[:300]
        return dict(calibration=None, calibration_error=err, predicted_agreement=None)
    return dict(calibration=snap, calibration_error=None, predicted_agreement=ag)


def say_calibration(cal):
    """What calibration_block prints, from the fields calibration_fields returned."""
    snap, ag = cal['calibration'], cal['predicted_agreement']
    if snap is None:
        say('calibration snapshot: could not be taken (%s); lines.json holds no calibration, and predict-passrate '
            'cannot run on it' % cal['calibration_error'])
        return
    say('calibration snapshot of the eighteen qubits of the six candidate lines (%s): stored in lines.json under '
        '"calibration"%s' % (
        snap.get('calibration_time') or 'calibration time not given',
        '; not given by the backend: %d number(s), left out (see "missing"); predict-passrate refuses while a number '
        'its simulation reads is among them' % len(snap['missing'])
        if snap.get('missing') else ''))
    say('predicted repeat agreement of a look for the twelve model qubits, ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2 from '
        'P(1|0) = e0 and P(0|1) = e1; marked * below %.2f (reported only; the Stage 0 threshold stays 0.95):'
        % ag['flag_below'])
    for r in ag['rows']:
        say('  layout %s %s (qubit %3d): P(1|0) %s  P(0|1) %s  agreement %s%s' % (
            r['layout'], r['model_qubit'], r['physical_qubit'], '--' if r['e0'] is None else '%.4f' % r['e0'],
            '--' if r['e1'] is None else '%.4f' % r['e1'], '--' if r['agreement'] is None else '%.4f' % r['agreement'],
            '  *' if r['flag'] else ('  (not given by the backend)' if r['flag'] is None else '')))


def cmd_lines(a):
    hand = [parse_line(x) for x in (a.line or [])]
    if a.fake:
        if a.backend:
            refuse('REFUSED: --fake and --backend exclude each other')
        out = None
        if a.workdir:
            out = Path(a.workdir).resolve()
            if under(out, hw_root()):
                refuse('REFUSED: lines --fake may not write under hardware_run/ (the device evidence folder)')
        be = fake_backend(a.fake)
        lines, chosen, summary = choose_lines(be, hand or None)
        print_ranking(summary, lines, chosen)
        cal = calibration_block(be, lines)
        if out is not None:
            write_json(out / 'lines.json', dict(summary, lines=lines, chosen_by=chosen, at=utc(), local=True,
                                                note='lines --fake: a stored snapshot, not a device calibration', **cal))
            say('wrote %s' % (out / 'lines.json'))
        return
    if not a.backend:
        refuse('REFUSED: lines needs --fake SNAPSHOT (offline) or --backend NAME (real calibration)')
    wd = _wd_device(a)
    s = load_session(wd)
    if folder_used(s):
        refuse('REFUSED: this folder holds %s, so its lines and backend cannot change; other lines mean a new folder '
               'under hardware_run/' % ', '.join(folder_used(s)))
    pinned = require_pinned(s)
    svc = get_service(pinned)
    be = svc.backend(a.backend)
    instance_checks(svc, be, pinned)
    # SPEC 11.5 (first-contact review, finding 1): the plan check here too, so that a plan the runner cannot accept
    # shows before anything is adopted; and the time the service says is left
    plan = plan_checks(svc, pinned)
    usage = usage_info(svc)
    say('plan %s (pricing %s); instance: the pinned one (not shown)' % (plan.get('plan'), plan.get('pricing_type')))
    say('time left: %s' % usage_text(usage))
    export_dir = repo() / 'isa' / be.name
    pinned_export = any(export_dir.glob('index_stage*.json'))
    usage_rec = {k: usage[k] for k in ('read', 'remaining_s', 'limit_s', 'consumed_s', 'error')}
    # check round 2, R9: nothing of the ranking and nothing of the day's calibration reaches the screen before the
    # record of the look is written and listed in the session file.  The lines (the ranking, or the pinned export's) and
    # the calibration snapshot are worked out first, with nothing printed; the look is recorded; then they are printed.
    notes = []
    try:
        if pinned_export:
            lines, chosen, summary = lines_from_export(be, export_dir, hand, notes=notes)
        else:
            lines, chosen, summary = choose_lines(be, hand or None)
    except SystemExit as e:
        # judgement B2: a ranking that refused was still a look at the day's calibration (recorded before the refusal,
        # which names what the ranking found, is printed)
        record_look(wd, 'lines', dict(backend=be.name, refused=mask(str(e.code)), hand_lines=hand or None,
                                      pinned_export=pinned_export, plan=plan, usage=usage_rec))
        raise
    cal = calibration_fields(be, lines)
    at = utc()
    # judgement B2: the look is recorded first, in a new file under hardware_run/looks/, never overwritten
    record_look(wd, 'lines', dict(summary, lines=lines, chosen_by=chosen, at=at, plan=plan, usage=usage_rec,
                                  hand_lines=hand or None, pinned_export=pinned_export, **cal))
    for text in notes:
        say(text)
    if not pinned_export:
        print_ranking(summary, lines, chosen)
    say_calibration(cal)
    s = load_session(wd)
    s.update(backend=be.name, lines=lines, lines_chosen_by=chosen, lines_at=at, local=False,
             plan_at_lines=dict(plan, at=at), usage_at_lines=dict(usage_rec, at=at))
    save_session(wd, s)
    lf = Path(wd) / 'lines.json'
    if lf.exists() and read_prereg()['status'] == 'ADOPTED':
        # SPEC 13.9: the pre-registration quotes figures computed from lines.json as committed; it stays as it is
        lf = Path(wd) / ('lines-%s.json' % time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
        say('the pre-registration is adopted and lines.json exists, so lines.json is kept as it is; this ranking and '
            'the day\'s calibration are written to %s' % lf.name)
    write_json(lf, dict(summary, lines=lines, chosen_by=chosen, at=at, plan=plan, usage=usage_rec, **cal))
    if lf.name != 'lines.json':
        # SPEC 14.6: predict-passrate reads this day's calibration only when it is named
        say('lines saved in the session file. Next, for the predicted pass rate of this calibration: %s; the gate before '
            'a submission: %s' % (cmd('predict-passrate --lines ' + shlex.quote(rel_path(lf))), cmd('check-prereg', wd)))
    elif pinned_export:
        # instructions dry run, findings 10 and 17: with the export in place, what comes next is the day's figure and
        # the gate, not another export
        say('lines saved in the session file. Next: README_RUN.md step 6 for this calibration (%s), and, once the '
            'pre-registration is adopted and committed, %s' % (
                cmd('predict-passrate', wd), cmd('check-prereg', wd)))
    else:
        say('lines saved in the session file. Next: README_RUN.md step 6 (%s, the independent check of the export, '
            '%s), then step 7 (%s)' % (cmd('export-isa --backend %s' % be.name, wd),
                                       cmd('predict-passrate', wd),
                                       cmd('params --isa isa/%s' % be.name)))


def lines_from_export(backend, export_dir, hand=None, notes=None):
    """SPEC 12.7 (instructions dry run, finding 10; prereg-wellposed review, finding 13): once isa/<backend>/ holds an
    export, 'lines --backend' does not rank.  The folder records the export's lines, chosen by 'pinned export', and
    the day's calibration is still taken by the caller.  A hand choice other than the export's lines is refused (one
    equal to them is recorded as the pinned export, not as a deviation).  Returns (lines, chosen_by, summary).  notes
    (check round 2, R9): a list that takes the sentence this function would print, for a caller that prints it once the
    look is recorded."""
    import su3isa as I
    _b, rec = export_record(export_dir)
    if _b != backend.name:
        refuse('REFUSED: the export in %s is for %s, not %s; nothing was recorded' % (rec['folder'], _b, backend.name))
    lines = export_lines(dict(export=rec, backend=_b))
    how = export_chosen(dict(export=rec))
    if lines is None or how is None:
        # export_record refuses an export whose indices do not hold six pairwise disjoint candidate lines (SPEC 13.12,
        # round 2); what is left here is stages that disagree
        refuse('REFUSED: the export in %s names different lines, or different ways of choosing them, for different '
               'stages, so no folder can be sent on it; nothing was recorded. Show this to Claude' % rec['folder'])
    if hand and [[int(q) for q in ln] for ln in hand] != [lines[lab] for lab in CANDIDATES]:
        refuse('REFUSED: the lines are fixed by the pinned export in %s (%s), and --line names others; nothing '
               'was recorded. To rank afresh before adoption, move that export folder away first' % (
                   rec['folder'], _lines_text(lines)))
    for lab in CANDIDATES:
        try:
            I.check_line(backend, lines[lab])
        except Exception as e:     # noqa: BLE001 -- the backend no longer has such a line
            refuse('REFUSED: line %s %s of the pinned export is not a coupled line on %s today (%s); nothing was '
                   'recorded. Show this to Claude' % (lab, lines[lab], backend.name, mask(str(e))[:200]))
    # SPEC 13.3: the export's own record of how its lines were chosen is kept
    chosen = 'pinned export (%s), chosen by %s' % (rec['folder'], how)
    text = ('the lines are fixed by the pinned export in %s, so this command did not rank: %s are recorded for '
            'this folder (chosen by the pinned export; its index records how its lines were chosen: %s), with the '
            'calibration of today; to rank afresh before adoption, move that export folder away first.' % (
                rec['folder'], _lines_text(lines), CHOSEN_BLOCK[how]))
    if notes is None:
        say(text)
    else:
        notes.append(text)
    summary = dict(backend=backend.name, rule='the lines are fixed by the pinned export (SPEC 12.7); no ranking',
                   export_folder=rec['folder'],
                   export_index_sha256={st: v['index_sha256'] for st, v in rec['stages'].items()})
    return lines, chosen, summary


def cmd_export(a):
    if a.fake:
        if a.backend:
            refuse('REFUSED: --fake and --backend exclude each other')
        be = fake_backend(a.fake)
        lines, chosen, summary = choose_lines(be, [parse_line(x) for x in (a.line or [])] or None)
        lines_at = None            # a stored snapshot's export is reproduced byte for byte (verify.sh step 5)
        out = Path(a.out).resolve() if a.out else repo() / 'isa' / be.name
        if under(out, hw_root()):
            refuse('REFUSED: an offline export may not write under hardware_run/')
    else:
        if not a.backend:
            refuse('REFUSED: export-isa needs --fake SNAPSHOT or --backend NAME')
        wd = _wd_device(a)
        s = load_session(wd)
        sent = stage0_sent_folders()
        if sent:
            # attack round 1, A8, as narrowed by check round 2, R2 (the rule is R15's): once a Stage 0 job has been sent, or
            # may have been sent, the pinned lines and their export never change; a submission that created no job does
            # not stop a new export
            refuse('REFUSED: %s, so the export of the pinned lines cannot be made again: once a Stage 0 job has been sent, '
                   'or may have been sent, the pinned lines and their export never change (R15); a submission that created '
                   'no job (one the service refused, one that was not sent, a marker cleared with resolve-pending --none) '
                   'does not stop a new export. If isa/%s was moved or changed, restore it with git: git checkout -- '
                   'isa/%s. Nothing was exported' % ('; '.join(sent), a.backend, a.backend))
        if s.get('backend') != a.backend or not s.get('lines'):
            refuse('REFUSED: this folder records backend %s; run %s first' % (
                s.get('backend'), cmd('lines --backend %s' % a.backend, wd)))
        pinned = require_pinned(s)
        svc = get_service(pinned)
        be = svc.backend(a.backend)
        instance_checks(svc, be, pinned)
        lines, chosen, lines_at = s['lines'], s.get('lines_chosen_by'), s.get('lines_at')
        out = repo() / 'isa' / be.name
        if any(out.glob('index_stage*.json')):
            refuse('REFUSED: %s already holds an export; a pinned export is never rewritten (move it away first '
                   'if it was never pinned)' % out)
    t0 = time.time()
    hashes = export_all(be, lines, out, index_chosen(chosen), lines_at=lines_at)
    n = verify_export(out, be.name)
    say('exported %s: lines %s (%s); %d files loaded back and checked; %.0f s' % (
        be.name, _lines_text(lines), chosen, n, time.time() - t0))
    for st, h in hashes.items():
        say('  index_stage%d.json sha256 %s' % (st, h))
    if not a.fake:
        # judgement B2: every export of a real backend is recorded with its time and index hashes
        record_look(wd, 'export', dict(backend=be.name, lines=lines, chosen_by=chosen, lines_at=lines_at,
                                       export_folder=rel_path(out), at=utc(),
                                       index_sha256={str(st): h for st, h in hashes.items()}))


def cmd_params(a):
    isa = Path(a.isa).resolve() if a.isa else None
    doc = build_params_doc(isa)
    out = Path(a.out).resolve() if a.out else params_path()
    if under(out, hw_root()):
        refuse('REFUSED: the parameter file is not written under hardware_run/')
    sha, bp = write_params_files(doc, out)
    say('wrote %s (backend %s) and, beside it, %s (the parameter block)' % (out, doc['backend'], bp.name))
    say('Section 11 of the pre-registration holds the block below word for word, and holds the last line below alone '
        'on a line of its own, exactly as printed:')
    # SPEC 12.9 (instructions dry run, finding 3): last the block, then, alone on the very last line and without
    # quotation marks, the line the pre-registration quotes
    for ln in parameter_block_lines(doc):
        say(ln)
    say('%s sha256: %s' % (PARAMS_NAME, sha))


def cmd_check_prereg(a):
    wd = _wd_any(a)
    s = load_session(wd) if (wd / SESSION).exists() else {}
    # SPEC 12.7: the folder's lines (when it records any) against the pinned export's
    rec, problems, doc = prereg_problems(s.get('backend') or (a.backend if a.backend else None), wd, s.get('lines'))
    problems = interpreter_problems() + env_problems() + list(problems)     # SPEC 11.5 and 14.6: as submissions refuse
    say('check-prereg: %s status %s%s; parameters %s; backend %s; folder %s' % (
        rec['path'], rec['status'], (' %s by %s' % (rec['adopted_date'], rec['adopted_by'])) if rec['adopted_date'] else '',
        (rec['parameters_sha256'] or 'missing')[:12], rec['parameters_backend'], wd))
    if not stage2_requires_pass():
        # SPEC 18 (11 December 2026): the setting is off; the rule that then applies
        say('note: stage_locks.stage2_requires_stage1_pass is off: Stage 2 is sent after a final Stage 1 analysis that '
            'reads PASS or FAIL, whichever it is (SPEC 18)')
    say_looks()
    if rec['status'] == 'DRAFT':
        # check round 2, R10: while the text is a draft the gate does not look at the table; a line says when the table
        # was computed from another lines.json than the one in place (a warning, not one of the problems)
        bad = table_mismatch()
        if bad:
            say('WARNING (not one of the problems below): hardware_run/passrate_pairs.json, the table that Section 11 '
                'will quote, was computed from a hardware_run/lines.json with sha256 %s, and hardware_run/lines.json is '
                '%s: the table does not belong to the calibration in place. Before the text is adopted, run %s again and '
                'put the new table into Section 11' % (bad[0], bad[1], cmd('predict-passrate')))
    for p in problems:
        say('  - %s' % p)
    if problems:
        refuse('NOT READY: %d problem(s) above would stop a device submission. Nothing was sent' % len(problems))
    say('READY: a device submission would pass the pre-registration gate; the instance, plan and typed yes come next')


def cmd_list(a):
    import su3circuits as C
    import su3isa as I
    k = a.stage
    variant = a.variant or 'look'
    specs = C.build_stage(k, variant)
    shots = MF.PARAMS['shots']['per_layout']['stage%d' % k]
    # round 2 (R5, R11): Stage 0 on the six candidate lines, Stages 1 and 2 on the two selected lines
    n_lines = N_CANDIDATES if k == 0 else 2
    say('Stage %d (%s): %d circuits, %d per layout, %s: %d pubs' % (
        k, variant, len(specs), shots, 'the %d candidate lines' % n_lines if k == 0 else 'the two selected lines',
        n_lines * len(specs)))
    for sp in specs:
        say('  %-24s arm %-9s scored %-5s registers %-22s two-qubit %s' % (
            sp.id, sp.arm, sp.scored, json.dumps(sp.registers), I.pinned_cost(sp)[0]))
    e, e2 = estimate_seconds(n_lines * len(specs) * shots)
    say('estimate for the job: %.1f s (x%.1f: %.1f s)' % (e, MARGIN, e2))


def cmd_predict(a):
    import su3predict as P
    with tempfile.TemporaryDirectory(prefix='su3-predict-') as tmp:
        t0 = time.time()
        P.write_all(tmp)
        bad = []
        for f in sorted(Path(tmp).glob('*.json')):
            stored = predictions_dir() / f.name
            if not stored.exists():
                bad.append('%s: not stored' % f.name)
                continue
            new, old = json.loads(f.read_text()), json.loads(stored.read_text())
            if new != old:
                diff = sorted(k for k in set(new) | set(old) if new.get(k) != old.get(k))
                bad.append('%s differs (keys %s)' % (f.name, ', '.join(diff)))
            else:
                say('%s: identical to the stored file' % f.name)
        say('regenerated in %.0f s' % (time.time() - t0))
    if bad:
        for b in bad:
            say('  DIFFERS:', b)
        refuse('predictions differ from the stored ones')
    say('predict: every prediction file is reproduced exactly')


def cmd_status(a):
    wd = _wd_any(a)
    s = load_session(wd) if (wd / SESSION).exists() else {}
    say(ROUND1_LINE)                       # R16: the first line of what status prints
    say('folder %s%s (round %d)' % (wd, ' (rehearsal)' if s.get('local') else '', ROUND))
    say('  instance pinned: %s' % ('yes (not shown)' if s.get('instance') else 'no'))
    say('  backend %s, lines %s (%s)' % (s.get('backend'), _lines_text(s.get('lines')), s.get('lines_chosen_by')))
    if under(wd, hw_root()):
        say_looks()                        # judgement B2: the record of the looks, for Section 11
    names = dict(FREED_KEYS)               # the plain name of each list, as the deviation gives it
    for k in STAGES:
        j, p = _job(s, k), _pending(s, k)
        # check round 2, R5 (a): a record of the stage that holds a result, in whichever list, is not shown as "nothing
        # sent" or "ended without results": it is named as the deviation names it (returned_result_deviation_text)
        held = returned_result_records(s, k)
        st = ('job %s sent %s on lines %s, %s' % (
            j.get('id'), j.get('sent_utc'), ', '.join(pub_labels(j)) or 'not recorded',
            'counts fetched' if j.get('counts_sha256') else
            ('fetch refused the result: NO VERDICT for all candidates, round 2 ends (R10)'
             if k == 0 and j.get('counts_refused') else
             # attack round 1, A3: a refused result at Stage 1 or 2 is a NO VERDICT too, and no second fetch is suggested
             ('fetch refused the result: NO VERDICT; Stage %d is not sent again in this folder%s' % (
                 k, ', and Stage 2 is not sent (a Stage 1 NO VERDICT opens nothing)' if k == 1 else ''))
             if j.get('counts_refused') else
             ('ended: ' + str(j.get('status'))) if j.get('error') else 'not fetched'))) if j else \
            ('PENDING since %s (never recorded as sent)' % p.get('started_utc')) if p else \
            ('no Stage %d job is recorded here, but a record of this folder holds a result of a Stage %d job (named '
             'below), so Stage %d is not sent again in this folder' % (k, k, k)) if held else 'nothing sent'
        say('  Stage %d: %s' % (k, st))
        if j and j.get('usage') is not None:
            say('    usage reported: %s%s' % (j.get('usage'), ' (read again %s)' % j['usage_read_utc']
                                             if j.get('usage_read_utc') else ''))
        if j and j.get('raw_result_sha256'):
            say('    raw result: %s (sha256 %s...)%s' % (j.get('raw_result_file'), j['raw_result_sha256'][:12],
                                                     '; %d earlier raw file(s) kept' % len(j['raw_results_before'])
                                                     if j.get('raw_results_before') else ''))
        for r in s.get('refused_stage%d' % k) or []:
            if _holds_result(r):
                say('    ' + returned_result_deviation_text(k, names['refused_stage%d'], r))
                continue
            say('    refused (%s, %s): %s' % (r.get('kind'), r.get('classified'), r.get('error', '')[:120]))
        for r in _ended(s, k):
            if _holds_result(r):
                say('    ' + returned_result_deviation_text(k, names['ended_stage%d'], r))
                continue
            say('    ended without results: job %s (%s), sampler %s, sent %s, ended %s' % (
                r.get('id'), r.get('status'), (r.get('options') or {}).get('kind'), r.get('sent_utc'), r.get('ended_utc')))
        for r in s.get('cleared_pending_stage%d' % k) or []:
            if _holds_result(r):
                say('    ' + returned_result_deviation_text(k, names['cleared_pending_stage%d'], r))
                continue
            say('    pending submission of %s cleared at %s (resolve-pending --none)' % (
                r.get('started_utc'), r.get('cleared_utc')))
        for r in s.get('not_sent_stage%d' % k) or []:
            if _holds_result(r):
                say('    ' + returned_result_deviation_text(k, names['not_sent_stage%d'], r))
                continue
            say('    not sent (%s sampler, %s): %s' % (r.get('kind'), r.get('at'), str(r.get('error', ''))[:120]))
        for r in s.get('wrongly_recorded_stage%d' % k) or []:
            say('    recorded by hand and found not to be this submission\'s job: job %s (moved %s)' % (
                r.get('id'), r.get('moved_utc')))
            if _holds_result(r):
                say('      ' + returned_result_deviation_text(k, names['wrongly_recorded_stage%d'], r))
    for c in s.get('clock_checks') or []:
        if c.get('differs'):
            say('  clock: the service\'s creation time of the Stage %s job and this computer\'s time of sending differ by '
                '%s (a deviation of every result of this folder)' % (c.get('stage'), _span(c.get('seconds') or 0)))
    fin = {True: 'final', False: 'NOT final: made after a change, unlocks nothing'}
    if s.get('validation'):
        v = s['validation']
        say('  validation: %s (%s); consequences %s' % (v.get('label'), fin.get(v.get('final') is True),
                                                      v.get('consequences')))
        rows = [x for x in v.get('candidates') or [] if isinstance(x, dict)]
        if rows:
            say('    %s of %s candidates passed the check; selected lines: %s%s' % (
                v.get('n_passed'), v.get('n_candidates'), ' and '.join(v.get('selected_lines') or []) or 'none',
                '; did not pass: %s' % ', '.join('%s (%s)' % (x.get('label'), '; '.join(x.get('reasons') or []))
                                                 for x in rows if not x.get('passes'))
                if any(not x.get('passes') for x in rows) else ''))
        if v.get('verdict') != 'PASS' and not (_job(s, 1) or _pending(s, 1)):
            say('    Stage 0 did not pass: round 2 ends here; Stages 1 and 2 are not sent. %s' % next_step(
                s, '%s, then the folder\'s records are committed' % cmd('look-again', wd)))
    if s.get('analysis_stage1'):
        a1 = s['analysis_stage1']
        say('  Stage 1 analysis: %s (%s)' % (a1.get('label'), fin.get(a1.get('final') is True)))
    for k in STAGES:
        # attack round 1, A14: Stage 2's verdict and label as Stage 1's (Stage 2 has no session record: its result.json
        # for the folder's Stage 2 job); A3: a result that fetch refused, from its result.json, where no session record
        # of the stage stands
        j = _job(s, k)
        if not j or (k == 0 and s.get('validation')) or (k == 1 and s.get('analysis_stage1')):
            continue
        try:
            r = json.loads((Path(wd) / ('stage%d' % k) / 'result.json').read_text())
        except (OSError, ValueError):
            continue
        run = r.get('runner') if isinstance(r, dict) else None
        if not isinstance(run, dict) or run.get('job_id') != j.get('id'):
            continue
        # check round 2, R5 (e): a Stage 0 analysis shown here has no validation in the session (analyze-stage0 records
        # none), and the line says so: it opens nothing until validate has run
        say('  Stage %d analysis: %s (%s)%s' % (k, r.get('verdict_label'), fin.get(run.get('final') is True),
                                                '; fetch refused the result' if r.get('fetch_refused') else
                                                ('; not validated' + ('' if s.get('local') else ': run %s' % cmd(
                                                    'validate', wd))) if k == 0 else ''))


def passrate_pairs_files(lf):
    """R19: the files predict-passrate writes beside the calibration file lf it read: passrate_pairs.txt and .json beside
    lines.json; passrate_pairs-<UTC>.txt and .json beside lines-<UTC>.json (any other name X.json: passrate_pairs-X).
    Information only: no rule of the pre-registration uses these figures; the gate reads the lines_file_sha256 of the
    table file of hardware_run/ alone, to check that the table belongs to the lines.json in place (table_mismatch)."""
    lf = Path(lf)
    stem = lf.stem
    tail = stem[len('lines'):] if stem.startswith('lines') else '-' + stem
    return lf.parent / ('passrate_pairs%s.txt' % tail), lf.parent / ('passrate_pairs%s.json' % tail)


def pairs_note(lf, printed=False):
    """Check round 2, R11: what the note in a table file of predict-passrate (and, with printed, the line printed
    with the two files) says after 'information only', for the table computed from the calibration file lf.  The gate
    reads one thing of one such file: the lines_file_sha256 of the table beside hardware_run/lines.json
    (table_mismatch)."""
    try:
        gate_reads = Path(lf).resolve() == (hw_root() / 'lines.json').resolve()
    except OSError:
        gate_reads = False
    return 'no rule of the pre-registration uses these figures; ' + (
        'the gate reads %s lines_file_sha256 alone, to check that the table belongs to the lines.json in place'
        % ('the .json file\'s' if printed else 'this file\'s') if gate_reads else
        'no command reads %s (the gate reads only the lines_file_sha256 of the table beside hardware_run/lines.json)'
        % ('them' if printed else 'this file'))


def cmd_predict_passrate(a):
    """SPEC 11.8 and DESIGN_FINAL R19: offline; from <workdir>/lines.json (its "calibration") and the export of its
    backend, how often a device with exactly those calibration numbers passes Stage 1 (looked and recorded form) and
    Stage 2, for every pair of the six candidate lines (15 pairs), in one table (su3devicecheck.predict_passrate_pairs,
    the rehearsal's error model, both readout models).  The table is printed and written beside the calibration file
    (passrate_pairs*.txt and .json).  Information only: no rule of the pre-registration uses these figures; the gate
    reads the lines_file_sha256 of the table file of hardware_run/ alone, to check that the table belongs to the
    lines.json in place (check round 2, R11; pairs_note is the note written into the file and printed)."""
    import su3devicecheck as DC
    import su3analysis as A
    wd = _wd_any(a)
    # SPEC 14.6: --lines reads a dated calibration file (lines --backend writes one once the pre-registration is adopted)
    lf = (repo() / a.lines).resolve() if a.lines else wd / 'lines.json'
    if not lf.exists():
        refuse('REFUSED: %s does not exist: run %s (or %s) first' % (
            lf, cmd('lines --backend NAME'), cmd('lines --fake SNAPSHOT --workdir DIR')))
    try:
        snap = DC.load_snapshot(str(lf))
    except (ValueError, OSError) as e:
        refuse('REFUSED: %s holds no calibration snapshot (%s); run %s again' % (lf, e, cmd('lines --backend NAME')))
    isa = Path(a.isa).resolve() if a.isa else repo() / 'isa' / snap['backend']
    if not (isa / 'index_stage1.json').exists():
        refuse('REFUSED: no export of %s in %s (give --isa isa/<backend>)' % (snap['backend'], isa))
    if a.trials < 100:
        refuse('REFUSED: --trials must be at least 100')
    out_txt, out_json = passrate_pairs_files(lf)
    if (out_txt.exists() or out_json.exists()) and read_prereg()['status'] == 'ADOPTED':
        # Section 11 quotes the table as it was at adoption: it is never written again under an adopted text (check round
        # 2, R10: the way back, when the gate says that the table no longer belongs to hardware_run/lines.json, in the
        # gate's own words)
        refuse('REFUSED: %s already exists and the pre-registration is adopted (its Section 11 quotes that table); '
               'nothing was simulated. If the gate says that this table no longer belongs to hardware_run/lines.json, the '
               'way back is: %s. For the day\'s calibration alone, run %s and give the dated file it writes with '
               '--lines' % (rel_path(out_txt), table_way_back(), cmd('lines --backend NAME', wd)))
    t0 = time.time()
    try:
        r = DC.predict_passrate_pairs(snap, str(isa), trials=int(a.trials),
                                      log=lambda m: print(mask(m), file=sys.stderr, flush=True))
    except ValueError as e:
        refuse('REFUSED: %s' % e)
    idx = {}
    for k in (1, 2):
        p = isa / ('index_stage%d.json' % k)
        idx[str(k)] = sha256_file(p) if p.is_file() else None
    head = ['computed from %s (sha256 %s) and the export %s (index sha256: Stage 1 %s, Stage 2 %s); %.0f s' % (
        rel_path(lf), sha256_file(lf), rel_path(isa), idx['1'], idx['2'], r['seconds'])]
    text = '\n'.join(head) + '\n' + DC.format_pairs_report(r)
    write_text(out_txt, text)
    write_json(out_json, A._clean(dict(r, lines_file=rel_path(lf), lines_file_sha256=sha256_file(lf),
                                       export_folder=rel_path(isa), export_index_sha256=idx,
                                       note='information only (DESIGN_FINAL R19): ' + pairs_note(lf))))
    sys.stdout.write(mask(text))
    say('predict-passrate: %s, export %s, %d trials, %.0f s; wrote %s and %s (information only: %s)' % (
        lf, isa, int(a.trials), time.time() - t0, out_txt, out_json, pairs_note(lf, printed=True)))
    return r


def cmd_rehearse(a):
    """The whole path on a stored snapshot, in qiskit-ibm-runtime's local mode."""
    if not a.fake:
        refuse('REFUSED: rehearse needs --fake SNAPSHOT')
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    wd = Path(a.workdir).resolve() if a.workdir else (repo() / 'rehearsal' / ('runner-%s-%s' % (a.fake, stamp))).resolve()
    if under(wd, hw_root()):
        refuse('REFUSED: a rehearsal may not write into hardware_run/ (the device evidence folder)')
    wd.mkdir(parents=True, exist_ok=True)
    t_all = time.time()
    be = fake_backend(a.fake)
    # R18 (i): the faults are read here and put into the simulation only after the ranking and the export (below)
    faults = parse_faults(a.fault, be)
    if faults and a.sampler != 'primary':
        # the fault lives in the noise model of the fake backend's simulator, which the primary sampler's local mode
        # uses; whether the client-side sampler uses that simulator is not tested, so a fault there is refused
        refuse('REFUSED: --fault is for the primary sampler\'s local mode only (the planted fault is checked there); '
               'nothing was run')
    s = load_session(wd)
    stages = list(STAGES) if a.stage is None else [a.stage]
    if not s.get('backend'):
        lines, chosen, summary = choose_lines(be, [parse_line(x) for x in (a.line or [])] or None)
        print_ranking(summary, lines, chosen)
        s.update(backend=be.name, lines=lines, lines_chosen_by=chosen, lines_at=utc(), local=True,
                 **({'rehearsal_faults': faults} if faults else {}))
        save_session(wd, s)
        write_json(wd / 'lines.json', dict(summary, lines=lines, chosen_by=chosen, **calibration_block(be, lines)))
    elif s.get('backend') != be.name or not s.get('local'):
        refuse('REFUSED: this folder holds a session for %s (local=%s)' % (s.get('backend'), s.get('local')))
    elif (s.get('rehearsal_faults') or []) != faults:
        # one rehearsal folder, one set of faults: a later stage runs with the faults its Stage 0 ran with
        refuse('REFUSED: this rehearsal folder was started with %s; a later rehearse in it must give exactly the same '
               '--fault options (given: %s). Nothing was sent' % (
                   'the readout faults ' + fault_text(s['rehearsal_faults']) if s.get('rehearsal_faults')
                   else 'no readout fault', fault_text(faults) if faults else 'none'))
    export_folder = wd / 'isa' / be.name
    if not (export_folder / 'index_stage2.json').exists():
        t0 = time.time()
        export_all(be, s['lines'], export_folder, index_chosen(s.get('lines_chosen_by')),
                   verify=not a.no_verify_export)
        say('export: %.0f s' % (time.time() - t0))
    doc = build_params_doc(export_folder)
    pfile = wd / 'parameters_rehearsal.json'
    write_atomic(pfile, params_bytes(doc))
    gate, problems, _d = prereg_problems(be.name, wd)
    gate = dict(gate, parameters_sha256=sha256_file(pfile), parameters_file=rel_path(pfile, wd),
                note='rehearsal: the gate is evaluated and recorded, not enforced')
    fault_record = None
    if faults:
        # R18 (i): after the ranking and the export, never before (the ranking and the export read the stored snapshot)
        fault_record = plant_readout_faults(be, faults)
        say('rehearsal only: readout fault put into the simulation (%s); the ranking, the export and the calibration '
            'the runner reads show the stored snapshot' % fault_record['text'])
    if a.seed is not None:
        be.set_options(seed_simulator=int(a.seed))
    timings = {}
    for k in stages:
        t0 = time.time()
        say('\n--- Stage %d (rehearsal on %s, local mode) ---' % (k, be.name))
        job = submit_stage(k, wd, kind=a.sampler, local=dict(backend=be, seed=a.seed, params_doc=doc,
                                                             export_folder=export_folder, gate=gate, shots=a.shots,
                                                             continue_after_fail=a.continue_after_fail,
                                                             faults=faults))
        fetch(k, wd, job=job)
        if k == 0:
            v = validate(wd, nboot=a.nboot)
            timings[k] = round(time.time() - t0, 1)
            if v['verdict'] != 'PASS' and len(stages) > 1:
                say('rehearsal stops: Stage 0 did not pass')
                break
        else:
            r = analyze(k, wd, nboot=a.nboot, z3=not a.no_z3)
            timings[k] = round(time.time() - t0, 1)
            if (k == 1 and 2 in stages and not stage1_opens_stage2(r['verdict'])
                    and not a.continue_after_fail):
                say('rehearsal stops: Stage 1 reads %s, which does not open Stage 2 (SPEC 18; --continue-after-fail '
                    'goes on, in a rehearsal only)' % r['verdict'])
                break
    s = load_session(wd)
    summary = dict(folder=_shown_folder(wd), backend=be.name, lines=s.get('lines'), shots_override=a.shots,
                   seconds=timings, total_seconds=round(time.time() - t_all, 1),
                   validation=s.get('validation'), stage1=s.get('analysis_stage1'),
                   selected_lines=(s.get('validation') or {}).get('selected_lines'),
                   lines_per_stage={k: pub_labels(_job(s, k)) for k in STAGES if _job(s, k)},
                   gate_problems_not_enforced=problems)
    if fault_record:
        summary['rehearsal_faults'] = fault_record
    for k in (2,):
        r = Path(wd) / 'stage2' / 'result.json'
        if r.exists():
            summary['stage2'] = json.loads(r.read_text()).get('verdict_label')
    write_json(wd / 'rehearsal_summary.json', summary)
    say('\nrehearsal done in %.0f s: %s' % (summary['total_seconds'], json.dumps(timings)))
    return summary


def build_parser():
    ap = argparse.ArgumentParser(prog='run_su3.py', description='SU(3) one-plaquette device test, round 2: runner')
    sub = ap.add_subparsers(dest='cmd', required=True)

    def p(name, help_):
        q = sub.add_parser(name, help=help_)
        q.add_argument('--workdir', default=None)
        return q
    q = p('list', 'circuits of a stage')
    q.add_argument('--stage', type=int, choices=STAGES, required=True)
    q.add_argument('--variant', choices=('look', 'recorded', 'all'), default=None)
    p('predict', 'regenerate and compare the predictions')
    q = p('params', 'write the parameter file')
    q.add_argument('--isa', default=None)
    q.add_argument('--out', default=None)
    for name in ('lines', 'export-isa'):
        q = p(name, 'line ranking' if name == 'lines' else 'export the transpiled circuits')
        q.add_argument('--fake', default=None)
        q.add_argument('--backend', default=None)
        q.add_argument('--line', action='append', default=None,
                       help='x,y,z (six times, the candidate lines A to F in order): a hand choice, a deviation')
        if name == 'export-isa':
            q.add_argument('--out', default=None)
    q = p('check-prereg', 'the pre-registration gate, alone')
    q.add_argument('--backend', default=None)
    q = p('rehearse', 'the whole path on a stored snapshot, local mode')
    q.add_argument('--fake', default=None)
    q.add_argument('--stage', type=int, choices=STAGES, default=None)
    q.add_argument('--shots', type=int, default=None, help='shots per layout (default: the parameters)')
    q.add_argument('--seed', type=int, default=20261202)
    q.add_argument('--nboot', type=int, default=None)
    q.add_argument('--sampler', choices=('primary', 'fallback'), default='primary')
    q.add_argument('--line', action='append', default=None)
    q.add_argument('--no-verify-export', action='store_true')
    q.add_argument('--continue-after-fail', action='store_true',
                   help='rehearsal only: send Stage 2 even if Stage 1\'s verdict does not open it (a NO VERDICT; '
                        'SPEC 18: a FAIL opens it) (recorded as a deviation)')
    q.add_argument('--no-z3', action='store_true', help='leave the Z3 comparison out of the analyses')
    q.add_argument('--fault', action='append', default=None, metavar='QUBIT:P01',
                   help='rehearsal only (DESIGN_FINAL R18 (i)): after the ranking and the export, the simulation reads '
                        'physical qubit QUBIT with P(0|1) = P01, while the ranking, the export and the calibration the '
                        'runner reads still show the stored snapshot; may be given more than once; recorded as a '
                        'deviation; every rehearse in the same folder must give the same faults')
    for k in STAGES:
        q = p('analyze-stage%d' % k, 'analyse stored Stage %d counts' % k)
        q.add_argument('--no-z3', action='store_true', help='leave the Z3 comparison out')
        q = p('submit-stage%d' % k, 'GUARDED: send Stage %d' % k)
        q.add_argument('--sampler', choices=('primary', 'fallback'), default='primary')
    p('status', 'what the folder records')
    p('save-account', 'GUARDED: key and CRN at hidden prompts')
    p('pin-instance', 'GUARDED: CRN at a hidden prompt')
    q = p('fetch', 'GUARDED: fetch a job\'s counts')
    q.add_argument('--stage', type=int, choices=STAGES, required=True)
    p('validate', 'GUARDED: Stage 0 verdict and consequences')
    q = p('usage', 'GUARDED: read the usage and metrics of a fetched job again')
    q.add_argument('--stage', type=int, choices=STAGES, required=True)
    q = p('look-again', 'GUARDED: look at the account\'s job list again (SPEC 13.4 and 14.1)')
    q.add_argument('--stage', type=int, choices=STAGES, default=None, help='accepted and ignored (SPEC 14.1)')
    q = p('predict-passrate', 'offline: predicted pass rates of every pair of candidate lines from lines.json\'s '
                              'calibration (information only)')
    q.add_argument('--isa', default=None, help='the export folder (default: isa/<backend of lines.json>)')
    q.add_argument('--lines', default=None, help='a calibration file of lines --backend (lines-<UTC>.json; relative to '
                   'the package folder), in place of <workdir>/lines.json')
    q.add_argument('--trials', type=int, default=10000)
    q = p('resolve-pending', 'GUARDED: record the id of an interrupted submission, or (--none) remove its marker')
    q.add_argument('--stage', type=int, choices=STAGES, required=True)
    g = q.add_mutually_exclusive_group(required=True)
    g.add_argument('--id', default=None)
    g.add_argument('--none', action='store_true',
                   help='the account\'s job list shows no job of the marker\'s time (typed yes at a terminal)')
    return ap


# SPEC 12.4 (runner re-attack, finding 4): the analyses write the records that unlock stages, like validate
GUARDED_COMMANDS = ('save-account', 'pin-instance', 'submit-stage0', 'submit-stage1', 'submit-stage2', 'fetch',
                    'validate', 'resolve-pending', 'usage', 'analyze-stage0', 'analyze-stage1',
                    'analyze-stage2', 'look-again')       # check-prereg lists the same problems itself


def run(argv):
    a = build_parser().parse_args(argv)
    c = a.cmd
    # SPEC 11.5: everything that may contact the service, and check-prereg, runs only under -I -B with no __pycache__
    # under code/ (lines and export-isa only with --backend; their --fake forms are offline)
    if c in GUARDED_COMMANDS or (c in ('lines', 'export-isa') and getattr(a, 'backend', None)):
        guard_runtime()
    if c == 'list':
        return cmd_list(a)
    if c == 'predict':
        return cmd_predict(a)
    if c == 'params':
        return cmd_params(a)
    if c == 'lines':
        return cmd_lines(a)
    if c == 'export-isa':
        return cmd_export(a)
    if c == 'check-prereg':
        return cmd_check_prereg(a)
    if c == 'rehearse':
        return cmd_rehearse(a)
    if c == 'status':
        return cmd_status(a)
    if c.startswith('analyze-stage'):
        return analyze(int(c[-1]), _wd_any(a), z3=not a.no_z3)
    if c == 'save-account':
        return cmd_save_account(a)
    if c == 'pin-instance':
        return cmd_save_account(a, pin_only=True)
    if c.startswith('submit-stage'):
        k = int(c[-1])
        wd = _wd_device(a)
        submit_stage(k, wd, kind=a.sampler)
        say('next: %s (it waits for the job; on the Open Plan the queue can take hours)'
            % cmd('fetch --stage %d' % k, wd))
        return None
    if c == 'fetch':
        return fetch(a.stage, _wd_device(a))
    if c == 'validate':
        return validate(_wd_device(a))
    if c == 'usage':
        return read_usage_again(a.stage, _wd_device(a))
    if c == 'look-again':
        return look_again(_wd_device(a))
    if c == 'predict-passrate':
        return cmd_predict_passrate(a)
    if c == 'resolve-pending':
        if a.none:
            return resolve_pending_none(a.stage, _wd_device(a))
        return resolve_pending(a.stage, _wd_device(a), a.id)
    refuse('unknown command %s' % c)


def _interrupted_text():
    """'interrupted', and what to do when a pending marker this process wrote is still on disk (SPEC 11.6)."""
    pm = _STATE.get('pending_marker')
    if not pm:
        return 'interrupted'
    wd, k = pm
    try:
        p = _pending(load_session(wd), k)
    except BaseException:          # noqa: BLE001 -- unreadable: say what to do anyway
        p = {'started_utc': 'the time of this command'}
    if not p:
        return 'interrupted'
    return ('interrupted: a Stage %d submission started at %s UTC is not recorded as sent, so it may have reached '
            'the service; the pending marker stays. Next: %s' % (
                k, p.get('started_utc'), pending_help(k, wd, p.get('started_utc'), p.get('backend'))))


def main(argv=None):
    old = _install_masks()
    _STATE['pending_marker'] = None
    try:
        return run(sys.argv[1:] if argv is None else argv)
    except SystemExit as e:
        if isinstance(e.code, str):
            raise SystemExit(mask(e.code)) from None
        raise
    except KeyboardInterrupt:
        raise SystemExit(mask(_interrupted_text())) from None
    except Exception:              # noqa: BLE001 -- a crash: its text is masked too
        sys.stderr.write(mask(traceback.format_exc()))
        raise SystemExit('ERROR: %s' % mask(traceback.format_exc().strip().splitlines()[-1])) from None
    finally:
        _restore_masks(old)


if __name__ == '__main__':
    main()
