# Pre-registration, round 2: one SU(3) plaquette on an IBM Heron device (a device test)

Status: ADOPTED 2026-12-16 by Joey Messina

Drafted 2026-12-12 from `SPEC.md` (sections 1 to 19; section 19 is round 2) and `DECISIONS.md`
(part D is round 2), starting from round 1's adopted text (`round1_record/preregistration/`).
It was drafted for `ibm_marrakesh`, round 1's backend, and is adopted for `ibm_kingston` (Sections
1 and 11): what round 1's job showed, it showed on `ibm_marrakesh`. Its last changes before
adoption are of 16 December 2026 (Section 13).
A draft has no force. It takes effect when it is adopted before any data of this round exist: line 3 above is replaced with
the word ADOPTED, the date and the name (the exact form is in `README_RUN.md`, step 8), and this
file is committed. The adoption date must be 2026-12-13 or later; the runner refuses an earlier
one. The runner refuses a real submission until then, and it keeps this file's sha256
and commit with every job. Joey decides what to change before adopting it (`DECISIONS.md`, parts B and D).

Everything here was written by AI agents (Section 13), apart from the words that Joey typed, which
are quoted as his, and the runner's output of his commands, which Section 11 copies as printed.
Nothing has been run on a device under this text. Round 1 sent one job, its Stage 0, on 12 December
2026 (Section 1).

## 1. What is tested, and what is not

**Relation to round 1.** Round 1 ended at Stage 0: FAIL (as pre-registered), job
dcemp4torb1c738u539g on ibm_marrakesh, 12 December 2026. Its Stages 1 and 2 were not sent. On
round 1's line B, physical qubit 6 was put in state 1 and then read as 0 in 30.5% of runs
(measured in the job's own calibration circuits), against a limit of 5%. Round 1's text says
that anything done after it ended is a new attempt, labelled as such and reported beside the
first, and that a new Stage 0 anywhere is "not the first attempt". Round 2 is that new attempt,
under its own pre-registration (this text).

Round 2 was written after round 1's Stage 0 data existed, in answer to round 1's FAIL and with
those counts in view. It takes from them: that a qubit can read far worse in a job than the
calibration data available at submission say; what a Stage 0 job was charged (12 s of processor
time for 32,000 shots, read from the job record); and that the service accepted gate
randomisation and idle pulses around a look (all of this on `ibm_marrakesh`, round 1's backend).
The tie rule of Section 4 and the decision not to
add a threshold on the share of the certain outcome (`DECISIONS.md`, part D, M2 and M3) were
also made with round 1's counts in view. One fact to keep straight: the calibration snapshot
that round 1 fetched 19 minutes before its job carried a readout calibration measured at
06:11:55 local time (14:11:55 UTC), about 1 h 36 min before the job. No Stage 1 or Stage 2 data exist from any round.

The circuits, the predictions (the files are byte for byte those of round 1), the scored
numbers, the tolerances, the shots per line, the Stage 0 limits (final readout error below 0.05;
repeat agreement at least 0.95) and the three consequences of Section 4 are round 1's. Two things
change. The first is the backend: round 1 ran on `ibm_marrakesh`, and round 2 runs on
`ibm_kingston`. On 16 December 2026 the service's list of backends for Joey's pinned instance held
no `ibm_marrakesh` (why is not known), and Joey then chose `ibm_kingston` from two answers that the
main session had worded and offered (Section 11; `DECISIONS.md`, part D). The second is which two
lines of three qubits Stages 1 and 2 run on. Round 1 fixed two lines at
adoption. Round 2 fixes six candidate lines at adoption, checks every one of them in one Stage 0
job, and a rule fixed here (Section 4) says which two the later stages use. No qubit is excluded
for what it did in round 1, and no line is included because it passed in round 1 (round 1's
qubits are those of `ibm_marrakesh`; none of them is on round 2's backend). Any later round
is reported with rounds 1 and 2 in the same place, with the count of attempts.

Every verdict of round 2 is labelled as round 1's were ("as pre-registered" or "NOT as
pre-registered") and carries these fixed words, written by the runner and not as a deviation:
"round 2, a new attempt after round 1's Stage 0 FAIL (job dcemp4torb1c738u539g, 12 December
2026)". The first lines of every result text of round 2, and of what `status` and `validate` print,
state round 1's result: Stage 0 FAIL (as pre-registered), Stages 1 and 2 not sent.

**How a PASS of round 2 is read.** A Stage 1 or Stage 2 PASS of round 2 says that, on the first
two candidate lines in the pinned order that passed Stage 0's check, that stage's scored numbers
were within its tolerance. Lines that did not pass the check were not tested in Stages 1 and 2;
nor were passing candidates after the first two. Round 2 is a new attempt: round 1 ended at
Stage 0 with a FAIL. Two things make a reported PASS likelier in round 2 than under round 1's
rule, and neither says anything better about the device:

1. Stage 0 now fails only when five or six of the six candidates fail the check, so Stages 1 and
   2 are sent far more often. If each line failed the check independently with chance 0.1 / 0.2 /
   0.3 / 0.4 / 0.5, round 1's rule would send them in 0.81 / 0.64 / 0.49 / 0.36 / 0.25 of cases,
   and round 2's in 0.999945 / 0.9984 / 0.9891 / 0.9590 / 0.8906 (computed exactly; Section 8).
2. The check removes lines that read badly in the Stage 0 job (a final readout error of 0.050 or
   more, or a certain outcome that is not the most frequent), so on a day with such a line the
   pair used is likelier to pass than a pair fixed beforehand.

The pass rates of Section 8 are for the ranking's first two lines on stored snapshots; the pair
used may be a lower-ranked one and has its own predicted pass rate (Section 11). A selected line
with an unreliable look makes Stage 1 run in its recorded form and leaves Stage 2 without a
verdict (Section 4).

**The stages.** Three jobs on one IBM Heron device. Stage 0 runs on six candidate lines of three
qubits; Stages 1 and 2 run on two of them, selected by the rule of Section 4:

* **Stage 0**: a witness (does each bit land where the analysis expects it) and a check of the
  mid-run measurement, called a "look" below, on each of the six candidate lines. It also
  selects the two lines of the later stages.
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
about this device running these circuits with the options of Section 3, on the lines used, on the
day of the run.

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
Stage 2: 44. Each circuit runs on every line of its job: the six candidate lines in Stage 0 (96
circuits sent), the two selected lines in Stages 1 and 2 (Section 3). Two-qubit gates per circuit after compiling, asserted by the runner for every circuit:
1 for PREP alone; 3 or 4 for arms with one WAIT (5 in the recorded form); 1 + 22n for Stage 1's
step arms (45 and 89 at the scored n = 2, 4; 177 and 265 at n = 8, 12), and 2 + 22n in the
recorded form; 1 + 14n for Stage 2's (57 at n = 4; 113 at n = 8). The list of circuits is
`predictions/circuit_list.json`; the files that are sent are the exported OpenQASM 3 files pinned
in Section 11.

## 3. Device and execution

* **Backend.** The one named in Section 11. The parameter file pins the exported circuits for
  that backend and no other.
* **Candidate lines.** Six lines of three coupled qubits x – y – z, no qubit shared between any
  two of them, taken from the backend's calibration data by a fixed rule with no processor time
  (`lines --backend`). The ranking is round 1's, unchanged: every line is scored by the mean
  two-qubit error of its two couplers plus half the mean readout error of its three qubits; a
  line with a readout error of 0.05 or more or a coupler error of 0.02 or more goes last, and so
  does a line with a missing number (a calibration number that is not finite, such as NaN or an
  infinity, counts as missing); ties are broken as in round 1. The rule then goes on
  greedily: the best line is taken, then the best line sharing no qubit with any line already
  taken, until six are taken. Their labels, in rank order, are A, B, C, D, E and F. The order is
  the order of the pinned list, never a sort of strings or of a dictionary. Every candidate must
  lie within the ranking's own limits (every readout error below 0.05, both coupler errors below
  0.02, no missing number): a line the ranking puts last is never a candidate, and if fewer than
  six such separate lines exist, nothing is exported and the command says so. Round 2's letters
  are not round 1's lines: round 2's A and B are whatever the day's ranking puts first and
  second. q1 sits on the middle qubit y, q0 on the end z with the better coupler to y, the spare
  on x, as in round 1. The lines are those of the day of the export and stay fixed by the pinned
  files. A pool of candidates or an order given by hand is a deviation (Section 10); a number of
  lines given by hand other than six is refused, and so is a pool given by hand that holds a line
  the ranking puts last. Lines given by hand are recorded as chosen by the ranking only when the
  ranking itself is accepted (six candidates, none put last) and they are exactly its six, in its
  order and orientation. How the lines were chosen is recorded with the
  export, and `hardware_run/lines.json` records the full row of the ranking (rank, couplers,
  readout errors, score) of every candidate. `lines` prints all six with their ranks and the
  repeat agreement the day's calibration predicts for their twelve model qubits. Every look at
  the ranking before adoption is recorded in Section 11. The number six was fixed by Joey before
  any such look.
* **The record of the looks.** The runner keeps its own record of every look. Each
  `lines --backend` writes a new file `hardware_run/looks/lines-<UTC>.json` before it shows
  anything of the ranking or of the day's calibration (only the plan and the time left are
  printed before it): the ranking (or the lines of the export already in place), the day's
  calibration, the plan, the time left and the status of this text; it writes one also when the
  ranking is refused, with the refusal. Each `export-isa --backend` writes
  `hardware_run/looks/export-<UTC>.json` with its time, its lines and the sha256 of its index
  files. No such file is ever overwritten, and the session file of the folder the command worked
  in lists each with its sha256. `check-prereg` and `status` list the looks; Section 11 is filled
  from that list. The gate (Section 11) stands before every device submission, from whichever
  folder. It refuses while a look that a readable session file under `hardware_run/` lists is
  gone or changed, whichever folder's session file lists it, and while `hardware_run/looks/`
  holds a file the runner does not write. Once this text is adopted, it also refuses while a
  record in `hardware_run/looks/` is not committed, or is no longer as it was committed. A look
  made before adoption is committed with the adopted text. A look made after adoption is
  committed on its own before the next submission from any folder: the command prints the two
  git commands with the record. Once this text is adopted, the gate also refuses while
  `hardware_run/passrate_pairs.json`, if that file is there, was not computed from
  `hardware_run/lines.json` as it is (Section 11). What this record cannot show is in Section 10.
  Rehearsals and `--fake` commands record no look.
