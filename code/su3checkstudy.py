"""su3checkstudy.py -- round 2's stored study of the check of a line (DESIGN_FINAL R18 (ii)), the caution that stands
beside its figures, and the table of R20.  A device test: every circuit's outcome on a perfect device is fixed by the
circuit and computed beforehand; this module asks how often the pre-registered check of a line passes when shot noise
is drawn from the package's model of a stored device snapshot.  Offline and classical: it uses only the snapshots
stored in qiskit-ibm-runtime's fake provider and files stored in this package; nothing contacts any service.

WHAT IS STUDIED
---------------
The check of a line (R6) is round 1's Stage 0 rule on that line alone, from raw counts:
  (a) every Stage 0 circuit with a certain outcome OTHER THAN the two known-answer circuits has that outcome as its
      most frequent one, mid-run bit included, strictly (a tie with another outcome does not pass; a circuit with
      fewer runs than were sent does not pass);
  (b) every final readout error of the line's three qubits (fin0, fin1, rec0), both kinds, is below 0.050.
Nothing else enters it.  Stage 0 of round 2 passes when at least two of the six candidates pass (R7); Stages 1 and 2
use the first two passing candidates in rank order (R8); round 1's three consequences are computed on those two (R9).

For each of the four stored snapshots (su3rehearse.SNAPSHOTS: FakeMarrakesh, FakeKingston, FakeAachen, FakeFez):
  1. the six candidates = su3isa.rank_lines(backend)['candidates'] (the greedy disjoint lines of round 1's ranking);
  2. the exact noisy outcome probabilities of the sixteen Stage 0 circuits on each candidate, by the package's model
     (su3rehearse: the circuits transpiled for the line with the idle delay computed once over all six lines,
     scheduled, and simulated exactly on a density matrix with Aer's noise model of the snapshot; the rehearsal's
     averaged readout error).  Lines A and B are compared with the stored rehearsal/<snapshot>/faithful/
     stage0_exact.json, and the largest difference is stored;
  3. TRIALS independent trials per line, 1,000 runs per circuit (multinomial, su3passrates.draw_counts), each line
     with its own fixed seed; the check evaluated by a vectorised path (LineCheck); per line: how often it passes,
     which condition fails when it fails (per circuit, per readout bit), how often the known-answer circuits fail,
     the distribution of the smallest share of the certain outcome over the line's sixteen circuits (reported only);
     over the six lines of a trial: how many pass, how often at least two pass (R7), which two are selected (R8),
     and how often each of round 1's three consequences applies to the selected two (R9; reported only).
The lines of one trial are drawn independently (the model has no crosstalk and no drift).

THE CROSS-CHECK (cannot drift from the rule it studies)
-------------------------------------------------------
cross_check() draws trials of six lines, evaluates them with LineCheck and select(), and runs su3analysis.analyze_stage
with params['candidates'] (round 2's candidate rule, the code the runner uses) on the same counts; line by line,
"passes the check", the known-answer outcome, the readout errors, the repeat agreements and the shares must agree, and
so must the number passing, the verdict, the selected lines and the three consequences on them.  Besides the four
snapshots' faithful pools it uses stress pools (built from stored files only: the stored A and B distributions of
each snapshot, and round 1's measured frequencies of its lines A and B taken as true probabilities) in which one
circuit of a line sits on a knife edge: a tie for the most frequent outcome, a readout error near 0.050, a
known-answer circuit near a tie, a repeat agreement near 0.95; so the cross-check meets lines that fail, ties,
selections other than (A, B), Stage 0 FAILs and every consequence.  study() refuses to write when any trial differs.

THE CAUTION (stored beside the figures)
---------------------------------------
Round 1's real line A, under its own calibration snapshot (round1_record/hardware_run/lines.json), simulated from
the files round 1 sent (round1_record/isa/ibm_marrakesh, stage 0) by su3devicecheck.exported_distributions, in both
readout models (averaged: the stored studies' model; separate: the snapshot's two kinds of readout error), against
what round 1 measured (round1_record/hardware_run/stage0/counts.json): the share of the certain outcome per circuit,
the smallest of each, the gap per circuit.  Line B is shown beside it.  The model is optimistic for the look and
known-answer circuits, so the pass rates of faithful lines here are most likely too high for real lines (judged from
one healthy line in one job; no bound has been shown).

R20
---
send_chance_round1(b) = (1 - b)^2 and send_chance_round2(b) = P(at least 2 of 6 pass) for lines failing
independently with chance b, as exact fractions (fractions.Fraction).

API
---
LineCheck(preds=None)                      .evaluate({cid: (T, K) counts}) -> per-trial arrays of the check
select(per_line)                           first two passing lines per trial and the consequences on them
candidate_dists(snapshot)                  the six candidates and their exact Stage 0 distributions (needs qiskit)
study_snapshot(snapshot, cd, trials)       the figures of one snapshot
caution(trials)                            round 1's line A (and B): model against measured (needs qiskit)
cross_check(pools, n, seed_tag)            vectorised path against su3analysis.analyze_stage
stress_pools()                             the stress pools of the cross-check (stored files only, no qiskit)
study(trials=TRIALS, cross_n=CROSS_N)      the whole document (dict); format_text(doc) -> str
r20_table()                                the table of R20 (exact fractions)
Command line (offline):
    <python> -I -B code/su3checkstudy.py run [--trials N] [--cross N] [--out DIR]   writes study.json and study.txt
    <python> -I -B code/su3checkstudy.py verify                                      recomputes both and compares them
                                                                                    byte for byte with the stored ones;
                                                                                    a file beside them is flagged
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from fractions import Fraction
from math import comb

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np

import su3manifest as MF
import su3analysis as A
import su3passrates as SP

ROOT = os.path.dirname(_HERE)
OUT_DIR = os.path.join(ROOT, 'rehearsal', 'checkstudy')
STUDY_JSON = 'study.json'
STUDY_TXT = 'study.txt'
ROUND1_LINES = os.path.join(ROOT, 'round1_record', 'hardware_run', 'lines.json')
ROUND1_COUNTS = os.path.join(ROOT, 'round1_record', 'hardware_run', 'stage0', 'counts.json')
ROUND1_EXPORT = os.path.join(ROOT, 'round1_record', 'isa', 'ibm_marrakesh')

SNAPSHOTS = ('FakeMarrakesh', 'FakeKingston', 'FakeAachen', 'FakeFez')     # su3rehearse.SNAPSHOTS (asserted)
LABELS = ('A', 'B', 'C', 'D', 'E', 'F')
N_CANDIDATES = len(LABELS)
MIN_PASSING = A.CANDIDATES_USED                                   # 2 (R7, R8)
SHOTS = int(MF.PARAMS['shots']['per_layout']['stage0'])           # 1000 runs per circuit per line (R5)
TRIALS = 100000
CROSS_N = 400                       # trials per pool compared with su3analysis in the stored study
BASE_SEED = 20261212
SEED_TAG = 'su3checkstudy R18(ii)'
CROSS_TAG = 'su3checkstudy cross-check'
QUANTILES = (0.001, 0.01, 0.1, 0.5)
HIST_EDGES = tuple(round(0.80 + 0.005 * k, 3) for k in range(41))   # 0.800 ... 1.000; below 0.800 counted apart
KNOWN = tuple(A.KNOWN_ANSWER)
FAMILIES = {'plain': ('s0_all_zeros', 's0_cal_fin0', 's0_cal_fin1', 's0_walk_0', 's0_walk_1', 's0_walk_2'),
            'look': ('s0_mcm_flip_0', 's0_mcm_flip_1', 's0_mcm_prep0_0', 's0_mcm_prep0_1', 's0_mcm_prep1_0',
                     's0_mcm_prep1_1', 's0_spect_0', 's0_spect_1'),
            'known-answer': KNOWN}
R20_B = (Fraction(1, 10), Fraction(2, 10), Fraction(3, 10), Fraction(4, 10), Fraction(5, 10))
FRAMING = ('device test, round 2: the stored study of the check of a line (DESIGN_FINAL R18 (ii)).  Every circuit\'s '
           'outcome on a perfect device is fixed by the circuit and computed beforehand; the figures say how often '
           'the pre-registered check passes on simulated lines that behave exactly as the package\'s model of a '
           'stored device snapshot says (shot noise only).  Nothing here bears on any physical theory.')
MODEL_NOTE = ('the package\'s model (su3rehearse): Aer\'s noise model of the snapshot applied exactly to the scheduled '
              'ISA circuits (depolarizing and relaxation per gate, relaxation while waiting, a readout matrix per '
              'qubit); not modelled: crosstalk, leakage, drift, readout errors that depend on the earlier read, any '
              'disturbance of a waiting qubit by a neighbour\'s read beyond T1 and T2, the service\'s gate '
              'randomisation and idle pulses.')


# ----------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------
def _seed(*parts):
    h = hashlib.sha256('|'.join(str(p) for p in parts).encode()).hexdigest()
    return int(h[:15], 16)


def _dumps(obj):
    return json.dumps(A._clean(obj), indent=1, allow_nan=False) + '\n'


def _upper95_zero(n):
    """One-sided 95% upper bound on a chance whose event was seen 0 times in n independent trials (exact
    binomial: 1 - 0.05^(1/n))."""
    return 1.0 - 0.05 ** (1.0 / n)


def _flip_bit(key, reg, i):
    """The outcome key with bit i of register reg flipped (key format of su3quantities: registers most significant
    bit first)."""
    parts = []
    for part in key.split(' '):
        name, s = part.split('=')
        if name == reg:
            pos = len(s) - 1 - i
            s = s[:pos] + ('1' if s[pos] == '0' else '0') + s[pos + 1:]
        parts.append('%s=%s' % (name, s))
    return ' '.join(parts)


# ----------------------------------------------------------------------------------------------
# the vectorised check of a line (R6) and the selection (R8) with the consequences (R9)
# ----------------------------------------------------------------------------------------------
class LineCheck:
    """The check of one line, vectorised over trials, on raw counts.  The readout errors and the repeat agreements
    are su3passrates.Stage0Engine's (checked against su3analysis there and again in cross_check); the most frequent
    test is written here, strict (R6), because Stage0Engine's takes the first index on a tie."""

    def __init__(self, preds=None, shots_sent=SHOTS):
        self.eng = SP.Stage0Engine(preds)
        self.regs, self.circuits, self.expected = self.eng.regs, self.eng.circuits, self.eng.expected
        if sorted(self.expected) != sorted(sum((list(v) for v in FAMILIES.values()), [])):
            raise ValueError('the Stage 0 circuits with a certain outcome are not the sixteen this study names')
        self.check_ids = [c for c in sorted(self.expected) if c not in KNOWN]
        self.known_ids = [c for c in KNOWN]
        p = A.default_params(0)
        self.readout_max = p['readout_max']
        self.agreement_min = p['agreement_min']
        self.bits = tuple(A.FINAL_BITS[0])
        self.shots_sent = int(shots_sent)

    def evaluate(self, C):
        """C = {cid: (T, K) integer counts} for every Stage 0 circuit of one line.  Returns arrays over the T trials:
        passes, a_ok, b_ok, known_ok, decodes {cid}, tie {cid}, share {cid}, min_share, readout {bit: (e0, e1)},
        readout_bad {bit: (e0 >= max, e1 >= max)}, agreement {'q0', 'q1'}."""
        C = {cid: np.atleast_2d(np.asarray(C[cid])) for cid in self.circuits}
        dec, tie, share = {}, {}, {}
        for cid, j in self.expected.items():
            X = C[cid]
            runs = X.sum(1)
            n_exp = X[:, j]
            n_oth = np.delete(X, j, axis=1).max(1)
            dec[cid] = (n_exp > n_oth) & (runs >= self.shots_sent) & (runs > 0)
            tie[cid] = (n_exp == n_oth) & (n_exp > 0)
            share[cid] = np.where(runs > 0, n_exp / np.where(runs > 0, runs, 1), np.nan)
        lay = self.eng.layout({cid: C[cid] for cid in self.circuits})
        a_ok = np.all([dec[c] for c in self.check_ids], axis=0)
        known_ok = np.all([dec[c] for c in self.known_ids], axis=0)
        ro_bad = {}
        for b in self.bits:
            e0, e1 = lay['readout'][b]
            # "below 0.050" fails for exactly 0.050 and for a value that is not a number
            ro_bad[b] = (~(e0 < self.readout_max), ~(e1 < self.readout_max))
        b_ok = np.all([~x for b in self.bits for x in ro_bad[b]], axis=0)
        min_share = np.min([share[c] for c in sorted(self.expected)], axis=0)
        return {'passes': a_ok & b_ok, 'a_ok': a_ok, 'b_ok': b_ok, 'known_ok': known_ok, 'decodes': dec,
                'tie': tie, 'share': share, 'min_share': min_share, 'readout': lay['readout'],
                'readout_bad': ro_bad, 'agreement': lay['agreement']}


