# Decisions: SU(3) one-plaquette device test, rounds 1 and 2

**Round 2.** Parts A to C were written for round 1 and are kept as its record. Part D (12 December
2026) records Joey's answers and the main session's choices for round 2, the new attempt after
round 1's Stage 0 FAIL of 12 December 2026 (job dcemp4torb1c738u539g; Stages 1 and 2 not sent).
Part C was brought up to date on the same day: what round 1's job showed about the service is
added under each item, beside what was unknown before it, and the known limits of round 2 are
added at its end. More known limits of round 2 were added there after attack round 1 (13
December 2026) and after check round 2 (15 December 2026), each under its own heading. Round 2's
binding specification is `SPEC.md`, section 19.

Written 2026-12-02 by the main Claude session, with A21 to A24 added on 2 and 3 December; A25,
the end of A24, B9 and the known limits in part C were written on 2026-12-08; the notes of
11 December under A6, B5 and B6 record the change Joey decided on that day (`SPEC.md`, section 18),
and those of 12 December under B5 and L15 the fixes after its checks (`SPEC.md`, 18.9). Part A records what was decided during the build and why; each of these can still be
changed before the pre-registration is adopted. Part B lists what only Joey can decide. Part C
lists what has never been tested against the real service, and the known limits of the locks and
labels.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand. Nothing here bears on a Yang–Mills mass gap, on confinement or on SU(3) gauge theory.

All of this (design, code, checks, rehearsals, documents and the review rounds) was produced by
Claude AI agents. "Independent" or "separately written" means code written by another AI agent of
the same kind, not review by a person. No physicist has reviewed it.

## Part A. Decided during the build

**A1. Scope.** Joey, 2 December: "Yes, build it." That is the go-ahead for this classical package.
It sets aside, for this build, the handover package's rule "Do not attempt an SU(3) build yet".
It is not approval of any hardware job: adopting the pre-registration and every submission are
Joey's own steps.

**A2. One plaquette only.** Exact models of two plaquettes (up to 773 states) showed that links
cut down to the representations 1, 3 and 3bar give the wrong sign of the correlation between
neighbouring plaquettes and pass a disturbance about ten times too fast. A faithful SU(3) circuit
on today's hardware is therefore one plaquette: four states without charges (Stage 1), three with
a fixed quark-type and antiquark-type charge (Stage 2). Design note, sections 4 and 7.

**A3. What is scored.** Only arms in which the device does more than apply computed gates: a
mid-run measurement (a "look") between two operations, or real step-by-step evolution. Arms with
neither are reported, never scored; in them the device applies at most a preparation and one
compiled operation whose time dependence was computed in advance on a laptop. 32 numbers in
Stage 1, 16 in Stage 2.

**A4. The unused bit pattern of Stage 2** gets the same energy as the state J (`SPEC.md`,
amendment 1). It changes nothing in the three used states and brings a step from 18 two-qubit
gates to 14.

**A5. Shots and tolerances** (`SPEC.md`, amendments 6 and 11.12): 4,000 shots per circuit (2,000
per line); τ1 = 0.050, τ2 = 0.040. They are the smallest tolerances on a 0.005 grid at which a
simulated device with a stored snapshot's errors passes at least 95% of the time on each of three
snapshots. The margin is thin: the estimates carry a sampling error of 0.001 to 0.002, and the
recorded form of Stage 1 comes out at 0.948 on one snapshot. They are not derived from the
physics, and the tolerance and the statement "a faithful device passes" come from the same
simulation.

**A6. Stage 2 only after a Stage 1 PASS.** The runner enforces it. The price: even a faithful
device leaves Stage 2 unsent 3 to 5 times in a hundred.

*11 December 2026: replaced by Joey's decision B5 (`SPEC.md`, section 18). Stage 2 is now sent
after a final Stage 1 verdict, PASS or FAIL, and not after a Stage 1 that reads NO VERDICT. The
price above no longer applies; Stage 2's 64 s are spent after a Stage 1 FAIL as well.*

**A7. Stage 2 reading times at g² = 1.5** are 6.7, 10.3, 11.8, 18.1, in place of the equally
spaced 3.5, 7, 10.5, 14 (`SPEC.md`, amendment 5). With equally spaced times a faster swing looks
the same at every reading. The price: at the later times the three-state model itself is further
from the 18-state model (up to 0.032 at t = 18.1). So these readings follow one SU(3) plaquette
less closely; the device is still scored against the three-state circuit. The times at g² = 2.0
stay equally spaced; no Z3 comparison leans on them.

