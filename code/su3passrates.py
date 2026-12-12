"""su3passrates.py -- the pass-rate study of the SU(3) one-plaquette device test, round 1 (SPEC.md section 7).
It fixes the tolerances tau1, tau2 and the shots per logical circuit before a pre-registration is adopted.

Offline and classical: it uses only the device snapshots stored in qiskit-ibm-runtime's fake provider (through
su3rehearse), nothing contacts any service, nothing is submitted, no account file is created or read.  Every arm
is a device test: its outcome on a perfect device is fixed by the circuit and computed beforehand; this module
asks how often the pre-registered rules pass on simulated devices, faithful and unfaithful.

METHOD (SPEC 7)
---------------
1. Exact noisy outcome probabilities.  For each device model and snapshot, the exact joint outcome probabilities of
   every circuit a rule needs (calibration circuits and references included) on both layouts, from
   su3rehearse.exact_distribution (density matrix, scheduled ISA circuits, waiting noise; see su3rehearse).  Where
   su3rehearse already stored them (rehearsal/<snapshot>/<variant>/stage<k>_exact.json) they are read from there;
   the others are computed here and stored in rehearsal/passrates/dists/<snapshot>/<model>/stage<k>.json.
2. Shot noise.  For every trial, multinomial counts per circuit and layout (half the shots of a logical circuit on
   each layout), independently; 10,000 trials per case with a fixed seed per case (BASE_SEED, model, snapshot,
   stage, shots, trials).  For every faithful case at 4,000 shots per logical circuit (Stage 1 looked and recorded,
   Stage 2; the three snapshots and FakeFez) a second estimate with 40,000 trials and a different fixed seed
   (CONFIRM_SEED_TAG, four chunks of 10,000) is stored beside it with its binomial standard error, because the 95%
   criterion sits within one or two standard errors of some 10,000-trial figures (SPEC amendment 11.12).  Each trial is analysed exactly as real data: readout correction from the
   trial's own calibration circuits (tensored inversion, no clipping), reference correction of the step arms,
   equal-weight layout average, the stage rule.  This is done by a vectorised path (Engine, Stage0Engine) that is
   checked against su3analysis.analyze_stage on samples of trials (check_equivalence; agreement to 1e-12 is
   required, every scored number, D, the verdict, the readout errors; Stage 0: verdict, decoding, readout,
   repeat agreement and consequences).
3. Outputs, per device model, snapshot, rule and shots per logical circuit: the pass probability for every
   tolerance of TAUS; the distribution of D (quantiles and a histogram); for every scored number the mean and
   standard deviation of its deviation and how often it sets D; the infinite-shot (systematic) values.  Then: the
   smallest tolerance on the grid at which the faithful device passes at least 95% on every snapshot, per shot
   count; the power (probability of failing) of each unfaithful model there; costs; Stage 0 probabilities; a
   sensitivity table.

DEVICE MODELS (MODELS)
----------------------
  faithful            the snapshot's own Aer noise model (su3rehearse variant 'faithful')
  errors_x1.5         every error of the snapshot times 1.5, T1 and T2 divided by 1.5 (su3rehearse)
  angles_0.9          every rotation angle and every compiled wait time 10% short (su3rehearse)
  midread_x2          mid-run read twice as bad: its readout errors doubled plus an extra dephasing (su3rehearse);
                      a reported case only (SPEC amendment 8: the in-job calibration absorbs it, no rule is
                      required to catch it; Stage 0's repeat agreement and neighbour coherence report it)
  z3_twin             the Z3 twin at the same couplings run in place of SU(3) (su3rehearse)
  z3fit_joint_wide    Z3 theories of the same form (su3z3.h1_z3, h2_z3) that best fit the SU(3) scored numbers.
                      A "jointly fitted" Z3 device uses ONE theory for both stages at g2 = 1.5 only
                      (rehearsal/z3/study.json, 'g150_both_scored', range e <= 40, |x| <= 15), and each stage's own
                      best fit at g2 = 1.0 and 2.0 ('g100_stage1_scored', 'g200_stage2_scored'): three theories,
                      six numbers in all, not one two-number theory (SPEC amendment 11.9)
  z3fit_joint_near    the same from rehearsal/z3/study_near.json (e <= 3, |x| <= 1.5)
  z3fit_joint_double  the same from rehearsal/z3/study_double.json (twice the stated range: e <= 80, |x| <= 30)
                      All Z3 fits are those of the reading times in force (Stage 2 at g2 = 1.5: SPEC amendment 5),
                      and are the theories closest AS ANALYSED (SPEC amendment 11.9: a Z3 step-arm number is compared
                      as raw x (SU(3) reference predicted / the theory's own reference value), as su3analysis would
                      report it; su3z3.z3_numbers_analysed).  The device runs the theory's own circuits, references
                      included, and the trials are analysed exactly as real data.
  z3fit_stagewise     not one theory: at g2 = 1.5 the best Stage 1 theory in Stage 1 and the best Stage 2 theory
                      in Stage 2 (study.json 'g150_stage1_scored', 'g150_stage2_scored'); shows what each stage's
                      rule alone can tell
  twoq_x2             (sensitivity) every two-qubit gate error twice the snapshot's, all else unchanged
  readout_x2          (sensitivity) every readout error (final and mid-run) twice the snapshot's
Snapshots: FakeMarrakesh, FakeKingston, FakeAachen (the SPEC's three); FakeFez (faithful only, for information).
Not modelled (as in su3rehearse): crosstalk, leakage, drift, non-Markovian noise, measurement-induced dephasing
beyond T1/T2, correlated readout errors, coherent gate errors in the faithful model, the server's gate twirling
and dynamical decoupling (so no randomisation-to-randomisation variance), the real device's own scheduling.

RULES SIMULATED
---------------
  s1_look       Stage 1, looked form (32 scored numbers): D1 = max |average - predicted|; PASS iff all have a value
                and D1 <= tau (+1e-12)
  s1_recorded   Stage 1, recorded form (used only if Stage 0 fires the consequence)
  s2            Stage 2 (16 scored numbers)
  s0            Stage 0: decoding (raw most frequent outcome), final readout errors below 0.05, repeat agreement
                against thresholds, consequences

API
---
MODELS, SNAPSHOTS, SHOTS, TAUS, STAGE0_SHOTS, AGREEMENT_THRESHOLDS
load_dists(model, snapshot, stage)                {layout: {circuit id: {key: p}}} (stored or computed)
compute_dists(model, snapshot, stage)             compute and store (needs qiskit; su3rehearse)
Engine(stage, preds, form)                        vectorised Stage 1/2 analysis: .draw(dists, shots_per_layout, T,
                                                  rng) -> counts; .evaluate(freqs) -> {'avg', 'dev', 'D', ...}
Stage0Engine(preds)                               vectorised Stage 0 rule
counts_to_data(engine, counts, idx)               one trial as su3analysis input
check_equivalence(...)                            vectorised path against su3analysis.analyze_stage
run_case(...), study(...), recommend(study), cost_seconds(...), format_tables(study)
Command line (offline):
    <python> -I -B code/su3passrates.py compute [--workers 6]     exact distributions not yet stored
    <python> -I -B code/su3passrates.py check                     equivalence with su3analysis
    <python> -I -B code/su3passrates.py study [--trials 10000]    the study; writes rehearsal/passrates/
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np

import su3manifest as MF
import su3analysis as A

ROOT = os.path.dirname(_HERE)
REHEARSAL_DIR = os.path.join(ROOT, 'rehearsal')
OUT_DIR = os.path.join(REHEARSAL_DIR, 'passrates')
DIST_DIR = os.path.join(OUT_DIR, 'dists')
FRAMING = ('device test pass-rate study: how often the pre-registered rules pass when shot noise is drawn from '
           'the exact noisy outcome probabilities of the circuits as exported, under stored device snapshots '
           '(not today\'s device) and deliberately unfaithful device models')

SNAPSHOTS = ('FakeMarrakesh', 'FakeKingston', 'FakeAachen')
EXTRA_SNAPSHOTS = ('FakeFez',)                     # faithful only, for information
SHOTS = (1000, 2000, 4000, 8000)                   # per logical circuit (half on each layout)
TAUS = tuple(round(0.03 + 0.005 * k, 3) for k in range(15))     # 0.03 ... 0.10
STAGE0_SHOTS = (1000, 2000, 4000)
AGREEMENT_THRESHOLDS = (0.90, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98)
N_TRIALS = 10000
MIN_TRIALS = 2000
BASE_SEED = 20261202
PASS_TARGET = 0.95
POWER_TARGET = 0.90
CONFIRM_TRIALS = 40000                 # SPEC amendment 11.12: second estimate of every faithful case at CONFIRM_SHOTS
CONFIRM_SHOTS = 4000
CONFIRM_CHUNK = 10000                  # trials drawn at a time (memory); chunk k has its own fixed seed
CONFIRM_SEED_TAG = 'confirm-40000'
JOINT_FIT_NOTE = ('a "jointly fitted" Z3 device (z3fit_joint_*) uses one Z3 theory for both stages at g2 = 1.5 and each '
                  'stage\'s own best fit at g2 = 1.0 and 2.0 (three theories, six numbers in all); every Z3 device '
                  'model runs the theories closest to the SU(3) scored numbers AS ANALYSED (SPEC amendment 11.9)')
RULES = ('s1_look', 's1_recorded', 's2')
HIST_EDGES = tuple(round(0.0025 * k, 4) for k in range(81))      # 0 ... 0.2, plus an overflow bin
COST_PER_JOB_S = 2.0
COST_PER_SHOT_S = 0.35e-3
COST_FACTOR = 1.5
BUDGET_NOTE = ('the formula 2 s per job + 0.35 ms per shot is the one recorded in the SU(2) round, for jobs without '
               'mid-run measurement; the factor 1.5 is one designer\'s allowance for mid-run measurement.  The free '
               'plan was recorded as 600 s per 28 days, and the design note estimates about 460 s free now; only '
               'the account shows the true figure')

Z3_STUDY = os.path.join(REHEARSAL_DIR, 'z3', 'study.json')
Z3_STUDY_NEAR = os.path.join(REHEARSAL_DIR, 'z3', 'study_near.json')
Z3_STUDY_DOUBLE = os.path.join(REHEARSAL_DIR, 'z3', 'study_double.json')

MODELS = {
    'faithful': dict(kind='variant', variant='faithful', stages=(0, 1, 2), role='faithful',
                     label='faithful device (the snapshot\'s noise model)'),
    'errors_x1.5': dict(kind='variant', variant='errors_x1.5', stages=(0, 1, 2), role='worse',
                        label='every error times 1.5'),
    'angles_0.9': dict(kind='variant', variant='angles_0.9', stages=(1, 2), role='must_fail',
                       label='every rotation angle and wait time 10% short'),
    'midread_x2': dict(kind='variant', variant='midread_x2', stages=(0, 1, 2), role='reported',
                       label='mid-run read twice as bad (reported case; SPEC amendment 8)'),
    'z3_twin': dict(kind='variant', variant='z3_twin', stages=(1, 2), role='must_fail',
                    label='Z3 twin at the same couplings in place of SU(3)'),
    'z3fit_joint_wide': dict(kind='z3', stages=(1, 2), role='z3', source=Z3_STUDY,
                             fits={1: {1.0: 'g100_stage1_scored', 1.5: 'g150_both_scored'},
                                   2: {2.0: 'g200_stage2_scored', 1.5: 'g150_both_scored'}},
                             label='best Z3 theory of the same form, one theory for both stages at g2 = 1.5 '
                                   '(range e <= 40, |x| <= 15)'),
    'z3fit_joint_near': dict(kind='z3', stages=(1, 2), role='z3', source=Z3_STUDY_NEAR,
                             fits={1: {1.0: 'g100_stage1_scored', 1.5: 'g150_both_scored'},
                                   2: {2.0: 'g200_stage2_scored', 1.5: 'g150_both_scored'}},
                             label='best Z3 theory of the same form, one theory for both stages at g2 = 1.5 '
                                   '(range e <= 3, |x| <= 1.5)'),
    'z3fit_joint_double': dict(kind='z3', stages=(1, 2), role='z3', source=Z3_STUDY_DOUBLE,
                               fits={1: {1.0: 'g100_stage1_scored', 1.5: 'g150_both_scored'},
                                     2: {2.0: 'g200_stage2_scored', 1.5: 'g150_both_scored'}},
                               label='best Z3 theory of the same form, one theory for both stages at g2 = 1.5 '
                                     '(twice the stated range: e <= 80, |x| <= 30)'),
    'z3fit_stagewise': dict(kind='z3', stages=(1, 2), role='z3_stagewise', source=Z3_STUDY,
                            fits={1: {1.0: 'g100_stage1_scored', 1.5: 'g150_stage1_scored'},
                                  2: {2.0: 'g200_stage2_scored', 1.5: 'g150_stage2_scored'}},
                            label='best Z3 theory of each stage separately (not one theory of both stages)'),
    'twoq_x2': dict(kind='target', twoq=2.0, readout=1.0, stages=(0, 1, 2), role='sensitivity',
                    label='every two-qubit gate error twice the snapshot\'s'),
    'readout_x2': dict(kind='target', twoq=1.0, readout=2.0, stages=(0, 1, 2), role='sensitivity',
                       label='every readout error (final and mid-run) twice the snapshot\'s'),
}


def model_snapshots(model):
    return SNAPSHOTS + (EXTRA_SNAPSHOTS if model == 'faithful' else ())


# ----------------------------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------------------------
def _seed(*parts):
    h = hashlib.sha256('|'.join(str(p) for p in parts).encode()).hexdigest()
    return int(h[:15], 16)


def _dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(A._clean(obj), f, indent=1, allow_nan=False)
        f.write('\n')


def _sha(path):
    return MF.sha256_file(path)


_PREDS = {}


def predictions(stage):
    if stage not in _PREDS:
        _PREDS[stage] = A.load_predictions(stage)
    return _PREDS[stage]


def needed_ids(stage):
    """Circuits whose counts the rules of a stage use (both Stage 1 forms), calibration and references included."""
    preds = predictions(stage)
    if stage == 0:
        return sorted(preds['circuits'])
    ids = set()
    for form in (('look', 'recorded') if stage == 1 else ('look',)):
        ids |= set(Engine(stage, preds, form).circuits)
    return sorted(ids)


def circuits_per_job(stage, form='look'):
    """Number of logical circuits sent in a stage's job (su3analysis._needed_ids)."""
    preds = predictions(stage)
    specs = {cid: A.SpecView(cid, stage, e) for cid, e in preds['circuits'].items()}
    return len(A._needed_ids(stage, form if stage == 1 else None, specs))