def select(per_line, agreement_min=None):
    """per_line: list (pinned order) of LineCheck.evaluate results of one pool over the same T trials.
    Returns {'n_pass', 'stage0_pass', 'first', 'second' (indices into the pool, -1 when not selected),
    'c1', 'c2', 'c3' (round 1's consequences on the two selected lines, False where nothing is selected)}."""
    thr = A.default_params(0)['agreement_min'] if agreement_min is None else agreement_min
    P = np.array([r['passes'] for r in per_line], dtype=bool)          # (n_lines, T)
    n_pass = P.sum(0)
    ok = n_pass >= MIN_PASSING
    cs = np.cumsum(P, axis=0)
    first = np.where(ok, np.argmax(cs >= 1, axis=0), -1)
    second = np.where(ok, np.argmax(cs >= 2, axis=0), -1)
    T = P.shape[1]
    cols = np.arange(T)

    def at(key, sub=None):
        M = np.array([(r[key][sub] if sub else r[key]) for r in per_line])
        f = M[np.where(ok, first, 0), cols]
        s = M[np.where(ok, second, 0), cols]
        return f, s
    q1f, q1s = at('agreement', 'q1')
    q0f, q0s = at('agreement', 'q0')
    kf, ks = at('known_ok')

    def poor(v):
        return ~(v >= thr)                     # below the threshold, or no value
    c1 = ok & (poor(q1f) | poor(q1s))
    c2 = ok & (poor(q1f) | poor(q1s) | poor(q0f) | poor(q0s))
    c3 = ok & ~(kf & ks)
    return {'n_pass': n_pass, 'stage0_pass': ok, 'first': first, 'second': second, 'c1': c1, 'c2': c2, 'c3': c3}


