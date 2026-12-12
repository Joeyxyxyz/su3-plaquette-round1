"""su3z3.py -- Z3 theories of the same form as the SU(3) one-plaquette device test, round 1: their exact
numbers for every scored and reported quantity, the best-fitting Z3 theory for any set of target numbers,
and the study of how well the scored numbers separate the SU(3) circuits from this family (numpy and scipy
only; no qiskit).

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed beforehand.
The question here is narrow: if a device returned exactly the numbers of some Z3 theory of the same form,
how far would they be from the SU(3) predictions?  The largest such distance that no Z3 theory can beat is
the separation margin m*.

The family (design note SU3_QPU_DESIGN.md section 4.4).  Two real parameters: e, the electric cost of one
link carrying one unit of flux (e > 0), and x, the plaquette coupling (either sign); the same (e, x) with and
without the fixed charges.

    Stage 1 (no charges): states 'no flux' (code word 0) and 'one unit of flux' (code word 2, '3s'):
        H = [[0, -sqrt2 x], [-sqrt2 x, 4e - x]]
    embedded in the four code words exactly as the package's twin is: code words 1 ('8') and 3 ('6s') are
    uncoupled with diagonal energies 9e and 10e (so that (e, x) = (2 g2/3, 1/(2 g2)) gives su3models.h1(g2,
    twin=True) entry for entry; they are never populated, because the ground state lies on (0, 2) and the
    look, the waits and the steps never leave it).
    Stage 2 (fixed charges), on (P1, P2, J) = code words (0, 1, 3):
        H = diag(2e, 2e, 4e) - x * (every off-diagonal entry 1)
    the unused code word 2 uncoupled with J's energy 4e (SPEC amendment 1), so that (2 g2/3, 1/(2 g2)) gives
    su3models.h2(g2, twin=True) entry for entry.

Numbers.  Names are the package's scored names, 'circuit_id:quantity' (su3manifest.make_id), so that a set
of measured scored numbers can be fitted directly.  Supported arms and quantities:
    Stage 1: L / Lrec at time t (second_reading, correlation, first_reading, A), Lstep / Lsteprec at n steps
             (same), Ustep at n steps (A), U (A), Kp / Km / Q / F / I at time t (A).  Step arms are the step
             circuits of the SPEC's splitting with dt = 0.2 (for the Z3 Hamiltonian: D(dt/2), M_(0,2)(dt),
             D(dt/2)).
    Stage 2: T at time t (p2_given_p1, p1_given_p1, j_given_p1), Nstepz at n steps (P1, P2, J, unused),
             Nstepx (X), M (X), Gz (P1, P2, J, unused), Gx (X), F (X), I (X).  dt = 0.5, pairs (0,1), (0,3),
             (1,3), unused code word skipped.
    References (both stages): refU (A), refL / refLrec (second_reading, correlation, first_reading, A) at n
             steps, refNz (P1, P2, J, unused), refNx (X): PREP, n/2 steps, their exact inverse, then as the step
             arm (so, on a perfect device, the values of the theory's own ground state).
The g2 tag in a name only says which SU(3) coupling the number belongs to: a Z3 theory is given by (e, x)
alone.  numbers_exact() evaluates any 4 x 4 Hamiltonian with su3models' own exact routines (used for the
SU(3) targets and for checking); z3_numbers_fast() is a vectorised closed form for many (e, x) at once,
checked against numbers_exact in tests/test_z3.py.

RAW AND AS ANALYSED (SPEC amendment 11.9).  z3_numbers() and z3_numbers_fast() give the RAW numbers of a Z3
theory: what its circuits return on a perfect device.  The analysis does not report a step-arm number raw: it
multiplies it by (SU(3) reference predicted / reference measured), with the reference map
su3analysis.REFERENCE_MAP (Ustep A <- refU A; Lstep / Lsteprec second_reading and correlation <- refL /
refLrec, same quantity; Nstepz P1, P2 <- refNz; Nstepx X <- refNx), and gives no value when the reference
measured is below su3analysis.STEP_REFERENCE_FLOOR (0.02) in size.  A device running a Z3 theory measures that
theory's own reference value.  So the numbers a Z3 device would be REPORTED with are
    as analysed = raw x (SU(3) reference predicted / the Z3 theory's own reference value)
for every corrected step-arm number (None, 'no value', when |Z3 reference| < 0.02), and the raw number for
everything else.  z3_numbers_analysed() and z3_numbers_analysed_fast() (NaN for no value) give them.  This
matters: a theory with x < 0 has an antisymmetric Stage 2 ground state, raw Nstepx X = -1.000 against SU(3)'s
+0.982, but as analysed +0.984; the sign shows only in the unlooked state-preparation number Gx X, which
z3_comparison() therefore lists for the best theory.  best_fit(), the study and z3_comparison() use the numbers
as analysed by default (numbers='analysed'); numbers='raw' reproduces the earlier raw-number figures (the
stored *_raw.json files).  A theory with a fitted number that has no value does not match: it gets the
distance NO_VALUE_DISTANCE.

best_fit(targets, which=None, ...): the (e, x) minimising the largest absolute difference from the targets,
by a dense grid over e in (0, e_max], x in [-x_max, x_max], then a batched pattern search from the best
grid-local minima, then a Nelder-Mead polish of the best few.  Fast swings alias at a few reading times, so
the landscape has many narrow minima; the result is the best theory FOUND.  Its distance is therefore an
upper bound on the true minimum over the scanned range: a small value proves that a close Z3 theory exists;
a large value is as good as the search and says nothing about theories outside the range.

z3_comparison(measured_scored, stage_or_both, params=None): for the analysis code (see its docstring).

Command line (python -I -B code/su3z3.py <command>):
    study      the study of SPEC section 7 / the design note section 4.4 at the reading times in force (Stage 2
               at g2 = 1.5: SPEC amendment 5), numbers as analysed: study.json (the stated range 0 < e <= 40,
               |x| <= 15, STUDY_WIDE: grid 3201 x 12001, started also from the near range's theories),
               study_near.json (e <= 3, |x| <= 1.5) and study_double.json (twice the stated range, e <= 80,
               |x| <= 30, the core fits only, started also from the narrower ranges' theories, so that a wider
               range never reports a larger margin), in rehearsal/z3/ (about 1.5 hours; 'study-wide', 'study-near',
               'study-double' run one part).  Every grid is twice as dense in e and in x as the raw-number
               study's.  The raw-number study made before amendment 11.9 is kept as study_raw.json,
               study_near_raw.json, study_double_raw.json ('study-raw' writes them again)
    times      the search for better reading times (times_search.json), then its verification on twice the
               range at twice the resolution (times_verify.json), in rehearsal/z3/ (about 1.5 hours).  The
               stored files are the evidence for SPEC amendment 5: they were made with the previous Stage 2 times
               at g2 = 1.5, PREVIOUS_STAGE2_TIMES_G150 = (3.5, 7, 10.5, 14), which is what their 'spec_times'
               entry holds; run_times() starts from base_t2 (default: those previous times).  Both files were
               made with raw numbers, before amendment 11.9; a rerun now uses the numbers as analysed, so it
               does not repeat them
    verify     the verification alone, from a stored times_search.json
    ranges     the joint margin of four candidate time sets on three nested ranges (times_ranges.json, numbers
               as analysed; the raw-number table is kept as times_ranges_raw.json): the previous times, the
               adopted times (amendment 5), the best set found, and the previous times plus one T reading at 6.0
    ranges-raw the same table with raw numbers (times_ranges_raw.json)
Every margin is a search result on its range only: closer theories exist on wider ranges (SPEC amendment 11.9).
"""
from __future__ import annotations

import json
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np
from scipy.optimize import minimize

import su3models as M
import su3manifest as MF
# the analysis's own reference map and floor (su3analysis imports no qiskit and does not import this module at
# load time), so that 'as analysed' here is exactly what su3analysis does to measured numbers
from su3analysis import REFERENCE_MAP, STEP_REFERENCE_FLOOR

R2 = 2.0 ** 0.5
SHARED_G2 = 1.5
FRAMING = ('device test: the numbers of Z3 theories of the same form (one link cost e, one plaquette coupling x, '
           'the same with and without the fixed charges), compared with the exact numbers of the SU(3) circuits')

# default search range and resolution (best_fit)
E_MAX = 40.0
X_MAX = 15.0
GRID = (1601, 6001)          # points in e and in x
N_STARTS = 600               # grid-local minima refined
N_POLISH = 12                # best refined points polished by Nelder-Mead

