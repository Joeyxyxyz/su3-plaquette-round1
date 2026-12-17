# Results of rounds 1 and 2, in plain words first

Written on 17 December 2026 (UTC) by Claude, an AI agent, at Joey Messina's request. The verdicts
and scored numbers are copied from the result files in `hardware_run/` (round 2) and
`round1_record/` (round 1), the predicted pass rate from `hardware_run/passrate_pairs.txt`, the
commit times from this repository's history and the push times from the main session's record of
the push. Where this text and a result file differ, the result file governs. Three AI agents
checked a draft of this text against those files, and the main session corrected it after them;
the paragraph on how much SU(3) is in the circuits was added afterwards and no agent checked it.

## In plain words: what the experiment did

**The idea.** The strong force, which binds quarks into protons and neutrons, is described by a
theory whose force-field part is called SU(3) gauge theory. When that theory is put on a grid
of points, its smallest building block is a plaquette: one small square of four grid links,
whose state says which kind of force field (flux) runs round it. This experiment takes the simplest
version of one such square, cut down to a handful of states, so that it fits into two quantum
bits (qubits) of a quantum computer.

**What was tested is the machine, not the force.** For a toy this small an ordinary computer can
work out exactly what a perfect quantum computer must give. So the experiment cannot tell us
anything new about the strong force. It asks one question: does a real IBM quantum processor,
with its noise, give the numbers that a perfect one would give, within limits written down
beforehand?