def cost_seconds(shots0, shots1, shots2, stage1_form='look'):
    """2 s per job + 0.35 ms per shot, three jobs (Stage 0, 1, 2); shots per logical circuit."""
    n0, n1, n2 = circuits_per_job(0), circuits_per_job(1, stage1_form), circuits_per_job(2)
    total = n0 * shots0 + n1 * shots1 + n2 * shots2
    s = 3 * COST_PER_JOB_S + COST_PER_SHOT_S * total
    return {'circuits': {'stage0': n0, 'stage1': n1, 'stage2': n2},
            'shots_per_circuit': {'stage0': shots0, 'stage1': shots1, 'stage2': shots2},
            'total_shots': total, 'seconds': s, 'seconds_x1.5': s * COST_FACTOR,
            'per_job_seconds': {'stage0': COST_PER_JOB_S + COST_PER_SHOT_S * n0 * shots0,
                                'stage1': COST_PER_JOB_S + COST_PER_SHOT_S * n1 * shots1,
                                'stage2': COST_PER_JOB_S + COST_PER_SHOT_S * n2 * shots2}}


# ----------------------------------------------------------------------------------------------
# Z3 theories of the device models
# ----------------------------------------------------------------------------------------------
def z3_theories(model):
    """{stage: {g2: (e, x, label, margin, margin_raw, numbers)}} for a 'z3' model, read from the su3z3 study files
    (margin: the fit's own objective, as analysed in the current study; margin_raw: the same theory's distance with
    raw numbers).  Refuses a study file that was not made with the numbers as analysed (SPEC amendment 11.9)."""
    m = MODELS[model]
    with open(m['source']) as f:
        doc = json.load(f)
    if doc.get('numbers') != 'analysed':
        raise ValueError('%s was not made with the Z3 numbers as analysed (SPEC amendment 11.9): run su3z3.py study'
                         % os.path.relpath(m['source'], ROOT))
    fits = {x['label']: x for x in doc['fits']}
    out = {}
    for st, per in m['fits'].items():
        out[st] = {}
        for g2, lab in per.items():
            x = fits[lab]
            out[st][g2] = (float(x['e']), float(x['x']), lab, float(x['margin']),
                           None if x.get('margin_raw') is None else float(x['margin_raw']), doc['numbers'])
    return out


# ----------------------------------------------------------------------------------------------
# exact noisy distributions
# ----------------------------------------------------------------------------------------------
def stored_rehearsal_path(model, snapshot, stage):
    m = MODELS[model]
    if m['kind'] != 'variant':
        return None
    p = os.path.join(REHEARSAL_DIR, snapshot, m['variant'], 'stage%d_exact.json' % stage)
    return p if os.path.exists(p) else None


def dist_path(model, snapshot, stage):
    return os.path.join(DIST_DIR, snapshot, model, 'stage%d.json' % stage)


def load_dists(model, snapshot, stage):
    """{'dists': {layout: {id: {key: p}}}, 'lines', 'source'} from su3rehearse's stored file or this study's."""
    p = stored_rehearsal_path(model, snapshot, stage)
    if p is None:
        p = dist_path(model, snapshot, stage)
        if not os.path.exists(p):
            raise FileNotFoundError('no exact distributions for %s %s stage %d: run "compute"' % (model, snapshot, stage))
    with open(p) as f:
        doc = json.load(f)
    return {'dists': doc['distributions'], 'lines': doc['lines'], 'source': os.path.relpath(p, ROOT),
            'sha256': _sha(p)}


class _z3_models:
    """su3models.h1 / h2 return the Z3 theory of the given (e, x) per coupling (restored on exit)."""

    def __init__(self, theories):
        self.th = theories

    def __enter__(self):
        import su3models as M
        import su3z3 as Z
        self.M = M
        self.h1, self.h2 = M.h1, M.h2
        th1, th2 = self.th.get(1, {}), self.th.get(2, {})
        h1, h2 = self.h1, self.h2

        def new_h1(g2, twin=False):
            for g, v in th1.items():
                if abs(g - g2) < 1e-12:
                    return Z.h1_z3(v[0], v[1])
            return h1(g2, twin)

        def new_h2(g2, twin=False):
            for g, v in th2.items():
                if abs(g - g2) < 1e-12:
                    return Z.h2_z3(v[0], v[1])
            return h2(g2, twin)
        M.h1, M.h2 = new_h1, new_h2
        return self

    def __exit__(self, *a):
        self.M.h1, self.M.h2 = self.h1, self.h2


def target_device(backend, twoq=1.0, readout=1.0):
    """su3rehearse.Device of the snapshot with every two-qubit gate error times twoq and every readout error
    (instructions 'measure*') times readout (capped at 0.5); T1, T2 and everything else unchanged.  The noise model
    is rebuilt by Aer's own builder from the modified target."""
    import copy
    from qiskit_aer.noise import NoiseModel
    import su3rehearse as R
    t = copy.deepcopy(backend.target)
    changed = {'twoq': 0, 'readout': 0}
    for name in t.operation_names:
        for qargs, p in t[name].items():
            if p is None or p.error is None or qargs is None:
                continue
            if len(qargs) == 2 and twoq != 1.0:
                p.error = min(0.5, float(p.error) * twoq)
                changed['twoq'] += 1
            elif name.startswith('measure') and readout != 1.0:
                p.error = min(0.5, float(p.error) * readout)
                changed['readout'] += 1
    nm = NoiseModel.from_backend(R._TargetBackend(t, backend.name + '_twoq%g_ro%g' % (twoq, readout)))
    dev = R.Device(backend, 'faithful')
    dev.nm = nm
    dev.npm = nm._pass_manager()
    dev._kraus = {}
    relax = [p for p in nm._custom_noise_passes if hasattr(p, '_t2s')]
    dev.t2 = list(relax[0]._t2s) if relax else None
    dev.v = dict(dev.v, name='target_twoq%g_readout%g' % (twoq, readout))
    return dev, changed