STAGE1_SCORED_ARMS = ('L', 'Lrec', 'Ustep', 'Lstep', 'Lsteprec')
PREVIOUS_STAGE2_TIMES_G150 = (3.5, 7.0, 10.5, 14.0)   # replaced by SPEC amendment 5; the stored time search used them
STEP_ARM_NAMES = ('Ustep', 'Lstep', 'Lsteprec', 'Nstepz', 'Nstepx')
STATE_PREP_ARMS = ('U', 'Gz', 'Gx')
NUMBER_KINDS = ('analysed', 'raw')
# distance given to a theory one of whose fitted numbers has no value as analysed (its Z3 reference is below the
# floor): such a theory cannot match, since a scored number without a value fails the stage
NO_VALUE_DISTANCE = 1.0e6
NUMBERS_NOTE = {
    'analysed': ('as analysed (SPEC amendment 11.9): every step-arm number that su3analysis corrects by its '
                 'reference is raw x (SU(3) reference predicted / the Z3 theory\'s own reference value), no value '
                 'when that Z3 reference is below 0.02 in size; every other number raw'),
    'raw': 'raw: the numbers the Z3 circuits return on a perfect device, without the analysis\'s reference correction',
}


# ----------------------------------------------------------------------------------------------
# the family
# ----------------------------------------------------------------------------------------------
def twin_params(g2):
    """(e, x) of the package's Z3 twin at coupling g2."""
    return (2.0 * g2 / 3.0, 1.0 / (2.0 * g2))


def h1_z3(e, x):
    """Stage 1 Z3 Hamiltonian in the four code words (1, 8, 3s, 6s), embedded as the twin is."""
    H = np.zeros((4, 4))
    H[1, 1] = 9.0 * e
    H[2, 2] = 4.0 * e - x
    H[3, 3] = 10.0 * e
    H[0, 2] = H[2, 0] = -R2 * x
    return H


def h2_z3(e, x):
    """Stage 2 Z3 Hamiltonian in the four code words (P1, P2, unused, J)."""
    H = np.zeros((4, 4))
    H[0, 0] = H[1, 1] = 2.0 * e
    H[2, 2] = H[3, 3] = 4.0 * e
    for a, b in ((0, 1), (0, 3), (1, 3)):
        H[a, b] = H[b, a] = -x
    return H


# ----------------------------------------------------------------------------------------------
# names
# ----------------------------------------------------------------------------------------------
def parse_name(name):
    """'s1_g150_L_t00500:second_reading' -> dict(stage, g2, arm, param, q)."""
    cid, q = name.split(':')
    parts = cid.split('_')
    stage = int(parts[0][1:])
    g2 = int(parts[1][1:]) / 100.0
    arm = parts[2]
    param = None
    if len(parts) > 3:
        p = parts[3]
        param = int(p[1:]) / 1000.0 if p[0] == 't' else int(p[1:])
    return dict(stage=stage, g2=g2, arm=arm, param=param, q=q, name=name)


def stage1_names(g2, times=M.STAGE1_TIMES, step_counts=M.STAGE1_SCORED_STEP_COUNTS, steps=True, variant='look'):
    """Scored names of Stage 1 at one coupling, in the order of su3manifest.scored_names (for the SPEC's
    times and counts).  steps=False leaves the step arms out."""
    La, LSa = ('Lrec', 'Lsteprec') if variant == 'recorded' else ('L', 'Lstep')
    out = []
    for t in times:
        for q in ('second_reading', 'correlation'):
            out.append('%s:%s' % (MF.make_id(1, La, g2, t), q))
    if steps:
        for n in step_counts:
            out.append('%s:A' % MF.make_id(1, 'Ustep', g2, n))
        for n in step_counts:
            for q in ('second_reading', 'correlation'):
                out.append('%s:%s' % (MF.make_id(1, LSa, g2, n), q))
    return out


def stage2_names(g2, times=None, step_counts=M.STAGE2_SCORED_STEP_COUNTS, steps=True, with_m=True):
    """Scored names of Stage 2 at one coupling, in the order of su3manifest.scored_names."""
    times = M.STAGE2_TIMES[g2] if times is None else times
    out = ['%s:X' % MF.make_id(2, 'M', g2)] if with_m else []
    for t in times:
        out.append('%s:p2_given_p1' % MF.make_id(2, 'T', g2, t))
    if steps:
        for n in step_counts:
            out.append('%s:P1' % MF.make_id(2, 'Nstepz', g2, n))
            out.append('%s:P2' % MF.make_id(2, 'Nstepz', g2, n))
            out.append('%s:X' % MF.make_id(2, 'Nstepx', g2, n))
    return out


def stage1_reported_names(g2, times=M.STAGE1_TIMES, state_prep_only=False):
    """Reported Stage 1 numbers: U (state preparation); unless state_prep_only, the kicks Kp, Km and the
    quench Q at the times."""
    out = ['%s:A' % MF.make_id(1, 'U', g2)]
    if not state_prep_only:
        for arm in ('Kp', 'Km', 'Q'):
            for t in times:
                out.append('%s:A' % MF.make_id(1, arm, g2, t))
    return out


def stage2_reported_names(g2):
    """Reported Stage 2 state-preparation numbers: Gz (P1, P2, J) and Gx (X)."""
    return ['%s:%s' % (MF.make_id(2, 'Gz', g2), q) for q in ('P1', 'P2', 'J')] + ['%s:X' % MF.make_id(2, 'Gx', g2)]


# ----------------------------------------------------------------------------------------------
# exact numbers of any Hamiltonian (su3models' routines)
# ----------------------------------------------------------------------------------------------
def numbers_exact(H, names, stage, support):
    """Exact numbers of the named quantities of one stage for the 4 x 4 Hamiltonian H, ground state taken
    within `support` (as PREP).  Returns {name: value}."""
    psi = M.ground_state(H, support).astype(complex)
    out = {}
    cache = {}

    def steps(n):
        if ('s', n) not in cache:
            un = M.STAGE2_UNUSED if stage == 2 else ()
            cache[('s', n)] = np.linalg.matrix_power(M.step_unitary(H, M.STEP_DT[stage], un), n)
        return cache[('s', n)]

    def ref_steps(n):
        # the reference circuits: n/2 steps, then n/2 inverse steps (su3circuits / su3models._ref_steps)
        if ('r', n) not in cache:
            un = M.STAGE2_UNUSED if stage == 2 else ()
            k = n // 2
            cache[('r', n)] = (np.linalg.matrix_power(M.inverse_step_unitary(H, M.STEP_DT[stage], un), k) @
                               np.linalg.matrix_power(M.step_unitary(H, M.STEP_DT[stage], un), k))
        return cache[('r', n)]

    for name in names:
        p = parse_name(name)
        if p['stage'] != stage:
            raise ValueError('name %s is not of stage %d' % (name, stage))
        arm, t, q = p['arm'], p['param'], p['q']
        if stage == 1:
            if arm in ('L', 'Lrec'):
                r = M.looked_readings(psi, M.evolve(H, t))
                r['A'] = r['second_reading']
            elif arm in ('Lstep', 'Lsteprec'):
                r = M.looked_readings(psi, steps(t))
                r['A'] = r['second_reading']
            elif arm in ('refL', 'refLrec'):
                r = M.looked_readings(psi, ref_steps(t))
                r['A'] = r['second_reading']
            elif arm == 'Ustep':
                r = dict(A=M.expval(steps(t) @ psi, M.A1))
            elif arm == 'refU':
                r = dict(A=M.expval(ref_steps(t) @ psi, M.A1))
            elif arm == 'U':
                r = dict(A=M.expval(psi, M.A1))
            elif arm in ('Kp', 'Km', 'F', 'I', 'Q'):
                if arm == 'Q':
                    phi = np.zeros(4, complex)
                    phi[0] = 1.0
                else:
                    phi = {'Kp': M.S_Q1, 'Km': M.SDG_Q1, 'F': M.Z_Q1, 'I': np.eye(4)}[arm] @ psi
                r = dict(A=M.expval(M.evolve(H, t) @ phi, M.A1))
            else:
                raise KeyError('unsupported arm %s' % arm)
        else:
            if arm == 'T':
                col = M.evolve(H, t)[:, 0]
                keep = 1.0 - abs(col[2]) ** 2
                r = dict(p2_given_p1=abs(col[1]) ** 2 / keep, p1_given_p1=abs(col[0]) ** 2 / keep,
                         j_given_p1=abs(col[3]) ** 2 / keep)
            elif arm == 'Nstepz':
                r = M.stage2_plain(steps(t) @ psi)
            elif arm == 'Nstepx':
                r = dict(X=M.expval(steps(t) @ psi, M.X2))
            elif arm == 'refNz':
                r = M.stage2_plain(ref_steps(t) @ psi)
            elif arm == 'refNx':
                r = dict(X=M.expval(ref_steps(t) @ psi, M.X2))
            elif arm == 'Gz':
                r = M.stage2_plain(psi)
            elif arm in ('Gx', 'I'):
                r = dict(X=M.expval(psi, M.X2))
            elif arm == 'F':
                r = dict(X=M.expval(M.Z_Q0 @ psi, M.X2))
            elif arm == 'M':
                X = 0.0
                for k in range(4):
                    proj = np.zeros(4, complex)
                    proj[k] = psi[k]
                    X += M.expval(proj, M.X2)
                r = dict(X=X)
            else:
                raise KeyError('unsupported arm %s' % arm)
        out[name] = float(np.real(r[q]))
    return out