# ----------------------------------------------------------------------------------------------
# the six candidates of a snapshot and their exact Stage 0 distributions
# ----------------------------------------------------------------------------------------------
def candidate_dists(snapshot):
    """{'candidates': [rows], 'idle_delay_ns', 'dists': {label: {cid: {key: p}}}, 'stored_ab_max_difference',
    'seconds'}.  Needs qiskit (su3rehearse)."""
    import su3isa as I
    import su3rehearse as R
    if tuple(R.SNAPSHOTS) != SNAPSHOTS:
        raise ValueError('su3rehearse.SNAPSHOTS %r is not this study\'s %r' % (R.SNAPSHOTS, SNAPSHOTS))
    t0 = time.time()
    be = R.fake_backend(snapshot)
    rk = I.rank_lines(be, n_candidates=N_CANDIDATES)
    cand = rk['candidates']
    if len(cand) != N_CANDIDATES or any(r['excluded'] for r in cand):
        raise ValueError('%s: the ranking gives %d candidates within its limits, %d are needed'
                         % (snapshot, len([r for r in cand if not r['excluded']]), N_CANDIDATES))
    lines = [tuple(int(q) for q in r['line']) for r in cand]
    specs, delay = R.stage_specs(0, be, lines)
    dev = R.Device(be)
    dists = {}
    for lab, line in zip(LABELS, lines):
        dists[lab] = {}
        for s in specs:
            tq, sc = R.isa_circuit(s, be, line)
            dists[lab][s.id] = R.exact_distribution(sc, I.layout_of(s, line), dev)
    # lines A and B against the stored rehearsal of round 1 (same lines, same model)
    stored = os.path.join(ROOT, 'rehearsal', snapshot, 'faithful', 'stage0_exact.json')
    with open(stored) as f:
        st = json.load(f)
    md = 0.0
    for lab in ('A', 'B'):
        if [int(q) for q in st['lines'][lab]] != list(lines[LABELS.index(lab)]):
            raise ValueError('%s: line %s of the stored rehearsal is %s, the candidate is %s'
                             % (snapshot, lab, st['lines'][lab], lines[LABELS.index(lab)]))
        for cid, d in st['distributions'][lab].items():
            for k in set(d) | set(dists[lab][cid]):
                md = max(md, abs(float(d.get(k, 0.0)) - float(dists[lab][cid].get(k, 0.0))))
    rows = [{'label': lab, 'rank': int(r['rank']), 'line': [int(q) for q in r['line']],
             'couplers': r['couplers'], 'readout': r['readout'], 'score': r['score']}
            for lab, r in zip(LABELS, cand)]
    return {'candidates': rows, 'idle_delay_ns': delay, 'dists': dists, 'stored_ab_max_difference': md,
            'stored_ab_source': os.path.relpath(stored, ROOT), 'seconds': time.time() - t0}


# ----------------------------------------------------------------------------------------------
# summaries
# ----------------------------------------------------------------------------------------------
def _q(x):
    return {('%g' % p): float(np.quantile(x, p)) for p in QUANTILES}


def _hist(x):
    edges = np.array(HIST_EDGES)
    below = int((x < edges[0]).sum())
    h, _ = np.histogram(np.clip(x, edges[0], edges[-1]), bins=edges)
    return {'edges': list(HIST_EDGES), 'counts': [int(v) for v in h], 'below_first_edge': below}


def exact_line(lc, dists):
    """The infinite-shot values of one line: shares of the certain outcome, the smallest, readout errors, repeat
    agreements."""
    F = SP.exact_freqs({'X': dists}, lc.regs, lc.circuits)['X']
    lay = lc.eng.layout(F)
    share = {cid: float(F[cid][0, j] / F[cid][0].sum()) for cid, j in lc.expected.items()}
    mc = min(share, key=lambda c: (share[c], c))
    return {'share': share, 'min_share': share[mc], 'min_share_circuit': mc,
            'readout': {b: {'e0': float(lay['readout'][b][0][0]), 'e1': float(lay['readout'][b][1][0])}
                        for b in lc.bits},
            'repeat_agreement': {k: float(v[0]) for k, v in lay['agreement'].items()}}


def line_summary(lc, ev, T):
    passes = ev['passes']
    n_pass = int(passes.sum())
    fails = T - n_pass
    a, b = ev['a_ok'], ev['b_ok']
    out = {'trials': T, 'passes': n_pass, 'pass_rate': n_pass / T, 'fails': fails,
           'fail_upper95': _upper95_zero(T) if fails == 0 else None,
           'fails_by_condition': {'(a) only': int((~a & b).sum()), '(b) only': int((a & ~b).sum()),
                                  '(a) and (b)': int((~a & ~b).sum())},
           'most_frequent_fails_by_circuit': {c: int((~ev['decodes'][c]).sum()) for c in lc.check_ids},
           'ties_by_circuit': {c: int(ev['tie'][c].sum()) for c in lc.check_ids},
           'readout_fails_by_bit': {'%s %s' % (bt, en): int(ev['readout_bad'][bt][k].sum())
                                    for bt in lc.bits for k, en in enumerate(('e0', 'e1'))},
           'known_answer_fails': int((~ev['known_ok']).sum()),
           'known_answer_fails_by_circuit': {c: int((~ev['decodes'][c]).sum()) for c in lc.known_ids},
           'agreement_below_min': {k: int((~(ev['agreement'][k] >= lc.agreement_min)).sum()) for k in ('q0', 'q1')},
           'min_share_quantiles': _q(ev['min_share']),
           'min_share_histogram': _hist(ev['min_share'])}
    return out


def joint_summary(sel, T, labels):
    n_pass = sel['n_pass']
    ok = sel['stage0_pass']
    n_sel = int(ok.sum())
    dist = {str(k): int((n_pass == k).sum()) for k in range(len(labels) + 1)}
    pairs = {}
    for f, s in zip(sel['first'][ok], sel['second'][ok]):
        key = '%s,%s' % (labels[f], labels[s])
        pairs[key] = pairs.get(key, 0) + 1
    pairs = {k: pairs[k] for k in sorted(pairs, key=lambda k: (-pairs[k], k))}
    cons = {'1 (Stage 1 recorded form)': int(sel['c1'].sum()),
            '2 (Stage 2 looked arms dropped, no verdict)': int(sel['c2'].sum()),
            '3 (gate randomisation off)': int(sel['c3'].sum()),
            'any of the three': int((sel['c1'] | sel['c2'] | sel['c3']).sum())}
    return {'trials': T, 'n_passing_distribution': dist, 'at_least_two': n_sel, 'at_least_two_rate': n_sel / T,
            'fewer_than_two': T - n_sel, 'fewer_than_two_upper95': _upper95_zero(T) if n_sel == T else None,
            'selected_pairs': pairs, 'consequences_on_selected_pair': cons,
            'consequences_rate_among_selected': {k: (v / n_sel if n_sel else None) for k, v in cons.items()}}


