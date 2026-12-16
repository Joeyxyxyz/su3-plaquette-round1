# Running round 2 on IBM hardware: Joey's steps

**Round 2 is a new attempt.** Round 1 ended at Stage 0 on 12 December 2026: FAIL (as
pre-registered), job dcemp4torb1c738u539g on ibm_marrakesh; its Stages 1 and 2 were not sent.
Round 1's folder, `su3_plaquette_round1`, is its record: do not run anything in it and do not
change it. Round 2 has its own folder, `su3_plaquette_round2`, beside round 1's on the Seagate, and
its own pre-registration. Every command below acts on the round 2 folder.

Nothing has been run on a device under round 2's text. Every step that contacts IBM is yours. The
commands marked **IBM** below use the key saved on this laptop; those that save an account, send
a job or settle an interrupted submission ask for the key, the instance or a typed "yes", and
refuse piped input. Claude does not run them and never sees the key or the instance identifier.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand. A run says how this device handles these circuits on the lines used; it says nothing
about a mass gap, about confinement or about SU(3) gauge theory. Everything here was written and
checked by AI agents; no person has reviewed it.

**What is new in round 2, in short.** A second `pin-instance`, in the new folder. `lines` prints
six candidate lines, A to F, not two. `predict-passrate` prints a table of fifteen pairs. Stage 0
runs on all six lines in one job, and its rule then says which two lines Stages 1 and 2 use: you
choose nothing at any point. The adoption cannot be dated before 13 December 2026 (UTC). From
2026-12-13T00:00:00Z until the results are committed, no other job goes to this backend from your
account. The public steps (a push, and a public record if you want one) come after adoption and
before Stage 0.

Each command below is one line and can be run from any folder; run one command at a time (a
`fetch` that is still waiting in another terminal is a command that is running). Do one step at a
time, and go on only when what the step says must be true is true. If
the drive appears under another name, replace `/run/media/joeyxyxyz/Seagate Portable Drive` in
each command by its new path; the launcher finds its Python by itself, as long as the SU(2)
round's folder `su2hq_round1` still lies beside this package's folder. Type the commands in a
plain terminal of your own, with no proxy, IBM, LD_ or OPENSSL_ variables set (a conda or CUDA shell often sets
LD_LIBRARY_PATH); the runner refuses otherwise, for the analyses too, and says which. Always start
the runner through `su3.sh`, as below: the locks and labels hold for commands started that way,
with the launcher as committed, and not for a changed launcher or another program.

Every time given below was measured on this laptop, on stored snapshots. Where other work was
running, that is said. With other work running, or for the real backend, a step can take several
times longer.

## Before any data