def _by_stage(names):
    s1 = [n for n in names if n.startswith('s1_')]
    s2 = [n for n in names if n.startswith('s2_')]
    if len(s1) + len(s2) != len(names):
        raise ValueError('names must be of Stage 1 or Stage 2')
    return s1, s2


def su3_numbers(names):
    """The SU(3) circuits' exact numbers for the named quantities (each at the g2 of its name).  For the
    compiled waits these are the circuits' values to rounding; step arms are the step circuits' values."""
    out = {}
    s1, s2 = _by_stage(names)
    for stage, lst in ((1, s1), (2, s2)):
        for g2 in sorted({parse_name(n)['g2'] for n in lst}):
            sub = [n for n in lst if parse_name(n)['g2'] == g2]
            H = M.hamiltonian(stage, g2)
            out.update(numbers_exact(H, sub, stage, M.support(stage)))
    return {n: out[n] for n in names}


def z3_numbers(e, x, names):
    """Exact numbers of the Z3 theory (e, x) for the named quantities (su3models' routines)."""
    out = {}
    s1, s2 = _by_stage(names)
    if s1:
        out.update(numbers_exact(h1_z3(e, x), s1, 1, M.STAGE1_TWIN_SUPPORT))
    if s2:
        out.update(numbers_exact(h2_z3(e, x), s2, 2, M.STAGE2_SUPPORT))
    return {n: out[n] for n in names}


# ----------------------------------------------------------------------------------------------
# vectorised closed form for many (e, x)
# ----------------------------------------------------------------------------------------------
def _mm2(a, b):
    """Product of batched 2 x 2 matrices stored as tuples (m00, m01, m10, m11)."""
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
            a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3])


def _pow2(S, n):
    R = None
    P = S
    while n:
        if n & 1:
            R = P if R is None else _mm2(P, R)
        n >>= 1
        if n:
            P = _mm2(P, P)
    return R


def _pow3(S, n):
    R = None
    P = S
    while n:
        if n & 1:
            R = P if R is None else P @ R
        n >>= 1
        if n:
            P = P @ P
    return R


def z3_numbers_fast(E, X, names):
    """Numbers of the Z3 theories (E[i], X[i]) for the named quantities, as an array (len(E), len(names)).
    Closed forms on the two Stage 1 states and the three Stage 2 states; agrees with z3_numbers to rounding
    (tests/test_z3.py)."""
    E = np.asarray(E, dtype=float).ravel()
    X = np.asarray(X, dtype=float).ravel()
    N = E.size
    out = np.empty((N, len(names)))
    parsed = [parse_name(n) for n in names]
    s1 = None
    s2 = None
    cache = {}
    for j, p in enumerate(parsed):
        arm, t, q = p['arm'], p['param'], p['q']
        if p['stage'] == 1:
            if s1 is None:
                b = R2 * X
                half = (4.0 * E - X) / 2.0
                Om = np.hypot(half, b)
                th = 0.5 * np.arctan2(b, half)
                c, s = np.cos(th), np.sin(th)
                meanA = np.cos(2 * th)
                w = np.sin(2 * th) ** 2
                dt = M.STAGE1_DT
                ph = np.exp(-1j * 2.0 * half * dt / 2.0)          # D(dt/2) on the flux state
                cb, sb = np.cos(b * dt), np.sin(b * dt)          # M(dt) = exp(+i b dt sigma_x)
                one = np.ones(N, complex)
                Dm = (one, 0 * one, 0 * one, ph)
                Mm = (cb + 0j, 1j * sb, 1j * sb, cb + 0j)
                S = _mm2(Dm, _mm2(Mm, Dm))
                s1 = dict(Om=Om, c=c, s=s, meanA=meanA, w=w, S=S, k=meanA, m=np.sin(2 * th), half=half)
            g = s1
            if arm in ('L', 'Lrec'):
                corr = 1.0 - 2.0 * g['w'] * np.sin(g['Om'] * t) ** 2
                val = {'correlation': corr, 'second_reading': g['meanA'] * corr, 'A': g['meanA'] * corr,
                       'first_reading': g['meanA']}[q]
            elif arm in ('Lstep', 'Lsteprec', 'Ustep'):
                key = ('s1', t)
                if key not in cache:
                    cache[key] = _pow2(g['S'], t)
                U = cache[key]
                if arm == 'Ustep':
                    f0 = U[0] * g['c'] + U[1] * g['s']
                    f1 = U[2] * g['c'] + U[3] * g['s']
                    val = np.abs(f0) ** 2 - np.abs(f1) ** 2
                else:
                    corr = 2.0 * np.abs(U[0]) ** 2 - 1.0
                    val = {'correlation': corr, 'second_reading': g['meanA'] * corr, 'A': g['meanA'] * corr,
                           'first_reading': g['meanA']}[q]
            elif arm in ('U', 'I', 'refU'):
                # refU: n/2 steps and their exact inverse leave the ground state as it was
                val = g['meanA']
            elif arm in ('refL', 'refLrec'):
                # look, then the identity: the second reading repeats the first
                val = {'correlation': np.ones(N), 'second_reading': g['meanA'], 'A': g['meanA'],
                       'first_reading': g['meanA']}[q]
            elif arm in ('Kp', 'Km', 'F', 'Q'):
                C, Sn = np.cos(g['Om'] * t), np.sin(g['Om'] * t)
                k, m = g['k'], g['m']
                u00, u01, u10, u11 = C + 1j * Sn * k, 1j * Sn * m, 1j * Sn * m, C - 1j * Sn * k
                if arm == 'Q':
                    a0, a1 = 1.0 + 0j, 0.0 + 0j
                else:
                    a0 = g['c'] + 0j
                    a1 = {'Kp': 1j, 'Km': -1j, 'F': -1.0}[arm] * g['s']
                f0 = u00 * a0 + u01 * a1
                f1 = u10 * a0 + u11 * a1
                val = np.abs(f0) ** 2 - np.abs(f1) ** 2
            else:
                raise KeyError('unsupported arm %s' % arm)
        else:
            if s2 is None:
                Ea = 2.0 * E + X
                al, ga, be = 2.0 * E - X, 4.0 * E, -R2 * X
                mid, hd = (al + ga) / 2.0, (al - ga) / 2.0
                r = np.hypot(hd, be)
                phi = 0.5 * np.arctan2(be, hd)
                Es0 = mid - r
                gs, gj = -np.sin(phi), np.cos(phi)          # ground of the symmetric block, in (s, j)
                sgn = np.where(gs < 0, -1.0, 1.0)
                gs, gj = gs * sgn, gj * sgn
                anti = Ea < Es0
                psi = np.empty((N, 3), complex)
                psi[:, 0] = np.where(anti, 1 / R2, gs / R2)
                psi[:, 1] = np.where(anti, -1 / R2, gs / R2)
                psi[:, 2] = np.where(anti, 0.0, gj)
                dt = M.STAGE2_DT
                h = -X

                def pair(i, k, tau):
                    F = np.zeros((N, 3, 3), complex)
                    F[:, 0, 0] = F[:, 1, 1] = F[:, 2, 2] = 1.0
                    F[:, i, i] = F[:, k, k] = np.cos(h * tau)
                    F[:, i, k] = F[:, k, i] = -1j * np.sin(h * tau)
                    return F
                D = np.zeros((N, 3, 3), complex)
                for i, d in enumerate((2.0 * E, 2.0 * E, 4.0 * E)):
                    D[:, i, i] = np.exp(-1j * d * dt / 2.0)
                A01, A02, B12 = pair(0, 1, dt / 2), pair(0, 2, dt / 2), pair(1, 2, dt)
                S = D @ A01 @ A02 @ B12 @ A02 @ A01 @ D
                s2 = dict(Ea=Ea, mid=mid, r=r, phi=phi, psi=psi, S=S)
            g = s2
            if arm == 'T':
                us = np.exp(-1j * g['mid'] * t) * (np.cos(g['r'] * t) - 1j * np.sin(g['r'] * t) * np.cos(2 * g['phi']))
                ua = np.exp(-1j * g['Ea'] * t)
                p2 = np.abs(us - ua) ** 2 / 4.0
                p1 = np.abs(us + ua) ** 2 / 4.0
                val = {'p2_given_p1': p2, 'p1_given_p1': p1, 'j_given_p1': 1.0 - p1 - p2}[q]
            elif arm in ('Nstepz', 'Nstepx', 'Gz', 'Gx', 'I', 'F', 'refNz', 'refNx'):
                # refNz, refNx: the ground state itself (n/2 steps, then their exact inverse)
                if arm in ('Nstepz', 'Nstepx'):
                    key = ('s2', t)
                    if key not in cache:
                        cache[key] = np.einsum('nij,nj->ni', _pow3(g['S'], t), g['psi'])
                    f = cache[key]
                else:
                    f = g['psi']
                if q == 'X':
                    val = 2.0 * np.real(np.conj(f[:, 0]) * f[:, 1])
                    if arm == 'F':
                        val = -val
                else:
                    val = {'P1': np.abs(f[:, 0]) ** 2, 'P2': np.abs(f[:, 1]) ** 2, 'J': np.abs(f[:, 2]) ** 2,
                           'unused': np.zeros(N)}[q]
            elif arm == 'M':
                val = np.zeros(N)
            else:
                raise KeyError('unsupported arm %s' % arm)
        out[:, j] = val
    return out


