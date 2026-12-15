# Pre-registration, round 1: one SU(3) plaquette on an IBM Heron device (a device test)

Status: ADOPTED 2026-12-12 by Joey Messina

Drafted 2026-12-02 from `SPEC.md` (sections 1 to 18, the last of 11 and 12 December) and `DECISIONS.md`.
A draft has no force. It takes effect when it is adopted before any data of this round exist: line 3 above is replaced with
the word ADOPTED, the date and the name (the exact form is in `README_RUN.md`, step 8), and this
file is committed. The runner refuses a real submission until then, and it keeps this file's sha256
and commit with every job. Joey decides what to change before adopting it (`DECISIONS.md`, part B).

Everything here was produced by AI agents (Section 13). Nothing has been run on a device.

## 1. What is tested, and what is not

Three jobs on one IBM Heron device, each on two lines of three qubits:

* **Stage 0**: a witness (does each bit land where the analysis expects it) and a check of the
  mid-run measurement, called a "look" below.
* **Stage 1**: one SU(3) plaquette with no charges, cut down to four states (two qubits). The
  lowest state is prepared. It is then either looked at or not: a look measures, in the middle of
  the circuit, the one qubit that says whether quark-type flux runs round the plaquette. Then a
  computed evolution is applied for a set time (or real steps are run), and both qubits are read.
* **Stage 2**: one plaquette with a fixed quark-type charge at one corner and the opposite charge
  at the opposite corner, cut down to three states (two qubits): the flux line on one path, on the
  other path, or on both. A look asks "which path". In runs where it finds the line on one path,
  the chance of finding it on the other path afterwards rises and falls with time.

**Every arm is a device test.** The outcome of every circuit on a perfect device is fixed by the
circuit and was computed exactly before any run (`predictions/`). A PASS or a FAIL is a statement
about this device running these circuits with the options of Section 3, on the day of the run.

It is **not** a statement about a Yang–Mills mass gap, about confinement, or about any hypothesis
of the Lean library; no run of this size bears on those. It is not a statement about SU(3) gauge
theory either, not even about the two cut-down models: their behaviour on a perfect device was
computed exactly beforehand. How far those models are from larger models of the same plaquette
was also computed classically (Section 2). A FAIL says nothing about SU(3), and a PASS shows
nothing the classical computation did not already fix.

What a run can show is narrower: whether the device carries a look between two operations of a
small gauge-theory circuit and returns the contrast between "looked at" and "not looked at" that the
circuit fixes. One caution about that contrast: a look is not the only thing that makes the later
reading move. Flipping the phase of the looked-at qubit at random on half the runs, with no
measurement, gives the same later reading. The package builds this control from two arms: F flips
the phase on every run, U does not flip it, and the average of F and U equals the looked arm's
second reading. What a look adds is the record: the first and the second reading can be compared
run by run.

In the looked arms the waiting time is not run step by step: for each time t the evolution was
computed on a laptop, and the device applies it as three two-qubit gates. Only the step-by-step
arms make the device carry out the evolution itself.

## 2. Models and circuits

Lattice spacing 1. g² is the coupling of the Hamiltonian form (large g² = strong coupling).

**Stage 1.** Loop states 1, 8, 3s, 6s of one plaquette, where 3s = (3 + 3bar)/√2 and
6s = (6 + 6bar)/√2 are the combinations that stay the same when the direction of the flux round
the loop is reversed. In code order (1, 8, 3s, 6s) = bit patterns q1 q0 = 00, 01, 10, 11:

    H1 = g² · diag(0, 6, 8/3, 20/3) − (1/(2g²)) · W1
    W1[0,2] = W1[1,2] = W1[1,3] = √2,  W1[2,2] = W1[2,3] = 1,  symmetric, all other entries 0

The reading is A = +1 on (1, 8) and −1 on (3s, 6s): Z on q1. We call q1 the triality bit: it says
whether the loop carries quark-type flux (3s or 6s, reading −1) or not (1 or 8, reading +1).
Couplings g² = 1.0 and 1.5.

**Stage 2.** States P1 (line on path 1), P2 (path 2), J (both), bit patterns 00, 01, 11; the
pattern 10 is unused:

    H2 = (g²/2) · diag(8/3, 8/3, 16/3) − (1/(2g²)) · [[0, 1/3, 1/√3], [1/3, 0, 1/√3], [1/√3, 1/√3, 0]]

The unused pattern is decoupled and given J's energy. The path coherence
X = |P1⟩⟨P2| + |P2⟩⟨P1| says how far the line is in a superposition of the two paths: +1 for an
equal in-step superposition, −1 for an equal out-of-step one, 0 when the line is on one path or in
a random mix of the two. It is read after a Hadamard on q0. Couplings g² = 2.0 and 1.5.

**How far the cut-down models are from larger ones** (classical, reported in
`checks/thrown_away_output.txt`; no rule uses it). Stage 1 against a far larger model of the same
plaquette (more than a hundred flux types instead of four): the lowest energy agrees to
1.7 × 10⁻⁴ at g² = 1.0 and 1.6 × 10⁻⁶ at 1.5. At g² = 1.0, after a look that finds A = +1 (chance
0.91) the later reading differs by at most 0.010 at the scored times; after one that finds A = −1
(chance 0.09) by up to 0.065 at the scored times and 0.10 at t = 7. At g² = 1.5 all of these are
below 0.003 at the scored times. Stage 2 against 18 states: the chance of finding P2 after a look
that found P1 differs by up to 0.006 at g² = 2.0 and by up to 0.032 at g² = 1.5 (at t = 18.1),
close to the tolerance of Section 6. The device is scored against the cut-down circuits, so these
differences do not enter a verdict. They describe how closely the cut-down circuits, and so their
exact predictions, follow one SU(3) plaquette; a PASS adds nothing to that.