* **Lines of each stage.** Every Stage 0 circuit runs on all six candidates in one job. Every
  circuit of Stages 1 and 2 runs on the two selected lines of Section 4, with half of its shots
  on each, and on no other line. The calibration numbers of the eighteen qubits of the six
  candidates are stored when `lines --backend` is run (before the export) and again with the
  Stage 0 job; those of the six qubits of the two selected lines are stored again with the Stage 1
  and Stage 2 jobs.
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
* **Shots.** 4,000 per circuit in Stages 1 and 2 (2,000 on each of the two selected lines). In
  Stage 0, 1,000 on each of the six candidate lines: sixteen circuits on six lines, 96 circuits
  and 96,000 shots in one job. Per line this is round 1's Stage 0. If the service returns more
  shots than were sent (round 1 expected it to round up to whole randomised copies; in round 1's
  Stage 0 it returned exactly the 1,000 shots sent on each line, read from the stored counts),
  they are all used and their number is recorded; fewer are refused.
* **Order and locks.** One job per stage. Stage 0 first. Stage 1 is sent only after Stage 0's
  validation reads PASS. Stage 2 is sent after Stage 1's analysis has a verdict, PASS or FAIL,
  whichever it is, so that Stage 2 gets its own verdict (Joey's decision of 11 December 2026);
  a Stage 1 analysis that reads NO VERDICT opens nothing. Only an analysis made
  with the code, the predictions, the parameter file and this file exactly as they were when the
  job was sent can open a lock. An analysis made after any change of those is written to separate
  files, is labelled "NOT as pre-registered", and opens nothing. A later run of `validate` or of
  an analysis that does not replace the record that stands writes no result file (unless
  `result.json` is missing) and says that nothing was written; the labels of the stored files
  still follow the account's job list. So do the lines that a result lists without their being
  deviations (Section 10): when `look-again`, `validate` or an analysis finds that these lines
  have changed, the stage's result files are written again with the present lines, and the
  label, the verdict and every number stay as they are.
  Every job of a folder is sent under the same four things;
  the runner refuses otherwise. Before it sends a later stage, the runner computes the earlier
  stages' verdicts again from the stored counts and refuses unless they agree with the records,
  Stage 0's reads PASS and, before Stage 2, Stage 1's reads PASS or FAIL. For Stage 0 it
  compares, besides the verdict, the selection and the consequences, the number of candidates
  that passed, whether the data set was the six pinned candidates, and the label, pass and
  reasons of every candidate: `status` prints no part of the candidates' table and no count of
  the validation that this comparison leaves out. The comparison does not cover the validation's
  list of deviations, nor the words "as pre-registered" or "NOT as pre-registered" of its label
  (Section 10). A validation of Stage 0 that reads PASS but does not record a selection of two
  candidates in the pinned order, or does not record round 1's three consequences with one of
  their allowed values each, opens nothing: Stages 1 and 2 stay locked, and the runner fills in no
  missing value.
* **The selection and the lines of each job.** The runner computes the selection of Section 4
  (the two lines of Stages 1 and 2) when it validates Stage 0, and records it. Before each later
  submission it computes the selection again from the stored Stage 0 counts and refuses unless
  it agrees with the record. No command accepts lines for Stage 1 or Stage 2. Once a Stage 1 job
  has been sent, Stage 0's validation is frozen, as in round 1, and the selection with it. Locks
  and labels alike require: the Stage 0 job ran on exactly the six pinned candidates; the Stage 1
  job ran on exactly the two lines of the recorded selection; the Stage 2 job ran on exactly the
  lines of the Stage 1 job. A Stage 1 or Stage 2 on any other lines is refused, and it is
  labelled as a deviation if a record nevertheless shows it. A round in which nothing else
  departs from this text reads "as pre-registered" at all three stages, whatever the selection
  is: (A, B), (A, C), (B, C), (C, D) or any other pair. The two selected lines keep their
  candidate letters in every later file (for example A and C); they are not relabelled. The
  lines a job ran on are read from the circuits its record lists, and locks and labels alike
  also require that this list is the pinned one: as many entries as the record's own count, which
  equals the stage's circuits in its form (less any arms left out) times its number of lines;
  each circuit on each line once, in the order sent; exactly the pinned circuits of the stage,
  with the sha256 of the export the job was sent from. A result whose record names a circuit on a
  line twice is refused by `fetch`.
* **Days.** Stage 0 is sent within 14 days of the adoption date, and each later stage within 7
  days of the time the stage before it was fetched (dates and times in UTC). A stage sent later
  carries the deviation "sent late". New in round 2, with no verdict: every Stage 1 and Stage 2
  result reports, from the service's own timestamps, the time from the "finished" of the
  earlier stage's job to the "running" of this job ("not given" when a timestamp is missing). The
  limit of 7 days runs from the fetch, and Joey chooses when to fetch; the reported time shows
  the whole gap. It is computed when the stage is analysed, from the timestamps last recorded in
  the job records (by `fetch`, or by a later `usage --stage K`); a result already written keeps
  it.
* **Time left.** The runner reads how much processor time the service says is left. A stage is
  not sent when that figure is below 1.5 times the stage's estimate (Section 9). Before Stage 0
  the runner also requires that the time left covers 1.5 times the estimate of the whole round:
  Stage 0 on six lines (35.6 s), Stage 1 in its recorded form (146.2 s) and Stage 2 (63.6 s),
  245.4 s in all, so 368.1 s. If the service does not give the figure, the screen says so and the
  submission goes ahead, as in round 1.
* **Before the question "yes".** The runner runs the library's own checks on the job (registers,
  device gates, faulty qubits, the request as bytes). A failure there sends nothing. If a qubit
  of a selected line is reported faulty there, no other candidate takes its place (Section 4).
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
  that there is none. Both are recorded. An id recorded by hand is a deviation (Section 10). If a
  job recorded by hand is found by `fetch` not to be the submission's job but returned a result,
  that result is stored, the marker stays, and the statement that there is no job is refused at
  every stage: the runner cannot tell a job of other work from the submission's own job with a
  result that cannot be used, and a job that returned a result counts. Another job in the list
  may still be recorded by its id.
* **The account's job list.** At every submission and every fetch, and once more before the
  results are committed, the runner compares the account's whole list of jobs on this backend,
  from the fixed time 2026-12-13T00:00:00Z to a quarter of an hour after the folder's latest
  submission, with the jobs the package records in any folder. The start is a constant of the
  runner, not the adoption date: a later adoption date does not move it. Round 1's job (created
  2026-12-12T15:47:31Z) lies before it. A job that the package does not record is listed with
  every result of that folder as a deviation; so is a look at the list that could not be read,
  until a later look succeeds. The labels of all stages follow the latest look; the verdicts do
  not change. From 2026-12-13T00:00:00Z until round 2's results are committed, no other job is
  therefore to be sent to this backend from this account, through any of its instances.
* **Adoption and a new export.** The runner refuses an adoption date before 2026-12-13. Before any
  Stage 0 job of round 2 has been sent, the export may be made again and this text adopted
  again; every such export and adoption is recorded in Section 11. After a Stage 0 job has been
  sent, the pinned lines never change, and the export the job was sent from stays as it is.
  The runner holds this as follows. `export-isa --backend` is refused, before the service is
  asked, when a folder under `hardware_run/` holds a Stage 0 job that was sent or may have been
  sent: a Stage 0 job; a marker of a Stage 0 submission that was never recorded as sent; a
  record of a Stage 0 submission that carries a job id or holds a result, in whichever list of
  the session file it lies; a job that the account's job list showed near a recorded Stage 0
  submission (one that was refused, not sent, cleared or ended) and that no folder records; or a
  session file that cannot be read. The message says what each such
  folder holds, and how to restore a moved or changed export with git. A Stage 0 submission that
  created no job does not stop a new export: one that the service refused, one that was not
  sent, or a marker cleared with `resolve-pending --none`. Every Stage 0 analysis,
  validation and re-derivation takes the six candidates' qubits from that export, read back at
  the sha256 recorded with the job. When it cannot be read back so (for
  example because it was moved, or made again, after Stage 0 was sent), the runner refuses the
  analysis and writes no verdict. An analysis of Stage 1 or Stage 2 is refused in the same way,
  with nothing analysed and nothing written, while the export index that its own job or an
  earlier job of the folder was sent from is missing or cannot be read back at the sha256
  recorded with that job. Each refusal of an analysis names the git command that puts the export
  back as it was committed with the adopted text; once it is back, the same analysis runs.
* **The clock.** These looks rely on this computer's clock. The runner warns before "yes" when
  the system does not report its clock as synchronised; a stage sent past that warning carries
  it as a deviation. At every fetch the runner compares the time at which the service says it
  created the job with the span of time in which this computer sent it; a creation time more
  than five minutes outside that span is a deviation of every result of the folder.
* **Which job counts.** Only the earliest-sent job of a stage that is not recorded as ended
  without results counts as the pre-registered one, whether or not it has returned results yet.
  A job has ended without results when the service reports it as ERROR, FAILED or CANCELLED and
  `fetch` has recorded that. The stage may then be sent again in the same folder, on the same
  lines and the same pinned files (for Stage 0: the same six candidates). A job that returned any
  result counts, and its stage is never sent again in the same folder: the runner refuses the
  stage when a record of the folder's session file holds a result of that stage, whichever list
  of the file it lies in, or when `stage<k>/` holds result files and the folder records no job of
  that stage. For this the runner reads six fields of a record (the name and the sha256 of the
  stored counts, the name and the sha256 of the stored raw result, the time of the fetch, and the
  mark of a refused result) and three kinds of file directly in `stage<k>/` (`raw_result*.json`,
  `counts*.json`, `result*.json`); it reads nothing else for it (Section 10). Such a record in a
  list of ended, refused, wrongly recorded, cleared or not-sent submissions is also a deviation
  of every result of the folder. Every ended job is listed with the result, and a cancellation
  by the user is reported with its reason. If any other folder under `hardware_run/` holds an
  earlier job or an unresolved submission of the same stage, the runner says so before "yes" and
  labels the later job "not the first attempt", a deviation that every later stage of that folder
  carries. A session file under `hardware_run/` that says it is a rehearsal is read like any
  other session file there: the runner never writes a rehearsal under `hardware_run/`, so such a
  file counts as a device session, and the gate refuses every submission while it lies there and
  names its folder.
  A record in another folder that is the same submission as one of this folder's (the
  same job id or, for a submission without one, the same time of its marker) is a copy of this
  folder's record; it is listed with the result and is not an earlier attempt. A FAIL is a
  result; it is not run again under this file.