**Step 1. Read and decide.** Read `preregistration/PREREGISTRATION_su3_round2.md` (the draft) and
`DECISIONS.md`, part D (your three answers of 12 December, your note of 13 December, the main
session's six choices, and what stayed open: one decision there was yours at step 1). On 15
December 2026 you answered it by choosing the offered answer "Accept, no changes". The backend,
also left to you, you chose at step 5 (`DECISIONS.md`, part D). Anything you want changed in a
rule must be changed in the code first (tell Claude), because the parameter file is written by the
code.

*Before step 2:* you have told Claude either what you want changed, or that nothing changes.

**Step 2. Check the package offline** (more than an hour and a half on this laptop; contacts
nothing; its last lines must be the paragraph that begins `OK:`, described below):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/verify.sh"
```

Run it in a terminal window of its own and leave that window alone until the command has ended.
Do not type in it and do not press a key there. Nothing in the check is meant to read what you
type there. The window keeps what was typed, and the shell runs it as a command when `verify.sh`
ends. To use the laptop meanwhile, open another window. If something was typed there by mistake,
tell Claude what it was.

The screen stays still for long stretches. The tests show a file's lines only when that file has
finished. After the line that begins `== test_round2.py:` nothing new appears for a long time while
`tests/test_runner_guards.py` runs. With its present 130 cases that file took from 66 min 38 s
(3,997.7 s, the main session's run V of 16 December 2026) to 98 minutes (an AI agent's run of that
file alone on 15 December 2026, by its own report; `SPEC.md`, 19.6). The lines you copied from
your runs do not show its time. This silence is expected. It is not a stall.

The check writes its temporary files outside the package, under the folder that TMPDIR names, or
else under /tmp. On this laptop /tmp is held in memory and lies on another drive than the
Seagate. It is built to write nothing into the package, and it removes its temporary folders
when it ends. On 15 December 2026 this difference of drives made two cases of one test file
fail (`SPEC.md`, 19.6); the correction of that day changed that test file.

Before your first run, of 15 December 2026, no full run had been made in the package folder on the
Seagate. The main session's three full runs before then were made in clones in the home folder
(ext4, a path without spaces), with TMPDIR set to a scratch folder beside the clone and with no
terminal attached. The agents of the build worked in clones in the home folder too; the reports of
the build stages, and some later reports, say that TMPDIR named a scratch folder beside the clone,
and the logs of the agents' full runs show the tests' folders there; the other reports do not say.
Before the correction of 15 December 2026, any run in which the cases of `tests/test_round2.py`
that used `git clone --local` passed must have had its temporary folder on the clone's own drive;
for the runs whose logs were not found, this is inferred from the cause, not recorded. Three of
the times measured on earlier commits: before the fixes of attack round 1, which added twelve
cases to the longest test file, 97 minutes on 13 December 2026 (UTC; 12 December in Pacific time),
of which the test files took 78, and 190 minutes in one run on a busy laptop; on the commit before
the fixes of check round 2, about 198 minutes (3 h 17 min 46 s, of which the test files took about
169 minutes) on 15 December 2026 (UTC), while other agent work ran on the laptop.
The fixes of check round 2 added eleven more cases to the longest test file. The main session's two
final runs, both on 15 December 2026 (UTC), with the output written to a file: one on a commit with
the tree of 175d093, a commit of the build repository that is not in this folder's history (the same
code and tests as the package first handed over; only documents differ), from 15:09:23 to 17:33:33
(2 h 24 min 10 s, of which the test files took 7,340 s), and one on 5c5a290, the package as first
handed over, from 16:14:12 to 18:18:13 (2 h 04 min 01 s, of which the test files took 6,298 s; 19
test files, 0 failed). Both ended OK. They overlapped from 16:14 to 17:33, and other agent work ran
on the laptop during parts of both. Your first run, of 15 December 2026, started at 18:58 UTC
with the command above typed in a terminal window, in the package folder on the Seagate and with
TMPDIR not set, so that the temporary folders lay in /tmp (held in memory, on another drive), ended
`FAILED: tests/run_all.py`; its test files took 5,298 s. Two cases of `tests/test_round2.py` stopped
at `git clone -q --local`, because with an explicit `--local` git stops when it cannot make a hard
link, and it cannot between two drives. The correction of 15 December 2026 changed those two lines
to `git clone -q --no-hardlinks`, which copies the objects, and changed no file of the runner
(`SPEC.md`, 19.6). On 16 December 2026 the main session (a further AI agent) ran `verify.sh` in full
on the corrected package (run V), from 00:32:17 to 02:19:43 UTC (6,446 s, of which the test files
took 5,383 s), in a clone on the Seagate and not in this folder, with TMPDIR not set, started by a
job script under `script` and not in a terminal window; it ended OK. The main session then made the
third commit of this folder's history a second time, with the same files and the same parent and
only its message changed; the new message rewords sentences that checks of the message by AI
agents had found to say more than the records show. The main session moved this folder to that
commit (389f101) at 02:49:25 UTC. Your second run, on 389f101 in this folder, started at
03:22:57 UTC on 16 December 2026, with the command above in a terminal. The names of the
environment variables of the shell that started it, read at 09:47:13 UTC, held no TMPDIR (TEMP
and TMP were not among the names looked for). The lines you copied from its end show no temporary
path; they show `run_all: 19 files, 0 failed`, `=== tests/run_all.py: ok (5304 s)`, seventeen steps
`ok` (their times add up to 6,357 s) and the paragraph that begins `OK:`. Its end time is not
recorded. The main session saw its start in the laptop's process list and the lines you copied; it
did not see the lines of the other eighteen test files, how long the screen stayed still, or what
else ran on the laptop during the run (`SPEC.md`, 19.6).

A run that is still going at 00:00 UTC (4 pm Pacific standard time) is best avoided.
`tests/test_runner_guards.py` takes the date when the file starts, and its second case
(`test_a_gate_refusals`) expects that date in a message that the runner writes with the date of
the moment it runs. So that case fails if 00:00 UTC falls in the seconds between the start of the
file and that case; two more cases fail if 00:00 UTC falls between two readings of the date within
the case. An AI agent found this on 16 December 2026 by reading the code, not by a run
(`DECISIONS.md`, part C, L15). A run has taken more than three hours on a busy laptop. Start it
soon after 00:00 UTC, or early enough that it ends well
before 00:00 UTC. If it does not end with the paragraph that begins `OK:`, show Claude its last
lines and the time (`date -u`) before anything else. A failure does not stop the check. The other
steps still run, and the last line says what failed: `FAILED:` followed by the names of the failed
steps, for example `FAILED: tests/run_all.py`. Above it, each step has a line
`=== <step>: ok (N s)` or `=== <step>: FAILED (N s)`. When the tests failed, a line
`run_all: N files, k failed: <file>` names the test file. That file's own lines, with the error,
stand much higher up, just above the line `== <file>: FAILED (N s)`. Copy for Claude the lines
from `run_all:` to the end, and the failed file's lines up to its `FAILED` line. If the only line
it prints begins `FAILED: a __pycache__ folder or a *.pyc file lies under code/, checks/ or
tests/`, no step was run: show Claude (what it names has to be removed first).

What the check needs. `verify.sh` needs this folder as the git repository with its history:
three of its steps and `tests/test_round2.py` compare with round 1's commit 2300201, so a copy
without the `.git` folder (a ZIP download, for example) cannot pass. It checks the package as a
draft (the stored parameter file as the code writes it without an export), so it fails once step
7 has written the parameter file with the export, and after adoption; it is run here, at step 2,
and not after step 7. No full run of it has been made in that later state. In this folder, and
only here, `tests/test_models.py` also compares three design-work files outside the package,
under `math/yang-mills/qpu-2026-12-01/work/stage-predictions/` on the Seagate, with hashes stored
in the package; if one of them changes, the check fails with `design work changed:` and the path.

*Before step 3:* the last lines printed are a paragraph that begins `OK:` and ends `all pass`. If
a line begins `FAILED`, stop.

**Step 3. The repository.** The round 2 folder is already its own git repository, made by Claude
as a copy of round 1's with round 1's record moved into `round1_record/`. There is nothing to
`git init`. It has no remote, so nothing can be pushed from it by mistake. Check that the folder
in place is the commit Claude named to you (Claude gives you its full hash, 40 letters and digits)
and that everything is committed:

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2" && git log -1 --format=%H && git status --short
```

*Before step 4:* the first line printed is exactly the hash Claude named, and nothing else was
printed. If the hash differs, or anything else was printed, show Claude.

**Step 4 (IBM, no processor time). Pin the instance in the new folder.** This is a second
`pin-instance`: the one you made in round 1's folder does not carry over, because the instance is
kept in each folder's own session file. If the key saved for the earlier rounds is still on this
laptop, pin the instance only (one hidden prompt, the CRN of your Open-plan instance):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" pin-instance
```

Otherwise save both (two hidden prompts: the API key, then the CRN). This replaces the default
account entry saved on this laptop:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" save-account
```

The key goes only to IBM's own account file in your home folder. The CRN goes only to the
session file of the run folder (`hardware_run/session.json` of the round 2 folder, or
`hardware_run/<name>/session.json` for a second attempt), which git ignores; the runner never
prints it.

If a command that contacts IBM, here or later, says `REFUSED: no IBM key is saved on this laptop`,
nothing was sent: save the key with the second command above, then run the same command again.

*Before step 5:* the command ended without `REFUSED`.

**Step 5 (IBM, no processor time). Lines.** The backend is `ibm_kingston`. These steps were
written for `ibm_marrakesh`, round 1's backend. On 16 December 2026 the service's list of backends
for your pinned instance held no `ibm_marrakesh`. This command, run with that name, ended with an
error before anything was ranked or recorded. Why it is absent is not known. Claude (the main
session) then showed you, for `ibm_kingston` and `ibm_fez`, IBM's figures of that moment and the
stored snapshots' Stage 1 pass rates, recommended `ibm_kingston` if two looks on IBM's site (what
your instance lists, and your job list) came out clean, and offered the two names as answers. You
chose the offered answer `ibm_kingston` (`DECISIONS.md`, part D). Its name stands in every command
and folder name below. Round 2 uses one backend, and another backend would be a round of its own;
to change it before adoption, tell Claude first. Each time you run this command before adoption,
copy what it printed for Claude: every look at the ranking is recorded in Section 11 of the
pre-registration. The runner also records each run itself, before it shows anything of the
ranking or of the day's calibration: it prints `this look is recorded in
hardware_run/looks/lines-<time>.json (a new file; the record of the looks is never overwritten)`.
Each `export-isa --backend` is recorded there in the same way. Do not move, change or delete
anything in `hardware_run/looks/`; these files are committed with the adopted text in step 8.
When a pinned export is in place (step 6), a refusal of this command can end
`nothing was recorded`; the record of the look that the line just above it names still stands:
the look counts and goes into Section 11. Copy both lines for Claude.

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" lines --backend ibm_kingston
```

It prints five things, in this order. Look at each before going on:

* **The plan.** It must read `plan open (pricing free)`. If the runner refuses here because the
  plan reads anything else, stop and show Claude: nothing can be sent until that is settled, and
  it is settled before adoption, at no cost.
* **The time left** on the instance, as the service reports it. Round 2 needs 368.1 s before
  Stage 0: 1.5 times the estimate of the whole round (Stage 0 on six lines 35.6 s, Stage 1 in its
  recorded form 146.2 s, Stage 2 63.6 s). If less is left, wait for the window to move. After
  round 1's job about 450 s were left (computed from round 1's record).
* **The record of this look**: the one line quoted above. It stands before the ranking, so a
  command that is broken off while the ranking is on the screen has still left its record.
  Before adoption there is nothing more to do about it here.
* **The six candidate lines**, labelled A to F in rank order, each with its three qubits and its
  rank in today's calibration. Round 2's A and B are not round 1's lines A and B. There is
  nothing to choose: Stage 0's rule picks the two that Stages 1 and 2 use. If the command says
  that fewer than six separate lines lie within the ranking's limits, nothing is exported: stop
  and show Claude.
* **The predicted repeat agreement** of a look on each of the twelve model qubits of the six
  lines. Which two lines will be used is known only after Stage 0, so these numbers cannot tell
  you in advance whether Stage 1 will run in its recorded form. In round 1, on ibm_marrakesh, one
  qubit's predicted 0.996 came out as 0.7675 in the job.

*Before step 6:* the plan reads open; the time left is at least 368.1 s (or the screen says that
the service gave no figure); six lines A to F are printed; you have copied the output for Claude.

