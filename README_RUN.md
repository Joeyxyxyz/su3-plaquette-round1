# Running round 1 on IBM hardware: Joey's steps

Nothing in this folder has been run on a device. Every step that contacts IBM is yours. The
commands marked **IBM** below use the key saved on this laptop; those that save an account, send
a job or settle an interrupted submission ask for the key, the instance or a typed "yes", and
refuse piped input. Claude does not run them and never sees the key or the instance identifier.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand. A run says how this device handles these circuits; it says nothing about a mass gap.
Everything here was written and checked by AI agents; no person has reviewed it.

Each command below is one line and can be run from any folder; run one command at a time (a
`fetch` that is still waiting in another terminal is a command that is running). If
the drive appears under another name, replace `/run/media/joeyxyxyz/Seagate Portable Drive` in
each command by its new path; the launcher finds its Python by itself, as long as the SU(2)
round's folder `su2hq_round1` still lies beside this package's folder. Type the commands in a
plain terminal of your own, with no proxy, IBM, LD_ or OPENSSL_ variables set (a conda or CUDA shell often sets
LD_LIBRARY_PATH); the runner refuses otherwise, for the analyses too, and says which. Always start
the runner through `su3.sh`, as below: the locks and labels hold for commands started that way,
with the launcher as committed, and not for a changed launcher or another program.

## Before any data

**Step 1. Read and decide.** Read `preregistration/PREREGISTRATION_su3_round1.md` (the draft) and
`DECISIONS.md`, part B. Anything you want changed in the rule, the shots or the tolerances must be
changed in the code first (tell Claude), because the parameter file is written by the code.

**Step 2. Check the package offline** (about three quarters of an hour on an idle laptop, an
hour or more on a busy one; contacts nothing; must end with `OK`):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/verify.sh"
```

A run that is still going at 00:00 UTC (4 pm Pacific standard time) is best avoided: not every
test has been tried across that hour (`DECISIONS.md`, part C, L15). If it does not end with `OK`,
show Claude its last lines and the time (`date -u`) before anything else.

**Step 3. Make the folder its own git repository.** The runner refuses a real submission unless
the code, the predictions, the stored studies, the parameter file and the pre-registration are
committed here exactly as they are. Either tell Claude "commit the package", or:

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1" && git init && git add -A && git commit -m "SU(3) one-plaquette device test, round 1: package as built"
```

Two answers git may give, and what to do:

* "dubious ownership": run the one command it prints, then repeat the command above.
* "Author identity unknown": git on this laptop has no name and address set. Set them for this
  folder only (put an address of your choice between the quotation marks), then repeat the commit:

  ```bash
  cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1" && git config user.name "Joey Messina" && git config user.email "PUT-AN-ADDRESS-HERE"
  ```

**Step 4 (IBM, no processor time). Account and instance.** If the key saved for the SU(2) round is
still on this laptop, pin the instance only (one hidden prompt, the CRN of your Open-plan
instance):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" pin-instance
```

Otherwise save both (two hidden prompts: the API key, then the CRN). This replaces the default
account entry saved on this laptop:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" save-account
```

The key goes only to IBM's own account file in your home folder. The CRN goes only to the
session file of the run folder (`hardware_run/session.json`, or `hardware_run/<name>/session.json`
for a second attempt), which git ignores; the runner never prints it.

**Step 5 (IBM, no processor time). Lines.** Choose the backend (the draft names none; the SU(2)
round used `ibm_marrakesh`). Replace `ibm_marrakesh` below, here and in every later command, if
you use another.

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" lines --backend ibm_marrakesh
```

It prints four things. Look at each before going on:

* **The plan.** It must read `plan open (pricing free)`. If the runner refuses here because the
  plan reads anything else, stop and show Claude: nothing can be sent until that is settled, and
  it is settled before adoption, at no cost.
* **The time left** on the instance, as the service reports it. The three stages need about 330 s
  with the margin (20 + 215 + 95). If less is left, wait for the window to move.
* **The two lines** of three qubits, ranked from today's calibration.
* **The predicted repeat agreement** of a look on each model qubit. A value marked `*` (below
  0.97) means Stage 0 may switch Stage 1 to its recorded form or drop Stage 2's looked arms; that
  is allowed for in the pre-registration, but you should know it before you start.

**Step 6 (IBM for the first command, no processor time). Export and its two checks.** The
circuits compiled for those lines (a few minutes; every file is loaded back and checked):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" export-isa --backend ibm_marrakesh
```