def at_least_two_from_rates(rates):
    """P(at least two pass) for independent lines with the given pass chances (computed)."""
    n = len(rates)
    tot = 0.0
    for mask in range(2 ** n):
        bits = [(mask >> i) & 1 for i in range(n)]
        if sum(bits) >= MIN_PASSING:
            p = 1.0
            for b, r in zip(bits, rates):
                p *= r if b else (1.0 - r)
            tot += p
    return tot


def draw_line(lc, dists, trials, rng):
    return SP.draw_counts({'X': dists}, lc.regs, lc.circuits, SHOTS, trials, rng)['X']


def study_snapshot(snapshot, cd, trials=TRIALS, lc=None):
    lc = lc or LineCheck()
    per, lines = [], []
    for row in cd['candidates']:
        lab = row['label']
        rng = np.random.default_rng(_seed(SEED_TAG, BASE_SEED, snapshot, lab, row['rank'], SHOTS, trials))
        ev = lc.evaluate(draw_line(lc, cd['dists'][lab], trials, rng))
        per.append(ev)
        lines.append(dict(row, exact=exact_line(lc, cd['dists'][lab]), sampled=line_summary(lc, ev, trials)))
    sel = select(per, lc.agreement_min)
    joint = joint_summary(sel, trials, [r['label'] for r in cd['candidates']])
    joint['at_least_two_from_line_rates'] = at_least_two_from_rates([x['sampled']['pass_rate'] for x in lines])
    return {'snapshot': snapshot, 'idle_delay_ns': cd['idle_delay_ns'],
            'stored_ab_source': cd['stored_ab_source'], 'stored_ab_max_difference': cd['stored_ab_max_difference'],
            'lines': lines, 'joint': joint}


# ----------------------------------------------------------------------------------------------
# the caution: round 1's real lines, model against measured
# ----------------------------------------------------------------------------------------------
def measured_freqs(lab, path=ROUND1_COUNTS):
    """Round 1's measured Stage 0 counts of a line as {cid: {canonical key: count}}, and their physical qubits."""
    with open(path) as f:
        doc = json.load(f)
    lay = doc['layouts'][lab]
    out = {}
    for cid, c in lay['counts'].items():
        agg = {}
        for k, v in c.items():
            kk = A._canonical_key(k)
            agg[kk] = agg.get(kk, 0) + int(v)
        out[cid] = agg
    return out, [int(q) for q in lay['physical_qubits']]


def _counts_array(lc, counts):
    out = {}
    for cid in lc.circuits:
        K = 2 ** sum(lc.regs[cid].values())
        a = np.zeros((1, K), dtype=np.int64)
        for k, v in counts.get(cid, {}).items():
            a[0, SP.index_of_key(lc.regs[cid], k)] += int(v)
        out[cid] = a
    return out


def caution(trials=TRIALS, lc=None):
    """Round 1's lines A and B under their own calibration snapshot: model (both readout models) against measured."""
    import su3devicecheck as DC
    lc = lc or LineCheck()
    snap = DC.load_snapshot(ROUND1_LINES)
    ids = sorted(lc.expected)
    models = {}
    for model, asym in (('separate', True), ('averaged', False)):
        ed = DC.exported_distributions(snap, ROUND1_EXPORT, 0, ids=lc.circuits, asymmetric_readout=asym)
        models[model] = ed
    per_line = {}
    for lab in ('A', 'B'):
        meas, pq = measured_freqs(lab)
        mev = lc.evaluate(_counts_array(lc, meas))
        msh = {cid: float(mev['share'][cid][0]) for cid in ids}
        mmin = min(ids, key=lambda c: (msh[c], c))
        row = {'physical_qubits': pq, 'measured': {
            'share': msh, 'min_share': msh[mmin], 'min_share_circuit': mmin,
            'passes_the_check': bool(mev['passes'][0]), 'a_ok': bool(mev['a_ok'][0]), 'b_ok': bool(mev['b_ok'][0]),
            'known_answer_ok': bool(mev['known_ok'][0]),
            'readout': {b: {'e0': float(mev['readout'][b][0][0]), 'e1': float(mev['readout'][b][1][0])}
                        for b in lc.bits},
            'repeat_agreement': {k: float(v[0]) for k, v in mev['agreement'].items()}},
            'model': {}}
        for model, ed in models.items():
            if [int(q) for q in ed['lines'][lab]] != pq:
                raise ValueError('line %s: the export names %s, the counts %s' % (lab, ed['lines'][lab], pq))
            ex = exact_line(lc, ed['dists'][lab])
            gaps = {cid: msh[cid] - ex['share'][cid] for cid in ids}
            worst = min(ids, key=lambda c: (gaps[c], c))
            fam = {}
            for fname, cs in FAMILIES.items():
                fam[fname] = {'circuits': len(cs), 'measured_below_model': sum(1 for c in cs if gaps[c] < 0),
                              'smallest_gap': min(gaps[c] for c in cs), 'largest_gap': max(gaps[c] for c in cs)}
            rng = np.random.default_rng(_seed(SEED_TAG, BASE_SEED, 'round1', lab, model, SHOTS, trials))
            ev = lc.evaluate(draw_line(lc, ed['dists'][lab], trials, rng))
            row['model'][model] = {
                'share': ex['share'], 'min_share': ex['min_share'], 'min_share_circuit': ex['min_share_circuit'],
                'readout': ex['readout'], 'repeat_agreement': ex['repeat_agreement'],
                'gap_measured_minus_model': gaps, 'largest_gap_circuit': worst, 'largest_gap': gaps[worst],
                'by_family': fam,
                'sampled': {'trials': trials, 'pass_rate': float(ev['passes'].mean()),
                            'min_share_quantiles': _q(ev['min_share'])}}
        per_line[lab] = row
    return {'calibration_snapshot': os.path.relpath(ROUND1_LINES, ROOT),
            'snapshot_calibration_time': snap.get('calibration_time'),
            'snapshot_taken_utc': snap.get('taken_utc'),
            'export': os.path.relpath(ROUND1_EXPORT, ROOT), 'measured': os.path.relpath(ROUND1_COUNTS, ROOT),
            'readout_models': {'separate': "the snapshot's P(1|0) and P(0|1) of each qubit (su3devicecheck "
                                           "asymmetric_readout=True)",
                               'averaged': "one averaged readout error per qubit for both kinds, the model of the "
                                           "stored studies and of this study's snapshots"},
            'lines': per_line}