def compute_dists(model, snapshot, stage, log=None):
    """Exact noisy distributions of the circuits the rules of `stage` need, on both lines of the snapshot, under
    device `model`; written to rehearsal/passrates/dists/<snapshot>/<model>/stage<k>.json."""
    import su3rehearse as R
    import su3isa as I
    import su3circuits as C
    t0 = time.time()
    m = MODELS[model]
    be = R.fake_backend(snapshot)
    lines = R.lines_of(be)
    ids = set(needed_ids(stage))
    info = {}
    if m['kind'] == 'variant':
        v = R.variant(m['variant'])
        specs, delay = R.stage_specs(stage, be, lines, v)
        dev = R.Device(be, v)
        check = v['angle_factor'] == 1.0 and not v['twin']
        info['variant'] = v
    elif m['kind'] == 'z3':
        th = z3_theories(model)
        delay = I.idle_delay_ns(be, lines)
        with _z3_models(th):
            specs = C.build_stage(stage, 'all', delay_ns=delay)
        dev = R.Device(be, 'faithful')
        check = False
        info['theories'] = {str(st): {('%g' % g): dict(e=v[0], x=v[1], fit=v[2], margin=v[3], margin_raw=v[4],
                                                     numbers=v[5]) for g, v in per.items()}
                            for st, per in th.items() if st == stage}
    elif m['kind'] == 'target':
        specs, delay = R.stage_specs(stage, be, lines, 'faithful')
        dev, changed = target_device(be, m['twoq'], m['readout'])
        check = True
        info['target_changes'] = dict(twoq_factor=m['twoq'], readout_factor=m['readout'], instructions_changed=changed)
    else:
        raise KeyError(m['kind'])
    specs = [s for s in specs if s.id in ids]
    missing = ids - {s.id for s in specs}
    if missing:
        raise RuntimeError('circuits not built: %s' % sorted(missing))
    out = {}
    for lab, line in zip(R.LAYOUT_LABELS, lines):
        out[lab] = {}
        for s in specs:
            tq, sc = R.isa_circuit(s, be, line, check=check)
            out[lab][s.id] = R.exact_distribution(sc, I.layout_of(s, line), dev)
    if m['kind'] == 'z3' and stage in (1, 2):
        info['ideal_check'] = _z3_ideal_check(model, stage, be, lines, specs)
    doc = dict(framing=FRAMING, model=model, model_definition={k: v for k, v in m.items() if k != 'source'},
               snapshot=snapshot, stage=stage, lines={lab: list(l) for lab, l in zip(R.LAYOUT_LABELS, lines)},
               idle_delay_ns=delay, simulator='su3rehearse.exact_distribution', info=info,
               seconds=time.time() - t0, distributions=out)
    _dump(dist_path(model, snapshot, stage), doc)
    if log:
        log('  %s %s stage %d: %d circuits x 2 layouts, %.0f s' % (model, snapshot, stage, len(specs), time.time() - t0))
    return doc


def _z3_ideal_check(model, stage, be, lines, specs):
    """The Z3 model's circuits on a noise-free device reproduce su3z3's exact numbers of that theory."""
    import su3rehearse as R
    import su3isa as I
    import su3quantities as Q
    import su3z3 as Z
    th = z3_theories(model)[stage]
    dev = R.Device(be, 'ideal')
    worst = 0.0
    byid = {s.id: s for s in specs}
    names = MF.scored_names(stage)
    for g2, (e, x, lab) in [(g, v[:3]) for g, v in th.items()]:
        sub = [n for n in names if MF.gtag(g2) in n]
        ref = Z.z3_numbers(e, x, sub)
        for n in sub:
            cid, q = n.split(':')
            s = byid[cid]
            tq, sc = R.isa_circuit(s, be, lines[0], check=False)
            d = R.exact_distribution(sc, I.layout_of(s, lines[0]), dev)
            worst = max(worst, abs(Q.quantities(s, d)[q] - ref[n]))
    return {'max_abs_difference_ideal_circuit_vs_su3z3': worst, 'n_numbers': len(names)}


def compute_all(workers=6, log=print, models=None):
    """Compute every exact distribution the study needs and has not got (parallel processes)."""
    import concurrent.futures as cf
    jobs = []
    for model in (models or MODELS):
        for snap in model_snapshots(model):
            for st in MODELS[model]['stages']:
                if stored_rehearsal_path(model, snap, st) or os.path.exists(dist_path(model, snap, st)):
                    continue
                jobs.append((model, snap, st))
    jobs.sort(key=lambda j: -{0: 1, 1: 6, 2: 2}[j[2]])
    log('%d exact-distribution jobs' % len(jobs))
    if not jobs:
        return []
    with cf.ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_compute_job, j): j for j in jobs}
        for f in cf.as_completed(futs):
            j = futs[f]
            log('  done %s %s stage %d: %s' % (j[0], j[1], j[2], f.result()))
    return jobs


def _compute_job(j):
    t0 = time.time()
    doc = compute_dists(*j)
    extra = doc['info'].get('ideal_check')
    return '%.0f s%s' % (time.time() - t0, ('; ideal check %.1e' % extra['max_abs_difference_ideal_circuit_vs_su3z3'])
                         if extra else '')


# ----------------------------------------------------------------------------------------------
# the vectorised analysis of Stages 1 and 2
# ----------------------------------------------------------------------------------------------
def _bit_table(registers):
    """Bits in key order (su3analysis._bits_of) and an array (K, nbits) of their values per outcome index; the
    outcome index is the key's bits read as one binary number (first bit most significant)."""
    bits = A._bits_of(registers)
    n = len(bits)
    K = 2 ** n
    tab = np.array([[(j >> (n - 1 - p)) & 1 for p in range(n)] for j in range(K)], dtype=np.int64)
    return bits, tab


def key_of_index(registers, j):
    bits, tab = _bit_table(registers)
    parts, p = [], 0
    for r in A.REG_ORDER:
        if r in registers:
            parts.append('%s=%s' % (r, ''.join(str(int(b)) for b in tab[j, p:p + registers[r]])))
            p += registers[r]
    return ' '.join(parts)


def index_of_key(registers, key):
    s = ''.join(part.split('=')[1] for part in key.split(' '))
    return int(s, 2)


def functional(stage, entry, q):
    """(numerator, denominator) vectors over outcome indices such that the quantity q of su3quantities equals
    (num . w) / (den . w) for any weights w (frequencies or corrected quasi-probabilities)."""
    regs = {r: int(entry['registers'][r]) for r in A.REG_ORDER if r in entry['registers']}
    bits, tab = _bit_table(regs)
    pos = {b: k for k, b in enumerate(bits)}
    col = lambda reg, i: tab[:, pos[(reg, i)]].astype(float)  # noqa: E731
    one = np.ones(tab.shape[0])
    if stage == 1:
        b = 1 - 2 * col('fin', 1)
        if q in ('A', 'second_reading'):
            return b, one
        if q == 'correlation':
            src = 'mid' if 'mid' in regs else 'rec'
            return (1 - 2 * col(src, 0)) * b, one
    elif stage == 2:
        f1, f0 = col('fin', 1), col('fin', 0)
        fin = lambda a, c: (f1 == a) & (f0 == c)  # noqa: E731
        if q in ('P1', 'P2'):
            return fin(0, 0 if q == 'P1' else 1).astype(float), (~fin(1, 0)).astype(float)
        if q == 'X':
            return fin(0, 0).astype(float) - fin(0, 1).astype(float), one
        if q == 'p2_given_p1':
            m00 = (col('mid', 1) == 0) & (col('mid', 0) == 0)
            return (m00 & fin(0, 1)).astype(float), (m00 & ~fin(1, 0)).astype(float)
    raise KeyError('no functional for stage %d quantity %s' % (stage, q))


class Engine:
    """Vectorised su3analysis for the rule of Stage 1 (form 'look' or 'recorded') or Stage 2: readout correction
    from the trial's own calibration circuits (tensored inversion, no clipping; a bit whose 1 - e0 - e1 <= 0.02
    gives its circuits no value), reference correction of the step arms (no value when |reference measured| <
    0.02), equal-weight layout average (a number missing on a layout has no average), D = max |average -
    predicted|, missing values fail."""

    def __init__(self, stage, preds=None, form='look'):
        if stage not in (1, 2):
            raise ValueError('Engine is for Stages 1 and 2')
        self.stage = stage
        self.form = form if stage == 1 else 'look'
        self.preds = preds if preds is not None else predictions(stage)
        C = self.preds['circuits']
        self.scored = list(MF.scored_names(stage, self.form)) if stage == 1 else list(MF.scored_names(2))
        self.pred = np.array([C[n.split(':')[0]]['quantities'][n.split(':')[1]] for n in self.scored], float)
        self.floor = A.STEP_REFERENCE_FLOOR
        need = {}                                   # (cid, q) -> functional
        self.ref = {}                               # scored index -> (ref cid, q, ref predicted)
        for k, n in enumerate(self.scored):
            cid, q = n.split(':')
            need[(cid, q)] = None
            arm = C[cid]['arm']
            rule = A.REFERENCE_MAP[stage].get(arm)
            if rule is not None:
                rid = MF.make_id(stage, rule[0], C[cid]['g2'], C[cid]['param'])
                need[(rid, q)] = None
                self.ref[k] = (rid, q, float(C[rid]['quantities'][q]))
        self.regs, self.tabs, self.bits = {}, {}, {}
        for (cid, q) in need:
            e = C[cid]
            regs = {r: int(e['registers'][r]) for r in A.REG_ORDER if r in e['registers']}
            self.regs[cid] = regs
            self.bits[cid], self.tabs[cid] = _bit_table(regs)
            need[(cid, q)] = functional(stage, e, q)
        self.need = need
        # calibration: matrix label -> (cal0, cal1, reg, i)
        labels = set()
        for cid in self.regs:
            for (reg, i) in self.bits[cid]:
                labels.add('%s%d' % (reg, i))
        self.cal = {}
        for lab in sorted(labels):
            c0, c1 = A.CAL_SOURCES[stage][lab]
            reg, i = A._mat_bit(lab)
            self.cal[lab] = (c0, c1, reg, i)
            for c in (c0, c1):
                e = C[c]
                regs = {r: int(e['registers'][r]) for r in A.REG_ORDER if r in e['registers']}
                self.regs[c] = regs
                self.bits[c], self.tabs[c] = _bit_table(regs)
        self.circuits = sorted(self.regs)

    # ---- sampling
    def draw(self, dists, shots_per_layout, trials, rng, circuits=None):
        """{layout: {cid: (trials, K) int counts}}: multinomial draws from the exact distributions (negative
        rounding residues clipped to 0 and renormalised, as su3rehearse.sample_counts)."""
        return draw_counts(dists, self.regs, circuits or self.circuits, shots_per_layout, trials, rng)

    # ---- analysis
    def readout(self, F):
        """{label: (e0, e1)} arrays from one layout's frequencies F {cid: (T, K)}."""
        out = {}
        for lab, (c0, c1, reg, i) in self.cal.items():
            p0 = F[c0] @ self.tabs[c0][:, self.bits[c0].index((reg, i))].astype(float)
            p1 = F[c1] @ self.tabs[c1][:, self.bits[c1].index((reg, i))].astype(float)
            s0, s1 = F[c0].sum(1), F[c1].sum(1)
            out[lab] = (p0 / s0, 1.0 - p1 / s1)
        return out

    def corrected(self, cid, F, E):
        """Tensored inversion of one circuit's frequencies with the per-trial matrices; also a mask of trials in
        which every bit's matrix is invertible (1 - e0 - e1 > 0.02)."""
        W = F[cid]
        T = W.shape[0]
        tot = W.sum(1)
        n = len(self.bits[cid])
        X = (W / tot[:, None]).reshape((T,) + (2,) * n)
        ok = np.ones(T, bool)
        for p, (reg, i) in enumerate(self.bits[cid]):
            e0, e1 = E['%s%d' % (reg, i)]
            det = 1.0 - e0 - e1
            good = det > A.MIN_READOUT_CONTRAST
            ok &= good
            d = np.where(good, det, 1.0)
            Minv = np.empty((T, 2, 2))
            Minv[:, 0, 0] = (1.0 - e1) / d
            Minv[:, 0, 1] = -e1 / d
            Minv[:, 1, 0] = -e0 / d
            Minv[:, 1, 1] = (1.0 - e0) / d
            Y = np.moveaxis(X, p + 1, -1)
            Y = np.einsum('tij,t...j->t...i', Minv, Y)
            X = np.moveaxis(Y, -1, p + 1)
        return X.reshape(T, -1), ok

    def layout_values(self, F):
        """(T, n_scored) values of one layout (NaN where su3analysis gives no value); also the readout and the
        readout-corrected numbers."""
        E = self.readout(F)
        cache = {}
        rc = {}
        for (cid, q), (num, den) in self.need.items():
            if cid not in cache:
                cache[cid] = self.corrected(cid, F, E)
            X, ok = cache[cid]
            dn = X @ den
            with np.errstate(divide='ignore', invalid='ignore'):
                v = np.where(dn > 0, (X @ num) / np.where(dn > 0, dn, 1.0), np.nan)
            rc[(cid, q)] = np.where(ok, v, np.nan)
        T = next(iter(rc.values())).shape[0]
        vals = np.empty((T, len(self.scored)))
        for k, n in enumerate(self.scored):
            cid, q = n.split(':')
            v = rc[(cid, q)]
            if k in self.ref:
                rid, rq, rp = self.ref[k]
                rm = rc[(rid, rq)]
                with np.errstate(divide='ignore', invalid='ignore'):
                    v = np.where(np.isfinite(rm) & (np.abs(rm) >= self.floor), v * rp / rm, np.nan)
            vals[:, k] = v
        return vals, E, rc

    def evaluate(self, freqs):
        """freqs: {layout: {cid: (T, K) counts or probabilities}}.  Returns {'avg' (T, n), 'dev' (T, n), 'D' (T,)
        (inf where a scored number has no value), 'per_layout', 'readout'}."""
        per, ro = {}, {}
        for lab, F in freqs.items():
            Fl = {cid: np.atleast_2d(np.asarray(F[cid], float)) for cid in self.circuits}
            per[lab], ro[lab], _ = self.layout_values(Fl)
        stack = np.stack([per[l] for l in freqs])
        avg = stack.mean(0)                       # NaN propagates: a number missing on a layout has no average
        dev = avg - self.pred[None, :]
        ad = np.abs(dev)
        D = np.where(np.isnan(ad).any(1), np.inf, np.nanmax(np.where(np.isnan(ad), -1.0, ad), axis=1))
        return {'avg': avg, 'dev': dev, 'D': D, 'per_layout': per, 'readout': ro}


