# SU(3) one-plaquette device test, round 1

A pre-registration package for a small experiment on an IBM Heron processor: one SU(3) plaquette,
"looked at" (measured in the middle of the circuit) against not looked at. Built on 2 December
2026 by Claude AI agents under Joey Messina's direction, after his "Yes, build it", and attacked
by further agents of the same kind in two review rounds and six further passes (numbered 3 to
8); the fixes are sections 11 to 17 of `SPEC.md`. Every pass found something. The seventh
(8 December) found that the round before it had made two rules worse, so that a result could
read "as pre-registered" after a single slip; section 17 repairs them. The eighth checked that
repair. It found smaller problems, and for a user who follows `README_RUN.md` it found no way
to a wrongly favourable label: none that needs one slip, and none that needs two among the
cases it tried. It used a stand-in for IBM's service, not the real one. After it, the tests were
changed in two places and the documents were corrected and checked again (`DECISIONS.md`, A25).
The limits that remain are in `DECISIONS.md`, part C. On 11 December Joey decided that Stage 2 is
sent after a Stage 1 FAIL as well; that change (section 18 of `SPEC.md`) was built afterwards by
a further agent of the same kind, and none of the earlier passes saw it.

**Nothing here has been run on a device.** The package is classical work: models, circuits, exact
predictions, a noisy rehearsal, the rules, and a runner whose every IBM step is Joey's own.

**Every arm is a device test.** The outcome of every circuit on a perfect device is fixed by the
circuit and was computed beforehand. A run would say how one device handles these circuits. It
would say nothing about a Yang–Mills mass gap, confinement, or the Lean library; no run of this
size bears on those.

## What to read

| file | what it is |
|---|---|
| `preregistration/PREREGISTRATION_su3_round1.md` | the rules, as a DRAFT for Joey to adopt or change |
| `README_RUN.md` | Joey's steps for a hardware run, one command per step |
| `DECISIONS.md` | what was decided in the build and why; what only Joey can decide; what is untested |
| `SPEC.md` | the binding build specification (sections 1 to 9; amendments in sections 10 to 18) |
| `../../yang-mills/qpu-2026-12-01/SU3_QPU_DESIGN.md` | the design note: the physics, the reasons, the limits |

## The experiment in a few lines

* **Stage 0** (16 circuits): does every bit land where the analysis expects it, and how good is a
  mid-run measurement on the chosen qubits? Its outcome fixes, by rules written in advance, how
  Stages 1 and 2 are run.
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

Cost by the formula recorded in the SU(2) round: about 220 s of processor time for 612,000 shots
(330 s with a margin of one half).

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

One offline command (about three quarters of an hour on an idle laptop, an hour or more on a
busy one; no network, no account; it passes from any location):

```bash
bash "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su3_plaquette_round1/verify.sh"
```

It runs every test file (each prints its own count) and the separately written predictions,
regenerates the predictions and the export for one snapshot and compares them with the stored
files, checks the exported circuits of every stored snapshot with a second, separately written
simulator, re-derives the pass rates of the pre-registration's table, the rehearsal summaries and
the thrown-away check, compares the pinned study files with the hashes in the parameter file, and
prints `OK` or `FAILED`. The Z3 searches are pinned by hash, not recomputed.

## Layout

    code/            models, circuits, predictions, analysis, rehearsal, Z3 study, pass rates,
                     the day's calibration and its predicted pass rate, the runner
    checks/          separately written cross-checks (predictions; the exported circuits; what
                     the cut-down throws away)
    tests/           plain-Python tests; tests/run_all.py runs them all
    predictions/     exact outcome probabilities and numbers of every circuit
    isa/             circuits compiled for stored device snapshots (a real backend's go in isa/<name>/)
    rehearsal/       noisy simulations, the Z3 study, the pass-rate study
    preregistration/ the parameter file and the pre-registration draft
    env/             the pinned software list (copied from the SU(2) round)
    su3.sh           starts the runner with the pinned Python
    verify.sh        the offline check

The Python environment is the SU(2) round's, used read-only: qiskit 2.6.1, qiskit-aer 0.18.2,
qiskit-ibm-runtime 0.51.0, numpy 2.5.4, scipy 1.18.1.

## Who made this

All of it (design, models, code, tests, checks, rehearsals, documents) was produced by Claude
(Anthropic) AI agents between 1 and 11 December 2026. "Independent" or "separately written" means code
written by another AI agent of the same kind without reading the first; it does not mean review by
a person. No physicist has reviewed it.