def caution_text(c):
    """The plain words that stand beside the figures, built from the numbers of caution()."""
    A_ = c['lines']['A']
    B_ = c['lines']['B']
    sep, avg = A_['model']['separate'], A_['model']['averaged']
    mA = A_['measured']
    look_known = [x for f in ('look', 'known-answer') for x in FAMILIES[f]]
    below_sep = sum(1 for x in look_known if sep['gap_measured_minus_model'][x] < 0)
    below_avg = sum(1 for x in look_known if avg['gap_measured_minus_model'][x] < 0)
    s = []
    s.append("CAUTION.  The package's model is optimistic for the look and known-answer circuits, so the pass rates "
             "of faithful lines in this study are most likely too high for real lines (judged from one healthy line "
             "in one job; no bound has been shown).")
    s.append("Round 1's line A (physical qubits %s), whose measured counts %s the check of a line, measured a smallest "
             "share of the certain outcome of %.3f (%s); the model gives %.3f (%s) for the same line under its own "
             "calibration snapshot (separate readout errors; %.3f (%s) with the averaged readout error of the stored "
             "studies)."
             % (A_['physical_qubits'], 'pass' if mA['passes_the_check'] else 'do not pass', mA['min_share'], mA['min_share_circuit'], sep['min_share'],
                sep['min_share_circuit'], avg['min_share'], avg['min_share_circuit']))
    s.append("Measured minus model, per circuit: the largest shortfall is %.3f (%s) with separate readout errors and "
             "%.3f (%s) with the averaged one; the measured share is below the model's in %d of the %d look and "
             "known-answer circuits (separate) and in %d of %d (averaged)."
             % (sep['largest_gap'], sep['largest_gap_circuit'], avg['largest_gap'], avg['largest_gap_circuit'],
                below_sep, len(look_known), below_avg, len(look_known)))
    s.append("In the model, at %d runs per circuit, the 0.1%% quantile of line A's smallest share is %.3f (separate "
             "readout errors), above the %.3f round 1 measured."
             % (SHOTS, sep['sampled']['min_share_quantiles']['0.001'], mA['min_share']))
    mb = B_['measured']['readout']
    wb = max(((b, k) for b in mb for k in ('e0', 'e1')), key=lambda x: (mb[x[0]][x[1]], x))
    s.append("Round 1's line B (physical qubits %s) passes the check in %.4f of the model's trials under the same "
             "calibration snapshot (separate readout errors, where its largest final readout error is %.4f); "
             "measured, it %s the check, with a final readout error of %.3f (%s %s)."
             % (B_['physical_qubits'], B_['model']['separate']['sampled']['pass_rate'],
                max(v for x in B_['model']['separate']['readout'].values() for v in x.values()),
                'passed' if B_['measured']['passes_the_check'] else 'did not pass', mb[wb[0]][wb[1]], wb[0], wb[1]))
    s.append("The rate at which real lines of the device fail the check is not known; a line that reads worse than "
             "its calibration says is not in this model at all.")
    return s


# ----------------------------------------------------------------------------------------------
# the cross-check against su3analysis's candidate rule
# ----------------------------------------------------------------------------------------------
def _mix(d, key, m):
    """(1 - m) d + m (all of the weight on key)."""
    out = {k: (1.0 - m) * float(w) for k, w in d.items()}
    out[key] = out.get(key, 0.0) + m
    return out


def _exp_key(lc, cid):
    return SP.key_of_index(lc.regs[cid], lc.expected[cid])


def edge_tie(lc, dists, cid):
    """The expected outcome of cid and its strongest rival made equally likely (a tie is then frequent)."""
    d = dists[cid]
    e = _exp_key(lc, cid)
    rival = max((k for k in d if k != e), key=lambda k: (d[k], k))
    pe, pk = float(d.get(e, 0.0)), float(d[rival])
    m = (pe - pk) / (1.0 + pe - pk)
    return dict(dists, **{cid: _mix(d, rival, m)})


def edge_readout(lc, dists, bit, kind, target=0.05):
    """The readout error `kind` (e0 or e1) of final bit `bit` set to `target` exactly in the model."""
    cid = A.CAL_SOURCES[0][bit][0 if kind == 'e0' else 1]
    d = dists[cid]
    reg, i = A._mat_bit(bit)
    wrong = 1 if kind == 'e0' else 0
    f = sum(float(w) for k, w in d.items() if A._bit_from_key(k, reg, i) == wrong) / sum(float(w) for w in d.values())
    m = (target - f) / (1.0 - f)
    return dict(dists, **{cid: _mix(d, _flip_bit(_exp_key(lc, cid), reg, i), m)})


def edge_agreement(lc, dists, k, target=None):
    """The repeat agreement of a look on qubit k set to `target` (default the threshold, 0.95) in the model, through
    the prep-1 circuit (mid-run read flipped)."""
    target = lc.agreement_min if target is None else target
    ex = exact_line(lc, dists)
    cid0, cid1 = 's0_mcm_prep0_%d' % k, 's0_mcm_prep1_%d' % k
    F = SP.exact_freqs({'X': {c: dists[c] for c in (cid0, cid1)}}, lc.regs, [cid0, cid1])['X']
    tab = lc.eng.tabs[cid1]
    mid = tab[:, lc.eng.bits[cid1].index(('mid', 0))]
    fin = tab[:, lc.eng.bits[cid1].index(('fin', k))]
    a1 = float(F[cid1][0] @ (mid == fin).astype(float) / F[cid1][0].sum())
    a0 = 2 * ex['repeat_agreement']['q%d' % k] - a1
    want = 2 * target - a0
    m = 1.0 - want / a1
    return dict(dists, **{cid1: _mix(dists[cid1], _flip_bit(_exp_key(lc, cid1), 'mid', 0), m)})


def _stored_ab(snapshot):
    with open(os.path.join(ROOT, 'rehearsal', snapshot, 'faithful', 'stage0_exact.json')) as f:
        st = json.load(f)
    return st['distributions']


def _measured_as_truth(lab):
    c, _ = measured_freqs(lab)
    return {cid: {k: v / float(sum(d.values())) for k, v in d.items()} for cid, d in c.items()}