**Step 6 (IBM for the first command, no processor time). Export and its two checks.** The
circuits compiled for the six lines (1,146 files; every file is loaded back and checked). On this
laptop the export for six lines of a stored snapshot took about 3 minutes (measured: 181 s for
FakeMarrakesh in a rehearsal; the three stored snapshots took 526 s together in `verify.sh`). For
the real backend it has not been measured:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" export-isa --backend ibm_kingston
```

If the command does not run to its end, stop and show Claude before anything else: an interrupted
export can leave the files of one stage newer than those of another, or a stage missing, and running
it again after an interruption has not been tried.

From here on the lines are fixed by the export: running `lines` again records the same lines and
the day's calibration, and does not rank again. (To rank afresh on another day, before adoption,
the folder `isa/ibm_kingston` must first be moved away; tell Claude. Every such look and export is
recorded in Section 11.) Once a folder records a submission, also one that the service refused,
`lines --backend` is refused in that folder. From the moment Stage 0 is
sent, `isa/ibm_kingston` must stay exactly as it is: never move it, change it or make the export
again. Every analysis of Stage 0 reads the six lines from that export and is refused when it cannot
be read back as it was when Stage 0 was sent. The analyses of Stages 1 and 2 are refused in the
same way while the export that one of the folder's jobs was sent from cannot be read back. Each
such message names the git command that restores the export (see "If something goes wrong").

What stops a new export, and what does not: `export-isa --backend` is refused, with nothing
exported and before IBM is asked, when a folder under `hardware_run/` holds a Stage 0 job that
was sent or may have been sent. That is: a Stage 0 job; a marker of a Stage 0 submission that was
never recorded as sent; a record of a Stage 0 submission that carries a job id or holds a
result; a job that the account's job list showed near a recorded Stage 0 submission (one that was
refused, not sent, cleared or ended) and that no folder records; or a session file that cannot be
read. The message says what each such folder holds, and how to
restore the export with git if it was moved or changed. A Stage 0 submission that created no job
does not stop a new export: one that the service refused, one that was not sent, or a marker
cleared with `resolve-pending --none`. What follows from that is under "If something goes wrong"
(`REFUSED by the service`); it is never done without Claude.

Then, offline, the second and separately written check of the exported files (its last line must
end with `PASS`):

```bash
"/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/checks/export_independent.py" "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2" ibm_kingston
```

Then, offline, how often a device with exactly today's calibration numbers would pass each stage,
for every pair of the six lines (measured on this laptop: 233 s for a stored snapshot at the
default 10,000 trials; not measured for the real backend's calibration):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" predict-passrate
```

It prints one table and writes it to `hardware_run/passrate_pairs.txt` and
`hardware_run/passrate_pairs.json`, beside `lines.json`. Its first line names the calibration file
and the export it was computed from, with their sha256, and the seconds it took. Then a heading:

    Predicted pass rates of every pair of candidate lines (round 2, R19).  Information only: no rule of the pre-registration reads this table; the lines of Stages 1 and 2 are chosen by the check of Stage 0 alone.

then a few lines on the simulation, the backend, the calibration time, the six lines and the
number of trials. Then fifteen pairs, from `A, B` to `E, F`, each with two rows (`averaged` and
`separate`: two ways of modelling the readout errors). For Stage 1 in its looked form (tau
0.050), Stage 1 in its recorded form (tau 0.050) and Stage 2 (tau 0.040), each row gives the pass
probability with its sampling error (`pass +- sampling error`), `D exact` and `tau 95%`. A `~`
marks a figure within twice its sampling error of 0.95. Notes on the columns follow, and last the
predicted repeat agreement of the twelve model qubits. Its last line begins `predict-passrate:`
and names the two files it wrote. It ends `(information only: no rule of the pre-registration
uses these figures; the gate reads the .json file's lines_file_sha256 alone, to check that the
table belongs to the lines.json in place)`.

The table is information only. No rule uses it, and you choose nothing by it: the pair that is
used is fixed by Stage 0's rule, not by these figures. It is copied into Section 11 as it was
printed. On FakeMarrakesh, a stored snapshot of round 1's backend, the fifteen pairs came out
between 0.920 and 0.979 for Stage 1 and between 0.965 and 0.974 for Stage 2 (measured in the
simulation by a run during the build; that table is not stored in the package). Figures well below
those mean that a FAIL is likely even if the device behaves exactly as its calibration says; a
real device also has errors this simulation leaves out. Show the table to Claude in any
case. The tolerances are round 1's and are not changed in round 2. If the command refuses because
the calibration lacks a number, show Claude (a number that is not finite counts as missing).

If you run `lines --backend` or `export-isa --backend` again at any time before adoption, run
`predict-passrate` again after it, before adoption, and copy its new table for Claude. The table
records the `lines.json` it was computed from. While the text is a draft, `check-prereg` prints
a line that begins `WARNING (not one of the problems below): hardware_run/passrate_pairs.json,
the table that Section 11 will quote, was computed from a hardware_run/lines.json with sha256`
when the table belongs to another `lines.json`: run `predict-passrate` again then. Once the text
is adopted, `check-prereg` and every submission are refused on it, `predict-passrate` is refused
too, and the way back is longer (see "If something goes wrong"). The runner compares the table
with `lines.json` only, not with the export, and only while `hardware_run/passrate_pairs.json`
is there: do not move or delete that file.

*Before step 7:* the export ended without `REFUSED`; the check's last line ends with `PASS`; the
table of fifteen pairs is printed and copied for Claude.

**Step 7. The parameter file** that pins the export:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" params --isa isa/ibm_kingston
```

It prints a block of lines from `BEGIN PARAMETER BLOCK` to `END PARAMETER BLOCK` (also saved as
`preregistration/parameter_block.txt`), and, on its last line, one line beginning
`parameters_su3_round2.json sha256:`. The block's first two lines are `round: 2` and the line on
round 1 (`round 1: Stage 0 FAIL (as pre-registered), ...`); then the backend, the six lines
`line A (x, y, z): ...` to `line F (x, y, z): ...`, `lines chosen by: ranking`, and five more
lines of round 2, from `candidate lines checked at Stage 0: 6` to `the account's job list is read
from: 2026-12-13T00:00:00Z`; then round 1's lines.

*Before step 8:* the block names the backend and the six lines `line A` to `line F`, and the last
line printed begins `parameters_su3_round2.json sha256:`; copy the output for Claude.

**Step 8. Adopt, not before 13 December 2026 (UTC).** The runner refuses an earlier adoption date.
Two things first. No job may have been sent to this backend from your account since
2026-12-13T00:00:00Z: the runner reads the account's job list from that fixed time, and a job it
does not know would be listed with every result as a deviation (if one was sent, show Claude
before going on). Look at the job list of your account in the browser and tell Claude what it
shows for this backend since that time. On the path of these steps the runner reads that list
for the first time on the Stage 0 screen (step 10), so before adoption only your own look can
show it, and Section 11 gets the sentence "No job of round 2 had been sent at any of these looks"
only on your word. And check, on the network you will use for the run, that this laptop's clock is
right (`timedatectl` must show "System clock synchronized: yes"); the runner's checks of IBM's job
list rely on it. Keep the laptop on a network that allows network time during the run.

Paste what steps 5, 6 and 7 printed for Claude. Claude fills in Section 11 of
`preregistration/PREREGISTRATION_su3_round2.md` from it: the sha256 line, the block, the backend
and the six lines with the calibration time, every look at the ranking, and the table of fifteen
pairs, and Section 13. Claude takes the list of the looks from `check-prereg`, which lists every
record in `hardware_run/looks/` with its time; you can run it yourself to see the list (it
contacts nothing):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" check-prereg
```

Before adoption it ends `NOT READY`; that is expected. Every place in the text marked as still to
be filled before adoption must be filled: `check-prereg` refuses an adopted text that still holds
one, in the pre-registration or in `SPEC.md`, `DECISIONS.md`, `README_RUN.md` or `README.md`.