def draw_counts(dists, regs, circuits, shots_per_layout, trials, rng):
    out = {}
    for lab in sorted(dists):
        out[lab] = {}
        for cid in circuits:
            K = 2 ** sum(regs[cid].values())
            p = np.zeros(K)
            for key, w in dists[lab][cid].items():
                p[index_of_key(regs[cid], key)] += max(0.0, float(w))
            p /= p.sum()
            out[lab][cid] = rng.multinomial(int(shots_per_layout), p, size=int(trials))
    return out


def exact_freqs(dists, regs, circuits):
    """The exact probabilities as (1, K) arrays (infinite shots)."""
    out = {}
    for lab in sorted(dists):
        out[lab] = {}
        for cid in circuits:
            K = 2 ** sum(regs[cid].values())
            p = np.zeros(K)
            for key, w in dists[lab][cid].items():
                p[index_of_key(regs[cid], key)] += float(w)
            out[lab][cid] = p[None, :]
    return out


def counts_to_data(regs, counts, idx, stage, variant=None, lines=None):
    """Trial idx of the drawn counts as su3analysis input (every outcome key, zero counts included, in index
    order)."""
    lay = {}
    for lab, per in counts.items():
        c = {}
        for cid, arr in per.items():
            c[cid] = {key_of_index(regs[cid], j): int(arr[idx, j]) for j in range(arr.shape[1])}
        lay[lab] = {'counts': c}
        if lines:
            lay[lab]['physical_qubits'] = lines.get(lab)
    return A.make_data(stage, lay, variant=variant)


# ----------------------------------------------------------------------------------------------
# Stage 0
# ----------------------------------------------------------------------------------------------
class Stage0Engine:
    """Vectorised Stage 0 rule of su3analysis (raw counts): every deterministic circuit other than the two
    known-answer circuits decodes (most frequent outcome, first index on a tie) on each layout; every final readout
    error (fin0, fin1, rec0; e0 from s0_cal_fin0, e1 from s0_cal_fin1) below 0.05 on each layout; repeat agreement
    of a look on qubit k = mean over the two preparations of the raw fraction of runs whose mid bit equals the final
    read of qubit k; consequences against a threshold."""

    def __init__(self, preds=None):
        self.preds = preds if preds is not None else predictions(0)
        C = self.preds['circuits']
        self.regs, self.tabs, self.bits, self.expected = {}, {}, {}, {}
        for cid, e in C.items():
            regs = {r: int(e['registers'][r]) for r in A.REG_ORDER if r in e['registers']}
            self.regs[cid] = regs
            self.bits[cid], self.tabs[cid] = _bit_table(regs)
            if e['meta'].get('expected') is not None:
                self.expected[cid] = index_of_key(regs, e['meta']['expected'])
        self.circuits = sorted(self.regs)
        self.readout_max = A.default_params(0)['readout_max']

    def _col(self, cid, reg, i):
        return self.tabs[cid][:, self.bits[cid].index((reg, i))]

    def layout(self, F):
        out = {'decodes': {}}
        for cid, j in self.expected.items():
            out['decodes'][cid] = np.argmax(F[cid], axis=1) == j
        ro = {}
        for lab in A.FINAL_BITS[0]:
            reg, i = A._mat_bit(lab)
            c0, c1 = A.CAL_SOURCES[0][lab]
            p0 = (F[c0] @ self._col(c0, reg, i)) / F[c0].sum(1)
            p1 = (F[c1] @ self._col(c1, reg, i)) / F[c1].sum(1)
            ro[lab] = (p0, 1.0 - p1)
        out['readout'] = ro
        ag = {}
        for k in (0, 1):
            vs = []
            for b in (0, 1):
                cid = 's0_mcm_prep%d_%d' % (b, k)
                mid = self._col(cid, 'mid', 0)
                fin = self._col(cid, 'fin', k)
                vs.append((F[cid] @ (mid == fin).astype(float)) / F[cid].sum(1))
            ag['q%d' % k] = (vs[0] + vs[1]) / 2
        out['agreement'] = ag
        return out

    def evaluate(self, freqs, thresholds=AGREEMENT_THRESHOLDS):
        lays = {lab: self.layout({cid: np.atleast_2d(np.asarray(F[cid], float)) for cid in self.circuits})
                for lab, F in freqs.items()}
        known = A.KNOWN_ANSWER
        others_ok = np.all([lays[l]['decodes'][c] for l in lays for c in self.expected if c not in known], axis=0)
        known_ok = np.all([lays[l]['decodes'][c] for l in lays for c in self.expected if c in known], axis=0)
        ro_ok = np.all([(lays[l]['readout'][b][0] < self.readout_max) & (lays[l]['readout'][b][1] < self.readout_max)
                        for l in lays for b in A.FINAL_BITS[0]], axis=0)
        passed = others_ok & ro_ok
        cons = {}
        for thr in thresholds:
            q1 = np.any([lays[l]['agreement']['q1'] < thr for l in lays], axis=0)
            anyp = np.any([(lays[l]['agreement']['q0'] < thr) | (lays[l]['agreement']['q1'] < thr) for l in lays], axis=0)
            cons[thr] = {'recorded': q1, 'stage2_dropped': anyp}
        return {'pass': passed, 'decoding_ok': others_ok, 'known_ok': known_ok, 'readout_ok': ro_ok,
                'randomisation_off': (~known_ok) & others_ok, 'consequences': cons, 'layouts': lays}


# ----------------------------------------------------------------------------------------------
# equivalence with su3analysis
# ----------------------------------------------------------------------------------------------
def _close(a, b, tol):
    if a is None or (isinstance(a, float) and not math.isfinite(a)):
        return b is None or (isinstance(b, float) and not math.isfinite(b))
    if b is None or (isinstance(b, float) and not math.isfinite(b)):
        return False
    return abs(a - b) <= tol


def check_trials(stage, dists, shots_per_layout, n, rng, form='look', tau=0.05, tol=1e-12):
    """Draw n trials, analyse them by the vectorised path and by su3analysis.analyze_stage, and compare.
    Returns {'n', 'max_abs_difference', 'mismatches', ...}."""
    preds = predictions(stage)
    worst, bad = 0.0, []
    if stage == 0:
        eng = Stage0Engine(preds)
        counts = draw_counts(dists, eng.regs, eng.circuits, shots_per_layout, n, rng)
        res = eng.evaluate(counts, thresholds=(A.default_params(0)['agreement_min'],))
        thr = A.default_params(0)['agreement_min']
        for t in range(n):
            r = A.analyze_stage(0, counts_to_data(eng.regs, counts, t, 0), preds, {'nboot': 0, 'z3_comparison': False})
            checks = [('verdict', r['verdict'] == ('PASS' if res['pass'][t] else 'FAIL')),
                      ('known', r['rule']['known_answer_ok'] == bool(res['known_ok'][t])),
                      ('readout_ok', r['rule']['final_readout_ok'] == bool(res['readout_ok'][t])),
                      ('recorded', (r['consequences']['stage1_variant'] == 'recorded') == bool(res['consequences'][thr]['recorded'][t])),
                      ('dropped', (r['consequences']['stage2_looked_arms'] == 'dropped') == bool(res['consequences'][thr]['stage2_dropped'][t])),
                      ('randomisation', (r['consequences']['gate_randomisation'] == 'off') == bool(res['randomisation_off'][t]))]
            for lab in counts:
                for cid in eng.expected:
                    checks.append(('decode %s %s' % (lab, cid), r['decoding'][lab][cid]['decodes'] == bool(res['layouts'][lab]['decodes'][cid][t])))
                for k in (0, 1):
                    d = abs(r['repeat_agreement'][lab]['q%d' % k] - res['layouts'][lab]['agreement']['q%d' % k][t])
                    worst = max(worst, d)
                    checks.append(('agreement %s q%d' % (lab, k), d <= tol))
                for b in A.FINAL_BITS[0]:
                    for j, en in enumerate(('e0', 'e1')):
                        d = abs(r['readout'][lab][b][en] - res['layouts'][lab]['readout'][b][j][t])
                        worst = max(worst, d)
                        checks.append(('readout %s %s %s' % (lab, b, en), d <= tol))
            bad += ['trial %d: %s' % (t, nm) for nm, ok in checks if not ok]
        return {'stage': 0, 'n': n, 'shots_per_layout': shots_per_layout, 'max_abs_difference': worst,
                'mismatches': bad}
    eng = Engine(stage, preds, form)
    counts = eng.draw(dists, shots_per_layout, n, rng)
    res = eng.evaluate(counts)
    for t in range(n):
        r = A.analyze_stage(stage, counts_to_data(eng.regs, counts, t, stage, variant=form if stage == 1 else None),
                            preds, {'nboot': 0, 'tau': tau, 'stage1_variant': form, 'z3_comparison': False})
        rows = {x['name']: x for x in r['scored']}
        for k, nme in enumerate(eng.scored):
            a = rows[nme]['average']
            b = float(res['avg'][t, k])
            if not _close(a, b, tol):
                bad.append('trial %d %s: analyze %r, vectorised %r' % (t, nme, a, b))
            elif a is not None:
                worst = max(worst, abs(a - b))
            for lab in counts:
                a = rows[nme]['measured'][lab]
                b = float(res['per_layout'][lab][t, k])
                if not _close(a, b, tol):
                    bad.append('trial %d %s layout %s: analyze %r, vectorised %r' % (t, nme, lab, a, b))
                elif a is not None:
                    worst = max(worst, abs(a - b))
        Da = r['rule']['D'] if not r['rule']['missing'] else float('inf')
        Db = float(res['D'][t])
        if not ((math.isinf(Da) and math.isinf(Db)) or abs(Da - Db) <= tol):
            bad.append('trial %d D: analyze %r, vectorised %r' % (t, Da, Db))
        elif math.isfinite(Da):
            worst = max(worst, abs(Da - Db))
        vb = 'PASS' if Db <= tau + A.RULE_SLACK else 'FAIL'
        if r['verdict'] != vb:
            bad.append('trial %d verdict: analyze %s, vectorised %s' % (t, r['verdict'], vb))
        for lab in counts:
            for lb, (e0, e1) in res['readout'][lab].items():
                for en, arr in (('e0', e0), ('e1', e1)):
                    d = abs(r['readout'][lab][lb][en] - float(arr[t]))
                    worst = max(worst, d)
                    if d > tol:
                        bad.append('trial %d readout %s %s %s' % (t, lab, lb, en))
    return {'stage': stage, 'form': form, 'n': n, 'shots_per_layout': shots_per_layout, 'max_abs_difference': worst,
            'mismatches': bad}