def stress_pools(lc=None):
    """Three pools of six lines from stored files only, each line with one circuit on a knife edge (see the module
    docstring).  Returns [(name, [(description, dists)] * 6)]."""
    lc = lc or LineCheck()
    S = {s: _stored_ab(s) for s in SNAPSHOTS}
    mA, mB = _measured_as_truth('A'), _measured_as_truth('B')
    p1 = [('FakeMarrakesh A, readout e1 of fin0 at 0.050', edge_readout(lc, S['FakeMarrakesh']['A'], 'fin0', 'e1')),
          ("round 1's measured line B as truth", mB),
          ('FakeKingston A, tie in s0_walk_1', edge_tie(lc, S['FakeKingston']['A'], 's0_walk_1')),
          ('FakeAachen A, tie in s0_known_a', edge_tie(lc, S['FakeAachen']['A'], 's0_known_a')),
          ('FakeFez A, repeat agreement of q1 at 0.95', edge_agreement(lc, S['FakeFez']['A'], 1)),
          ("round 1's measured line A as truth", mA)]
    p2 = [('FakeMarrakesh B, tie in s0_mcm_flip_1', edge_tie(lc, S['FakeMarrakesh']['B'], 's0_mcm_flip_1')),
          ('FakeKingston B, readout e0 of rec0 at 0.050', edge_readout(lc, S['FakeKingston']['B'], 'rec0', 'e0')),
          ('FakeAachen B, repeat agreement of q0 at 0.95', edge_agreement(lc, S['FakeAachen']['B'], 0)),
          ('FakeFez B, tie in s0_known_b', edge_tie(lc, S['FakeFez']['B'], 's0_known_b')),
          ("round 1's measured line B as truth", mB),
          ('FakeMarrakesh A, tie in s0_spect_0', edge_tie(lc, S['FakeMarrakesh']['A'], 's0_spect_0'))]
    # mostly failing lines: Stage 0 FAIL (fewer than two pass) in about a quarter of the trials
    p3 = [("round 1's measured line B as truth", mB),
          ('FakeKingston A, readout e1 of fin1 at 0.051', edge_readout(lc, S['FakeKingston']['A'], 'fin1', 'e1', 0.051)),
          ('FakeAachen A, tie in s0_mcm_prep0_1', edge_tie(lc, S['FakeAachen']['A'], 's0_mcm_prep0_1')),
          ('FakeFez B, tie in s0_all_zeros', edge_tie(lc, S['FakeFez']['B'], 's0_all_zeros')),
          ('FakeMarrakesh B, readout e0 of fin0 at 0.050', edge_readout(lc, S['FakeMarrakesh']['B'], 'fin0', 'e0')),
          ('FakeKingston B, tie in s0_walk_2', edge_tie(lc, S['FakeKingston']['B'], 's0_walk_2'))]
    return [('stress 1', p1), ('stress 2', p2), ('stress 3', p3)]


def _cands(n):
    return [{'label': LABELS[k], 'physical_qubits': [10 * k, 10 * k + 1, 10 * k + 2], 'rank': k + 1}
            for k in range(n)]


def cross_check(pools, n, seed_tag=CROSS_TAG, lc=None, tol=1e-12):
    """pools: [(name, [(description, dists)] * 6)].  For each pool, n trials drawn (fixed seed per pool), evaluated by
    LineCheck and select(), and analysed by su3analysis.analyze_stage with params['candidates'].  Returns the counts
    compared and every mismatch (an empty list when the two agree)."""
    lc = lc or LineCheck()
    preds = SP.predictions(0)
    out = []
    for name, lines in pools:
        cands = _cands(len(lines))
        labs = [c['label'] for c in cands]
        rng = np.random.default_rng(_seed(seed_tag, BASE_SEED, name, n, SHOTS))
        counts = {lab: draw_line(lc, d, n, rng) for lab, (_, d) in zip(labs, lines)}
        evs = [lc.evaluate(counts[lab]) for lab in labs]
        sel = select(evs, lc.agreement_min)
        params = {'candidates': cands, 'nboot': 0, 'z3_comparison': False, 'shots_sent_per_circuit': SHOTS}
        bad = []
        seen = {'stage0_pass': 0, 'stage0_fail': 0, 'line_fails': 0, 'ties': 0, 'readout_fails': 0,
                'known_fails_on_selected': 0, 'c1': 0, 'c2': 0, 'selections_other_than_A_B': 0}
        for t in range(n):
            data = SP.counts_to_data(lc.regs, counts, t, 0, lines={c['label']: c['physical_qubits'] for c in cands})
            r = A.analyze_stage(0, data, preds, params)
            rows = {x['label']: x for x in r['candidates']}
            for k, lab in enumerate(labs):
                ev, row = evs[k], rows[lab]
                if row['passes'] != bool(ev['passes'][t]):
                    bad.append('%s trial %d line %s: passes %s (su3analysis) against %s (vectorised)'
                               % (name, t, lab, row['passes'], bool(ev['passes'][t])))
                if row['known_answer_ok'] != bool(ev['known_ok'][t]):
                    bad.append('%s trial %d line %s: known-answer %s against %s' % (name, t, lab,
                               row['known_answer_ok'], bool(ev['known_ok'][t])))
                for x in row['readout']:
                    if x['bit'] not in lc.bits:          # the mid-run reads are reported only, not in the check
                        continue
                    if x['below_limit'] != (not (ev['readout_bad'][x['bit']][0][t] or ev['readout_bad'][x['bit']][1][t])):
                        bad.append('%s trial %d line %s: readout %s below the limit %s against %s' % (
                            name, t, lab, x['bit'], x['below_limit'], not x['below_limit']))
                    for j, en in enumerate(('e0', 'e1')):
                        v = float(ev['readout'][x['bit']][j][t])
                        if not abs(x[en] - v) <= tol:
                            bad.append('%s trial %d line %s: readout %s %s %r against %r' % (name, t, lab, x['bit'],
                                       en, x[en], v))
                for q in ('q0', 'q1'):
                    v = float(ev['agreement'][q][t])
                    if not abs(row['repeat_agreement'][q] - v) <= tol:
                        bad.append('%s trial %d line %s: agreement %s' % (name, t, lab, q))
                for cid, dct in row['circuits'].items():
                    if dct['decodes'] != bool(ev['decodes'][cid][t]) or \
                            not abs(dct['share'] - float(ev['share'][cid][t])) <= tol:
                        bad.append('%s trial %d line %s: circuit %s' % (name, t, lab, cid))
                    if cid not in KNOWN and dct['tie']:
                        seen['ties'] += 1
                seen['line_fails'] += not row['passes']
                seen['readout_fails'] += not bool(ev['b_ok'][t])
            ok = bool(sel['stage0_pass'][t])
            want_sel = [labs[sel['first'][t]], labs[sel['second'][t]]] if ok else []
            if r['selected_lines'] != want_sel or r['consequences']['selected_lines'] != want_sel:
                bad.append('%s trial %d: selection %s (su3analysis) against %s' % (name, t, r['selected_lines'],
                                                                                 want_sel))
            if r['n_passed'] != int(sel['n_pass'][t]):
                bad.append('%s trial %d: n_passed %s against %d' % (name, t, r['n_passed'], int(sel['n_pass'][t])))
            if r['verdict'] != ('PASS' if ok else 'FAIL'):
                bad.append('%s trial %d: verdict %s against %s' % (name, t, r['verdict'], ok))
            cons = r['consequences']
            if ok:
                got = (cons['stage1_variant'] == 'recorded', cons['stage2_looked_arms'] == 'dropped',
                       cons['gate_randomisation'] == 'off')
                want = (bool(sel['c1'][t]), bool(sel['c2'][t]), bool(sel['c3'][t]))
                if got != want or cons['stage1_variant'] not in ('look', 'recorded') \
                        or cons['stage2_looked_arms'] not in ('kept', 'dropped') \
                        or cons['gate_randomisation'] not in ('on', 'off'):
                    bad.append('%s trial %d: consequences %s against %s' % (name, t, got, want))
                seen['stage0_pass'] += 1
                seen['c1'] += want[0]
                seen['c2'] += want[1]
                seen['known_fails_on_selected'] += want[2]
                seen['selections_other_than_A_B'] += want_sel != ['A', 'B']
            else:
                if (cons['stage1_variant'], cons['stage2_looked_arms'], cons['gate_randomisation']) != (None, None, None):
                    bad.append('%s trial %d: consequences given without a selection' % (name, t))
                seen['stage0_fail'] += 1
        out.append({'pool': name, 'lines': [desc for desc, _ in lines], 'trials': n, 'seen': seen,
                    'mismatches': bad})
    return out