**The rules came first.** The programs to run (circuits), the exact predictions and the
pass-or-fail limits were fixed, adopted and made public before any data of round 2 existed
(round 2 was written with round 1's Stage 0 result in view). The adopted
text was pushed to this repository at 17:44 UTC on 16 December 2026, and the first job was
created at 17:47 UTC, about three minutes later. A result that misses a limit is posted as a
FAIL. Any later try is a new attempt under its own rules and is labelled as one: round 2 is
itself a new attempt after round 1's FAIL of 12 December 2026 on another processor (below).

**Three stages were run on the processor `ibm_kingston`.**

* **Stage 0, a health check.** On six candidate groups of three neighbouring qubits ("lines"),
  16 short test programs each. A line passes if every qubit is read correctly at the end (each
  error below 5%) and every program with a certain answer gives that answer most often. How well
  a measurement in the middle of a program works is measured too; it does not decide whether a
  line passes, but it fixes how the later stages run. Stage 0 passes if at least two of the six
  lines pass, a weaker rule than round 1's. Five of the six lines passed. On the
  sixth, one qubit was read wrongly in 5.6% of the runs that had set it to 1; the limit is 5%.
  By a rule fixed in advance, the first two lines that passed, A and B, were used for the rest.
  Using lines that passed makes a later PASS likelier; it says nothing better about the device
  (pre-registration, Section 1).
  Verdict: PASS.
* **Stage 1, the square on its own.** 101 programs on each of the two lines (some of them are
  calibration and control programs). The main ones prepare the lowest-energy state of the square.
  Some then "look": part-way, they measure the one qubit that says whether quark-type flux runs
  round the square; others do not. The point is to compare "looked at" with "not looked at".
  Then the state is moved on in time and both qubits are read. In most programs that move was
  worked out beforehand on an ordinary computer and the processor applies it as three fixed
  operations, whatever the time; only the "step" programs make the processor carry out the change
  in small real steps. From the counts come 32
  numbers, and each had to lie within 0.050 of its exact prediction. Thirty did. Two did not; the
  larger miss was 0.057. Verdict: FAIL.
* **Stage 2, a pair of opposite charges in the model.** 44 programs on each of the two lines. A
  fixed quark-type charge and its opposite (charges of the model, not real particles) sit at
  opposite corners of the square, joined by a line of force that can lie along one path round the
  square, along the other, or along both. In some programs a look asks which path the line is on;
  in runs where it finds the first path, the chance of finding the second path later rises and
  falls with time, and the programs measure that. From the counts come 16 numbers, and each had to
  lie within 0.040 of its prediction. All did; the largest miss was 0.023. Verdict: PASS.

**What this means, and what it does not.**

* Stage 1 is a FAIL: by the rules, one number outside the limit is enough, and two were outside
  (they missed by 0.057 and 0.052, against a limit of 0.050). Both are looked-at readings at the
  stronger coupling, at the two longest of its scored times (2.0 and 3.0 in the model's units); at
  those times the processor does not run longer, it applies the same three computed operations. The
  other 30 numbers were within the limit.
* Each stage has its own verdict, and there is no overall grade. The PASS of Stage 2 does not
  soften or outweigh the FAIL of Stage 1. A PASS means "within these limits", not "a good device":
  in the simulations made beforehand, a device with twice the two-qubit errors still passed Stage 2
  about 96 times in 100 (pre-registration, Section 8).
* How much SU(3) is in the circuits: the SU(3) is in the numbers that set the operations. The
  energies and couplings of the model's four states come from SU(3); the processor itself runs
  small two-qubit programs and cannot tell SU(3) from another model with four states. Stage 1's
  result file reports, without a verdict, a comparison with a simpler family (Z3 models whose two
  couplings are fitted to the measured numbers). At coupling 1.0 the best of them lay at most 0.050
  from the measured numbers, and SU(3) 0.046; at coupling 1.5 the best lay at most 0.042, and SU(3)
  0.057. So these data do not single out SU(3).
* One run cannot rule out bad luck, but a FAIL makes "noisier than IBM's figures say" somewhat more
  likely (pre-registration, Section 8). A simulation made before the run, of a device with exactly
  the error rates of IBM's calibration dated 14:44 UTC on 16 December, missed Stage 1's limit about
  8 times in 100 on these two lines; a real device has errors that simulation leaves out. The FAIL
  stands as the pre-registered result.
* The result says how one processor handled these circuits on one day. It says nothing about a
  Yang–Mills mass gap, about confinement, or about SU(3) gauge theory beyond this toy; no run of
  this size bears on those.
* The design, the code, the checks and this text were produced by AI agents under Joey Messina's
  direction. No person has reviewed the code, and no physicist has reviewed any of it. Joey adopted
  the rules. Every command that used his IBM account (the looks at the processor, the three jobs
  and the fetches of their results) was run by Joey himself; the push to GitHub was run by the main
  session, an AI agent.

## The record

**Round 1** (its own pre-registration, adopted 12 December 2026; processor `ibm_marrakesh`; two
lines). Stage 0: FAIL (as pre-registered), job `dcemp4torb1c738u539g`, 12 December 2026. On its
line B, physical qubit 6 was put in state 1 and read as 0 in 30.5% of runs, against the limit of
5%. Stages 1 and 2 were not sent. Its files are in `round1_record/`.

**Round 2** (a new attempt after round 1's FAIL, under its own pre-registration, adopted on 16
December 2026 in commit `d53a6e6`; processor `ibm_kingston`; six candidate lines). Every verdict
carries the label "as pre-registered": the runner recorded no deviation.

| stage | job | ran (UTC) | verdict | largest miss | tolerance | processor time |
|---|---|---|---|---|---|---|
| 0 | `dchctc63bgfs73dm042g` | 16 Dec, 23:39:31 to 23:40:27 | PASS | (a check of lines) | (see below) | 31 s |
| 1 | `dchi7aks3rfc73b85evg` | 16 Dec, 23:50:07 to 23:53:36 | FAIL | D1 = 0.0567 | 0.050 | 127 s |
| 2 | `dchib7e3bgfs73dm646g` | 16 Dec, 23:58:22 to 23:59:41 | PASS | D2 = 0.0229 | 0.040 | 56 s |

* **Stage 0.** Five of six candidates passed the check. Candidate F (qubits 69, 70, 71) did not:
  the final readout error of its qubit 71 was 0.0560 for state 1 read as 0 (and 0.0170 for state
  0 read as 1); both must be below 0.050. Selected: A (qubits 48, 49, 50) and B (qubits 106, 105,
  117), the first two in the pinned order that passed. Fixed by Stage 0 for the later stages:
  Stage 1 in its looked form, Stage 2 with its looked arms kept, gate randomisation on. The job
  was created at 17:47:28 UTC and waited in the queue until 23:39:31 UTC.
* **Stage 1.** The two scored numbers outside the tolerance, both at coupling g² = 1.5 in the
  looked arm: `s1_g150_L_t02000:second_reading` (predicted 0.9324; line A 0.8782, line B 0.8733,
  average 0.8757; 0.0567 below) and `s1_g150_L_t03000:second_reading` (predicted 0.9191; line A
  0.8477, line B 0.8865, average 0.8671; 0.0520 below). Of the 32 scored numbers, 23 came out
  below their prediction and 9 above.
* **Stage 2.** The scored number furthest from its prediction: `s2_g150_T_t11800:p2_given_p1`
  (predicted 0.9937; line A 0.9591, line B 0.9825, average 0.9708; 0.0229 below).
* **How the pair of verdicts is read** (pre-registration, Section 6): Stage 1 failed; the Stage 2
  PASS means only that Stage 2's 16 scored numbers were within 0.040 on a device that missed
  Stage 1's tolerance on the same lines. It does not soften or outweigh the Stage 1 FAIL, and it
  says nothing about Stage 1's arms.
* **The last look at the job list** (`look-again`, run by Joey before the results were
  committed): every job on `ibm_kingston` since 2026-12-13T00:00:00Z in the account's job list is
  recorded by a folder under `hardware_run/`. The runner keeps this answer in its session file,
  which is not published; the words are those the command printed on Joey's screen.
* **Order of events** (UTC): adoption commit `d53a6e6`, 16 December, 17:39:56; pushed to this
  repository by the main session (an AI agent) on Joey's answer, 17:44:37 to 17:44:41; Stage 0
  job created, 17:47:28; results committed as
  `364bd03`, 17 December, 00:03:44. No record with a DOI was made before the data: Joey decided
  on 16 December that a Zenodo record follows after the data.
* **Processor time used by round 2:** 214 s (31 + 127 + 56).

**Where the numbers are.** `hardware_run/stage0/result.txt`, `hardware_run/stage1/result.txt` and
`hardware_run/stage2/result.txt` hold every scored number, every reported number and the
counts they come from; `hardware_run/stage0/validation.json` holds the check of the six lines.
The rules are in `preregistration/PREREGISTRATION_su3_round2.md`; the predicted pass rates made
before the run are in its Section 11.
