# SU(3) one-plaquette device test, round 1: build specification

**Round 2 (12 December 2026).** Round 2 of the same device test is specified in section 19, which
governs for round 2 wherever it and sections 1 to 18 differ. Sections 1 to 18 are kept as they
were written for round 1, with dated pointers to section 19 where round 2 changes them.

Written by the main session on 2026-12-02 for the builders. It fixes what is built. The design and
its reasons are in `math/yang-mills/qpu-2026-12-01/SU3_QPU_DESIGN.md` (read sections 4, 5 and 10
and Appendix C before building anything). Where this file and the design note differ, this file
wins and the difference is a bug to report.

**Scope.** Classical work only. Nothing in this folder may contact IBM or any network service
unless Joey himself runs a submission command at a terminal and types "yes". Builders never run
such a command, never create or read an account file, and never open
`math/quantum/su2hq_round1/hardware_run/` (it holds account data) or `~/.qiskit`. The SU(2) folder
`math/quantum/su2hq_round1/` is read-only: copy patterns from `code/` and `checks/`, change nothing
there. Its Python is used read-only:

    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B

Pinned software (refuse others in the runner): qiskit 2.6.1, qiskit-aer 0.18.2,
qiskit-ibm-runtime 0.51.0, numpy 2.5.4, scipy 1.18.1.

**Honest framing, binding on every file.** Every arm is a device test: its outcome on a perfect
device is fixed by the circuit and computed beforehand. Nothing here bears on a Yang–Mills mass
gap, on the library's hypotheses, or on confinement. Never write otherwise in code comments,
messages or file names. No GeV. Say "flux line", not "flux tube".

---

## 1. Models

Lattice spacing 1; `g2` is the Hamiltonian coupling g² (large = strong coupling).

**Stage 1 (one plaquette, no charges, flux-reversal-even sector, loops 1, 3, 6, 8).** Code order
(index = 2·b(q1) + b(q0)): 0 = `1` (00), 1 = `8` (01), 2 = `3s` (10), 3 = `6s` (11).

    H1(g2) = g2 · diag(0, 6, 8/3, 20/3)  −  (1/(2 g2)) · W1
    W1[0,2] = W1[2,0] = √2;  W1[2,2] = 1;  W1[2,3] = W1[3,2] = 1;  W1[1,2] = W1[2,1] = √2;
    W1[1,3] = W1[3,1] = √2;  all other entries 0