# ----------------------------------------------------------------------------------------------
# R20
# ----------------------------------------------------------------------------------------------
def send_chance_round1(b):
    """Round 1's rule sends Stages 1 and 2 when both of its two lines pass: (1 - b)^2."""
    b = Fraction(b)
    return (1 - b) ** 2


def send_chance_round2(b, n=N_CANDIDATES, k=MIN_PASSING):
    """Round 2's rule sends them when at least k of n candidates pass: sum over j >= k of C(n, j)(1-b)^j b^(n-j)."""
    b = Fraction(b)
    return sum(comb(n, j) * (1 - b) ** j * b ** (n - j) for j in range(k, n + 1))


def r20_table():
    return [{'b': str(b), 'round1': str(send_chance_round1(b)), 'round1_decimal': float(send_chance_round1(b)),
             'round2': str(send_chance_round2(b)), 'round2_decimal': float(send_chance_round2(b))} for b in R20_B]


# ----------------------------------------------------------------------------------------------
# the whole study, its text, the command line
# ----------------------------------------------------------------------------------------------
def study(trials=TRIALS, cross_n=CROSS_N, log=None):
    log = log or (lambda m: None)
    lc = LineCheck()
    t_all = time.time()
    times = {}
    snaps, pools = [], []
    for s in SNAPSHOTS:
        t0 = time.time()
        cd = candidate_dists(s)
        t1 = time.time()
        snaps.append(study_snapshot(s, cd, trials, lc))
        times[s] = {'distributions_s': t1 - t0, 'trials_s': time.time() - t1}
        pools.append(('faithful %s' % s, [('%s %s rank %d %s' % (s, r['label'], r['rank'], r['line']),
                                           cd['dists'][r['label']]) for r in cd['candidates']]))
        log('%s: %s' % (s, ', '.join('%s %.5f' % (x['label'], x['sampled']['pass_rate']) for x in snaps[-1]['lines'])))
    t0 = time.time()
    cau = caution(trials, lc)
    times['caution_s'] = time.time() - t0
    t0 = time.time()
    cc = cross_check(pools + stress_pools(lc), cross_n, lc=lc)
    times['cross_check_s'] = time.time() - t0
    nbad = sum(len(x['mismatches']) for x in cc)
    if nbad:
        raise RuntimeError('the vectorised check and su3analysis disagree in %d places, first: %s'
                           % (nbad, [m for x in cc for m in x['mismatches']][:5]))
    log('cross-check: %d pools, %d trials each, no mismatch' % (len(cc), cross_n))
    doc = {'framing': FRAMING, 'model': MODEL_NOTE,
           'rule': {'check': "round 1's Stage 0 rule on the line alone (R6): (a) every Stage 0 circuit with a certain "
                             "outcome other than the two known-answer circuits has it as its most frequent outcome, "
                             "strictly (a tie does not pass); (b) every final readout error of fin0, fin1, rec0, both "
                             "kinds, below %.3f" % lc.readout_max,
                    'stage0': 'PASS when at least %d of the %d candidates pass the check (R7)' % (MIN_PASSING,
                                                                                               N_CANDIDATES),
                    'selection': 'the first %d passing candidates in rank order (R8)' % MIN_PASSING,
                    'consequences': "round 1's three, on the two selected lines (R9), agreement threshold %.2f; "
                                    "reported only" % lc.agreement_min},
           'settings': {'snapshots': list(SNAPSHOTS), 'candidates': N_CANDIDATES, 'runs_per_circuit': SHOTS,
                        'trials_per_line': trials, 'base_seed': BASE_SEED, 'seed_tag': SEED_TAG,
                        'cross_check_trials_per_pool': cross_n, 'quantiles': list(QUANTILES),
                        'lines_independent': True},
           'snapshots': snaps,
           'caution': dict(cau, text=None),
           'cross_check': cc,
           'r20': {'note': 'each line fails the check independently with chance b; round 1 sends Stages 1 and 2 '
                           'when both of its two lines pass, round 2 when at least 2 of 6 pass (computed, exact)',
                   'rows': r20_table()}}
    doc['caution']['text'] = caution_text(cau)
    return doc, {'seconds': time.time() - t_all, 'parts': times}


def _f(v, d=4):
    return '--' if v is None else ('%.*f' % (d, v))