**A8. Z3.** Two statements, kept apart (`SPEC.md`, amendments 7, 11.9 and 12.12). The twin (the
Z3 theory at the same couplings) is excluded by a PASS of either stage: its scored numbers differ
from SU(3)'s by 0.144 in Stage 1 at g² = 1.0 (only 0.012 at g² = 1.5) and by 0.74 and 0.45 in
Stage 2. It has no verdict of its own. Z3 theories with their two couplings free are compared
without a verdict, on the stated range 0 < e ≤ 40, |x| ≤ 15, with every number taken as the
analysis would report it. Fitted to one stage alone, such a theory lies inside the tolerance.
Fitted to both stages at g² = 1.5 together, the closest one found on the range is 0.077 away,
most of it from the step-by-step arms (the first build said 0.098; a reviewer showed that figure
ignored the analysis's own correction of the step arms). It is a search: "not found", not "does
not exist". Wider ranges give closer theories. A Z3 theory with one more coupling matches both
stages within 0.011 and, in a reviewer's simulation, would pass both rules about 96 times in a
hundred. So the comparison rests on one tie (the same plaquette coupling with and without the
charges) and holds on the stated range only.

**A9. A requirement withdrawn.** The design asked that a device whose mid-run read is twice as bad
"must mostly fail". It does not: the job's own calibration absorbs it (`SPEC.md`, amendment 8).
Stage 0's repeat agreement is the number that shows a poor look.

**A10. Which sampler.** First the sampler the SU(2) round used (`SamplerV2`; marked deprecated
since version 0.50 of the library, working in 0.51.0). The newer client-side sampler is only the
fallback: as installed it cannot build the idle controls with gate randomisation on and cannot
carry any circuit with it off. It could be rehearsed only at 64 shots per circuit, because the
simulator's local mode returns zeros for the later randomised copies of a circuit that has no
two-qubit gate (a fault of the simulator, not of code the service runs). At the real shot count
it prepares the job for some minutes on this laptop and sends about 50 MB.

**A11. Lines by rule, not at random.** The design note carried over the lesson "qubit placement
randomised". The package instead takes the two best disjoint lines by a fixed rule from the
calibration data and reports the difference between them. A random choice among good lines would
meet the lesson more literally; it was not built.

**A12. Error bars.** A bootstrap over shots, plus the difference between the two lines. The
design note carried over the lesson "error bars that include the variation between randomised
copies"; the package does not meet it, because the sampler returns one pooled set of shots per
circuit. No rule uses the error bars.

**A13. No clipping** in the readout correction (the SU(2) round clipped). Corrected weights may be
slightly negative; clipping would bias numbers near 0 and 1.

**A14. What the cut-down throws away** (Joey's idea of 2 December; `SPEC.md`, amendment 10):
`checks/thrown_away.py` reports, for each cut-down model, the part of H·state that falls outside
the kept states and the bounds it gives. Reported only.

**A15. The six gates of the handover package.** Gate 1 (two classical builds agree): met. Gate 3
(Gauss's law on every state used): by construction. Gate 4 (hardware matches exact references,
witness first): this is what Stages 0 to 2 would test. Gate 2 (entry-gate tool): not run on the
final circuits. Gate 5 (a U(1) or Z2 control that behaves differently): **not met**; the Z3 twin
tests whether the group's numbers are in the circuit, nothing more. Gate 6 (ratios stable across
two couplings and two volumes): not met; one plaquette is one volume.

**A16. Not built.** A stage with a fixed gluon-type charge (design note, Appendix F.4); two
plaquettes on hardware; anything with tens of qubits.

**A17. After the first review, by six further AI agents** (`SPEC.md`, section 11; the six reports are in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-review-1/`). The review found one serious
flaw and several gaps in the safeguards around a run; none in the models, the circuits or the
predictions. What changed:

* *Locks.* A lock is opened only by an analysis made with the files exactly as they were when
  the job was sent. Before, re-analysing a FAIL with edited code and undoing the edit opened
  Stage 2.
* *Attempts.* A later job of a stage in another folder is labelled "not the first attempt". A job
  that IBM ended without results frees the stage in the same folder.
* *Refusals.* Only a refusal of the request itself opens the fallback, and only after the
  account's job list showed no job. A rate limit or a network failure no longer counts against a
  sampler. A marker that nothing explains can be cleared by the user's own word
  (`resolve-pending --none`), which is recorded.
* *Before adoption.* `lines --backend` now shows the plan and the time left and stores the day's
  calibration; `predict-passrate` gives the pass rate that calibration predicts.
* *Before "yes".* The library's own checks run first; the time left must cover 1.5 times the
  estimate.
* *Evidence.* The parameter file pins the stored studies the pre-registration quotes; `verify.sh`
  re-derives them and passes from any location; a second program checks the exported circuits. *15
  December 2026, round 2: for the package as first handed over (5c5a290), not so: two cases of one
  test file failed when the package and its temporary folder lay on different drives (part C, L32).*
* *Secrecy.* More forms of the instance identifier are masked; variables that redirect the
  service are refused; a session file in git is refused.

**A18. Left as they are, and said so** (`SPEC.md`, 11.13). A program that drives a terminal can
type "yes"; the rule that only Joey runs the commands that contact IBM stands against that. Two
terminals answering "yes" in the same fraction of a second could both send. The number of
randomised copies of a circuit stays at the service's default (32 copies of 64 shots); a reviewer
suggested 125 copies of 16 shots to average coherent errors better, which was not adopted because
its effect on processor time is unknown.

**A19. After the second review, by seven further AI agents** (`SPEC.md`, section 12; reports in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-review-2/`). The reviewers confirmed every
number in the documents against the stored data and found, again, faults in the safeguards and
in the wording, none in the models, circuits or predictions. What changed:

* *One more way through a lock.* A folder planted beside a code file was imported in its place
  without changing any recorded hash. Now every file under `code/` is hashed, and an analysis
  refuses unless each module comes from its own file.
* *One set of files per folder.* The pre-registration could be re-adopted with other numbers
  between stages and the later stage still read "as pre-registered". Now every job of a folder
  must be sent under the files of its first job.
* *A moved package.* Records held full paths, so a drive mounted under another name locked the
  next stage. Records are now relative to the package.
* *Markers.* After a failure of unknown kind the runner removed its marker when the job list,
  read once, showed no job; a job the list did not show yet would have been followed by a second
  one. Now the marker stays until Joey settles it, and a job found later is reported.
* *The text and the numbers.* Nothing tied the numbers in the pre-registration's prose to the
  parameter file. Section 11 now carries a parameter block that the runner writes and its gate
  reads back.
* *The checks.* The second check of the export now also looks at delays, gate counts from its own
  table, and stray operations; `verify.sh` re-derives every row of the pass-rate table and checks
  the pinned files; `predict-passrate` refuses when the calibration lacks a number.
* *The wording.* The documents no longer say that a PASS "says" anything about SU(3), state what
  the control arm F is, and define their terms.

**A20. What the locks and labels are for** (`SPEC.md`, 12.17 and 13.2). They guard against
mistakes, and against changes made through the runner's commands or by editing the package's
files, for commands started through the committed launcher `su3.sh`. They are not proof against a
changed launcher, another program, or a person who edits the runner's session file by hand; no
program on this laptop can be. Every attack round so far has found new ways to a wrongly labelled
result; the ones found are closed, and more may exist. The labels are an aid for a careful user,
not a guarantee.

**A21. After the third attack, by one further AI agent** (`SPEC.md`, section 13; report in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-2/attack3.txt`). Every attack of the
first two rounds was refused. Five new routes were found, two of them through ordinary commands
and an unlucky delay. What changed:

* *The locks re-derive the verdict.* Before sending a later stage the runner computes the earlier
  stage's verdict again from the stored counts, so a record written by a changed program opens
  nothing.
* *The launcher is pinned*, and the documents say that a changed launcher or another program is
  outside what the locks can guard.
* *How the lines were chosen is pinned with the export.* Lines chosen by hand used to lose their
  label when `lines` was run again after the export.
* *One look at the whole job list.* At every submission and fetch the runner compares the
  account's jobs on the backend since adoption with its own records in every folder. A job it
  does not know, or a list it could not read, is a deviation. The price: other work on the same
  backend from the same account during the run is listed as unrecorded.
* *The gate reads the block the reader sees.* A block hidden in a comment, or a look-alike decoy
  block, is refused.

**A22. After the fourth pass, by one further AI agent** (`SPEC.md`, section 14; report in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-3/attack4.txt`). This pass was limited
to what can happen to an honest and careful user. Every earlier attack was refused. It found one
remaining route to a wrong label, of the same family as before (the runner read IBM's job list at
a moment when the list might not yet show a job), and three dead ends. What changed: the list is
read after the wait for results, not before; the labels of all stages follow the latest look,
with a last look before the results are committed, while verdicts never change; and
`resolve-pending` can no longer refuse both ways.

**A23. After the fifth pass, by one further AI agent** (`SPEC.md`, section 15; report in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-4/attack5.txt`). Same scope as the
fourth. Every earlier attack was refused. It found one narrow route to a wrong label, which needs
two faults at once (this laptop's clock wrong by hours, and a job that IBM creates although it
answers the request as refused), and smaller faults: a relabelling interrupted between its two
files; a backup copy of a run folder kept inside `hardware_run/` counted as an earlier attempt;
windows without an end; a launcher that named its Python by a full path. What changed: a clock
that differs from the service's by more than five minutes is noticed at fetch and labelled, and
the screen warns when the system does not report its clock as synchronised; files are written
whole or not at all, and a relabelling repairs a result text that disagrees; a copy of a folder
is not an earlier attempt; the looks at the job list end a quarter of an hour after the last
submission; the launcher finds its Python beside the package.

**A24. After the sixth pass, by one further AI agent** (`SPEC.md`, section 16; report in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-5/attack6.txt`). Same scope. Every
earlier attack was refused or labelled. It found no way to a wrong "as pre-registered" label
that needs fewer than two things to go wrong at once. It found two that need two faults and a
slip, and four cases in which a clean run would have been labelled "NOT as pre-registered"; these
came from rules of the round before that were too crude (a clock comparison that mistook a slow
answer for a wrong clock; a look at the job list that reached forward into a later attempt).
Section 16 corrects those rules and adds no new mechanism. It was meant to be the last round of
changes, with a seventh pass that only reports; that did not hold (A25). Up to the sixth pass,
each pass closed the routes of the one before and found narrower ones at the edges of the new
logic; the seventh found wider ones, which the sixth round's own corrections had opened. The
runner grew from about 1,750 lines to about 4,600 on the way to section 16.

**A25. After the seventh and eighth passes, by two further AI agents** (`SPEC.md`, section 17;
reports in `math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-6/attack7.txt` and
`.../package-fix-7/attack8.txt`). The seventh pass, on 8 December, was to report only. It found
that two of section 16's own corrections had made the labels worse. Each had opened a way to a
result that reads "as pre-registered" after one slip of the user, in a case that the code before
section 16 labelled correctly:

* a second attempt started by restoring a backup of the first folder was not labelled "not the
  first attempt";
* a job sent to the backend between two stages (other work, or a stage sent from a second copy
  of the package) was listed as information, not as a deviation.

A third way of the same origin needed two or three slips: a backup kept inside `hardware_run/`
and used by mistake. The scripts of all earlier passes, run again on the section-16 code, showed
nothing else that had got worse (60 scenarios). So the "last round" of A24 was not the last. The
lesson: a round of corrections can itself do harm, and no round is the last before a separate
pass has checked it.

Section 17 repairs the two rules by going back to what the code did before section 16 and
keeping only what the sixth pass's cases need. It adds no lock, label or record. Four texts
changed with it: a job sent between two stages now shows as a WARNING on the next stage's
screen, with what a yes would cost; the clock row says to type no; and the two lines that list a
job created after the fifteen minutes of L3 no longer say that it "cannot be this package's",
but give its creation time.

The eighth pass checked the repair on a copy and changed nothing. Like the fourth to seventh
passes it looked only at what can happen to an honest and careful user, and it used the tests'
stand-in for IBM's service, never the real one. Its verdict: the repair holds, with notes.

* Every changed line of the runner is required by section 17 or is a comment.
* Each route of the seventh pass now ends "NOT as pre-registered".
* In 23 further cases, each run on three versions of the code, the repaired code gives the
  labels of the code before section 16 wherever those were right, corrects five more cases that
  section 16 had got wrong, and keeps section 16's improvement in a case that the older code
  labelled wrongly.
* The stored scripts of the earlier passes end as they did before the repair.
* Following `README_RUN.md` step by step gave correct labels for a clean run, for other work
  sent between two stages, and for a second attempt in a new folder. The walk called the runner
  from a script; it did not type commands at a terminal, and it used `README_RUN.md` as it was
  before the corrections named below.
* For such a user it found no new way to a wrongly favourable label: none with one fault and,
  among the cases it tried, none with two.

What it did find: imprecise sentences in `README_RUN.md` (corrected; the commands for a second
attempt were added); an older message that can take unrelated work for a lost submission (part
C, L6); jobs listed as information that can be missing from the result files (L7); and that the
recognition of a copied run folder was tested for Stages 0 and 1 but not for Stage 2.

**After the eighth pass** the main session changed the test file in two places, and no code. It
added a check for the Stage 2 case just named to an existing test (with folder records made up
for the purpose; it tries the rule by job id only). And it changed a new test that would fail in
the hour after 00:00 UTC; this was found by reading the test and shown with the clock of the
test process moved to 00:20 UTC (`SPEC.md`, 17.6). The eighth pass did not see these changes.

Five further AI agents then checked the final documents, the run instructions, the known limits
and these two test changes against the reports and the code (their reports are in
`.../package-fix-7/final_check/`). They found no fault in the code and judged that the test file
may stand. One finding could have led to a wrong action: the instructions said to keep backups
outside `hardware_run/`, and a backup kept elsewhere inside the package would have been
committed in step 12 together with its session file, which holds the instance identifier. The
instructions now say outside the package, and `.gitignore` now leaves out that file wherever it
lies. Their other findings were sentences that said more, or less, than the evidence, and limits
that were stated too narrowly. These are corrected in the texts as they stand now, with two left
on purpose: the two tests of L15 were not changed, and the description of the changed test still
says "the same for Stage 2", which is more than its check tries (`SPEC.md`, 17.6 and 17.7).

Two more agents then re-read those corrections. They found one instruction to add (a second
NOTE row on the confirmation screen, "this stage is sent late", needs a stop as well) and
sentences to make exact; these are applied, and nobody has re-read that last set (`SPEC.md`,
17.8).

Every one of the eight passes found something, and so did the check after them. What remains is
listed in part C as known limits. The runner now has about 4,700 lines.

## Part B. Joey's decisions before adoption

**B1. Whether to run at all.** If the aim is only the mass gap, no run is needed: no arm bears on
it. A run shows whether the device carries a look inside a small SU(3) circuit; that is all.
*Joey, 8 December 2026: "Park it, for now." No run is planned. B2 to B9 are not decided, the
pre-registration stays a draft, and nothing was sent, committed or published.*

*Joey, 11 December 2026: "Yes, un-park it." The run is planned. His answers to B2 to B9 of the same day are recorded below. Nothing was sent, committed or published on that day.*

*Adopted on 2026-12-12 (UTC). Asked "Adopt the plan today? (Only if no job went to ibm_marrakesh from your account since 4pm yesterday.)", Joey answered "Adopt it". On that word the session wrote the status line of the pre-registration and made the adoption commit. From 00:00 UTC of that date B9 is in force, and Stage 0 is due within 14 days.*

**B2. The backend.** The draft names none. The parameter file must be regenerated for the backend
chosen (`README_RUN.md`, steps 5 to 7), so the choice comes before adoption.

*Joey, 11 December 2026: `ibm_marrakesh` if his account offers it; otherwise the choice is made at step 5, before adoption. 12 December 2026: his account offers it. The lines are A 108, 107, 97 and B 7, 6, 5, ranked on the calibration of 2026-12-12T06:48:40-08:00; a first look the evening before (lines 107, 97, 87 and 53, 54, 55) was set aside before adoption, as the pre-registration's Section 11 says.*

**B3. The Stage 1 tolerance.** As drafted, τ1 = 0.050: a simulated faithful device passes about
96 times in a hundred, one whose errors are all 1.5 times the snapshot's 86 to 93 times, and one
like the snapshot FakeFez 84 times. A real device on the day may be worse than a stored snapshot;
the SU(2) round failed its rule at 0.092 against 0.06. A looser τ1 = 0.065 would let a device with
all errors 1.5 times the snapshot's pass Stage 1 98 to 99 times in a hundred, and one with twice
the two-qubit errors 96 to 99 times. The price: Stage 1 alone would then pass a device running
the closest Z3 theory found about 1 time in 10, against never at 0.050 (Stage 2 would still fail
it), and it would catch a moderately worse device even less often. `predict-passrate`
(`README_RUN.md`, step 6) gives the figure for the real lines on the day; that is the number to
decide on. Either choice is defensible; it must be fixed before any data exist, and a change
means changing the code, writing the parameter file again and rewriting Sections 6, 8 and 9 of
the pre-registration.

*Joey, 11 December 2026: keep τ1 = 0.050. 12 December 2026: `predict-passrate` gave 0.877 (lower figure) for Stage 1 on the first look and 0.932 on the second, against about 0.96 on the stored snapshots; asked whether to go on, to look again or to loosen, Joey looked again the next morning and went on ("so we can look right now this morning and go on"). τ1 stays 0.050.*

**B4. Shots.** 4,000 per circuit costs about 220 s by the formula (330 s with a margin). 8,000
would allow τ1 = 0.040 and τ2 = 0.030 and cost about 423 s (635 s with the margin), more than the
free plan's 600 s if the margin is needed.

*Joey, 11 December 2026: keep 4,000 shots per circuit.*

**B5. Stage 2 after a Stage 1 FAIL.** Drafted: not sent (A6). Not sending saves about 64 s of
processor time on a device that has just missed its tolerance. The price: Stage 2 is lost
whenever Stage 1 fails by chance, 3 to 5 times in a hundred for a faithful device and 7 to 16
times for a moderately worse one. Sending it anyway would give Stage 2 its own verdict, whatever
Stage 1 did. (The question as it was put; Joey's answer follows.)

*Joey, 11 December 2026: "Send it anyway": Stage 2 is to be sent whatever Stage 1's verdict. Built on 11 December 2026 by a further AI agent on a copy (`SPEC.md`, section 18): the setting `stage_locks.stage2_requires_stage1_pass` is now false; the runner sends Stage 2 after a final Stage 1 analysis that reads PASS or FAIL and refuses it after one that reads NO VERDICT; every other lock, label, time limit and marker is as before. The joint comparison with Z3 of Stages 1 and 2 is made, as before, only after a Stage 1 PASS. The tests, `SPEC.md`, the pre-registration (how each pair of verdicts is read is fixed in its Section 6), `README_RUN.md`, `README.md` and A6 now say so. None of the eight passes saw this path. 12 December 2026: three checks of the change (an attack, a review and a reading of the documents, by AI agents on their own copies) found points that a further AI agent then fixed on the builder's copy (`SPEC.md`, 18.9): a line in the head of Stage 2's result saying that its verdict is its own and that there is no overall PASS, exact texts, three new tests (a Stage 1 FAIL that is itself NOT as pre-registered, a Stage 1 NO VERDICT from its counts, the rehearsal's stop rule), and the documents. One further AI agent then checked those fixes on its own copy and found no major fault; the main session decided the points left open and copied the change into this package on 12 December 2026 (`SPEC.md`, 18.10; one new known limit, L16). No person has checked any of it.*

**B6. The lessons not met** (A11, A12) and the gates not met (A15): accept them for this round, or
ask for changes first.

*Joey, 11 December 2026: accept them for round 1, and add one sentence to the pre-registration saying that the entry-gate tool (gate 2) was not run on the final circuits. Done on 11 December 2026: the sentence is in the pre-registration, Section 10, under "Not included in this round".*

**B7. A gluon-type charge stage** (design note, Appendix F.4): a possible later round. Not part of
this one.

*Joey, 11 December 2026, asked whether round 1 as it stands is what he wants to run: "go for full su(3) so yes". Taken as: run round 1 as it stands; the gluon-type stage is not part of it.*

**B8. The git repository and publication.** The runner needs this folder to be its own git
repository with everything committed. Nothing is pushed or published anywhere without Joey's
word.

*Joey, 11 December 2026: "Zenodo and GitHub": he uploads the adopted package to Zenodo before any data and a new version with the results afterwards, and the repository is also pushed to his GitHub; the push needs his go at the time. The git repository and its commits are made by the session on this word, once the B5 and B6 changes are in and checked. Done on 12 December 2026 (UTC): after `verify.sh` had ended OK in place, the session made the repository and the first commit, with the author name "Joey Messina" and his GitHub no-reply address, as he chose that day. This note was written after that check and before the commit. Nothing has been pushed or uploaded.*

**B9. No other work on this backend during the run** (added 2026-12-08). From 00:00 UTC of the
adoption date until the results are committed (step 12), no other job may be sent to this
backend from this account, through any of its instances. A stray job created up to fifteen
minutes after the folder's latest submission makes every result of the run read "NOT as
pre-registered", and so does one sent between two stages once the next stage is sent. Stage 0
is due within 14 days of adoption and each later stage within 7 days of fetching the one before,
and the time each job waits in IBM's queue comes on top, so this can last four weeks or more.
Choose a backend that will not be needed for other work in that time, or adopt only when it can
be kept free. Two more things to settle before adoption: that the laptop's clock is synchronised
on the network to be used (`timedatectl`), and where backup copies will be kept (outside this
package's folder).

*Joey, 11 December 2026: accepted. Backups go to `math/quantum/su3_round1_backups` on the Seagate, outside this package's folder. The laptop's clock was synchronised on that day (`timedatectl`: yes).*

## Part C. Never tested against the real service, and known limits

The runner has met a stand-in for the service (in its tests) and the library's local mode, never
IBM. What each unknown would look like, and what guards it:

*(This was written before round 1's job. On 12 December 2026 the runner contacted the service for
one job, round 1's Stage 0, job dcemp4torb1c738u539g on ibm_marrakesh. What that job showed is
added under each item below, beside the earlier text, which is kept as the record of what was
unknown before it. Nothing about round 1's Stages 1 and 2 has been learnt: they were never sent.
Round 2's three jobs, of 16 December 2026, are in `RESULTS.md`.)*

1. **The plan and the time left.** Read at `lines --backend`, before adoption. If the plan reads
   anything but "open" (the library reports "unknown" when its catalogue lookup fails), the
   runner refuses there and nothing has been spent or adopted. If the service gives no figure for
   the time left, the screen says so and the submission goes ahead.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* the plan read open (free), and the time left read 462 s
   (138 s of 600 s used) before the job. Round 2 adds a check of the whole round before Stage 0
   (`SPEC.md`, 19, R13); it too does nothing when no figure is given.
2. **Gate randomisation and idle pulses around a mid-run measurement on the server.** The
   library's local mode ignores both options, so no rehearsal has exercised them. Stage 0 is the
   first test. A wrong result shows in its two known-answer circuits (then Stages 1 and 2 run with
   gate randomisation off). A job the service ends without results frees the stage; if it ended
   in ERROR or FAILED it also opens the fallback (a cancelled one does not).
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* the service accepted the job with gate
   randomisation on and idle pulses (XY4) on, and returned results; both known-answer circuits
   had the certain outcome as their most frequent one on both lines. That is one job on one day.
   In round 2 the known-answer circuits do not enter the check of a line, and consequence 3
   (randomisation off) is computed on the two selected lines only (`SPEC.md`, 19, R6 and R9;
   Joey's answer O2 in part D).
3. **The instance check.** It reads the service's active instance and a private attribute of the
   backend object; the library's source has both, a real backend has not been asked.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* the check passed against the real service ("the
   service's active instance and the backend's instance equal the pinned one").
4. **The job list.** After a failed submission the runner asks the account's job list whether a
   job exists. Whether a job created a second earlier shows there at once, and whether the
   service's clock and this laptop's agree, is not known. So after a failure of unknown kind the
   marker always stays and Joey's own look, several minutes later (the runner insists on one
   minute at least), decides; and at every fetch
   the runner looks again and reports a job it did not record.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* the submission did not fail, so this path was
   not used. The job's result carries no deviation, so (judged from that) the looks at the job
   list at submission and at fetch were read and showed no job the package does not record. How
   soon a job just created shows in the list is still not known.
5. **How processor time is counted** for a job with mid-run measurements, waits and 32 randomised
   copies per circuit. Guard: Stage 0's recorded usage is shown beside its estimate before
   Stage 1 is confirmed.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* Stage 0 on two lines (32 circuits, 32,000
   shots) was charged 12 s against an estimate of 13.2 s; the execution time recorded was 8.70 s.
   The analysis of round 1's raw result (12 December 2026) read 16 randomised copies of 64 shots
   per circuit in the execution data. How a Stage 0 of 96 circuits is charged, and how Stages 1
   and 2 are charged, has not been measured.
6. **The calibration snapshot** has been taken only from stored snapshots. If a real backend
   lacks a number, it is recorded as missing and `lines` goes on; `predict-passrate` then refuses
   and names the missing numbers.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* snapshots were read from the real backend at `lines`
   (15:28:11Z) and at submission (15:47:21Z); the one at submission records no number as missing.
   The backend gives no qubit frequency (null in the snapshot). Both snapshots carried a readout
   calibration measured at 06:11:55 local time (14:11:55 UTC), about 1 h 36 min before the job,
   and their numbers for the six qubits were identical (analysis of 12 December 2026). Physical
   qubit 6 read far worse in the job than these numbers said: a snapshot can be right about its
   own time and still say little about the job.
7. **The fallback sampler** at 2,000 shots: never rehearsed at that size (A10).
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* not used; still never run against the service.
8. **Shot rounding.** 2,048 and 1,024 shots are expected back; more than sent are kept and
   recorded, fewer are refused.
   *After round 1's job (12 December 2026; read from `round1_record/hardware_run/stage0/`):* the service returned exactly the 1,000 shots sent
   for every circuit on both lines (the stored counts record 1,000 as both the least and the
   most). The rule is unchanged: more than sent are kept, fewer are refused (`SPEC.md`, 19, R10).

### Known limits of the locks and labels (after the eighth pass, 8 December)

For a user who follows `README_RUN.md`, the eighth pass found no way to a result that wrongly
reads "as pre-registered": none with one slip, and none with two among the cases it tried. It
used a stand-in for IBM's service, and it did not see the changes made after it (A25). What
remains are things the runner cannot see or cannot decide. Each is listed with the rule that
avoids it; the rules are also in `README_RUN.md`. The sources are the seventh and eighth passes'
reports and the check after them (A25).

*Folders and attempts*

* **L1. A second attempt is recognised only through the first folder's session file.** Start a
  second attempt in a new folder (`README_RUN.md`, "If something goes wrong"), never by copying
  or restoring a run folder. Never move or delete a run folder or its session file before the
  report is written (git does not keep that file), and never copy a backup back over a run
  folder. A folder that is gone is not seen as an earlier attempt, and the runner no longer
  knows the jobs that were recorded only there, or only after a backup that was copied back.
  Such jobs are then noticed only through the account's job list, and only if the folder in use
  has the same backend and an adoption date no later than the day of those jobs. A folder moved
  away after a stage of the new folder was sent still counts for that stage, because that
  stage's record keeps its name.
  *Round 2 (12 December 2026): the part of L1 that depends on the adoption date is closed for
  round 2. The job list is read from the fixed time 2026-12-13T00:00:00Z, a constant of the
  runner, so a later adoption date cannot hide a job (`SPEC.md`, 19, R15). The rest of L1 stands:
  start a second attempt in a new folder, never by copying or restoring a run folder.*
  *The last look (15 December 2026) found that when the session file of a run folder is lost after
  a job was sent, the runner's messages in that folder read as for a fresh folder (a session file
  that no longer reads as JSON stops them with an error instead; `README_RUN.md`, "Run folders and
  backups", says what to do).*
* **L2. Backup copies belong outside this package's folder,** and no command is run on one.
  Inside `hardware_run/` the runner takes a copy for a run folder. A stage sent from it by
  mistake makes the later of the two folders "NOT as pre-registered" from that stage on. A
  damaged copy there counts as an earlier attempt, so that every stage sent or analysed while it
  is there reads "NOT as pre-registered" although the run was clean; the screen shows this as a
  NOTE that begins "not the first attempt", not as a WARNING. Anywhere else in the package a
  copy would be committed with the results in the last step of `README_RUN.md` (step 12 in round
  1, step 14 in round 2; `.gitignore` leaves out its session file, which holds the instance
  identifier).

*The account's job list*

* **L3. Other work on the backend is a deviation.** A job on this backend that the account's job
  list shows and no folder records makes every result of the folder "NOT as pre-registered", the
  earlier stages included (their result files are rewritten at the next analysis or
  `look-again`). This holds for a job created between 00:00 UTC of the adoption date and fifteen
  minutes after the latest submission that this folder records; refused, cleared and ended
  submissions count too, and before the folder's first submission there is no end. That is the
  pre-registration's own rule (Section 3); the runner cannot tell an earlier attempt from
  unrelated work. Send no other jobs to this backend from adoption until the results are
  committed (B9). A job sent between two stages shows as a WARNING on the next stage's screen:
  type no, and decide with Claude whether to send the next stage at all.
  *Round 2 (12 December 2026): the window starts at the fixed time 2026-12-13T00:00:00Z, not at
  the adoption date (`SPEC.md`, 19, R15).*
* **L4. Jobs the list does not show are not seen:** jobs sent from another account or through
  another instance. The runner reads the pinned instance's list for this backend, with no filter
  by program or tool. Whether IBM's list for an instance also shows jobs sent through it by
  another user or with another key has not been tested against the service. Use only the pinned
  instance for the run, and send nothing else to this backend from this account through any
  instance.
* **L5. A slow job list.** IBM's job list may show a new job only after a delay. If the delay
  lasts beyond the last `look-again` (step 12 of round 1's `README_RUN.md`, step 13 of round 2's),
  the job of a lost submission can go unseen.
  Wait several minutes and look in the browser before `resolve-pending --none` (the runner
  itself insists on one minute only), and run `look-again` once more before committing.
* **L6. A job found after its submission was recorded as not sent** is the one the
  pre-registration counts, and the runner has no command to fetch it. Fetching it is a separate
  step of Joey's own, and it is reported beside the labelled result. If the stage also had a job
  that IBM ended without results, the job found may instead be other work sent while that job
  waited. The message names the ended job near which it was found, but cannot tell which of the
  two it is, and the deviation line says in both cases that the submission was recorded as not
  sent. In both cases the label is "NOT as pre-registered".
* **L7. Jobs listed "as information"** (created after the end of the fifteen minutes of L3) are
  written into a stage's result files only when that stage is analysed, or its label rewritten,
  after the job list showed them. A job that only the last `look-again` lists appears in its
  output and in the session file, not in the result files. Copy that line for Claude; the report
  takes it from there.
  *Round 2 (15 December 2026, check round 2, R4): closed for round 2. `look-again`, `validate`
  and the analyses now write a stage's `result.json` and `result.txt` again when the lines listed
  as information differ from the stored ones, and say so; the label, the verdict and every number
  stay. Copying the line for Claude is still asked for (`README_RUN.md`, step 13).*

*The clock*

* **L8. A stage sent past a clock WARNING is labelled "NOT as pre-registered" even if the clock
  was right.** Type no at such a warning, even if you believe the clock is right. Check before
  adoption that `timedatectl` shows "System clock synchronized: yes" on the network you will
  use.
* **L9. After `fetch` has reported a clock difference,** every later screen of that folder shows
  a WARNING and every result of the folder reads "NOT as pre-registered". Nothing in the folder
  undoes that; whether to send the next stage is decided with Claude.
* **L10. What the clock checks cannot see.** They allow five minutes plus the time a submission
  took. A clock that is wrong while `timedatectl` reports it as synchronised is noticed only
  when `fetch` compares it with IBM's, after the stage was sent (or, for a job recorded by hand,
  when `resolve-pending --id` shows the two times). It is not noticed at all when
  the service gives no readable creation time (the result lists that as information), and a
  difference within the allowance is never noticed. Such a difference moves the end of the
  fifteen minutes of L3 by as much, so that a job of other work created in the last minutes
  before that end can be listed as information instead of as a deviation. Keep the laptop on a
  network that allows network time, and send no other work to the backend (L3).
* **L11. A clock report that may be false.** A job recorded by hand for the fallback sampler
  whose upload took more than fifteen minutes is reported as a possible clock difference that
  may not exist. That stage and the later ones read "NOT as pre-registered" in any case, because
  the id was recorded by hand; the clock report also makes the earlier stages read "NOT as
  pre-registered" and puts a WARNING on every later screen of the folder (L9). Tell Claude
  whether the upload was slow.

*Commands*

* **L12. One command at a time per folder, typed by Joey.** The runner has no lock on its
  session file: two commands on the same folder at the same moment can lose part of a record (a
  `fetch` still waiting in another terminal is a running command). Two terminals answering yes
  in the same fraction of a second could both send, and a program that drives a terminal can
  type yes.
* **L13. The launcher.** The locks and labels hold only for commands started through the
  committed `su3.sh` (A20).
* **L14. A refused result.** When `fetch` refuses a result that came back (fewer shots than
  sent, another number of circuits, other registers), its message says that `fetch` may be run
  again. Do not: under Section 3 the stage is then NO VERDICT, and if a later `fetch` were
  accepted, the label would not show the earlier refusal. Show Claude. (For a job recorded by
  hand, another number of circuits or other registers is instead taken as the wrong job, as
  `README_RUN.md` describes.)
  *Round 2 (13 December 2026, attack round 1, A3): closed. At every stage a result that `fetch`
  refuses is recorded as refused, the stage reads NO VERDICT with its own result files, the
  message no longer says that `fetch` may be run again, and a second `fetch` is refused (L26).*

*The package's own check*

* **L15. `verify.sh` and the time of day.** The runner's tests take as the adoption date the UTC
  date on which their file is started, and they date some records and jobs back to simulate waiting.
  One new test would for that reason fail whenever its file is started after 00:00 UTC (4 pm Pacific
  standard time) and reaches it before 01:00 UTC; a run with the clock of the test process moved to
  00:20 UTC showed this, and the test was changed (`SPEC.md`, 17.6). With the clock moved in the
  same way, all 88 runner tests pass when started at 00:01 UTC and when started at 23:45 UTC and run
  across 00:00 UTC. Not every test was tried at every minute, and the other test files were not
  tried with a moved clock. Two tests (`test_z_hand_recorded_job_that_ended` and
  `test_zz_hand_recorded_job_that_ended_in_stage1`) fail without any fault in the package when their
  file is started after 00:00 UTC and reaches them within two minutes: their stray job, dated two
  minutes back, then lies before the adoption date and is not in the job list. In a whole run they
  are reached roughly half an hour after the file starts, so `verify.sh` does not meet this; the two
  tests were left as they are. *12 December 2026: the runner tests now number 95 (`SPEC.md`, 18.7
  and 18.9). The seven new ones were not run with the clock of the test process moved.
  `test_zzz_between_a_stage1_fail_and_stage2` dates records two hours back, as
  `test_zz_job_between_two_stages` does. The whole file, as it was with 92 tests before the fixes of
  18.9, was run across 00:00 UTC by one check of 12 December with no failure; that is one run, not a
  test of every minute.* *15 December 2026: `tests/test_runner_guards.py` now holds 130 cases. In
  one run of that file alone (probe G, `SPEC.md`, 19.6), from 22:48:36 UTC on 15 December to
  00:13:23 UTC on 16 December, all 130 passed, and the two tests were reached, by the sum of the
  printed case times, about 42 and 49 minutes after the file started. It is one run, not a test of
  every minute.* No other failure of this kind was found then. *16 December 2026: an AI agent read the
  tests and the runner again and found, by reading, cases that can fail in this way. In round 2 the
  job list is read from a fixed time (`JOB_LIST_START`, 2026-12-01T00:00:00Z in the tests), not from
  the adoption date, so the reason given above for the two tests no longer applies to them. By
  reading, three other cases of `tests/test_runner_guards.py` depend on the date.
  `test_a_gate_refusals`, the file's second case, expects in the gate's message the date taken when
  the file started, and the gate writes the date of the moment it runs: it fails if 00:00 UTC falls
  between the start of the file and that case, seconds after the start.
  `test_zz_adoption_date_tomorrow` and `test_t_calibration_and_late_stages` fail if 00:00 UTC falls
  between two readings of the date within the case. This was read, not run. In probes G and N, the
  two runs of this file across 00:00 UTC whose logs were found, the sums of the printed case times
  put all three cases before 00:00 UTC.* Treat every failure of `verify.sh` as real, and show
  Claude.
* **L16. The joint comparison reads a result file (12 December 2026).** When Stage 2 is analysed,
  the runner takes Stage 1's verdict for the joint comparison with Z3 from `stage1/result.json`,
  not from the session record that opened Stage 2. If that file is changed by hand to read PASS
  after a Stage 1 FAIL, the joint comparison is made and written, with no deviation. The verdicts
  and labels of both stages do not depend on it, and no sequence of the runner's own commands was
  found that makes the file and the record disagree. Found by the pass of 12 December (`SPEC.md`,
  18.10) and left as it is: one more limit of the kind the pre-registration's Section 10 names (a
  file changed by hand).

### Known limits of round 2 (added 12 December 2026)

From `SPEC.md`, section 19, R21. They are also in the pre-registration of round 2, Section 12.

* **L17. The check of a line does not see a disturbed idle neighbour.** The check of a line is
  round 1's Stage 0 rule on that line alone (part D, O2). It does not catch a line whose only
  fault is that an idle qubit is disturbed while its neighbour is looked at. In round 1 the broken
  line B passed every most-frequent test, most narrowly by 349 runs to 326 (circuit
  `s0_mcm_flip_1`) and by 354 runs to 327 (`s0_mcm_prep1_1`), with a smallest share of the
  certain outcome of 0.349 (read from round 1's counts), and failed only on the readout limit
  (0.305 against 0.05). In the review's simulation (review of 12
  December 2026, not a stored study of the package) a bit flip of q0 after q1's look at a rate of
  0.05 cut Stage 1's pass rate to between 0.27 and 0.64 on the four stored snapshots (from 0.84
  to 0.97 without the fault), and at a rate of 0.10 to about 0. The same review found that a line
  whose idle q1 is flipped while q0 is looked at passes the check for any flip rate up to 0.4;
  the q0 direction was measured against the share threshold only. In that simulation the
  fault in q0's direction lowered Stage 1's pass rate on every snapshot and never raised it; but at
  a rate of 0.05 Stage 1 still passed 27 to 64 times in a hundred, so a PASS does not show that the
  selected lines were free of it. A threshold on the share of the certain outcome was examined and not adopted (part D, M2).