def check_equivalence(n_per_case=40, log=print, cases=None):
    """The vectorised path against su3analysis.analyze_stage, on samples of trials of several device models,
    snapshots and shot counts (including small shot counts, where values go missing more often)."""
    cases = cases or [
        ('faithful', 'FakeMarrakesh', 0, 500), ('faithful', 'FakeKingston', 0, 1000), ('readout_x2', 'FakeAachen', 0, 500),
        ('midread_x2', 'FakeMarrakesh', 0, 1000),
        ('faithful', 'FakeMarrakesh', 1, 500), ('faithful', 'FakeKingston', 1, 2000), ('angles_0.9', 'FakeAachen', 1, 1000),
        ('z3fit_joint_wide', 'FakeMarrakesh', 1, 500), ('errors_x1.5', 'FakeKingston', 1, 4000),
        ('faithful', 'FakeAachen', 2, 500), ('z3_twin', 'FakeKingston', 2, 1000), ('z3fit_joint_near', 'FakeMarrakesh', 2, 2000),
        ('midread_x2', 'FakeAachen', 2, 500), ('twoq_x2', 'FakeMarrakesh', 2, 4000),
        ('faithful', 'FakeFez', 1, 1000), ('faithful', 'FakeFez', 2, 1000),
    ]
    rows = []
    for (model, snap, st, spl) in cases:
        d = load_dists(model, snap, st)['dists']
        forms = ('look', 'recorded') if st == 1 else (None,)
        for form in forms:
            rng = np.random.default_rng(_seed('check', model, snap, st, spl, form))
            t0 = time.time()
            r = check_trials(st, d, spl, n_per_case, rng, form=form or 'look')
            r.update(model=model, snapshot=snap, seconds=time.time() - t0)
            rows.append(r)
            if log:
                log('  check %s %s stage %d %s %d shots/layout: %d trials, max |diff| %.1e, %d mismatches' % (
                    model, snap, st, form or '', spl, n_per_case, r['max_abs_difference'], len(r['mismatches'])))
    # degenerate inputs: a calibration that makes a readout matrix singular, and a reference below the floor
    rows.append(_check_degenerate())
    return {'tolerance': 1e-12, 'cases': rows,
            'all_equal': all(not r['mismatches'] for r in rows),
            'max_abs_difference': max(r['max_abs_difference'] for r in rows),
            'n_trials': sum(r['n'] for r in rows)}


def _check_degenerate():
    """Trials built by hand in which a readout matrix is refused or a step reference falls below the floor: the
    vectorised path must give no value exactly where su3analysis gives none."""
    preds = predictions(1)
    eng = Engine(1, preds, 'look')
    d = load_dists('faithful', 'FakeMarrakesh', 1)['dists']
    rng = np.random.default_rng(5)
    counts = eng.draw(d, 400, 3, rng)
    # trial 0: cal_mid1 reads its mid bit as 0 half the time -> e1(mid0) = 0.5, contrast < 0.02 with e0 ~ 0.49
    c = counts['A']['s1_cal_mid1']
    K = c.shape[1]
    bit = eng.tabs['s1_cal_mid1'][:, eng.bits['s1_cal_mid1'].index(('mid', 0))]
    c[0] = 0
    c[0, np.where(bit == 0)[0][0]] = 200
    c[0, np.where(bit == 1)[0][0]] = 200
    c0 = counts['A']['s1_cal_mid0']
    c0[0] = 0
    c0[0, np.where(bit == 0)[0][0]] = 200
    c0[0, np.where(bit == 1)[0][0]] = 200
    # trial 1: refU n02 at g2 = 1.0 reads <A> = 0 on layout B (below the floor)
    r = counts['B']['s1_g100_refU_n02']
    tb = eng.tabs['s1_g100_refU_n02'][:, eng.bits['s1_g100_refU_n02'].index(('fin', 1))]
    r[1] = 0
    r[1, np.where(tb == 0)[0][0]] = 200
    r[1, np.where(tb == 1)[0][0]] = 200
    res = eng.evaluate(counts)
    bad, worst = [], 0.0
    for t in range(3):
        rr = A.analyze_stage(1, counts_to_data(eng.regs, counts, t, 1), preds, {'nboot': 0, 'z3_comparison': False})
        rows = {x['name']: x for x in rr['scored']}
        for k, nme in enumerate(eng.scored):
            a, b = rows[nme]['average'], float(res['avg'][t, k])
            if not _close(a, b, 1e-12):
                bad.append('degenerate trial %d %s: %r vs %r' % (t, nme, a, b))
            elif a is not None:
                worst = max(worst, abs(a - b))
        Da = rr['rule']['D'] if not rr['rule']['missing'] else float('inf')
        if not ((math.isinf(Da) and math.isinf(res['D'][t])) or abs(Da - res['D'][t]) <= 1e-12):
            bad.append('degenerate trial %d D' % t)
    n_missing = [int(np.isnan(res['avg'][t]).sum()) for t in range(3)]
    if n_missing[0] == 0 or n_missing[1] == 0:
        bad.append('degenerate trials did not produce missing values: %s' % n_missing)
    return {'stage': 1, 'form': 'look', 'model': 'faithful (hand-made degenerate calibration / reference)',
            'snapshot': 'FakeMarrakesh', 'n': 3, 'shots_per_layout': 400, 'missing_per_trial': n_missing,
            'max_abs_difference': worst, 'mismatches': bad}


# ----------------------------------------------------------------------------------------------
# one case of the study
# ----------------------------------------------------------------------------------------------
def _quantiles(D):
    qs = (0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99)
    Df = np.where(np.isfinite(D), D, 1e9)
    return {('%g' % q): float(np.quantile(Df, q)) if np.quantile(Df, q) < 1e8 else None for q in qs}


def q95_rank(D, p=PASS_TARGET):
    """The smallest tau at which the empirical pass rate is at least p (an order statistic of D), with a 95%
    interval from the binomial spread of the rank (normal approximation)."""
    T = len(D)
    s = np.sort(np.where(np.isfinite(D), D, np.inf))
    k = int(math.ceil(p * T)) - 1
    half = 1.96 * math.sqrt(T * p * (1 - p))
    lo, hi = max(0, int(math.floor(k - half))), min(T - 1, int(math.ceil(k + half)))
    f = lambda v: float(v) if np.isfinite(v) else None  # noqa: E731
    return f(s[k]), f(s[lo]), f(s[hi])


def summarise_rule(res, names, trials, exact=None):
    D = res['D']
    dev = res['dev']
    pass_tau = {('%.3f' % t): float(np.mean(D <= t + A.RULE_SLACK)) for t in TAUS}
    hist, _ = np.histogram(np.where(np.isfinite(D), D, 1e9), bins=list(HIST_EDGES) + [1e10])
    ad = np.abs(dev)
    finite = np.isfinite(D)
    worst = np.full(len(D), -1)
    worst[finite] = np.argmax(ad[finite], axis=1)
    dom = {names[k]: float(np.mean(worst == k)) for k in range(len(names))}
    per = []
    for k, n in enumerate(names):
        col = dev[:, k]
        ok = np.isfinite(col)
        per.append({'name': n, 'mean_deviation': float(np.mean(col[ok])) if ok.any() else None,
                    'sd_deviation': float(np.std(col[ok], ddof=1)) if ok.sum() > 1 else None,
                    'mean_abs_deviation': float(np.mean(np.abs(col[ok]))) if ok.any() else None,
                    'q95_abs_deviation': float(np.quantile(np.abs(col[ok]), 0.95)) if ok.any() else None,
                    'missing_fraction': float(1 - ok.mean()),
                    'fraction_setting_D': dom[n],
                    'exact_deviation': None if exact is None else exact[k]})
    q, qlo, qhi = q95_rank(D)
    return {'trials': int(trials), 'pass_probability': pass_tau, 'D_quantiles': _quantiles(D),
            'D_mean_finite': float(np.mean(D[finite])) if finite.any() else None,
            'missing_fraction': float(1 - finite.mean()),
            'tau95': q, 'tau95_interval': [qlo, qhi],
            'D_histogram': {'edges': list(HIST_EDGES), 'counts': [int(x) for x in hist[:-1]],
                            'overflow_or_missing': int(hist[-1])},
            'numbers': per}