**Building blocks.** PREP: the lowest state of H, prepared exactly from |00⟩ (one two-qubit gate).
WAIT(t): exp(−iHt) compiled as one two-qubit operation (three two-qubit gates on the device,
whatever t is; two for the twin's wait in Stage 1; it is not a sequence of time steps). STEPS(n):
n real steps in which the parts of H are applied in turn, in a symmetric order (`SPEC.md`
section 1); step length 0.2 in Stage 1 (22 two-qubit gates per step) and 0.5 in Stage 2 (14 per
step). LOOK: a measurement into the register `mid`, with nothing later depending on its result.
READ: the final measurement into `fin`. Barriers keep these blocks apart at every compiler level.

**Stage 1 arms**, for each coupling; times T5 = 0.5, 1.0, 1.25, 2.0, 3.0:

| arm | circuit | role |
|---|---|---|
| L at T5 | PREP, LOOK, WAIT(t), READ | **scored**: second reading; correlation of first and second reading |
| L at t = 7.0 | the same | reported |
| Ustep, n = 2, 4 | PREP, STEPS(n), READ | **scored**: ⟨A⟩ |
| Lstep, n = 2, 4 | PREP, LOOK, STEPS(n), READ | **scored**: second reading; correlation |
| Ustep, Lstep, n = 8, 12 | the same | reported |
| refU, refL, n = 2, 4, 8, 12 | as Ustep, Lstep with n/2 steps forward and n/2 back | references of the same depth |
| U | PREP, READ | reported (a state preparation) |
| Kp, Km at T5 | PREP, S or S† on q1, WAIT(t), READ | reported: the response of the reading to a small push, (Km − Kp)/2 |
| Q at T5 | WAIT(t) from |00⟩, READ | reported |
| F at T5 | PREP, Z on q1, WAIT(t), READ | reported: its average with U must equal L's second reading |
| I at t = 1.0, 2.0 | PREP, a wait of one measurement length, WAIT(t), READ | reported: the cost of waiting |
| Z3L at T5 and 7.0, Z3U (g² = 1.0 only) | L and U built from the Z3 twin (Section 7) | reported |

**Stage 2 arms**, for each coupling; times 5, 10, 15, 20 at g² = 2.0 and 6.7, 10.3, 11.8, 18.1 at
g² = 1.5:

| arm | circuit | role |
|---|---|---|
| M | PREP, LOOK (both qubits), H on q0, READ | **scored**: X over all runs (0 on a perfect device) |
| T at the four times | PREP, LOOK, WAIT(t), READ | **scored**: the chance of P2 among runs whose look found P1 |
| Nstep, n = 4 | PREP, STEPS(4), READ, in two readings (plain; H on q0) | **scored**: P(P1), P(P2), X |
| Nstep, n = 8 | the same | reported |
| refN, n = 4, 8 | n/2 steps forward, n/2 back, two readings | references |
| Gz, Gx | PREP, READ; PREP, H on q0, READ | reported (state preparations; Gx gives X without a look) |
| F | PREP, Z on q0, H on q0, READ | reported: its average with Gx gives X = 0 |
| I | PREP, a wait of one measurement length, H on q0, READ | reported |
| Z3Gz, Z3Gx, Z3T at the four times (g² = 2.0 only) | built from the Z3 twin | reported |

Every stage job also holds its own readout calibration circuits. `cal_fin0` (|00⟩, READ) and
`cal_fin1` (X on both, READ) give the two error rates of each final bit. `cal_mid0` and `cal_mid1`
(|0⟩, or X on the looked qubits; LOOK; READ) give those of each mid-run bit. In the recorded form
of Section 4, `cal_rec0` and `cal_rec1` give those of the spare qubit. In Stage 0 the mid-run bit
of a look on a qubit uses that qubit's own "prepare, look, read" circuits.

Only arms in which the device does more than apply computed gates are scored: a look between two
operations, or real steps. Arms with neither (in Stage 1: U, Kp, Km, Q, F, I; in Stage 2: Gz, Gx,
F, I) are reported, not scored. The times at g² = 2.0 are equally spaced, so those readings
cannot tell a swing from one whose frequency is shifted by 2π/5; no comparison of Section 7 leans
on that.

**The jobs.** Stage 0: 16 circuits. Stage 1: 101 (103 in the "recorded" form of Section 4).
Stage 2: 44. Two-qubit gates per circuit after compiling, asserted by the runner for every circuit:
1 for PREP alone; 3 or 4 for arms with one WAIT (5 in the recorded form); 1 + 22n for Stage 1's
step arms (45 and 89 at the scored n = 2, 4; 177 and 265 at n = 8, 12), and 2 + 22n in the
recorded form; 1 + 14n for Stage 2's (57 at n = 4; 113 at n = 8). The list of circuits is
`predictions/circuit_list.json`; the files that are sent are the exported OpenQASM 3 files pinned
in Section 11.

## 3. Device and execution

* **Backend.** The one named in Section 11. The parameter file pins the exported circuits for
  that backend and no other.
* **Lines.** Two lines of three coupled qubits x – y – z with no qubit in common, taken from the
  backend's calibration data by a fixed rule with no processor time (`lines --backend`): every
  line is scored by the mean two-qubit error of its two couplers plus half the mean readout error
  of its three qubits; a line with a readout error of 0.05 or more or a coupler error of 0.02 or
  more goes last; the best line and the best line disjoint from it are taken. q1 sits on the
  middle qubit y, q0 on the end z with the better coupler to y, the spare on x. The lines are
  those of the day of the export and stay fixed by the pinned files; a line chosen by hand is a
  deviation, and how the lines were chosen is recorded with the export. Every circuit runs on
  both lines, with half of its shots on each. The calibration numbers of the six qubits are
  stored on the day of the export and again with every job.
* **Software.** qiskit 2.6.1, qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, numpy 2.5.4,
  scipy 1.18.1. The runner refuses a submission or an analysis on other versions.
* **Compiling.** Optimisation level 1, seed 2026. The runner refuses a circuit whose two-qubit
  gate count differs from the pinned one, and one that holds a conditional operation or a reset.
  Before adoption a second, separately written program (`checks/export_independent.py`) must
  reproduce every prediction from the exported files of the named backend.
* **Options.** The sampler of the SU(2) round (`SamplerV2`), with three settings. "Gate
  randomisation" on: random Pauli gates are inserted before and after each two-qubit gate, chosen
  so that the ideal circuit is unchanged. The same for measurements off. Short pulses on idle
  qubits, which protect them while they wait (XY4), on. The number of randomised copies is left
  at the service's default. No operation anywhere depends on a measured outcome.
* **Shots.** 4,000 per circuit in Stages 1 and 2 (2,000 on each line); 2,000 in Stage 0 (1,000 on
  each line). If the service returns more shots than were sent (it rounds up to whole
  randomised copies: 2,048 and 1,024 are expected), they are all used and their number is
  recorded; fewer are refused.
* **Order and locks.** One job per stage. Stage 0 first. Stage 1 is sent only after Stage 0's
  validation reads PASS. Stage 2 is sent after Stage 1's analysis has a verdict, PASS or FAIL,
  whichever it is, so that Stage 2 gets its own verdict (Joey's decision of 11 December 2026);
  a Stage 1 analysis that reads NO VERDICT opens nothing. Only an analysis made
  with the code, the predictions, the parameter file and this file exactly as they were when the
  job was sent can open a lock. An analysis made after any change of those is written to separate
  files, is labelled "NOT as pre-registered", and opens nothing. Every job of a folder is sent
  under the same four things; the runner refuses otherwise. Before it sends a later stage, the
  runner computes the earlier stages' verdicts again from the stored counts and refuses unless
  they agree with the records, Stage 0's reads PASS and, before Stage 2, Stage 1's reads PASS or
  FAIL.
* **Days.** Stage 0 is sent within 14 days of the adoption date, and each later stage within 7
  days of the time the stage before it was fetched (dates and times in UTC). A stage sent later
  carries the deviation "sent late".
* **Time left.** The runner reads how much processor time the service says is left. A stage is
  not sent when that figure is below 1.5 times the stage's estimate (Section 9). If the service
  does not give the figure, the screen says so and the submission goes ahead.
* **Before the question "yes".** The runner runs the library's own checks on the job (registers,
  device gates, faulty qubits, the request as bytes). A failure there sends nothing.
* **Fallback.** The client-side sampler of the same library may send a stage in two cases only:
  the service answered the first sampler's submission with a refusal of the request itself (or the
  library refused it before sending), and the account's job list then showed no job; or a job of
  the first sampler ended at the service in ERROR or FAILED without results. Under the fallback
  the idle controls (arm I, reported only) are left out of the job; that is a consequence fixed
  here, not a deviation. A fallback that was itself refused is not tried again. If Stage 0 has
  switched gate randomisation off (Section 4), the fallback cannot carry a stage and the stage is
  not sent.