From here on the lines are fixed by the export: running `lines` again records the same lines and
the day's calibration, and does not rank again. After adoption it writes the day's calibration to
a dated file, `hardware_run/lines-<date and time>.json` (commit it with the results in step 12),
and leaves `lines.json` as committed; that day's pass rates are then given by the
`predict-passrate --lines …` command it prints. Once Stage 0 has been sent from a folder, `lines`
is refused there. (To rank afresh on another day, before adoption, the folder `isa/ibm_marrakesh` must first
be moved away; tell Claude.)

Then, offline, the second and separately written check of the exported files (a few seconds;
its last line must end with `PASS`):

```bash
"/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/checks/export_independent.py" "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1" ibm_marrakesh
```

Then, offline, how often a device with exactly today's calibration numbers would pass each stage
(about two minutes):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" predict-passrate
```

It prints the pass probability of Stage 1 (looked form and recorded form) and of Stage 2, each
for two ways of modelling the readout errors. Hold the lower of the two against decision B3 in
`DECISIONS.md`. On the stored snapshots these figures are about 0.96 for Stage 1 and 0.97 for
Stage 2. If they are well below that for the real lines, a FAIL is likely even if the device
behaves exactly as its calibration says: decide before adopting whether to go on, to loosen the
tolerance (a code change), or to wait for a better day. A real device also has errors this
simulation leaves out. If it refuses because the calibration lacks a number, show Claude.

**Step 7. The parameter file** that pins the export:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" params --isa isa/ibm_marrakesh
```

It prints a block of lines from `BEGIN PARAMETER BLOCK` to `END PARAMETER BLOCK` (also saved as
`preregistration/parameter_block.txt`) and, on its last line, one line beginning
`parameters_su3_round1.json sha256:`.

**Step 8. Adopt.** Two things first. If any job was sent to this backend from this account since
00:00 UTC today, adopt tomorrow: from the adoption date on, the runner lists every job on this
backend that it does not know as a deviation. And check, on the network you will use for the
run, that this laptop's clock is right (`timedatectl` must show "System clock synchronized:
yes"); the runner's checks of IBM's job list rely on it. Keep the laptop on a network that allows
network time during the run.

In `preregistration/PREREGISTRATION_su3_round1.md`, Section 11, make four replacements (Claude
can make them if you paste what steps 6 and 7 printed):

1. the line that begins `parameters_su3_round1.json sha256:`, by the last line step 7 printed;
2. everything from the line `BEGIN PARAMETER BLOCK` to the line `END PARAMETER BLOCK`, by the
   block step 7 printed;
3. the paragraph that begins "Backend: none yet", by the backend's name and the two lines;
4. the words "not yet computed", by the pass probabilities step 6 printed.

Read the whole file once more; the block now states every number the rules use. Then replace
line 3, `Status: DRAFT`, with the line below, starting at the left margin (no spaces before it),
with today's date in UTC and a name without < or >:

    Status: ADOPTED 2026-12-DD by Joey Messina

The date in UTC can differ from the date on your clock; this prints it:

```bash
date -u +%F
```

and commit everything:

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1" && git add -A && git commit -m "Adopt the pre-registration of round 1" && git status --short
```

`git status --short` must print nothing. Then check the gate (contacts nothing; must end with
`READY`):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" check-prereg
```

After adoption nothing in `code/`, `predictions/`, the stored study files the pre-registration
quotes, the launcher `su3.sh`, the parameter file or the pre-registration may change; the runner
checks all of them again at every submission, and every stage of the run must be sent under the
same files. Stage 0 is to be sent within 14 days of the adoption date.

From 00:00 UTC of the adoption date until you have committed the results in step 12, send no
other jobs to this backend from this account, through any of its instances, and use only the
pinned instance for the run. At every submission and every fetch the runner compares the
account's job list with its own records, and a job it does not know is listed with the results
as a deviation. This can last four weeks or more (`DECISIONS.md`, B9).

## The run

Each submission first runs the library's own checks on the job, then shows the backend, the
lines, the number of circuits and shots, the estimated processor time, the plan, whether this
laptop's clock is synchronised, the time left, the age of the adoption or of the stage before,
the day's calibration, the job list and the size of the request, and waits for you to type `yes`.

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
  2, under the line `Stage 0 usage`): see step 9. This one does not change the label.

Two rows that begin with NOTE also need a stop:

* `NOTE      not the first attempt of Stage ...`: if you are not knowingly making a second
  attempt, type no and show Claude (a copy of a run folder left inside `hardware_run/` can cause
  it).