# ----------------------------------------------------------------------------------------------
# numbers as the analysis would report them (SPEC amendment 11.9)
# ----------------------------------------------------------------------------------------------
def reference_of(name):
    """The reference number su3analysis divides the named number by ('circuit_id:quantity'), or None when the
    analysis reports the number uncorrected.  Exactly su3analysis.REFERENCE_MAP: same arm, same coupling, same
    step count, same quantity."""
    p = parse_name(name)
    rule = REFERENCE_MAP.get(p['stage'], {}).get(p['arm'])
    if rule is None or p['q'] not in rule[1]:
        return None
    return '%s:%s' % (MF.make_id(p['stage'], rule[0], p['g2'], p['param']), p['q'])


_SU3_REF = {}


def su3_reference_values(refs):
    """{reference name: the SU(3) circuit's predicted value} (cached; the exact routines, which equal the stored
    predictions of the reference circuits; tests/test_z3.py)."""
    miss = [r for r in refs if r not in _SU3_REF]
    if miss:
        _SU3_REF.update(su3_numbers(miss))
    return {r: _SU3_REF[r] for r in refs}


def _reference_plan(names):
    refs = {n: reference_of(n) for n in names}
    uniq = sorted({r for r in refs.values() if r is not None})
    return refs, uniq


def z3_numbers_raw(e, x, names):
    """The raw numbers of the Z3 theory (e, x) (= z3_numbers; the name says which kind)."""
    return z3_numbers(e, x, names)


def z3_numbers_analysed(e, x, names):
    """The numbers of the Z3 theory (e, x) as su3analysis would report them for a perfect device running it:
    raw x (SU(3) reference predicted / the theory's own reference value) for every number the analysis corrects,
    None when |the theory's reference| < STEP_REFERENCE_FLOOR; the raw number otherwise.  {name: value or None}."""
    refs, uniq = _reference_plan(names)
    raw = z3_numbers(e, x, list(dict.fromkeys(list(names) + uniq)))
    su = su3_reference_values(uniq)
    out = {}
    for n in names:
        r = refs[n]
        if r is None:
            out[n] = raw[n]
        elif abs(raw[r]) < STEP_REFERENCE_FLOOR:
            out[n] = None
        else:
            out[n] = raw[n] * su[r] / raw[r]
    return out


def z3_numbers_analysed_fast(E, X, names):
    """z3_numbers_analysed for many theories at once: array (len(E), len(names)), NaN where there is no value."""
    refs, uniq = _reference_plan(names)
    V = z3_numbers_fast(E, X, list(names) + uniq)
    out = V[:, :len(names)].copy()
    if not uniq:
        return out
    col = {r: len(names) + k for k, r in enumerate(uniq)}
    su = su3_reference_values(uniq)
    for j, n in enumerate(names):
        r = refs[n]
        if r is None:
            continue
        z = V[:, col[r]]
        ok = np.abs(z) >= STEP_REFERENCE_FLOOR
        with np.errstate(divide='ignore', invalid='ignore'):
            out[:, j] = np.where(ok, out[:, j] * su[r] / np.where(ok, z, 1.0), np.nan)
    return out


def numbers_of(e, x, names, numbers='analysed'):
    """{name: value or None} of the Z3 theory (e, x): numbers='analysed' (default) or 'raw'."""
    if numbers == 'analysed':
        return z3_numbers_analysed(e, x, names)
    if numbers == 'raw':
        return z3_numbers(e, x, names)
    raise ValueError('numbers must be one of %s' % (NUMBER_KINDS,))


def _fast_of(numbers):
    if numbers == 'analysed':
        return z3_numbers_analysed_fast
    if numbers == 'raw':
        return z3_numbers_fast
    raise ValueError('numbers must be one of %s' % (NUMBER_KINDS,))


# ----------------------------------------------------------------------------------------------
# best fit
# ----------------------------------------------------------------------------------------------
def _objective(E, X, names, tv, chunk=150000, numbers='analysed'):
    """Largest |Z3 number - target| for each (E[i], X[i]); a number without a value (as analysed) counts as
    NO_VALUE_DISTANCE."""
    E = np.asarray(E, float).ravel()
    X = np.asarray(X, float).ravel()
    fast = _fast_of(numbers)
    out = np.empty(E.size)
    for a in range(0, E.size, chunk):
        d = np.abs(fast(E[a:a + chunk], X[a:a + chunk], names) - tv[None, :])
        out[a:a + chunk] = np.max(np.where(np.isnan(d), NO_VALUE_DISTANCE, d), axis=1)
    return out


def _local_minima_2d(F, k):
    """Flat indices of up to k grid points that are not larger than any of their 8 neighbours, best first."""
    P = np.pad(F, 1, mode='constant', constant_values=np.inf)
    core = P[1:-1, 1:-1]
    ok = np.ones_like(F, dtype=bool)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di or dj:
                ok &= core <= P[1 + di:P.shape[0] - 1 + di, 1 + dj:P.shape[1] - 1 + dj]
    idx = np.flatnonzero(ok)
    idx = idx[np.argsort(F.ravel()[idx])]
    return idx[:k]


def _pattern_search(E0, X0, hE, hX, names, tv, e_lo, e_hi, x_lo, x_hi, iters=400, tol=1e-11, numbers='analysed'):
    """Batched compass search (8 directions, step halved when no neighbour improves) for many starts."""
    E = np.array(E0, float)
    X = np.array(X0, float)
    hE = np.full(E.size, hE, float)
    hX = np.full(E.size, hX, float)
    f = _objective(E, X, names, tv, numbers=numbers)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    for _ in range(iters):
        active = (hE > tol) | (hX > tol)
        if not active.any():
            break
        ia = np.flatnonzero(active)
        best_f = f[ia].copy()
        best_E = E[ia].copy()
        best_X = X[ia].copy()
        for de, dx in dirs:
            Ec = np.clip(E[ia] + de * hE[ia], e_lo, e_hi)
            Xc = np.clip(X[ia] + dx * hX[ia], x_lo, x_hi)
            fc = _objective(Ec, Xc, names, tv, numbers=numbers)
            better = fc < best_f
            best_f = np.where(better, fc, best_f)
            best_E = np.where(better, Ec, best_E)
            best_X = np.where(better, Xc, best_X)
        moved = best_f < f[ia]
        E[ia], X[ia], f[ia] = best_E, best_X, best_f
        hE[ia] = np.where(moved, hE[ia], hE[ia] / 2)
        hX[ia] = np.where(moved, hX[ia], hX[ia] / 2)
    return E, X, f


def _distinct(E, X, f, k, sep=1e-3):
    order = np.argsort(f)
    out = []
    for i in order:
        if all(abs(E[i] - a) > sep or abs(X[i] - b) > sep for a, b, _ in out):
            out.append((float(E[i]), float(X[i]), float(f[i])))
        if len(out) >= k:
            break
    return out


def _largest(rows, key='difference'):
    """(largest |difference|, its name) over table rows; a row without a value counts as NO_VALUE_DISTANCE."""
    best = (-1.0, None)
    for r in rows:
        d = NO_VALUE_DISTANCE if r[key] is None else abs(r[key])
        if d > best[0]:
            best = (d, r['name'])
    return best


def _table(e, x, names, targets, numbers='analysed'):
    """Rows: name, target, z3 (the kind `numbers`), z3_raw, difference, difference_raw; a number the analysis
    corrects also carries its reference (name, the SU(3) value predicted, the Z3 theory's own value)."""
    raw = z3_numbers(e, x, names)
    z = numbers_of(e, x, names, numbers)
    refs, uniq = _reference_plan(names)
    zr = z3_numbers(e, x, uniq) if uniq else {}
    su = su3_reference_values(uniq)
    rows = []
    for n in names:
        t = float(targets[n])
        row = dict(name=n, target=t, z3=z[n], z3_raw=raw[n], difference=None if z[n] is None else z[n] - t,
                   difference_raw=raw[n] - t)
        if refs[n] is not None:
            row['reference'] = dict(name=refs[n], su3=su[refs[n]], z3=zr[refs[n]])
        rows.append(row)
    return rows