Before the text is adopted, Claude also compares the list of the looks with the export's own
index and with the screens you copied: the list must hold a record of `lines --backend` whose
time is the one the export's index gives for its lines, and a record of `export-isa --backend`
with the index hashes that the parameter file pins. The runner's gate does not make this
comparison, and it cannot tell whether a look was made that left no record here (one made from
another copy of the package, or one whose record and session file are both gone). Your copied
screens are the second record.

Read the whole file once more; the block now states every number the rules use. Then line 3,
`Status: DRAFT`, is replaced (by you, or by Claude on your word) with the line below, starting at
the left margin (no spaces before it), with today's date in UTC and a name without < or >:

    Status: ADOPTED 2026-12-DD by Joey Messina

The date in UTC can differ from the date on your clock; this prints it:

```bash
date -u +%F
```

and everything is committed:

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2" && git add -A && git commit -m "Adopt the pre-registration of round 2" && git status --short
```

`git status --short` must print nothing (the commit itself first prints a long list of lines
that begin `create mode`; what `git status --short` prints comes after them). `git add -A` also
commits the records of the looks in `hardware_run/looks/` and the export in
`isa/ibm_kingston`; once the text is adopted, the gate refuses every submission while a record of
a look is not committed. Then check the gate (contacts nothing; must end with `READY`):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" check-prereg
```

After adoption nothing in `code/`, `predictions/`, the stored study files the pre-registration
quotes, the launcher `su3.sh`, the parameter file or the pre-registration may change; the runner
checks all of them again at every submission, and every stage of the run must be sent under the
same files. Stage 0 is to be sent within 14 days of the adoption date.

**A look after adoption.** If you run `lines --backend` again after adoption (for the day's
calibration), it records that look too, and right after the line that names the record it prints
three more lines:

    the pre-registration is adopted, so this record is to be committed before a submission (the gate refuses a submission while a record of a look is not committed). In the package folder, run:
      git add -- hardware_run/looks/lines-<time>.json
      git commit -m "Round 2: the record of a look made after adoption" -- hardware_run/looks/lines-<time>.json

Run those two git commands exactly as printed, after `cd` into the round 2 folder (as in the
commit command above), before the next submit command. Then run `check-prereg` again; it must
end with `READY`. Without the commit, `check-prereg` and the submit command are refused and name
the same two commands. Once Stage 0 is sent, do not run `lines --backend` at all, in any folder,
before Stages 1 and 2 are sent: its record would stop the next stage until it is committed
(`DECISIONS.md`, part C, L29). The day of Stage 0 is not chosen by the figures of such a look;
every look after adoption is recorded, committed and reported.

From 2026-12-13T00:00:00Z until you have committed the results in step 14, send no other jobs to
this backend from this account, through any of its instances, and use only the pinned instance
for the run. At every submission and every fetch the runner compares the account's job list with
its own records, and a job it does not know is listed with the results as a deviation. This can
last four weeks or more (`DECISIONS.md`, B9).

*Before step 9:* the adoption commit is made, `git status --short` printed nothing, and
`check-prereg` ended with `READY`.

**Step 9. The public steps, before Stage 0.** These come after adoption and before
`submit-stage0`. Each is your decision at that moment, and the runner does not check either of
them:

1. **The push of the adopted text.** The round 2 folder has no remote. If you want the adopted
   text public before any data of round 2 exist, the adoption commit is pushed now (to a
   repository you choose; Claude can prepare the commands for you to run).
2. **A public record of the adopted plan**, with a DOI (for example on Zenodo), if you want one.