def run_case(model, snapshot, stage, shots, trials=N_TRIALS, keep=False, seed_parts=None):
    """One (model, snapshot, stage, shots per logical circuit) case.  Stage 1 gives both forms (same draws).
    Returns {rule: summary} (+ 'D' arrays with keep=True).  The seed is _seed(BASE_SEED, model, snapshot, stage,
    shots, trials), or _seed(*seed_parts) when seed_parts is given."""
    dd = load_dists(model, snapshot, stage)
    dists = dd['dists']
    rng = np.random.default_rng(_seed(*(seed_parts or (BASE_SEED, model, snapshot, stage, shots, trials))))
    spl = int(shots) // 2
    out = {'source': dd['source'], 'source_sha256': dd['sha256'], 'lines': dd['lines']}
    if stage == 0:
        eng = Stage0Engine()
        counts = draw_counts(dists, eng.regs, eng.circuits, spl, trials, rng)
        res = eng.evaluate(counts)
        ex = eng.evaluate(exact_freqs(dists, eng.regs, eng.circuits))
        ag = {lab: {k: res['layouts'][lab]['agreement'][k] for k in ('q0', 'q1')} for lab in res['layouts']}
        ro = {lab: {b: v for b, v in res['layouts'][lab]['readout'].items()} for lab in res['layouts']}
        s = {'trials': int(trials), 'pass_probability': float(res['pass'].mean()),
             'decoding_ok_probability': float(res['decoding_ok'].mean()),
             'readout_ok_probability': float(res['readout_ok'].mean()),
             'known_answer_ok_probability': float(res['known_ok'].mean()),
             'randomisation_off_probability': float(res['randomisation_off'].mean()),
             'consequences': {('%.2f' % thr): {'recorded_probability': float(c['recorded'].mean()),
                                               'stage2_dropped_probability': float(c['stage2_dropped'].mean())}
                              for thr, c in res['consequences'].items()},
             'agreement': {lab: {k: {'exact': float(ex['layouts'][lab]['agreement'][k][0]),
                                     'mean': float(v.mean()), 'sd': float(v.std(ddof=1)),
                                     'min': float(v.min()), 'q01': float(np.quantile(v, 0.01))}
                                 for k, v in a.items()} for lab, a in ag.items()},
             'readout': {lab: {b: {'e0_exact': float(ex['layouts'][lab]['readout'][b][0][0]),
                                   'e1_exact': float(ex['layouts'][lab]['readout'][b][1][0]),
                                   'max_q99': float(max(np.quantile(v[0], 0.99), np.quantile(v[1], 0.99)))}
                               for b, v in r.items()} for lab, r in ro.items()},
             'exact_pass': bool(ex['pass'][0]),
             'failed_decodes_probability': {cid: float(1 - np.mean(np.all([res['layouts'][l]['decodes'][cid] for l in res['layouts']], axis=0)))
                                            for cid in eng.expected}}
        out['s0'] = s
        return out
    forms = ('look', 'recorded') if stage == 1 else ('look',)
    engs = {f: Engine(stage, None, f) for f in forms}
    circuits = sorted(set().union(*[set(e.circuits) for e in engs.values()]))
    regs = {}
    for e in engs.values():
        regs.update(e.regs)
    counts = draw_counts(dists, regs, circuits, spl, trials, rng)
    for f, eng in engs.items():
        res = eng.evaluate(counts)
        ex = eng.evaluate(exact_freqs(dists, eng.regs, eng.circuits))
        rule = 's2' if stage == 2 else ('s1_' + f)
        s = summarise_rule(res, eng.scored, trials, exact=[float(x) for x in ex['dev'][0]])
        s['D_exact'] = float(ex['D'][0]) if np.isfinite(ex['D'][0]) else None
        s['worst_exact'] = eng.scored[int(np.nanargmax(np.abs(ex['dev'][0])))] if np.isfinite(ex['D'][0]) else None
        out[rule] = s
        if keep:
            out[rule]['_D'] = res['D']
    return out


def confirm_case(model, snapshot, stage, shots=CONFIRM_SHOTS, trials=CONFIRM_TRIALS, chunk=CONFIRM_CHUNK):
    """Second estimate of a case's pass probabilities (SPEC amendment 11.12): `trials` trials drawn in chunks of
    `chunk`, chunk k with the fixed seed _seed(BASE_SEED, CONFIRM_SEED_TAG, model, snapshot, stage, shots, trials,
    k), independent of the case's first estimate.  Returns {rule: {'trials', 'seed', 'pass_probability' and
    'standard_error' (binomial, sqrt(p (1 - p) / trials)) for every tolerance of TAUS, 'tau95'}}."""
    Ds = {}
    done, k = 0, 0
    while done < trials:
        n = min(chunk, trials - done)
        r = run_case(model, snapshot, stage, shots, n, keep=True,
                     seed_parts=(BASE_SEED, CONFIRM_SEED_TAG, model, snapshot, stage, shots, trials, k))
        for rule in RULES:
            if rule in r:
                Ds.setdefault(rule, []).append(r[rule]['_D'])
        done += n
        k += 1
    out = {}
    for rule, parts in Ds.items():
        D = np.concatenate(parts)
        T = len(D)
        pp = {('%.3f' % t): float(np.mean(D <= t + A.RULE_SLACK)) for t in TAUS}
        out[rule] = {'trials': int(T),
                     'seed': '_seed(BASE_SEED, %r, model, snapshot, stage, shots, %d, k), chunk k of %d trials' % (
                         CONFIRM_SEED_TAG, trials, chunk),
                     'pass_probability': pp,
                     'standard_error': {kk: math.sqrt(p * (1.0 - p) / T) for kk, p in pp.items()},
                     'tau95': q95_rank(D)[0]}
    return out


# ----------------------------------------------------------------------------------------------
# the study
# ----------------------------------------------------------------------------------------------
def study(trials=N_TRIALS, log=print, models=None, shots=SHOTS, stage0_shots=STAGE0_SHOTS):
    if trials < MIN_TRIALS:
        raise ValueError('at least %d trials per case' % MIN_TRIALS)
    t0 = time.time()
    cases = {}
    D_store = {}
    for model in (models or MODELS):
        for snap in model_snapshots(model):
            for st in MODELS[model]['stages']:
                for S in (stage0_shots if st == 0 else shots):
                    r = run_case(model, snap, st, S, trials, keep=True)
                    for rule in [k for k in r if k in RULES + ('s0',)]:
                        if '_D' in r[rule]:
                            D_store[(model, snap, rule, S)] = r[rule].pop('_D')
                        cases.setdefault(model, {}).setdefault(snap, {}).setdefault(rule, {})['%d' % S] = dict(
                            r[rule], source=r['source'], source_sha256=r['source_sha256'])
                if log:
                    log('  %s %s stage %d done (%.0f s)' % (model, snap, st, time.time() - t0))
    # SPEC amendment 11.12: a second, larger estimate of every faithful case at 4,000 shots, beside the first
    if 'faithful' in cases and CONFIRM_SHOTS in shots:
        for snap in model_snapshots('faithful'):
            for st in (1, 2):
                c = confirm_case('faithful', snap, st)
                for rule, v in c.items():
                    first = cases['faithful'][snap][rule]['%d' % CONFIRM_SHOTS]
                    n1 = first['trials']
                    v['standard_error_of_first_estimate'] = {
                        kk: math.sqrt(p * (1.0 - p) / n1) for kk, p in first['pass_probability'].items()}
                    first['second_estimate'] = v
                if log:
                    log('  faithful %s stage %d: second estimate, %d trials (%.0f s)' % (
                        snap, st, CONFIRM_TRIALS, time.time() - t0))
    out = {'framing': FRAMING, 'method': __doc__.split('DEVICE MODELS')[0].split('METHOD (SPEC 7)')[1].strip(),
           'trials_per_case': trials, 'shots_per_logical_circuit': list(shots), 'stage0_shots': list(stage0_shots),
           'second_estimate': {'trials': CONFIRM_TRIALS, 'shots_per_logical_circuit': CONFIRM_SHOTS,
                               'cases': 'faithful device, Stage 1 (looked and recorded) and Stage 2, every snapshot '
                                        '(FakeFez included)', 'seed_tag': CONFIRM_SEED_TAG,
                               'stored_as': "cases.faithful.<snapshot>.<rule>['%d'].second_estimate" % CONFIRM_SHOTS},
           'joint_fit_note': JOINT_FIT_NOTE,
           'taus': list(TAUS), 'pass_target': PASS_TARGET, 'power_target': POWER_TARGET,
           'models': {m: {k: (v if k != 'fits' else {str(s): {('%g' % g): l for g, l in p.items()} for s, p in v.items()})
                          for k, v in MODELS[m].items() if k != 'source'} for m in (models or MODELS)},
           'z3_theories': {m: {str(s): {('%g' % g): dict(e=v[0], x=v[1], fit=v[2], margin_exact=v[3], margin_raw=v[4],
                                                       numbers=v[5]) for g, v in p.items()}
                               for s, p in z3_theories(m).items()} for m in (models or MODELS) if MODELS[m]['kind'] == 'z3'},
           'snapshots': list(SNAPSHOTS), 'extra_snapshots': list(EXTRA_SNAPSHOTS),
           'cases': cases}
    out['derived'] = derive(out, D_store)
    out['recommendation'] = recommend(out)
    out['seconds'] = time.time() - t0
    return out


def _p(study_, model, snap, rule, S, tau):
    try:
        return study_['cases'][model][snap][rule]['%d' % S]['pass_probability']['%.3f' % tau]
    except KeyError:
        return None