* **One Stage 0.** A Stage 0 FAIL ends round 2; it is a result and is not run again under this
  text. A later Stage 0 in any folder is "not the first attempt" (round 1's label and mechanism,
  unchanged; the runner labels it and does not refuse it). When another folder holds a Stage 0 of
  round 2 whose validation read a final FAIL, or whose result `fetch` refused, such a later
  Stage 0 also carries a fixed line, as a deviation and on its confirmation screen: "round 2
  ended at Stage 0 under its pre-registration (...); this is a further attempt: Stage 0 attempt
  n, counting round 1's Stage 0 (job dcemp4torb1c738u539g)". The line is tied to the record that
  `validate` makes, or to a refused result. After a Stage 0 FAIL that was analysed but never
  validated in the other folder, a later Stage 0 is still labelled "not the first attempt" and
  reads "NOT as pre-registered", without this line.
  After a Stage 0 FAIL, or a Stage 0 result that `fetch`
  refused, the runner refuses Stages 1 and 2 in that folder with a message that says round 2 has
  ended there, that nothing was sent, and what comes next. A result of Stage 0 that `fetch`
  refuses (fewer shots than sent in any circuit, a missing circuit, other registers) leaves
  Stage 0 NO VERDICT for all six candidates; the round ends, and Stage 0 is not sent again.
  `fetch` then writes Stage 0's result files (`stage0/result.json` and `stage0/result.txt`) with
  the verdict NO VERDICT for all six candidates, its label, round 1's result in its first lines
  and the reason; no analysis is made. More shots than sent are used, as in round 1.
* **A refused result at Stages 1 and 2.** A Stage 1 or Stage 2 result that `fetch` refuses (the
  same reasons, or a job record that names a circuit on a line twice) is recorded in the same way:
  the stage reads NO VERDICT, and `fetch` writes `stage<k>/result.json` and `result.txt` with that
  NO VERDICT, its label, round 1's result in the first lines and the reason. The result is not
  fetched again, and the stage is not sent again in that folder (the job returned a result, so it
  counts). After a Stage 1 NO VERDICT, Stage 2 is not sent. At every stage, `usage --stage K`
  still reads the usage and the service's timestamps of a job whose result was refused, and
  records those alone; the result files and the NO VERDICT stay as they are.
* **Raw results.** `fetch` stores the result as the service returned it before checking it. Each
  stage's result is committed with its folder before anything in the package is edited.
* **How the round ends.** The round is reported stage by stage as PASS, FAIL, NO VERDICT or NOT
  SENT, each with its reason. It ends when Stage 0 fails (fewer than two of the six candidates
  pass the check, or the data set is not the six pinned candidates on their pinned qubits;
  Section 4); when Stage 1 is NO VERDICT (Stage 2 is then not sent); when a stage is not sent within its limit of days, for whatever reason (too little time left, a
  refused submission, a refused fallback, a qubit of a selected line reported faulty; no other
  candidate takes the place of a selected line); or when `fetch` refuses a result that came back
  (that stage is then NO VERDICT, and the raw result is kept and reported; at Stage 0, for all
  six candidates). A Stage 1 FAIL does not end the round: Stage 2 is then sent as after a PASS,
  within 7 days of the fetch of Stage 1 (Section 6 says how the two verdicts are read). Anything
  done after round 2 has ended, in any folder, is a new attempt: it is labelled as such and
  reported beside rounds 1 and 2, with the count of attempts.

## 4. Stage 0: witness and look check

Sixteen circuits on the three qubits of each candidate line: all zeros; one flip on each qubit in
turn; readout calibration; for each model qubit, "prepare 0 or 1, look, read" and "flip, look, flip
back, read"; a neighbour held in a superposition while the other qubit is looked at; and two
circuits with one two-qubit gate and one look whose outcome is certain on a perfect device
(the "known-answer" circuits). These are round 1's sixteen circuits; they run on all six
candidates in one job, 1,000 shots per circuit on each line (Section 3).

**The check of a line.** The check of a line is round 1's Stage 0 rule applied to that line
alone. A candidate passes the check when, on that line, from raw counts:

(a) every Stage 0 circuit with a certain outcome other than the two known-answer circuits has that
    outcome as its most frequent one, the mid-run bit included. "Most frequent" is strict: when
    another outcome has as many runs, the circuit does not pass;
(b) every final readout error of its three qubits, of both kinds, is below 0.050 (exactly 0.050
    does not pass).

A circuit that is missing, or that has fewer runs than were sent on that line (1,000), counts as
not passing (a). A readout error without a value counts as not passing (b). Nothing else enters
the check: not the known-answer circuits, not the repeat agreement, not the mid-run read errors,
not the neighbour's coherence, not the share of the certain outcome. The check is computed by
round 1's own Stage 0 analysis of that line alone, with round 1's limits; there is no second copy
of the limits.

**The verdict of Stage 0.** Stage 0 is judged only on a data set whose lines are named exactly by
the six pinned labels and in which every label's physical qubits are its pinned line. Any other
data set (a candidate missing, doubled or renamed, a line too many, other qubits) reads FAIL with
that reason. Stage 0 reads PASS when at least two candidates pass the check; otherwise it reads
FAIL. After a FAIL, Stages 1 and 2 are not sent and round 2 ends; a new Stage 0 anywhere is "not
the first attempt".

This Stage 0 is weaker than round 1's. Round 1's failed when either of its two lines failed.
Round 2's passes even when four of the six candidates fail the check, and fails only when five or
six do.

**The selection.** Stages 1 and 2 run on the first two candidates, in the pinned order, that pass
the check, and on no other line. Nothing else enters the choice: not how well a line did, not its
looks, not any calibration read later. The two lines keep their candidate letters (for example A
and C). How the runner records the selection and checks it again before each later stage is in
Section 3. There is no substitution: if a selected line cannot be used later (a qubit reported
faulty at the checks before "yes", a refused submission, a refused fallback, too little time), no
other candidate takes its place; the stage is not sent, and the round ends as Section 3 says.

**Consequences fixed in advance** (they apply when Stage 0 passes). Round 1's three consequences,
computed by round 1's own code on the two selected lines only. "On either selected line" below
means on one of the two selected lines or on both:

1. The repeat agreement of a look on a qubit is the raw fraction of runs in which the mid-run
   read and the final read of that qubit agree, averaged over the two preparations. If it is
   below 0.95 (or has no value) for q1 on either selected line, Stage 1 uses the "recorded"
   form: the look is replaced by a copy onto the spare qubit, which is read at the end.
2. If it is below 0.95 (or has no value) for q0 or q1 on either selected line, Stage 2's looked
   arms (M and T) are dropped and Stage 2 is reported without a verdict.
3. If a known-answer circuit fails on either selected line (its most frequent outcome, mid-run
   bit included, is not the certain one; a tie counts as failing), Stages 1 and 2 run with gate
   randomisation off.

Exactly 0.950 counts as "at least 0.95". The consequences are independent: any of them may apply
together. The numbers of the candidates that were not selected do not enter; they are reported
and change nothing.

A line with an unreliable look can be one of the two selected, even when a later candidate had
reliable looks. The runner does not choose lines by the quality of their looks. That is Joey's
decision of 12 December 2026 (`DECISIONS.md`, part D): the check of a line is round 1's rule, and
round 1's consequences stay in force on the two selected lines.

On the three stored device snapshots the lowest repeat agreement on the ranking's first two
lines is 0.981 in the error model (0.978 in a sampled rehearsal). The threshold 0.95 corresponds to a readout error
of about 2.6% per read. `lines --backend` prints the agreement that the day's calibration predicts
for the twelve model qubits of the six candidates. Which two lines are selected is known only
after Stage 0, so a likely consequence cannot be known before Stage 0 is sent. A real look can be
far worse than the calibration says: on round 1's line B, the day's calibration predicted a
repeat agreement of 0.996 for q1, and Stage 0 measured 0.7675.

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
4. **Lines.** In Stages 1 and 2 the two lines are the two selected lines of Section 4. They are
   analysed separately and then averaged with equal weight; counts are never pooled across
   lines. A number that is a chance among selected runs (T's chance of P2 among runs whose look
   found P1, leaving out runs whose final read is 10) is the ratio of corrected weights within
   one line, and the two lines' ratios are then averaged. A data set of Stage 1 or Stage 2 that
   does not hold exactly two lines gets no verdict. Stage 0 is analysed line by line, and its data
   set is checked as Section 4 says.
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
whole and no overall PASS, and no verdict over rounds 1 and 2 together. Stage 0's verdict opens
the later stages, its selection fixes the two lines they run on, and its consequences, computed on
those two lines, fix how they are run (Section 4); it is not combined with theirs.

A Stage 1 or Stage 2 PASS of round 2 says that, on the first two candidate lines in the pinned
order that passed Stage 0's check, that stage's scored numbers were within its tolerance. It says
nothing about the lines that did not pass the check, nor about passing candidates after the first
two. Section 1 says why a reported PASS is likelier in round 2 than under round 1's rule, and why
that says nothing better about the device.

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
  neighbour's coherence under a look, on every candidate. Every other number of every circuit,
  in a table.