* **L18. No Stage 0 circuit uses the q1 – q2 coupler,** which Stage 1's recorded form uses (true
  in round 1 as well).
* **L19. No Stage 0 circuit looks at q0 and q1 at the same moment,** which Stage 2's arms M and T
  do.
* **L20. A selected line can change between the check and the later stages.** Each later stage
  may be sent up to 7 days after the fetch of the stage before, and the queue comes on top. Round
  1 showed a qubit that read far worse in a job than its calibration about 1 h 36 min earlier. The
  time from the "finished" of the earlier job to the "running" of the later one is reported with
  every Stage 1 and Stage 2 result (`SPEC.md`, 19, R14).
* **L21. The rate at which lines fail the check on this device is not known.** Round 1, on
  ibm_marrakesh: one line of two would have failed it. The stored study of the check
  (`rehearsal/checkstudy/`) uses the package's model: in it, every one of the 24 candidate lines of
  the four stored snapshots passed the check in all 100,000 of its trials (measured in the model).
  That model is optimistic for the look and known-answer circuits (round 1's healthy line A:
  smallest measured share of the certain outcome 0.917, against 0.956 computed in the model for its
  own calibration), and a line that reads worse than its calibration says is not in it at all, so
  its rates are most likely too high for real lines (judged from one healthy line in one job; no
  bound has been shown).