What happened in round 1, plainly: the adopted text was pushed 92 seconds before the job was
created, and no record with a DOI was made before the job. (GitHub's record of the push reads
2026-12-12T15:45:59Z and the service created the job at 2026-12-12T15:47:31Z; both were read on
12 December 2026 by the Claude session that went through round 1's steps with you.) If you want round 2's plan on record
before its data, do these two things now, and wait until they are done before step 10.

*Before step 10:* you have decided on each of the two, and what you decided to do is done.

## The run

Each submission first runs the library's own checks on the job, then shows the backend, the
lines, the number of circuits and shots, the estimated processor time, the plan, whether this
laptop's clock is synchronised, the time left, the age of the adoption or of the stage before,
the day's calibration, the job list and the size of the request, and waits for you to type `yes`.
In round 2 the first line of what `validate` and `status` print, and the first lines of every
result file, state round 1's result (Stage 0 FAIL, as pre-registered; Stages 1 and 2 not sent);
other commands do not print it. Every verdict carries the words "round 2, a new
attempt after round 1's Stage 0 FAIL (job dcemp4torb1c738u539g, 12 December 2026)". That is
expected; it is not a warning.

**If any row shows a WARNING, type no and show Claude.** Type yes at a WARNING only after you
and Claude have decided to send anyway. The stage's result will then read "NOT as
pre-registered", unless the warning was only about Stage 0's usage, or only that the job list
could not be read and a later reading of it succeeds and names no job that the package does not
record. Four rows can show a WARNING:

* `WARNING   clock: this computer does not report its clock as synchronised ...`: type no, even
  if you believe the clock is right. Check the clock (`timedatectl` must show "System clock
  synchronized: yes") and run the same command again.
* `WARNING   clock: at the fetch of Stage ...`: an earlier `fetch` of this folder found that
  this laptop's clock and IBM's differed. The row stays on every later screen of the folder, and
  every result of the folder already reads "NOT as pre-registered". Whether to send the next
  stage at all is decided with Claude.
* `WARNING   job list: ...`: the account shows a job that no folder here records, or the list
  could not be read, or the account shows a job created more than fifteen minutes after this
  folder's last submission (other work sent between two stages, for example). In that last case
  the row begins "every job ... is recorded" and goes on "... are listed as information", and it
  says what typing yes would do: the job would count as a deviation of every result of this
  folder, the earlier stages included. The next `fetch` then lists the job, and the result files
  of the earlier stages are rewritten at the next `validate`, analysis or `look-again`.
* `WARNING: Stage 0 used more than 1.5 times its estimate ...` (on the screens of Stages 1 and
  2, under the line `Stage 0 usage`): see step 10. This one does not change the label.

Three rows that begin with NOTE also need a stop:

* `NOTE      not the first attempt of Stage ...`: if you are not knowingly making a second
  attempt, type no and show Claude (a copy of a run folder left inside `hardware_run/` can cause
  it).
* `NOTE      round 2 ended at Stage 0 under its pre-registration ...`: it comes with the first;
  type no and show Claude (see "A second attempt after a result" below).
* `NOTE      this stage is sent late ...`: type no and show Claude. Under the pre-registration
  (Section 3) the round has ended when a stage is not sent within its limit of days, and a stage
  sent late reads "NOT as pre-registered".

The runner sends only if the plan reads "open" and, when the service gives the time left, that
time covers 1.5 times the estimate (before Stage 0: of the whole round, 368.1 s); when the time
left cannot be read, the screen says so and the submission goes ahead. On the free plan the queue
can take hours. `fetch` waits until the job has finished; you may stop it with Ctrl-C (it prints
"interrupted" and records no counts) and run the same `fetch` later.

**Run folders and backups.** Never move or delete a run folder (`hardware_run/` of the round 2
folder, or a folder inside it) or its session file before the report is written. If you make a
backup copy of a run folder, keep it outside this package's folder, for example on another
drive: inside `hardware_run/` the runner would take it for another run, and anywhere else in the
package it would be committed with the results in step 14. Never run a command on a backup, and
never copy a backup back over a run folder; show Claude instead. Never run a command in round 1's
folder. If the session file of a run folder is lost or damaged after a job was sent, run no
command in that folder (not `lines`, not `pin-instance`, not a submit command) and show Claude. When
the file is missing, `status` reads as if nothing had been sent, `check-prereg` can read `READY`,
and the submit commands advise running `lines --backend`, which must not be followed (a look after
Stage 0 is what step 8 forbids); a file that no longer reads as JSON makes these commands stop
with a line that begins `ERROR:` instead. The way back is by hand, with Claude, from your backup and the job
records in `stage<k>/job_record.json`, and the report then says that it was done.

**Step 10 (IBM, about 36 s of processor time by the estimate). Stage 0 on six lines.** Before
you type yes: from now on `isa/ibm_kingston` must stay exactly as it is (step 6). The
confirmation screen reads like this; what stands between < and > is the day's value, and a row
not shown here (a WARNING or a NOTE) is explained under "The run" above:

    about to submit Stage 0 (one job, the 6 candidate lines A, B, C, D, E, F):
      backend   ibm_kingston
      line A    [<x>, <y>, <z>]
      (one row for each of the lines B to F)
      lines     chosen by <ranking>
      stage     0
      circuits  16 logical x 6 lines = 96
      shots     1000 per circuit and line, 96000 in all
      estimate  35.6 s of processor time (2 s + 0.35 ms per shot); with margin x1.5: 53.4 s
      plan      open (pricing free); instance: the pinned one (not shown)
      clock     this computer reports its clock as synchronised with network time (timedatectl)
      time left <T> s left on the instance, as the service reports it (limit <L> s, used <U> s)
      round     the whole round (R13): Stage 0 on the 6 candidate lines 35.6 s + Stage 1 in its recorded form on two lines 146.2 s + Stage 2 on two lines 63.6 s = 245.4 s; x1.5 = 368.1 s; the time left covers it
      age       <N> day(s) after the adoption date <date>, both UTC dates (not more than 14 days)
      calibration the calibration of the 18 qubits of lines A, B, C, D, E, F was taken now (calibration time <time>) and is stored with the job
      job list  every job on ibm_kingston since 2026-12-13T00:00:00Z UTC in the account's job list is recorded by a folder under hardware_run/
      pre-flight the library's checks passed (<the checks>); the request body is <S> MB (<B> bytes)
    type yes to submit (this uses processor time on the pinned instance):

If the service gives no figure for the time left, the `round` row ends "the time left cannot be
read, so this is not checked; the submission goes ahead (as in round 1)". If the time left is below
368.1 s, the runner refuses and nothing is sent. (These rows were read from a test of the runner
with a stand-in for the service on a stored snapshot.)

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" submit-stage0
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" fetch --stage 0
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" validate
```

`validate` prints Stage 0's verdict. Under it, for every candidate, the lines that did not pass
the check first: its label, its rank, its qubits, passed or not and why; then "n of 6 candidates
passed the check"; then the two lines Stages 1 and 2 will use (for example A and C) and what Stage
0 fixes for them (Section 4 of the pre-registration). There is nothing to choose: the two lines
are the first two in the order A to F that passed. In a test of the runner in which line B failed,
it printed (the paths shortened):

    round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; Stages 1 and 2 not sent
    Stage 0: PASS (as pre-registered), round 2, a new attempt after round 1's Stage 0 FAIL (job dcemp4torb1c738u539g, 12 December 2026); written .../stage0/result.json and .../stage0/result.txt
    validate: Stage 0 PASS (as pre-registered), round 2, a new attempt after round 1's Stage 0 FAIL (job dcemp4torb1c738u539g, 12 December 2026)
      candidate B (rank <r>, qubits [<x>, <y>, <z>]): did not pass the check: final readout error of fin1: e0 0.0000, e1 0.3000 (both must be below 0.050)
      candidate A (rank <r>, qubits [<x>, <y>, <z>]): passed the check (selected)
      candidate C (rank <r>, qubits [<x>, <y>, <z>]): passed the check (selected)
      candidate D (rank <r>, qubits [<x>, <y>, <z>]): passed the check (not used)
      candidate E (rank <r>, qubits [<x>, <y>, <z>]): passed the check (not used)
      candidate F (rank <r>, qubits [<x>, <y>, <z>]): passed the check (not used)
      5 of 6 candidates passed the check.
      Lines used for Stages 1 and 2: A and C; lines that passed the check and are not used: D, E, F; lines that did not pass the check: B.
      consequences (round 1's, on the selected lines A and C only): Stage 1 variant look; Stage 2 looked arms kept; gate randomisation on
    Stages 1 and 2 run on lines A and C and on no other line. Next: bash su3.sh submit-stage1

After a FAIL its last line reads "Stage 0 did not pass: round 2 ends here; Stages 1 and 2 are not
sent (R7). Next: bash su3.sh look-again ... (the look at the account's job list), then the
folder's records are committed; show this to Claude". If `submit-stage1` is run after that, it is
refused, with nothing sent: "REFUSED: Stage 0 of round 2 read FAIL (n of 6 candidates passed the
check, job ...); round 2 ends here and Stages 1 and 2 are not sent (R7, R10). Nothing was sent.
Next: ...".

`validate` run a second time prints "validate: this run computed Stage 0 ...; it is NOT recorded,
and nothing was written": the record and the result files of the first `validate` stand. The
analyses print, in the same case, "Stage K: this run computed ...; NOTHING WAS WRITTEN: ...".
Neither is a problem in itself; if you did not expect it, show Claude.

* If it reads FAIL (fewer than two lines passed, or the data set was not the six pinned
  candidates), round 2 has ended: Stages 1 and 2 are not sent, and Stage 0 is not sent again. A
  FAIL is a result. Do step 13 (`look-again`), then commit the results (step 14), and tell
  Claude.
* If it reads "PASS (NOT as pre-registered ...)", show Claude the deviations it lists before
  sending Stage 1.
* If `fetch` refused the result (fewer shots than sent, a missing circuit, other registers),
  Stage 0 is NO VERDICT for all six lines and round 2 has ended. `fetch` writes
  `stage0/result.json` and `stage0/result.txt` with that NO VERDICT, and `fetch`, `validate` and
  `submit-stage0` are refused from then on. Do step 13 (`look-again`), as the message says, then
  show Claude before committing (step 14).

If `fetch` said the usage reads 0, the service had not finished counting; read it again a little
later:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" usage --stage 0
```

The Stage 1 screen shows Stage 0's recorded usage beside its 35.6 s estimate. If Stage 0 cost much
more than estimated, the estimates for Stages 1 and 2 (143 s or 146 s, and 64 s) may be too low by
a similar factor: stop and decide before typing yes. Each later stage is to be sent within 7 days
of fetching the one before.

*Before step 11:* `validate` reads PASS and names two lines; it is within 7 days of
`fetch --stage 0`.

**Step 11 (IBM, about 143 s, or 146 s in the recorded form). Stage 1 on the two selected
lines.** The screen names the two lines that Stage 0 selected, with their qubits, and has a row
that begins `selection lines A and C: the first two candidates in the pinned order that passed
the check, as the Stage 0 validation (job <id>) records them and as worked out again just now from
the stored Stage 0 counts; no other line is used (R8)` (with your two letters). No command accepts
lines: if the screen names other lines than `validate` did, type no and show Claude.

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" submit-stage1
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" fetch --stage 1
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" analyze-stage1
```

The verdict is in `hardware_run/stage1/result.txt` of the round 2 folder. Under the heading
`reported, no verdict:` it also gives the time from the "finished" of the Stage 0 job to the
"running" of this one, from the service's timestamps, and, for each selected line, its final
readout errors from this job's calibration circuits, with a FLAG where one is 0.050 or more or has
no value ("a line that passed the check at Stage 0 read worse in this job"). The flag changes no
verdict. A FAIL is a result: it is not run again
under this pre-registration. Stage 2 is sent next whether Stage 1 reads PASS or FAIL (your
decision of 11 December 2026), within 7 days of `fetch --stage 1`; each stage keeps its own
verdict, and a Stage 2 PASS does not change a Stage 1 FAIL. After a Stage 1 FAIL, send Stage 2
from this folder (step 12) before anything else; do not start a second attempt instead. If
Stage 1 reads NO VERDICT, stop: Stage 2 stays locked; show Claude. That includes a result that
`fetch --stage 1` refused (see "If something goes wrong"): Stage 1 then reads NO VERDICT, its
result files are written by `fetch`, it is not fetched or sent again, and Stage 2 is not sent; do
step 13 (`look-again`), then show Claude before committing.

*Before step 12:* Stage 1 reads PASS or FAIL; it is within 7 days of `fetch --stage 1`.

**Step 12 (IBM, about 64 s; after a Stage 1 PASS or FAIL). Stage 2 on the same two lines.**

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" submit-stage2
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" fetch --stage 2
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" analyze-stage2
```

*Before step 13:* `analyze-stage2` has written its result.

**Step 13 (IBM, no processor time). A last look.** Let the runner compare the account's job list
with its records once more; the labels of all stages follow this last look:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" look-again
```

If it says the job list could not be read, run it again later, before committing. If it, or a
`fetch` before it, lists jobs "as information", copy that line for Claude: such jobs are not
deviations. `look-again` writes such lines into the result files of every stage already
analysed, and says so with a line that begins `Stage K: the information lines listed with the
result (not deviations) follow the present records`; the label, the verdict and every number of
that stage stay as they are.

*Before step 14:* `look-again` read the job list.

**Step 14. Keep the evidence.** Commit the results (the session file stays out by itself):

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2" && git add -A && git commit -m "Round 2: results as fetched and analysed"
```

Then tell Claude; the report is written from `hardware_run/stage*/result.json` of the round 2
folder, names every deviation the runner recorded, and is reported beside round 1's result. Do not
edit anything under `code/` or `predictions/` before the results are analysed and committed: an
analysis made after such a change is written to separate `result.changed-…` files, is labelled
"NOT as pre-registered", and unlocks nothing.

## If something goes wrong

What the first word of the message means, and what to do. When a message names a command to run
next that begins `bash su3.sh`, it is one of the runner's commands: type what follows `su3.sh`
after
`bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh"`,
as in the examples above. A few messages name a command that begins `git`: it is typed as
printed, after `cd` into the round 2 folder, and only after you have shown Claude, unless this
page says that you run it yourself. K is the stage's number.

Round 1's folder lies beside this one, and its `su3.sh` accepts the same command names. A printed
`git checkout -- isa/ibm_kingston` run in round 1's folder restores nothing here (on 16 December
2026, between about 15:26 and 15:53 UTC, AI agents each ran it in a clone of round 1's commit
2300201, which holds no such folder; each that reported it got `error: pathspec
'isa/ibm_kingston' did not match any file(s) known to git`, with exit status 1). So type every
printed `bash su3.sh` command with the full path to
round 2's `su3.sh`, as this document does, and before a printed git command check with `pwd` that
the window stands in the round 2 folder.

* **`REFUSED` from a submit command**: nothing was sent. The message names the check that stopped
  it (the gate, the plan, the time left, a variable in the environment, a pre-flight check, a
  lock, files that differ from those of the folder's first job, a selection that does not agree
  with Stage 0's stored counts).
* **`REFUSED: no backend and lines are recorded in this folder, so nothing was sent: run bash
  su3.sh lines --backend NAME first`** from a submit command: in a folder where `lines
  --backend` was never run it means what it says. In a run folder where a job was sent before,
  it means that the folder's session file is lost or has lost its content: do not follow that advice; run no
  command in that folder and show Claude ("Run folders and backups", under "The run").
* **A traceback from `lines --backend` whose last line begins `ERROR:
  qiskit.providers.exceptions.QiskitBackendNotFoundError: 'No backend matches the criteria.`**:
  the service's list of backends for your instance holds no backend of that name. The command
  stopped before the plan line and the ranking: nothing was recorded and nothing was sent. This
  happened on 16 December 2026 with `ibm_marrakesh` (step 5). Show it to Claude before anything
  else.
* **A qubit of a selected line reported faulty** at the checks before "yes" (Stages 1 and 2):
  nothing was sent, and no other line takes its place. Show Claude. If the stage cannot be sent
  within its 7 days, round 2 has ended (pre-registration, Section 3).
* **`REFUSED by the service`** or **`by the client before sending`**: the request itself was
  refused, the account's job list showed no job, and the refusal is recorded. The pre-registered
  second way is the same command with `--sampler fallback` (it leaves out the idle controls,
  prepares the job for some minutes on this laptop and, for Stage 1, sends about 50 MB). If that
  is refused too, stop.

  At Stage 0 only, and only with Claude, there is one more way while no Stage 0 job exists: a new
  export and a new adoption (pre-registration, Section 3). It is meant for a request that the
  service refuses because the stored export no longer fits the backend. A refused submission
  does not stop `export-isa --backend` (step 6 says what does). The order below was walked by an
  AI agent with a stand-in for the service, not with IBM, as far as the validation of Stage 0 in
  the new folder; `pin-instance` and the independent check of the export were not run in that
  walk. `day2` stands for a new folder name of your choice, without spaces; do not create the
  folder yourself.

  1. Move the folder `isa/ibm_kingston` out of the package (Claude gives you the command). This
     comes first: while that folder is in place, `lines --backend` does not rank again, and
     `export-isa --backend` ends `REFUSED: ... already holds an export; a pinned export is never
     rewritten (move it away first if it was never pinned)`.
  2. `pin-instance --workdir hardware_run/day2` (one hidden prompt, the CRN), as in step 4.
  3. `lines --backend ibm_kingston --workdir hardware_run/day2`: it ranks afresh. Because the
     text is still adopted, it prints the two git commands for the record of this look (step 8,
     "A look after adoption"). Run it once. If it must be run again in that folder, tell Claude
     first or take another new folder: a second run keeps the folder's `lines.json` as it is and
     writes the new ranking to a dated file, and `predict-passrate --workdir` would read the
     older one.
  4. `export-isa --backend ibm_kingston --workdir hardware_run/day2`, which prints two git
     commands for its record as well; then the independent check of the export, as in step 6.
  5. `predict-passrate --workdir hardware_run/day2`, then `params --isa isa/ibm_kingston`, as
     in steps 6 and 7. The new table lies in `hardware_run/day2/`; the gate does not read a table
     there, so Claude compares it with the new export by hand.
  6. Claude sets line 3 of the pre-registration back to `Status: DRAFT` and renews Section 11:
     the new lines, the new table, every look and export, and both adoptions. Then the text is
     adopted again and committed as in step 8 (`git add -A` commits the records of the looks
     too; in the walk the draft was committed in between as well), and step 9 is gone through
     again for the new text.
  7. `check-prereg --workdir hardware_run/day2` must end with `READY`.
  8. Steps 10 to 14, with `--workdir hardware_run/day2` added to every `su3.sh` command (not to
     the git commands).

  In that walk the Stage 0 result of the new folder read "as pre-registered", with no deviation:
  a submission that the service refused, with no job in the account's list, is not an earlier
  attempt. The first folder is left as it is; do not move or delete it. Its own commands are of
  no use on this path: `lines --backend` without `--workdir` ends `REFUSED: this folder holds a
  Stage 0 refused submission, the files of its first job, so its lines and backend cannot change;
  other lines mean a new folder under hardware_run/`. After the new adoption, `submit-stage0`
  without `--workdir` still ends `REFUSED: the primary sampler's Stage 0 job was refused before
  (recorded) ...`, and with `--sampler fallback` it is refused: if the fallback was refused there
  before, the refusal says that; if not, and the new ranking gave the same lines, it is refused
  because the files are no longer those of that folder's first submission, and that message
  advises restoring the old files with `git checkout`: do not do that here, since the new files
  are the adopted ones (with other lines, the gate refuses it first, with the line that begins
  `this folder records lines`, described below). When the new ranking
  gives other lines than the old one, `check-prereg` without `--workdir` reads `NOT READY` from
  then on, with a line that begins `this folder records lines`: that is the first folder, whose
  lines are no longer those of the export, and it is expected (the last look walked this path
  with a stand-in whose new ranking gave other lines, and the line appeared as described). That
  line ends with the advice to run `lines --backend` in that folder (or to use a folder whose
  lines match); the advice to run it does not apply there, since the command is refused in a
  folder that records a submission. The new folder is the one to use. If `lines --backend` was
  run in the new folder before step 1, do not go on in that folder; tell Claude, and take
  another new folder.
* **`NOT RECORDED`**, **`INTERRUPTED`**, or **`SENT, NOT RECORDED`**: the runner cannot tell
  whether a job exists, or could not write it down. The stage is blocked until you settle it.
  Look at the job list of your account in the browser. If a job of that minute is there, record
  its id (the runner checks it with IBM and asks for a typed yes; if the job's time does not fit
  the submission's, it says so and asks once more), then fetch:

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" resolve-pending --stage K --id JOB_ID
  ```

  Recording an id by hand is a deviation the pre-registration lists: the result of this stage and
  of every later stage is then labelled "NOT as pre-registered". It is still the right step when
  the job is there. If there is no such job, wait several minutes (IBM's list can be slow), look
  again in the browser, and only then say so (it asks for a typed yes; it is recorded):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" resolve-pending --stage K --none
  ```

  Then send the stage again with the same submit command, as the runner says. If `--none`
  refuses because the account's job list shows a job, it names each job with the command that
  records it: run that command if the job is your submission's; otherwise show Claude. If `--none`
  refuses because a job recorded by hand for this submission returned a result that is stored,
  the marker stays and the stage is not sent again in this folder; show Claude.

* **`NOT FETCHED`**: the wait for the job was broken off (for example the network dropped) before
  results came. Run the same `fetch` again later.
* **`ENDED`**: IBM ended the job without results (an error, or a cancellation). Its record is
  kept, and the stage is free again in the same folder: send it again with the same command (for
  Stage 0, on the same six lines and the same pinned files). After a job that ended in an error,
  `--sampler fallback` is also allowed. If you cancelled the job yourself, note why: it goes into
  the report. If the job's id had been recorded by hand with `resolve-pending --id`, the stage
  then carries the deviation "a job id recorded by hand ended without results". Until the stage
  is sent again, `status` still prints `Stage K: nothing sent` on the stage's own line and names
  the ended job on a line below it (`ended without results: job ...`). The two are read together:
  a job was sent, it ended without results, and it may have used processor time.
* **`fetch` says `REFUSED` and that the raw result is kept** (the result came back with fewer
  shots than sent, another number of circuits, other registers, or a record that names a circuit
  on a line twice): the job ran, and the raw result is saved in
  `hardware_run/stageK/raw_result.json`. Such a stage is NO VERDICT (at Stage 0, for all six
  lines, and round 2 ends; at Stage 1, Stage 2 is not sent; at Stage 2, Stage 1's verdict stands
  as its own). `fetch` writes `stageK/result.json` and `result.txt` with that NO VERDICT, and the
  message says that the stage is not sent again in this folder because the job returned a
  result. The result is not fetched again: a second `fetch` is refused. Do step 13
  (`look-again`), as the message says, then show Claude before committing. There is one
  exception: if the job had been recorded by hand with `resolve-pending --id` and came back with
  another number of circuits or other registers, the message says that it was not this
  submission's job, marks the submission as unsettled again (as after an interrupted submission)
  and names what to do next. Follow it, and show Claude: the stage carries that deviation. Its raw
  result stays stored, so `resolve-pending --none` is then refused for that stage (another job in
  the account's list can still be recorded with `--id`); show Claude. From then on the submit
  command and `fetch` of that stage no longer name `--none`. They say that the job recorded by
  hand "was found by fetch not to be its job and returned a result, which is stored, so the
  marker stays and Stage K is closed in this folder unless another job on" the backend "in your
  account's job list, created near" the marker's time, "is this submission's", and they name the
  command that records such a job. If there is none, show that message to Claude.

  After a refused result, `fetch` has recorded no usage for the job. This command still reads
  it (IBM, no processor time):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" usage --stage K
  ```

  It records what the service charged and the service's timestamps of the job, says that the
  result "was refused at the fetch, so Stage K reads NO VERDICT and there is nothing more to
  fetch", and changes nothing else.
* **`REFUSED: Stage K is not sent again in this folder: ...`**: the folder holds a record of a
  Stage K job that returned a result, or result files of a Stage K job, outside the stage's
  job record. A job that returned a result counts, so nothing was sent and the stage is never
  sent again in this folder. Change nothing and show Claude. `status` names such a record in a
  line that begins `a job that returned a result is recorded in this folder's session file as`,
  and for a stage without a job of its own it reads `no Stage K job is recorded here, but a
  record of this folder holds a result of a Stage K job (named below), so Stage K is not sent
  again in this folder`.
* **Any other `REFUSED` from `fetch`** (for example "the Stage K counts were fetched already" or
  "this folder records no Stage K job"; in a second attempt, often a missing `--workdir`):
  nothing was fetched and nothing changed. Check the command; if it is not clear, show Claude.
* **A `WARNING` from `fetch` that the service created the job at another time than this laptop
  recorded**: the laptop's clock may have been wrong when the stage was sent, and every result of
  the folder carries this as a deviation. Send nothing more: check the clock (`timedatectl`) and
  show Claude. If the job was sent with `--sampler fallback` and its id was recorded by hand,
  say also whether the upload was slow: that alone can cause this warning.
* **A second attempt after a result** (after a FAIL of round 2, for example) is a deviation from
  the pre-registration, as in round 1. The runner allows it only in another folder, warns before
  "yes", and labels the result "not the first attempt". Do not start one without talking it
  through first. After a Stage 0 FAIL, round 2 has ended under its pre-registration (Section 3):
  a new Stage 0 is not part of round 2's pre-registered run. It would be reported beside rounds 1
  and 2 as a further attempt, with the count of attempts: its confirmation screen, and its
  results as a deviation, carry the line "round 2 ended at Stage 0 under its pre-registration (...); this is a
  further attempt: Stage 0 attempt n, counting round 1's Stage 0 (job dcemp4torb1c738u539g)".
  That line comes only when the first folder's Stage 0 was validated (`validate`) with a FAIL, or
  its result was refused by `fetch`; the note "not the first attempt" comes in either case.
  After a Stage 1 FAIL, send Stage 2
  from the first folder first (step 12): if a second attempt's Stage 2 is sent before it, the
  first folder's Stage 2 also reads "not the first attempt". Start it in a new folder, never by copying or restoring a run folder. Choose a
  new name without spaces, for example `attempt2`, and do not create the folder yourself. First
  pin the instance for it (one hidden prompt, the CRN):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" pin-instance --workdir hardware_run/attempt2
  ```

  Then the lines (IBM, no processor time; use your backend's name):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" lines --backend ibm_kingston --workdir hardware_run/attempt2
  ```

  Because the text is adopted, this `lines` command prints the two git commands for the record
  of its look (step 8, "A look after adoption"). Run them at once: until that record is
  committed, every submit command is refused, from this folder and from the first one. For the
  same reason do not run this `lines` command while a stage of the first folder is still to be
  sent.

  Then follow steps 10 to 14 again, from Stage 0, adding `--workdir hardware_run/attempt2` to
  every `su3.sh` command (not to the git command of step 14): an `su3.sh` command without it
  acts on the first folder. Do not move or delete the first folder or its session file (git does
  not keep that file): the runner recognises a second attempt only while that file is there.
* **A `WARNING` from `fetch` that a job "was created ... near the" refused submission, not-sent
  submission, cleared marker or ended job of some time, "and no folder under hardware_run/
  records it"**: usually the answer to an earlier submission was lost and IBM's job list showed
  the job only later. The result in this folder is labelled "NOT as pre-registered"; its
  deviation line says that a job was created although the submission was recorded as not sent.
  That earlier job is the one the pre-registration counts, and the runner has no command to
  fetch it. Show Claude: fetching its results would be a separate step that you run yourself,
  and they are then reported beside the labelled result. One exception: if the message names an
  ended job, the job found may instead be other work sent to the backend while that job waited.
  Show Claude in either case.
* **A `WARNING` about a job the package does not record**: the account's job list shows a job on
  this backend that no folder here knows. It is listed with the results as a deviation. Look at
  it in the browser and show Claude. On a confirmation screen the row `WARNING   job list:` can
  also name a job created more than fifteen minutes after this folder's last submission (see
  "The run"): it is listed as information so far, and becomes a deviation of every result of the
  folder, the earlier stages included, if you type yes. Type no and show Claude.
* **A message that the job list could not be read**: that, too, is listed as a deviation until a
  later look succeeds. Try again later; the labels of all stages follow the latest look:

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/su3.sh" look-again
  ```

* **A message that a `__pycache__` folder lies under `code/`** (from the runner), or **`FAILED: a
  __pycache__ folder or a *.pyc file lies under code/, checks/ or tests/ ...`** (from `verify.sh`,
  which then runs no step): it appears when Python was started on the package's files without
  the launcher. Show Claude; what the message names has to be removed before the runner or
  `verify.sh` goes on.
* **`Stage 1 is locked: ...` or `Stage 2 is locked: ...`** (for example "the Stage 0 validation
  records no selection of two candidate lines in the pinned order"): nothing was sent. Show
  Claude. If the message holds the words `Restore it with git`, it is the case of the next
  item.
* **The export is not as it was when a job was sent.** Three messages say so: `REFUSED: a Stage
  0 analysis takes the six candidate lines from the pinned export the job was sent from ...`;
  `REFUSED: a Stage K analysis compares the pubs of its job with the export it was sent from
  (R12), and ...; nothing was analysed and nothing was written` (it may name the job of an
  earlier stage in place of "its job"); and `Stage K is locked: the pubs of the Stage J job
  cannot be compared with the export it was sent from: ...`. A file in `isa/ibm_kingston` is
  missing or changed. Nothing was analysed, sent or written. Each of these messages goes on
  `Restore it with git (git checkout -- isa/ibm_kingston; bash su3.sh check-prereg lists the
  files that differ from their committed versions), then run this command again`. The git
  command works as printed. Whatever the message says, `check-prereg` does not list the export's
  files one by one: for the export it prints one problem line when the export does not read back
  as pinned, and `git status -- isa/ibm_kingston` lists the files that differ from their
  committed versions. Show Claude before you run that git command, and change nothing else. Once
  the export is back as it was committed in step 8, the same command runs.
* **`validate: this run computed Stage 0 ...; it is NOT recorded`** (and, when no file was
  written, "and nothing was written"): a record of Stage 0 already stands (from an earlier
  `validate`), or files changed after Stage 0 was sent, so this run opens and selects nothing; the
  screen then names the record that stands and its two lines. Show Claude.
* **`Stage K: this run computed ...; NOTHING WAS WRITTEN: ...`**: a record of that analysis
  already stands, so this run changed no result file; the message names the record that stands.
  Show Claude if you did not expect it.
* **`REFUSED: ..., so the export of the pinned lines cannot be made again: ...`**: a folder under
  `hardware_run/` holds a Stage 0 job that was sent or may have been sent, and the export never
  changes after that. The message begins with what each such folder holds: a Stage 0 job, a
  pending submission that was never recorded as sent, a record with a job id or with a result,
  a job that the account's job list showed near a recorded Stage 0 submission (one that was
  refused, not sent, cleared or ended) and that no folder records, or a session file that cannot
  be read. The message words every such job as one "near a Stage 0 submission that was recorded
  as not sent", also when the submission near it was a refused one, a cleared marker or a job
  that ended; the refusal itself is right in each case. Nothing was exported. If
  `isa/ibm_kingston` was moved or changed, the message names the git command that restores
  it. Show Claude.
* **`check-prereg` or a submit command names a record of a look** (a file in
  `hardware_run/looks/`). Nothing was sent. When the record is one that another folder's session
  file lists, its name is followed by `(listed by the session file of hardware_run/<folder>)`.
  The messages:
  - `..., a look made after adoption, is not committed (...): every record of a look is committed
    before a submission. In the package folder, run: git add -- ... and then: git commit -m
    "Round 2: the record of a look made after adoption" -- ...`: run the two git commands it
    names, in the round 2 folder, then the same command again (step 8, "A look after adoption").
    This is the only one of these that you settle yourself.
  - `..., a look made after adoption, is not as it was committed (...): restore it with git
    checkout -- ..., or show this to Claude`, or `the record of a look, ..., is gone: the record of
    the looks is append-only (restore it with git checkout -- ..., or show this to Claude)`: a
    record was changed or deleted after it was committed. Show Claude before you run the git
    command.
  - `the record of a look, ..., is gone: the record of the looks is append-only, and this record
    was lost before it was committed, so git cannot restore it. Show this to Claude`: no command
    puts it back, and nothing can be sent from any folder meanwhile. Show Claude.
  - `the record of a look, ..., was changed after it was written: ...`, or `..., a look made before
    adoption, is not committed with the adopted text (...)`: show Claude.
  - `...: it is not a record the runner writes; hardware_run/looks/ holds only the records of the
    looks`: a file that is not a record lies in that folder (a backup copy made by an editor, for
    example). Show Claude; it has to be moved out of that folder.
* **`the session file of hardware_run/<folder> says that it is a rehearsal (local), and the runner
  never writes a rehearsal under hardware_run/ ...`** (from `check-prereg` or a submit command): a
  folder under `hardware_run/` holds the session file of a rehearsal. While it lies there it
  counts as a device session, and nothing is sent from any folder. Show Claude before anything
  is moved.
* **`hardware_run/passrate_pairs.json, the table that Section 11 quotes, was computed from a
  hardware_run/lines.json with sha256 ...`** (from `check-prereg` or a submit command, once the
  text is adopted): the table of step 6 no longer belongs to `hardware_run/lines.json`. The
  message names the way back: line 3 of the pre-registration back to `Status: DRAFT`, then
  `predict-passrate`, the new table into Section 11, and the text adopted again, with both
  adoptions recorded in Section 11. It is done with Claude. `predict-passrate` alone is refused
  while the text is adopted, and its message names the same way back.
* **`status` shows `Stage 0 analysis: ... (final); not validated: run bash su3.sh validate`**:
  Stage 0 was analysed with `analyze-stage0` and `validate` has not been run. Run `validate`
  (step 10); Stage 1 stays locked until then.
* **Anything else, or any message you do not expect**: stop and show it to Claude.

## What round 1's job showed, and what has never been tested

Round 1's Stage 0 (12 December 2026, on ibm_marrakesh) is the only job the runner has sent. It
showed that the plan reads open, that the instance check passes, that the service accepted gate
randomisation and idle pulses around a mid-run measurement and returned results, that it returned
exactly the shots sent, and that a Stage 0 on two lines was charged 12 s against an estimate of
13.2 s. It also showed that a qubit can read far worse in a job than its calibration said.

What only a real job of round 2 can show: how the service charges a Stage 0 of 96 circuits, and
Stages 1 and 2 (never sent in any round); whether the service accepts gate randomisation and idle
pulses around a mid-run measurement on ibm_kingston, and returns the shots sent there (round 1's
job showed both on ibm_marrakesh only); how quickly a new job appears in the job list; how the
fallback sampler behaves at full size. See `DECISIONS.md`, part C.
