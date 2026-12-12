# Decisions: SU(3) one-plaquette device test, round 1

Written 2026-12-02 by the main Claude session, with A21 to A24 added on 2 and 3 December; A25,
the end of A24, B9 and the known limits in part C were written on 2026-12-08; the notes of
11 December under A6, B5 and B6 record the change Joey decided on that day (`SPEC.md`, section 18),
and those of 12 December under B5 and L15 the fixes after its checks (`SPEC.md`, 18.9). Part A records what was decided during the build and why; each of these can still be
changed before the pre-registration is adopted. Part B lists what only Joey can decide. Part C
lists what has never been tested against the real service, and the known limits of the locks and
labels.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed
beforehand. Nothing here bears on a Yang–Mills mass gap.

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
* *Evidence.* The parameter file pins the stored studies the pre-registration quotes;
  `verify.sh` re-derives them and passes from any location; a second program checks the exported
  circuits.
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

1. **The plan and the time left.** Read at `lines --backend`, before adoption. If the plan reads
   anything but "open" (the library reports "unknown" when its catalogue lookup fails), the
   runner refuses there and nothing has been spent or adopted. If the service gives no figure for
   the time left, the screen says so and the submission goes ahead.
2. **Gate randomisation and idle pulses around a mid-run measurement on the server.** The
   library's local mode ignores both options, so no rehearsal has exercised them. Stage 0 is the
   first test. A wrong result shows in its two known-answer circuits (then Stages 1 and 2 run with
   gate randomisation off). A job the service ends without results frees the stage; if it ended
   in ERROR or FAILED it also opens the fallback (a cancelled one does not).
3. **The instance check.** It reads the service's active instance and a private attribute of the
   backend object; the library's source has both, a real backend has not been asked.
4. **The job list.** After a failed submission the runner asks the account's job list whether a
   job exists. Whether a job created a second earlier shows there at once, and whether the
   service's clock and this laptop's agree, is not known. So after a failure of unknown kind the
   marker always stays and Joey's own look, several minutes later (the runner insists on one
   minute at least), decides; and at every fetch
   the runner looks again and reports a job it did not record.
5. **How processor time is counted** for a job with mid-run measurements, waits and 32 randomised
   copies per circuit. Guard: Stage 0's recorded usage is shown beside its estimate before
   Stage 1 is confirmed.
6. **The calibration snapshot** has been taken only from stored snapshots. If a real backend
   lacks a number, it is recorded as missing and `lines` goes on; `predict-passrate` then refuses
   and names the missing numbers.
7. **The fallback sampler** at 2,000 shots: never rehearsed at that size (A10).
8. **Shot rounding.** 2,048 and 1,024 shots are expected back; more than sent are kept and
   recorded, fewer are refused.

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
* **L2. Backup copies belong outside this package's folder,** and no command is run on one.
  Inside `hardware_run/` the runner takes a copy for a run folder. A stage sent from it by
  mistake makes the later of the two folders "NOT as pre-registered" from that stage on. A
  damaged copy there counts as an earlier attempt, so that every stage sent or analysed while it
  is there reads "NOT as pre-registered" although the run was clean; the screen shows this as a
  NOTE that begins "not the first attempt", not as a WARNING. Anywhere else in the package a
  copy would be committed with the results in step 12 (`.gitignore` leaves out its session file,
  which holds the instance identifier).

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
* **L4. Jobs the list does not show are not seen:** jobs sent from another account or through
  another instance. The runner reads the pinned instance's list for this backend, with no filter
  by program or tool. Whether IBM's list for an instance also shows jobs sent through it by
  another user or with another key has not been tested against the service. Use only the pinned
  instance for the run, and send nothing else to this backend from this account through any
  instance.
* **L5. A slow job list.** IBM's job list may show a new job only after a delay. If the delay
  lasts beyond the last `look-again` of step 12, the job of a lost submission can go unseen.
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

*The package's own check*

* **L15. `verify.sh` and the time of day.** The runner's tests take as the adoption date the UTC
  date on which their file is started, and they date some records and jobs back to simulate
  waiting. One new test would for that reason fail whenever its file is started after 00:00 UTC
  (4 pm Pacific standard time) and reaches it before 01:00 UTC; a run with the clock of the test
  process moved to 00:20 UTC showed this, and the test was changed (`SPEC.md`, 17.6). With the
  clock moved in the same way, all 88 runner tests pass when started at 00:01 UTC and when
  started at 23:45 UTC and run across 00:00 UTC. Not every test was tried at every minute, and
  the other test files were not tried with a moved clock. Two tests
  (`test_z_hand_recorded_job_that_ended` and `test_zz_hand_recorded_job_that_ended_in_stage1`)
  fail without any fault in the package when their file is started after 00:00 UTC and reaches
  them within two minutes: their stray job, dated two minutes back, then lies before the
  adoption date and is not in the job list. In a whole run they are reached roughly half an hour
  after the file starts, so `verify.sh` does not meet this; the two tests were left as they are.
  *12 December 2026: the runner tests now number 95 (`SPEC.md`, 18.7 and 18.9). The seven new
  ones were not run with the clock of the test process moved. `test_zzz_between_a_stage1_fail_and_stage2`
  dates records two hours back, as `test_zz_job_between_two_stages` does. The whole file, as it was
  with 92 tests before the fixes of 18.9, was run across 00:00 UTC by one check of 12 December
  with no failure; that is one run, not a test of every minute.*
  No other failure of this kind was found. Treat every failure of `verify.sh` as real, and show
  Claude.
* **L16. The joint comparison reads a result file (12 December 2026).** When Stage 2 is analysed,
  the runner takes Stage 1's verdict for the joint comparison with Z3 from `stage1/result.json`,
  not from the session record that opened Stage 2. If that file is changed by hand to read PASS
  after a Stage 1 FAIL, the joint comparison is made and written, with no deviation. The verdicts
  and labels of both stages do not depend on it, and no sequence of the runner's own commands was
  found that makes the file and the record disagree. Found by the pass of 12 December (`SPEC.md`,
  18.10) and left as it is: one more limit of the kind the pre-registration's Section 10 names (a
  file changed by hand).