* **L22. The processor-time charge of Stages 1 and 2 has not been measured.** Stage 0 on two
  lines: 12 s for 32,000 shots. Round 2's check of the whole round before Stage 0 uses the formula
  (`SPEC.md`, 19, R13).
* **L23. No offline rehearsal tests gate randomisation or the idle pulses.** The simulator's local
  mode ignores both. Round 1's job is the only time they ran.

### Known limits of round 2 added after attack round 1 (13 December 2026)

* **L24. What the pass rates rest on.** The pass rates of the pre-registration's Section 8 come
  from one model of each stored snapshot, which adds decay whenever a qubit waits. An
  investigation of 13 December 2026 (Pacific time; not a stored study of the package; its text,
  which names its recipe and scripts, is kept with the build's records outside the package)
  removed that decay, or doubled it, and ran the package's own pass-rate code unchanged: on
  FakeMarrakesh, FakeKingston and FakeAachen the Stage 1 pass rate moved by at most 0.005 in the
  looked form and 0.015 in the recorded form, and Stage 2 by at most 0.005; on FakeFez, Stage 1 by
  up to 0.037 (computed, 10,000 trials, the stored seeds). How far the device follows the model in
  Stages 1 and 2 is not known. A rehearsal's Stage 1 and Stage 2 verdicts are one seeded draw:
  every rehearsal with the same `--seed` repeats the same random draws for the circuit in the same
  place of a job (`rehearsal/faultpath/summary.txt`, its fourth limit).
* **L25. What the runner cannot see offline after a hand edit** (brought up to date on 15
  December 2026, after check round 2; the record of the looks is now L28). Each of these needs
  the session file, which git does not keep, to be edited or made by hand. The pre-registration's
  Section 10 names them.
  - *What the check of a returned result reads.* The runner knows that a record holds a result
    by six fields (the name and the sha256 of the stored counts, the name and the sha256 of the
    stored raw result, the time of the fetch, the mark of a refused result), in whichever list of
    the session file the record lies, and by three kinds of file directly in `stage<k>/`
    (`raw_result*.json`, `counts*.json`, `result*.json`). It reads nothing else for it: not the
    usage or the metrics in the record, not `result.txt`, not a file moved into a subfolder.
  - *The same folder.* A job record moved by hand to another list, with those six fields
    removed and the stage's result files deleted or moved out of `stage<k>/`, is not detected:
    the stage would be free again in that folder.
  - *A second folder.* The first folder's record moved by hand to its list of ended jobs with
    the six fields removed, and the new job sent from a second folder, is not detected. Nor is
    the first folder deleted and a session file made by hand that names the job's id among its
    ended jobs. In both, the id still counts as recorded when the account's job list is read.
  - *The status of an ended job is not read from the service* (the third part of judgement A1 of
    attack round 1 was not built): in qiskit-ibm-runtime 0.51.0 the job list does not carry a
    job's status, and reading it would need a new call to the service for each job. Reading it
    is what would close the two cases above.
  - *What does catch them.* The look at the account's job list before "yes" catches every such
    path in which no session file names the job: the job then shows as one the package does not
    record.
  - *The deviations of Stage 0 are not worked out again before Stages 1 and 2.* Before each of
    them the runner compares the Stage 0 validation record in the session file with the stored
    counts: the verdict, the selection, the consequences, the number of candidates that passed,
    whether the data set was the six pinned candidates, and the candidates' table. It does not
    compare the record's list of deviations or its label. A list of deviations emptied by hand
    is not noticed, and Stages 1 and 2 then do not carry those lines, while `stage0/result.json`
    keeps them. It was left so (check round 2, N1) because closing it meant a new refusal after
    a paid Stage 0, or a change to how every Stage 1 and Stage 2 result carries its lines.
  - *Closed after check round 2 (R1).* A session file under `hardware_run/` marked by hand as a
    rehearsal no longer hides its jobs: it counts as a device session, and the gate names its
    folder (the runner never writes a rehearsal under `hardware_run/`). What that costs: the work
    folder of a rehearsal copied by hand into `hardware_run/` is now treated like the copy of L2.
    It stops every submission until it is moved out, and a stage that is analysed while it lies
    there reads "not the first attempt" for good when the rehearsal's job of that stage carries
    an earlier time (read in the code). The rule of L2 avoids it: no copy of any run folder
    inside `hardware_run/`.
  - *Without any edit, by one command left out (check round 2, N3).* A Stage 0 FAIL that was
    analysed and never validated does not bring the line "round 2 ended at Stage 0 ..." to a
    later Stage 0 in another folder: the line is tied to the record that `validate` makes, or to
    a refused result. That later Stage 0 is still labelled "not the first attempt" and reads
    "NOT as pre-registered".
* **L26. Two honest paths now closed (attack round 1, A1 to A3).** A job of other work recorded by
  mistake with `resolve-pending --id`, which `fetch` then finds not to be the submission's job,
  leaves its raw result stored; from then on `resolve-pending --none` is refused and the stage is
  not sent again in that folder, at every stage (another job in the list can still be recorded by
  its id). Before, `--none` and a new submission were possible. And a result that `fetch` refuses
  at any stage cannot be fetched again, even if the service would later return it whole. Both
  close a path in the unfavourable direction: a stage that cannot be sent is reported as NOT SENT
  or NO VERDICT, never as a PASS. Whether that is acceptable is Joey's decision before adoption.
  *15 December 2026 (check round 2, R5): in the first case the messages of `submit-stage<k>` and
  `fetch` no longer name `resolve-pending --none`, which is refused then; they say that the stage
  is closed in that folder unless another job near the marker is the submission's. In the second
  case `usage --stage K` still records the usage and the service's timestamps of the job. The
  decision itself is put before Joey in part D ("What stayed open"). He answered it on 15 December
  2026 (part D).*

### Known limits of round 2 added after check round 2 (15 December 2026)

What the fixes of check round 2 changed in the runner and in `verify.sh` (`SPEC.md`, 19.6), each
with what it leaves open. The rules themselves stand in the pre-registration (Sections 3, 10 and
11); what Joey meets is in `README_RUN.md`.

* **L27. What stops a new export, and what does not** (check round 2, R2). `export-isa
  --backend` is refused, before the service is asked, when a folder under `hardware_run/` holds a
  Stage 0 job that was sent or may have been sent: a Stage 0 job; a marker of a Stage 0
  submission that was never recorded as sent; a record of a Stage 0 submission that carries a
  job id or holds a result, in whichever list of the session file it lies; a job that the
  account's job list showed near a recorded Stage 0 submission (one that was refused, not sent,
  cleared or ended) and that no folder records; or a session file that cannot be read. A Stage
  0 submission that created no job does not stop a new export: one that the service refused, one
  that was not sent, or a marker cleared with `resolve-pending --none`. This is R15 (`SPEC.md`,
  19): before any Stage 0 job has been sent, the export may be made again and the text adopted
  again. The fixes of attack round 1 had refused after every recorded Stage 0 submission; a Stage
  0 request that the service refuses because the stored export no longer fits the backend would
  then have ended the round with no data. What the path asks for (walked by the fixer with a
  stand-in for the service; `README_RUN.md`, "If something goes wrong"): the folder of the refused
  submission keeps its lines and its files, so the new ranking, the new export and the new Stage 0
  go through a new folder under `hardware_run/`; the old export folder is moved away first; and
  the text is adopted again, with every look and both adoptions in Section 11. The table of
  predicted pass rates then lies in the new folder, where the gate does not read it (L28).