* **Other failures at sending.** After any other failure at sending the runner cannot tell
  whether a job exists, and the stage stays blocked. The user looks at the account's job list and
  either records the job's id (the runner checks it with the service) or states, at the terminal,
  that there is none. Both are recorded. An id recorded by hand is a deviation (Section 10).
* **The account's job list.** At every submission and every fetch, and once more before the
  results are committed, the runner compares the account's whole list of jobs on this backend,
  from 00:00 UTC of the adoption date to a quarter of an hour after the last submission, with the
  jobs the package records in any folder. A job that the package does not record is listed with
  every result of that folder as a deviation; so is a look at the list that could not be read,
  until a later look succeeds. The labels of all stages follow the latest look; the verdicts do
  not change. From 00:00 UTC of the adoption date until the results are committed, no other jobs
  are therefore to be sent to this backend from this account, through any of its instances.
* **The clock.** These looks rely on this computer's clock. The runner warns before "yes" when
  the system does not report its clock as synchronised; a stage sent past that warning carries
  it as a deviation. At every fetch the runner compares the time at which the service says it
  created the job with the span of time in which this computer sent it; a creation time more
  than five minutes outside that span is a deviation of every result of the folder.
* **Which job counts.** Only the earliest-sent job of a stage that is not recorded as ended
  without results counts as the pre-registered one, whether or not it has returned results yet.
  A job has ended without results when the service reports it as ERROR, FAILED or CANCELLED and
  `fetch` has recorded that. The stage may then be sent again in the same folder, on the same
  lines and the same pinned files. Every ended job is listed with the result, and a cancellation
  by the user is reported with its reason. If any other folder under `hardware_run/` holds an
  earlier job or an unresolved submission of the same stage, the runner says so before "yes" and
  labels the later job "not the first attempt", a deviation that every later stage of that folder
  carries. A record in another folder that is the same submission as one of this folder's (the
  same job id or, for a submission without one, the same time of its marker) is a copy of this
  folder's record; it is listed with the result and is not an earlier attempt. A FAIL is a
  result; it is not run again under this file.
* **Raw results.** `fetch` stores the result as the service returned it before checking it. Each
  stage's result is committed with its folder before anything in the package is edited.