def derive(st, D_store):
    """Smallest grid tolerance with faithful >= 95% on every snapshot, per rule and shots; the powers there; joint
    pass probabilities; dominance; systematic against statistical; sensitivity."""
    shots = st['shots_per_logical_circuit']
    models = list(st['cases'])
    d = {'tau_star': {}, 'power': {}, 'joint': {}, 'systematic_vs_statistical': {}, 'dominant_numbers': {},
         'sensitivity': {}}
    for rule in RULES:
        d['tau_star'][rule] = {}
        d['power'][rule] = {}
        for S in shots:
            per_snap = {}
            for snap in SNAPSHOTS:
                c = st['cases']['faithful'][snap][rule]['%d' % S]
                per_snap[snap] = {'tau95': c['tau95'], 'tau95_interval': c['tau95_interval'],
                                  'D_exact': c['D_exact']}
            grid = None
            for t in TAUS:
                if all(_p(st, 'faithful', s, rule, S, t) >= PASS_TARGET for s in SNAPSHOTS):
                    grid = t
                    break
            cont = [v['tau95'] for v in per_snap.values()]
            cont = max(cont) if all(x is not None for x in cont) else None
            fez = st['cases']['faithful'].get('FakeFez', {}).get(rule, {}).get('%d' % S)
            d['tau_star'][rule]['%d' % S] = {'grid_tau': grid, 'continuous_tau95_max_over_snapshots': cont,
                                             'per_snapshot': per_snap,
                                             'fez_tau95': fez['tau95'] if fez else None,
                                             'fez_pass_at_grid_tau': (fez['pass_probability']['%.3f' % grid]
                                                                      if (fez and grid is not None) else None)}
            pw = {}
            if grid is not None:
                for m in models:
                    if m == 'faithful' or rule not in next(iter(st['cases'][m].values())):
                        continue
                    pw[m] = {s: 1.0 - _p(st, m, s, rule, S, grid) for s in SNAPSHOTS if s in st['cases'][m]}
            d['power'][rule]['%d' % S] = {'tau': grid, 'fail_probability': pw}
        # systematic vs statistical: faithful
        d['systematic_vs_statistical'][rule] = {}
        for snap in SNAPSHOTS:
            for S in shots:
                c = st['cases']['faithful'][snap][rule]['%d' % S]
                sds = [x['sd_deviation'] for x in c['numbers'] if x['sd_deviation'] is not None]
                ex = [abs(x['exact_deviation']) for x in c['numbers'] if x['exact_deviation'] is not None]
                d['systematic_vs_statistical'][rule].setdefault(snap, {})['%d' % S] = {
                    'D_infinite_shots': c['D_exact'], 'worst_infinite_shots': c['worst_exact'],
                    'D_median': c['D_quantiles']['0.5'], 'D_q95': c['tau95'],
                    'statistical_excess_q95': (c['tau95'] - c['D_exact']) if (c['tau95'] is not None and c['D_exact'] is not None) else None,
                    'median_sd_of_a_number': float(np.median(sds)) if sds else None,
                    'largest_sd_of_a_number': float(max(sds)) if sds else None,
                    'largest_abs_bias_of_a_number': float(max(ex)) if ex else None}
        # dominance (faithful, all snapshots pooled, per shots)
        d['dominant_numbers'][rule] = {}
        for S in shots:
            acc = {}
            for snap in SNAPSHOTS:
                for x in st['cases']['faithful'][snap][rule]['%d' % S]['numbers']:
                    acc[x['name']] = acc.get(x['name'], 0.0) + x['fraction_setting_D'] / len(SNAPSHOTS)
            top = sorted(acc.items(), key=lambda kv: -kv[1])[:8]
            d['dominant_numbers'][rule]['%d' % S] = [{'name': k, 'fraction_setting_D': v} for k, v in top]
    # joint pass of Stage 1 (look) and Stage 2 at the grid taus of the same shots (independent jobs)
    for S in shots:
        t1 = d['tau_star']['s1_look']['%d' % S]['grid_tau']
        t2 = d['tau_star']['s2']['%d' % S]['grid_tau']
        row = {'tau1': t1, 'tau2': t2, 'pass_both': {}}
        if t1 is not None and t2 is not None:
            for m in models:
                if 's1_look' not in next(iter(st['cases'][m].values())):
                    continue
                row['pass_both'][m] = {s: _p(st, m, s, 's1_look', S, t1) * _p(st, m, s, 's2', S, t2)
                                       for s in SNAPSHOTS if s in st['cases'][m]}
        d['joint']['%d' % S] = row
    # sensitivity: smallest grid tau where each model passes >= 95% on every snapshot
    for rule in RULES:
        d['sensitivity'][rule] = {}
        for S in shots:
            row = {}
            for m in ('faithful', 'errors_x1.5', 'twoq_x2', 'readout_x2', 'midread_x2'):
                if m not in st['cases']:
                    continue
                g = None
                for t in TAUS:
                    if all(_p(st, m, s, rule, S, t) >= PASS_TARGET for s in SNAPSHOTS):
                        g = t
                        break
                cont = []
                for s in SNAPSHOTS:
                    cont.append(st['cases'][m][s][rule]['%d' % S]['tau95'])
                row[m] = {'grid_tau': g, 'continuous_tau95_max': (max(cont) if all(c is not None for c in cont) else None),
                          'per_snapshot_tau95': dict(zip(SNAPSHOTS, cont))}
            d['sensitivity'][rule]['%d' % S] = row
    return d


def recommend(st):
    """The recommendation, by a rule stated here and applied to the study's numbers:
      - tau_k(S) = the smallest tolerance on the 0.005 grid at which the faithful device passes Stage k's rule at
        least 95% on every one of the three snapshots, at S shots per logical circuit;
      - S (one shot count for Stages 1 and 2) = the largest of SHOTS whose three-job cost with the factor 1.5 stays
        within 460 s (the time the design note estimates is free), Stage 0 at 2,000;
      - then every requirement of the design is checked at (tau1, tau2, S), and those not met are listed."""
    shots = st['shots_per_logical_circuit']
    d = st['derived']
    budget = 460.0
    choice = None
    for S in sorted(shots):
        c = cost_seconds(2000, S, S)
        if c['seconds_x1.5'] <= budget:
            choice = S
    S = choice or min(shots)
    t1 = d['tau_star']['s1_look']['%d' % S]['grid_tau']
    t2 = d['tau_star']['s2']['%d' % S]['grid_tau']
    tr = d['tau_star']['s1_recorded']['%d' % S]['grid_tau']
    req = []
    reported = []

    def P(m, rule, tau):
        return {s: _p(st, m, s, rule, S, tau) for s in SNAPSHOTS if m in st['cases'] and s in st['cases'][m]}

    if t1 is not None and t2 is not None:
        a1, a2 = P('angles_0.9', 's1_look', t1), P('angles_0.9', 's2', t2)
        req.append(dict(requirement='a device with every angle 10% short mostly fails Stage 1',
                        pass_probability=a1, met=all(v < 0.5 for v in a1.values())))
        req.append(dict(requirement='a device with every angle 10% short mostly fails Stage 2',
                        pass_probability=a2, met=all(v < 0.5 for v in a2.values())))
        m1, m2 = P('midread_x2', 's1_look', t1), P('midread_x2', 's2', t2)
        reported.append(dict(case='a device whose mid-run read is twice as bad (SPEC amendment 8: no rule is '
                                  'required to catch it; the in-job calibration absorbs it)',
                             pass_probability={'stage1': m1, 'stage2': m2}))
        z = P('z3_twin', 's2', t2)
        req.append(dict(requirement='a device running the Z3 twin fails Stage 2 at least 9 times in 10',
                        pass_probability=z, met=all(v <= 0.1 for v in z.values())))
        for m in ('z3fit_joint_wide', 'z3fit_joint_near', 'z3fit_joint_double'):
            if m not in st['cases']:
                continue
            pb = {s: P(m, 's1_look', t1)[s] * P(m, 's2', t2)[s] for s in SNAPSHOTS}
            reported.append(dict(case='the best-fitting Z3 theory of the same form at g2 = 1.5 (%s) passes Stages 1 '
                                      'and 2 taken together (SPEC amendment 7b: reported without a verdict; for '
                                      'comparison with the design\'s 1-in-10 aim)' % m,
                                 pass_probability=pb, at_most_one_in_ten=all(v <= 0.1 for v in pb.values())))
        if 'z3fit_stagewise' in st['cases']:
            p1, p2 = P('z3fit_stagewise', 's1_look', t1), P('z3fit_stagewise', 's2', t2)
            reported.append(dict(case='a Z3 theory fitted to each stage separately passes each stage alone',
                                 pass_probability={'stage1': p1, 'stage2': p2}))
        f1, f2 = P('faithful', 's1_look', t1), P('faithful', 's2', t2)
        req.append(dict(requirement='the faithful device passes each stage at least 95% on every snapshot',
                        pass_probability={'stage1': f1, 'stage2': f2},
                        met=all(v >= PASS_TARGET for v in list(f1.values()) + list(f2.values()))))
    check95 = faithful_95_check(st, S, t1, t2)
    cost = cost_seconds(2000, S, S)
    cost_rec = cost_seconds(2000, S, S, 'recorded')
    alt = {('%d' % s): dict(tau1=d['tau_star']['s1_look']['%d' % s]['grid_tau'],
                            tau2=d['tau_star']['s2']['%d' % s]['grid_tau'],
                            cost=cost_seconds(2000, s, s)) for s in shots}
    return {'rule': recommend.__doc__.strip(), 'shots_per_logical_circuit': S, 'shots_stage0': 2000,
            'tau1': t1, 'tau2': t2, 'tau1_recorded_form': tr, 'budget_seconds_assumed': budget,
            'cost': cost, 'cost_if_stage1_recorded': cost_rec, 'cost_note': BUDGET_NOTE,
            'alternatives': alt, 'requirements': req, 'reported_cases': reported,
            'joint_faithful_stage1_then_stage2': d['joint']['%d' % S]['pass_both'].get('faithful'),
            'requirements_not_met': [r['requirement'] for r in req if not r['met']],
            'faithful_95_check': check95}


def faithful_95_check(st, S, t1, t2):
    """SPEC amendment 11.12: for every faithful case at S shots (Stage 1 looked and recorded at tau1, Stage 2 at
    tau2; the three snapshots and FakeFez), the 10,000-trial pass probability, the 40,000-trial second estimate and
    its binomial standard error, and whether the second estimate meets 95%; then the plain statement of which cases
    meet it and which do not.  The tolerances are not changed by this check."""
    rows, meet, below = [], [], []
    if t1 is None or t2 is None:
        return {'rows': rows, 'statement': 'no tolerance on the grid'}
    names = {'s1_look': 'Stage 1 looked form', 's1_recorded': 'Stage 1 recorded form', 's2': 'Stage 2'}
    for rule in RULES:
        tau = t2 if rule == 's2' else t1
        for snap in SNAPSHOTS + EXTRA_SNAPSHOTS:
            c = st['cases'].get('faithful', {}).get(snap, {}).get(rule, {}).get('%d' % S)
            if c is None:
                continue
            k = '%.3f' % tau
            se2 = c.get('second_estimate')
            p2 = se2['pass_probability'][k] if se2 else None
            err = se2['standard_error'][k] if se2 else None
            p1 = c['pass_probability'][k]
            best = p2 if p2 is not None else p1
            ok = best >= PASS_TARGET
            row = dict(rule=rule, snapshot=snap, tau=tau, pass_10000=p1,
                       standard_error_10000=math.sqrt(p1 * (1 - p1) / c['trials']),
                       pass_40000=p2, standard_error_40000=err, meets_95=ok,
                       information_only=snap in EXTRA_SNAPSHOTS)
            rows.append(row)
            txt = '%s on %s at tau %.3f: %.4f +- %.4f (%d trials)' % (
                names[rule], snap, tau, best, err if err is not None else row['standard_error_10000'],
                se2['trials'] if se2 else c['trials'])
            if snap in EXTRA_SNAPSHOTS:
                txt += ' [information only: not one of the three snapshots the tolerances are set on]'
            (meet if ok else below).append(txt)
    statement = ('The faithful device at %d shots per logical circuit, by the %s-trial estimates: meets 95%% -- %s.  '
                 'Does NOT meet 95%% -- %s.  tau1 = %.3f applies to both Stage 1 forms and is not changed '
                 '(SPEC amendment 11.12).' % (S, '40,000' if any(r['pass_40000'] is not None for r in rows) else '10,000',
                                               '; '.join(meet) or 'none', '; '.join(below) or 'none', t1))
    return {'rows': rows, 'meets_95': meet, 'below_95': below, 'statement': statement}