* **What the cut-down discards** (`checks/thrown_away.py`; classical).
* **Stage 0, for every candidate** (new in round 2; no verdict beyond Section 4's). The lines
  that did not pass the check come first. For each candidate: its label, its rank, its physical
  qubits, whether it passed the check and, if not, why; the share of the certain outcome in each
  of its sixteen circuits; its readout errors; its repeat agreements; its known-answer circuits.
  With them, the line "n of 6 candidates passed the check", and one sentence that names the two
  lines used, the lines that passed and are not used, and the lines that did not pass. The
  result text prints that line and that sentence before the table of candidates; `validate`
  prints them after its list of candidates. Within the table and the list, the lines that did not
  pass come first, then those that passed, each group in the pinned order.
* **Stages 1 and 2, the two selected lines** (new in round 2; no verdict). The final readout
  errors of the two selected lines (of the final bits fin0 and fin1, and in Stage 1's recorded
  form also of the spare's bit rec0), from that job's own calibration circuits, with a flag where
  one is 0.050 or more, or has no value: "a line that passed the check at Stage 0 read worse in
  this job". The flag changes no verdict. And the time from the "finished" of the earlier stage's
  job to the "running" of this job, from the service's own timestamps, computed when the stage is
  analysed (Section 3, days).

No other number is presented as a finding of this round unless it is labelled "not
pre-registered".

## 8. What the rules can and cannot detect (simulated beforehand)

Exact noisy outcome probabilities of every circuit under the stored snapshots, then shot noise
drawn 10,000 times per case (`rehearsal/passrates/`, round 1's stored study, unchanged and not
run again with other inputs). The study is for the two lines the ranking puts first and second
on each snapshot; in round 2 the pair used may be a lower-ranked one (Section 11 gives the
predicted pass rate of every pair of the day's candidates). At 4,000 shots per circuit, on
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

Before adoption the same simulation is run for every pair of the six candidates (fifteen pairs)
from the calibration read at `lines --backend` (`predict-passrate`): the Stage 1 pass rate (both
forms) and the Stage 2 pass rate of each pair, in one table, copied into Section 11. They are
information for the decision to adopt; no rule uses them.

**How often Stages 1 and 2 are sent** (computed exactly, with fractions; recomputed by the test
`test_r20_table_exact` in `tests/test_checkstudy.py`, which `verify.sh` runs, and stored in
`rehearsal/checkstudy/study.txt`). Suppose each line failed the check of Section 4 independently,
with the same chance. Round 1's rule sent
Stages 1 and 2 only when both of its two lines passed; round 2's sends them when at least two of
the six candidates pass:

| chance that one line fails | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|
| round 1's rule (two lines, both must pass) | 0.81 | 0.64 | 0.49 | 0.36 | 0.25 |
| round 2's rule (six candidates, at least two pass) | 0.999945 | 0.9984 | 0.9891 | 0.9590 | 0.8906 |

The first figure of round 2's row is exact (199,989 in 200,000); the others are rounded to four
decimals (exactly 624/625, 197,813/200,000, 2,997/3,125 and 57/64).

The chance that a real line fails the check on `ibm_kingston`, round 2's backend, is not known
(round 1, on `ibm_marrakesh`: one line of two). Stages 1 and 2 being sent more often says nothing
better about the device (Section 1).

**The study of the check** (`rehearsal/checkstudy/study.json` and `study.txt`, made by
`code/su3checkstudy.py`, pinned by sha256 in the parameter file and re-derived byte for byte by
`verify.sh`, step check-study). On each of the four stored snapshots (FakeMarrakesh, FakeKingston,
FakeAachen, FakeFez) the six candidates are those of the ranking rule of Section 3, the candidates
A to F by rank. For each line the exact outcome probabilities of the sixteen Stage 0 circuits come
from the package's model of the snapshot (the rehearsal's model; the readout errors that the check
reads come from the package's Stage 0 engine, `su3passrates.Stage0Engine`). For each line 100,000 trials of 1,000 runs
per circuit are drawn with fixed seeds, and the check of Section 4 is applied to each trial. The
ranks of the candidates were 1, 2, 4, 5, 7, 14 on FakeMarrakesh; 1, 2, 3, 4, 7, 10 on FakeKingston;
1, 4, 5, 9, 10, 12 on FakeAachen; and 1, 3, 5, 6, 8, 10 on FakeFez. Measured in the model:

* every one of the 24 lines passed the check in all 100,000 of its trials, so in the model its
  chance of failing is below 3 × 10⁻⁵ (a one-sided 95% bound, computed from the count);
* at least two of the six passed in every trial on every snapshot (the same bound applies to
  fewer than two); the pair selected was A and B in every trial, and none of round 1's three
  consequences applied in any trial;
* the smallest share of the certain outcome of a line over its sixteen circuits, computed exactly
  in the model, lay between 0.911 (FakeKingston, rank 7) and 0.974.

A cross-check applies the runner's own Stage 0 rule (`su3analysis`) to 2,800 trials, drawn from
these lines and from constructed lines that sit on an edge of the rule (a tie, a readout error near
0.050, a repeat agreement near 0.95), and stores 0 disagreements with the study's own check.

A caution goes with these figures: the package's model is optimistic for the look and known-answer
circuits, so these rates are most likely too high for real lines (judged from one healthy line in
one job; no bound has been shown). On round 1's healthy line A, the
smallest share of the certain outcome measured in its job was 0.917 (read from round 1's counts),
against 0.956 computed in the model for its own calibration (0.953 with the averaged readout error
of the stored studies). The largest shortfall, measured minus model, was 0.063 (circuit
`s0_mcm_prep1_1`), and the measured share was below the model's in all 10 look and known-answer
circuits. In the model, the 0.1% quantile of that line's smallest share at 1,000 runs is 0.934
(measured in the model), above the 0.917 the job gave. Round 1's line B passes the check at a rate
of 1.0000 (to four decimals) in the model under its own calibration; in the job it did not pass (a
final readout error of 0.305). A line that reads worse than its calibration says is not in the model at all.

**The rehearsal of the whole path** (`rehearsal/faultpath/summary.json` and `summary.txt`, made
by `code/su3faultpath.py`, pinned by sha256 in the parameter file). The runner's own
`rehearse --fake FakeMarrakesh --seed 20261202` goes from the ranking through the six-line export,
Stage 0 on 96 circuits, `validate`, and Stages 1 and 2, in the simulator's local mode. A
rehearsal-only option (`--fault QUBIT:P01`; every other command refuses it) puts a readout fault
into named qubits after the ranking and the export: the simulation reads such a qubit as 0, after
it was put in 1, with the chance given, while the ranking, the export and every calibration number
the runner reads still show the stored snapshot, as in round 1. The candidates were A [12, 13, 14],
B [112, 111, 98], C [34, 35, 19], D [7, 6, 5], E [45, 46, 47] and F [0, 1, 2] (ranks 1, 2, 4, 5, 7
and 14). Three scenarios are stored; each fault sets that chance, P(0|1), to 0.30 on the qubit of
q1:

* no fault: Stage 0 PASS, 6 of 6 candidates passed the check, selection A and B; Stages 1 and 2
  ran on A and B and both read PASS;
* a fault on q1 of A (physical qubit 13, whose stored P(0|1) is 0.0059): A did not pass the
  check, on the readout limit only (the stored summary records the reason in a shortened form,
  "final readout error of fin1: e1 not below 0.050", without the measured values that the runner
  prints); 5 of 6 passed; selection B and C; Stages 1 and 2 ran on B and C only. Stage 1 read
  FAIL and Stage 2 PASS; the FAIL is one seeded draw of the simulation on two lines with no
  planted fault, and that draw is shared by every rehearsal with the same seed (see below);
* faults on q1 of A, B, C, D and E: each of the five did not pass the check on the readout limit;
  1 of 6 passed (F); Stage 0 FAIL; the attempt to send Stage 1 was refused (the stored refusal,
  shortened here: "Stage 0 of round 2 read FAIL (1 of 6 candidates passed the check, ...); round 2
  ends here and Stages 1 and 2 are not sent (R7, R10). Nothing was sent.").

For each stage that ran, the summary stores D and the scored number furthest from its prediction,
with its difference (computed by the rehearsal, stored in `rehearsal/faultpath/summary.json`):
Stage 1 D1 = 0.0408 in the first scenario (on A and B) and 0.0543 in the second (on B and C),
against 0.050, and in both the furthest number is `s1_g100_Ustep_n04:A`; Stage 2 D2 = 0.0173 and
0.0196 against 0.040, in both `s2_g150_M:X`. The Stage 1 FAIL of the second scenario rests on that
one number alone. The Stage 1 and Stage 2 verdicts of a rehearsal are one seeded draw and are not
evidence about pass rates: every rehearsal with the same `--seed` repeats the same random draws
for the circuit in the same place of a job, whichever line it runs on, so the same number comes
out furthest in both scenarios. It comes from that shared draw, not from a difference between the
simulator's local mode and the model behind the pass rates above (the investigation named
below).

Every result reads "NOT as pre-registered": a rehearsal carries the deviations of a rehearsal and
of the draft text, and a planted fault is listed as a deviation of its own. `verify.sh` (step
fault-path) re-derives the Stage 0 part of every scenario (the verdict, the label, which
candidates passed and why not, the count of six, the selection, the consequences, the lines Stage
0 ran on, the faults), the refusal of Stage 1 and every stored field outside the scenarios. It
does not re-derive the Stage 1 and Stage 2 parts of the first two scenarios. It holds those
stored parts to what the scenarios must show, to each other and to the Stage 0 part: the lines
each stage ran on; the furthest number of each stage; a label that is the verdict followed by
the words of the scenario's Stage 0 label; FAIL exactly when a scored number lies beyond the
tolerance and D is above it; a furthest difference of the size of D; the tolerance of the stage
(0.050 or 0.040); PASS for the three stages that passed in this seeded run; and the form of
Stage 1, the dropped arms, the gate randomisation and the faults as the Stage 0 part fixes them.
What this leaves unseen is a change of a stored D that stays on its side of the tolerance, with
the furthest difference following it (the sign of that difference is held to nothing); a field
added to a stage's stored part (`summary.txt` would print one of them, a difference for
s1_g100_Ustep_n04:A added to a Stage 2 part); and "sent" or the list of dropped arms replaced
by another value that reads the same to these checks. Only
`code/su3faultpath.py verify --full` sees these: it re-derives everything byte for byte (measured
575 to 854 s on the laptop the package was built on; once 55 minutes while other work ran) and
is not part of `verify.sh`. The rehearsal tests the runner's
path, not a device. No offline rehearsal tests gate randomisation or the idle pulses: the
simulator's local mode ignores them. The planted fault is a readout error of one qubit or of
several, with no crosstalk, drift or other fault.

**The model's decay while a qubit waits.** The pass rates of this section come from one model of
each snapshot, which adds decay whenever a qubit waits. An investigation of 13 December 2026
(Pacific time), made during the build by another AI agent (not a stored study of the package; its text, which names its
recipe and scripts, is kept with the build's records outside the package), removed that decay, or
doubled it, and ran the package's own pass-rate code unchanged (10,000 trials, the stored seeds).
On FakeMarrakesh, FakeKingston and FakeAachen the Stage 1 pass rate moved by at most 0.005 in the
looked form and 0.015 in the recorded form, and the Stage 2 pass rate by at most 0.005; on FakeFez,
Stage 1 moved by up to 0.037 and Stage 2 by up to 0.006 (all computed). How far the device follows
the model in Stages 1 and 2 is not known. A rehearsal's Stage 1 and Stage 2 verdicts are one
seeded draw (above).

What the check cannot see is in Section 12.

## 9. Processor time

By the formula recorded in the SU(2) round (2 s per job plus 0.35 ms per shot): Stage 0 on six
candidates 35.6 s (96,000 shots), Stage 1 143.4 s (146.2 s in the recorded form), Stage 2 63.6 s;
242.6 s in all for 676,000 shots (245.4 s for 684,000 with Stage 1 in its recorded form); 368.1 s
with a margin of one half on the larger figure. Before Stage 0 the runner requires that the time
left covers that 368.1 s; before Stages 1 and 2 it requires, as in round 1, 1.5 times the
estimate of the stage itself (Section 3). Stage 2 is sent after a Stage 1 FAIL too (Section 3),
so all of these are spent whenever Stage 0 passes and Stage 1 reads PASS or FAIL. The estimates
count the shots sent. Round 1's Stage 0 ran 16 randomised copies of 64 shots (1,024) per circuit
and returned 1,000; if the service charges the shots it runs, the figures are about 2% higher,
within the margin.

What round 1 measured, on `ibm_marrakesh`: its Stage 0 on two lines (32,000 shots) was estimated
at 13.2 s and charged 12 s (read from the job record). The time left on the instance read 462 s
before that job (138 s of 600 s used), so 450 s were left after it (computed); the two looks of
16 December 2026 (Section 11) read 450.0 s left of 600 s. How the service counts a Stage 0 job of 96
circuits, and how it counts Stages 1 and 2, has not been measured. The free plan was recorded as
600 s per 28 days; only the account shows what is left, and the runner reads it (Section 3).
Stage 0's recorded usage is shown beside its estimate before Stage 1 and Stage 2 are confirmed.

## 10. Deviations, and what is not included

Anything not as written here is a deviation. The runner lists the ones it can detect and then
labels the verdict "NOT as pre-registered": a pool of candidate lines or an order of them given by
hand; shots or sampler options other than Section 3's; a form of Stage 1 or dropped arms of Stage
2 other than Stage 0 fixed on the two selected lines; arms left out other than the fallback's arm
I; a job outside `hardware_run/`; a Stage 0 job on lines other than the six pinned candidates; a
Stage 1 job on lines other than the two of the recorded selection; a Stage 2 job on lines other
than those of the Stage 1 job; a job record whose circuits are not the pinned list of its stage
(Section 3); a job that returned a result and is recorded in the folder as ended, refused,
wrongly recorded, cleared or not sent;
a further Stage 0 after round 2 ended at Stage 0 in another folder (its fixed
line, Section 3); stages on different backends; a problem at the pre-registration gate; a change of this file, the parameter
file, the code or the predictions after a job was sent, or between the jobs of a folder; a job id
recorded by hand, or one that turned out not to be the submission's job; a job that the account
shows and the package does not record; a job list that could not be read; a stage sent while
the system did not report its clock as synchronised; a clock that differed from the service's by
more than five minutes; a job that is not the first attempt of its stage;
a stage sent late; an analysis with other than 200 bootstrap
replicates; and every deviation of the validation or analysis that opened the stage's lock. A
deviation is reported beside the result with its reason; it is never dropped from the report. A
Stage 1 or Stage 2 on lines other than the recorded selection is refused by the runner; the
deviation is there for a record that nevertheless shows one.

Not deviations, but listed with the result: the words of Section 1 that every verdict of round 2
carries ("round 2, a new attempt after round 1's Stage 0 FAIL ..."); the selection, the candidates
that did not pass the check and the candidates that passed and are not used (Sections 4 and 7);
consequences fixed in Sections 3 and 4 (the recorded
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
computer can be. Not detectable by the runner (git does not keep the session file, so an edit of
that file leaves no trace in git):

* A folder deleted or moved out of `hardware_run/`.
* A job that returned a result, when its record is moved by hand to another list of the session
  file with its six result fields removed and its stage's result files are deleted or moved out
  of `stage<k>/`. The runner reads those six fields and three kinds of file directly in
  `stage<k>/` and nothing else (Section 3), so the stage would be free again in that folder.
* The same job, when its record is moved by hand to the list of ended jobs with the six fields
  removed and the new job is sent from a second folder; or when the first folder is deleted and
  a session file made by hand names the job's id among its ended jobs. The runner does not ask
  the service for the status of an ended job (the job list of qiskit-ibm-runtime 0.51.0 carries
  none), so it cannot tell that such a job returned a result. The look at the account's job list
  before "yes" does catch every such path in which no session file names the job: the job is
  then listed as one the package does not record.
* The list of deviations of the Stage 0 validation, when it is emptied by hand in the session
  file. Before Stages 1 and 2 the runner compares that record with the stored counts (the
  verdict, the selection, the consequences, the number of candidates that passed, whether the
  data set was the six pinned candidates, and the candidates' table), not its list of deviations
  and not the words "as pre-registered" of its label. Stages 1 and 2 would then not carry those
  lines, while `stage0/result.json` keeps them.
* A look whose record was deleted together with the session file that listed it (when that
  happens before the adoption commit, git holds no copy of the record either); a look made from
  another copy of the package; and whether any look was made at all: with `hardware_run/looks/`
  and the session files gone, `check-prereg` lists no look and can read READY. For this reason
  the screen of every look is also copied for the main session (the Claude session that works
  with Joey on this package), which compares Section 11 with the records and with the export's
  own index before adoption (`README_RUN.md`, steps 5 and 8).
* A table of predicted pass rates that does not belong to the pinned export. The gate compares
  `hardware_run/passrate_pairs.json` with `hardware_run/lines.json` only, and only while that
  table file is there; it does not compare the table with the export, and it does not read a
  table that lies in another folder.
* Without any edit, by one command left out: a Stage 0 FAIL that was analysed and never
  validated does not bring the line "round 2 ended at Stage 0 ..." to a later Stage 0 in another
  folder (Section 3). That later Stage 0 still reads "NOT as pre-registered".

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
six candidate lines in their order and the sha256 of every exported circuit. Pinned at adoption:
the backend; the six candidate lines in order; the sha256 of every exported circuit of Stages 0,
1 and 2 on every candidate line (both forms of Stage 1, as in round 1: 191 files per line, 1,146
in all); the idle delay of the I arms, computed once over the model qubits of all six candidates
(it concerns only the I arms, which are reported without a verdict, and it may differ from round
1's); and the lines of the parameter block below. The two separately written checkers
(`checks/export_independent.py`, `checks/predictions_independent.py`) are pinned with the study
files, and a file beside the two stored studies of round 2 (in `rehearsal/checkstudy/` or
`rehearsal/faultpath/`) that the study does not write stops the gate. The parameter file does
not pin `verify.sh`, the tests (`tests/`), or `checks/thrown_away.py` with the data it reads
(`checks/thrown_away_data/`), nor `checks/reference_data/`, which a test reads; git holds them
with the rest of the package.

parameters_su3_round2.json sha256: ffcf5629f79c73d7efce9733b69b97bdc2d3cc97e060990846df129ccda33027

The block below is written by the runner (`params`) and read back by its gate: a submission is
refused unless the block here equals the one the code writes for the parameter file quoted above.
Where the prose of this text and the block differ, the block governs; the gate reads the block,
not the prose. If a parameter is changed before adoption, Sections 6, 8 and 9 are rewritten to
the new values and the change and its reason are stated here.

Carried over from round 1: the Stage 2 lock. Round 1's draft sent Stage 2 only after a Stage 1
PASS. Joey decided on 11 December 2026 ("Send it anyway") that Stage 2 is sent whatever Stage 1's
verdict, so that Stage 2 gets its own verdict (`SPEC.md`, section 18; `DECISIONS.md`, B5). The
block's line "Stage 2 only after a Stage 1 pass" therefore reads no, as in round 1.

**The frozen parameters of round 1.** The five code files that every prediction file hashes
(`code/su3models.py`, `su3circuits.py`, `su3predict.py`, `su3manifest.py`, `su3quantities.py`) are
byte for byte those of round 1, so that the prediction files stay byte for byte round 1's. The
parameter file therefore still carries round 1's settings `su3manifest.PARAMS` unchanged, and three
of its entries describe round 1's two-line layout: the name ("... round 1"),
`placement.layouts_per_stage` 2, and Stage 0's `per_logical_circuit` 2000. For Stage 0 these three
entries are superseded by the parameter file's separate block `round2` (the number of candidates,
their labels in order, the check, the selection, the minimum of two, the fixed start of the job
list, round 1's job and verdict) and by the block below. `layouts_per_stage: 2` still holds for
Stages 1 and 2.

The block below is what `params --isa isa/ibm_kingston` wrote on 16 December 2026 (UTC) for the
export named below (`README_RUN.md`, step 7). The lines of round 2 stand where the runner writes
them: `round: 2` and the line on round 1 right after `BEGIN PARAMETER BLOCK`, and the five lines
from `candidate lines checked at Stage 0` to `the account's job list is read from` right after
`lines chosen by`. In the draft the backend, the six lines and `lines chosen by` read
"none (draft)", as round 1's draft did, and the sha256 line above quoted the draft's parameter
file, written without an export. For adoption both were replaced by what that command printed
(`README_RUN.md`, steps 7 and 8); the gate refuses a text whose sha256 line and block are not
those of the parameter file beside it.

```
BEGIN PARAMETER BLOCK
round: 2
round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; Stages 1 and 2 not sent
backend: ibm_kingston
line A (x, y, z): 48, 49, 50
line B (x, y, z): 106, 105, 117
line C (x, y, z): 57, 67, 68
line D (x, y, z): 75, 59, 55
line E (x, y, z): 118, 129, 128
line F (x, y, z): 69, 70, 71
lines chosen by: ranking
candidate lines checked at Stage 0: 6
check of a line: round 1's Stage 0 rule on that line alone (a tie is not a most frequent outcome)
Stage 0 passes when at least this many candidates pass the check: 2
lines of Stages 1 and 2: the first two candidates in the order above that pass the check
the account's job list is read from: 2026-12-13T00:00:00Z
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

The paragraphs below were filled by the main session (an AI agent) on 16 December 2026, before
adoption, from what `lines`, `export-isa`, `predict-passrate` and `params` printed
(`README_RUN.md`, steps 5 to 7), from their records and from Joey's answers; one place of Section
13 was filled the same day. The draft marked each such place, and the runner's gate refuses an
adopted text that still holds one. Once this text is adopted, the gate also reads `SPEC.md`,
`DECISIONS.md`, `README_RUN.md` and `README.md` for such a place, whatever the case of its words,
and refuses while one of them holds one.

Backend and lines: the backend is `ibm_kingston`. The six candidate lines, in order, each with
its qubits x, y, z and its rank in the ranking: A 48, 49, 50 (rank 1); B 106, 105, 117 (rank 4);
C 57, 67, 68 (rank 5); D 75, 59, 55 (rank 6); E 118, 129, 128 (rank 9); F 69, 70, 71 (rank 10).
They are the six separate lines that the ranking rule of Section 3 gave at the look of
2026-12-16T15:34:51Z (look 2 below), on the calibration that the backend dates
2026-12-16T06:44:55-08:00; the readout figures of that calibration carry the date
2026-12-16T04:33:30-08:00. The export folder is `isa/ibm_kingston`: 1,146 circuit files, three
index files and their three sha256 files, 1,152 files in all. The file quoted above pins this
backend, these lines and the sha256 of every exported circuit.

Why this backend. This text was drafted for `ibm_marrakesh`, round 1's backend. On 16 December
2026 Joey ran `lines --backend ibm_marrakesh` (after 10:16:50 UTC, when step 4 wrote the session
file, and before 10:21:14 UTC, when he pasted its output). It ended with an error of the service
library before anything was ranked, shown or recorded: the service's list of backends for his
pinned instance held no `ibm_marrakesh`. Why it is absent is not known. The main session then
showed Joey, for `ibm_kingston` and `ibm_fez` (the two other backends that his note of 13 December
2026 names): the number of jobs waiting (1 and 383), IBM's median readout error (0.98% and 1.12%)
and IBM's layered two-qubit error (0.33% and 0.43%), all read on IBM's public page at that time,
and the Stage 1 pass rates of the stored snapshots FakeKingston and FakeFez (0.955 and 0.836;
0.958 for FakeMarrakesh; Section 8). It recommended `ibm_kingston`, if Joey's instance listed it
and his job list showed no job on it since 2026-12-13T00:00:00Z, named waiting for `ibm_marrakesh`
as a third way, and offered the two names as answers that it had worded. Joey chose the offered
answer "ibm_kingston" (10:29:45 UTC) and typed (10:30:16 UTC): "appears no more marrkesh just fez
and kingston now". That message speaks of what his instance lists; he said nothing then about the
job list, and his answer on it came later (16:17:45 UTC, below). So the backend was chosen with
those figures in view, and before any
look at a ranking had been recorded for round 2 (the first record is of 10:33:11 UTC;
`DECISIONS.md`, part D). No rule, tolerance or limit of this text was changed for it.

Every look at the ranking before adoption, with its calibration time and the lines it gave, and
every export and adoption made before a Stage 0 job was sent (Section 3), from the list of the
looks that `check-prereg` prints and from the records in `hardware_run/looks/`. Joey ran each of
these commands in the round 2 package folder and copied his screens to the main session:

1. 2026-12-16T10:33:11Z, `lines --backend ibm_kingston` (record
   `hardware_run/looks/lines-20261216T103311Z.json`), calibration time 2026-12-16T02:15:02-08:00:
   A 48, 49, 50 (rank 1); B 106, 105, 117 (rank 2); C 64, 65, 77 (rank 4); D 110, 109, 108
   (rank 6); E 148, 149, 150 (rank 7); F 69, 70, 71 (rank 11). These six lines were not exported.
2. 2026-12-16T15:34:51Z, `lines --backend ibm_kingston` (record
   `hardware_run/looks/lines-20261216T153451Z.json`), calibration time 2026-12-16T06:44:55-08:00:
   the six lines named above. `hardware_run/lines.json` holds this look.
3. 2026-12-16T15:46:15Z, `export-isa --backend ibm_kingston` (record
   `hardware_run/looks/export-20261216T154615Z.json`): the export of the six lines of look 2 into
   `isa/ibm_kingston`. Its index files give 2026-12-16T15:34:51Z as the time of their lines. The
   separately written check of the export (`checks/export_independent.py`), which Section 3
   requires before adoption, was run by Joey after the export; his copied screen shows that it
   ended `export_independent ibm_kingston: PASS`.

This text is adopted once, on the date of its line 3; no adoption of round 2 was made before it.
The command of 16 December 2026 that named `ibm_marrakesh` (above) left no record of a look: it
ended before the runner had ranked or shown anything.

Why two looks at the ranking. After look 1 (2:33 am Pacific time) the main session wrote to Joey
(10:38:13 UTC) that the export fixes the six lines for the whole round, and offered two answers:
"Stop here", which it recommended (he would run the lines step again the next day, and the lines
would then come from that day's calibration and be used as they come), and "Go on now". Joey
pressed neither. His next message (15:12:38 UTC), typed by him, was "its the next morning lets go
on". At 15:27:15 UTC the main session gave him the lines step again and wrote that the day's
ranking replaces the night's and that its six lines are used as they come. Joey ran it, and the
six lines of look 2 were exported as they came. So the second look was the main session's
proposal, made after look 1 had been seen; its reason, given at 10:38:13 UTC, was a rested reading
before steps that cannot be taken back, "not a judgement about the device". The rule for its lines
was stated before that look was made, and by the main session's record no choice was made between
the two rankings after it. Lines A, B and F are
on the same qubits in both looks; C, D and E differ. Both rankings and their predicted repeat
agreements (0.9837 to 0.9951 at look 1, 0.9839 to 0.9954 at look 2) had been seen by Joey and by
the main session when the export was made. The table below was computed after the export, for the
lines of look 2 only. No tolerance or limit was changed.

No job of round 2 had been sent at any of these looks. This sentence stands on Joey's word. Asked
on 16 December 2026 (16:05:37 UTC) what his account's job list showed for `ibm_kingston` since
2026-12-13T00:00:00Z, he chose "No jobs there" (16:17:45 UTC), the first of two answers that the
main session had worded and offered (the other was "It shows jobs"); the main session did not see
the list. At both looks at the ranking the service reported 150 s of the instance's
600 s as used. The number six was fixed by Joey on 12 December 2026, before any look at a ranking
for round 2.

Predicted pass rates for every pair of the six candidates (`README_RUN.md`, step 6), for a
simulated device with exactly the day's calibration numbers (two ways of modelling the readout
errors; a real device has errors this simulation leaves out): Stage 1 in its looked form and in
its recorded form, and Stage 2, for each of the fifteen pairs. The table below is as
`predict-passrate` printed it on 16 December 2026 and wrote it to
`hardware_run/passrate_pairs.txt`: the calibration that the backend dates
2026-12-16T06:44:55-08:00, the six lines above, 10,000 trials for each figure.

```
computed from hardware_run/lines.json (sha256 ccf0a5355491859d5d81df57a018d4f36c57a5abe6af9823e4c1ac5b0c88295d) and the export isa/ibm_kingston (index sha256: Stage 1 00522eeb8b0e11c0ce49c7135eaea75376df335843eb9cf8ecd3e4ca69f06961, Stage 2 06f42a54d97457909808ae67c32d9e4eb0819401ea146379bd75c10dce58dc15); 282 s
Predicted pass rates of every pair of candidate lines (round 2, R19).  Information only: no rule of the pre-registration reads this table; the lines of Stages 1 and 2 are chosen by the check of Stage 0 alone.
Simulation of a device with exactly the stored calibration numbers (the rehearsal's error model); a real device has errors the model leaves out.  Reported only: no rule uses these numbers.
It draws 2,000 shots per line for each circuit, as the stored pass-rate study did; the service returns 2,048 (32 randomised copies of 64 shots), so these figures are very slightly pessimistic.
backend ibm_kingston, calibration 2026-12-16T06:44:55-08:00; candidate lines A [48, 49, 50], B [106, 105, 117], C [57, 67, 68], D [75, 59, 55], E [118, 129, 128], F [69, 70, 71]; 10000 trials per figure.
readout models: averaged = averaged readout error (the stored study's model); separate = the two kinds of readout error separately.
shots per logical circuit: Stage 1 looked 4,000, Stage 1 recorded 4,000, Stage 2 4,000 (half on each line of the pair).

  pair   readout   Stage 1 looked (tau 0.050)              Stage 1 recorded (tau 0.050)            Stage 2 (tau 0.040)
                   pass +- sampling error D exact tau 95%  pass +- sampling error D exact tau 95%  pass +- sampling error D exact tau 95%
  A, B   averaged  0.9168 +- 0.0028        0.0144   0.055  0.8973 +- 0.0030        0.0196   0.060  0.9710 +- 0.0017        0.0060   0.040
         separate  0.9187 +- 0.0027        0.0144   0.055  0.9060 +- 0.0029        0.0196   0.055  0.9703 +- 0.0017        0.0060   0.040
  A, C   averaged  0.9298 +- 0.0026        0.0136   0.055  0.9177 +- 0.0027        0.0181   0.055  0.9698 +- 0.0017        0.0061   0.040
         separate  0.9406 +- 0.0024        0.0136   0.055  0.9289 +- 0.0026        0.0181   0.055  0.9707 +- 0.0017        0.0061   0.040
  A, D   averaged  0.9477 +- 0.0022 ~      0.0114   0.055  0.9444 +- 0.0023        0.0156   0.055  0.9738 +- 0.0016        0.0053   0.040
         separate  0.9537 +- 0.0021 ~      0.0114   0.050  0.9532 +- 0.0021 ~      0.0156   0.050  0.9736 +- 0.0016        0.0053   0.040
  A, E   averaged  0.9189 +- 0.0027        0.0141   0.055  0.9106 +- 0.0029        0.0187   0.055  0.9692 +- 0.0017        0.0068   0.040
         separate  0.9297 +- 0.0026        0.0141   0.055  0.9194 +- 0.0027        0.0187   0.055  0.9696 +- 0.0017        0.0068   0.040
  A, F   averaged  0.9051 +- 0.0029        0.0158   0.055  0.8913 +- 0.0031        0.0175   0.060  0.9738 +- 0.0016        0.0058   0.040
         separate  0.9089 +- 0.0029        0.0158   0.055  0.8972 +- 0.0030        0.0175   0.060  0.9730 +- 0.0016        0.0058   0.040
  B, C   averaged  0.9317 +- 0.0025        0.0133   0.055  0.9322 +- 0.0025        0.0165   0.055  0.9689 +- 0.0017        0.0058   0.040
         separate  0.9441 +- 0.0023        0.0133   0.055  0.9321 +- 0.0025        0.0165   0.055  0.9719 +- 0.0017        0.0058   0.040
  B, D   averaged  0.9602 +- 0.0020        0.0112   0.050  0.9495 +- 0.0022 ~      0.0140   0.055  0.9692 +- 0.0017        0.0050   0.040
         separate  0.9596 +- 0.0020        0.0112   0.050  0.9516 +- 0.0021 ~      0.0140   0.050  0.9693 +- 0.0017        0.0050   0.040
  B, E   averaged  0.9284 +- 0.0026        0.0138   0.055  0.9158 +- 0.0028        0.0171   0.055  0.9696 +- 0.0017        0.0066   0.040
         separate  0.9354 +- 0.0025        0.0138   0.055  0.9202 +- 0.0027        0.0171   0.055  0.9716 +- 0.0017        0.0066   0.040
  B, F   averaged  0.9170 +- 0.0028        0.0146   0.055  0.9027 +- 0.0030        0.0175   0.055  0.9724 +- 0.0016        0.0056   0.040
         separate  0.9210 +- 0.0027        0.0146   0.055  0.9055 +- 0.0029        0.0175   0.055  0.9722 +- 0.0016        0.0056   0.040
  C, D   averaged  0.9637 +- 0.0019        0.0104   0.050  0.9612 +- 0.0019        0.0126   0.050  0.9704 +- 0.0017        0.0050   0.040
         separate  0.9690 +- 0.0017        0.0104   0.050  0.9664 +- 0.0018        0.0126   0.050  0.9707 +- 0.0017        0.0050   0.040
  C, E   averaged  0.9438 +- 0.0023        0.0131   0.055  0.9359 +- 0.0024        0.0156   0.055  0.9712 +- 0.0017        0.0066   0.040
         separate  0.9461 +- 0.0023 ~      0.0131   0.055  0.9383 +- 0.0024        0.0156   0.055  0.9704 +- 0.0017        0.0066   0.040
  C, F   averaged  0.9386 +- 0.0024        0.0124   0.055  0.9235 +- 0.0027        0.0141   0.055  0.9706 +- 0.0017        0.0056   0.040
         separate  0.9404 +- 0.0024        0.0124   0.055  0.9269 +- 0.0026        0.0141   0.055  0.9731 +- 0.0016        0.0056   0.040
  D, E   averaged  0.9616 +- 0.0019        0.0110   0.050  0.9557 +- 0.0021        0.0132   0.050  0.9696 +- 0.0017        0.0058   0.040
         separate  0.9657 +- 0.0018        0.0110   0.050  0.9589 +- 0.0020        0.0132   0.050  0.9703 +- 0.0017        0.0058   0.040
  D, F   averaged  0.9579 +- 0.0020        0.0106   0.050  0.9513 +- 0.0022 ~      0.0124   0.050  0.9705 +- 0.0017        0.0048   0.040
         separate  0.9610 +- 0.0019        0.0106   0.050  0.9528 +- 0.0021 ~      0.0124   0.050  0.9730 +- 0.0016        0.0048   0.040
  E, F   averaged  0.9260 +- 0.0026        0.0127   0.055  0.9199 +- 0.0027        0.0147   0.055  0.9687 +- 0.0017        0.0064   0.040
         separate  0.9352 +- 0.0025        0.0127   0.055  0.9267 +- 0.0026        0.0147   0.055  0.9721 +- 0.0016        0.0064   0.040

  "D exact" is the largest distance of the infinite-shot two-line average from the prediction; "tau 95%" is the smallest tolerance on the 0.005 grid at which 95 of 100 trials pass ("none": no finite one).  A pass probability marked "~" lies less than twice its sampling error from 0.95.
  "+-" is the sampling error of this simulation (sqrt(p(1-p)/trials)), not an error of the device; where no trial or every trial passed, the 95% bound 3/trials is printed instead.
  Each line's exact distributions are computed once per readout model and stage and shared by the pairs it is in (every exported file runs on its own line); every pair is drawn with the same seed, the seed a simulation of that pair alone uses (predict_passrate with pair=), so a row equals that simulation exactly.  The two lines of a pair are drawn one after the other in the order of their labels, so the draws of a common line are shared only where it is the first line of both pairs (A in (A, B) and in (A, C)); everywhere else they differ.
  The two readout models differ only in the shot noise left after the in-job readout correction, which removes either model exactly ("D exact" is the same); hold the lower figure against your decision.

  predicted repeat agreement of a look ((1-e0)^2 + e0^2 + (1-e1)^2 + e1^2)/2, marked * below 0.97:
    layout A q1 (qubit  49): P(1|0) 0.0024  P(0|1) 0.0098  agreement 0.9879   (from the averaged error 0.9879)
    layout A q0 (qubit  50): P(1|0) 0.0000  P(0|1) 0.0076  agreement 0.9925   (from the averaged error 0.9925)
    layout B q1 (qubit 105): P(1|0) 0.0012  P(0|1) 0.0098  agreement 0.9891   (from the averaged error 0.9891)
    layout B q0 (qubit 117): P(1|0) 0.0027  P(0|1) 0.0059  agreement 0.9915   (from the averaged error 0.9915)
    layout C q1 (qubit  67): P(1|0) 0.0020  P(0|1) 0.0144  agreement 0.9839   (from the averaged error 0.9838)
    layout C q0 (qubit  68): P(1|0) 0.0005  P(0|1) 0.0081  agreement 0.9915   (from the averaged error 0.9915)
    layout D q1 (qubit  59): P(1|0) 0.0015  P(0|1) 0.0032  agreement 0.9954   (from the averaged error 0.9954)
    layout D q0 (qubit  55): P(1|0) 0.0032  P(0|1) 0.0115  agreement 0.9855   (from the averaged error 0.9855)
    layout E q1 (qubit 129): P(1|0) 0.0010  P(0|1) 0.0110  agreement 0.9882   (from the averaged error 0.9881)
    layout E q0 (qubit 128): P(1|0) 0.0007  P(0|1) 0.0061  agreement 0.9932   (from the averaged error 0.9932)
    layout F q1 (qubit  70): P(1|0) 0.0037  P(0|1) 0.0110  agreement 0.9855   (from the averaged error 0.9855)
    layout F q0 (qubit  71): P(1|0) 0.0034  P(0|1) 0.0090  agreement 0.9876   (from the averaged error 0.9876)
```

For the pair A, B the table gives 0.9168 and 0.9187 for Stage 1 in its looked form, 0.8973 and
0.9060 in its recorded form, and 0.9710 and 0.9703 for Stage 2 (averaged and separate readout
model). Over the fifteen pairs Stage 1 lies between 0.9051 and 0.9690 in its looked form and
between 0.8913 and 0.9664 in its recorded form, and Stage 2 between 0.9687 and 0.9738. For the pair
A, B the column "tau 95%" reads 0.055 for Stage 1 in its looked form, 0.060 and 0.055 in its
recorded form, and 0.040 for Stage 2. tau1 stays 0.050 and tau2 stays 0.040.

The table's line that begins "It draws 2,000 shots" states the program's assumption that the
service returns 2,048 shots per line; in round 1's Stage 0 the service returned exactly the 1,000
shots sent on each line (Section 3).

With this table on his screen Joey typed (15:53:21 UTC) the question: "does this check if our
threshold makes a false auto fail because the qubit agreement?" The main session answered that the
table simulates Stages 1 and 2 only, and that the threshold 0.95 of the repeat agreement is not
part of the check of a line: below it, on a line that is used, the consequences of Section 4 apply
(for q1, the recorded form of Stage 1; for q0 or q1, Stage 2 without a verdict). It also gave him
its own estimate from the same calibration, which is not an output of the package: the largest
final readout error of either kind among the eighteen
qubits of the six lines is 0.0159, against the limit 0.050, and the lowest predicted repeat
agreement is 0.9839, against 0.95. These are calibration figures, not a forecast: on round 1's
line B the calibration predicted a repeat agreement of 0.996 for q1, and the job measured 0.7675
(Section 4). Three AI agents checked a draft of that answer. No rule, tolerance or limit was
changed.

The figures of the table are information only; no rule uses them, and
the pair used is fixed by the rule of Section 4, not by these figures. They are computed from
`hardware_run/lines.json` as committed with this text; the runner leaves that file unchanged once
the text is adopted. `predict-passrate` writes the table to `hardware_run/passrate_pairs.txt` and
`passrate_pairs.json`, beside `lines.json`, and refuses to write them again once the text is
adopted. `passrate_pairs.json` records the sha256 of the `lines.json` it was computed from; after
any later `lines --backend` or `export-isa --backend` before adoption, `predict-passrate` is run
again. While this text is a draft, `check-prereg` prints a warning, which is not one of its
problems, when the table was computed from a `lines.json` other than the one in place; once the
text is adopted, the gate refuses on it. The gate makes this comparison only while
`hardware_run/passrate_pairs.json` is there. It reads nothing of that file but the sha256
recorded in it, and it compares the table with `hardware_run/lines.json`, not with the export
(Section 10). The way back from an adopted text whose table no longer belongs to `lines.json`
is the one the gate's message names: line 3 back to "Status: DRAFT", `predict-passrate` again,
the new table here, and the text adopted again, with both adoptions recorded here. After a new
export made from another folder under `hardware_run/` (Section 3), the table lies in that
folder, beside its own `lines.json`, and the gate does not read it.

## 12. Known limits

**What round 1's job showed about the service.** The runner has sent one job to the service:
round 1's Stage 0, job dcemp4torb1c738u539g on ibm_marrakesh, 12 December 2026. (It also contacted
the service without sending a job: in round 1, among other times, for its two looks and its two
exports (round 1's Section 11) and to fetch its job's results, and on 16 December 2026 for the
command that named `ibm_marrakesh`, for the two looks with `ibm_kingston` and for the export;
Section 11.) Read from
its job record and result: the plan read open (free); the runner's check of the instance passed;
the library's own checks before "yes" passed (a request of 18,760 bytes); the job was created at
15:47:31Z, ran from 15:47:32Z and finished at 15:47:50Z, and its results were fetched at
15:48:02Z; it held 32 circuits of 1,000 shots, with gate randomisation and idle pulses (XY4) on,
and the service accepted it with both options set and returned results; it returned exactly 1,000 shots
per circuit; the service charged 12 s against an estimate of 13.2 s, and the time left read 462 s
before it; the calibration snapshot at submission recorded no number as missing (it holds no
qubit frequency); its result carries no deviation, so (judged from that) no look at the account's job list showed
a job the package does not record, and no look failed. The verdict was FAIL (as pre-registered).

**Still unknown.** Everything that round 1's job showed, it showed on `ibm_marrakesh`. The runner
has sent no job to `ibm_kingston`, so whether the service accepts the options of Section 3 there
and returns the shots sent has not been seen. Also unknown: how processor time is counted for a
Stage 0 of 96 circuits, and for Stages 1
and 2 (never sent); how soon a job just created shows in the account's job list; the fallback
sampler, which was rehearsed only at 64 shots per circuit, because of a fault in the simulator's
local mode (at 2,000 shots per line, Stage 1 took 209 s to prepare after the stage was marked as
started and made a request of 50.5 MB: review, one measurement on a stored snapshot; Stages 0 and
2 are smaller). The rate at which lines fail the check on `ibm_kingston` is not known: in round 1,
on `ibm_marrakesh`, one line of two would have failed it.

**What the check of a line cannot see.**

* A line whose only fault is that an idle qubit is disturbed while its neighbour is looked at.
  In round 1 the broken line B passed every most-frequent test, most narrowly by 349 runs to 326
  (circuit `s0_mcm_flip_1`) and by 354 runs to 327 (`s0_mcm_prep1_1`); its smallest share of the
  certain outcome was 0.349 (read from round 1's counts). It failed only on the readout limit. A
  fault of that kind passes the check. In a reviewer's
  simulation (review, 12 December 2026; not a stored study of the package) a bit flip of q0
  after q1's look at a rate of 0.05 cut Stage 1's pass rate to between 0.27 and 0.64 (0.84 to
  0.97 without it), and at 0.10 to about 0. In that simulation the fault lowered Stage 1's pass
  rate on every snapshot and never raised it; but at a rate of 0.05 Stage 1 still passed 27 to
  64 times in a hundred, so a PASS does not show that the selected lines were free of it. A
  threshold on the share of the certain outcome was examined and not adopted (`DECISIONS.md`,
  part D, M2).
* No Stage 0 circuit uses the q1 – q2 coupler, which Stage 1's recorded form uses (true in round 1).
* No Stage 0 circuit looks at q0 and q1 at the same moment, which Stage 2's arms M and T do.
* A selected line can change between the check and the later stages: up to 7 days after the
  fetch of the stage before, and the queue comes on top. The time from the end of the earlier job
  to the start of the later one is reported (Section 3).

**What the pass rates rest on.** The pass rates of Section 8 come from one model of each stored
snapshot, which adds decay whenever a qubit waits. Removing or doubling that decay moved them by
at most 0.015 on the three snapshots of the study (the largest move was in Stage 1's recorded
form) and by up to 0.037 on FakeFez, computed by an investigation of 13 December 2026 (Pacific
time) that is not a stored study of the package (Section 8). How far the device follows the model in Stages 1 and 2 is not known. A
rehearsal's Stage 1 and Stage 2 verdicts are one seeded draw (Section 8) and say nothing about
pass rates.

## 13. Who made this

Round 1, as its own Section 13 says: the design, the models, the code, the tests, the checks, the
rehearsals and its text were produced between 1 and 12 December 2026 by Claude (Anthropic) AI
agents under Joey Messina's direction. Further agents of the same kind attacked the package in
two review rounds and six further passes, the latest on 8 December; the fixes are sections 11 to
17 of `SPEC.md`, and the limits that remain are listed in `DECISIONS.md`, part C. The change of
the Stage 2 lock that Joey decided on 11 December (`SPEC.md`, section 18) was built afterwards by
a further AI agent of the same kind; none of the earlier passes saw it. Three further agents
checked it on 12 December and one more fixed what they found (`SPEC.md`, 18.9); one further agent
then checked those fixes and found no major fault (`SPEC.md`, 18.10). Every pass of round 1
found something.

Round 2 was designed on 12 December 2026, after round 1's Stage 0 FAIL of that day. Three Claude
(Anthropic) AI agents each proposed a design independently, a fourth analysed round 1's counts, and
three more reviewed the merged draft (the numbers of the check; an attack on the rules; a build
plan checked against the code). Joey Messina decided on 12 December 2026 that six candidate lines
are checked, that the check of a line is round 1's Stage 0 rule applied to that line alone and that
round 1's consequences are kept on the two selected lines ("Keep round 1's fix-ups", against the
recommendation of the session that merged the designs), and that the later stages are sent within 7
days.

The code, tests, studies and texts of round 2 were then built and checked by further AI agents of
the same kind; `SPEC.md`, 19.6, records the build stage by stage, what each check found and what
was fixed. The build ran from 12 to 15 December 2026 in stages, each written by one agent. Dates of
the build are those of the laptop's clock (Pacific time) unless marked UTC. Of the eight stages
before attack round 1, three had an independent check each (one found one major and four minor
faults, and all five were fixed; one found one blocker, three major faults and smaller ones, and a
fixer applied fourteen of its findings; one was cut short before its test runs ended and confirmed
no test result, and by reading and probes it found six smaller points, all six fixed in the next
stage); the other five had no independent check of their own. On 13 December seven agents attacked
the whole build (41 findings: no blocker, 4 major, 24 minor, 13 notes); two earlier starts of that
attack were stopped before any attacker reported. Two first checks of the fixes of that attack were
stopped by a usage limit before they reported; they are not counted. On 15 December three agents
checked the fixes of that attack (37 findings: no blocker, 3 major, 25 minor, 9 notes), and four
agents took a last look at the fixes of that check (21 findings, no blocker and no major).
`SPEC.md`, 19.6, says what was fixed after each pass and what was left as it is (`DECISIONS.md`,
part C). Every pass found something. No total count of passes is given: `SPEC.md`, 19.6, records
checks of different kinds (of one stage, of the whole build, of the documents, of the hand-over, of
a commit message), some stopped before they reported, and does not count them.

Joey's first run of `verify.sh`, on 15 December 2026 in the package folder on the Seagate with its
temporary folders in /tmp, ended FAILED: two cases of `tests/test_round2.py` stopped at a `git
clone --local`, which cannot make its hard links between two drives. No run before it had been made
in the package folder as `README_RUN.md`, step 2, gives it. The main session's earlier full runs
had their temporary folders beside their clones in the home folder. From the cause, any earlier run
in which the cases of that test file that used `git clone --local` passed must have had its
temporary folder on the drive of its clone. After Joey's first run, four agents read the package
for faults of that kind, and a fifth tried to refute their one finding about the runner that was
rated above a note and reproduced it; what they found and what was left as it is (among it
`DECISIONS.md`, part C, L33 and L34) is in `SPEC.md`, 19.6. The correction changed those two lines
of that test file and no file of the runner. Two more agents read the correction and named 17 and
12 points in the documents; no agent checked the main session's last pass over those documents. AI
agents also checked the hand-over and drafts of the third commit's message; they found sentences in
the message that said more than the records show, and the main session reworded them and made the
third commit a second time (389f101). On 16 December 2026 (UTC) the main session (a further AI
agent) ran `verify.sh` in full on the corrected files (commit 1a48dc2, the same files as 389f101),
in a clone on the Seagate and not in the package folder, with TMPDIR not set, started by a job
script under `script` and not in a terminal window (run V, 00:32:17 to 02:19:43 UTC); it ended OK.
Joey's second run, on the corrected package (commit 389f101) in the package folder, started at
03:22:57 UTC on 16 December 2026; the lines he copied from its end show 19 test files with none
failed, all seventeen steps `ok` and the paragraph that begins `OK:`. Its end time is not recorded.

The account of round 2 above, from "The build ran from 12 to 15 December 2026" on, was written
after Joey's second run; the sentences before it stand as at commit 389f101, but for their line
breaks. The changes made to the documents after that run were drafted and checked by AI agents in
three passes on 16 December 2026 (ten agents in the first, seven in the second, ten in the third;
`SPEC.md`, 19.6) and put together by the main session (a further AI agent). In this text they are:
its opening lines; the sentences of Sections 1, 8, 9 and 12 that name the backend or report what
was seen on 16 December 2026; Section 11 from the sha256 line on; and, in this section, the account
of round 2 from those words on, this paragraph and the next. In the other documents they are, among
others: corrections to the account of the build, a reading of the tests around 00:00 UTC
(`DECISIONS.md`, part C, L15), Joey's recorded answers, and the change of backend that Section 11
and `DECISIONS.md`, part D, record. The main session filled Section 11 from the runner's records,
Joey's copied screens and his answers. Four AI agents of the third pass then checked the filled
text against those records; two more read it again after the main session's corrections; and one
last agent read the corrections that the main session made after that, and the main session then
applied the replacements that agent proposed, word for word. `README_RUN.md`, step 8, asks Joey to
read this text before he adopts it; apart from that reading, no person reviewed these changes.
`verify.sh` was not run again in the round 2 folder after them.

These answers of Joey's that these documents quote were answers that Claude had worded and offered
to him and that he chose: "Send it anyway" (11 December 2026; offered as "Send it anyway
(Recommended)"), "Adopt it", "6 lines" (offered as "6 lines (Recommended)"), "Keep round 1's
fix-ups" and "Within 7 days" (12 December 2026), "Accept, no changes" (15 December 2026), and
"ibm_kingston" and "No jobs there" (16 December 2026). The messages of 16 December 2026 that
Section 11 quotes ("appears no more marrkesh just fez and kingston now", "its the next morning lets
go on", and his question on the table) he typed himself, as he did the words "shares same free qpu
usage if thats your question" (10:34:29 UTC) that `DECISIONS.md`, part D, quotes; `DECISIONS.md`,
part D, also gives his note of 13 December 2026 as typed. For his other quoted words in these
documents, the records gathered for step 8 do not say which kind they were.

The locks and labels are an aid for a careful user, not a guarantee
(Section 10). No person has reviewed the code. No physicist has reviewed any of it.
"Independent" and "separately written" mean work by another AI agent of the same kind (for code:
written from the specification, importing none of the first program's code); they do not mean
review by a person.