* `NOTE      this stage is sent late ...`: type no and show Claude. Under the pre-registration
  (Section 3) the round has ended when a stage is not sent within its limit of days, and a stage
  sent late reads "NOT as pre-registered".

The runner sends only if the plan reads "open" and, when the service gives the time left, that
time covers 1.5 times the estimate; when the time left cannot be read, the screen says so and
the submission goes ahead. On the free plan the queue can take hours. `fetch` waits until the
job has finished; you may stop it with Ctrl-C (it prints "interrupted" and records no counts)
and run the same `fetch` later.

**Run folders and backups.** Never move or delete a run folder (`hardware_run/`, or a folder
inside it) or its session file before the report is written. If you make a backup copy of a run
folder, keep it outside this package's folder, for example on another drive: inside
`hardware_run/` the runner would take it for another run, and anywhere else in the package it
would be committed with the results in step 12. Never run a command on a backup, and never copy
a backup back over a run folder; show Claude instead.

**Step 9 (IBM, about 13 s of processor time). Stage 0.**

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" submit-stage0
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" fetch --stage 0
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" validate
```

`validate` prints Stage 0's verdict and what it fixes for the later stages (Section 4 of the
pre-registration). If it is not a PASS, stop: Stages 1 and 2 stay locked. If it reads "PASS (NOT
as pre-registered)", show Claude the deviations it lists before sending Stage 1. If `fetch` said the
usage reads 0, the service had not finished counting; read it again a little later:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" usage --stage 0
```

The Stage 1 screen shows Stage 0's recorded usage beside its 13 s estimate. If Stage 0 cost much
more than estimated, the estimates for Stages 1 and 2 (143 s and 64 s) may be too low by a
similar factor: stop and decide before typing yes. Each later stage is to be sent within 7 days
of fetching the one before.

**Step 10 (IBM, about 143 s). Stage 1.**

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" submit-stage1
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" fetch --stage 1
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" analyze-stage1
```

The verdict is in `hardware_run/stage1/result.txt`. A FAIL is a result: it is not run again
under this pre-registration. Stage 2 is sent next whether Stage 1 reads PASS or FAIL (your
decision of 11 December 2026), within 7 days of `fetch --stage 1`; each stage keeps its own
verdict, and a Stage 2 PASS does not change a Stage 1 FAIL. After a Stage 1 FAIL, send Stage 2
from this folder (step 11) before anything else; do not start a second attempt instead. If
Stage 1 reads NO VERDICT, stop: Stage 2 stays locked; show Claude.

**Step 11 (IBM, about 64 s; after a Stage 1 PASS or FAIL). Stage 2.**

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" submit-stage2
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" fetch --stage 2
```

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" analyze-stage2
```

**Step 12 (IBM, no processor time). A last look, then keep the evidence.** First let the runner
compare the account's job list with its records once more; the labels of all stages follow this
last look:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" look-again
```

If it says the job list could not be read, run it again later, before committing. If it, or a
`fetch` before it, lists jobs "as information", copy that line for Claude: such jobs are not
deviations, and a stage's result files list them only if the job list had shown them when that
stage was analysed or when its label was last rewritten. Then commit the results (the session
file stays out by itself):

```bash
cd "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1" && git add -A && git commit -m "Round 1: results as fetched and analysed"
```

Then tell Claude; the report is written from `hardware_run/stage*/result.json` and names every
deviation the runner recorded. Do not edit anything under `code/` or `predictions/` before the
results are analysed and committed: an analysis made after such a change is written to separate
`result.changed-…` files, is labelled "NOT as pre-registered", and unlocks nothing.

## If something goes wrong

What the first word of the message means, and what to do. When a message names a command to run
next, it is one of the runner's commands: type it after
`bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh"`,
as in the examples above. K is the stage's number.

