# SU(3) one-plaquette device test, round 2

**Round 2 is a new attempt after round 1.** Round 1 ended at Stage 0 on 12 December 2026: FAIL
(as pre-registered), job dcemp4torb1c738u539g on IBM's ibm_marrakesh; its Stages 1 and 2 were not
sent. On round 1's line B, physical qubit 6 was put in state 1 and then read as 0 in 30.5% of runs
(measured in the job's own calibration circuits), against a limit of 5%. Round 1's folder,
`su3_plaquette_round1`, is its record; round 1's files are also kept unchanged in this folder under
`round1_record/`. Round 2 keeps round 1's circuits, predictions, scored numbers, tolerances and
rules, and changes one thing: Stage 0 checks six candidate lines of three qubits in one job, and a
rule fixed before any data says which two lines Stages 1 and 2 use (the first two, in rank order,
that pass round 1's Stage 0 rule on their own). This makes Stages 1 and 2 far likelier to be sent,
and a reported PASS likelier, without saying anything better about the device: the
pre-registration of round 2 says how a PASS is read (its Section 1). Every result of round 2 is
labelled as a new attempt after round 1's FAIL and is reported beside it.

The text below the line is round 1's, with the few lines that round 2 changes brought up to date.

---


A pre-registration package for a small experiment on an IBM Heron processor: one SU(3) plaquette,
"looked at" (measured in the middle of the circuit) against not looked at. Built on 2 December
2026 by Claude AI agents under Joey Messina's direction, after his "Yes, build it", and attacked
by further agents of the same kind in two review rounds and six further passes (numbered 3 to
8); the fixes are sections 11 to 17 of `SPEC.md`. Every pass found something. The seventh
(8 December) found that the round before it had made two rules worse, so that a result could
read "as pre-registered" after a single slip; section 17 repairs them. The eighth checked that
repair. It found smaller problems, and for a user who follows `README_RUN.md` it found no way
to a wrongly favourable label: none that needs one slip, and none that needs two among the
cases it tried. It used a stand-in for IBM's service, not the real one. That was round 1's
package and round 1's `README_RUN.md`; round 2's changes have not been through those passes, and
their checks are listed in the pre-registration of round 2, Section 13. After it, the tests were
changed in two places and the documents were corrected and checked again (`DECISIONS.md`, A25).
The limits that remain are in `DECISIONS.md`, part C. On 11 December Joey decided that Stage 2 is
sent after a Stage 1 FAIL as well; that change (section 18 of `SPEC.md`) was built afterwards by
a further agent of the same kind, and none of the earlier passes saw it.

**One job has been run on a device: round 1's Stage 0** (12 December 2026, FAIL as pre-registered).
Nothing has been run under round 2's text. The package is classical work: models, circuits, exact
predictions, a noisy rehearsal, the rules, and a runner whose every IBM step is Joey's own.

**Every arm is a device test.** The outcome of every circuit on a perfect device is fixed by the
circuit and was computed beforehand. A run would say how one device handles these circuits. It
would say nothing about a Yang–Mills mass gap, confinement, SU(3) gauge theory, or the Lean library;
no run of this size bears on those.

## What to read

| file | what it is |
|---|---|
| `preregistration/PREREGISTRATION_su3_round2.md` | the rules of round 2 (line 3 of the file says whether it is a DRAFT or ADOPTED) |
| `README_RUN.md` | Joey's steps for round 2, one command per step |
| `DECISIONS.md` | what was decided and why; part D is round 2; part C, what is untested and the known limits |
| `SPEC.md` | the binding build specification (sections 1 to 9; amendments in sections 10 to 18; round 2 in section 19) |
| `round1_record/` | round 1's adopted pre-registration, parameter file, export and Stage 0 results, unchanged |
| `../../yang-mills/qpu-2026-12-01/SU3_QPU_DESIGN.md` | the design note: the physics, the reasons, the limits |

## The experiment in a few lines

* **Stage 0** (16 circuits on each of six candidate lines in round 2): does every bit land where
  the analysis expects it, and how good is a mid-run measurement on the model qubits of each
  candidate line? Its outcome fixes, by rules written in advance, which two lines Stages 1 and 2
  use and how they are run.
* **Stage 1** (101 circuits, two qubits): the lowest state of one SU(3) plaquette without charges,
  cut down to four loop states (1, 3, 6, 8). Looked at or not, then a computed evolution applied
  for a set time (or real steps), then read. Scored: 32 numbers; rule: every one within 0.050 of
  its exact value.
* **Stage 2** (44 circuits, two qubits): a fixed quark-type charge and its opposite at opposite
  corners; the flux line on one path, the other, or both. A look asks "which path"; afterwards
  the chance of the other path rises and falls. Scored: 16 numbers; rule: every one within 0.040.
  Sent after Stage 1 whether Stage 1 passed or failed (Joey's decision of 11 December 2026), so
  that it gets its own verdict; not sent after a Stage 1 that reads NO VERDICT. There is no
  overall PASS.

Cost by the formula recorded in the SU(2) round, for round 2: about 243 s of processor time for
676,000 shots (Stage 0 on six lines about 36 s); the runner requires 368.1 s left before Stage 0
(one and a half times the whole round with Stage 1 in its recorded form). Round 1's Stage 0 on
two lines was charged 12 s.

## What the classical work found

* Against larger exact models of the same plaquette, the cut-down models' lowest energies agree
  to 2 × 10⁻⁴ or better. The predicted readings differ by up to 0.010 in most runs, by up to 0.065
  in the 9% of Stage 1 runs at g² = 1 where the look finds quark-type flux, and by up to 0.032 in
  Stage 2 at g² = 1.5. Exact models of two plaquettes showed that keeping only the flux types 1,
  3 and 3bar on each link gives the wrong sign for the correlation between neighbouring
  plaquettes (design note, section 7); that is why the experiment is one plaquette.
* In simulation with the errors of three stored device snapshots, a faithful device passes Stage 1
  about 96% of the time and Stage 2 about 97%. A device with every rotation 10% short, or one
  running the Z3 twin, always fails. A device whose errors are 1.5 times the snapshot's still
  passes Stage 1 about 87% of the time: the rules do not detect a moderately worse device.
* Fitted to one stage alone, a Z3 theory with two free couplings matches SU(3) within 0.0004 to
  0.032. Fitted to both stages at g² = 1.5, the closest one found on the range searched is 0.077
  away (closer ones exist on wider ranges, and most of the difference comes from the step-by-step
  arms). A Z3 theory with one more coupling matches both within 0.011. So this comparison never
  has a verdict.
* What the cut-down models discard is reported by `checks/thrown_away.py`.

## Checking the package

One offline command (more than an hour and a half on this laptop, more than three hours on a busy
one; no network, no account). It writes its temporary files under the folder that TMPDIR names,
or else under /tmp, which can lie on another drive than the package. Where it has been run to the
end is said in `SPEC.md`, 19.6:

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round2/verify.sh"
```

Before Joey's run of 15 December 2026, no full run had been made in the package folder on the
Seagate. The main session's three full runs were made in clones in the home folder (ext4, a path
without spaces), with TMPDIR set to a scratch folder beside the clone and with no terminal attached.
The agents of the build worked in clones in the home folder too; how their temporary folders were
set is not recorded, but a run in which `tests/test_round2.py` passed had its temporary folder on
the clone's own drive. Three of the times measured on earlier commits: before the fixes of attack
round 1, which added twelve cases to the longest test file, 97 minutes on 12 December 2026 on a
quiet laptop, of which the test files took 78, and 190 minutes in one run on a busy laptop; on the
commit before the fixes of check round 2, about 198 minutes (3 h 17 min 46 s, of which the test
files took about 169 minutes) on 15 December 2026 (UTC), while other agent work ran on the laptop.
The fixes of check round 2 added eleven more cases to the longest test file. The main session's two
final runs, both on 15 December 2026 (UTC), with the output written to a file: one on a commit with
the tree of 175d093, a commit of the build repository that is not in this folder's history (the same
code and tests as the package first handed over; only documents differ), from 15:09:23 to 17:33:33
(2 h 24 min 10 s, of which the test files took 7,340 s), and one on 5c5a290, the package as first
handed over, from 16:14:12 to 18:18:13 (2 h 04 min 01 s, of which the test files took 6,298 s; 19
test files, 0 failed). Both ended OK. They overlapped from 16:14 to 17:33, and other agent work ran
on the laptop during parts of both. Joey's run of 15 December 2026, started at 18:58 UTC with the
command above typed in a terminal window, in the package folder on the Seagate and with TMPDIR not
set, so that the temporary folders lay in /tmp (held in memory, on another drive), ended `FAILED:
tests/run_all.py`; its test files took 5,298 s. Two cases of `tests/test_round2.py` stopped at `git
clone -q --local`, because with an explicit `--local` git stops when it cannot make a hard link, and
it cannot between two drives. The correction of 15 December 2026 changed those two lines to `git
clone -q --no-hardlinks`, which copies the objects, and changed no file of the runner (`SPEC.md`,
19.6). No full run of the corrected package had been timed in the package folder when this was
written.

Before its first step it stops, with one line that begins `FAILED` and no step run, when a
`__pycache__` folder or a `*.pyc` file lies under `code/`, `checks/` or `tests/`: Python would
read such byte code in place of the source files that the steps compare.

It needs the folder as the git repository with its history (three of its steps and
`tests/test_round2.py` compare with round 1's commit 2300201), so a copy without the `.git`
folder cannot pass. It checks the package as a draft, so it fails once `README_RUN.md`, step 7,
has written the parameter file with the export, and after adoption (read from the test; no full
run has been made in that state).

It runs every test file (each prints its own count, shown only when that file has finished; the
longest, `tests/test_runner_guards.py`, shows nothing for 78 to 91 minutes in the four runs where it
was timed) and the separately written predictions, regenerates the predictions and the export of
each of the three stored snapshots and compares them with the stored files, checks the exported
circuits of every stored snapshot with a second, separately written simulator, re-derives the pass
rates of the pre-registration's table, the rehearsal summaries and the thrown-away check, and
compares the pinned study files with the hashes in the parameter file. For round 2 it also compares,
byte for byte with round 1's commit, round 1's record in `round1_record/`, the five frozen code
files, `predictions/` and round 1's stored studies (these three comparisons also fail when git holds
something that could hide a change: an attributes file, a skip-worktree or assume-unchanged flag on
a file, or a replace ref); compares the parameter file's hashes of the code, the predictions and the
launcher with the files; re-derives the study of the check (`rehearsal/checkstudy/`) and the Stage 0
part of the whole-path rehearsal with planted faults (`rehearsal/faultpath/`); and prints `OK` or
`FAILED`. It does not re-derive the Stage 1 and Stage 2 parts of that rehearsal: it checks that
their stored fields agree with each other and with the Stage 0 part, and `code/su3faultpath.py
verify --full`, which is not part of `verify.sh`, re-derives them. The Z3 searches are pinned by
hash, not recomputed. Do not type in its window while it runs (`README_RUN.md`, step 2).

## Layout

    code/            models, circuits, predictions, analysis, rehearsal, Z3 study, pass rates,
                     the day's calibration and its predicted pass rate, the runner
    checks/          separately written cross-checks (predictions; the exported circuits; what
                     the cut-down throws away)
    tests/           plain-Python tests; tests/run_all.py runs them all
    predictions/     exact outcome probabilities and numbers of every circuit
    isa/             circuits compiled for stored device snapshots (a real backend's go in isa/<name>/)
    rehearsal/       noisy simulations, the Z3 study, the pass-rate study; for round 2 the study of
                     the check of a line (checkstudy/) and the whole-path rehearsal (faultpath/)
    preregistration/ the parameter file and the pre-registration of round 2
    round1_record/   round 1's record, moved here unchanged (verify.sh checks it against round 1's commit)
    env/             the pinned software list (copied from the SU(2) round)
    su3.sh           starts the runner with the pinned Python
    verify.sh        the offline check

The Python environment is the SU(2) round's, used read-only: qiskit 2.6.1, qiskit-aer 0.18.2,
qiskit-ibm-runtime 0.51.0, numpy 2.5.4, scipy 1.18.1.

## Who made this

All of it (design, models, code, tests, checks, rehearsals, documents) was produced by Claude
(Anthropic) AI agents between 1 and 12 December 2026; round 2 was designed and built from 12
December 2026 (the pre-registration of round 2, Section 13). "Independent" or "separately written" means code
written by another AI agent of the same kind without reading the first; it does not mean review by
a person. No person has reviewed the code. No physicist has reviewed it.