* **L28. The record of the looks: what the gate requires, and what it cannot see** (check round
  2, R7 to R10). The gate requires that every look which a readable session file under
  `hardware_run/` lists is there and unchanged, whichever folder the gate runs for; that
  `hardware_run/looks/` holds only records the runner writes; and, once the text is adopted,
  that every record there is committed and unchanged. It cannot see: a look whose record was
  deleted together with the session file that listed it (when that happens before the adoption
  commit, git holds no copy either); a look made from another copy of the package; and whether
  any look was made at all (with `hardware_run/looks/` and the session files gone,
  `check-prereg` lists no look and can read READY). A session file that cannot be read lists no
  look for this check. The table of predicted pass rates: the gate compares
  `hardware_run/passrate_pairs.json` with `hardware_run/lines.json` only while that table file is
  there, reads nothing of it but the sha256 recorded in it, does not compare the table with the
  export, and does not read a table in another folder. What stands against these gaps:
  `predict-passrate` is run again after any later look or export (`README_RUN.md`, step 6);
  Joey copies every screen of a look for Claude (step 5); and before adoption the main session
  compares the list of the looks with the export's own index (a record of `lines --backend` whose
  time "at" is the index's `lines_at`, and a record of `export-isa --backend` with the pinned
  index hashes) and with the screens Joey copied (step 8).