(This is the design note's matrix reordered from (1, 3s, 6s, 8) to (1, 8, 3s, 6s).)
Reading `A = diag(+1, +1, −1, −1)` = Z on q1 (the triality bit).
Z3 twin of Stage 1: same diagonal, and W only on the pair (1, 3s): W[0,2] = W[2,0] = √2,
W[2,2] = 1, everything else 0.

**Stage 2 (one plaquette, fixed 3 at corner A and 3bar at the opposite corner, links in
{1, 3, 3bar}).** Code order: 0 = `P1` (00), 1 = `P2` (01), 2 = unused (10), 3 = `J` (11); q1 is the
"both paths" flag, q0 the path bit.

        on (P1, P2, J):  H2(g2) = (g2/2) · diag(8/3, 8/3, 16/3)  −  (1/(2 g2)) · [[0, 1/3, 1/√3], [1/3, 0, 1/√3], [1/√3, 1/√3, 0]]
    on the unused code word: decoupled, with the same diagonal energy as J, (g2/2) · 16/3

(Amendment 1, 2026-12-02. The energy of a decoupled code word changes nothing in the used states.
It is set equal to J's so that the diagonal part of H2 depends on q1 only and costs no two-qubit
gate in a step, and so that the lowest state of the full 4 × 4 matrix is the physical one. PREP
always means the lowest state within the used code words.)

Z3 twin of Stage 2: the three off-diagonal numbers all 1.
Path coherence `X = |P1⟩⟨P2| + |P2⟩⟨P1|`; read as P(q1 = 0, q0 = +) − P(q1 = 0, q0 = −) after a
Hadamard on q0.

**Couplings.** Stage 1: g2 = 1.0 and 1.5. Stage 2: g2 = 2.0 and 1.5.

**Step-by-step evolution (the only place where the split matters).** Second order, one pair of
states at a time. With D the diagonal part of H and M_k the Hermitian matrices that each hold one
nonzero off-diagonal pair (a, b), a < b, ordered lexicographically in code order (unused code
words skipped), one step of length dt is, in order of application:

    D(dt/2), M_1(dt/2), …, M_{m−1}(dt/2), M_m(dt), M_{m−1}(dt/2), …, M_1(dt/2), D(dt/2)

where X(s) means exp(−i·X·s). dt = 0.2 for Stage 1, dt = 0.5 for Stage 2. (Reference
implementation: `enc.trotter_step` in `yang-mills/qpu-2026-12-01/work/model-one-plaquette/enc.py`
and the checker's `work/final-numbers2/trotter_edges.py`.)

---

## 2. Registers and placement

- Logical qubits: q0, q1 for the model; q2 = spare (used only in Stage 0 and in the "recorded"
  variants of Stage 1).
- Classical registers: `mid` (Stage 1: 1 bit, the mid-run read of q1; Stage 2: 2 bits, mid[0] = q0,
  mid[1] = q1), `fin` (2 bits, fin[0] = q0, fin[1] = q1), `rec` (1 bit, the spare, recorded
  variants only).
- Physical placement: a line of three coupled physical qubits x – y – z; q1 → y (middle), q0 → z,
  spare q2 → x.
- Two layouts (two disjoint lines) per stage, chosen by the ranking rule of section 6; every
  logical circuit runs on both, with half of its shots on each. (Round 2, section 19, R3 to R5 and R8: Stage 0
  runs on six candidate lines, 1,000 shots on each; Stages 1 and 2 run on the two selected ones.)

---

## 3. Circuits

Identifiers: `s{stage}_g{100·g2:03d}_{arm}_{param}`; times as `t{1000·t:05d}`, step counts as
`n{steps:02d}`; twins get the arm prefix `Z3`. Example: `s1_g100_L_t01250`, `s1_g150_Lstep_n04`.
(Amendment 2: arms without a parameter have no param part, e.g. `s1_g100_U`; calibration and
Stage 0 circuits are `s{stage}_{name}`; the two readings of Stage 2's step arms are the arms
`Nstepz`, `Nstepx`, `refNz`, `refNx`; the recorded lists also hold `s1_cal_rec0`, `s1_cal_rec1`,
the readout calibration of the spare. Counts as built: Stage 0: 16 circuits; Stage 1: 101 in the
looked form, 103 in the recorded form; Stage 2: 44.)

Building blocks: `PREP(H)` = exact preparation of the ground state of H from |00⟩ (one two-qubit
gate after transpilation); `WAIT(H, t)` = exp(−i H t) as one compiled two-qubit operation;
`STEPS(H, n)` = n step-by-step steps, with a barrier after each step and after PREP so that no
compiler level can merge them; `LOOK` = measurement into `mid`; `READ` = measurement of q0, q1 into
`fin`.

### Stage 1, for each g2 in {1.0, 1.5}; reading times T5 = (0.5, 1.0, 1.25, 2.0, 3.0), extra time 7.0

| arm | circuit | scored? |
|---|---|---|
| `L` at T5 and at 7.0 | PREP, LOOK(q1), WAIT(t), READ | T5: yes (second reading ⟨A⟩ from fin; correlation E[a·a′] from mid and fin). 7.0: reported |
| `Ustep` n = 2, 4, 8, 12 | PREP, STEPS(n), READ | n = 2, 4: yes (⟨A⟩). 8, 12: reported |
| `Lstep` n = 2, 4, 8, 12 | PREP, LOOK(q1), STEPS(n), READ | n = 2, 4: yes (second reading, correlation). 8, 12: reported |
| `refU` n = 2, 4, 8, 12 | PREP, STEPS(n/2), inverse STEPS(n/2), READ | reference for Ustep (ideal: the vacuum) |
| `refL` n = 2, 4, 8, 12 | PREP, LOOK(q1), STEPS(n/2), inverse STEPS(n/2), READ | reference for Lstep (ideal: second reading equals first) |
| `U` | PREP, READ | reported (state preparation) |
| `Kp`, `Km` at T5 | PREP, S (resp. S†) on q1, WAIT(t), READ | reported; S(t) = (Km − Kp)/2 |
| `Q` at T5 | WAIT(t) from |00⟩, READ | reported |
| `F` at T5 | PREP, Z on q1, WAIT(t), READ | reported (its average with `U` must equal L's second reading) |
| `I` at t = 1.0, 2.0 | PREP, delay of one measurement length on q0 and q1, WAIT(t), READ | reported |

Twin, g2 = 1.0 only: `Z3L` at T5 and 7.0, `Z3U` (the L and U circuits built from the Z3 twin).
Calibration (once per stage job and layout): `cal_fin0` (|00⟩, READ), `cal_fin1` (X on both,
READ), `cal_mid0` (|0⟩ on q1, LOOK, READ), `cal_mid1` (X on q1, LOOK, READ).
Recorded variants (built and predicted, used only if Stage 0 says so): `Lrec`, `Lsteprec`,
`refLrec`: the LOOK replaced by CNOT(q1 → spare) and a final read of the spare into `rec`.

### Stage 2, for each g2 in {2.0, 1.5}; times (5, 10, 15, 20) at g2 = 2.0 and (3.5, 7, 10.5, 14) at 1.5

(The times at g2 = 1.5 were replaced by amendment 5 in section 10: they are (6.7, 10.3, 11.8, 18.1).
The heading above is kept as first written.)

| arm | circuit | scored? |
|---|---|---|
| `M` | PREP, LOOK(q0, q1), H on q0, READ | yes: X over all runs (ideal 0) |
| `T` at the four times | PREP, LOOK(q0, q1), WAIT(t), READ | yes: P(fin = P2) among runs with mid = P1 |
| `Nstep` n = 4, 8, in two readings | PREP, STEPS(n), READ; and PREP, STEPS(n), H on q0, READ | n = 4: yes (P(P1), P(P2), X). 8: reported |
| `refN` n = 4, 8, in two readings | PREP, STEPS(n/2), inverse STEPS(n/2), then as Nstep | references |
| `Gz`, `Gx` | PREP, READ; PREP, H on q0, READ | reported (state preparation) |
| `F` | PREP, Z on q0, H on q0, READ | reported (its average with `Gx` gives X = 0) |
| `I` | PREP, delay of one measurement length, H on q0, READ | reported |

Twin, g2 = 2.0 only: `Z3Gz`, `Z3Gx`, `Z3T` at the four times.
Calibration: `cal_fin0`, `cal_fin1`, `cal_mid0`, `cal_mid1` (two-bit mid register).

### Stage 0 (witness; three qubits x, y, z)

`all_zeros`; `walk_k` (X on qubit k, k = 0, 1, 2); `cal_fin0`, `cal_fin1`; for each of q0, q1:
`mcm_prep0_k`, `mcm_prep1_k` (prepare 0 or 1, LOOK, READ: repeat agreement and mid-register
readout); `mcm_flip_k` (X, LOOK, X, READ: does the mid bit land in `mid`?); `spect_k` (neighbour in
|+⟩, LOOK on k, H on the neighbour, READ: what one look costs a waiting neighbour); two
known-answer circuits with one two-qubit gate and one look (`known_a`, `known_b`), whose ideal
outcomes are deterministic, to check the randomised-gate option together with a look.

---

## 4. Predictions

For every logical circuit as built, the exact joint probability of every (mid, fin, rec) outcome,
by exact simulation of the circuit itself (unitary blocks and projective measurement, no sampling),
and from it every scored and reported number. Stored as JSON with the circuit's id and hash. For
compiled waits these equal the continuous-time values of the design note to rounding; for step
arms they are the values of the step circuits (for example Ustep at g2 = 1.0: 0.8203 after 2 steps
and 0.8186 after 4, not 0.8205). Every prediction must be reproduced by a second, separately
written script from the formulas of section 1 alone.

---

## 5. Analysis and rules

- **Readout correction.** Tensored inversion, one 2 × 2 matrix per classical bit, from the job's own
  calibration circuits (final and mid-run reads separately, per layout). No clipping.
- **Unused code word (Stage 2).** Runs whose final read is `10` in a plain reading are discarded
  and their rate reported; in an X reading only runs with q1 = 0 enter X. (Made precise by
  amendment 11.10: X = [N(fin = 00) − N(fin = 01)] / N(all runs); runs with q1 = 1 count in the
  denominator only.)
- **Step arms.** Per-observable correction from the same-depth reference:
  value = measured × (reference predicted / reference measured). A reference measured below 0.02 in
  absolute value gives no value, and a scored number without a value fails the stage.
- **Layouts.** The two layouts are analysed separately and then averaged with equal weight; the
  per-layout values are reported. A number missing on either layout has no value. (Round 2,
  section 19: in Stages 1 and 2 the two layouts are the two selected candidates; Stage 0 holds six
  candidates and is judged line by line, R6 to R8.)
- **Stage 1 rule.** Scored numbers: L (second reading, correlation) at T5, both couplings (20
  numbers); Ustep ⟨A⟩ at n = 2, 4 (4); Lstep (second reading, correlation) at n = 2, 4 (8).
  D1 = largest |measured − predicted|. PASS iff every scored number has a value and D1 ≤ τ1.
- **Stage 2 rule.** Scored numbers: M: X (2); T: four times, both couplings (8); Nstep at n = 4:
  P(P1), P(P2), X, both couplings (6). D2 likewise; PASS iff D2 ≤ τ2.
- **Stage 0 rule.** PASS iff, on each of the two layouts, every deterministic circuit other than
  the two known-answer circuits decodes to the right outcome as its most frequent one (mid bits
  included, raw counts), and every final readout error (q0, q1 and the spare; both kinds of
  error) is below 0.05. (Amendment 3: the known-answer circuits are judged separately, below.
  Repeat agreement is the raw fraction of runs in which the mid-run read and the final read of the
  same qubit agree, averaged over the two preparations, and the consequence fires if it is below
  the threshold on either layout. The threshold 0.95 stands unless the Stage 0 study of section 7
  shows it would fire on a healthy device, in which case that study proposes another with its
  evidence.) Then, fixed in
  advance: if the repeat agreement of a look is below 0.95 on q1, Stage 1 uses the recorded
  variants; if it is below 0.95 on q0 or q1, Stage 2's looked arms (M, T) are dropped and Stage 2
  is reported without a verdict. If a known-answer circuit with randomised gates fails while the
  others pass, Stages 1 and 2 run with gate randomisation switched off. (Round 2, section 19, R6
  to R9: this rule is applied to each of six candidate lines alone, a tie is not a most frequent
  outcome, Stage 0 passes when at least two candidates pass, the first two passing candidates are
  used, and the consequences are computed on those two only.)
- **Error bars** (reported, never part of a rule): bootstrap over shots within each layout, plus
  the spread between the two layouts.
- **Comparison with Z3** (reported with a verdict only if the pass-rate study shows it has power):
  the twin arms against their own predictions, and the scored numbers against the best-fitting Z3
  theory of the same form.
- τ1, τ2 and the shots per circuit come from the pass-rate study (section 7). Until then the
  working figures are 4,000 shots per logical circuit (2,000 per layout; Stage 0: 2,000 and 1,000)
  and τ = 0.05.

---

## 6. Device options and line choice

- One job per stage. Sampler options: gate randomisation (Pauli twirling of gates) on, measurement
  randomisation off, dynamical decoupling XY4 on, no "if" on any outcome anywhere.
- Primary sampler: the one the SU(2) round used (`SamplerV2`, deprecated since 0.50 but working in
  0.51.0); the client-side sampler is the pre-registered fallback if the service refuses the first.
- Line choice with no processor time: enumerate every path x – y – z of the coupling map; rank by
  mean two-qubit error of the two couplers plus 0.5 × mean readout error of the three qubits; put
  last any path with a qubit at readout error ≥ 0.05 or a coupler at error ≥ 0.02; take the best
  path and the best path disjoint from it. A path chosen by hand is a deviation. (Round 2,
  section 19, R3: the same ranking carried on greedily to six candidate lines, no qubit shared
  between any two; a pool or an order given by hand is a deviation.) (Amendment 4: z is
  the end whose coupler to y has the lower two-qubit error, then the lower readout error, then the
  lower index; a coupler listed in two directions counts with the larger error; a missing number
  counts as infinite.)
- The idle control's delay is one measurement length of the named backend (the longest on the
  model qubits of the two lines, rounded up to whole time steps; round 2, R4: over the model
  qubits of all six candidates). The hashes that a
  pre-registration pins are those of the exported circuits for the named backend.
- Every circuit is transpiled at optimisation level 1 with a fixed seed; barriers keep PREP, LOOK,
  WAIT and each step apart; the two-qubit gate count of every circuit is asserted against the
  pinned value.

---

## 7. Rehearsal and pass rates

- Rehearsal: every circuit of every stage simulated with the noise model of a stored device
  snapshot (FakeMarrakesh, FakeKingston, FakeAachen at least), circuits scheduled so that waiting
  noise acts during a look, through the same analysis code as real data.
- Pass rates: with only two or three qubits the noisy outcome probabilities of every circuit are
  computed exactly (density matrix), and shot noise is then sampled many times. Device models:
  faithful; all error rates × 1.5; every rotation angle 10% short; mid-run read twice as bad; the
  Z3 twin run in place of SU(3); Z3 theories of the same form with their two couplings scanned
  (Stage 1 and Stage 2 at g2 = 1.5 taken together).
- Output: pass probability of each rule for each device model as a function of shots and τ; the
  smallest τ at which a faithful device passes ≥ 95% on every snapshot; the power against each
  unfaithful model; and, if the default reading times give poor power against Z3, better times,
  with the evidence.

---

## 8. The runner

Patterns copied from `su2hq_round1/code/run_on_ibm.py` (never edited there): offline commands
(`list`, `predict`, `lines`, `export-isa`, `check-prereg`, `rehearse --fake <snapshot>`,
`analyze-*`), and guarded commands that only Joey runs (`save-account`, `submit-stage0`,
`validate`, `submit-stage1`, `submit-stage2`, `fetch`). Guards, all tested offline with a stub
service and blocked sockets: the pre-registration file adopted and committed byte for byte, every
code file committed, the pinned software, the instance pinned and matching, the plan Open (never a
paid plan), a "yes" typed at a terminal (piped input refused), a pending marker written before
sending, one job per stage per folder, Stage 1 locked until Stage 0 is validated, Stage 2 locked
until Stage 1 is analysed (and passed, if the pre-registration says so; 11 December 2026, section 18:
now by a final Stage 1 analysis that reads PASS or FAIL, never by one that reads NO VERDICT). The
account identifier is never printed or written outside the session file; console output masks it.

---

## 9. Files and ownership (to avoid two builders editing one file)

    code/su3models.py     models, step-by-step operators, exact reference numbers      (core builder)
    code/su3circuits.py   circuit builders and the circuit list                        (core builder)
        code/su3predict.py    exact predictions from the circuits as built                 (core builder)
    code/su3quantities.py scored and reported numbers from a distribution; no qiskit   (core builder)
    code/su3z3.py         Z3 theories of the same form: predictions and best fit       (pass-rate builder)
    code/su3manifest.py   parameter block, ids, hashes                                 (core builder)
    code/su3isa.py        transpilation, line ranking, gate-count assertions, export   (transpile builder)
    code/su3analysis.py   counts to verdicts                                           (analysis builder)
    code/su3rehearse.py   noisy simulation through the analysis path                   (rehearsal builder)
    code/su3passrates.py  pass-rate study                                              (pass-rate builder)
    code/run_su3.py       the runner                                                   (runner builder)
    checks/               separately written cross-checks                              (checkers)
    tests/                plain-Python tests, one runner `tests/run_all.py`            (each builder adds its own file)
    predictions/, isa/, rehearsal/   generated data (JSON, QPY or OpenQASM 3, logs)

Markdown documents (README, run instructions, decisions, the pre-registration draft) are written
by the main session from what the builders return. Builders write code, data and tests only.

---

## 10. Amendments after the rehearsal, Z3 and pass-rate studies (2026-12-02)

**Amendment 5: Stage 2 reading times at g2 = 1.5.** They become (6.7, 10.3, 11.8, 18.1), in place of
(3.5, 7, 10.5, 14). Equally spaced times let a faster swing look the same at every reading; with
the new times no Z3 theory of the same form with 0 < e ≤ 40, |x| ≤ 15 was found closer than 0.098 to
the SU(3) scored numbers at g2 = 1.5 (0.035 with the old times), and the twin at the same couplings
still differs by 0.45. The times at g2 = 2.0 stay (5, 10, 15, 20).

**Amendment 6: tolerances, shots, order.** From the pass-rate study: 4,000 shots per logical circuit
in Stages 1 and 2 (2,000 per layout), 2,000 in Stage 0 (1,000 per layout); τ1 = 0.050 (looked and
recorded form alike); τ2 = the smallest value on the 0.005 grid at which the faithful device passes
at least 95% on every snapshot after amendment 5 (0.040 before it). Stage 2 is sent only if Stage 1
passed: `stage_locks.stage2_requires_stage1_pass = true`. These are the draft's values; they
become binding only when the pre-registration is adopted. (11 December 2026: the Stage 2 lock is
changed by section 18; Stage 2 is now sent after a Stage 1 FAIL as well.)

**Amendment 7: the comparison with Z3.** Two statements, kept apart. (a) Against the twin (the Z3
theory at the same couplings): the twin arms and the scored numbers are compared, with a verdict,
since a device running the twin fails both rules with probability 1 in simulation. (b) Against
Z3 theories of the same form with their two couplings free: reported without a verdict, on the
stated range 0 < e ≤ 40, |x| ≤ 15, through `su3z3.z3_comparison` (each stage alone, and Stages 1
and 2 at g2 = 1.5 together once both are analysed). The analysis never puts this fit inside the
bootstrap. (11 December 2026, section 18: the joint fit only after a Stage 1 PASS.)

**Amendment 8: what the rules cannot see, and the fallback sampler.** A mid-run read twice as bad
as the snapshot's is absorbed by the in-job calibration and does not fail Stage 1 or 2; the
design's requirement that such a device "must mostly fail" is withdrawn, and Stage 0's repeat
agreement and neighbour coherence are the reported numbers for it. The fallback (client-side)
sampler cannot build the idle controls with randomised gates as installed; under the fallback the
idle controls (arm I, reported only) are left out of the job, and this is a pre-registered
consequence, not a deviation. If the fallback cannot carry a stage even so, the stage is not sent.

**Amendment 9: names.** The device option is `optimization_level: 1` (it applies to every circuit).
When Stage 0 drops Stage 2's looked arms, the analysis lists them as dropped, not as missing.

**Amendment 10: what the cut-down throws away.** A reported check, `checks/thrown_away.py`: for the
lowest state of each cut-down model used, the size of the part of H·state that falls outside the
kept states, the bound it gives on the energy error, and the true error where a larger model is
stored. It is not part of any rule.

---

## 11. Amendments after the first independent review (2026-12-02)

Six reviewers, each on its own copy, attacked the package (their reports:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-review-1/`). These amendments are the fixes.
Nothing here changes a model, a circuit, a prediction, the shots or a tolerance.

**11.1 The locks use the analysis as pre-registered.** For Stage 0's validation and for Stage 1's
analysis the session keeps one record per job: verdict, label, the list of deviations, the time,
and the sha256 of every code and prediction file at that moment. A record made with no change of
the code, the predictions, the parameter file or the pre-registration since the job was sent is
final: it is never replaced. A record made after such a change never unlocks anything, and it is
replaced only by a later run that has no such change. Stage 1 is unlocked only by a final Stage 0
validation with verdict PASS; Stage 2 only by a final Stage 1 analysis with verdict PASS (since
section 18, 11 December 2026: PASS or FAIL). Every
deviation in the record that unlocked a stage is carried into that stage's own list of deviations
("the Stage 0 validation that unlocked this stage was NOT as pre-registered: ..."). The first
result files of a stage (`result.json`, `result.txt`) are never overwritten by a run that has such
a change: that run writes `result.changed-<UTC>.json` and `.txt` beside them.

**11.2 Which job counts.** At submission and at analysis the runner looks through every other
folder below `hardware_run/` for a session that records a device job of the same stage, or a
pending submission of it, started earlier (or at a time that cannot be read; a session file that
cannot be read counts). Jobs recorded as ended without results do not count. If there is one, the
confirmation screen says so before "yes", and the job is labelled with the deviation "not the
first attempt of Stage k: N earlier under hardware_run/ (folder names)". The session contents of
other folders are never printed. Not detectable: a folder deleted or moved away, a job sent by
another tool.

**11.3 A job that ended without results.** When `fetch` finds that the service ended a job
without results (ERROR, FAILED or CANCELLED), it moves the job's record to the list
`ended_stage<k>` of the session and frees the stage in the same folder: the stage may be sent
again there, on the same lines and the same pinned files. After a primary-sampler job that ended
in ERROR or FAILED, the fallback sampler is allowed as after a refusal. Ended jobs are listed with
every later result of that stage; they are not deviations.

**11.4 Refusals and markers.** Only an answer 400 or 422 to the submission request itself, or an
error raised by the library before anything is sent (input validation or client-side
preparation), counts as "the job was refused" and opens the fallback. For every other failure at
submission the runner asks the account's job list at once (jobs on this backend created since one
minute before the marker): if the list can be read and shows no job, the marker is removed,
nothing is recorded as a refusal, and the same sampler may be tried again ("not sent"); otherwise
the marker stays. A refusal, too, removes the marker only after that same look at the job list
found no job. A fallback that was itself refused is not tried again in that folder.
`resolve-pending --stage K --none` removes a marker after the user has looked at the account's job
list and typed "yes" at a terminal; it is recorded and listed with the result.

**11.5 Plan, time left, environment.** The plan check runs at `lines --backend` as well as at
every submission, so that a plan the runner cannot accept shows before adoption. The time the
service says is left is shown by `lines --backend` and on every confirmation screen; a submission
is refused when that number can be read and is below 1.5 times the stage's estimate, and goes
ahead with a printed note when it cannot be read. Stage 0's recorded usage is shown beside its
estimate on the Stage 1 and Stage 2 confirmation screens. The runner refuses to contact the
service when an environment variable that redirects the service, its catalogue, its sign-in or
its network path is set (IAM_URL, IBM_CREDENTIALS_FILE, VCAP_SERVICES, anything beginning
GLOBAL_SEARCH_ or GLOBAL_CATALOG_, HTTP_PROXY, HTTPS_PROXY, ALL_PROXY in either case,
REQUESTS_CA_BUNDLE, CURL_CA_BUNDLE, SSL_CERT_FILE, SSL_CERT_DIR, QE_CUSTOM_CLIENT_APP_HEADER, and
the QISKIT_IBM_ and QISKIT_FUNCTIONS_ families) or when a file `ibm-credentials.env` lies in the
working folder or the home folder. Guarded commands refuse to run unless Python was started with
-I and -B, and refuse when a `__pycache__` folder lies under `code/`. A session file tracked by
git is refused. The pre-registration, the parameter file and their parent folders may not be
symbolic links.

**11.6 Pre-flight.** Before the confirmation screen the runner runs every check the library would
run on the job before sending it (registers, the device-gates check, faulty qubits, turning the
job into the bytes that are sent). A failure there refuses with nothing sent and no marker.
After "yes", a failure of the runner's own bookkeeping once the job has been sent prints the job
id and what to type next.

**11.7 Raw results and usage.** `fetch` writes the raw result as the service returned it
(`stage<k>/raw_result.json`, its sha256 in the session) before any check of it. `usage --stage K`
reads the usage and the metrics of a fetched job again and records them.

**11.8 The day's calibration.** `lines --backend` stores in `lines.json`, for the six chosen
qubits and their couplers, the calibration numbers it ranked with and the ones a noise model
needs (both kinds of readout error, gate errors and lengths, T1, T2, the measurement length), and
prints for each model qubit the repeat agreement those numbers predict, marked when below 0.97.
The offline command `predict-passrate` computes from that file, with the rehearsal's error model,
how often a device with exactly those errors passes Stage 1 and Stage 2. Reported; no rule uses
it. It is there so that the tolerance can be judged against the real lines before adoption.

**11.9 The comparison with Z3, as analysed.** The analysis multiplies every step-arm number by
(SU(3) reference predicted / reference measured). A device running a Z3 theory would have that
theory's own value as its measured reference. So every Z3 number of a step arm is compared as the
analysis would report it: raw × (SU(3) reference predicted / the Z3 theory's own reference
value), with no value when that Z3 reference is below 0.02 in size. `su3z3.best_fit`, the study
and `z3_comparison` use these numbers; the comparison also lists the unlooked X of arm Gx, whose
sign the correction would otherwise hide. The margin quoted in amendment 5 (0.098), and the 0.073
the first build gave for twice the range, were for raw numbers; the figures as analysed replace them wherever
they are quoted (a reviewer's search: 0.077 on the stated range, at e = 0.488, x = −0.163; 0.065
on twice the range; the package's own rerun is the binding figure, and it gave the same: 0.07688
at e = 0.48813, x = −0.16256, and 0.06508 at e = 78.648, x = 27.592; one stage alone, as analysed:
0.0015 and 0.0023 at g2 = 1.5, 0.032 at g2 = 1.0, 0.0004 at g2 = 2.0; the raw-number studies are
kept beside them as `rehearsal/z3/*_raw.json`). The statement is a search
result on a range. On wider ranges closer theories exist (0.060 for e ≤ 200, |x| ≤ 75, raw
numbers), and a reviewer's limit argument puts the family within both tolerances when the
couplings are unbounded. A Z3 theory with one more number, its own plaquette coupling for the
charged plaquette, matches both stages within 0.011. The comparison therefore rests on one tie
(the same plaquette coupling with and without the charges), holds on the stated range only, and
never has a verdict. In the pass-rate study's "jointly fitted" Z3 devices one theory serves both
stages at g2 = 1.5 only; at g2 = 1.0 and 2.0 each stage has its own best fit.

**11.10 Analysis details made explicit.** In an X reading of Stage 2,
X = [N(fin = 00) − N(fin = 01)] / N(all runs). A readout matrix with 1 − e0 − e1 ≤ 0.02 is not
inverted: the circuits that use that bit have no value. A Stage 1 or Stage 2 data set that does
not hold exactly two layouts gets no verdict.

**11.11 The evidence is pinned and re-derived.** The parameter file records the sha256 of the
stored study files that the pre-registration quotes (`rehearsal/passrates/study.json` and
`tables.txt`, the `rehearsal/z3/` study files, the `rehearsal/summary_*` files,
`rehearsal/stage0_agreement_lines.json`, `checks/thrown_away_output.json` and `.txt`,
`checks/predictions_independent_output.json`), so that the gate fails if one of them changes.
`verify.sh` re-derives the faithful pass rates, the rehearsal summaries and the thrown-away
output and compares them with the stored files. The reference files that `tests/test_models.py`
reads are copied into the package, so that the package verifies from any location. A second,
separately written simulator of the exported files (`checks/export_independent.py`, from the
reviewer's own parser and simulator) is part of `verify.sh` for the stored export and is run on
the real backend's export before adoption.

**11.12 The recorded form.** At τ1 = 0.050 the faithful device passes the recorded form of Stage 1
with probability 0.948 on FakeKingston (40,000 trials), just under the 95% target that the looked
form meets on all three snapshots. τ1 stays 0.050 for both forms; the figure is stated wherever
the 95% is.

**11.13 Left as they are, and said so.** A program that drives a pseudo-terminal can type "yes";
the rule that only the user runs guarded commands is what stands against that. Two terminals
typing "yes" within the same fraction of a second could both send. Variation between randomised
copies of a circuit is not in the pass-rate study; the number of copies is left at the service's
default (32 copies of 64 shots for 2,000 shots, which returns 2,048). The Stage 2 times at
g2 = 2.0 are equally spaced, so their readings cannot tell a frequency from one shifted by
2π/5; no comparison with Z3 uses g2 = 2.0 together with another stage.

---

## 12. Amendments after the second review (2026-12-02)

Seven reviewers attacked the fixed package and its documents (reports:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-review-2/`). They confirmed every number
in the documents against the stored data, and found one more way through a lock, several places
where the runner's labels could be wrong, gaps in the new checks, and wording faults in the
documents. These amendments are the fixes. Nothing here changes a model, a circuit, a prediction,
the shots or a tolerance.

**12.1 Code hashes cover everything under `code/`.** The code hashes list every file below
`code/`, of any kind and at any depth (a `__pycache__` folder there is already refused). Before
an analysis or a validation computes anything, every loaded module whose name begins `su3`, and
`run_su3` itself, must have been loaded from its own file `code/<name>.py`; otherwise the command
refuses. (A folder `code/su3analysis/` beside `code/su3analysis.py` used to be imported in its
place without changing any recorded hash.)

**12.2 One set of files for a folder.** Every job of a folder, of any stage, ended jobs included,
is sent under the same pre-registration file, parameter file, code and predictions (by sha256) as
the first job that folder records. A submission under other files is refused, with nothing sent.
An analysis of a job whose recorded files differ from those of the folder's first job is treated
as made after a change: it is never final and opens nothing.

**12.3 Paths.** What the runner records about files of the package (the parameter file, the
export folder, result files) is recorded relative to the package folder, and "the parameter file
changed since the submission" is decided on the package's present parameter file. A package that
was moved, or a drive mounted under another name, analyses exactly as before. No record holds an
absolute path.

**12.4 The analysis commands are guarded.** `analyze-stage0`, `analyze-stage1` and
`analyze-stage2` refuse, like `validate`, unless Python was started with -I and -B, no
`__pycache__` lies under `code/`, and the installed software is the pinned one.

**12.5 A failed submission of unknown kind keeps its marker.** Only a refusal of the request
itself (11.4) or an error raised before anything was sent lets the runner remove the marker by
itself, and only after the job list showed no job. After any other failure the marker stays: the
user looks at the account's job list and runs `resolve-pending` with `--id` or `--none`.
`--none` refuses until one minute has passed since the marker, and makes its own look, for jobs
created since ten minutes before the marker. At every `fetch`, the runner looks once more at the
time windows of every refused, not-sent and cleared entry of that stage; a job it finds there that
the folder does not record is stored as an orphan job, printed, and becomes a deviation of the
stage's result ("a job was created at <UTC> although the submission was recorded as not sent").

**12.6 `resolve-pending --id` asks the service.** The job must exist, lie on the folder's backend,
have been created no earlier than ten minutes before the marker, and be recorded in no other
folder under `hardware_run/`. The runner shows what it found and wants a typed "yes". Otherwise
it refuses and the marker stays.

**12.7 The lines are fixed by the export.** Once `isa/<backend>/` holds an export, `lines
--backend` no longer ranks: it records the export's lines for the folder ("chosen by the pinned
export"), takes the day's calibration, and says so. To rank afresh before adoption, the export
folder is moved away first. `check-prereg` compares the folder's lines with the pinned export's.

**12.8 The calibration at every submission, and late stages.** The calibration snapshot of the
six qubits is taken again at every submission, stored in the job record and listed with the
result. Stage 0 sent more than 14 days after the adoption date, and a later stage sent more than
7 days after the stage before it was fetched, carry the deviation "sent late".

**12.9 The pre-registration carries a parameter block, and the gate reads it.** `params` prints,
after the sha256 line (alone on the last line, without quotation marks), a block of plain
`name: value` lines between a first line `BEGIN PARAMETER BLOCK` and a last line `END PARAMETER
BLOCK`: the backend, the two lines, the tolerances, the shots per line of each stage, the
couplings, the reading times, the step lengths and counts, the Stage 0 thresholds, the floors of
the analysis, the bootstrap's replicates and seed, the sampler's options, and the limits of 12.8.
The same block is written to `preregistration/parameter_block.txt`. Section 11 of the
pre-registration holds the block word for word. The gate refuses unless the block in the text
equals the block the code writes for the present parameter file, and it refuses an adopted text
that still holds the draft's sentences "Backend: none yet" or "not yet computed". Where the prose
of the pre-registration and the block differ, the block governs.

**12.10 A changed study file is named.** When the gate finds that only the pinned study files
differ, it names them, and for an adopted pre-registration it says to restore them, not to write
the parameter file again.

**12.11 `--no-z3` is for rehearsals.** On a device folder it is refused: the result file of a
stage always holds the comparison of Section 7 of the pre-registration.

**12.12 Smaller points.** `SSLKEYLOGFILE` is refused with the other variables. A folder under
`hardware_run/` that cannot be read counts as a possible earlier attempt. A job counts as ended
only on the exact status words ERROR, FAILED, CANCELLED. A failure counts as raised "before
sending" only for the library's own classes, by class and module. The result of a run under an
adopted pre-registration prints its tolerance as "pre-registered value". The fallback's note
names only arms the stage holds. `lines` points to the next step of `README_RUN.md`. Amendment
7(a) is corrected: the twin has no verdict of its own; a PASS of a stage already excludes the
twin's numbers.

**12.13 `predict-passrate` refuses on an incomplete snapshot.** If the calibration snapshot lacks
any number the simulation reads for the exported circuits (error and length of every gate used
on the six qubits and their couplers, both readout errors, the measurement length, T1, T2), it
names them and gives no figure. It prints the pass rates for both readout models (the averaged
error, as in the stored study; the two kinds of error separately), labels its error column as
the simulation's own sampling error, says when a figure lies within twice that error of 95%, and
states that it draws 2,000 shots per line where the service returns 2,048.

**12.14 The second check of the export looks at more.** `checks/export_independent.py` also
requires: a delay only in the idle controls, of exactly the index's idle length, once on each
model qubit; the two-qubit gate count of every circuit against a table written in that file from
section 3 of this specification, not against the index; every classical bit measured exactly
once; no operation on the spare qubit outside Stage 0 and the recorded circuits; in Stage 0 the
looked qubit that the circuit's name says; the index's backend and stage; no file in the export
folder that the index does not list; and the barriers between the blocks.

**12.15 `verify.sh` checks more of the evidence.** New steps: the parameter file's evidence
hashes against the files present; the stored output of the independent predictions against a
fresh run; both export checks on every stored snapshot; and the 4,000-shot entries of every
device model that the pre-registration's table quotes, re-derived with their seeds.

**12.16 The thrown-away output** also gives the charge-conjugation-odd half of a loop (about 8
times too fast, levels again in the wrong order, its guaranteed interval also containing zero),
says "about 14 times too fast" and "the two levels in the wrong order" where it said "wrong
sign", calls the 2/9 a share of weight, and says what the guaranteed warning cost: the levels of
the next larger model, which by itself already gives the right answer.

**12.17 What the locks and labels are for.** They guard against mistakes, and against changes
made through the runner's commands or by editing the package's files. They are not proof against
a person who edits a session file by hand or sends jobs with another program; no local program
can be. The documents say so.

---

## 13. Amendments after the third attack (2026-12-02/03)

After the second fix round one more agent attacked the runner on a copy (report:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-2/attack3.txt`). Every attack of the
first two rounds was now refused. It found five new routes to a wrongly labelled result: the
launcher `su3.sh` was not pinned; lines chosen by hand lost their label when `lines` was run
again after the export; a job created by a submission whose marker was cleared in one folder was
not seen from another folder; a look at the job list that could not be read was never repeated;
and the gate could be shown a parameter block that a reader of the text would not see. These
amendments are the fixes. Nothing here changes a model, a circuit, a prediction, the shots or a
tolerance.

**13.1 The locks re-derive the verdict.** A lock no longer rests on a stored verdict alone. At
every submission of Stage 1 the runner computes Stage 0's verdict and its three consequences
again from the stored Stage 0 counts, and at every submission of Stage 2 also Stage 1's verdict
from the stored Stage 1 counts, with the rule alone (no bootstrap, no comparison with Z3). The
counts files are the ones whose sha256 the session recorded at fetch. The submission is refused
unless what is computed equals what is recorded and the verdict is PASS. (So an analysis made by
a changed program, whose record says PASS, opens nothing once the unchanged program is asked to
send.) (11 December 2026, section 18: for Stage 2, Stage 1's verdict must be PASS or FAIL; the
comparison with the record is unchanged.)

**13.2 The launcher is pinned, and what cannot be guarded is said.** The sha256 of `su3.sh` is in
the parameter file and among the files of a folder's first job (12.2), and the gate's check that
files are committed and unchanged covers it. A guarded command or an analysis refuses unless the
program Python was started on is this package's `code/run_su3.py`. That last check is a tripwire
against mistakes, not a defence: a program that imports the runner can change any check in it.
The documents say that the locks and labels hold for commands started through the committed
launcher, and not for a changed launcher or another program.

**13.3 How the lines were chosen is pinned with the export.** Each index file of an export
records whether its lines came from the ranking or were chosen by hand; the parameter block
carries the same ("lines chosen by: ranking" or "by hand (a deviation)"); `lines --backend` after
the export keeps that label; and the deviation "lines chosen by hand" is read from the pinned
export, not from the folder's session.

**13.4 One look at the whole job list.** (Its start and the command's form were changed by 14.1
and 14.5, and its end by 15.4.) At every device submission (before the confirmation
screen), at every `fetch`, and by the new guarded command `look-again --stage K`, the runner asks
the account's job list for every job on the backend created since the day before the adoption
date, and compares it with the job ids that the sessions under `hardware_run/` record, in every
folder. A job that no folder records is stored, printed, and becomes a deviation of every result
of that folder from then on ("the account shows a job on this backend that this package does not
record: <id>, created <UTC>"). A look that could not be read becomes the deviation "the account's
job list could not be read at <time>; an unrecorded job cannot be excluded", which stands until a
later look of the same folder has been read. The windows of 12.5 remain what decides whether a
marker may be cleared. Consequence for the user: between adoption and the end of the run, other
jobs sent to the same backend from the same account are listed as unrecorded.

**13.5 The gate reads the block the reader sees.** An HTML comment anywhere in the
pre-registration is refused. The two marker lines are counted after the text has been normalised
(compatibility forms folded, invisible format characters removed, runs of white space collapsed,
case ignored), exactly one pair is required, and the block must stand inside a fenced code block.
The gate does not read the prose; the pre-registration says so.

**13.6 Days are counted in UTC.** The adoption date is taken as a UTC date; Stage 0 is late when
the UTC date of sending is more than 14 days after it. Messages say "more than 14 days" and "more
than 7 days".

**13.7 More variables are refused**, because they act even under -I: LD_PRELOAD, LD_LIBRARY_PATH,
LD_AUDIT, OPENSSL_CONF, OPENSSL_MODULES, OPENSSL_ENGINES, GCONV_PATH. The environment check also
runs for the analysis commands.

**13.8 No absolute path in any record**, a rehearsal's included.

**13.9 `lines.json` is kept once the pre-registration is adopted.** `lines --backend` then writes
its ranking table and the day's calibration to `lines-<UTC>.json` and leaves `lines.json` as
committed.

**13.10 A folder counts as used** once it holds any record of a submission: a job, a marker, an
ended, refused or cleared entry, or the files of its first job. From then on its instance cannot
be pinned again.

**13.11 `resolve-pending --id`** also refuses a job created more than fifteen minutes after the
marker.

**13.12 The second check of the export** also requires: the two lines without a qubit in common
(round 2, section 19, BC7: all six candidates, no qubit shared between any two of them, pairwise);
the exact header of the file format; the pinned compiler seed in the index; for every circuit,
the same sequence of operations on each qubit in the two layouts, up to the renaming of the
qubits; and the idle control's delays directly after the preparation. The runner's `lines`, when
it takes the lines from an export, also requires them to be disjoint.

**13.13 `verify.sh`** also evaluates the quoted Z3 distances again at their stored couplings,
recomputes `rehearsal/stage0_agreement_lines.json` from the snapshots, and the parameter file
pins the per-snapshot rehearsal files that the summaries are collected from.

**13.14 Tests** for the fourteen changes to the new logic that the attacker found no test would
notice.

---

## 14. Amendments after the fourth pass (2026-12-03)

A fourth agent attacked the runner on a copy, this time only with what can happen to an honest
and careful user: mistakes, repeated commands, interruptions, a lagging service, a wrong clock
(report: `math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-3/attack4.txt`). Every earlier
attack was refused. It found one route to a wrong "as pre-registered" label (the job list read
before the wait at `fetch`, so that a lost job the list showed a few minutes late was missed for
Stage 0), two ways to lose that label for good without cause, and one way to a folder with no
command that leads on. These amendments are the fixes. Nothing here changes a model, a circuit,
a prediction, the shots or a tolerance.

**14.1 Labels follow the latest look.** The verdict of a final record never changes. Its label
and its list of deviations do, in one respect: the deviations that come from the account's job
list (a job the package does not record; a list that could not be read) are computed again from
the folder's present records whenever `validate`, `analyze-stage<K>` or `look-again` runs, for
every analysed stage of the folder. The records and the result files are then written again with
the present label (the numbers do not change), and the runner says what changed. A job the
package does not record counts against every stage of the folder. `look-again` needs no stage.

**14.2 `fetch` looks after the wait.** Both looks at the job list are made after the results have
come back. After the wait `fetch` reads the session again and refuses if the counts were stored
meanwhile by another command; the time of a stage's fetch is never overwritten.

**14.3 A last look before the report.** The last step of `README_RUN.md` runs `look-again`
before the results are committed, so that every label reflects the account's job list at the end
of the run.

**14.4 `resolve-pending` cannot dead-end.** `--id` no longer refuses a job only because it was
created outside the expected window after the marker: it shows the gap and asks for a second
typed "yes". Whenever `--none` refuses because the job list shows a job, `--id` accepts that job.

**14.5 The whole-list look begins at 00:00 UTC of the adoption date.** A job created before
that cannot be this package's, because the gate refuses every submission before adoption.
(Round 2, section 19, R15: the look begins at the fixed time 2026-12-13T00:00:00Z, a constant of
the runner, not at the adoption date.)

**14.6 Smaller points.** The gate's checks of the files run before the re-derivation of 13.1,
and the refusal of 13.1 says that a file changed by mistake is to be restored first.
`look-again` names a next command that works in the folder's state. After adoption `lines` no
longer points to `predict-passrate` "for this calibration"; `predict-passrate --lines FILE`
reads a dated calibration file. Every `--workdir` the runner prints is relative to the package
and quoted. `check-prereg` also lists refused environment variables. The job-list row of the
confirmation screen begins with WARNING when it names a job or could not be read. `su3.sh` no
longer reads `SU3_PY` (`verify.sh` keeps it). Each export index records the time at which its
lines were recorded. Tests for the three changes to the new logic that the attacker found no
test would notice.

---

## 15. Amendments after the fifth pass (2026-12-03)

A fifth agent attacked the runner on a copy, again only with what can happen to an honest and
careful user (report: `math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-4/attack5.txt`).
Every earlier attack was refused. It found one narrow route to a wrong "as pre-registered" label,
which needs two faults at once (this computer's clock wrong by hours, and a job that the service
creates although it answers the request as refused); two ways to wrong or disagreeing result
files (an interruption between the two files a relabelling writes; a backup copy of a run folder
kept inside `hardware_run/`); and smaller dead ends. These amendments are the fixes. Nothing here
changes a model, a circuit, a prediction, the shots or a tolerance. Amendment 14.5's reason ("a
job created before that cannot be this package's") holds only while this computer's clock is
right; 15.1 is what covers a wrong clock.

**15.1 A wrong clock is noticed and labelled.** Before every confirmation screen the runner asks
the system whether its clock is synchronised (on this laptop `timedatectl show -p NTPSynchronized
--value` must read `yes`). If it does not, or cannot be asked, the screen shows a WARNING row
that says so and what to do; the answer is recorded with the job. At every `fetch` the job's
creation time at the service is compared with the time this computer recorded for sending it. A
difference of more than five minutes is stored and becomes a deviation of every result of the
folder ("this computer's clock and the service's differed by N minutes when Stage k was sent; a
look at the job list may have missed a job"). It is a deviation of the kind that follows the
folder's records (14.1), so it also reaches stages analysed earlier.

**15.2 A relabelling cannot leave the files disagreeing.** Every file the runner writes is
written to a temporary file and moved into place. A relabelling writes `result.txt` before
`result.json`, and at every relabelling the verdict line and the deviation lines of `result.txt`
are compared with `result.json` and the text is written again when they differ, built from
`result.json`, also when the text was cut short.

**15.3 A copy of a folder is not an earlier attempt.** Another folder under `hardware_run/` whose
record of the stage holds the same job id as this folder's is listed as information ("a copy of
this folder") and does not count as an earlier attempt.

**15.4 The windows have ends.** The look of `resolve-pending --none` ends fifteen minutes after
the marker. The whole-list look ends fifteen minutes after the latest submission that any folder
under `hardware_run/` records; jobs created later are listed as information, not as deviations.
An unrecorded job that was seen before the folder recorded it through `resolve-pending --id`
stays a deviation. When `fetch` finds that a job recorded through `--id` is not this
submission's job (another number of results or other registers), it moves that record to the
list `wrongly_recorded_stage<k>`, puts the marker back, says so, and the stage carries the
deviation "a job id recorded by hand was not this submission's job".

**15.5 The launcher finds its Python relative to the package** (`../su2hq_round1/.venv/bin/python`
from the package folder), so a drive mounted under another name runs as before; its message no
longer says to mount the drive.

**15.6 Tests** for 15.1 to 15.5 and the four tests the attacker wrote for changes to the new
logic that no test would notice.

---

## 16. Corrections after the sixth pass (2026-12-03)

A sixth agent attacked the runner on a copy, in the same scope (report:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-5/attack6.txt`). Every earlier attack
was refused or labelled. It found no way to a wrong "as pre-registered" label that needs fewer
than two independent faults at once. It found two that need two faults and a slip of the user,
and four ways in which a clean run is wrongly labelled "NOT as pre-registered", two of them
after a single fault; these last came from the rules of section 15 themselves, which were too
crude. This section corrects those rules. It adds no new mechanism, and it is the last round of
changes: a seventh pass reports only, and what it finds is listed in `DECISIONS.md` as known
limits. (This did not hold: see section 17, which withdraws 16.5 and the second sentence of
16.4.) Nothing here changes a model, a circuit, a prediction, the shots or a tolerance.

**16.1 The clock comparison uses the whole time of sending.** A job is created at the service
somewhere between the marker and the moment the runner records that it was sent. A clock
difference is flagged only when the service's creation time lies outside that interval by more
than five minutes (for a job recorded by hand: earlier than ten minutes before the marker, or
later than fifteen minutes plus the recorded preparation time after it). Inside the interval, a
long wait for the answer is listed as information. The warning says the clock "may have been
wrong".

**16.2 A submission made without a synchronised clock is labelled.** The system's answer about
its clock is kept in every record a submission can become (job, ended, refused, cleared, wrongly
recorded). A stage any of whose submissions was made while the clock was not reported as
synchronised carries the deviation "a submission of Stage k was made while this computer did not
report its clock as synchronised". When an earlier fetch of the folder measured a clock
difference, the confirmation screens of later stages show a WARNING row saying so.

**16.3 A job recorded by hand that ended without results** frees the stage as any ended job
does, but it stays among the jobs the folder has not confirmed as its own: the stage carries the
deviation "a job id recorded by hand ended without results; it cannot be checked to be this
submission's job", and if the whole-list look had listed that job as unrecorded, it stays
listed.

**16.4 A folder's whole-list look ends with that folder.** Its window ends fifteen minutes after
that folder's own latest submission, whatever other folders record. A job once listed as later
stays so. (This second sentence is withdrawn by 17.2.)

**16.5 A copy is recognised by more than the job id.** Another folder is a copy of this one when
the record of its first job (its start time and the hashes of its files) equals this folder's,
or when every job id and every marker time in its records appears in this folder's records. A
copy is listed as information and is not an earlier attempt. (Withdrawn and replaced by 17.1.)

**16.6 `resolve-pending --id` refuses a job that `fetch` has already found not to be this
submission's**; the message after such a finding names that job and points to `--none` when no
other job lies near the marker.

**16.7 Messages.** An adoption date that lies in the future by this computer's clock: the gate
says to check the clock and, if it is right, to wait until that date. The launcher resolves a
symbolic link to itself.

**16.8 Tests** for 16.1 to 16.6 from the attacker's scenarios, and the attacker's four tests for
changes to the section-15 logic that no test would notice.

## 17. Repairs after the seventh pass (2026-12-08)

Section 16 said it was the last round of changes and that a seventh pass would only report. The
seventh pass (an AI agent, on a copy; report:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-6/attack7.txt`) found that two of
section 16's own corrections had made the labels worse than they were before that round. Each
had opened a way to a result that reads "as pre-registered" after a single slip of the user, in
cases that the code before section 16 labelled correctly. The scripts of all earlier passes, run
again on the section-16 code, showed nothing else that had got worse (60 scenarios;
`.../package-fix-6/regression_of_earlier_attacks.txt`). The two rules are repaired here by going
back to what the code did before section 16 and keeping only the part of each correction that the
sixth pass's cases need. Nothing else in the runner's rules changes. The seventh pass's other
findings are listed in `DECISIONS.md`, part C, as known limits. Nothing here changes a model, a
circuit, a prediction, the shots or a tolerance.

**17.1 Copies are recognised stage by stage (replaces 16.5).** What went wrong: under 16.5 a
folder whose first job equals this folder's counted as a copy as a whole, whatever was sent from
it afterwards. A second attempt started by restoring a backup of the first folder, taken after
Stage 0, was therefore not labelled "not the first attempt", and its Stage 1 read "as
pre-registered" after the first folder's Stage 1 had failed. The rule now: for Stage k, a Stage k
job or pending marker that another folder under `hardware_run/` records is the same submission as
one of this folder's when it carries a job id that this folder holds in any record of a Stage k
submission (job, pending marker, ended, refused, cleared, not sent, wrongly recorded), or, if it
carries no job id, when its marker time is one that this folder holds in such a record. A record
that is the same submission is not an earlier attempt, and its folder is listed with the Stage k
result as "a copy of this folder" (information). Every other Stage k job or pending marker of
another folder is an earlier attempt under the rule of 11.2, whatever else the two folders share.
The first-job rule and the all-records rule of 16.5 are withdrawn.

**17.2 A job's listing follows the latest look (replaces the second sentence of 16.4).** What
went wrong: "a job once listed as later stays so" turned every job created between two stages of
a folder into information for good, because the look before the next stage's confirmation screen
is made while the folder's latest submission is still that of the stage before. Section 3 of the
pre-registration calls such a job a deviation. The rule now: every look classifies afresh every
job that no folder records. The job is unrecorded (a deviation; kept once listed, as since 13.4)
when it was created no later than fifteen minutes after this folder's latest submission, when its
creation time cannot be read, or when the folder records no submission. Otherwise it is later
(information); the stored list of later jobs is that of the latest look, less any job listed as
unrecorded. The first sentence of 16.4 stands: the window ends with this folder's own latest
submission, whatever other folders record.

At a device submission, a job that the look lists as later will lie inside the window as soon as
the stage is sent. The confirmation screen therefore shows the job-list row as a WARNING whenever
the look lists a later job. The row names each such job and says: if you type yes, these jobs
will be listed as jobs the package does not record, and every result of this folder, the earlier
stages included, will read "NOT as pre-registered"; if you type no, nothing changes. Nothing more
is stored for it at the submission: the look that `fetch` makes after the wait lists the job as
unrecorded.

The information line of a later job no longer says that the job "cannot be this package's"; it
gives the job's creation time and the end of the window at that look, and says that the job is
listed as information.

**17.3 The clock row says what a yes costs.** When the system does not report its clock as
synchronised, the row tells the user to type no, and that a stage sent past the warning is
labelled "NOT as pre-registered" even if the clock was right. It no longer says "unless you know
the clock is right".

**17.4 Tests.** The seventh pass's four scenarios as guard tests, each failing on the section-16
code: a second attempt from a restored backup; a backup inside `hardware_run/` used by mistake,
in both orders; a job between two stages, as other work and as a job sent from a second copy of
the package. The sixth pass's scenarios for copies and for a later second attempt keep their
outcomes. And tests for the rules that the seventh pass's changed-code trials showed to be tested
for Stage 0 only or not at all: a job recorded by hand that ended, in a later stage (both
sentences of 16.3); a copy recognised through records of a later stage; the refusal of 16.6 in a
later stage; an adoption date of exactly tomorrow. One test compared a printed age to the minute
and failed once on a busy machine; it no longer depends on the machine's speed.

**17.5 What this round is not.** It adds no lock, no label and no record. After it, an eighth
pass by a further agent checks the two repairs and reports; what it finds, with the seventh
pass's other findings, is in `DECISIONS.md`, part C. Whether a further pass would find more
cannot be excluded: every pass so far has found something (`DECISIONS.md`, A20).

**17.6 As built and as checked** (added after the eighth pass). The builder, an AI agent working
on a copy, changed `code/run_su3.py` and `tests/test_runner_guards.py` and nothing else. Where
this section left a reading open, the builder chose as follows (the first is the stricter
reading):

* 17.1: a record of another folder that carries a job id is judged by that id alone. If this
  folder does not hold the id, the record is an earlier attempt even when its marker time is one
  that this folder holds. (Such a record arises when a backup is made while a marker stands and
  the job is then recorded by hand in the backup.)
* 17.2: "if you type no, nothing changes" means that no label changes (the tests check this).
  The look itself is stored, as every look is.
* 17.2: a later job lies inside the window once the stage is sent only if its creation time is
  not more than fifteen minutes ahead of this computer's clock. A clock that far off is the
  business of the clock checks of 15.1 and 16.2.
* 17.1: a copy is listed with the stages whose records it shares. It reaches a result file that
  was written earlier only when that file is next rewritten. This concerns information lines;
  no label depends on it.

The eighth pass, a further AI agent working on its own copy (report:
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-7/attack8.txt`), found that the repair
holds: every changed line of the runner is required by 17.1 to 17.3 or is a comment, and each
route of the seventh pass ends "NOT as pre-registered". Within its scope (an honest and careful
user; the tests' stand-in for the service) it found no new way to a wrongly favourable label:
none with one fault and, among the cases it tried, none with two. What else it found is
corrected in `README_RUN.md` or listed in `DECISIONS.md`, part C.

After the eighth pass the main session made two changes to the test file and none to the code;
the parameter file was then regenerated and the documents were updated. The eighth pass did not
see the two changes.

* `test_zz_job_between_two_stages` dated its stray job one hour back. In the hour after
  00:00 UTC that is the day before the adoption date the tests use, and the job list is read
  from 00:00 UTC of that date, so the job was not listed and the test failed without any fault in
  the runner. The job is now dated one hour back or at 00:00 UTC, whichever is later. With the
  clock of the test process moved to 00:20 UTC, the test as built fails and the changed test
  passes; the changed test also passes at 00:50 UTC and at the real time.
* `test_zz_copies_recognised_through_stage1_records` gained a check that, for Stage 2, the
  records compared are those of Stage 2. The eighth pass had found that no test would notice if
  that rule were broken (its changed-code trial M07). The new check fails on that changed code.
  It uses folder records made up for the purpose and tries the rule by job id only; a Stage 2
  marker without a job id is not tried by any test, and the test's own description ("the same
  for Stage 2") says more than the check does. The description was left as it is, so that the
  test file stays the one that the full check ran and the later checks read.

With the clock of the test process moved in the same way, the whole file of runner tests (88
tests) was then run twice: started at 00:01 UTC, and started at 23:45 UTC so that it ran across
00:00 UTC. All tests passed both times. This moves the clock inside the test process only
(child processes, such as the launcher and git, keep the real clock), and it does not try every
test at every minute. In the first run the tests named `test_zz_` were reached about 25 minutes
after 00:00 UTC; in the second they ran after 00:00 UTC with the day before as the adoption
date, which is the safe case.

**17.7 The check after the eighth pass** (added 2026-12-08). Five further AI agents, each on its
own subject, compared the final texts with the reports and with the code as integrated: the
documents; `README_RUN.md`; the two test changes of 17.6; the known limits of `DECISIONS.md`,
part C; and all of them as a first-time reader meets them. They changed nothing. Their reports
are in `math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-7/final_check/`.

* They found no fault in the code. The runner in the package is byte for byte the builder's
  file; the test file differs from the builder's by the two changes of 17.6 only; the hashes
  quoted in the pre-registration are those of the files.
* The two test changes: neither weakens its test, and the changed test still fails on the
  section-16 code. Two tests (`test_z_hand_recorded_job_that_ended`, from section 16, and
  `test_zz_hand_recorded_job_that_ended_in_stage1`) fail without any fault in the runner when
  their file is started after 00:00 UTC and reaches them within two minutes, because their stray
  job, dated two minutes back, then lies before the adoption date (the UTC date on which the
  file was started). A whole run reaches them about half an hour after the file starts and so
  does not meet this. They were left as they are (`DECISIONS.md`, part C, L15).
* One finding could have led the user to a wrong action. `README_RUN.md` said to keep backup
  copies of a run folder outside `hardware_run/`. A copy kept elsewhere inside the package would
  have been committed with the results, together with its session file, which holds the instance
  identifier: `.gitignore` and the runner's own check (11.5) cover session files under
  `hardware_run/` only. `README_RUN.md` now says outside the package's folder, and `.gitignore`
  has one more line, `session.json*`, which leaves such a file out wherever it lies. That line
  was tried in a scratch repository; no test reads the package's `.gitignore`, and no code or
  test changed for this finding.
* Limits stated too narrowly, now stated in full in `DECISIONS.md`, part C: a clock difference
  inside the allowance moves the end of the job-list window by as much (L10); every refused
  result says that `fetch` may be run again, and a later accepted `fetch` would not show the
  earlier refusal (L14); a backup copied back over a run folder loses the records made after it
  (L1); "not the first attempt" shows on the screen as a NOTE, not as a WARNING (L2).
* The other findings were sentences that said more, or less, than the evidence. They are
  corrected in `README.md`, `README_RUN.md`, `DECISIONS.md`, sections 16 and 17 of this file,
  and the pre-registration: one sentence each in Sections 3 and 10 (on copies of a run folder,
  and on what is listed with a result; both describe what the runner already did) and the dates
  of Section 13.

**17.8 The re-read of those corrections** (added 2026-12-08). Two further AI agents re-read the
corrections of 17.7: one `README_RUN.md` against the code, with a scripted walk of a second
attempt on a copy; the other every other corrected text against the reports and the code. They
changed nothing. Their reports are in
`math/yang-mills/qpu-2026-12-01/agent-reports/package-fix-7/final_check/reread/`. They found the
corrections right in the main, the gate's format untouched, and the new `.gitignore` line doing
what 17.7 says. What they found wrong is corrected:

* `README_RUN.md` named one NOTE row that needs a stop ("not the first attempt"). A second one
  does too: "this stage is sent late". Under the pre-registration the round has ended when a
  stage is not sent within its limit of days, and a stage sent late reads "NOT as
  pre-registered". Both are now named. A fourth row that can show a WARNING (Stage 0's usage
  above 1.5 times its estimate) is now listed; it does not change a label.
* The two tests of 17.7 fail only when their file is started after 00:00 UTC, because the
  adoption date they use is fixed when the file starts; a whole run does not meet this. 17.7 and
  `DECISIONS.md`, L15, now say so.
* `DECISIONS.md`, B9, gave the 7-day limit from the wrong point (it runs from the fetch of the
  stage before, and queue waits come on top) and said more than is true about a single stray
  job. The pre-registration's Section 3 now says "until the results are committed" where it said
  "to the end of the run", and its Section 10 list gained one more item that the runner already
  lists (a look near a refused, not-sent or ended submission that could not be read).
* Smaller points of wording in `README_RUN.md` (steps 2, 4 and 12, and the second-attempt
  commands) and in `DECISIONS.md` (A25, L4, L10, L14).

Nobody has re-read this last set of corrections. They touch documents only; the code and the
tests are those of 17.6, on which the full check passed.

One figure was aligned after that, on the same day. `README.md` still gave the run time of the
full check as about 20 minutes on an idle laptop, a figure from before steps were added to it;
it now reads as `README_RUN.md` does, about three quarters of an hour (the two full runs of
8 December took 60 and 53 minutes). The comment at the head of `verify.sh` keeps the older
figure with its history. AI agents that checked an answer to Joey about the decisions of
`DECISIONS.md`, part B, found the difference; they checked that answer, not the package's
documents as a whole.

## 18. Stage 2 after a Stage 1 FAIL (2026-12-11)

Joey's decision of 11 December 2026 on `DECISIONS.md`, B5, in his words: "Send it anyway".
Stage 2 is sent whatever Stage 1's verdict, so that Stage 2 gets its own verdict. Until now
(amendment 6, 11.1, 13.1) Stage 2 was sent only after a Stage 1 PASS. His decision on B6 of the
same day adds one sentence to the pre-registration (18.6). Nothing here changes a model, a
circuit, a prediction, the shots or a tolerance. This section is the record of the change;
sections 10 to 17 are history and carry a dated pointer here.

**18.1 The rule.** Before a Stage 2 submission the runner requires, as before: a final Stage 0
validation of this folder's Stage 0 job that reads PASS; a Stage 1 analysis record of this
folder's Stage 1 job that is final (11.1) and, for a device job, not a rehearsal's; that the
verdicts and items computed again from the stored counts equal the records (13.1); and every
other check of sections 11 to 17. What changes is the Stage 1 verdict that opens Stage 2: PASS or
FAIL, where it was PASS only. A Stage 1 analysis that reads NO VERDICT (or no verdict at all)
opens nothing, as before. The setting `stage_locks.stage2_requires_stage1_pass` in
`code/su3manifest.py` is now false. In `code/run_su3.py` the new function `stage1_opens_stage2`
says which verdicts open Stage 2 (PASS always; FAIL unless the setting is true), and
`lock_problems` uses it in place of the earlier condition. With the setting true the runner
behaves as before, except that the joint comparison of 18.4 is made only after a Stage 1 PASS,
also in a rehearsal (where `--continue-after-fail` could send Stage 2 after a Stage 1 FAIL, and
the joint comparison used to be made then), and except for the texts of 18.9.

**18.2 Why a function was added and not only the setting changed.** With the setting false the
runner before this change opened Stage 2 after any final Stage 1 analysis of this folder's job,
whatever its verdict: a NO VERDICT as well. The rule of 18.1 does not allow that, so the one
condition of 18.1 was added.

**18.3 What stays as it was.** Every other lock, label, time limit, marker and record. In
particular: one job per stage per folder; a final Stage 1 record is never replaced, and no Stage 1
record is written or replaced once a Stage 2 job is sent or started; the deviations of the Stage 1 record are
carried into Stage 2 (11.1); "not the first attempt" (11.2, 17.1); the account's job list (13.4,
17.2); the files of the folder's first job (12.2); Stage 2 is due within 7 days of the fetch of
Stage 1, whatever Stage 1's verdict (12.8). A Stage 2 sent after a Stage 1 FAIL carries no
deviation for that reason, and its label follows its own deviations as for any stage. In a
rehearsal, `--continue-after-fail` now matters only after a Stage 1 without a verdict, and its
deviation line ("Stage 2 was sent after a Stage 1 whose verdict does not open it"; until 12
December 2026 "... after a Stage 1 that did not pass", 18.9) is recorded only when the flag was
needed to open Stage 2 (the job record's field keeps its old name,
`stage2_after_stage1_not_passed`, so that stored records stay readable); a rehearsal stops after Stage 1 only when Stage 1's verdict does
not open Stage 2.

**18.4 What is taken from both stages together keeps its condition.** The joint comparison with
Z3 theories of Stages 1 and 2 at g2 = 1.5 (amendment 7b) is made, as before, only when Stage 1
has passed (until now Stage 2 could not be analysed otherwise), whatever Stage 2's verdict. After
a Stage 1 FAIL it is not made: `analyze-stage2` writes no `z3_joint_comparison.json`, and its
result holds the line "the joint comparison of Stages 1 and 2 at g2 = 1.5 was not made: Stage 1
reads FAIL, and it is made only after a Stage 1 PASS (SPEC 18)", also in `result.txt`. Each
stage's own comparison with Z3 is unchanged.

**18.5 How the two verdicts are read** is fixed in the pre-registration, Section 6, before any
data: each stage has its own verdict and is reported as it stands; there is no verdict of the
round as a whole and no overall PASS; a Stage 2 PASS after a Stage 1 FAIL means only that Stage 2's
16 scored numbers were within 0.040 on a device that missed Stage 1's tolerance, and it does not
soften the Stage 1 FAIL. A FAIL is reported as a FAIL. This is a device test: nothing in it bears
on a Yang–Mills mass gap. After Stage 1 the round now ends only when Stage 1 reads NO VERDICT or
when Stage 2 is not sent within its limit of days (the pre-registration, Section 3).

**18.6 Texts.** The parameter file's texts on the Stage 2 lock (its note, and the description
under `stage_locks`, which with the setting false had dropped the verdict and now reads "a final
Stage 1 analysis in the same folder with a PASS or a FAIL (SPEC 18: not one that reads NO
VERDICT)") and the parameter block's line
"Stage 2 only after a Stage 1 pass", which now reads no; the note of `check-prereg` when the
setting is off, which said that the setting was missing and that Stage 2 then needed only an
analysed Stage 1; the help of `rehearse` and `analyze-stage2`. In the pre-registration: Sections
3 (order and locks; how the round ends), 6 (how the two verdicts are read), 7 (the joint fit), 8
(the row "passes both Stage 1 and Stage 2" and the sentence on Stage 2 left unsent), 9, 11 (the
change and its reason, as Section 11 requires) and 13; and, for B6, one sentence in Section 10
under "Not included in this round": the handover package's entry-gate tool (its gate 2) was not
run on the final circuits. Also `README_RUN.md` (steps 10 and 11), `README.md`, `DECISIONS.md`
(A6, B5, B6) and the dated pointers in section 8, in amendments 6 and 7 and in 11.1 and 13.1 of
this file.
Left as they are: `rehearsal/passrates/tables.txt` and the line of `code/su3passrates.py` that
writes it call the row "faithful device passes Stage 1 and then Stage 2 (Stage 2 sent only after
a Stage 1 pass)". That file is stored evidence, pinned by sha256 and re-derived byte for byte by
`verify.sh`; the number it gives is the chance of passing both stages, which the pre-registration
now quotes under that name.

**18.6a The prediction files.** Each prediction file records the sha256 of `code/su3manifest.py`
(`code_sha256`) and of `su3manifest.PARAMS` (`parameter_sha256`, su3manifest.parameter_hash();
not the pre-registration's parameter block), and `predict` and the tests require them to be those
of the present code. The change of the setting therefore changed those two entries, and the four
files of `predictions/` were written again with `code/su3predict.py` (and once more in the fix
round of 18.9, when the note of `stage_locks` changed).
No other entry changed: every distribution and every predicted number is as before (compared
entry by entry). Their new sha256 are in the parameter file. The stored rehearsal and study files
keep the sha256 of the prediction files they were made with, as a record of that time.

**18.7 Tests.** `test_d_locks` asserts the new setting and checks, through `lock_problems` and
`submit_stage`, that a final FAIL opens Stage 2 and that NO VERDICT, a missing verdict, a FAIL
that is not final, one of another job, a rehearsal's for a device job and a Stage 0 FAIL do not;
its earlier cases of the setting true are kept, run with the setting set to true in memory.
`test_i_lock_bypass_by_reanalysis`, `test_p_shadowing_module_after_sending` and
`test_u_parameter_block` keep their earlier checks under the setting true and check the new
setting's outcome. `tests/test_runner_offline.py` checks the rehearsal's deviation line by the
new rule. Four new tests, each through the runner's own commands with the test file's stand-in
for the service: `test_zzz_stage2_after_a_stage1_fail` (Stage 2 sent and analysed after a Stage 1
FAIL, with a Stage 2 PASS and with a Stage 2 FAIL; every label "as pre-registered"; the Stage 1
record unchanged; no joint comparison, and the line that says so);
`test_zzz_stage2_needs_a_final_stage1_verdict` (no Stage 1 job, a job not fetched, counts not
analysed, an analysis after a change, a NO VERDICT record: refused with nothing sent; a final FAIL
passes every check up to the typed answer; an honest PASS recorded as FAIL is refused by 13.1);
`test_zzz_stage2_after_a_stage1_fail_and_a_second_attempt` (a second attempt restored from a
backup after a Stage 1 FAIL, in both orders of the two Stage 2 jobs: the second attempt's Stage 2
always reads "NOT as pre-registered", the first folder's reads "as pre-registered" only when its
Stage 2 job is the first); `test_zzz_between_a_stage1_fail_and_stage2` (a job of other work
between a Stage 1 FAIL and Stage 2: a WARNING on the screen, every stage "NOT as pre-registered"
after yes, the Stage 1 FAIL included; a re-adoption between the stages refused; the 7-day limit
counted from the fetch of the Stage 1 job that failed). Built and run by the builder on a copy;
two changed versions of the runner were tried against the new tests: the condition of the lock
as before this change, and the joint comparison made after any Stage 1 verdict; each was caught.
No test produces a real NO VERDICT of Stage 1 from counts; the case is tried with a record made
for the purpose (12 December 2026: one test now does, 18.9). The new tests were not run with the clock of the test process moved (`DECISIONS.md`,
L15); two of them date records back by two hours, as `test_zz_job_between_two_stages` does.

**18.8 What this is.** A change built by one AI agent on a copy of the package, on the day of
Joey's decision. The path "Stage 2 after a Stage 1 FAIL" was never exercised by any of the eight
passes of sections 11 to 17. Every pass so far found something, and a round of changes can itself
make a label wrongly favourable (17); the locks and labels remain an aid for a careful user, not a
guarantee.

**18.9 Fix round of 12 December 2026.** Three checks of the change (an attack, a review and a
reading of the documents, each by an AI agent on its own copy) found the points below, which one
further agent (the fixer) handled on the builder's copy:

* Code, texts only (no lock, label, time limit or marker changed): the head of Stage 2's
  `result.txt` has, under its VERDICT line, the line "this is Stage 2's own verdict: each stage
  has its own verdict and there is no overall PASS (pre-registration, Section 6); Stage 1's
  verdict is in stage1/result.txt" (`STAGE2_OWN_VERDICT` in `code/run_su3.py`); the rehearsal's
  deviation line of 18.3 now names the rule it follows; the module docstring of `run_su3.py` and
  the docstring of `rederive_problems` state the rule of 18.1; the note of `stage_locks` in
  `code/su3manifest.py` no longer calls the setting a value of the pass-rate study (it is Joey's
  decision; it is still binding only once the pre-registration is adopted). That note is part of
  `su3manifest.PARAMS`, so the prediction files were written again (18.6a; only their two
  metadata entries differ) and so was the parameter file.
* Tests, three new ones in `tests/test_runner_guards.py`:
  `test_zzz_carried_from_a_stage1_fail_not_as_preregistered` (a Stage 1 FAIL that is itself NOT
  as pre-registered, "not the first attempt", opens Stage 2 and its deviations are carried into
  it, also when that Stage 2 is the first Stage 2 job; before this test a runner that dropped
  them passed every test); `test_zzz_stage1_no_verdict_from_its_counts` (a Stage 1 NO VERDICT
  from its own counts, one layout where two are expected, is final, agrees with 13.1, and keeps
  Stage 2 locked with nothing sent); `test_zzz_rehearsal_after_a_stage1_verdict` (the rehearsal's
  stop rule after Stage 1 under both settings, with stand-ins for the stages). Also one check in
  `test_zzz_stage2_after_a_stage1_fail` and one in `tests/test_runner_offline.py` for the new line
  of Stage 2's head. Each new check was run against a runner changed back on that point and
  failed there.
* Documents: section 8 of this file now carries a dated pointer; 18.3 and 18.5 say exactly what
  the code does; the pre-registration's Section 6 says what "passed" and "failed" mean when the
  two verdicts are read together and covers a Stage 2 NO VERDICT or NOT SENT; its Section 9 says
  "reads PASS or FAIL"; `README_RUN.md` step 10 and its note on a second attempt ask for this
  folder's Stage 2 to be sent before any second attempt after a Stage 1 FAIL; `README.md` says
  that Stage 2 is not sent after a Stage 1 NO VERDICT.
* Not changed, on purpose: a second attempt of Stage 1 in another folder between this folder's
  Stage 1 FAIL and its Stage 2 leaves this folder's Stage 2 "as pre-registered" when it is the
  first Stage 2 job, as the rule "only the earliest-sent job of a stage counts" of the
  pre-registration (Section 3) says, and as it was after a Stage 1 PASS; the second attempt
  itself reads "not the first attempt". `README_RUN.md` advises against that order; the
  pre-registration does not forbid it, because a rule there that the runner does not label would
  let a result read "as pre-registered" after breaking it. The confirmation screen of Stage 2
  does not show Stage 1's verdict. The joint comparison is still made after a Stage 1 PASS and a
  Stage 2 FAIL (18.4). `rehearsal/passrates/tables.txt` stays as it is (18.6).

When they were made, these fixes had been checked by nobody but the fixer; 18.8 applies to them as to
the change.

**18.10 Independent pass, decisions and copy into the package, 12 December 2026.** One further AI
agent then went over the fix round of 18.9 on its own copy: it read every hunk the fixer added, ran
the attacker's scenarios again and scenarios of its own at the edges of the fixes (among them three
full rehearsals in which Stage 1 failed), ran the new tests against five runners broken on purpose,
and ran the whole `verify.sh`. It found no major fault and five minor points. The main session, a
further AI agent, read the code part of the change and decided the points left open, each time for
the smallest change: the joint comparison keeps its condition (18.4); no information line is added
for an attempt made from another folder (18.9); the head line of Stage 2's result stays;
`rehearsal/passrates/tables.txt` stays (18.6). One point is recorded as a new known limit,
`DECISIONS.md` L16: the joint comparison takes Stage 1's verdict from `stage1/result.json`, not from
the session record, so a result file changed by hand could make it appear after a Stage 1 FAIL; no
verdict and no label depends on it. The sixteen changed files were then copied into the package
itself, and the whole offline check (`verify.sh`) is run there before the package is committed.
Nobody but the main session has checked this last step, and no person has checked any of it. Every
pass found something; the locks and labels are an aid for a careful user, not a guarantee.

---

## 19. Round 2 (2026-12-12)

Round 1 ended at Stage 0 on 12 December 2026: FAIL (as pre-registered), job
dcemp4torb1c738u539g on ibm_marrakesh; Stages 1 and 2 were not sent. On line B, physical qubit 6
(model qubit q1) read unlike its calibration: in the job's own calibration circuits it was put in
1 and read as 0 in 30.5% of runs, against a limit of 5%. Round 2 is a new round of the same device
test, with its own pre-registration (`preregistration/PREREGISTRATION_su3_round2.md`), adopted
before its first job. It tests whether the processor's counts agree, within tolerances fixed
beforehand, with predictions computed for a perfect device. Nothing in it bears on a Yang–Mills
mass gap, on confinement or on SU(3) gauge theory. A FAIL is reported as a FAIL. Each stage has
its own verdict; there is no overall PASS and no verdict over the two rounds together.

Two things change against round 1. The backend: round 1's was `ibm_marrakesh`, and round 2's is
`ibm_kingston`, chosen by Joey on 16 December 2026 from two answers that Claude had worded and
offered (`DECISIONS.md`, part D; 19.6 below). And which two
lines of three qubits Stages 1 and 2 run on. Round 1
fixed two lines at adoption. Round 2 fixes six candidate lines at adoption, checks every one of
them in one Stage 0 job, and a rule fixed at adoption says which two the later stages use.

**Where this section comes from.** The main session wrote the binding design of round 2 on 12
December 2026 from three designs (each proposed independently by an AI agent), one analysis of
round 1's counts, three reviews of the merged draft (the numbers of the check, an attack on the
rules, a build plan checked against the code at commit 2300201) and Joey's answers of that day.
This section states that design as the binding specification of the change. The reason given for
each rule names the finding it comes from: "attack F2" is finding F2 of the attack on the rules,
"build plan B4" is finding B4 of the build plan, "numbers N5" is finding N5 of the review of the
numbers, "analyst [11]" is finding 11 of the analysis of round 1's counts. Where this section and
an earlier text differ, this section governs. Sections 1 to 18 stay as they were and carry dated
pointers here.

**19.0 Joey's answers and the main session's choices** (`DECISIONS.md`, part D, gives them in
full). Joey, 12 December 2026, before any look at a ranking for round 2: O1, six candidate lines
("6 lines"); O2, "Keep round 1's fix-ups": the check of a line is round 1's Stage 0 rule applied
to that line alone, and round 1's three consequences stay in force, computed on the two selected
lines (a line with an unreliable look can therefore be one of the two used; the strict variant,
which the main session and two of three designers had recommended, is not built); O3, "Within 7
days", as in round 1. The main session's choices, which Joey sees before adoption: M1, a new
folder and repository cloned from round 1; M2, no threshold on the share of the certain outcome;
M3, a tie for the most frequent outcome counts as not passing; M4, the account's job list is read
from a fixed time; M5, fixed words on every verdict saying that round 2 is a new attempt; M6, a
later Stage 0 in another folder is labelled as in round 1, with no new refusal.

### 19.1 The rules of round 2 (R1 to R21)

**R1. Home.** Folder `su3_plaquette_round2`, a git clone of round 1's repository at commit
230020186ce0246d20d3e48d81fe5276757d3c25 (short 2300201), with the remote "origin" removed. Round
1's record was moved aside inside the clone in one commit of moves only: `hardware_run/` to
`round1_record/hardware_run/`; `isa/ibm_marrakesh/` to `round1_record/isa/ibm_marrakesh/`; and
`preregistration/PREREGISTRATION_su3_round1.md`, `preregistration/parameters_su3_round1.json` and
`preregistration/parameter_block.txt` to `round1_record/preregistration/`. `verify.sh` gets a step
"round1-record": for each moved path, `git rev-parse 2300201:<old path>` equals
`git rev-parse HEAD:round1_record/<path>`; `git diff --quiet HEAD -- round1_record`; no untracked
file under `round1_record`. The runner never reads `round1_record/` (it holds no session file).
Round 1's folder on the Seagate is never edited and nothing is run in it.
Reason: build plan B6 (the block file must move too; `git diff` between two commits does not see
the working tree; the clone's origin pointed at round 1's folder, whose remote is public); attack
F15 (the runner's attempt machinery walks only `hardware_run/`, so `round1_record/` is not an
earlier attempt).

**R2. Relation to round 1** (Section 1 of the new pre-registration, in plain words). Round 1 ended
at Stage 0: FAIL (as pre-registered); its Stages 1 and 2 were not sent. Round 1's text says that
anything done after it ended is a new attempt, labelled as such and reported beside the first,
and that a new Stage 0 anywhere is "not the first attempt": round 2 is that new attempt, under its
own pre-registration. Round 2 was written after round 1's Stage 0 data existed. It takes from them:
that a qubit can read far worse in a job than the calibration data available at submission say;
what a Stage 0 job was charged; that the service accepted gate randomisation and idle pulses
around a look (on ibm_marrakesh, round 1's backend). No Stage 1 or Stage 2 data exist from any
round. The circuits, the predictions (byte-identical files), the scored numbers, the tolerances, the
shots per line, the Stage 0 limits (final readout error below 0.05; repeat agreement at least 0.95)
and the three consequences are round 1's. No qubit is excluded for what it did in round 1, and no
line is included because it passed in round 1. Any later round is reported with rounds 1 and 2 in
the same place, with the count of attempts. A fact to keep straight: the calibration snapshot
fetched 19 minutes before round 1's job carried a readout calibration measured at 06:11:55 local
time (14:11:55 UTC), about 1 h 36 min before the job. No text may give the age of that readout
calibration as the time since the fetch.
Reason: attack F3 (round 1's own Section 3 binds what comes after it); analyst [9] and numbers,
answer 6 (the times, read from `lines.json` and the job record).

**R3. Candidate lines.** Six lines of three coupled qubits x – y – z, no qubit shared between any
two, taken from the backend's calibration data by round 1's ranking rule (score, limits and tie
order unchanged), carried on greedily: the best line, then the best line sharing no qubit with any
line already taken, until six are taken. Labels in rank order: A, B, C, D, E, F. The order is the
pinned list's order, never a sort of strings or of a dictionary. Every candidate must be within the
ranking's own limits (readout error below 0.05, coupler error below 0.02, no missing number: not
one of the lines the ranking puts last); if fewer than six such disjoint lines exist, nothing is
exported and the command says so. Placement as in round 1 (q1 on y, q0 on the end z with the
better coupler to y, the spare on x). A pool or an order given by hand is a deviation (round 1's
mechanism for lines given by hand, for six lines; fewer or more than six given by hand are
refused). `hardware_run/lines.json` records the full ranking row (rank, couplers, readout, score)
of every candidate, and `lines` prints all six with their ranks and the agreement the day's
calibration predicts for their twelve model qubits. Every look at the ranking before adoption is
recorded in Section 11, as round 1 did. The number six was fixed by Joey before any such look.
Reason: Joey's answer O1; build plan B7 (the sixth candidate fell outside the ten rows that
`lines.json` kept on two of four snapshots); build plan B14 and numbers N7 (six admissible disjoint
lines exist on every stored snapshot, and the first two greedy lines equal round 1's two); attack,
answer 6 (h) (the number fixed before the first `lines --backend`, every look recorded).

**R4. Pinned at adoption.** The backend; the six lines in order; the sha256 of every exported
circuit of Stages 0, 1 and 2 on every candidate line (both forms of Stage 1, as in round 1: 191
files per line, 1,146 in all); the idle delay, computed once over the model qubits of all six
candidates (it concerns only the I arms, which are reported without a verdict; it may differ from
round 1's); and the lines of the parameter block listed in 19.3.
Reason: attack F14 (the idle delay is taken over every line passed to the export); build plan,
numbers [8] (1,146 files measured for six lines).

**R5. Stage 0 job.** One job: round 1's sixteen Stage 0 circuits on each of the six candidates,
1,000 shots per circuit per line (96 circuits, 96,000 shots). Per line this is round 1's Stage 0.
Reason: Joey's answer O1; numbers N6 (the estimate 2 + 5.6 × 6 = 35.6 s).

**R6. The check of a line** is round 1's Stage 0 rule on that line alone. A candidate passes the
check when, on that line, from raw counts: (a) every Stage 0 circuit with a certain outcome other
than the two known-answer circuits has that outcome as its most frequent one, mid-run bit
included; "most frequent" is strict: a tie with another outcome counts as not passing; (b) every
final readout error of its three qubits, of both kinds, is below 0.050 (exactly 0.050 does not
pass). A circuit that is missing, or has fewer runs than were sent on that line (1,000), counts as
not passing (a); a readout error without a value counts as not passing (b). Nothing else enters
the check: not the known-answer circuits, not the repeat agreement, not the mid-run read errors,
not the neighbour coherence, not the share of the certain outcome.
Reason: Joey's answer O2; attack F7 and build plan B8 (a tie was decided by the order of the keys,
measured); attack F8 (a circuit with 10 shots was judged, measured); attack F13 (the check must be
read from round 1's own per-line outputs, so that it and the consequences cannot disagree); attack
F16 (at exactly 0.050 and 0.950 the code does what the text says, computed with fractions).

**R7. Stage 0 verdict.** Stage 0 is judged only on a data set whose layout names are exactly the
six pinned labels and in which every label's physical qubits are its pinned line; any other data
set (a candidate missing, doubled, renamed, an extra layout, other qubits) reads FAIL with that
reason. PASS when at least two candidates pass the check; otherwise FAIL. After a FAIL, Stages 1
and 2 are not sent and round 2 ends. This is weaker than round 1's Stage 0, and the pre-registration
says so in these words: round 1's failed when either of its two lines failed; round 2's passes even
when four of the six candidates fail the check, and fails only when five or six do.
Reason: attack F4 (two copies of line A's counts under other names, one with wrong qubits, read
PASS: measured); numbers N5 (a designer's text said "four or more of six"; the rule fails only at
five or six); attack, answer 3 (the weaker Stage 0 must carry its number).

**R8. Selection.** Stages 1 and 2 run on the first two candidates, in the pinned order, that pass
the check, and on no other line. Nothing else enters the choice: not how well a line did, not its
looks, not any calibration read later. The two lines keep their candidate letters in every later
file (for example A and C): no relabelling. The runner computes the selection when it validates
Stage 0 and records it; before each later submission it computes it again from the stored Stage 0
counts and refuses unless it agrees with the record. No command accepts lines for Stage 1 or Stage
2. Once a Stage 1 job has been sent, the validation is frozen (round 1's rule) and the selection
with it. No substitution: if a selected line cannot be used later (a qubit reported faulty at the
checks before "yes", a refused submission, a refused fallback, too little time), no other candidate
takes its place; the stage is not sent and the round ends as round 1's Section 3 says.
Reason: attack F5 (about twenty places assumed the lines A and B); attack, answer 1 (the selection
must be part of what the re-derivation compares); attack, answer 3 (the cases of "cannot be used
later" listed); build plan B3.

**R9. Consequences** (Joey's answer O2). Round 1's three consequences, computed by round 1's own
code on the two selected lines only; "on either line" means "on either selected line": (1) repeat
agreement of a look below 0.95 (or without a value) for q1 on either selected line: Stage 1 uses
its "recorded" form; (2) below 0.95 (or without a value) for q0 or q1 on either selected line:
Stage 2's looked arms (M and T) are dropped and Stage 2 is reported without a verdict; (3) a
known-answer circuit fails on either selected line (its most frequent outcome is not the certain
one; a tie counts as failing): Stages 1 and 2 run with gate randomisation off. Exactly 0.950 is "at
least 0.95". The numbers of candidates that were not selected do not enter and are reported
without effect. The pre-registration says plainly: a line with an unreliable look can be one of the
two selected even when a later candidate had reliable looks; the runner does not choose lines by
the quality of their looks; that is Joey's decision of 12 December 2026.
Reason: Joey's answer O2; analyst [11] (round 1's combined consequences came from line B; line A
alone gave look, kept, on; so the consequences must be computed on the selected lines only).

**R10. One Stage 0.** A Stage 0 FAIL ends round 2; it is a result and is not run again under this
text. A later Stage 0 in any folder is "not the first attempt" (round 1's label and mechanism,
unchanged). A Stage 0 job that the service ended without results (ERROR, FAILED or CANCELLED,
recorded by `fetch`) may be sent again in the same folder on the same candidates and the same
pinned files, as in round 1. A job that returned any result counts. A result that `fetch` refuses
(fewer shots than sent in any circuit, a missing circuit, wrong registers) leaves Stage 0 NO
VERDICT for all candidates; the round ends; Stage 0 is not sent again. More shots than sent are
used, as in round 1.
Reason: attack F8 (a refused fetch removes every candidate at once, and the draft had not said
so); build plan B9 (refuse or label: the main session chose to label, M6).

**R11. Stages 1 and 2.** Exactly as in round 1: the circuits, the 32 and 16 scored numbers, the
tolerances 0.050 and 0.040, 4,000 shots per circuit (2,000 on each of the two selected lines), the
equal-weight average of exactly two lines, Stage 2 sent after a Stage 1 PASS or FAIL (not after NO
VERDICT), each stage its own verdict, no overall PASS.
Reason: the change is limited to the choice of lines (Part 0 of the design); attack F5 measured
that the Stage 1 and 2 analysis does not depend on the names or order of the lines.

**R12. Locks and labels.** Lock and deviation alike: the Stage 0 job ran on exactly the six pinned
candidates; the Stage 1 job ran on exactly the two lines of the recorded selection; the Stage 2 job
ran on exactly the Stage 1 job's lines. A clean round reads "as pre-registered" at all three stages
whatever the selection is ((A, B), (A, C), (B, C), (C, D), ...); a Stage 1 or 2 on any other lines
is refused, and labelled if a record nevertheless shows it.
Reason: attack F6 (round 1's lock and deviation "stages on different lines" would lock Stage 2 for
good or label every clean result); build plan B4.

**R13. Processor time.** Before Stage 0 the runner also requires that the time left that the
service reports covers 1.5 times the estimate of the whole round: Stage 0 on six lines (35.6 s) +
Stage 1 in its recorded form (146.2 s) + Stage 2 (63.6 s) = 245.4 s, times 1.5 = 368.1 s. Stages 1
and 2 keep round 1's own check (1.5 times their own estimate). If the service gives no figure, the
screen says so and the submission goes ahead, as in round 1. Estimates by round 1's formula (2 s
per job + 0.35 ms per shot). Round 1's Stage 0 on two lines was estimated at 13.2 s and charged
12 s.
Reason: attack F12 (the check does nothing when no figure is given, and the draft had not said
so); numbers N6 (the figures agree with the code's formula; round 1's charge read from the job
record).

**R14. Days.** As in round 1: Stage 0 within 14 days of the adoption date; each later stage within
7 days of the fetch of the stage before it; later is the deviation "sent late" (a label, not a
stop). New, no verdict: every Stage 1 and Stage 2 result reports, from the service's own
timestamps, the time from the "finished" of the earlier stage's job to the "running" of this job
("not given" when a timestamp is missing).
Reason: Joey's answer O3; attack F11 (the limit runs from the fetch, which the user times; the
reported gap makes that visible).

**R15. Adoption date and the account's job list.** The runner refuses an adoption date before
2026-12-13 (DRAFTED). The account's whole list of jobs on the backend is read from the fixed time
2026-12-13T00:00:00Z (a constant of the runner; not the adoption date) to a quarter of an hour after
the folder's latest submission; round 1's job (created 2026-12-12T15:47:31Z) lies before it. From
2026-12-13T00:00:00Z until round 2's results are committed, no other job is to be sent to this
backend from this account, through any instance; a job the package does not record is a deviation
of every result of the folder (round 1's mechanism). Before any Stage 0 job of round 2 has been
sent, the export may be made again and the text adopted again; every such export and adoption is
recorded in Section 11. After a Stage 0 job has been sent, the pinned lines never change. (What
stops a new export in the runner and what does not, as built after check round 2: 19.6.)
Reason: attack F2 (with the start at the adoption date, a later adoption date would hide a failed
Stage 0 of round 2 itself); M4.

**R16. The label of round 2.** Every verdict label of round 2 keeps round 1's words "as
pre-registered" or "NOT as pre-registered" and adds fixed words, written by the runner, not as a
deviation: "round 2, a new attempt after round 1's Stage 0 FAIL (job dcemp4torb1c738u539g,
12 December 2026)". The first lines of every result text, and of what `status` and `validate`
print, state round 1's result: Stage 0 FAIL (as pre-registered), Stages 1 and 2 not sent.
Reason: attack F3 (without it, a round 2 PASS would read "as pre-registered" with no word of the
first attempt, against round 1's Section 3); M5.

**R17. Reported, no verdict.** With Stage 0, for every candidate, the lines that did not pass
first: label, rank, physical qubits, passed or not and why, the share of the certain outcome in
each of its sixteen circuits, its readout errors, its repeat agreements, its known-answer circuits;
"n of 6 candidates passed the check"; one sentence naming the two lines used, the lines that passed
and are not used, and the lines that did not pass. With Stages 1 and 2: the final readout errors
of the two selected lines from that job's own calibration circuits, with a flag where one is 0.050
or more ("a line that passed the check at Stage 0 read worse in this job"); the flag changes no
verdict.
Reason: attack F9 and answer 5 (the shares reported per candidate, without a verdict, when no
threshold is adopted); attack, answer 3 (the public text must name the lines used and those that
failed, with their qubits).

**R18. Stored studies.** `rehearsal/passrates/` and every other stored study of round 1: not rerun
with other inputs, byte-identical (`verify.sh` checks it against 2300201). New, each re-derived by
`verify.sh`: (i) the whole-path rehearsal: the runner's own `rehearse --fake <snapshot>` with six
candidates, and a rehearsal-only option that puts a readout fault into named qubits after the
ranking and the export (the ranking still sees the stored calibration: round 1's situation).
Scenarios stored: clean (selection A, B); a fault on q1 of A (selection B, C); faults on five
candidates (Stage 0 FAIL, Stage 1 refused). The stored summary holds deterministic fields only.
(ii) the study of the check: with `su3passrates.Stage0Engine` per line, on the four stored
snapshots, by rank 1 to 6: how often a line faithful to its snapshot passes the check at 1,000
shots, and how often at least two of six do. The text beside it says: the package's model is
optimistic for the look and known-answer circuits (round 1's healthy line A measured a smallest
share of 0.917 against 0.956 in the model for its own calibration), so these rates are most
likely too high for real lines (judged from one healthy line in one job; no bound has been shown;
corrected in attack round 1, 19.6). No offline rehearsal tests gate randomisation or idle pulses:
the simulator's local mode ignores them.
Reason: build plan B2 (the stored studies change if `rank_lines` returns more than two lines);
build plan B5 (a fault put into a snapshot after the ranking gave P(0|1) 0.305 while the ranking
still read 0.005: measured); numbers N1 (the model is optimistic by up to about 0.06 in the look
and known-answer circuits).

**R19. Predicted pass rates before adoption** (information only; no rule uses them).
`predict-passrate` prints, in one table, the Stage 1 (both forms) and Stage 2 pass rates for every
pair of candidates (15 pairs); the main session copies the table into Section 11 at adoption.
Reason: build plan B11 (a pair argument is new code, about a minute per pair measured); attack F10
and answer 6 (j) (the pair used may not be the one the stored study covers).

**R20. How a PASS is read** (the pre-registration, Sections 1 and 6). A Stage 1 or Stage 2 PASS of
round 2 says that, on the first two candidate lines in the pinned order that passed Stage 0's
check, that stage's scored numbers were within its tolerance. Lines that did not pass the check
were not tested in Stages 1 and 2; nor were passing candidates after the first two. Round 2 is a
new attempt: round 1 ended at Stage 0 with a FAIL. Two things make a reported PASS likelier in
round 2 than under round 1's rule, and neither says anything better about the device: (1) Stage 0
now fails only when five or six of six candidates fail the check, so Stages 1 and 2 are sent far
more often (if each line fails independently with chance 0.1 / 0.2 / 0.3 / 0.4 / 0.5: round 1's
rule sends them in 0.81 / 0.64 / 0.49 / 0.36 / 0.25 of cases, round 2's in 0.999945 / 0.9984 /
0.9891 / 0.9590 / 0.8906; computed exactly, and recomputed by the test `test_r20_table_exact` in
`tests/test_checkstudy.py`); (2) the check removes lines that
read badly in the Stage 0 job (a final readout error of 0.050 or more, or a certain outcome that is
not the most frequent), so on a day with such a line the pair used is likelier to
pass than a pair fixed beforehand. The pass rates of Section 8 are for the ranking's first two
lines on stored snapshots; the pair used may be a lower-ranked one and has its own predicted pass
rate (Section 11). A selected line with an unreliable look makes Stage 1 run in its recorded form
and leaves Stage 2 without a verdict (R9).
Reason: attack F10 (the draft said only that stages are sent more often, not that the check also
raises the chance of a PASS once a stage is sent, nor that round 2 is a second attempt); numbers,
[21] (the binomial table, computed; recomputed for this section by the documents' builder). The
design wrote the first figure as 0.99995; the exact value is 0.999945 (199,989/200,000), and the
documents quote that (correction of 12 December 2026, 19.6).

**R21. Known limits to add** (`DECISIONS.md`, part C; the pre-registration, Section 12). The check
does not catch a line whose only fault is that an idle qubit is disturbed while its neighbour is
looked at: in round 1 the broken line B passed every most-frequent test, most narrowly by 349
runs to 326 (`s0_mcm_flip_1`) and by 354 to 327 (`s0_mcm_prep1_1`), with a smallest share of the
certain outcome of 0.349, and failed only on the readout limit. In the review's simulation (12
December 2026; not a stored study of the package) a bit flip of q0 after q1's look at a rate of
0.05 cut Stage 1's pass rate to between 0.27 and 0.64, and at 0.10 to about 0. In that simulation
the fault lowered Stage 1's pass rate on every snapshot and never raised it; but at a rate of 0.05
Stage 1 still passed 27 to 64 times in a hundred, so a PASS does not show that the selected lines
were free of it. A threshold on the share of the certain outcome was examined and not adopted (M2). No Stage
0 circuit uses the q1 – q2 coupler, which Stage 1's recorded form uses (true in round 1). No Stage
0 circuit looks at q0 and q1 at the same moment, which Stage 2's arms M and T do. A selected line can
change between the check and the later stages (up to 7 days; R14 reports the gap). The rate at which
lines fail the check on this device is not known (round 1, on ibm_marrakesh: one line of two). The
processor-time charge of Stages 1 and 2 has not been measured (Stage 0: 12 s for 32,000 shots). The
pre-registration's Section 12 is rewritten: the runner has contacted the service once (round 1's
Stage 0). `DECISIONS.md`, part C, item L1 (the adoption date and the job list): closed for round 2
by R15.
Reason: numbers N2 (a line whose idle q1 is flipped while q0 is looked at passes (a) and (b) for
any flip rate up to 0.4; a flip of q0 after q1's look pushes Stage 1 toward FAIL); analyst, "what
a witness must catch" [5] and [6] (the two circuits Stage 0 lacks); analyst [8] (the gap between the check and the later stages).

### 19.2 Build constraints (BC1 to BC8)

Each comes from a measured finding of the reviews.

**BC1. Five frozen files.** `code/su3models.py`, `code/su3circuits.py`, `code/su3predict.py`,
`code/su3manifest.py` and `code/su3quantities.py` stay byte-identical to commit 2300201 (every
prediction file stores their sha256 and the hash of the whole of `su3manifest.PARAMS`).
`predictions/` stays byte-identical. `verify.sh` gets a step "frozen":
`git diff --quiet 2300201 -- predictions` and those five files. Consequences: the number six, the
labels, the check, the tie rule and the selection live in `run_su3.py` and `su3analysis.py` (and
`su3isa.py` for the ranking); never in `su3manifest.py` or `su3quantities.py`. The parameter file
will still carry PARAMS' name "... round 1", `placement.layouts_per_stage` 2 and Stage 0's
`per_logical_circuit` 2000: the parameter file gets a separate `round2` block (number of
candidates, the labels in order, the check, the selection, the minimum of 2, the fixed start of the
job list, round 1's job and verdict), and Section 11 of the pre-registration says that those three
PARAMS entries describe round 1's two-line layout and are superseded for Stage 0 by that block;
`layouts_per_stage: 2` still holds for Stages 1 and 2.
Reason: attack F1 and build plan B1 (every prediction file carries the sha256 of the five whole
files; a changed byte in any of them, a comment included, changes every prediction file; measured
for `su3manifest.py`).

**BC2. Stored studies unchanged.** `su3isa.rank_lines` keeps its keys `best`, `second` and `lines`
(two lines) and adds `candidates` (the greedy disjoint rows in rank order, as many as asked).
`code/su3rehearse.py` and `code/su3passrates.py` are not edited (su3passrates' text "round 1"
stays: `tables.txt` is compared byte for byte). `su3isa.LAYOUT_LABELS` may be widened to six letters
(zip over two lines is unchanged). `su3devicecheck` takes an explicit pair of candidate labels
where it needs two lines. New study code goes into new files. `verify.sh` checks
`git diff --quiet 2300201 -- rehearsal/` for the stored files of round 1.
Reason: build plan B2 (every stored study takes its two lines from `rank_lines()['lines']`).

**BC3. The Stage 0 rule in su3analysis.** `_stage0_result` stays unchanged (the stored study's
cross-check and old tests use it). A candidate rule is added beside it, used when the parameters
carry the pinned candidates (labels in pinned order with their pinned physical qubits). It (1)
checks the data set (R7); (2) makes "decodes" strict (R6: a tie is not a decode; fewer runs than
sent is not a decode), for all sixteen circuits, on a copy; (3) runs round 1's `_stage0_result` on
each candidate alone (one layout expected) and takes its verdict as "passes the check": no second
copy of the thresholds; (4) selected = the first two passing candidates in pinned order; (5) when
two are selected, runs round 1's `_stage0_result` on those two and takes its consequences (R9); (6)
verdict PASS when two are selected, else FAIL. The result keeps round 1's keys and adds: the
candidates' table (pinned order; label, physical qubits, passes, reasons, per-line rule outputs,
repeat agreements, known-answer result, shares), `n_candidates`, `n_passed`, `selected_lines`
(pinned order; empty when fewer than two pass). The consequences record includes `selected_lines`,
so that the runner's re-derivation compares it. The runner always passes the candidates for a Stage
0 analysis, validation and re-derivation, taken from the pinned export, and refuses a Stage 0
analysis without them. Bootstrap, where it draws per layout, follows the pinned order.
Reason: build plan B3 (round 1's rule cannot be replaced in place; a silent fall back to it would
be the worst outcome); attack F4, F7 and F13.

**BC4. Layout names in the runner.** Every place that names layouts takes them from one of two
lists: the pinned candidates (the export, the calibration at the export and at Stage 0, Stage 0's
pubs, counts and headers) or the recorded selection (Stages 1 and 2: pubs, counts, calibration at
submission, confirmation screen, headers, status). The reviews list the sites at commit 2300201
(design, BC4; build plan, answer 1); every one is to be accounted for, and the list may be
incomplete. Known traps: `store_counts` reads `layouts['A']` (a crash when A is not selected);
`counts_from_result` builds one layout per `LAYOUTS` label (a Stage 1 file with six layouts reads NO
VERDICT); `calibration_snapshot` takes lines A and B (a silent wrong record). A workable shape: a
job's `lines` field stays the whole pinned pool, so round 1's checks on it stay quiet; the lines a
job ran on are the labels of its recorded pubs; new checks compare pub labels (Stage 0: all six;
Stage 1: the recorded selection; Stage 2: Stage 1's).
Reason: attack F5 and build plan B4 (crashes after a paid job, and one silent wrong record).

**BC5. Text couplings.** `run_su3._RESULT_HEAD` must equal the first line of
`su3analysis.format_result`. "round 1" becomes "round 2" only in `run_su3.py` and in
`su3analysis.format_result`, together.
Reason: build plan B12.

**BC6. Exports used as fixtures.** `isa/fake_marrakesh`, `isa/fake_kingston` and `isa/fake_aachen`
are exported again with six lines in the same change that makes the export take six lines (the A
and B files stay byte-identical to today's when the idle delay is equal: measured on
FakeMarrakesh).
Reason: build plan B13 and B14.

**BC7. The independent export check.** `checks/export_independent.py` holds the number six and the
labels as its own constants (it must not take them from the index it checks), checks that no qubit
is shared between any two of the six lines (pairwise), and compares every candidate's operations
with A's. The planted-file test uses a label beyond F.
Reason: build plan B10.

**BC8. The clock in tests.** DRAFTED becomes 2026-12-13 and the job-list start is
2026-12-13T00:00:00Z, while the build runs on 12 December UTC. No test may depend on today's date
being on or after 13 December: tests set the clock or the constant themselves. The production
constants stay as written here.
Reason: R15; `DECISIONS.md`, L15 (tests that depended on the time of day).

The design's remaining build constraints concern the build itself (nothing contacts IBM; where the
build happens and that it is never pushed; its size, about 250 to 350 changed lines in the runner
and a test suite planned at about 45 minutes; in the full runs of `verify.sh` recorded, the test
files took from 3,329 s (RUN-1, 17 test files) to 10,167 s (the full run of attack round 1), and on
the corrected test files (the tree of 389f101) 5,304 s (Joey's second run, 389f101) and 5,383 s
(run V, 1a48dc2), `README_RUN.md`, step 2, and 19.6) and are not repeated here.

### 19.3 The parameter block of round 2

Round 1's block, with the two lines "line A / line B" replaced by six lines "line A (x, y, z): ..."
to "line F (x, y, z): ..." in rank order, "lines chosen by: ranking", and seven new lines. The
runner (`run_su3.ROUND2_BLOCK_HEAD` and `ROUND2_BLOCK_RULES`) writes them in this wording and in
these places; the first lines of the draft's block read:

    BEGIN PARAMETER BLOCK
    round: 2
    round 1: Stage 0 FAIL (as pre-registered), job dcemp4torb1c738u539g, 2026-12-12; Stages 1 and 2 not sent
    backend: none (draft)
    line A (x, y, z): none (draft)
    ...
    line F (x, y, z): none (draft)
    lines chosen by: none (draft)
    candidate lines checked at Stage 0: 6
    check of a line: round 1's Stage 0 rule on that line alone (a tie is not a most frequent outcome)
    Stage 0 passes when at least this many candidates pass the check: 2
    lines of Stages 1 and 2: the first two candidates in the order above that pass the check
    the account's job list is read from: 2026-12-13T00:00:00Z

and then round 1's lines from "tau1: 0.050" to "END PARAMETER BLOCK", unchanged. With an export
the backend, the six lines (x, y, z each) and "lines chosen by: ranking" (or "by hand (a
deviation)") take the places of "none (draft)". "shots per line, Stage 0: 1000" and the two day
limits (14 and 7) stay as they are.

### 19.4 Documents of round 2

The pre-registration of round 2 (`preregistration/PREREGISTRATION_su3_round2.md`) was made from
round 1's adopted text and its draft form; every rule above stands in it in plain words, in the
section where a reader of round 1's text would look. `DECISIONS.md` has a part D (round 2) and
part C brought up to date. `README_RUN.md` holds Joey's steps for round 2; `README.md` states the
relation to round 1. Where a document depends on a fact not yet known when it was written (an exact
message of the runner, a figure of a study not yet run, the facts of the build and of its checks),
it holds a marked place: two opening square brackets, capital words saying that the place must be
filled before the text is adopted, a colon, what is missing, and two closing square brackets
(`run_su3.FILL_TOKEN_WORDS` holds the words). A text that still holds such a place is not ready to
adopt. The runner's gate refuses an adopted pre-registration that still holds one, and, once the
pre-registration is adopted, also reads `SPEC.md`, `DECISIONS.md`, `README_RUN.md` and `README.md`
for one, whatever the case of its words (19.6, stages RUN-3b and FIX-B). After the build, only the
pre-registration holds such places, for what only adoption can fill.

### 19.5 What this is

A design written by AI agents on the day of round 1's FAIL, reviewed by three more AI agents and
built by further AI agents of the same kind. Every earlier build of this package had faults found
in it by later checks. The locks and labels remain an aid for a careful user, not a guarantee. No
person has reviewed the code; no physicist has reviewed any of it.

### 19.6 The build so far (recorded 12 to 16 December 2026)

The build ran in clones on Joey's laptop, offline, by AI agents of the same kind as the designers.
The agents worked in clones in the home folder (ext4, a path without spaces) and, as agents, had no
terminal. The reports of the build stages, and some later reports, say that TMPDIR named a scratch
folder beside the clone, and the logs of the agents' full runs show the tests' folders there; the
other reports do not say how it was set. The main session's three full runs of `verify.sh` before
Joey's first run had TMPDIR set to a scratch folder beside the clone. Before Joey's first run, of 15
December 2026, no run of `verify.sh` or of a test file was made in the package's own folder on the
Seagate (ntfs3, a path with spaces; the folder was made that day), with temporary folders in /tmp
(tmpfs), as `README_RUN.md`, step 2, has Joey run it, and none had the runner write its records on
the Seagate. What was tried on the Seagate after Joey's first run, of 15 December 2026, is in the
last bullets of this subsection. No stage contacted IBM. The build repository was never pushed and
has no remote. The commit hashes named in this subsection are those of that repository, and they are
not in the history that the package is handed over with (2300201 and 5c5a290 excepted: those two are
commits of that history): there the build stands as three commits after round 1's results commit
2300201: one of moves only (round 1's record into `round1_record/`), one with all the rest as it was
first handed over (5c5a290), and the third commit (389f101), with the correction made after Joey's
first run of 15 December 2026 (the last bullets of this subsection). The changes made to the
documents after Joey's second run are committed with the adoption of the pre-registration. Those
three commits carry Joey's name, with Claude named as co-author; the first holds round 1's record
moved unchanged, and what the second and the third add was written by the AI agents this subsection
describes and by the main session. Each stage below was written by one agent; where another agent
checked it independently, that is said, with what it
found. Times are measured on that laptop on stored snapshots. The dates given below for the stages,
attacks and checks of the build are those of the laptop's clock (Pacific time) unless they are
marked UTC; from the stage FIX-DOCS on, both are given where they differ. Before attack round 1
(below), the stages RUN-1, RUN-2b, STUDY, RUN-3a and RUN-3b had no independent check of their own;
ANA, DOC and RUN-2a had one each; attack round 1 then checked the whole build at 20644a6.

* **Moves (71f2def).** The main session moved round 1's record into `round1_record/`, in one
  commit of moves only.
* **RUN-1 (8c95a64).** Round 2's file names and constants (DRAFTED 2026-12-13; the job list read
  from 2026-12-13T00:00:00Z); six candidate lines in the ranking, the export, `lines.json`, the
  parameter block and the parameter file's `round2` block; `checks/export_independent.py` for six
  lines; the stored exports `isa/fake_*` made again with six lines (the files of lines A and B
  unchanged); the `verify.sh` steps round1-record, frozen and studies; a first draft of the
  pre-registration copied from round 1's text. A full `verify.sh` ended OK. What it did beyond the
  letter of the rules: `su3isa.export_stage` takes two to six lines (the runner's export takes
  exactly six); the calibration of the eighteen candidate qubits is stored at `lines`, not at the
  export; a test hook sets the date (BC8). No independent check of this stage alone was made.
* **ANA (8829e6a, then f026d0b, in its own clone; applied in 9a541ca).** The candidate rule of BC3
  in `su3analysis.py`. Its independent check found one major fault and four minor ones: the title
  of a result had been changed to "round 2" in `su3analysis` alone, which broke the coupling of
  BC5 with the runner and changed round 1's text; the wording when the data set is not the six
  pinned lines; a number of runs sent that was not checked; a docstring and the shape of a record.
  Its checker also compared the rule with a rule of its own on 5,400 random data sets, with no
  disagreement. A fixer fixed all five; the title went back to round 1's words until RUN-2.
* **DOC (05aa420, then d78cbb3, in its own clone).** The pre-registration, this section 19,
  `DECISIONS.md` part D, `README_RUN.md` and `README.md`, written before the code existed. Its
  independent check found one blocker (a sentence that suggested a person had read the code),
  three major faults (a test of the R20 table named that did not exist; `README_RUN.md` skipped the
  last look at the job list after a Stage 0 FAIL; `README.md` let round 1's last review pass seem
  to cover round 2) and smaller ones. A fixer applied fourteen of the findings.
* **RUN-2a (4176e61).** Stage 0 on six candidates: the pubs, the counts from the pubs, the
  validation with the selection, the re-derivation, the whole-round check of R13, R10 at fetch, the
  round 2 label and heads. Its independent check was cut short before its long test runs ended,
  so it confirmed no test result. By reading and by probes it found no way to a favourable
  verdict, label or selection, and six smaller points: the candidates' qubits were taken from the
  job record and not from the pinned export; a Stage 0 result refused at fetch had no result
  files; `validate` printed a newly computed selection before saying that the stored record
  stands; the time left was printed with too few digits at the limit; the selections (A, C) and
  (C, D) had no whole-path test; R12 was not yet built.
* **RUN-2b (58117dc).** Stages 1 and 2 on the recorded selection only, R12's locks and deviations,
  R14's gap and R17's readout lines; the six points of RUN-2a's check fixed, each with a test. A
  full `verify.sh` ended OK (the test files took 4,557 s of it). No independent check of this
  stage alone was made.
* **STUDY (d3e7ffa, in its own clone; brought in unchanged at RUN-3a).** The study of the check
  (`code/su3checkstudy.py`, `rehearsal/checkstudy/`) and the test of R20's table
  (`tests/test_checkstudy.py`, `test_r20_table_exact`). No independent check of it alone was made.
* **RUN-3a (193a820).** The rehearsal-only option `--fault`, the stored whole-path rehearsal
  (`code/su3faultpath.py`, `rehearsal/faultpath/`), `predict-passrate` for the fifteen pairs, and
  the `verify.sh` steps check-study and fault-path. One test failed in its full run of
  `test_runner_guards.py` (a test built its own arguments without the new option); the test was
  fixed and passed alone. The full `verify.sh` was left to RUN-3b. No independent check of this
  stage alone was made.
* **RUN-3b (7e06d68, then 20644a6).** The documents of DOC brought in, filled where stored files
  allowed, and made to agree with the code; one code change beyond its brief (the gate refuses an
  adopted text that still holds a place marked to be filled before adoption, with a test). A full
  `verify.sh` on 7e06d68 ended OK in 97 minutes. No independent check of this stage alone, or of
  the documents as brought in, was made.
* **Attack round 1 (13 December 2026, on 20644a6).** Seven AI agents of the same kind, each in its
  own clone, each with one lens: the rule of the check and the selection (rule); the runner's
  locks, labels and job records (locks); `verify.sh`, the pins, the choice of lines and the stored
  studies (verify); the documents against the code and the stored files (docs); full runs of
  `verify.sh`, of `su3faultpath.py verify --full` and of thirteen whole-path rehearsals (fullrun);
  `README_RUN.md` followed step by step with a stand-in for the service (walk); and round 2's
  Stages 1 and 2 against round 1's code (diff). They reported 41 findings: no blocker, 4 major, 24
  minor and 13 notes (rule 3, locks 5, verify 8, docs 9, fullrun 5, walk 8, diff 3). The four major
  ones: a job that had returned results could be moved by hand in the session file into the list
  of jobs that ended without results, which freed its stage, and the stage sent again read "as
  pre-registered" (locks/L1); six lines given by hand that equalled the ranking's six were
  recorded as chosen by the ranking even when one of them was a line the ranking puts last
  (verify/F1); no record of the looks at the ranking was kept before adoption, so Section 11 could
  not be checked against one (walk/W1); and the pre-registration and `DECISIONS.md` said that an
  idle-neighbour fault leads to a FAIL, never to a favourable label, while their own figures gave
  Stage 1 a pass rate of 0.27 to 0.64 with that fault (docs/D1). What held, as the attackers
  reported it: 1,296 Stage 1 and
  Stage 2 analyses were identical between round 1's code and round 2's; the jobs sent on two lines
  were identical to round 1's; the frozen files, the predictions and round 1's stored studies were
  byte-identical; the check of a line and the selection gave no wrong PASS, pair or order on 200
  constructed and 600 random data sets; the full `verify.sh` ended OK in the one run an attacker
  took to the end (190 minutes on a busy laptop; another attacker ran every step but the test
  files, all OK; a third attacker's full run had not ended); the fault rehearsal was reproduced
  byte for byte by two attackers. (Two earlier starts of this attack round were stopped before
  any attacker reported; their folders hold the logs of three more full runs of `verify.sh` that
  ended OK and of three more reproductions of the rehearsal, all on 20644a6.) One finding did not hold
  as stated: fullrun/F1 said that the simulator's local mode reads one Stage 1 number
  (`s1_g100_Ustep_n04:A`) far below its prediction. A separate investigation of 13 December 2026
  (not a stored study of the package; its text is kept with the build's records outside the
  package) found the cause in the fixed default seed of the rehearsals (every rehearsal with the same
  `--seed` repeats the same draws for the circuit in the same place of a job); with seven other
  seeds the number lay between -0.047 and +0.012 from its prediction, and its expected value in
  local mode was about 0.002 nearer the prediction than in the model of the pass rates (computed).
  Its conclusion that a rehearsal's Stage 1 and Stage 2 verdicts are no evidence about pass rates
  stood, for that reason. The main session judged every finding (fix groups A, B and C) and added
  an addendum after the investigation. Four notes were judged to need no change: the idle delay
  of the I arms depends on all six candidates, as R4 says (diff/N1); the reported bootstrap
  spreads follow the storage order, as in round 1 (diff/N2); no case was found in which round 2
  passes a line that round 1's rule fails (diff/N3); a rehearsal's Stage 2 readout lines repeat
  Stage 1's (fullrun/F5).
* **FIX-A (323c18d).** Group A, the runner's jobs, records, locks and messages (A1 to A15), with
  ten new tests that, by its own report, failed on the code before it. Not done: the third part of A1 (to read, at
  each look at the account's job list, the status of an ended job and treat any status other than
  ERROR, FAILED or CANCELLED as a deviation), because in qiskit-ibm-runtime 0.51.0 that list does
  not carry a job's status and reading it would need a new call to the service for each job. Not
  done either: the fuller form of A2 (to record a hand-recorded job's result as refused when its
  creation time lies in the marker's window), because it cannot be done without guessing; the
  refusal of `resolve-pending --none` was built instead, at every stage. A4 was built stricter
  than stated (the pubs must also be in the order sent). Two honest paths were closed in the
  unfavourable direction: a job of other work recorded by mistake with `resolve-pending --id` now
  leaves its stage unsendable in that folder, and a result that `fetch` refuses at any stage is
  not fetched again.
* **FIX-B (5b13c5d).** Group B, lines, looks, the gate, `verify.sh` and the studies (B1 to B10),
  with new tests that, by its own report, failed on FIX-A's code; both stored studies made again with their own
  commands. B2 was built stricter than stated (a refused ranking is a look too; the looks made
  before adoption must be committed). The documents were left to the next stage.
* **FIX-DOCS (c44b4c0, then 92670f5; 13 December 2026 in Pacific time, 14 December UTC).** The
  fourth limit of `code/su3faultpath.py` rewritten after the investigation (the verdicts of a
  rehearsal are one seeded draw; the same scored number is the worst in both scenarios), its check
  made to follow it, and the stored summary made again; group C of the judgement in the documents;
  the new behaviours of FIX-A and FIX-B written where their rules stand. The stage was stopped
  before it wrote a report and before it ran the full `verify.sh`; what it did is known from its
  two commits.
* **The checks of the fixes.** When FIX-DOCS was committed, no independent check of FIX-A, FIX-B
  or FIX-DOCS had reported: a first check of FIX-A and one of FIX-B were stopped before they
  reported. A second round of checks was then made on 92670f5; what it found and what was fixed
  after it is recorded below.
* **The stopped first checks (13 December 2026 in Pacific time, 14 December UTC).** One
  check of FIX-A and one of FIX-B were started and were stopped by a usage limit before either
  reported. No finding of theirs is counted here; their probes are kept with the build's records
  outside the package.
* **Check round 2 (15 December 2026, in UTC and in Pacific time alike; on 92670f5).** Three AI
  agents of the same kind, each in its own clones: one for the runner's fixes of FIX-A (a), one
  for FIX-B and the one code change of FIX-DOCS (b), one for the documents as they stood after
  FIX-DOCS (docs). They reported 37 findings: no blocker, 3 major, 25 minor and 9 notes (a 12, b
  12, docs 13). By their reports, no checker found a way to a wrong PASS, a wrong "as
  pre-registered", a wrongly chosen line or an opened lock on a path that uses the runner's
  commands as `README_RUN.md` gives them. The three major findings: a further attempt in a second
  folder read "as pre-registered" at all three stages once the first folder's session file had
  been marked by hand as a rehearsal (a/A1-second-folder); the deviations of the Stage 0
  validation are not worked out again before Stages 1 and 2, so a list emptied by hand keeps them
  off those stages (a/A5-deviations-not-rederived); and this subsection said that FIX-DOCS had
  run the full `verify.sh` and that its fixes were being checked, when neither was so
  (docs/D-1). The first two need a deliberate edit of the session file, which git does not keep,
  and were so before the fixes as well. What held, as the checkers reported it: every finding of
  attack round 1 that they ran again came back on 20644a6 and was gone on 92670f5; a clean round
  sent the same circuits, shots and options and stored the same results before and after the
  fixes (the request bodies differed by a few bytes, the automatic names of the circuits); 25 of
  25 single removals of a fix of FIX-A, and 32 of 36 of a fix of FIX-B or FIX-DOCS, made the
  matching test fail; the ranking on the four stored snapshots, the stored exports, the parameter
  block and the table of `predict-passrate` (35,067 numbers) were the same before and after;
  `README_RUN.md`, steps 3 to 14, was walked twice with a stand-in for the service, and every
  quoted screen and message was what the runner printed, four small differences apart; group C
  of the first judgement stood in the documents, round 1's cautions stood word for word, and
  every number in a changed paragraph was recomputed or traced. Beside the checks, the main
  session ran the full `verify.sh` on 92670f5 in a clean clone in the home folder, with TMPDIR
  set to a scratch folder beside it and no terminal attached: started at 10:23 UTC on 15
  December 2026, it ended OK after 3 h 17 min 46 s (the test files took 10,111 s of it), while
  other agent work ran on the laptop, from about 11:59 UTC the two code fixers named below.
* **The judgement of check round 2 (the main session, 15 December 2026 UTC).** Its rules, in
  short: (1) anything that can give a wrongly favourable verdict, label, selection or opened lock
  on a path that uses the runner's commands as given is fixed (none was found); (2) a dead end,
  or a result that cannot be put right, after a paid job from an honest accident is fixed; (3) a
  sentence that says more than the code does is made true, by the code where that is small and
  cannot refuse or relabel an honest run, otherwise by the sentence; (4) a path that needs a
  deliberate edit of the session file by hand is closed only where the change cannot touch an
  honest run, and is otherwise named as a limit; (5) no new refusal is added that could stop
  Stage 1 or Stage 2 after a paid Stage 0 on an honest path. It sorted the findings into a group
  for the runner (R1 to R12), a group for `verify.sh` and the fault rehearsal (X1 to X7), a group
  for the documents (D), and eight points left without a change of code (N1 to N8).
* **FIX-RUN (d11f28f in the build repository; 15 December 2026, in UTC and in Pacific time
  alike).** Group R, in `code/run_su3.py`, with eleven new cases in `tests/test_runner_guards.py`
  (130 cases in all) and one changed assertion in `tests/test_runner_offline.py`. The behaviours
  it changed are listed at the end of this subsection. By the fixer's own report: each finding
  was reproduced with the checker's probe on 92670f5 and was gone afterwards; each new case
  failed with its fix taken out (27 single removals); the whole of `tests/test_runner_guards.py`
  ran once to the end after the last change, with 130 passed; five older cases were adapted to
  the new rules. Where it departed from the judgement, or found it not to hold: R7's rule was
  judged to come only before a paid job, because looks can be made only before Stage 0 is sent
  from a folder. That is so within one folder. A look made from another folder under
  `hardware_run/` after a Stage 0 job was sent also stops Stages 1 and 2 of the first folder
  until its record is committed, and one commit lifts it; if that record is lost before it is
  committed, no command lifts the refusal (`DECISIONS.md`, part C, L29). R1's new case can show
  the labels of the second folder only with the gate's new check set aside in memory, because
  the gate now refuses every submission in that state. R4's comparison sets the time of the look
  aside, since that time moves with every look. R11's note depends on the file it is written
  into. A record that names no export is not refused by R3 (nothing could be restored for it) and
  keeps its deviation.
* **FIX-AUX (937f73c in the build repository; the same day).** Group X: `verify.sh`,
  `code/su3faultpath.py`, the stored summary of the fault rehearsal, `tests/test_round2.py` (7
  cases, as before) and `tests/test_faultpath.py` (10 cases, one new). The stored summary was
  made again with `code/su3faultpath.py run`; against the stored files of 92670f5 only the last
  sentence of the fourth limit differs, one line in each of the two files (read from the diff of
  the two commits). By the fixer's own report: each finding was reproduced on 92670f5 first, and
  31 of 31 single removals of a fix made the matching test fail. Beyond the judgement's list it
  added four more ties between the stored fields of a stage (X4), counted anything named
  `__pycache__` and a search that fails as reasons to stop (X2), and added to the line about a
  replace ref the command that removes it (X1).
* **FIX-DOCS of check round 2 (this text; 15 December 2026, in UTC and in Pacific time alike).**
  The two commits above were brought into the build repository one after the other, the parameter
  file and the quoted sha256 line were written again (d1773bd), and group D of the judgement was
  applied in the documents, with every changed behaviour written where its rule stands. After
  the merge and the new pins this stage ran `tests/test_hashes.py` (4 passed),
  `tests/test_round2.py` (7 passed), `tests/test_faultpath.py` (10 passed) and the `verify.sh`
  steps evidence, pins, frozen, studies, round1-record and fault-path (each ended ok; fault-path
  in 206 s, with the stored summary the same as re-derived). After the documents were changed it
  ran `tests/test_hashes.py`, `tests/test_round2.py` and the first five of those steps once
  more, with the same results, and `check-prereg` on the draft, which named the two problems a
  draft must have. It also ran one probe of its own with the tests' stand-in for the service:
  after a Stage 0 job of one folder, `lines --backend --workdir` for another folder still ran,
  the gate then refused Stage 1 of the first folder, and the two git commands that the command
  had printed lifted the refusal (`DECISIONS.md`, part C, L29). It did not run the full
  `verify.sh` or the other test files; of `tests/test_runner_guards.py` it ran six single cases
  (all passed, by its report).
* **What check round 2 left without a change of code, and why (N1 to N8).** N1: Stages 1 and 2
  take the deviations they carry from the Stage 0 validation record in the session file, and a
  list emptied there by hand is not noticed. Closing it meant either a new refusal after a paid
  Stage 0 (rule 5) or a change to how every Stage 1 and Stage 2 result carries its lines, days
  before the run, for the sake of a deliberate edit (rule 4); it is named as a limit. N2: the
  check of a returned result reads six fields of a record and three kinds of file. The further
  fields a checker named (the usage, the metrics) may also stand in the record of a job that
  ended without results at the real service, which the stand-in cannot show, so counting them
  could close the honest path of a job that ended in ERROR. N3: a Stage 0 in a second folder,
  after a Stage 0 whose FAIL was analysed and never validated, is already labelled "NOT as
  pre-registered"; the further line "round 2 ended at Stage 0" stays tied to a validation or a
  refused result, and the documents say so. N4: a job record that itself claims dropped arms
  passes the check of its list of circuits with fewer entries; it needs a record edited by hand
  and a job that returned another number of results than the runner's own job does, and the
  checker found no way to a clean label through it. N5: what is left after A2 and A3 of attack
  round 1 is what the first judgement accepted; the decision is put before Joey (`DECISIONS.md`,
  part D). N6: the gate does not find a place to fill whose words are broken up by markup or by
  a mark at the start of a wrapped line; none of the four places of the pre-registration has
  such a form. N7: the records of the looks are made with a hard link; a test of the main
  session on 15 December 2026 on the Seagate drive (ntfs3) found that a hard link is made there
  and that a name that exists is refused, which is all the runner needs. N8: a line given by
  hand that is not a coupled line ends in a traceback, and a readout error below zero is taken
  as a number; neither occurs on the owner's path (the ranking chooses the lines; a calibration
  holds no negative error).
* **The main session after the three fix stages (15 December 2026 UTC).** It read the three
  fixers' reports and the changes to the pre-registration, and it decided the points the fixers
  had left open. Left as built, with its reasons in `DECISIONS.md`, part C, L29: a look made
  from another folder after a Stage 0 job was sent stops Stages 1 and 2 of the first folder
  until its record is committed. Left as it is, and named in L30: the gate does not require the
  export folder to be committed, and a result that `fetch` refuses while the export cannot be
  read back keeps that line among its deviations. Left as they are, and known: the gate's older
  message for a look made before adoption and changed afterwards still ends "commit it with the
  pre-registration", where `git checkout` is what puts the record back; the refusal "already
  holds an export; a pinned export is never rewritten (move it away first if it was never
  pinned)" prints the folder's full path, and its bracket does not name the case of a pinned
  export that is moved away before a new export (R15); and a stored summary of the fault
  rehearsal that lacks a field ends `code/su3faultpath.py verify` in a Python error with exit
  status 1, not in a plain line. In the same commit as this bullet it changed the texts in four
  places itself: the sentences above on the commit hashes of the build repository were added;
  the correction of R18 (i) below was added; the opening paragraph of `DECISIONS.md` now names
  the limits added on 13 and 15 December; and in the pre-registration the investigation's date
  is marked as Pacific time (twice) and the main session is said to be a Claude session. No code
  and no test changed in that commit, and no agent had checked it when it was made.
* **The last look (15 December 2026, in UTC and in Pacific time alike; on 175d093).** Four
  Claude AI agents, each in its own clones: one for the runner's fixes (run), one that walked
  `README_RUN.md` with a stand-in for the service (walk), one for the self-check script and the
  fault rehearsal (aux), one for the documents against the code (docs). They reported 21
  findings (run 4, walk 6, aux 4, docs 7): no blocker and no major; by class, none favourable,
  one dead end (minor), 12 false sentences (10 minor, 2 notes) and 8 other notes. What held, as
  the checkers reported it: no way was found to a wrongly favourable verdict, label, selection
  or opened lock; R2's narrowed refusal still refused every state in which a Stage 0 job was or
  may have been sent, among 33 states tried by the checker's count (the honest records of a
  submission that created no job went on, as they should); a clean round sent the same circuits, shots and options before and after the
  fixes; 7 of 7 and 10 of 10 single removals of a fix made the matching test fail;
  `README_RUN.md`, steps 3 to 14, and 41 cases were walked, the path after a refused Stage 0
  request in both orders and with a new ranking that gave other lines, ending in Stages 0 to 2
  that read "as pre-registered" with no deviation; L29 and L30 behaved as `DECISIONS.md` says;
  `code/su3faultpath.py verify --full` on the merged code ended with exit status 0 and
  "same as re-derived (every scenario, every stage)" in 1,403 s; 179 plants in the stored summary
  were run through that check without `--full`; the pins agreed. What they did not cover, as
  they said: the launcher's own checks of the environment (the walk ran the commands in-process);
  the warning rows of the confirmation screen; and Sections 4 to 9 of the pre-registration, which
  the documents' checker did not read line by line, since they had not changed since 92670f5
  except two paragraphs of Section 8.
* **After the last look (15 December 2026 UTC).** The main session's judgement had the dead end
  and the false sentences fixed, and six notes of class other taken anyway, each one true
  sentence in a document; it decided that every fix of this round is made in the documents,
  with no code and no test changed: a change to the pinned runner after the last
  independent look would be checked by nobody else, and none of the runner's inexact messages
  changes a verdict, a label, a refusal or a lock. In one commit, made by the FIX-4 fixer (an AI
  agent; 1037331 in the build repository), the documents then said: that a job found near a
  refused, not-sent, cleared or ended Stage 0 submission, and recorded by no folder, stops a new
  export; what `check-prereg` shows of the export; that the first folder's advice to run `lines
  --backend` does not apply on the path after a refused Stage 0 request, and which refusal the
  fallback meets there; that `status` prints "nothing sent" above the line of a job that ended
  without results; what to do when a session file is lost after a job was sent (`README_RUN.md` and
  L1); that a look whose refusal ends "nothing was recorded" is still recorded; what the fault-path
  step without `--full` leaves unseen (Section 8); the dates of the stopped first checks and of L24,
  the two handover commits, the measured times of `verify.sh`, and the docs fixer's six single
  cases; L31's trust in the git program; that the parameter file does not pin `verify.sh`, the tests
  or `checks/thrown_away.py` with its data (Section 11); that a look after adoption does not choose
  the day of Stage 0; running `lines --backend` once in a new folder; and the output of the adoption
  commit. Left as they are, and known: (1) six messages of the runner say more than the code does,
  and none changes a result: the refusal of `export-isa --backend` words every orphan job as one
  "near a Stage 0 submission that was recorded as not sent"; the restore step of three messages says
  that `check-prereg` lists the files that differ from their committed versions; the gate's line
  "this folder records lines ... run bash su3.sh lines --backend ... in this folder" advises a
  command that is refused when the folder records a submission; `status` prints "Stage K: nothing
  sent" for a stage whose job ended without results, with the ended job on a line below; with the
  session file lost, the submit commands answer "no backend and lines are recorded in this folder
  ... run bash su3.sh lines --backend NAME first", `status` reads as if nothing had been sent and
  `check-prereg` can read READY; and a refusal of `lines --backend` with a pinned export in place
  ends "nothing was recorded" after the line that names the record of the look.
  (2) The help text inside `code/su3faultpath.py` (and a docstring of `tests/test_faultpath.py`)
  still names only the change of D as what its check without `--full` leaves unseen. (3) `usage
  --stage K` prints "it read None before" for a job whose usage was never read. (4) One adapted
  test asks the gate after the test's folders are cleared; the checker found that nothing caught
  before is let through. (5) `verify.sh` given only blank step names runs no step and ends "OK
  (only the steps: )" with exit status 0; a named step, an unknown name and the full run behave as
  documented. No code and no test changed in that commit, and no agent had checked it when it was
  made. A second agent then read this correction against the code. It found four sentences to
  change (two on a session file that is damaged and not lost, one on the fallback in the first
  folder of the path after a refused request, and the count of states in the bullet above) and one
  note on wording. The main session made those changes itself, in the commit after the correction,
  with one more phrase changed in the same sense in `README_RUN.md`; no agent checked that commit.
* **The final full runs (15 December 2026 UTC).** The main session made two full runs of
  `verify.sh`, each in a clone in the home folder, with HOME and TMPDIR set to a scratch folder
  beside the clone, with no terminal attached and the output written to a file. One ran on a commit
  with the tree of 175d093 (the code and tests of 567aaa3; only documents differ), from 15:09:23 to
  17:33:33: 2 h 24 min 10 s, of which the test files took 7,340 s and `tests/test_runner_guards.py`
  4,799.1 s. The other ran on 5c5a290, the package as first handed over (the tree of 567aaa3), from
  16:14:12 to 18:18:13: 2 h 04 min 01 s, 19 test files of which none failed, the test files 6,298 s,
  `tests/test_runner_guards.py` 4,674.1 s. Both ended OK. The two overlapped from 16:14 to 17:33,
  and other agent work ran on the laptop during parts of both. Neither was made on the Seagate, and
  neither had its temporary folders in /tmp.
* **Joey's first run, which failed (15 December 2026 UTC).** Joey ran `verify.sh` as
  `README_RUN.md`, step 2, gives it: from 18:58 UTC (the start that the laptop's process list showed
  when the main session read it at 20:20 UTC), in a terminal window, the package in its folder on
  the Seagate (ntfs3, a path with spaces), TMPDIR not set, so that the tests' folders lay in /tmp
  (tmpfs, held in memory, another drive). Its last line was `FAILED: tests/run_all.py`; no other
  step failed. The lines he
  copied show `test_round2: 5 passed, 2 failed`: `test_verify_round1_record` and
  `test_attack1_b4_b6_verify_compares_bytes_and_pins` stopped at their `git clone -q --local` of the
  package into the temporary folder, with exit status 128. The line that counts the failed test
  files read `run_all: 19 files, 1 failed: test_round2.py`, and the line of the tests step `===
  tests/run_all.py: FAILED (5298 s)`. The cause, as reproduced: with an explicit `--local`, git
  stops when it cannot make a hard link, and it cannot between two drives. The same clone command,
  tried by hand by the main session from a clone on the Seagate and from a clone in the home folder,
  each into /tmp, stopped with "Invalid cross-device link" and exit status 128, as in Joey's lines.
  No builder had met it: the main session's full runs had TMPDIR beside a clone in the home folder,
  and any run of an agent in which the cases of this test file that used `git clone --local` passed
  must have had its temporary folder on the clone's own drive (for the runs whose logs were not
  found, this is inferred from the cause, not recorded). The command of step 2 had not been run as
  step 2 gives it, in the package folder, by anyone before Joey ran it. That was the main session's
  omission. During his run the screen showed nothing new for a long stretch after the lines of
  `tests/test_round2.py`, since `tests/run_all.py` shows a file's lines only when the file has
  ended; Joey took that for a stall ("stalled here", in his words).
* **What was tried after it (15 and 16 December 2026 UTC; the main session and five agents).** The
  main session made five scratch clones of 5c5a290 on the Seagate and started each probe under a
  pseudo-terminal, so that standard input was a terminal. (B) The eighteen test files other than
  `tests/test_runner_guards.py`, each started as `tests/run_all.py` starts it, three at a time,
  their temporary folders in /tmp: seventeen passed, and `tests/test_round2.py` failed in the same
  two cases as in Joey's run. (R) `tests/test_round2.py` with the two lines changed, the same
  conditions: 7 passed, 0 failed. (G) `tests/test_runner_guards.py` alone, its temporary folders in
  /tmp: all 130 cases passed, from 22:48:36 UTC on 15 December to 00:13:23 UTC on 16 December
  (5,087 s), with the other probes and the agents running beside it; by the sum of the cases'
  printed times it was in `test_attack1_a1_a_result_never_frees_its_stage` at 00:00 UTC. (N) The
  same file with TMPDIR on the Seagate, so that every record the runner wrote in those cases was
  written on that drive, under a path with spaces: all 130 cases passed, from 22:57:20 UTC on 15
  December to 00:31:21 UTC on 16 December (5,641 s); by the same sum it was in
  `test_zzz_stage2_after_a_stage1_fail_and_a_second_attempt` at 00:00 UTC. (N2) With TMPDIR on the
  Seagate, one after the other: `test_runner_offline`, `test_fallback_stages`, `test_faultpath`,
  `test_round2` as handed over (there git can make its hard links), `test_hashes`, `test_isa`,
  `test_rehearse` and `test_thrown_away`, then `code/su3faultpath.py verify`: every one ended with
  exit status 0 (the first took 858 s, the last
  399 s). Four agents then read for faults of the same kind, with small experiments in scratch
  copies of their own, and a fifth tried to refute the one finding about the runner that was rated
  above a note, and reproduced it. What they reported: no printed or documented command breaks on
  the spaces in the folder's path, since no printed command holds that path; every file operation of
  the runner that was tried (the whole-file writes, the hard link that keeps a name from being taken
  twice, the renaming of a raw result, the mode of the session file, the symbolic-link checks, the
  git calls of the gate) gave the same on the Seagate as in /tmp and in the home folder, and the
  order of a folder's listing, which differs there, is relied on nowhere in the runner; apart from
  the two lines, the agent found nothing that needs the temporary folder on the package's drive in
  `verify.sh`, `tests/run_all.py` and the checks, which it read, or in the test files other than
  `tests/test_runner_guards.py` (left to the probes G and N), which it searched for links, renames,
  clones and temporary folders. Left as they are, and known: (1) every command the runner prints is
  relative to the package folder and does not name it, and round 1's folder beside this one has a
  `su3.sh` that accepts the same command names, so a printed command typed in round 1's folder acts
  there (`DECISIONS.md`, part C, L34); (2) the refusal for files that differ from those of the
  folder's first job puts their names without quotes into its restore command, and that command
  cannot remove an added file (unchanged since round 1); (3) what `verify.sh` needs: the package as
  a draft and as a git repository with its history, the three design-work files outside the package
  in Joey's folder unchanged where they lie, and no git configuration reached through
  XDG_CONFIG_HOME that sets `core.attributesFile` (`DECISIONS.md`, part C, L33); (4) an `export-isa`
  stopped part-way can leave the files of one stage newer than those of another, or a stage missing
  (`README_RUN.md`, step 6). What the agents did not cover, as they said, among other points: any
  command that contacts the service; a whole test file or `verify.sh` in full; a full export on the
  Seagate; a drive unplugged during a write; a real terminal as standard input; a run across 00:00
  UTC; Joey's own folder; and what the shell does with what is typed while `verify.sh` runs. The
  main session tried the last of these afterwards in a pseudo-terminal: a line typed while a command
  ran was run by the shell when the command ended.
* **The correction (15 and 16 December 2026 UTC: the two lines on 15 December, the documents
  finished on 16 December).** The two lines of `tests/test_round2.py` now read `git clone -q
  --no-hardlinks`, which copies the objects. Nothing under `code/` changed, nor `su3.sh`,
  `verify.sh`, the parameter file or the pre-registration. One agent corrected the documents on the
  main session's rulings (`README_RUN.md`: the paragraph on times above "Before any data", step 2,
  step 6 and "If something goes wrong"; `README.md`; 19.2, this subsection and the corrections below
  it; `DECISIONS.md`: part A, L15, L32 to L34 and part D), and the main session wrote these bullets.
  Two more agents then read the whole change, one against the records of the run and of the probes,
  one against the code. They found no fault in the two lines. In the documents they named 17 and 12
  points, several of them the same: sentences that said more than the records show, omissions and
  wording. Among them: the conditions of the builders' runs, which they found recorded only for the
  main session's three (the reports of the build stages, which name TMPDIR, were not among what
  they cited); a key that Joey was said to have
  pressed, which his lines do not show; an hour given for a silence that they found timed at 85 to
  91 minutes in two runs (on 92670f5 and probe G); and the dates of what ran across 00:00
  UTC. The main session changed those sentences itself, all but two that it kept: the start time of
  Joey's run, to which it added where the time comes from, and the sentence that counts three
  commits, which the third commit makes true. No agent checked that last pass. In the handed-over
  history the correction is a third commit, after 5c5a290.
* **Run V (16 December 2026 UTC).** The main session made the third commit (1a48dc2) and ran
  `verify.sh` in full on it, in a clone on the Seagate (`math/quantum-r2-check`), not in the package
  folder: started from the home folder with the command form of `README_RUN.md`, step 2, with
  TMPDIR not set (a temporary path that it printed lies in /tmp), by the main session's job script
  under `script`, not in a terminal window that a person used. It ran from 00:32:17 to 02:19:43 UTC
  (6,446 s): 19 test files of which none failed, the test files 5,383 s,
  `tests/test_runner_guards.py` 3,997.7 s; all seventeen steps `ok`; it ended OK, and afterwards
  `git status` listed no changed or new file in the clone (ignored files are not listed). No record
  found shows what else ran on the laptop during it. With its present 130 cases
  `tests/test_runner_guards.py` has been timed in six runs: 4,799.1 s and 4,674.1 s (the main
  session's two runs of 15 December), 5,087 s and 5,641 s (probes G and N, that file alone, from the
  start and end times), 3,997.7 s (run V), and 98 minutes by the FIX-RUN fixer's report (that file
  alone, after the last change of FIX-RUN, started at 04:39:53 by the laptop's clock on 15 December
  2026, "laptop shared"; its log holds `test_runner_guards: 130 passed, 0 failed` and ends
  `EXIT=0`, and the log file was last written at 06:18:55 by the laptop's clock on 15 December
  2026). The sentence of the correction that gave its silence as "78 to 91 minutes in the four
  runs where it was timed" named no runs; in this text it is replaced by these times.
* **The third commit made a second time (16 December 2026 UTC).** The main session moved Joey's
  folder to 1a48dc2 at 02:22:13 UTC. It then made the third commit again (389f101, 02:49:09 UTC),
  with the same files and the same parent (5c5a290); only the message differs. A check of the
  hand-over by AI agents and a check of the message's next draft had found sentences in the message
  that said more than the records show (on the temporary folders of earlier runs, on how long the
  screen stays still, on what had been sent), and a check of a later draft asked for a mention that
  run V was not a run in the round 2 folder. The new message rewords those sentences and adds that
  mention. It keeps the sentence "Nothing of round 2 has been sent to any processor.". The check
  of the hand-over could not check the earlier wording ("Nothing has been sent to any
  processor"); of the two readers of the next draft, one marked the new wording as saying more
  than the records show and the other as supported; the check of the later draft found it
  supported by the documents only. It also says that how the
  agents of the build set their temporary folders is not recorded; the opening of this subsection
  says what their reports do record. A commit message cannot be changed without making the commit
  again. The main session moved Joey's folder to 389f101 at 02:49:25 UTC and compared it byte for
  byte (4,130 files, no problem found). In his folder it then ran `tests/test_round2.py` and
  `tests/test_models.py` (02:49:33 to 02:49:55 UTC) and eleven short steps of `verify.sh` (02:49:55
  to 02:50:22 UTC); each ended with exit status 0. The tests step as a whole, the two export steps,
  passrates, check-study and fault-path were not run there.
* **Joey's second run (16 December 2026 UTC).** Joey ran `verify.sh` with the command that
  `README_RUN.md`, step 2, gives, on 389f101 in the package folder on the Seagate, in a terminal:
  from 03:22:57 UTC (the start that the process list showed when the main session read it at
  03:23:26 UTC). The names of the environment variables of the shell that started the run, read
  at 09:47:13 UTC, held no TMPDIR; TEMP and TMP were not among the names looked for, and the lines
  he copied show no temporary path. The lines he copied from
  its end begin at `== test_z3.py: ok (65.3 s)` and show `run_all: 19 files, 0 failed`, `===
  tests/run_all.py: ok (5304 s)`, all seventeen steps `ok` (their times add up to 6,357 s) and the
  paragraph that begins `OK:` and ends `all pass`; no line begins `FAILED`. With the seconds set
  aside they are the same, line for line, as run V's from its `== test_z3.py:` line on. The main
  session did not see the lines of the other eighteen test files (among them `tests/test_round2.py`
  and `tests/test_runner_guards.py`, with their times), the end time of the run, or what else ran on
  the laptop during it. Read at 09:41:50 UTC, his folder stood at 389f101 with no file outside
  `.git` changed since the run started; read at 09:42:02 UTC, the only entry under /tmp of this
  user changed since then was `claude-1000`, a folder of the Claude session, not one of
  `verify.sh`. The pre-registration's Section 13 gives the account of the build in short.
* **Step 5 and the backend (16 December 2026 UTC).** Joey ran step 5 as written, `lines
  --backend ibm_marrakesh`, in the package folder on 389f101, after 10:16:50 UTC (when step 4
  wrote the session file) and before 10:21:14 UTC (when he pasted its output); the time of the
  command itself is not recorded. It ended with the service library's traceback and the runner's
  line that begins `ERROR: qiskit.providers.exceptions.QiskitBackendNotFoundError: 'No backend
  matches the criteria.`, raised where the runner asks the service for the backend, before the
  plan line, the ranking and the record of a look: no look was recorded and no job was sent. The
  service's list of backends for the pinned instance held no `ibm_marrakesh`; why is not known.
  The runner's code was not changed. The main session showed Joey IBM's figures of that moment
  for `ibm_kingston` and `ibm_fez` and the Stage 1 pass rates of the stored snapshots,
  recommended `ibm_kingston` if two looks on IBM's site (what his instance lists, and his job list)
  came out clean, and offered the two names as answers. Joey chose the offered answer
  `ibm_kingston` (10:29:45 UTC), before any look at a ranking had been recorded in the round 2
  folder. `DECISIONS.md`, part D, gives the account.
* **Steps 5 to 7 (16 December 2026 UTC).** Joey ran step 5 with `ibm_kingston` twice; the runner
  recorded the looks at 10:33:11 and at 15:34:51 UTC. The export of the second look's six lines
  was recorded at 15:46:15 UTC, and the separately written check of the export
  (`checks/export_independent.py`) ended `export_independent ibm_kingston: PASS`. Step 7 wrote
  `parameters_su3_round2.json`, sha256
  ffcf5629f79c73d7efce9733b69b97bdc2d3cc97e060990846df129ccda33027. `DECISIONS.md`, part D ("The
  looks before adoption"), gives the account; the pre-registration's Section 11 lists the looks.
* **The changes to the documents after Joey's second run (16 December 2026 UTC).** AI agents
  drafted and checked them in three passes, and the main session (a further AI agent) put them
  together. The first pass (ten agents: three readers, a writer, three checkers, a fixer and two
  re-checkers) corrected statements about how the package was built, checked and timed, continued
  this account after 15 December 2026 and wrote the pre-registration's Section 13. The second pass
  (seven agents: a writer, three checkers, a fixer and two re-checkers) carried the change of
  backend through the documents and put Joey's answer to step 1 back into `DECISIONS.md`, part D.
  The third pass came after step 7. A writer applied the points that the second pass had left
  open, and two readers read the whole pre-registration for sentences that the change of backend
  or the adoption made untrue. The main session changed those sentences as far as it accepted the
  readers' points (the pre-registration's Section 13 names the places), and it filled Section 11
  from the runner's records, Joey's copied screens and his answers. Four more agents then checked
  the whole difference, the fills among them. They found the figures, hashes, times and the table
  of Section 11 equal to their records and the runner's gate reading READY after a rehearsed
  adoption in a copy, and they named faults, four of them rated major: three documents still said
  that round 2 changes one thing; a sentence of this bullet on what the tests read was false; a
  new entry in `README_RUN.md` was not recorded as new; and the account of the second look did not
  say who proposed it. The main session corrected them. Two more agents read the text again after
  those corrections and named further points, three of them rated major (both agents so rated the
  same point), all in sentences that the main session had newly written (on when the account in
  Section 13 was written, and on which quoted answers were offered ones). The main session
  corrected those too, and one last agent read those last corrections against the records; the
  main session then applied the replacements that agent proposed, word for word. Among the
  changes, `README_RUN.md` gained one entry under "If something goes wrong", for the error met at
  step 5. By the reading of a re-reader of the third pass, every command in `README_RUN.md`
  differs from 389f101 only in the backend's name; its prose was also reworded in steps 1, 2, 5
  and 6, in one paragraph under "If something goes wrong" and in its last section, to record what
  happened and to name the backends. Three further
  agents checked a draft of the main session's answer to Joey's question of 15:53:21 UTC
  (`DECISIONS.md`, part D, "The looks before adoption"). `README_RUN.md`, step 8, asks Joey to
  read the pre-registration before he adopts it; apart from that reading, no person reviewed any
  of these changes. Nothing in `code/`, `tests/`, `checks/`, `predictions/` or the stored studies
  was changed, and `verify.sh` was not run again in the round 2 folder after them. By the reading
  of an agent of the second pass, no step of `verify.sh` reads `README.md`, `README_RUN.md`,
  `SPEC.md` or `DECISIONS.md`. Once the text is adopted, the runner's gate reads these four
  documents for the words that mark a place still to be filled, and `tests/test_runner_guards.py`
  calls that gate in a package of its own making; a checker of the third pass counted none of
  those words in the four documents.

**Corrections to this specification made during the build** (they govern):

* BC5. The stored study tables of round 1 carry the title with the words "round 1" and are
  re-derived byte for byte, so the title did not change for every result. The runner passes the
  round in the parameters of every analysis, and a result that carries round 2 gets the title of
  round 2; a result without a round keeps round 1's title.
* R20. The first figure of round 2's row is 0.999945 (199,989/200,000), not 0.99995. The others
  are 0.9984, 0.9891, 0.9590 and 0.8906.
* R20 (2), attack round 1 (docs/D6). The check does not remove "lines that read worse than their
  calibration says": it removes lines that read badly in the Stage 0 job (a final readout error of
  0.050 or more, or a certain outcome that is not the most frequent). A line calibrated at 0.5%
  that reads 4% in the job passes.
* R21, attack round 1 (docs/D1, D2). An idle-neighbour fault does not always lead to a FAIL, as
  the design said ("never to a favourable label"): in the review's simulation it lowered Stage
  1's pass rate on every snapshot and never raised it, and at a flip rate
  of 0.05 Stage 1 still passed 27 to 64 times in a hundred there (worded as a finding of that
  simulation, and no longer as a general fact, after check round 2, docs/D-12). Line B's
  closest calls were 349 runs to 326 (`s0_mcm_flip_1`) and 354 to 327 (`s0_mcm_prep1_1`); its
  smallest share of the certain outcome was 0.349, not 0.354.
* R18 (ii), attack round 1 (docs/D5). The rates of the study of the check are "most likely too
  high for real lines (judged from one healthy line in one job; no bound has been shown)", not "an
  upper bound".
* R18 (i), after check round 2. `verify.sh` does not re-derive the whole of the whole-path
  rehearsal. Its step fault-path re-derives the Stage 0 part of every scenario and the refusal of
  Stage 1, and holds the stored Stage 1 and Stage 2 parts to each other and to the Stage 0 part
  (the pre-registration's Section 8 lists what it holds and what that leaves unseen).
  `code/su3faultpath.py verify --full` re-derives all of it and is not part of `verify.sh`.
* 11.11, 15 December 2026. Round 2's `tests/test_round2.py` did not verify from any location:
  with the package and the temporary folder on different drives, its `git clone --local`
  stopped (19.6). The correction of 15 December 2026 changed it.

**What the builders added beyond the letter of the rules** (each of them refuses, locks or
labels):

* A validation of Stage 0 that reads PASS but records no selection of two candidates in the pinned
  order, or not round 1's three consequences with their allowed values, locks Stages 1 and 2
  (before, only the re-derivation refused such a record).
* A Stage 0 analysis, validation or re-derivation is refused when the export the job was sent from
  cannot be read back at the sha256 recorded with the job (for example when `isa/<backend>` was
  made again after Stage 0 was sent).
* A Stage 0 result that `fetch` refuses gets result files of its own (`stage0/result.json` and
  `result.txt`, NO VERDICT for all six candidates, with the label and the head of R16).
* R17's flag is also raised for a final readout error that has no value. R17's readout errors are
  those of the bits fin0 and fin1, and of the spare's bit rec0 in Stage 1's recorded form.
* R14's gap is computed when the stage is analysed, from the timestamps last recorded in the job
  records (by `fetch`, or by a later `usage --stage K`); a result already written keeps it.
* The option `--fault` exists only for `rehearse --fake`, is refused with `--sampler fallback`,
  must be the same for every rehearsal in one folder, and adds a deviation of its own kind
  (`rehearsal_fault`) to every job of that rehearsal.
* `predict-passrate` refuses to write its table again once the pre-registration is adopted, and
  a line whose calibration numbers are refused gets a row without figures in each of its pairs.
* The gate refuses an adopted pre-registration that still holds a token of 19.4, a place still to
  be filled before adoption (RUN-3b).
* After attack round 1 (FIX-A and FIX-B; each stands in the pre-registration where its rule
  stands; the items on a job that returned a result, on the re-derivation and on `export-isa
  --backend` are given as they stand after check round 2): a job that returned a result never
  frees its stage, whatever list of the session file its record lies in, and such a record
  outside the stage's job is a deviation (the runner knows such a record by six fields and three
  kinds of file, no more: `DECISIONS.md`, part C, L25); `resolve-pending --none` is refused
  while a hand-recorded job that returned a result is kept; a result that
  `fetch` refuses at Stage 1 or 2 is NO VERDICT with its result files and is not fetched again; the
  pubs of every job must be the pinned list of its stage; the re-derivation of Stage 0 compares
  the candidates' table and the counts that `status` prints (not the validation's list of
  deviations or its label: N1 above); `export-isa --backend` is refused once a Stage 0 job has
  been sent or may have been sent (FIX-A refused after every recorded Stage 0 submission, which
  was stricter than R15; narrowed after check round 2, below); a second `validate` or analysis
  that replaces no record writes nothing; a missing key
  gives a plain message; a further Stage 0 after round 2 ended carries a fixed line; after a Stage
  0 FAIL the refusal of Stage 1 says that round 2 has ended; hand lines with a line the ranking puts
  last are refused; a calibration number that is not finite counts as missing; every `lines
  --backend` and `export-isa --backend` is recorded in `hardware_run/looks/`; the gate reads every
  document for places to fill; `verify.sh` compares the bytes of round 1's record, the frozen files
  and the stored studies itself, and compares the pinned hashes of the code, the predictions and
  the launcher with the files; the gate refuses a submission while a file that the study does not
  write lies in `rehearsal/checkstudy/` or `rehearsal/faultpath/`; the two separately written
  checkers (`checks/export_independent.py`, `checks/predictions_independent.py`) are pinned among
  the evidence files; the three byte-comparing steps of `verify.sh` fail, even with nothing
  changed, when a `.gitattributes` file lies anywhere in the package, when `.git/info/attributes`
  exists, when `core.attributesFile` is set, or when a file of the index carries git's
  skip-worktree or assume-unchanged flag.
* After check round 2 (FIX-RUN and FIX-AUX; each stands in the pre-registration,
  `DECISIONS.md` part C or `README_RUN.md` where its rule stands):
  - A session file under `hardware_run/` that says it is a rehearsal is judged by the rule of a
    device session when earlier attempts and the line of a further attempt are worked out, and
    the gate names its folder as a problem. The runner never writes a rehearsal there
    (`rehearse`, `lines --fake` and `export-isa --fake` refuse a folder under `hardware_run/`).
  - `export-isa --backend` is refused, before the service is asked, when a folder under
    `hardware_run/` holds a Stage 0 job that was sent or may have been sent: a Stage 0 job; a
    marker of a Stage 0 submission that was never recorded as sent; a record of a Stage 0
    submission that carries a job id or holds a result, in whichever list of the session file it
    lies; a job that the account's job list showed near a recorded Stage 0 submission (one that
    was refused, not sent, cleared or ended) and that no folder records; or a session file that
    cannot be read. The message says what each such folder holds.
    A Stage 0 submission that created no job does not stop a new export: one that the service
    refused, one that was not sent, or a marker cleared with `resolve-pending --none`.
  - `analyze-stage1` and `analyze-stage2` refuse, with nothing analysed and nothing written,
    while the export index that the stage's own job or an earlier job of the folder was sent
    from is missing or cannot be read back at the sha256 recorded with that job. The message
    gives the git command that restores the export, and so does the lock message of a later
    submission for the same case. A record whose pubs really differ from the pinned list keeps
    its deviation.
  - `look-again`, `validate` and the analyses write a stage's `result.json` and `result.txt`
    again when the lines that the result lists without their being deviations differ from the
    stored ones; the label, the verdict and every number stay. A look that changes nothing
    writes nothing.
  - `status` names a record that holds a result, in whichever list it lies, in the words of the
    deviation, and no longer prints "nothing sent" for its stage. While a job recorded by hand
    and found not to be the submission's holds a stored result, the help of `submit-stage<k>`
    and of `fetch` no longer names `resolve-pending --none`; it says that the stage is closed in
    that folder unless another job near the marker is the submission's. `usage --stage K`
    records the usage and the service's timestamps of a job whose result `fetch` refused, and
    says that the stage reads NO VERDICT. The `status` line of a Stage 0 analysis that was not
    validated says so.
  - A record that holds a result counts in each of the five lists of the session file that can
    hold a record of a submission beside the job and its marker: ended, refused, wrongly
    recorded, cleared and not sent.
  - Once the pre-registration is adopted, the gate requires every record in
    `hardware_run/looks/` to be committed and unchanged, a look made after adoption too. `lines
    --backend` and `export-isa --backend` then print, right after the line that names the
    record, that it is to be committed before a submission, with the two git commands. For a
    listed record that is gone, the message advises `git checkout` only when git holds the file;
    otherwise it says that the record was lost before it was committed.
  - The gate reads the looks that every readable session file under `hardware_run/` lists, not
    only those of the folder it runs for.
  - `lines --backend` writes the record of the look, and lists it in the session file, before it
    prints anything of the ranking or of the day's calibration; the plan and the time left are
    printed before it.
  - While the text is a draft, `check-prereg` prints a warning, not counted among its problems,
    when `hardware_run/passrate_pairs.json` was computed from another `lines.json` than the one
    in place. The gate's message for an adopted text and the refusal of `predict-passrate` name
    the same way back: line 3 back to "Status: DRAFT", `predict-passrate`, the new table into
    Section 11, and the text adopted again, with both adoptions recorded in Section 11.
  - The note written into a table file of `predict-passrate`, and the line printed with it, no
    longer say that no command reads the file. For the table beside `hardware_run/lines.json`
    they say that the gate reads the file's `lines_file_sha256` alone; for any other table file,
    that no command reads it.
  - `verify.sh` takes no `GIT_*` variable from the caller, sets `GIT_NO_REPLACE_OBJECTS=1`, and
    its three byte-comparing steps also fail when git holds a replace ref. Before its first
    step it stops, with exit status 2 and no step run, when a `__pycache__` folder or a `*.pyc`
    file lies under `code/`, `checks/` or `tests/`.
  - The step fault-path holds the stored Stage 1 and Stage 2 parts of the fault rehearsal to
    each other and to the Stage 0 part (the pre-registration's Section 8 lists what it holds);
    a change of a stored D that stays on its side of the tolerance is left to `verify --full`.
    The last sentence of the fourth limit of the stored summary now reads: "That the same number
    is the worst in both does not come from a difference between the simulator's local mode and
    the exact model behind the predicted pass rates; that model puts the same Stage 1 number on
    lines A and B of this snapshot a little below its prediction (the line exact_model of this
    summary)."