* **How the round ends.** The round is reported stage by stage as PASS, FAIL, NO VERDICT or NOT
  SENT, each with its reason. It ends when Stage 0 fails; when Stage 1 is NO VERDICT (Stage 2 is
  then not sent); when a stage is not sent within its limit of days, for whatever reason (too little
  time left, a refused fallback, a qubit of the pinned lines reported faulty); or when `fetch`
  refuses a result that came back (that stage is then NO VERDICT, and the raw result is kept and
  reported). A Stage 1 FAIL does not end the round: Stage 2 is then sent as after a PASS, within
  7 days of the fetch of Stage 1 (Section 6 says how the two verdicts are read). Anything done
  after the round has ended, in any folder, is a new attempt: it is
  labelled as such and reported beside the first.

## 4. Stage 0: witness and look check

Sixteen circuits on the three qubits of each line: all zeros; one flip on each qubit in turn;
readout calibration; for each model qubit, "prepare 0 or 1, look, read" and "flip, look, flip
back, read"; a neighbour held in a superposition while the other qubit is looked at; and two
circuits with one two-qubit gate and one look whose outcome is certain on a perfect device
(the "known-answer" circuits).

**Rule.** PASS if, on each of the two lines, every circuit with a certain outcome other than the
two known-answer circuits has that outcome as its most frequent one (the mid-run bit included, raw
counts), and every final readout error of the three qubits, of both kinds, is below 0.05.
Otherwise FAIL, and Stages 1 and 2 stay locked in that folder; a new Stage 0 anywhere is "not the
first attempt".

**Consequences fixed in advance** (they apply when Stage 0 passes):

1. The repeat agreement of a look on a qubit is the raw fraction of runs in which the mid-run
   read and the final read of that qubit agree, averaged over the two preparations. If it is
   below 0.95 for q1 on either line, Stage 1 uses the "recorded" form: the look is replaced by a
   copy onto the spare qubit, which is read at the end.
2. If it is below 0.95 for q0 or q1 on either line, Stage 2's looked arms (M and T) are dropped
   and Stage 2 is reported without a verdict.
3. If a known-answer circuit fails (its most frequent outcome, mid-run bit included, is not the
   certain one, on either line) while everything else passes, Stages 1 and 2 run with gate
   randomisation off.

A repeat agreement without a value on a line counts as below 0.95. The consequences are
independent: any of them may apply together.

On the three stored device snapshots the lowest repeat agreement on the chosen lines is 0.981 in
the error model (0.978 in a sampled rehearsal). The threshold 0.95 corresponds to a readout error
of about 2.6% per read. `lines --backend` prints the agreement that the day's calibration predicts
for each model qubit, so that a likely consequence is known before Stage 0 is sent; a real look
can still be worse than the calibration says.

## 5. Analysis

1. **Readout correction.** One 2 × 2 matrix per classical bit and per line, from the same job's
   calibration circuits; the final read and the mid-run read of a qubit have separate matrices.
   The joint distribution of a circuit's bits is corrected by inverting the matrices bit by bit.
   Nothing is clipped: corrected weights may be slightly negative and are used as they are. A
   matrix whose two error rates add up to 0.98 or more is not inverted.
2. **Unused pattern (Stage 2).** Runs whose final read is 10 are left out of a plain reading and
   their rate is reported. In an X reading, X = [N(fin = 00) − N(fin = 01)] / N(all runs): runs
   with q1 = 1 count in the denominator only.
3. **Step arms.** Each number of a step arm is corrected with the same number of its reference
   circuit of the same depth: value = measured × (reference predicted / reference measured),
   where "measured" means after the readout correction of point 1. If a reference is measured
   below 0.02 in size, there is no value.
4. **Lines.** The two lines are analysed separately and then averaged with equal weight; counts
   are never pooled across lines. A number that is a chance among selected runs (T's chance of P2
   among runs whose look found P1, leaving out runs whose final read is 10) is the ratio of
   corrected weights within one line, and the two lines' ratios are then averaged. A data set
   that does not hold exactly two lines gets no verdict.
5. **When a number has no value.** On a line: when the circuit, its reference or a calibration
   circuit it needs is missing or has no shots; when any bit the circuit records has a readout
   matrix that is not inverted (point 1), even if the number does not use that bit; when it is a
   chance among selected runs and the corrected weight of the selection is not positive; or when
   it is not finite. A number missing on either line has no value.
6. **Error bars** (reported; no rule uses them): a bootstrap over the shots of every circuit,
   calibration circuits included (200 replicates, seed 20261202), and the difference between the
   two lines. They do not include variation between the randomised copies of a circuit.

## 6. The rules (the only verdicts)

**Stage 1.** D1 is the largest |measured − predicted| over the 32 scored numbers below.
**PASS** if every one has a value and D1 ≤ 0.050; **FAIL** otherwise. In the recorded form the
same rule applies to the same 32 numbers of the recorded circuits.

**Stage 2.** D2 is the largest |measured − predicted| over the 16 scored numbers below.
**PASS** if every one has a value and D2 ≤ 0.040; **FAIL** otherwise.

The rules apply to the point estimates. A scored number without a value counts as a failure. D is
computed from unrounded values and compared with the tolerance with an allowance of 10⁻¹² for
rounding in the computer; there is no other slack, and printed values are rounded for display
only.

**How the verdicts of Stages 1 and 2 are read together** (fixed here before any data; Stage 2 is
sent after a Stage 1 PASS and after a Stage 1 FAIL, Section 3). Each stage has its own verdict
under its own rule, and each is reported as it stands. There is no verdict of the round as a
whole and no overall PASS. Stage 0's verdict opens the later stages, and its consequences fix how
they are run (Section 4); it is not combined with theirs.

Below, a stage "passed" when every one of its scored numbers had a value within its tolerance,
and "failed" when at least one of them was outside its tolerance or had no value (the rules above).