* **`REFUSED` from a submit command**: nothing was sent. The message names the check that stopped
  it (the gate, the plan, the time left, a variable in the environment, a pre-flight check, a
  lock, files that differ from those of the folder's first job).
* **`REFUSED by the service`** or **`by the client before sending`**: the request itself was
  refused, the account's job list showed no job, and the refusal is recorded. The pre-registered
  second way is the same command with `--sampler fallback` (it leaves out the idle controls,
  prepares the job for some minutes on this laptop and, for Stage 1, sends about 50 MB). If that
  is refused too, stop.
* **`NOT RECORDED`**, **`INTERRUPTED`**, or **`SENT, NOT RECORDED`**: the runner cannot tell
  whether a job exists, or could not write it down. The stage is blocked until you settle it.
  Look at the job list of your account in the browser. If a job of that minute is there, record
  its id (the runner checks it with IBM and asks for a typed yes; if the job's time does not fit
  the submission's, it says so and asks once more), then fetch:

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" resolve-pending --stage K --id JOB_ID
  ```

  Recording an id by hand is a deviation the pre-registration lists: the result of this stage and
  of every later stage is then labelled "NOT as pre-registered". It is still the right step when
  the job is there. If there is no such job, wait several minutes (IBM's list can be slow), look
  again in the browser, and only then say so (it asks for a typed yes; it is recorded):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" resolve-pending --stage K --none
  ```

  Then send the stage again with the same submit command, as the runner says. If `--none`
  refuses because the account's job list shows a job, it names each job with the command that
  records it: run that command if the job is your submission's; otherwise show Claude.

* **`NOT FETCHED`**: the wait for the job was broken off (for example the network dropped) before
  results came. Run the same `fetch` again later.
* **`ENDED`**: IBM ended the job without results (an error, or a cancellation). Its record is
  kept, and the stage is free again in the same folder: send it again with the same command.
  After a job that ended in an error, `--sampler fallback` is also allowed. If you cancelled the
  job yourself, note why: it goes into the report. If the job's id had been recorded by hand with
  `resolve-pending --id`, the stage then carries the deviation "a job id recorded by hand ended
  without results".
* **`fetch` says `REFUSED` and that the raw result is kept** (the result came back with fewer
  shots than sent, another number of circuits, or other registers): the job ran, and the raw
  result is saved in `hardware_run/stageK/raw_result.json`. Stop and show Claude; do not run
  `fetch` again first, even though the message allows it. Such a stage is NO VERDICT, with one
  exception: if the job had been recorded by hand with `resolve-pending --id` and came back with
  another number of circuits or other registers, the message says that it was not this
  submission's job, marks the submission as unsettled again (as after an interrupted submission)
  and names what to do next. Follow it, and show Claude: the stage carries that deviation.
* **Any other `REFUSED` from `fetch`** (for example "the Stage K counts were fetched already" or
  "this folder records no Stage K job"; in a second attempt, often a missing `--workdir`):
  nothing was fetched and nothing changed. Check the command; if it is not clear, show Claude.
* **A `WARNING` from `fetch` that the service created the job at another time than this laptop
  recorded**: the laptop's clock may have been wrong when the stage was sent, and every result of
  the folder carries this as a deviation. Send nothing more: check the clock (`timedatectl`) and
  show Claude. If the job was sent with `--sampler fallback` and its id was recorded by hand,
  say also whether the upload was slow: that alone can cause this warning.
* **A second attempt after a result** (after a FAIL, for example) is a deviation from the
  pre-registration. The runner allows it only in another folder, warns before "yes", and labels
  the result "not the first attempt". Do not start one without talking it through first. After a
  Stage 1 FAIL, send Stage 2 from the first folder first (step 11): if a second attempt's Stage 2
  is sent before it, the first folder's Stage 2 also reads "not the first attempt". Start
  it in a new folder, never by copying or restoring a run folder. Choose a new name without
  spaces, for example `attempt2`, and do not create the folder yourself. First pin the instance
  for it (one hidden prompt, the CRN):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" pin-instance --workdir hardware_run/attempt2
  ```

  Then the lines (IBM, no processor time; use your backend's name):

  ```bash
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" lines --backend ibm_marrakesh --workdir hardware_run/attempt2
  ```

  Then follow steps 9 to 12 again, from Stage 0, adding `--workdir hardware_run/attempt2` to
  every `su3.sh` command (not to the git command of step 12): an `su3.sh` command without it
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
  bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/su3.sh" look-again
  ```

* **A message that a `__pycache__` folder lies under `code/`**: it appears when the runner was
  started without the launcher. Show Claude; the folder has to be removed before the runner goes
  on.
* **Anything else, or any message you do not expect**: stop and show it to Claude.

## What has never been tested

The runner has met only a stand-in for the service (tests) and the library's local mode. Step 5
shows the plan and the time left before anything is adopted. What only a real job can show: how
the service treats gate randomisation and idle pulses around a mid-run measurement, how it counts
processor time for these jobs, and how quickly a new job appears in the job list. Stage 0 is
built to find these for about 13 s. See `DECISIONS.md`, part C.