def best_fit(targets, which=None, e_max=E_MAX, x_max=X_MAX, grid=GRID, n_starts=N_STARTS, n_polish=N_POLISH,
             e_min=None, x_min=None, extra_starts=(), numbers='analysed'):
    """The Z3 theory (e, x) minimising the largest absolute difference from `targets` ({name: value}),
    over the names in `which` (default: all names of targets).  Names of Stage 1 and Stage 2 may be mixed
    (a joint fit with one (e, x)), but each stage must use one coupling g2.  numbers: 'analysed' (default: the
    Z3 numbers as su3analysis would report them, SPEC amendment 11.9) or 'raw'.

    Search: grid of grid[0] x grid[1] points over e in [e_min, e_max] (default e_min = e_max / (grid[0] - 1)
    / 10, so e > 0), x in [x_min, x_max] (default x_min = -x_max); the n_starts best grid-local minima (and
    any extra_starts (e, x)) refined by a batched pattern search; the n_polish best polished by Nelder-Mead.

    Returns dict(e, x, numbers, max_difference (of the kind `numbers`), worst, max_difference_raw and
    worst_raw (the raw numbers of the same theory, for comparison), table (rows as _table, from the exact
    routines), runners_up (distinct refined minima: e, x, max_difference), search (range and settings))."""
    if numbers not in NUMBER_KINDS:
        raise ValueError('numbers must be one of %s' % (NUMBER_KINDS,))
    names = list(targets) if which is None else list(which)
    s1, s2 = _by_stage(names)
    for lst in (s1, s2):
        if len({parse_name(n)['g2'] for n in lst}) > 1:
            raise ValueError('a stage mixes couplings; fit one g2 per stage')
    tv = np.array([float(targets[n]) for n in names])
    ne, nx = grid
    e_lo = e_max / (ne - 1) / 10.0 if e_min is None else e_min
    x_lo = -x_max if x_min is None else x_min
    Eg = np.linspace(e_lo, e_max, ne)
    Xg = np.linspace(x_lo, x_max, nx)
    F = np.empty((ne, nx))
    rows_per = max(1, 300000 // nx)
    for a in range(0, ne, rows_per):
        ee, xx = np.meshgrid(Eg[a:a + rows_per], Xg, indexing='ij')
        F[a:a + rows_per] = _objective(ee, xx, names, tv, numbers=numbers).reshape(ee.shape)
    idx = _local_minima_2d(F, n_starts)
    ie, ix = np.unravel_index(idx, F.shape)
    E0 = list(Eg[ie]) + [p[0] for p in extra_starts]
    X0 = list(Xg[ix]) + [p[1] for p in extra_starts]
    hE = (Eg[1] - Eg[0])
    hX = (Xg[1] - Xg[0])
    E1, X1, f1 = _pattern_search(E0, X0, hE, hX, names, tv, e_lo, e_max, x_lo, x_max, numbers=numbers)
    cands = _distinct(E1, X1, f1, max(n_polish, 10))
    polished = []
    for (e0, x0, f0) in cands[:n_polish]:
        fun = lambda p: float(_objective([p[0]], [p[1]], names, tv, numbers=numbers)[0]) if (e_lo <= p[0] <= e_max and x_lo <= p[1] <= x_max) else 9.0  # noqa: E731
        res = minimize(fun, [e0, x0], method='Nelder-Mead',
                       options=dict(xatol=1e-12, fatol=1e-13, maxiter=4000, initial_simplex=[[e0, x0], [e0 + hE / 20, x0], [e0, x0 + hX / 20]]))
        if res.fun < f0:
            polished.append((float(res.x[0]), float(res.x[1]), float(res.fun)))
        else:
            polished.append((e0, x0, f0))
    allc = polished + cands[n_polish:]
    allc.sort(key=lambda r: r[2])
    e, x, _ = allc[0]
    table = _table(e, x, names, targets, numbers)
    md, worst = _largest(table)
    md_raw, worst_raw = _largest(table, 'difference_raw')
    seen = []
    for r in allc:
        if all(abs(r[0] - a) > 1e-3 or abs(r[1] - b) > 1e-3 for a, b, _ in seen):
            seen.append(r)
    return dict(e=e, x=x, numbers=numbers, max_difference=md, worst=worst, max_difference_raw=md_raw,
                worst_raw=worst_raw, table=table,
                runners_up=[dict(e=a, x=b, max_difference=c) for a, b, c in seen[1:11]],
                search=dict(e_range=[e_lo, e_max], x_range=[x_lo, x_max], grid=[ne, nx], n_starts=int(len(E0)),
                            n_polish=n_polish, method='grid, batched pattern search, Nelder-Mead polish',
                            numbers=numbers, e_step=float(Eg[1] - Eg[0]), x_step=float(Xg[1] - Xg[0]),
                            note='best theory found: an upper bound on the minimum over the scanned range'))


def max_difference(a, b, names):
    """Largest |a - b| over names; a value None (no value as analysed) counts as NO_VALUE_DISTANCE."""
    return max((NO_VALUE_DISTANCE if a[n] is None or b[n] is None else abs(float(a[n]) - float(b[n])))
               for n in names)


# ----------------------------------------------------------------------------------------------
# analysis hook
# ----------------------------------------------------------------------------------------------
def z3_comparison(measured_scored, stage_or_both, params=None):
    """Compare measured scored numbers with the best-fitting Z3 theory of the same form and with the SU(3)
    predictions.  Reported only, never with a verdict (SPEC amendments 7b and 11.9).

    measured_scored: {scored name 'circuit_id:quantity': measured value or None} (e.g. from an analysis
        result: {row['name']: row['average'] for row in result['scored']}); None values are left out.  The
        measured step-arm numbers are the analysis's reference-corrected ones, so the Z3 numbers they are
        compared with are the numbers AS ANALYSED (z3_numbers_analysed): a device running a Z3 theory exactly
        is fitted by that theory.
    stage_or_both: 1 or 2 (each coupling of that stage fitted separately), or 'both' (the names of both
        stages at the shared coupling g2 = 1.5, fitted jointly with one (e, x); other names ignored).
    params: optional overrides of best_fit's settings (e_max, x_max, grid, n_starts, n_polish, numbers).

    Returns a JSON-serialisable dict: for each fit, the names used; the best Z3 theory (e, x), its largest
    |Z3 - measured| as analysed and, for comparison, with its raw numbers; the SU(3) predictions' largest
    |SU(3) - measured|; the twin's (as analysed and raw); a per-name table (measured, SU(3), best Z3 as analysed
    and raw, twin as analysed and raw); and, for every Stage 2 coupling of the fit, 'unlooked_x': the raw X of
    the state-preparation arm Gx (no reference correction) of the best theory and of the twin next to the SU(3)
    value, because the reference correction of Nstepx hides the sign of a theory's X."""
    p = dict(params or {})
    numbers = p.get('numbers', 'analysed')
    vals = {k: float(v) for k, v in measured_scored.items() if v is not None}
    if stage_or_both == 'both':
        tag = MF.gtag(SHARED_G2)
        groups = {'both_' + tag: [n for n in vals if n.split('_')[1] == tag and n[:2] in ('s1', 's2')]}
    elif stage_or_both in (1, 2):
        pre = 's%d_' % stage_or_both
        groups = {}
        for n in vals:
            if n.startswith(pre):
                groups.setdefault('stage%d_%s' % (stage_or_both, n.split('_')[1]), []).append(n)
    else:
        raise ValueError("stage_or_both must be 1, 2 or 'both'")
    fits = {}
    for key, names in sorted(groups.items()):
        names = [n for n in names if parse_name(n)['arm'] != 'M']   # M: X is 0 for every theory of the form
        if not names:
            continue
        bf = best_fit(vals, which=names, **p)
        su3 = su3_numbers(names)
        g2s = sorted({parse_name(n)['g2'] for n in names})
        tw, tw_raw = {}, {}
        for g2 in g2s:
            sub = [n for n in names if parse_name(n)['g2'] == g2]
            tw.update(numbers_of(*twin_params(g2), sub, numbers))
            tw_raw.update(z3_numbers(*twin_params(g2), sub))
        zt = {r['name']: r['z3'] for r in bf['table']}
        zr = {r['name']: r['z3_raw'] for r in bf['table']}
        g2_s2 = sorted({parse_name(n)['g2'] for n in names if n.startswith('s2_')})
        unlooked = []
        for g2 in g2_s2:
            gx = '%s:X' % MF.make_id(2, 'Gx', g2)
            unlooked.append(dict(name=gx, su3=su3_numbers([gx])[gx], best_z3_raw=z3_numbers(bf['e'], bf['x'], [gx])[gx],
                                 twin_raw=z3_numbers(*twin_params(g2), [gx])[gx]))
        fits[key] = dict(
            names=names, n=len(names), numbers=numbers,
            best_z3=dict(e=bf['e'], x=bf['x'], max_difference_from_measured=bf['max_difference'], worst=bf['worst'],
                         max_difference_raw_from_measured=bf['max_difference_raw'], worst_raw=bf['worst_raw']),
            su3=dict(max_difference_from_measured=max_difference(su3, vals, names)),
            twin_same_couplings=dict(params={MF.gtag(g): list(twin_params(g)) for g in g2s},
                                     max_difference_from_measured=max_difference(tw, vals, names),
                                     max_difference_raw_from_measured=max_difference(tw_raw, vals, names)),
            table=[dict(name=n, measured=vals[n], su3=su3[n], best_z3=zt[n], best_z3_raw=zr[n], twin=tw[n],
                        twin_raw=tw_raw[n]) for n in names],
            unlooked_x=unlooked,
            search=bf['search'])
    return dict(framing=FRAMING, stage=stage_or_both, fits=fits, numbers=NUMBERS_NOTE[numbers],
                note=('reported without a verdict (SPEC amendments 7b and 11.9); M:X is left out of the fit because '
                      'it is 0 for every theory of this form; best_z3 is the best theory found in the scanned range '
                      '(an upper bound on the true minimum there; closer theories exist on wider ranges); the '
                      'Z3 numbers are compared as the analysis would report them, the raw ones are listed beside '
                      'them; unlooked_x is the reported state-preparation X of arm Gx (raw), whose sign the '
                      'reference correction of the step arms hides'))


def measured_from_result(result):
    """{scored name: average} from an su3analysis.analyze_stage result."""
    return {r['name']: r.get('average') for r in result.get('scored', [])}


# ----------------------------------------------------------------------------------------------
# the study
# ----------------------------------------------------------------------------------------------
def _fit_record(targets, names, label, numbers='analysed', **kw):
    """One fit of the study: margin (of the kind `numbers`) and, for the same theory, the raw-number distance
    margin_raw; the twin's distance both ways."""
    t0 = time.time()
    bf = best_fit(targets, which=names, numbers=numbers, **kw)
    twin, twin_raw = {}, {}
    for g2 in sorted({parse_name(n)['g2'] for n in names}):
        sub = [n for n in names if parse_name(n)['g2'] == g2]
        twin.update(numbers_of(*twin_params(g2), sub, numbers))
        twin_raw.update(z3_numbers(*twin_params(g2), sub))
    return dict(label=label, n_numbers=len(names), names=names, numbers=numbers, margin=bf['max_difference'],
                e=bf['e'], x=bf['x'], worst=bf['worst'], margin_raw=bf['max_difference_raw'], worst_raw=bf['worst_raw'],
                twin_distance=max_difference(twin, targets, names),
                twin_distance_raw=max_difference(twin_raw, targets, names),
                table=bf['table'], runners_up=bf['runners_up'], search=bf['search'],
                seconds=round(time.time() - t0, 1))


def study_fits():
    """The list of (label, names) fitted in the study (targets: the SU(3) numbers of those names)."""
    g = SHARED_G2
    s1 = stage1_names(g)
    s2 = [n for n in stage2_names(g) if ':X' not in n or 'Nstepx' in n]      # M:X is 0 for every theory
    s1_nostep = stage1_names(g, steps=False)
    s2_nostep = stage2_names(g, steps=False, with_m=False)
    rep1 = stage1_reported_names(g, state_prep_only=True)
    rep2 = stage2_reported_names(g)
    rep1_all = stage1_reported_names(g)
    fits = [
        ('g150_stage1_scored', s1),
        ('g150_stage2_scored', s2),
        ('g150_both_scored', s1 + s2),
        ('g100_stage1_scored', stage1_names(1.0)),
        ('g200_stage2_scored', [n for n in stage2_names(2.0) if not n.startswith('s2_g200_M:')]),
        ('g150_both_scored_plus_state_prep', s1 + s2 + rep1 + rep2),
        ('g150_both_scored_without_step_arms', s1_nostep + s2_nostep),
        ('g150_both_scored_without_step_arms_plus_state_prep', s1_nostep + s2_nostep + rep1 + rep2),
        ('g150_both_scored_plus_all_reported', s1 + s2 + rep1_all + rep2),
        ('g150_stage1_scored_plus_state_prep', s1 + rep1),
        ('g150_stage2_scored_plus_state_prep', s2 + rep2),
    ]
    return fits


# Search settings of the stored study (numbers as analysed, SPEC amendment 11.9).  Each grid is twice as dense in e
# and in x as the raw-number study's (study_raw.json: (1601, 6001); near (601, 1201); double (3201, 24001)), because
# the correction makes the landscape steeper near a small Z3 reference.  STUDY_WIDE: e step 0.0125, x step 0.0025.
STUDY_WIDE = dict(grid=(3201, 12001))
NEAR = dict(e_max=3.0, x_max=1.5, grid=(1201, 2401))     # within about three times the SU(3) values (1, 1/3)
DOUBLE = dict(e_max=80.0, x_max=30.0, grid=(6401, 24001))   # twice the stated range; the same steps as STUDY_WIDE
#                                                             in e and in x
RAW_STUDY = dict(wide=dict(), near=dict(e_max=3.0, x_max=1.5, grid=(601, 1201)),
                 double=dict(e_max=80.0, x_max=30.0, grid=(3201, 24001)))     # the settings of the *_raw.json files
DOUBLE_FITS = ('g150_stage1_scored', 'g150_stage2_scored', 'g150_both_scored', 'g100_stage1_scored',
               'g200_stage2_scored')


def run_study(outdir, fname='study.json', only=None, starts_from=None, numbers='analysed', **kw):
    """The study at the search range given by kw (default: best_fit's wide range); written to outdir/fname.
    only: the labels to fit (default: every fit of study_fits()); starts_from: a stored study document whose
    theory of the same label is added as an extra start (so a wider range never reports a larger margin), or a
    list of such documents (every theory of the label inside the range is added); numbers: 'analysed' (default,
    SPEC amendment 11.9) or 'raw'."""
    os.makedirs(outdir, exist_ok=True)
    recs = []
    docs = starts_from if isinstance(starts_from, (list, tuple)) else [starts_from or {}]
    e_hi, x_hi = kw.get('e_max', E_MAX), kw.get('x_max', X_MAX)
    prior = {}
    for d in docs:
        for r in (d or {}).get('fits', []):
            if 0 < r['e'] <= e_hi and abs(r['x']) <= x_hi:
                prior.setdefault(r['label'], []).append((r['e'], r['x']))
    for label, names in study_fits():
        if only is not None and label not in only:
            continue
        tg = su3_numbers(names)
        kw2 = dict(kw)
        if label in prior:
            kw2['extra_starts'] = prior[label]
        r = _fit_record(tg, names, label, numbers=numbers, **kw2)
        recs.append(r)
        print('%-55s n=%2d  margin %.4f at e=%.5f x=%+.5f  (worst %s; raw numbers of that theory %.4f; twin %.4f; '
              '%.0f s)' % (label, r['n_numbers'], r['margin'], r['e'], r['x'], r['worst'], r['margin_raw'],
                           r['twin_distance'], r['seconds']), flush=True)
    doc = dict(framing=FRAMING, family=dict(stage1='H = [[0, -sqrt2 x], [-sqrt2 x, 4e - x]] on (no flux, one unit of flux)',
                                            stage2='H = diag(2e, 2e, 4e) - x (all off-diagonal 1) on (P1, P2, J)',
                                            twin='(e, x) = (2 g2/3, 1/(2 g2))'),
               numbers=numbers, numbers_definition=NUMBERS_NOTE[numbers],
               margin_definition=('largest |Z3 - SU(3)| over the named numbers for the best Z3 theory found, the Z3 '
                                  'numbers %s; an upper bound on the true minimum over the scanned range, and a '
                                  'search result on that range only (closer theories exist on wider ranges); '
                                  'margin_raw is the same theory\'s distance with its raw numbers'
                                  % ('as analysed' if numbers == 'analysed' else 'raw')),
               search_range=recs[0]['search'] if recs else None,
               reading_times=dict(stage1=list(M.STAGE1_TIMES),
                                  stage2={('%g' % g): list(t) for g, t in sorted(M.STAGE2_TIMES.items())},
                                  note='Stage 2 times at g2 = 1.5 from SPEC amendment 5'),
               fits=recs)
    with open(os.path.join(outdir, fname), 'w') as f:
        json.dump(doc, f, indent=1, allow_nan=False)
        f.write('\n')
    return doc


# ----------------------------------------------------------------------------------------------
# better reading times
# ----------------------------------------------------------------------------------------------
SIGNAL_RULE = ('a reading-time set is admissible if every predicted scored number is a reasonable signal: the '
               'correlation of L is at least %.2f below 1 (the value of an idle device) at every Stage 1 time, at '
               'both Stage 1 couplings (1.0 and 1.5), and P(P2 | P1) of T is at least %.2f (an idle device gives 0) '
               'at every Stage 2 time')
MIN_DROP = 0.03
MIN_T = 0.15


def signal_ok(t1, t2, g2=SHARED_G2, min_drop=MIN_DROP, min_t=MIN_T, g2_stage1_other=1.0):
    """Whether every predicted scored number at these reading times is a reasonable signal (SIGNAL_RULE)."""
    for g in (g2, g2_stage1_other):
        v = su3_numbers(['%s:correlation' % MF.make_id(1, 'L', g, t) for t in t1])
        if min(1.0 - x for x in v.values()) < min_drop:
            return False
    v = su3_numbers(['%s:p2_given_p1' % MF.make_id(2, 'T', g2, t) for t in t2])
    return all(x >= min_t for x in v.values())


def _l_names(g2, t1):
    return ['%s:%s' % (MF.make_id(1, 'L', g2, t), q) for t in t1 for q in ('second_reading', 'correlation')]


def _t_names(g2, t2):
    return ['%s:p2_given_p1' % MF.make_id(2, 'T', g2, t) for t in t2]


class MarginSearcher:
    """Joint margin m* at g2 = 1.5 for many choices of reading times, fast.  The step arms (Ustep, Lstep at
    2 and 4 steps; Nstep at 4 steps) do not depend on the reading times: their largest difference d_fixed is
    computed once on a grid, and only grid points with d_fixed < cap are kept (a point with d_fixed >= cap
    cannot give a margin below cap; a margin at or above cap is returned as cap, meaning 'at least cap').
    For a set of times, the L and T numbers are added on the kept points, the best grid-local minima are
    refined by pattern search with the full objective."""

    def __init__(self, g2=SHARED_G2, e_max=E_MAX, x_max=X_MAX, grid=(1601, 15001), cap=0.2, fixed_extra=(),
                 numbers='analysed'):
        self.g2 = g2
        self.numbers = numbers
        self.fixed = ([n for n in stage1_names(g2) if '_L_' not in n] +
                      [n for n in stage2_names(g2) if '_Nstep' in n] + list(fixed_extra))
        ne, nx = grid
        self.e_lo, self.e_hi, self.x_lo, self.x_hi = e_max / (ne - 1) / 10.0, e_max, -x_max, x_max
        self.Eg = np.linspace(self.e_lo, e_max, ne)
        self.Xg = np.linspace(-x_max, x_max, nx)
        self.cap = cap
        tf = su3_numbers(self.fixed)
        tv = np.array([tf[n] for n in self.fixed])
        F = np.empty((ne, nx))
        rows_per = max(1, 300000 // nx)
        for a in range(0, ne, rows_per):
            ee, xx = np.meshgrid(self.Eg[a:a + rows_per], self.Xg, indexing='ij')
            F[a:a + rows_per] = _objective(ee, xx, self.fixed, tv, numbers=numbers).reshape(ee.shape)
        self.Ffixed = F
        self.keep = np.flatnonzero(F.ravel() < cap)
        ie, ix = np.unravel_index(self.keep, F.shape)
        self.Ek, self.Xk = self.Eg[ie], self.Xg[ix]

    def margin(self, t1, t2, n_starts=200, extra_names=(), extra_starts=()):
        names = self.fixed + _l_names(self.g2, t1) + _t_names(self.g2, t2) + list(extra_names)
        var = names[len(self.fixed):]
        tg = su3_numbers(names)
        tv = np.array([tg[n] for n in var])
        Fv = np.full(self.Ffixed.size, np.inf)
        Fv[self.keep] = np.maximum(self.Ffixed.ravel()[self.keep],
                                   _objective(self.Ek, self.Xk, var, tv, numbers=self.numbers))
        Fv = Fv.reshape(self.Ffixed.shape)
        idx = _local_minima_2d(Fv, n_starts)
        idx = idx[np.isfinite(Fv.ravel()[idx])]
        extra_starts = [p for p in extra_starts if p[0] is not None]
        if idx.size == 0 and not extra_starts:
            return dict(margin=self.cap, e=None, x=None, at_least=True)
        ie, ix = np.unravel_index(idx, Fv.shape)
        tva = np.array([tg[n] for n in names])
        E0 = np.r_[self.Eg[ie], [p[0] for p in extra_starts]]
        X0 = np.r_[self.Xg[ix], [p[1] for p in extra_starts]]
        E1, X1, f1 = _pattern_search(E0, X0, self.Eg[1] - self.Eg[0], self.Xg[1] - self.Xg[0],
                                     names, tva, self.e_lo, self.e_hi, self.x_lo, self.x_hi, iters=200, tol=1e-9,
                                     numbers=self.numbers)
        i = int(np.argmin(f1))
        m = float(f1[i])
        return dict(margin=min(m, self.cap), e=float(E1[i]), x=float(X1[i]), at_least=m >= self.cap)


def search_times(searcher, base_t1=M.STAGE1_TIMES, base_t2=PREVIOUS_STAGE2_TIMES_G150, rounds=3, n_random=120,
                 n_local=60, seed=2026, log=print):
    """Search five Stage 1 times in [0.25, 8] (grid 0.05, spacing >= 0.25) and four Stage 2 times in [1, 30]
    (grid 0.1, spacing >= 1) maximising the joint margin, among admissible sets (signal_ok).  Alternates:
    Stage 2 times with Stage 1 fixed, then Stage 1 times with Stage 2 fixed; random sets plus local moves of
    the best.  Returns the evaluated sets, best first."""
    rng = np.random.default_rng(seed)
    base_t2 = tuple(M.STAGE2_TIMES[searcher.g2]) if base_t2 is None else tuple(base_t2)
    seen = {}

    def ev(t1, t2):
        key = (tuple(round(t, 3) for t in t1), tuple(round(t, 3) for t in t2))
        if key in seen:
            return seen[key]
        if not signal_ok(key[0], key[1], searcher.g2):
            seen[key] = None
            return None
        r = searcher.margin(*key)
        r.update(t1=list(key[0]), t2=list(key[1]))
        seen[key] = r
        return r

    def rand_set(k, lo, hi, step, gap):
        while True:
            v = np.sort(np.round(rng.uniform(lo, hi, k) / step) * step)
            if np.all(np.diff(v) >= gap - 1e-9) and v[0] >= lo - 1e-9:
                return tuple(float(round(t, 3)) for t in v)

    def local(base, lo, hi, step, gap, scale):
        while True:
            v = np.array(base) + np.round(rng.normal(0, scale, len(base)) / step) * step
            v = np.sort(np.clip(v, lo, hi))
            if np.all(np.diff(v) >= gap - 1e-9):
                return tuple(float(round(t, 3)) for t in v)

    best = ev(base_t1, base_t2)
    log('SPEC times: margin %.4f' % best['margin'])
    cur1, cur2 = tuple(base_t1), base_t2
    for rd in range(rounds):
        for which in (2, 1):
            cands = []
            for _ in range(n_random):
                cands.append((cur1, rand_set(4, 1.0, 30.0, 0.1, 1.0)) if which == 2 else (rand_set(5, 0.25, 8.0, 0.05, 0.25), cur2))
            for c in cands:
                ev(*c)
            top = sorted([r for r in seen.values() if r], key=lambda r: -r['margin'])[:5]
            for r in top:
                for _ in range(n_local // 5):
                    if which == 2:
                        ev(tuple(r['t1']), local(r['t2'], 1.0, 30.0, 0.1, 1.0, 0.6))
                    else:
                        ev(local(r['t1'], 0.25, 8.0, 0.05, 0.25, 0.3), tuple(r['t2']))
            best = max([r for r in seen.values() if r], key=lambda r: r['margin'])
            cur1, cur2 = tuple(best['t1']), tuple(best['t2'])
            log('round %d, stage %d times: best margin %.4f at t1=%s t2=%s (e=%s, x=%s); %d sets evaluated' % (
                rd, which, best['margin'], best['t1'], best['t2'], best['e'], best['x'], len(seen)))
    return sorted([r for r in seen.values() if r], key=lambda r: -r['margin'])


def run_times(outdir, quick=False, base_t2=PREVIOUS_STAGE2_TIMES_G150):
    """Better reading times (written to outdir/times_search.json), starting from Stage 2 times base_t2 at
    g2 = 1.5 (default: the previous times, as in the stored search)."""
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    base_t2 = tuple(base_t2)
    S = MarginSearcher()
    print('grid ready: %d of %d points with step-arm difference below %.2f (%.0f s)' % (
        S.keep.size, S.Ffixed.size, S.cap, time.time() - t0), flush=True)
    spec = S.margin(M.STAGE1_TIMES, base_t2)
    # one extra reading added to the SPEC's times
    extra = []
    for t in np.round(np.arange(3.5, 15.01, 0.5), 3):
        r = S.margin(M.STAGE1_TIMES, base_t2, extra_names=_l_names(SHARED_G2, [float(t)]))
        extra.append(dict(kind='L', t=float(t), margin=r['margin'], e=r['e'], x=r['x']))
    for t in np.round(np.arange(1.0, 30.01, 0.5), 3):
        if float(t) in base_t2:
            continue
        r = S.margin(M.STAGE1_TIMES, base_t2, extra_names=_t_names(SHARED_G2, [float(t)]))
        extra.append(dict(kind='T', t=float(t), margin=r['margin'], e=r['e'], x=r['x']))
    print('extra readings done (%.0f s)' % (time.time() - t0), flush=True)
    found = search_times(S, base_t2=base_t2, rounds=1 if quick else 2, n_random=30 if quick else 60,
                         n_local=20 if quick else 30, log=lambda s: print(s, flush=True))
    doc = dict(framing=FRAMING, signal_rule=SIGNAL_RULE % (MIN_DROP, MIN_T),
               searcher=dict(g2=S.g2, e_range=[S.e_lo, S.e_hi], x_range=[S.x_lo, S.x_hi],
                             grid=list(S.Ffixed.shape), cap=S.cap, fixed_names=S.fixed),
               spec_times=dict(t1=list(M.STAGE1_TIMES), t2=list(base_t2), **spec),
               one_extra_reading=extra, best_sets=found[:40], n_sets_evaluated=len(found),
               seconds=round(time.time() - t0, 1))
    with open(os.path.join(outdir, 'times_search.json'), 'w') as f:
        json.dump(doc, f, indent=1, allow_nan=False)
        f.write('\n')
    return doc


VERIFY = dict(e_max=80.0, x_max=30.0, grid=(3201, 60001), cap=0.2)    # twice the range, twice the resolution


def verify_times(outdir, n_best=6):
    """Re-evaluate the margins of the SPEC's times, the best sets found and the best single extra readings on a
    wider range at a finer grid (VERIFY), written to outdir/times_verify.json.  Guards against a search that
    rewards times at which the coarse grid misses narrow minima.  The search's own theory is one of the starts,
    so a verified margin is never above the search margin."""
    with open(os.path.join(outdir, 'times_search.json')) as f:
        doc = json.load(f)
    t0 = time.time()
    S = MarginSearcher(**VERIFY)
    print('verification grid ready: %d kept (%.0f s)' % (S.keep.size, time.time() - t0), flush=True)
    rows = []
    sets = [('spec', doc['spec_times'])]
    seen = set()
    for r in doc['best_sets']:
        key = (tuple(r['t1']), tuple(r['t2']))
        if key not in seen:
            seen.add(key)
            sets.append(('found', r))
        if len(sets) > n_best:
            break
    # the best set found that keeps the SPEC's Stage 1 times (only the Stage 2 times at g2 = 1.5 change)
    keep1 = [r for r in doc['best_sets'] if tuple(r['t1']) == tuple(M.STAGE1_TIMES)]
    if keep1 and (tuple(keep1[0]['t1']), tuple(keep1[0]['t2'])) not in seen:
        sets.append(('found_spec_stage1_times', keep1[0]))
    for kind, r in sets:
        v = S.margin(r['t1'], r['t2'], n_starts=400, extra_starts=[(r['e'], r['x'])])
        rows.append(dict(kind=kind, t1=r['t1'], t2=r['t2'], search_margin=r['margin'], verified_margin=v['margin'],
                         e=v['e'], x=v['x'], at_least=v['at_least']))
        print('%-5s t1=%s t2=%s: search %.4f, verified %.4f (e=%s, x=%s)' % (
            kind, r['t1'], r['t2'], r['margin'], v['margin'], v['e'], v['x']), flush=True)
    ex = sorted(doc['one_extra_reading'], key=lambda r: -r['margin'])
    extra_rows = []
    for kind in ('L', 'T'):
        for r in [q for q in ex if q['kind'] == kind][:3]:
            nm = _l_names(SHARED_G2, [r['t']]) if kind == 'L' else _t_names(SHARED_G2, [r['t']])
            v = S.margin(M.STAGE1_TIMES, tuple(doc['spec_times']['t2']), n_starts=400, extra_names=nm,
                         extra_starts=[(r['e'], r['x'])])
            extra_rows.append(dict(kind=kind, t=r['t'], search_margin=r['margin'], verified_margin=v['margin'],
                                   e=v['e'], x=v['x']))
            print('extra %s at t=%s: search %.4f, verified %.4f' % (kind, r['t'], r['margin'], v['margin']), flush=True)
    out = dict(framing=FRAMING, verification=dict(e_range=[S.e_lo, S.e_hi], x_range=[S.x_lo, S.x_hi],
                                                  grid=list(S.Ffixed.shape), cap=S.cap),
               sets=rows, one_extra_reading=extra_rows, seconds=round(time.time() - t0, 1))
    with open(os.path.join(outdir, 'times_verify.json'), 'w') as f:
        json.dump(out, f, indent=1, allow_nan=False)
        f.write('\n')
    return out


RANGES = (('near: e <= 3, |x| <= 1.5', dict(e_max=3.0, x_max=1.5, grid=(601, 1501))),
          ('middle: e <= 10, |x| <= 5', dict(e_max=10.0, x_max=5.0, grid=(1001, 5001))),
          ('wide: e <= 40, |x| <= 15', dict(e_max=40.0, x_max=15.0, grid=(1601, 15001))))
CANDIDATES = (
    ('previous Stage 2 times (3.5, 7, 10.5, 14)', M.STAGE1_TIMES, PREVIOUS_STAGE2_TIMES_G150, ()),
    ('adopted Stage 2 times (amendment 5)', M.STAGE1_TIMES, M.STAGE2_TIMES[SHARED_G2], ()),
    ('best set found', (0.6, 2.05, 3.1, 4.4, 6.1), (14.0, 17.2, 19.9, 28.1), ()),
    ('previous Stage 2 times plus one T reading at 6.0', M.STAGE1_TIMES, PREVIOUS_STAGE2_TIMES_G150, (6.0,)),
)


def range_table(outdir, numbers='analysed', fname='times_ranges.json'):
    """Joint margin at g2 = 1.5 (all scored numbers, step arms included) for the candidate reading times on
    nested search ranges, written to outdir/fname (numbers: 'analysed', the default, or 'raw')."""
    base1 = [n for n in stage1_names(SHARED_G2) if '_L_' not in n]
    base2 = [n for n in stage2_names(SHARED_G2) if '_Nstep' in n]
    rows = []
    for label, t1, t2, tx in CANDIDATES:
        names = base1 + base2 + _l_names(SHARED_G2, t1) + _t_names(SHARED_G2, t2) + _t_names(SHARED_G2, tx)
        tg = su3_numbers(names)
        r = dict(label=label, t1=list(t1), t2=list(t2), extra_t2=list(tx), n_numbers=len(names), ranges=[])
        prev = []
        for rl, kw in RANGES:
            t0 = time.time()
            # the theory found on the narrower range is also a start here, so that a wider range never reports a
            # larger margin because a polish stopped at a slightly different point of the same minimum
            bf = best_fit(tg, names, numbers=numbers, extra_starts=prev, **kw)
            prev = [(bf['e'], bf['x'])]
            r['ranges'].append(dict(range=rl, margin=bf['max_difference'], e=bf['e'], x=bf['x'], worst=bf['worst'],
                                    margin_raw=bf['max_difference_raw'], search=bf['search']))
            print('%-62s %-28s margin %.4f at e=%.4f x=%+.4f (%s; raw %.4f; %.0f s)' % (
                label, rl, bf['max_difference'], bf['e'], bf['x'], bf['worst'], bf['max_difference_raw'],
                time.time() - t0), flush=True)
        rows.append(r)
    with open(os.path.join(outdir, fname), 'w') as f:
        json.dump(dict(framing=FRAMING, numbers=numbers, numbers_definition=NUMBERS_NOTE[numbers], candidates=rows),
                  f, indent=1, allow_nan=False)
        f.write('\n')
    return rows


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    out = os.path.join(os.path.dirname(_HERE), 'rehearsal', 'z3')
    if cmd == 'study':
        # nested ranges, each started also from the narrower ranges' theories, so that a wider range never reports
        # a larger margin than a narrower one (a search can miss a minimum that a narrower search finds)
        near = run_study(out, 'study_near.json', **NEAR)
        wide = run_study(out, starts_from=[near], **STUDY_WIDE)
        run_study(out, 'study_double.json', only=DOUBLE_FITS, starts_from=[wide, near], **DOUBLE)
    elif cmd == 'study-wide':
        with open(os.path.join(out, 'study_near.json')) as f:
            near = json.load(f)
        run_study(out, starts_from=[near], **STUDY_WIDE)
    elif cmd == 'study-near':
        run_study(out, 'study_near.json', **NEAR)
    elif cmd == 'study-double':
        with open(os.path.join(out, 'study.json')) as f:
            wide = json.load(f)
        with open(os.path.join(out, 'study_near.json')) as f:
            near = json.load(f)
        run_study(out, 'study_double.json', only=DOUBLE_FITS, starts_from=[wide, near], **DOUBLE)
    elif cmd == 'study-raw':
        wide = run_study(out, 'study_raw.json', numbers='raw', **RAW_STUDY['wide'])
        run_study(out, 'study_near_raw.json', numbers='raw', **RAW_STUDY['near'])
        run_study(out, 'study_double_raw.json', only=DOUBLE_FITS, starts_from=wide, numbers='raw', **RAW_STUDY['double'])
    elif cmd == 'times':
        run_times(out, quick='--quick' in sys.argv)
        verify_times(out)
    elif cmd == 'verify':
        verify_times(out)
    elif cmd == 'ranges':
        range_table(out)
    elif cmd == 'ranges-raw':
        range_table(out, 'raw', 'times_ranges_raw.json')
    else:
        print(__doc__)