* Stage 1 PASS, Stage 2 PASS: both stages passed.
* Stage 1 PASS, Stage 2 FAIL: Stage 1 passed; Stage 2 failed.
* Stage 1 FAIL, Stage 2 PASS: Stage 1 failed (at least one of its 32 scored numbers was more than
  0.050 from its prediction or had no value). The Stage 2 PASS means only that Stage 2's 16 scored
  numbers were within 0.040 on a device that missed Stage 1's tolerance on the same lines. It does
  not soften or outweigh the Stage 1 FAIL, and it says nothing about Stage 1's arms.
* Stage 1 FAIL, Stage 2 FAIL: both stages failed, each by its own rule.
* Stage 1 PASS or FAIL, Stage 2 NO VERDICT or NOT SENT: Stage 1's verdict is reported alone, and
  Stage 2 is reported as NO VERDICT or NOT SENT with its reason (Sections 3 and 4; for example,
  Stage 2 has no verdict when Stage 0 has dropped its looked arms).

What this text takes from the two stages together keeps the conditions it had when Stage 2 could
follow only a Stage 1 PASS. The joint comparison with Z3 theories of Section 7 (Stages 1 and 2 at
g² = 1.5 together; reported, no verdict) is made, as before, only when Stage 1 has passed, whatever
Stage 2's verdict; after a Stage 1 FAIL it is not made, and the Stage 2 result says so. The row "passes both
Stage 1 and Stage 2" of Section 8 is the chance of two PASSes, not a rule. A Stage 2 result after a
Stage 1 FAIL carries no deviation for that reason; its label follows Section 10 as for any stage.

Predicted values, Stage 1 (second reading / correlation):

| g² | L, t = 0.5 | t = 1.0 | t = 1.25 | t = 2.0 | t = 3.0 |
|---|---|---|---|---|---|
| 1.0 | 0.6646 / 0.7721 | 0.4136 / 0.4577 | 0.3222 / 0.3683 | 0.5898 / 0.7086 | 0.7414 / 0.8729 |
| 1.5 | 0.8910 / 0.9186 | 0.8559 / 0.8838 | 0.9032 / 0.9332 | 0.9324 / 0.9618 | 0.9191 / 0.9476 |

| g² | Ustep n = 2 | Ustep n = 4 | Lstep n = 2 | Lstep n = 4 |
|---|---|---|---|---|
| 1.0 | 0.8203 | 0.8186 | 0.7119 / 0.8392 | 0.5101 / 0.5659 |
| 1.5 | 0.9666 | 0.9650 | 0.9103 / 0.9387 | 0.8437 / 0.8700 |

Predicted values, Stage 2:

| g² | M: X | T at the four times (in order) | Nstep n = 4: P(P1) | P(P2) | X |
|---|---|---|---|---|---|
| 2.0 | 0 | 0.1897, 0.6145, 0.9497, 0.9373 | 0.4972 | 0.4972 | 0.9943 |
| 1.5 | 0 | 0.5544, 0.9132, 0.9937, 0.5305 | 0.4909 | 0.4909 | 0.9818 |

The binding values are those of `predictions/predictions_stage1.json` and
`predictions/predictions_stage2.json` (to all digits); the tables round them. They are the exact
values of the circuits as built: for the step arms, the values of the step circuits, not of
continuous time. A second, separately written program reproduces every stored number to 6 × 10⁻¹⁴
(`checks/predictions_independent.py`), and a third reproduces them from the exported files
(`checks/export_independent.py`).

**Where the tolerances come from.** Not from the physics. They are the smallest values, on a grid
of 0.005, at which a simulated device with exactly the errors of a stored snapshot passes at least
95% of the time on each of three snapshots (FakeMarrakesh, FakeKingston, FakeAachen) at 4,000
shots (Section 8). The margin is thin: the estimates carry a sampling error of about 0.001 to
0.002, and in the recorded form of Stage 1 one snapshot comes out just under the target (0.948 on
FakeKingston). Which snapshots count is also a choice: on a fourth stored snapshot, FakeFez, the
same kind of device passes Stage 1 only 84 times in a hundred, and 95% would need a tolerance of
0.060. The tolerance and the claim "a faithful device passes" come from the same simulation, by
construction.

## 7. Reported without a verdict

* **The Z3 twin.** The twin is the Z3 theory at the same couplings (`SPEC.md` section 1); its
  circuits are run as arms of their own and compared with their own predictions. The twin's scored
  numbers differ from SU(3)'s by up to 0.144 in Stage 1 at g² = 1.0 (only 0.012 at g² = 1.5), and
  by up to 0.739 and 0.453 in Stage 2 at g² = 2.0 and 1.5. So a PASS of a stage also says that the
  device did not return the twin's numbers. The twin has no verdict of its own; the only verdicts
  are those of Section 6.