def format_text(doc):
    L = []
    L.append('SU(3) one-plaquette device test, round 2 -- stored study of the check of a line (R18 (ii))')
    L.append('')
    L.append(doc['framing'])
    L.append('Model: ' + doc['model'])
    st = doc['settings']
    L.append('Check: %s.  %s; %s.' % (doc['rule']['check'], doc['rule']['stage0'], doc['rule']['selection']))
    L.append('%d runs per circuit per line, %d trials per line (lines drawn independently), fixed seeds.'
             % (st['runs_per_circuit'], st['trials_per_line']))
    L.append('')
    for c in doc['caution']['text']:
        L.append(c)
    L.append('')
    L.append('Per line (measured in the model): pass = share of trials passing the check; fails (a)/(b)/both; '
             'known = known-answer circuit failed (not part of the check); smallest share of the certain outcome '
             'over the sixteen circuits: exact value and its 0.1% and 1% quantiles at the runs above (reported only).')
    L.append('%-14s %-3s %4s %-16s %8s %18s %6s %8s %-16s %7s %7s' % (
        'snapshot', 'lab', 'rank', 'line', 'pass', 'fails a/b/both', 'known', 'exact', '(circuit)', 'q0.1%', 'q1%'))
    for s in doc['snapshots']:
        for x in s['lines']:
            sm, ex = x['sampled'], x['exact']
            fb = sm['fails_by_condition']
            L.append('%-14s %-3s %4d %-16s %8s %18s %6d %8s %-16s %7s %7s' % (
                s['snapshot'], x['label'], x['rank'], str(x['line']), _f(sm['pass_rate'], 5),
                '%d/%d/%d' % (fb['(a) only'], fb['(b) only'], fb['(a) and (b)']), sm['known_answer_fails'],
                _f(ex['min_share']), ex['min_share_circuit'], _f(sm['min_share_quantiles']['0.001'], 3),
                _f(sm['min_share_quantiles']['0.01'], 3)))
    nf = [(s['snapshot'], x['label']) for s in doc['snapshots'] for x in s['lines'] if x['sampled']['fails']]
    if not nf:
        L.append('No line failed the check in any of its %d trials: for each line the one-sided 95%% upper bound on '
                 'its chance of failing in this model is %.2g (1 - 0.05^(1/trials)).'
                 % (st['trials_per_line'], doc['snapshots'][0]['lines'][0]['sampled']['fail_upper95']))
    else:
        L.append('Lines that failed the check in some trials: %s.' % ', '.join('%s %s' % x for x in nf))
    L.append('')
    L.append('Six candidates together (measured in the model): at least two pass = Stage 0 PASS (R7); the pair '
             'selected (R8); consequences on it (R9, reported only): 1 recorded form, 2 Stage 2 looked arms dropped, '
             '3 gate randomisation off, as shares of the trials with a selection.')
    L.append('%-14s %10s %12s %-28s %7s %7s %7s' % ('snapshot', '>=2 pass', 'fewer (ub95)', 'pairs selected',
                                                  'cons 1', 'cons 2', 'cons 3'))
    for s in doc['snapshots']:
        j = s['joint']
        pr = ' '.join('%s:%d' % (k, v) for k, v in list(j['selected_pairs'].items())[:3])
        c = list(j['consequences_rate_among_selected'].values())
        ub = '%d (%s)' % (j['fewer_than_two'], _f(j['fewer_than_two_upper95'], 6) if j['fewer_than_two_upper95']
                          is not None else '--')
        L.append('%-14s %10s %12s %-28s %7s %7s %7s' % (s['snapshot'], _f(j['at_least_two_rate'], 5), ub, pr,
                                                        _f(c[0]), _f(c[1]), _f(c[2])))
    L.append('"fewer (ub95)": trials in which fewer than two passed, and when there were none, the one-sided 95% '
             'upper bound on that chance (1 - 0.05^(1/trials)).')
    L.append('')
    ca = doc['caution']
    L.append("Round 1's lines under their own calibration snapshot (%s), the files round 1 sent (%s), against what "
             "round 1 measured (%s): share of the certain outcome per circuit." % (ca['calibration_snapshot'],
                                                                                  ca['export'], ca['measured']))
    for lab, row in ca['lines'].items():
        L.append('line %s %s: measured passes the check: %s; model (separate readout) passes in %s of trials'
                 % (lab, row['physical_qubits'], 'yes' if row['measured']['passes_the_check'] else 'no',
                    _f(row['model']['separate']['sampled']['pass_rate'], 4)))
        L.append('  %-16s %9s %9s %9s %9s %9s' % ('circuit', 'measured', 'model sep', 'gap sep', 'model avg',
                                                  'gap avg'))
        for cid in sorted(row['measured']['share']):
            ms = row['model']['separate']
            ma = row['model']['averaged']
            L.append('  %-16s %9.3f %9.4f %+9.4f %9.4f %+9.4f' % (cid, row['measured']['share'][cid], ms['share'][cid],
                                                              ms['gap_measured_minus_model'][cid], ma['share'][cid],
                                                              ma['gap_measured_minus_model'][cid]))
    L.append('')
    L.append('Cross-check against su3analysis\'s candidate rule (the runner\'s code), trial by trial:')
    for x in doc['cross_check']:
        L.append('  %-26s %d trials, %d mismatches; Stage 0 PASS %d, FAIL %d; lines failing %d; ties %d; '
                 'selections other than A,B %d; consequence 1 %d, 2 %d, 3 %d'
                 % (x['pool'], x['trials'], len(x['mismatches']), x['seen']['stage0_pass'], x['seen']['stage0_fail'],
                    x['seen']['line_fails'], x['seen']['ties'], x['seen']['selections_other_than_A_B'],
                    x['seen']['c1'], x['seen']['c2'], x['seen']['known_fails_on_selected']))
    L.append('')
    L.append('R20 (computed, exact): each line fails independently with chance b; Stages 1 and 2 are sent with chance')
    L.append('  %-5s %-17s %-31s' % ('b', 'round 1', 'round 2'))
    for r in doc['r20']['rows']:
        L.append('  %-5s %-10s %-10s %-22s %.6f' % (r['b'], r['round1'], '%.4f' % r['round1_decimal'], r['round2'],
                                                  r['round2_decimal']))
    return '\n'.join(L) + '\n'


def render(doc):
    return {STUDY_JSON: _dumps(doc), STUDY_TXT: format_text(json.loads(_dumps(doc)))}


def extra_files():
    """Judgement B6: the files in rehearsal/checkstudy/ that the study does not write."""
    if not os.path.isdir(OUT_DIR):
        return []
    return sorted(f for f in os.listdir(OUT_DIR) if f not in (STUDY_JSON, STUDY_TXT))


def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(description='stored study of the check of a line, round 2 (offline)')
    ap.add_argument('cmd', choices=('run', 'verify'))
    ap.add_argument('--trials', type=int, default=TRIALS)
    ap.add_argument('--cross', type=int, default=CROSS_N)
    ap.add_argument('--out', default=OUT_DIR)
    a = ap.parse_args(argv)
    log = lambda m: print(m, flush=True)  # noqa: E731
    t0 = time.time()
    if a.cmd == 'verify':
        if a.trials != TRIALS or a.cross != CROSS_N:
            print('verify uses the stored settings only (--trials and --cross are for run)')
            return 2
        doc, tm = study(log=log)
        bad = 0
        for name, text in render(doc).items():
            p = os.path.join(OUT_DIR, name)
            try:
                with open(p) as f:
                    same = f.read() == text
            except OSError:
                same = False
            bad += not same
            print('rehearsal/checkstudy/%s: %s' % (name, 'same as computed' if same else
                                                   'DIFFERS from what code/su3checkstudy.py computes (or is missing)'))
        # judgement B6 of attack round 1: nothing beside the two stored files
        for name in extra_files():
            bad += 1
            print('rehearsal/checkstudy/%s: a file the study does not write (only %s and %s are stored here)' % (
                name, STUDY_JSON, STUDY_TXT))
        print('%.0f s (distributions %s; caution %.0f s; cross-check %.0f s)' % (
            time.time() - t0, ', '.join('%s %.0f+%.0f s' % (s, tm['parts'][s]['distributions_s'],
                                                          tm['parts'][s]['trials_s']) for s in SNAPSHOTS),
            tm['parts']['caution_s'], tm['parts']['cross_check_s']))
        return 1 if bad else 0
    doc, tm = study(a.trials, a.cross, log=log)
    os.makedirs(a.out, exist_ok=True)
    for name, text in render(doc).items():
        with open(os.path.join(a.out, name), 'w') as f:
            f.write(text)
    print('written: %s (%.0f s)' % (', '.join(os.path.join(a.out, n) for n in (STUDY_JSON, STUDY_TXT)),
                                    time.time() - t0))
    return 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