def stage0_summary(st):
    out = {}
    for m, per in st['cases'].items():
        for snap, rules in per.items():
            if 's0' not in rules:
                continue
            for S, c in rules['s0'].items():
                out.setdefault(m, {}).setdefault(snap, {})[S] = {
                    'pass': c['pass_probability'], 'decoding_ok': c['decoding_ok_probability'],
                    'readout_ok': c['readout_ok_probability'], 'known_answer_ok': c['known_answer_ok_probability'],
                    'randomisation_off': c['randomisation_off_probability'],
                    'consequences': c['consequences'],
                    'lowest_exact_agreement': min(a[k]['exact'] for a in c['agreement'].values() for k in ('q0', 'q1')),
                    'lowest_sampled_agreement': min(a[k]['min'] for a in c['agreement'].values() for k in ('q0', 'q1'))}
    return out


# ----------------------------------------------------------------------------------------------
# text tables
# ----------------------------------------------------------------------------------------------
def _f(v, d=3):
    if v is None:
        return '--'
    return '%.*f' % (d, v)


def format_tables(st):
    L = []
    L.append('SU(3) one-plaquette device test, round 1 -- pass-rate study (SPEC section 7)')
    L.append(FRAMING)
    L.append('trials per case: %d; shots per logical circuit (half per layout): %s; tolerances %s .. %s' % (
        st['trials_per_case'], st['shots_per_logical_circuit'], TAUS[0], TAUS[-1]))
    se = st.get('second_estimate')
    if se:
        L.append('second estimate (SPEC amendment 11.12): %d trials with another fixed seed for every faithful case at '
                 '%d shots (Stage 1 looked and recorded, Stage 2; every snapshot, FakeFez included)' % (
                     se['trials'], se['shots_per_logical_circuit']))
    L.append('Z3 device models: ' + st.get('joint_fit_note', JOINT_FIT_NOTE))
    for m, per in st.get('z3_theories', {}).items():
        L.append('  %-18s %s' % (m, '; '.join(
            'stage %s g2 %s: e %.5f x %+.5f (%s, %.4f as analysed, raw %s)' % (
                s_, g, v['e'], v['x'], v['fit'], v['margin_exact'], _f(v.get('margin_raw'), 4))
            for s_, pg in sorted(per.items()) for g, v in sorted(pg.items()))))
    L.append('')
    for rule in RULES:
        L.append('==== %s: pass probability by tolerance ====' % rule)
        L.append('%-18s %-14s %6s ' % ('model', 'snapshot', 'shots') + ' '.join('%5.3f' % t for t in TAUS) +
                 '   D_inf  tau95')
        for m, per in st['cases'].items():
            for snap, rules in per.items():
                if rule not in rules:
                    continue
                for S, c in rules[rule].items():
                    L.append('%-18s %-14s %6s ' % (m, snap, S) + ' '.join(
                        '%5.3f' % c['pass_probability']['%.3f' % t] for t in TAUS) + '  %s  %s' % (
                        _f(c['D_exact'], 4), _f(c['tau95'], 4)))
        L.append('')
    d = st['derived']
    L.append('==== smallest grid tolerance with the faithful device passing >= 95% on every snapshot ====')
    for rule in RULES:
        for S, r in d['tau_star'][rule].items():
            L.append('%-12s %6s shots: tau = %s (continuous %s; per snapshot %s; FakeFez tau95 %s, pass at tau %s)' % (
                rule, S, _f(r['grid_tau']), _f(r['continuous_tau95_max_over_snapshots'], 4),
                ', '.join('%s %s' % (s[4:], _f(v['tau95'], 4)) for s, v in r['per_snapshot'].items()),
                _f(r['fez_tau95'], 4), _f(r['fez_pass_at_grid_tau'])))
    L.append('')
    if se:
        L.append('==== faithful device at %d shots: first estimate (%d trials) and second estimate (%d trials, another '
                 'seed), pass probability +- binomial standard error ====' % (
                     se['shots_per_logical_circuit'], st['trials_per_case'], se['trials']))
        for rule in RULES:
            for snap in SNAPSHOTS + EXTRA_SNAPSHOTS:
                c = st['cases'].get('faithful', {}).get(snap, {}).get(rule, {}).get('%d' % se['shots_per_logical_circuit'])
                if not c or 'second_estimate' not in c:
                    continue
                c2 = c['second_estimate']
                L.append('%-12s %-14s ' % (rule, snap) + '  '.join(
                    'tau %s: %.4f+-%.4f / %.4f+-%.4f' % (k, c['pass_probability'][k], c2['standard_error_of_first_estimate'][k],
                                                       c2['pass_probability'][k], c2['standard_error'][k])
                    for k in ('0.035', '0.040', '0.045', '0.050', '0.055')))
        L.append('')
    L.append('==== power (probability of failing) at that tolerance ====')
    for rule in RULES:
        for S, r in d['power'][rule].items():
            L.append('%-12s %6s shots, tau %s:' % (rule, S, _f(r['tau'])))
            for m, v in r['fail_probability'].items():
                L.append('    %-18s %s' % (m, ', '.join('%s %s' % (s[4:], _f(x)) for s, x in v.items())))
    L.append('')
    L.append('==== pass both Stage 1 (look) and Stage 2 at (tau1, tau2) of the same shots ====')
    for S, r in d['joint'].items():
        L.append('%6s shots, tau1 %s, tau2 %s:' % (S, _f(r['tau1']), _f(r['tau2'])))
        for m, v in r['pass_both'].items():
            L.append('    %-18s %s' % (m, ', '.join('%s %s' % (s[4:], _f(x)) for s, x in v.items())))
    L.append('')
    L.append('==== systematic (infinite shots) against statistical, faithful device ====')
    for rule in RULES:
        for snap, per in d['systematic_vs_statistical'][rule].items():
            for S, r in per.items():
                L.append('%-12s %-14s %6s: D_inf %s (%s); D median %s; D q95 %s; median sd of a number %s; largest sd %s' % (
                    rule, snap, S, _f(r['D_infinite_shots'], 4), r['worst_infinite_shots'], _f(r['D_median'], 4),
                    _f(r['D_q95'], 4), _f(r['median_sd_of_a_number'], 4), _f(r['largest_sd_of_a_number'], 4)))
    L.append('')
    L.append('==== numbers that set D (faithful, fraction of trials, three snapshots pooled) ====')
    for rule in RULES:
        for S, top in d['dominant_numbers'][rule].items():
            L.append('%-12s %6s: %s' % (rule, S, '; '.join('%s %.2f' % (x['name'], x['fraction_setting_D']) for x in top[:5])))
    L.append('')
    L.append('==== sensitivity: smallest grid tau with >= 95% pass on every snapshot ====')
    for rule in RULES:
        for S, row in d['sensitivity'][rule].items():
            L.append('%-12s %6s: %s' % (rule, S, '; '.join('%s %s (cont. %s)' % (m, _f(v['grid_tau']), _f(v['continuous_tau95_max'], 4))
                                                          for m, v in row.items())))
    L.append('')
    L.append('==== Stage 0 ====')
    for m, per in stage0_summary(st).items():
        for snap, rows in per.items():
            for S, r in rows.items():
                L.append('%-12s %-14s %5s: pass %s (decoding %s, readout %s); known-answer ok %s; lowest agreement exact %s sampled %s; '
                         'recorded fires %s; Stage 2 drop fires %s' % (
                             m, snap, S, _f(r['pass']), _f(r['decoding_ok']), _f(r['readout_ok']), _f(r['known_answer_ok']),
                             _f(r['lowest_exact_agreement'], 4), _f(r['lowest_sampled_agreement'], 4),
                             ', '.join('%s:%s' % (t, _f(c['recorded_probability'])) for t, c in r['consequences'].items()),
                             ', '.join('%s:%s' % (t, _f(c['stage2_dropped_probability'])) for t, c in r['consequences'].items())))
    L.append('')
    rec = st['recommendation']
    L.append('==== recommendation ====')
    L.append(rec['rule'])
    L.append('shots per logical circuit %d (Stage 0: %d); tau1 %s (recorded form %s); tau2 %s' % (
        rec['shots_per_logical_circuit'], rec['shots_stage0'], _f(rec['tau1']), _f(rec['tau1_recorded_form']), _f(rec['tau2'])))
    L.append('cost: %d shots, %.0f s; with the factor 1.5: %.0f s (Stage 1 recorded: %.0f / %.0f s)' % (
        rec['cost']['total_shots'], rec['cost']['seconds'], rec['cost']['seconds_x1.5'],
        rec['cost_if_stage1_recorded']['seconds'], rec['cost_if_stage1_recorded']['seconds_x1.5']))
    for S, a in rec['alternatives'].items():
        L.append('  at %s shots: tau1 %s, tau2 %s, %.0f s (x1.5: %.0f s)' % (S, _f(a['tau1']), _f(a['tau2']),
                                                                         a['cost']['seconds'], a['cost']['seconds_x1.5']))
    for r in rec['requirements']:
        L.append('  [%s] %s: %s' % ('met' if r['met'] else 'NOT MET', r['requirement'], json.dumps(r['pass_probability'])))
    L.append('  faithful device passes Stage 1 and then Stage 2 (Stage 2 sent only after a Stage 1 pass): %s' % (
        json.dumps(rec.get('joint_faithful_stage1_then_stage2'))))
    for r in rec.get('reported_cases', []):
        L.append('  [reported] %s: %s' % (r['case'], json.dumps(r['pass_probability'])))
    chk = rec.get('faithful_95_check')
    if chk and chk.get('rows'):
        L.append('  95% check of the faithful device (SPEC amendment 11.12):')
        L.append('    meets 95%%: %s' % ('; '.join(chk['meets_95']) or 'none'))
        L.append('    does NOT meet 95%%: %s' % ('; '.join(chk['below_95']) or 'none'))
        L.append('    ' + chk['statement'])
    return '\n'.join(L) + '\n'


# ----------------------------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------------------------
def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='pass-rate study (offline)')
    ap.add_argument('cmd', choices=('compute', 'check', 'study'))
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--trials', type=int, default=N_TRIALS)
    ap.add_argument('--check-trials', type=int, default=40)
    ap.add_argument('--out', default=OUT_DIR)
    a = ap.parse_args(argv)
    log = lambda m: print(m, flush=True)  # noqa: E731
    if a.cmd == 'compute':
        compute_all(a.workers, log)
        return 0
    if a.cmd == 'check':
        r = check_equivalence(a.check_trials, log)
        _dump(os.path.join(a.out, 'equivalence.json'), dict(framing=FRAMING, **r))
        log('all equal: %s; max |difference| %.2e over %d trials' % (r['all_equal'], r['max_abs_difference'], r['n_trials']))
        return 0 if r['all_equal'] else 1
    st = study(a.trials, log)
    st['stage0'] = stage0_summary(st)
    _dump(os.path.join(a.out, 'study.json'), st)
    with open(os.path.join(a.out, 'tables.txt'), 'w') as f:
        f.write(format_tables(st))
    log(format_tables(st))
    return 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
