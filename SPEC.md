# SU(3) one-plaquette device test, round 1: build specification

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
  logical circuit runs on both, with half of its shots on each.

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
  per-layout values are reported. A number missing on either layout has no value.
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
  others pass, Stages 1 and 2 run with gate randomisation switched off.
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
  path and the best path disjoint from it. A path chosen by hand is a deviation. (Amendment 4: z is
  the end whose coupler to y has the lower two-qubit error, then the lower readout error, then the
  lower index; a coupler listed in two directions counts with the larger error; a missing number
  counts as infinite.)
- The idle control's delay is one measurement length of the named backend (the longest on the
  model qubits of the two lines, rounded up to whole time steps). The hashes that a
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

**13.12 The second check of the export** also requires: the two lines without a qubit in common;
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