* **Z3 theories with their couplings free.** The family has two numbers: e, the electric cost of
  one unit of flux on one link, and x, the plaquette coupling, the same pair with and without the
  fixed charges (`code/su3z3.py`). The analysis reports the theory of this family closest to the
  measured scored numbers, searched on the range 0 < e ≤ 40, |x| ≤ 15: for each stage alone, and
  for Stages 1 and 2 at g² = 1.5 together (this joint fit only after a Stage 1 PASS: Section 6).
  Every Z3 number is taken as the analysis would report
  it for a device running that theory, the correction of the step arms included. What the search
  found beforehand:
  - Fitted to one stage alone, such a theory lies within 0.0015 of the SU(3) predictions (Stage 1
    at g² = 1.5), 0.0023 (Stage 2 at 1.5), 0.032 (Stage 1 at 1.0) and 0.0004 (Stage 2 at 2.0):
    every one inside the tolerance. So no single stage separates SU(3) from this family.
  - Fitted to both stages at g² = 1.5 together, the closest theory found on the range is 0.077
    away (e = 0.488, x = −0.163). Most of that comes from the step-by-step arms: without them the
    closest theory found is 0.038 away. In the closest theory the unlooked path coherence has
    the opposite sign (−1.00 against +0.98); the correction of the step arms hides that in the
    scored numbers, and the reported arm Gx shows it. On twice the range the closest found is
    0.065 away (e = 78.6, x = 27.6).
  - These are results of a search over one family and one range: "not found", not "does not
    exist". Wider ranges give closer theories, and a reviewer's argument (review; not reproduced
    in the package) puts the family within both tolerances when the couplings are unbounded. A Z3
    theory with one more number, a plaquette coupling of its own for the charged plaquette,
    matches both stages within 0.011 (review; the figure was reproduced with the package's own
    functions). The comparison therefore rests on one tie, the same plaquette coupling with and
    without the charges, and holds on the stated range only.
  - How to read the reported fit. The fitted Z3 theory has two couplings fitted to the measured
    numbers; SU(3) has none. A fitted Z3 theory that lies closer to the data than SU(3) is to be
    expected from shot noise alone, and is not evidence for Z3 or against SU(3).
* **Identities and controls.** Stage 1: the average of the two kicked arms and the average of F
  and U against L's second reading; I against U; the response (Km − Kp)/2; the ratio of the
  kicked arms' weight to the looked arms' weight at the fitted frequency (a consistency check,
  not a thermometer). Stage 2: the average of F and Gx against M; I against Gx. The first
  frequency fitted to L's correlation at the six times, and its distance from the twin's in
  bootstrap standard deviations (a distance in standard deviations is not a test). The arms at
  t = 7.0 and at 8 and 12 steps. Stage 0's repeat agreement, mid-run readout errors and the
  neighbour's coherence under a look. Every other number of every circuit, in a table.
* **What the cut-down discards** (`checks/thrown_away.py`; classical).

No other number is presented as a finding of this round unless it is labelled "not
pre-registered".

## 8. What the rules can and cannot detect (simulated beforehand)

Exact noisy outcome probabilities of every circuit under the stored snapshots, then shot noise
drawn 10,000 times per case (`rehearsal/passrates/`). At 4,000 shots per circuit, on
FakeMarrakesh / FakeKingston / FakeAachen:

| simulated device | passes Stage 1 | passes Stage 2 |
|---|---|---|
| faithful to the snapshot | 0.958 / 0.955 / 0.974 | 0.971 / 0.969 / 0.971 |
| the same, second estimate with 40,000 trials | 0.959 / 0.956 / 0.974 | 0.972 / 0.972 / 0.973 |
| faithful, Stage 1 in the recorded form (40,000 trials) | 0.952 / 0.948 / 0.971 | |
| faithful, passes both Stage 1 and Stage 2 | 0.930 / 0.925 / 0.946 | |
| faithful to the snapshot FakeFez | 0.836 | 0.961 |
| every rotation angle 10% short | 0.00 | 0.00 |
| the Z3 twin in place of SU(3) | 0.00 | 0.00 |
| the closest Z3 theory for both stages at g² = 1.5 (stated range or twice it) | 0.000 | 0.000 to 0.003 |
| Z3 theories fitted to each stage separately (not one theory) | 0.68 to 0.70 | 0.97 |
| all error rates 1.5 times the snapshot's | 0.874 / 0.864 / 0.930 | 0.961 / 0.960 / 0.972 |
| two-qubit errors twice the snapshot's | 0.814 / 0.850 / 0.905 | 0.959 / 0.961 / 0.969 |
| readout errors twice the snapshot's | 0.946 / 0.939 / 0.972 | 0.968 / 0.966 / 0.969 |
| mid-run read twice as bad | 0.955 / 0.950 / 0.975 | 0.973 / 0.970 / 0.971 |

In the row "closest Z3 theory for both stages", one theory serves both stages at g² = 1.5; at
g² = 1.0 and 2.0 each stage has its own best fit, and the failure comes from the g² = 1.5 numbers.
A Z3 theory with a third coupling (Section 7) passes both rules about 96 times in a hundred in a
reviewer's simulation of a perfect device, against 98 for SU(3) (review): the rules do not
separate SU(3) from that wider family.

In words. A device with exactly a snapshot's errors fails Stage 1 by chance (the finite number of
shots, on top of those errors) about 3 to 5 times in a hundred. A device whose errors are 1.5
times larger fails about 7 to 14 times in a hundred. So a FAIL makes "worse than its snapshot"
somewhat more likely, but cannot rule out bad luck; it is still the pre-registered result. A FAIL
may come from one line alone; the per-line values in the result show which. In every one of
10,000 simulated trials the rules failed a device with every rotation angle 10% short, and a
device running the Z3 twin. They do **not** catch a device that is moderately worse than its
snapshot: with errors 1.5 times larger it still passes Stage 1 86 to 93 times in a hundred. Stage
2 passes about 96 times in a hundred even with two-qubit errors twice the snapshot's, so a Stage 2
PASS says little about how good the device is. Neither rule sees a mid-run read twice as bad,
because the job's own calibration absorbs it; Stage 0's repeat agreement is the number to read
for that. A PASS therefore means "within these tolerances", not "a good device". Stage 2 is sent
after a Stage 1 FAIL as well (Section 3), so a Stage 1 FAIL by chance does not leave Stage 2
unsent; a faithful device passes both stages 92 to 95 times in a hundred.