* **L29. A look made from another folder after a Stage 0 job was sent** (check round 2, R7 and
  R8). Once the text is adopted, every record of a look must be committed before the next
  submission from any folder. Within one folder a look can only come before its Stage 0: `lines
  --backend` is refused in a folder that records a submission, and `export-isa --backend` is
  refused once a Stage 0 job has been sent. But `lines --backend --workdir` for another folder
  still runs after a Stage 0 job was sent (it is the first step of a second attempt). Its record
  then stops Stages 1 and 2 of the first folder until it is committed with the two git commands
  that the command prints; one commit lifts it (seen in a probe of the documents' stage with the
  tests' stand-in for the service). If that record is deleted before it is
  committed, git cannot restore it, the message says so, and no command lifts the refusal: only
  moving the folder whose session file lists the record out of `hardware_run/` does, and that is
  decided with Claude. So this refusal can come after a paid Stage 0. The judgement of check
  round 2 had taken a look to be possible only before Stage 0, so this case was not weighed
  there (`SPEC.md`, 19.6). The rule that avoids it: once Stage 0 is sent, run `lines --backend`
  in no folder until Stages 1 and 2 of the first folder are sent or given up; if it is run,
  commit its record at once as it says; and delete nothing in `hardware_run/looks/`.
  *The main session weighed the case on 15 December 2026 (UTC), after the fix, and left it as
  built. Its reasons: the refusal holds a stage only until one commit, which the command itself
  prints; a look at the day's calibration between two stages is a look that the committed record
  should show before the next job is sent; and letting such looks pass the gate would weaken
  that record for every run. The case of a record lost before its commit stays a limit: it needs
  a look that `README_RUN.md` says not to make (step 8, "A look after adoption") and then the
  loss of its file, and it is then settled by hand as said above, with the lost look written
  into the report.*
* **L30. An analysis refused while the export cannot be read back** (check round 2, R3).
  `analyze-stage1` and `analyze-stage2` now refuse, as the Stage 0 analysis does, while the
  export index that their own job or an earlier job of the folder was sent from is missing or
  cannot be read back at the sha256 recorded with that job. Before, such an analysis wrote a
  final result "NOT as pre-registered" that stood even after the file was put back. The message
  names the git command that restores the export, and the same command then runs. What is left:
  git restores only what was committed. The adoption commit of `README_RUN.md`, step 8 (`git add
  -A`), commits the export folder; the gate itself does not require it. An export that was never
  committed and is then lost cannot be restored, and the analyses of that folder stay refused,
  as the Stage 0 analysis already did. A result that `fetch` refuses while the export cannot be
  read back is still written as NO VERDICT with that line among its deviations (read in the
  code; not changed, the judgement named the analyses only).
* **L31. What `verify.sh`'s own checks do not see** (check round 2, X1, X2 and X4). `verify.sh`
  now stops before its first step when a `__pycache__` folder or a `*.pyc` file lies under
  `code/`, `checks/` or `tests/`; it takes no `GIT_*` variable from the caller; and its three
  byte comparisons with round 1's commit fail when git holds a replace ref. It looks for nothing
  else of that kind: not a compiled module or a folder that shadows a module under `checks/` or
  `tests/` (under `code/` the step pins lists every file), and not the Python environment
  itself. It reads round 1's bytes through git (`git cat-file`) and so rests on git's own object
  store being intact, and on the git program found on PATH and on any program that git's own
  configuration starts. The step fault-path does not re-derive the Stage 1 and Stage 2 parts of
  the stored fault rehearsal: it holds them to each other and to the Stage 0 part, and a change
  of a stored D that stays on its side of the tolerance is seen only by `code/su3faultpath.py
  verify --full`, which is not part of `verify.sh`.
* **L32. Where `verify.sh` has been run** (15 December 2026; 16 December 2026 added). Before Joey's
  first run, no run had been made in the package folder on the Seagate: the main session's three
  full runs were made in clones in the home folder, with TMPDIR beside the clone and with no
  terminal, and the agents of the build worked in clones in the home folder (the reports of the
  build stages, and some later reports, say that TMPDIR named a scratch folder beside the clone,
  and the logs of the agents' full runs show the tests' folders there; the other reports do not
  say). Joey's first run in the package folder on the Seagate, with /tmp in memory and a terminal,
  ended `FAILED: tests/run_all.py`: two cases of `tests/test_round2.py` stopped at `git clone -q
  --local`, because with an explicit `--local` git stops when it cannot make a hard link, and it
  cannot between two drives. The correction of 15 December 2026 changed those two lines to `git
  clone -q --no-hardlinks`. On 16 December 2026 the main session ran `verify.sh` in full on the
  corrected files in a clone on the Seagate, not in the package folder (run V); it ended OK. Joey's
  second run in the package folder, on the corrected package (389f101), started at 03:22:57 UTC on
  16 December 2026; the lines he copied from its end show 19 test files with none failed,
  seventeen steps `ok` and the paragraph that begins `OK:` (`SPEC.md`, 19.6, and the
  pre-registration's Section 13). What was tried on that drive after his first run is in
  `SPEC.md`, 19.6 (the last bullets). What is typed in the window of `verify.sh` is not meant to
  be read by the check, and the shell runs it as a command when `verify.sh` ends.
* **L33. What the self-check needs** (15 December 2026). `verify.sh` needs the package folder as the
  git repository with its history: three of its steps and `tests/test_round2.py` compare with round
  1's commit 2300201. A copy without the `.git` folder (a ZIP download, for example) cannot pass; an
  agent tried one, and the pre-registration reader reported "the package folder is not a git
  repository". `test_stored_draft` in `tests/test_round2.py` checks the package's own
  pre-registration as a draft and the stored parameter file as the code writes it without an export.
  So it fails once step 7 of `README_RUN.md` has written the parameter file with the export, and
  after adoption; `verify.sh` then ends `FAILED: tests/run_all.py`. This is read from the test; no
  full run of `verify.sh` has been made in that state. In the owner's folder, and only there because
  of where it lies, `test_reference_copies` in `tests/test_models.py` also compares three
  design-work files outside the package, under
  `math/yang-mills/qpu-2026-12-01/work/stage-predictions/` on the Seagate, with hashes stored in the
  package. In every builder's clone that comparison was skipped ("comparison with the originals
  skipped: design work not present"). If one of those files changes, the self-check fails there with
  "design work changed:" and the path. With XDG_CONFIG_HOME set and pointing at a git configuration
  that sets `core.attributesFile`, the three byte-comparing steps of `verify.sh` fail by design of
  their check (an agent reproduced it for one of them, `studies`; the other two were read from the
  code). Where the agent ran, XDG_CONFIG_HOME was not set, and neither `~/.config/git` nor
  `/etc/gitconfig` exists on this laptop.
* **L34. A printed command run in round 1's folder** (15 December 2026). Every command the runner
  prints is relative to the package folder (`bash su3.sh ...`, `git add -- ...`, `git commit -m ...
  -- ...`, `git checkout -- isa/<backend>`) and does not name that folder. Round 1's folder lies
  beside round 2's, and its `su3.sh` accepts the same command names. A printed `git checkout --
  isa/ibm_marrakesh` run in round 1's folder ends without a word (an agent reproduced that in
  scratch clones) and leaves round 2's export unrestored. With `ibm_kingston` as round 2's backend
  the printed command names `isa/ibm_kingston`. On 16 December 2026 (between about 15:26 and
  15:53 UTC) AI agents of the second pass ran it, each in a clone of round 1's commit 2300201,
  which holds no such folder; each that reported it got `error:
  pathspec 'isa/ibm_kingston' did not match any file(s) known to git`, with exit status 1. Left
  as it is, with no change of code: the runner's messages do not name the package folder.
  `README_RUN.md`, "If something goes wrong", says to type every printed `bash su3.sh` command with
  the full path to round 2's `su3.sh`, and before a printed git command to check with `pwd` that the
  window stands in the round 2 folder. No printed or documented command breaks because of the spaces
  in the folder's path, since none holds that path (an agent checked every documented command line
  with `bash -n` in a copy on the Seagate and ran those that do not contact the service).

## Part D. Round 2 (12 December 2026)

Round 1 ended at Stage 0 on 12 December 2026: FAIL (as pre-registered), job dcemp4torb1c738u539g;
Stages 1 and 2 were not sent. On line B, physical qubit 6 read unlike its calibration. Round 2 is
the new attempt that round 1's Section 3 provides for, with its own pre-registration. It changes
two things: the backend (`ibm_kingston`; "The backend" under "What stayed open" below) and which
two lines Stages 1 and 2 run on (six candidate lines are checked in one Stage 0
job, and a rule fixed at adoption selects two). The binding specification is `SPEC.md`, section
19. This is a device test; nothing in it bears on a Yang–Mills mass gap, on confinement or on SU(3)
gauge theory.

How round 2 was designed: three Claude (Anthropic) AI agents each proposed a design independently,
a fourth analysed round 1's counts, and the main session (a further AI agent) merged them into a
draft; three more AI agents reviewed the draft (the numbers of the check; an attack on the rules; a
build plan checked against the code). The main session then wrote the binding design from the
reviews and from Joey's answers below.

### Joey's answers of 12 December 2026

Given before any look at a ranking for round 2. The quoted words are those the specification
quotes. Each was an answer that Claude had worded and offered and that Joey chose: he chose the
options offered as "6 lines (Recommended)", "Keep round 1's fix-ups" (the other option was "Skip
it (Recommended)") and "Within 7 days" (the other was "Within 1 day (Recommended)").

**O1. How many candidate lines.** Joey: "6 lines". Six candidate lines are ranked and checked at
Stage 0. Meaning: Stage 0 on six lines costs about 35.6 s by the formula, against 13.2 s for round
1's two; Stage 0 then fails only when five or six of the six fail the check. The reviews had
compared four and six: on the stored snapshots both give at least two passing lines with chance 1;
if lines fail independently with chance 0.4, at least two of six pass with chance 0.959 and at
least two of four with 0.821 (computed; review of the numbers).

**O2. What the check of a line is.** Joey: "Keep round 1's fix-ups". Meaning: the check of a line
is round 1's Stage 0 rule applied to that line alone (every circuit with a certain outcome, other
than the two known-answer circuits, has it as its most frequent outcome; every final readout error
below 0.050). Round 1's three consequences stay in force, computed on the two selected lines: a
weak look on a selected line makes Stage 1 run in its recorded form, or leaves Stage 2 without a
verdict; a failing known-answer circuit on a selected line switches gate randomisation off. A line
with an unreliable look can therefore be one of the two used, even when a later candidate had
reliable looks. This was against the recommendation of the main session and of two of the three
designers, who had proposed a strict check in which such a line is skipped; the attack on the rules
also preferred the strict check. The strict variant is not built. What it would have given, as the attack on the
rules put it: with spare lines the strict check would have made the consequences unreachable and kept
Stage 2's chance of a verdict; under O2 a selected line with a weak look still leaves Stage 2
without a verdict, as in round 1.

**O3. The days between stages.** Joey: "Within 7 days", as in round 1. Each later stage is sent
within 7 days of the fetch of the stage before it; later is the deviation "sent late". The attack
on the rules had proposed 1 day. Round 2 adds, without a verdict, the time from the "finished" of
the earlier job to the "running" of the later one, from the service's own timestamps.

### The main session's choices (M1 to M6)

Defaults chosen by the main session. Joey sees them before adoption; each can still be changed
before adoption, which means changing the code and the texts first.

**M1. A new folder and repository cloned from round 1.** `su3_plaquette_round2`, a clone of round
1's repository at commit 2300201 with its remote removed; round 1's record moved aside into
`round1_record/` in one commit of moves only. Reason: all three designers proposed it; round 1's
folder and its record stay as they were; a push from round 2 cannot reach round 1's public
repository by mistake (build plan B6).

**M2. No threshold on the share of the certain outcome.** The merged draft had a fourth condition,
that the certain outcome's share of a line's runs be at least some value S in every Stage 0
circuit. The two reviewers who studied it split. The review of the numbers recommended S = 0.80:
it rejects a line like round 1's line B and idle-flip faults from a flip rate of about 0.2, and in
its simulation no faithful line and no redraw of round 1's line A failed it. The attack on the
rules recommended leaving it out: any workable value lies between line B's 0.349 and line A's
0.917 (corrected in attack round 1 from 0.354; line B's smallest share, read from round 1's
counts, was 0.349 in `s0_mcm_flip_1`), so it would be chosen with round 1's data in view; the
stored model predicts shares about 0.04 higher than line A really gave, so a value taken from the
snapshots alone could reject a line like the one that was clean; and, in the reviewer's words,
leaving it out opened no way to a wrongly favourable label because a line the threshold would
remove "shows up as a FAIL" (corrected in attack round 1: in the review's simulation such a
fault made a Stage 1 FAIL likelier and never a PASS likelier, but it does not rule out a PASS;
L17). The main session did not adopt it, for those reasons and
because Joey chose round 1's rule (O2). The shares are reported for every candidate, without a
verdict (`SPEC.md`, 19, R17). The limit this leaves is L17.

**M3. A tie for the most frequent outcome counts as not passing.** Round 1's text did not define a
tie, and the code decided it by the order of the outcomes in the counts (attack F7, build plan B8).
In round 1 the broken line passed two circuits by 349 runs to 326 and 354 to 327, so the question
is not idle.

**M4. The account's job list is read from a fixed time,** 2026-12-13T00:00:00Z, not from the
adoption date. Reason (attack F2): with the start at the adoption date, a later adoption date in a
new clone would move the window past a failed Stage 0 of round 2 itself, and a second Stage 0
could then read "as pre-registered". Round 1's job (created 2026-12-12T15:47:31Z) lies before the
fixed start. The runner refuses an adoption date before 2026-12-13. From 2026-12-13T00:00:00Z until
round 2's results are committed, no other job is to be sent to this backend from this account.

**M5. Fixed words on every verdict of round 2:** "round 2, a new attempt after round 1's Stage 0
FAIL (job dcemp4torb1c738u539g, 12 December 2026)", written by the runner and not as a deviation.
Reason (attack F3): round 1's adopted Section 3 requires that anything done after it ended be
labelled as a new attempt; without these words a round 2 PASS would read "as pre-registered" with
no word of round 1.

**M6. A later Stage 0 in another folder is labelled as in round 1** ("not the first attempt"); no
new refusal is added. Reason (build plan B9): the runner already labels it; a refusal would be a
new code path, and a FAIL of round 2's Stage 0 ends round 2 under its own text.

### What stayed open

* **The backend.** These documents were written with round 1's choice, `ibm_marrakesh` (B2), and
  left the choice to Joey until the lines step; the parameter block names the backend at adoption.
  On 16 December 2026 Joey ran step 5 as written, `lines --backend ibm_marrakesh`, in the round 2
  folder (commit 389f101). It ran after 10:16:50 UTC, when step 4 wrote the session file, and
  before 10:21:14 UTC, when he pasted its output; the time of the command itself is not recorded.
  It ended with a traceback of
  the service library and the runner's line that begins `ERROR:
  qiskit.providers.exceptions.QiskitBackendNotFoundError: 'No backend matches the criteria.`. The
  error was raised where the runner asks the service for the backend (`code/run_su3.py`,
  `cmd_lines`), before the plan line, before any ranking and before any record of a look. Nothing
  of a ranking or a calibration was worked out or shown, no look was recorded, and no job was
  sent. The cause, read by the main session in the library's code (qiskit-ibm-runtime 0.51.0): the
  service's list of backends for the pinned instance held no entry named `ibm_marrakesh`. IBM's
  public pages, read by the main session signed out between about 10:23 and 10:31 UTC, listed nine
  processors without `ibm_marrakesh`; the list of retired processors and the service's change log
  did not name it. Why it is absent, and whether it comes back, is not known. At 10:27:50 UTC the
  main session put the choice to Joey. It showed him, for `ibm_kingston` and `ibm_fez`, the two other
  backends his note of 13 December 2026 names: the number of jobs waiting (1 and 383), IBM's median
  readout error (0.98% and 1.12%) and IBM's layered two-qubit error (0.33% and 0.43%), all from
  IBM's public page of that moment, and the Stage 1 pass rate of the package's stored snapshots
  (0.955 for FakeKingston and 0.836 for FakeFez; 0.958 for FakeMarrakesh; the pre-registration's
  table in Section 8). It said that none of these figures predicts the test's result. Before he
  answered, it asked him for two looks on IBM's site, signed in: whether his instance lists the
  backend he wants, and whether his job list shows any job on that backend since
  2026-12-13T00:00:00Z. It recommended `ibm_kingston` if both looks came out clean, for one job
  waiting against 383 and a stored snapshot whose pass rates were like those of FakeMarrakesh.
  It named waiting for `ibm_marrakesh` as a third way, and offered two answers, "ibm_kingston" and
  "ibm_fez". Joey chose the offered answer "ibm_kingston" (10:29:45 UTC); those words are the
  offered answer's. In a second message (10:30:16 UTC) he typed, in his own words and spelling:
  "appears no more marrkesh just fez and kingston now". That message speaks of the first look. At
  10:32:06 UTC the main session asked again whether his job list was clear of `ibm_kingston` jobs
  since 12 December, 4 pm Pacific. With his output of step 5 (10:34:29 UTC) Joey typed: "shares
  same free qpu usage if thats your question". The main session read these words as speaking of
  the usage, not of the job list, and said it would ask again at step 8. On 16 December 2026 at
  16:05:37 UTC it asked what his IBM job list shows for `ibm_kingston` since 12 December, 4 pm
  Pacific (2026-12-13T00:00:00Z), and offered two answers, "No jobs there" and "It shows jobs".
  Joey chose the offered answer "No jobs there" (16:17:45 UTC); those words are the offered
  answer's. The main session did not see the list. The choice of backend was
  made with those figures in view, and before any look at a ranking had been recorded in the round
  2 folder: the runner's first record of a look is of 10:33:11 UTC, with `ibm_kingston`. The rule
  that no other job is sent to round 2's backend from this account from 2026-12-13T00:00:00Z on
  (B9 above; the pre-registration, Section 3) now applies to `ibm_kingston`. Round 2 still uses
  one backend, now `ibm_kingston`; `ibm_marrakesh` stays the
  backend of round 1's record. The pre-registration's Section 11 lists the looks. A limit met in
  use: the runner's code was not changed, so a backend name that the instance does not list ends
  the command with the library's traceback, not with a line that begins `REFUSED`.
* **The looks before adoption.** Step 5 was run twice with `ibm_kingston` on 16 December 2026; the
  runner recorded the looks at 10:33:11 and at 15:34:51 UTC. After the first look the main session
  wrote to Joey (10:38:13 UTC) that step 6 fixes the six lines for the whole round, and recommended
  stopping for the night: he would then run step 5 again, and the lines would come from that day's
  calibration and be used as they come. It offered two answers, "Stop here" and "Go on now", and
  Joey pressed neither. Joey's next message (15:12:38 UTC), typed by him, was: "its
  the next morning lets go on". At 15:27:15 UTC, before the second look, the main session gave him
  step 5 again and wrote that the day's ranking replaces the night's and that its six lines are
  used as they come. The second look gave lines A, B and F on the same qubits as the
  first, and other lines C, D and E. Its six lines were exported at 15:46:15 UTC. By then Joey and
  the main session had seen both rankings and their predicted repeat agreements. The table of
  predicted pass rates was computed after the export, for the second look's lines only. With his
  step 6 screens (15:53:21 UTC) Joey asked: "does this check if our threshold makes a false auto
  fail because the qubit agreement?". The main session answered (16:01:05 and 16:05:52 UTC) that the
  table simulates Stages 1 and 2 only and that the threshold 0.95 of the repeat agreement is not
  part of the check of a line. It gave its own estimate from the second look's calibration, not an
  output of the package: the largest final readout error of the eighteen qubits 0.0159 (limit
  0.050), the lowest predicted repeat agreement 0.9839 (threshold 0.95). It told him that his
  decision of 15 December 2026 to accept the plan with no changes stands unless he says otherwise.
  No rule, tolerance or limit was
  changed. The pre-registration's Section 11 lists the looks.
* **The adoption.** Not before 13 December 2026 (UTC). Before it: Joey reads the pre-registration of
  round 2 and this part; `verify.sh` ends OK in the round 2 folder; every place in the
  pre-registration marked as still to be filled before adoption is filled (the runner's gate
  refuses an adopted text that still holds one). Joey's first run of `verify.sh` there, on 15
  December 2026, ended FAILED (`SPEC.md`, 19.6). The condition asks for a run that ends OK on the
  corrected package. Joey's second run there, on 389f101 on 16 December 2026, showed in the lines
  he copied 19 test files with none failed and the paragraph that begins `OK:` (`SPEC.md`, 19.6).
  These documents were edited after that run, and `verify.sh` was not run again in the round 2
  folder after those changes.
* **The public steps.** In round 1 the adopted text was pushed to GitHub 92 seconds before the
  job was created, and no record with a DOI was made before the job (B8 had planned an upload of
  the adopted package before any data). Source of the 92 seconds: GitHub's record of the push
  (2026-12-12T15:45:59Z) against the job's creation at the service (2026-12-12T15:47:31Z), read on
  12 December 2026 by the session that worked through round 1's steps with Joey; the package
  itself holds only the job's time. For round 2, the push of the adopted text and, if Joey wants
  one, a public record of the adopted plan come after adoption and before Stage 0, each his
  decision at that moment (`README_RUN.md`); the runner does not check them.
* **What was done (16 and 17 December 2026, UTC).** The main session (an AI agent) put the filled
  pre-registration, with four other documents, into Joey's round 2 folder (17:01). Asked "Do you
  adopt the pre-registration of round 2
  as it stands in your folder?", with the offered answers "Adopt it" and "Not yet", Joey chose
  "Adopt it" (17:10:37). On that word the main session replaced line 3 of the pre-registration
  (17:11:46); Joey made the adoption commit d53a6e6 (17:39:56), and his `check-prereg` ended
  `READY`. Asked whether and where to push, Joey chose the offered answer "Same repository
  (Recommended)"; asked whether he wanted a record with a DOI before any job, he typed "we will
  do zenodo after data." The main session pushed d53a6e6 (17:44:37 to 17:44:41). Joey then sent
  Stage 0 (job created 17:47:28), Stage 1 and Stage 2, ran `look-again` and committed the results
  as 364bd03 (17 December, 00:03:44). `RESULTS.md` gives the verdicts.
* **Backups.** Where the backup copies of round 2's run folder are kept (outside the package's
  folder; round 1 used `math/quantum/su3_round1_backups`).
* **A second attempt** after a result of round 2: a deviation, labelled "not the first attempt",
  to be talked through first, as in round 1.
* **Two honest paths closed by the fixes of attack round 1 (part C, L26).** A job of other work
  recorded by mistake with `resolve-pending --id` leaves its stage unsendable in that folder, and
  a result that `fetch` refuses is never fetched again. Whether that was acceptable was Joey's
  decision before adoption. The main session's own view, written here as its view and not as
  the decision: both closed paths are remote, and it accepts them. A job id of other work can
  be recorded by mistake only if another job was created in the window of the submission, which
  the round's own rule forbids (no other job on this backend from this account). And a result
  that `fetch` refuses once is not fetched again so that no result is ever fetched until it
  suits. On 15 December 2026 (UTC) the main session asked him: "Do you accept the two closed
  paths, with nothing else changed in the plan?", and offered two answers, "Accept, no changes"
  and "Talk it through". Joey chose "Accept, no changes" (18:24:02 UTC); those words are the
  offered answer's, and he added none of his own. So both closed paths stand as accepted by him,
  and with this answer he asked for no change of a rule of round 2.
* **The build of round 2 and its checks.** `SPEC.md`, 19.6, records the build stage by stage,
  attack round 1, its fixes and the checks of those fixes. The pre-registration's Section 13 gets
  the final account at adoption.

Round 1's answers in part B that round 2 keeps unchanged: B3 (τ1 = 0.050), B4 (4,000 shots per
circuit), B5 (Stage 2 is sent after a Stage 1 PASS or FAIL), B6 (the lessons and gates not met,
accepted), B9 (no other work on the backend during the run; for round 2 from
2026-12-13T00:00:00Z).

### Joey's note of 13 December 2026

Joey wrote, as typed: "we can use ibm_fez and Iibm_kingston servers also if we wan't to test
multiple qpu's" (read here as ibm_fez and ibm_kingston). Recorded at his word. The backend of
round 2 stayed his choice until the lines step (`README_RUN.md`, step 5; he chose `ibm_kingston` on
16 December 2026, "What stayed open" above): it is the one backend that
`lines --backend` and the export name, and the parameter block pins it at adoption. A run on
another backend would be its own round, with its own pre-registration and its own adoption;
nothing in round 2 runs on two backends (stages on different backends are a deviation, Section 10
of the pre-registration).