**What the correction of the step arms does, and what it cannot see.** The step arms (12 of the
32 numbers of Stage 1, 6 of the 16 of Stage 2) are scored after the correction of Section 5,
point 3, which absorbs the decay that a step circuit and its reference share. In the faithful
FakeMarrakesh rehearsal it moves the step arms from up to 0.125 off to 0.010 off. A PASS of a
step arm therefore says that the step circuit agrees with its prediction after rescaling by its
own reference, not that the steps ran within the tolerance. The correction cannot see an error
that cancels between the forward and the backward half of the reference, and it miscorrects noise
that acts differently on the two circuits. The looked arms L and T and arm M are not corrected in
this way.

**What the simulation leaves out.** It is exactly the simulator's own model of each snapshot:
random gate errors, decay while waiting, classical readout errors. It leaves out what a snapshot
does not hold: drift between calibration and data circuits, leakage, the effect of a look on its
neighbour beyond the stored waiting noise, and variation between the randomised copies of a
circuit. Each would lower the pass rate. For the last, a reviewer's estimate on one circuit with
assumed error sizes (review): coherent phase errors of 0.01 to 0.02 radians on the two-qubit
gates (and, for the lower end, on single qubits too) could lower the faithful Stage 1 pass rate
from 0.96 to between 0.95 and 0.88.

**Where the figures come from.** The rows of the table are stored in
`rehearsal/passrates/study.json`, pinned by sha256 in the parameter file, and re-derived by
`verify.sh`. The Z3 figures of Section 7 are stored and pinned, not re-derived. Figures marked
(review) come from the review reports and are not reproduced by the package.

Before adoption the same simulation is run for the real lines from the calibration read at
`lines --backend` (`predict-passrate`); its figures are copied into Section 11. They are
information for the decision to adopt; no rule uses them.

## 9. Processor time

By the formula recorded in the SU(2) round (2 s per job plus 0.35 ms per shot): Stage 0 13 s,
Stage 1 143 s (146 s in the recorded form), Stage 2 64 s, 220 s in all for 612,000 shots; 330 s
with a margin of one half. Stage 2 is sent after a Stage 1 FAIL too (Section 3), so all of these
are spent whenever Stage 0 passes and Stage 1 reads PASS or FAIL. These count the shots sent; if
the service charges the 2,048 and 1,024 shots it runs, they are about 2% higher (225 s), within the margin. The formula was recorded for
jobs without a mid-run measurement; whether a look, a wait or the randomised copies change the
charge is not known. The free plan was recorded as 600 s per 28 days; only the account shows what
is left, and the runner reads it (Section 3). Stage 0's recorded usage is shown beside its
estimate before Stage 1 and Stage 2 are confirmed.

## 10. Deviations, and what is not included

Anything not as written here is a deviation. The runner lists the ones it can detect and then
labels the verdict "NOT as pre-registered": lines chosen by hand; shots or sampler options other
than Section 3's; a form of Stage 1 or dropped arms of Stage 2 other than Stage 0 fixed; arms
left out other than the fallback's arm I; a job outside `hardware_run/`; stages on different
lines or backends; a problem at the pre-registration gate; a change of this file, the parameter
file, the code or the predictions after a job was sent, or between the jobs of a folder; a job id
recorded by hand, or one that turned out not to be the submission's job; a job that the account
shows and the package does not record; a job list that could not be read; a stage sent while
the system did not report its clock as synchronised; a clock that differed from the service's by
more than five minutes; a job that is not the first attempt of its stage;
a stage sent late; an analysis with other than 200 bootstrap
replicates; and every deviation of the validation or analysis that opened the stage's lock. A
deviation is reported beside the result with its reason; it is never dropped from the report.

Not deviations, but listed with the result: consequences fixed in Sections 3 and 4 (the recorded
form, dropped looked arms, gate randomisation off, the fallback without arm I), jobs that ended
without results, refused submissions, submissions that were not sent, markers cleared by the
user, copies of this folder's records found in another folder, a job that the account's list
shows from after the quarter of an hour of Section 3, a comparison of the clocks that could not
be made, a look for a job near a refused, not-sent or ended submission or a cleared marker that
could not be read, and an answer of the service that came slowly. (A marker is a note the runner writes
just before sending, so that an interrupted submission is noticed.)

What the locks and labels are for: they guard against mistakes, and against changes made through
the runner's commands or by editing the package's files, for commands started through the
package's own launcher (`su3.sh`) as committed. They are not proof against a changed launcher,
another program, or a person who edits the runner's session file by hand; no program on the same
computer can be. Not detectable by the runner: a folder deleted or moved out of `hardware_run/`.
A program that drives a terminal can type "yes", and two terminals answering "yes" in the same
folder within the same fraction of a second could both send; the rule that only the user runs the
commands that contact the service stands against both.

**Not included in this round.** No null or scrambled control. No control with a different gauge
group that would behave differently, such as U(1) or Z2 (gate 5 of the project's handover package
is not met). One plaquette and one volume only (gate 6 is not met). Lines chosen by rule, not at
random. Error bars without the variation between randomised copies. The number of randomised
copies left at the service's default. The handover package's entry-gate tool (its gate 2) was not
run on the final circuits.

## 11. Pinned files

The parameter file holds every parameter above, the sha256 of every file of the code, of every
prediction file and of the stored study files this text quotes and, for the named backend, the
lines and the sha256 of every exported circuit.

parameters_su3_round1.json sha256: 6ee9369d725492c91cfdd5fbcd6b234faee0b9886af634131ea78f3949b1b11c

The block below is written by the runner (`params`) and read back by its gate: a submission is
refused unless the block here equals the one the code writes for the parameter file quoted above.
Where the prose of this text and the block differ, the block governs; the gate reads the block,
not the prose. If a parameter is changed before adoption, Sections 6, 8 and 9 are rewritten to
the new values and the change and its reason are stated here.

Changed before adoption, 11 December 2026: the Stage 2 lock. The draft sent Stage 2 only after a
Stage 1 PASS. Joey decided ("Send it anyway") that Stage 2 is sent whatever Stage 1's verdict, so
that Stage 2 gets its own verdict (`SPEC.md`, section 18; `DECISIONS.md`, B5). The block's line
"Stage 2 only after a Stage 1 pass" therefore reads no. Sections 3, 6, 7, 8 and 9 were brought
into line with it.

```
BEGIN PARAMETER BLOCK
backend: ibm_marrakesh
line A (x, y, z): 108, 107, 97
line B (x, y, z): 7, 6, 5
lines chosen by: ranking
tau1: 0.050
tau2: 0.040
shots per line, Stage 0: 1000
shots per line, Stage 1: 2000
shots per line, Stage 2: 2000
Stage 1 couplings g2: 1.0, 1.5
Stage 2 couplings g2: 2.0, 1.5
Stage 1 reading times (scored): 0.5, 1.0, 1.25, 2.0, 3.0
Stage 1 extra reading time (reported): 7.0
Stage 2 reading times at g2 = 2.0: 5.0, 10.0, 15.0, 20.0
Stage 2 reading times at g2 = 1.5: 6.7, 10.3, 11.8, 18.1
Stage 1 step length: 0.2
Stage 1 scored step counts: 2, 4
Stage 2 step length: 0.5
Stage 2 scored step counts: 4
Stage 0 final readout error below: 0.050
Stage 0 repeat agreement of a look at least: 0.950
reference floor of the step arms: 0.020
readout-contrast floor (1 - e0 - e1 must exceed it): 0.020
rounding allowance of the rule (D <= tau + this): 1e-12
bootstrap replicates: 200
bootstrap seed: 20261202
gate randomisation: on
measurement randomisation: off
idle pulses (dynamical decoupling): on, XY4
sampler: SamplerV2 (primary); the client-side sampler (fallback, only after a refusal or an ended job)
optimisation level: 1
Stage 2 only after a Stage 1 pass: no
Stage 0 sent at most this many days after the adoption date: 14
a later stage sent at most this many days after the stage before it was fetched: 7
software: qiskit 2.6.1, qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0, numpy 2.5.4, scipy 1.18.1
END PARAMETER BLOCK
```

Backend: `ibm_marrakesh`. Line A is the qubits 108, 107, 97 and line B the qubits 7, 6, 5 (x, y, z in
that order): the two best separate lines by the ranking rule of `README_RUN.md`, step 5, on the
calibration of 2026-12-12T06:48:40-08:00. The file quoted above pins this backend, these lines and
the sha256 of every exported circuit (`isa/ibm_marrakesh`, 382 files).

A first look, before this one: on the evening of 11 December (calibration of
2026-12-11T21:00:51-08:00) the same rule had chosen the lines 107, 97, 87 and 53, 54, 55, and the
predicted pass rates for them were 0.877 and 0.890 for Stage 1 in its looked form, 0.867 and 0.869
in its recorded form, and 0.966 and 0.967 for Stage 2. Joey chose to look again the next morning
and to go on with what that look showed; the tolerances were not changed. No job had been sent
and no data existed at either time. The first export is kept outside the package and is not used.

Predicted pass rates for the real lines (`README_RUN.md`, step 6), for a simulated device with exactly
the calibration numbers of 2026-12-12T06:48:40-08:00 (10,000 trials for each figure; two ways of
modelling the readout errors; a real device has errors this simulation leaves out): Stage 1 in its
looked form 0.9324 and 0.9358, in its recorded form 0.9126 and 0.9169; Stage 2 0.9687 and 0.9683.
The sampling error of each figure is about 0.003. The smallest Stage 1 tolerance on the 0.005 grid
that passes 95 times in a hundred is 0.055; tau1 stays 0.050 (`DECISIONS.md`, B3).
They are computed from `hardware_run/lines.json` as committed with this text; the runner leaves
that file unchanged once the text is adopted.

## 12. Known limits at first contact

The runner has never contacted the service. Its plan check and its reading of the time left run
at `lines --backend`, before adoption, so a surprise there costs nothing. Still unknown until a
real job: whether the service accepts gate randomisation and idle pulses around a look (Stage 0
is the cheapest test, about 13 s; if the service ends such a job without results the stage is
free again, and after an end in ERROR or FAILED the fallback is allowed too); how processor time
is counted for these jobs; how soon a job just created shows in the account's job list; whether
the calibration snapshot reads every number from a real backend. The fallback sampler was
rehearsed only at 64 shots per circuit, because of a fault in the simulator's local mode. At
2,000 shots per line, Stage 1 took 209 s to prepare after the stage was marked as started and
made a request of 50.5 MB (review: one measurement on a stored snapshot); Stages 0 and 2 are
smaller.

## 13. Who made this

The design, the models, the code, the tests, the checks, the rehearsals and this text were
produced between 1 and 12 December 2026 by Claude (Anthropic) AI agents under Joey Messina's
direction. Further agents of the same kind attacked the package in two review rounds and six
further passes, the latest on 8 December; the fixes are sections 11 to 17 of `SPEC.md`, and the
limits that remain are listed in `DECISIONS.md`, part C. The change of the Stage 2 lock that Joey
decided on 11 December (`SPEC.md`, section 18) was built afterwards by a further AI agent of the
same kind; none of the earlier passes saw it. Three further agents checked it on 12 December and
one more fixed what they found (`SPEC.md`, 18.9); one further agent then checked those fixes and found
no major fault (`SPEC.md`, 18.10). Every pass found something; the
locks and labels are an aid for a careful user, not a guarantee (Section 10). "Independent" and
"separately written" mean code written by another AI agent of the same kind from the
specification, importing none of the first program's code; they do not mean review by a person.
No physicist has reviewed any of it.
