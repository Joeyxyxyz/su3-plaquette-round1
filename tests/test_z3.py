"""test_z3.py -- the Z3 theories of the same form (code/su3z3.py): the twin identities, the closed forms against
su3models' exact routines, the numbers as the analysis would report them (SPEC amendment 11.9: su3analysis's
reference map, its floor, the reviewer's case at e = 0.48813, x = -0.16256), recovery of a known Z3 theory by
best_fit, the analysis hook, and that the stored studies (rehearsal/z3/: as analysed, and the raw-number
*_raw.json files kept on record) reproduce.  Plain asserts; offline; writes nothing.  Run alone with
    <python> -I -B tests/test_z3.py
or through tests/run_all.py."""
import json
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.path.join(ROOT, 'code')
sys.path.insert(0, CODE)
import su3models as M  # noqa: E402
import su3manifest as MF  # noqa: E402
import su3z3 as Z  # noqa: E402
import su3analysis as A  # noqa: E402

PRED = os.path.join(ROOT, 'predictions')
OUT = os.path.join(ROOT, 'rehearsal', 'z3')
# the joint margin at g2 = 1.5 on twice the stated range (e <= 80, |x| <= 30), as analysed, found by the stored study
# (the reviewer's search: 0.06508 at e = 78.648, x = 27.592)
DOUBLE_BOTH_MARGIN = 0.065082


def preds(stage):
    with open(os.path.join(PRED, 'predictions_stage%d.json' % stage)) as f:
        return json.load(f)


# ---------------------------------------------------------------------------------------------
def test_twin_identity():
    """(e, x) = (2 g2/3, 1/(2 g2)) is the package's Stage 1 twin, entry for entry, and its numbers are the
    twin arms' predictions (Z3U, Z3L at g2 = 1.0, from the circuits as built)."""
    for g2 in (1.0, 1.5, 2.0):
        e, x = Z.twin_params(g2)
        assert np.max(np.abs(Z.h1_z3(e, x) - M.h1(g2, twin=True))) < 1e-14, g2
    pr = preds(1)['circuits']
    e, x = Z.twin_params(1.0)
    names = ['s1_g100_L_t%05d:%s' % (round(1000 * t), q) for t in M.STAGE1_TIMES + (7.0,)
             for q in ('second_reading', 'correlation', 'first_reading')] + ['s1_g100_U:A']
    got = Z.z3_numbers(e, x, names)
    fast = Z.z3_numbers_fast([e], [x], names)[0]
    for j, n in enumerate(names):
        cid, q = n.split(':')
        ref = pr[cid.replace('_L_', '_Z3L_').replace('_U', '_Z3U')]['quantities'][q]
        assert abs(got[n] - ref) < 1e-12 and abs(fast[j] - ref) < 1e-12, (n, got[n], ref)
    # the closed form of the design note: Z3L correlation = (1 - w1) + w1 cos(omega t)
    om, w = M.spectral_weights(M.h1(1.0, True), M.A1, M.STAGE1_TWIN_SUPPORT)
    for t in M.STAGE1_TIMES:
        c = Z.z3_numbers(e, x, ['s1_g100_L_t%05d:correlation' % round(1000 * t)])
        assert abs(list(c.values())[0] - ((1 - w[1]) + w[1] * np.cos(om[1] * t))) < 1e-12


def test_stage2_twin():
    """Stage 2 twin, entry for entry, and its numbers are the twin arms' predictions (Z3T, Z3Gz, Z3Gx at
    g2 = 2.0)."""
    for g2 in (1.5, 2.0):
        e, x = Z.twin_params(g2)
        assert np.max(np.abs(Z.h2_z3(e, x) - M.h2(g2, twin=True))) < 1e-14, g2
    pr = preds(2)['circuits']
    e, x = Z.twin_params(2.0)
    names = (['s2_g200_T_t%05d:%s' % (round(1000 * t), q) for t in M.STAGE2_TIMES[2.0]
              for q in ('p2_given_p1', 'p1_given_p1', 'j_given_p1')] +
             ['s2_g200_Gz:P1', 's2_g200_Gz:P2', 's2_g200_Gz:J', 's2_g200_Gx:X'])
    got = Z.z3_numbers(e, x, names)
    fast = Z.z3_numbers_fast([e], [x], names)[0]
    for j, n in enumerate(names):
        cid, q = n.split(':')
        ref = pr[cid.replace('_T_', '_Z3T_').replace('_Gz', '_Z3Gz').replace('_Gx', '_Z3Gx')]['quantities'][q]
        assert abs(got[n] - ref) < 1e-12 and abs(fast[j] - ref) < 1e-12, (n, got[n], ref)
    # the design note's twin swing at g2 = 2: 0.929 0.167 0.628 0.557
    for t, v in zip(M.STAGE2_TIMES[2.0], (0.929, 0.167, 0.628, 0.557)):
        assert abs(got['s2_g200_T_t%05d:p2_given_p1' % round(1000 * t)] - v) <= 0.0005 + 1e-12


def test_su3_targets():
    """The SU(3) targets are the stored predictions of the circuits as built, and the name lists are the
    manifest's scored lists."""
    assert Z.stage1_names(1.0) + Z.stage1_names(1.5) == MF.scored_names(1)
    assert Z.stage1_names(1.0, variant='recorded') + Z.stage1_names(1.5, variant='recorded') == MF.scored_names(1, 'recorded')
    assert Z.stage2_names(2.0) + Z.stage2_names(1.5) == MF.scored_names(2)
    for stage in (1, 2):
        d = preds(stage)
        names = list(d['scored_names'])
        if stage == 1:
            names += d['scored_names_recorded']
        su = Z.su3_numbers(names)
        for n in names:
            cid, q = n.split(':')
            assert abs(su[n] - d['circuits'][cid]['quantities'][q]) < 1e-10, n
    rep = Z.stage1_reported_names(1.5) + Z.stage2_reported_names(1.5)
    su = Z.su3_numbers(rep)
    for n in rep:
        cid, q = n.split(':')
        assert abs(su[n] - preds(int(n[1]))['circuits'][cid]['quantities'][q]) < 1e-10, n


def test_fast_matches_exact():
    """Closed forms against su3models' exact routines on random (e, x) of both signs, every arm."""
    names = (Z.stage1_names(1.5) + Z.stage1_reported_names(1.5) +
             ['s1_g150_F_t01000:A', 's1_g150_I_t02000:A', 's1_g150_L_t07000:first_reading',
              's1_g150_Ustep_n08:A', 's1_g150_Lstep_n12:correlation', 's1_g150_Lsteprec_n02:second_reading',
              's1_g150_Lrec_t00500:correlation'] +
             Z.stage2_names(1.5) + Z.stage2_reported_names(1.5) +
             ['s2_g150_T_t07300:p1_given_p1', 's2_g150_T_t21300:j_given_p1', 's2_g150_Nstepz_n08:J',
              's2_g150_Nstepz_n04:unused', 's2_g150_F:X', 's2_g150_I:X'] +
             ['s1_g150_refU_n04:A', 's1_g150_refL_n02:second_reading', 's1_g150_refL_n12:correlation',
              's1_g150_refLrec_n04:second_reading', 's2_g150_refNz_n04:P1', 's2_g150_refNz_n08:P2',
              's2_g150_refNx_n04:X', 's1_g150_Lstep_n12:first_reading'])
    rng = np.random.default_rng(11)
    E = np.r_[rng.uniform(0.01, 40, 60), 1.0, 28.88, 0.3, 0.48813, 0.25]
    X = np.r_[rng.uniform(-15, 15, 60), 1 / 3, 10.3, -0.9, -0.16256, 1.0]
    F = Z.z3_numbers_fast(E, X, names)
    FA = Z.z3_numbers_analysed_fast(E, X, names)
    worst = worst_a = 0.0
    for i in range(E.size):
        ex = Z.z3_numbers(E[i], X[i], names)
        worst = max(worst, float(np.max(np.abs(F[i] - np.array([ex[n] for n in names])))))
        ea = Z.z3_numbers_analysed(E[i], X[i], names)
        for j, n in enumerate(names):
            if ea[n] is None:
                assert np.isnan(FA[i, j]), (n, FA[i, j])
            else:
                worst_a = max(worst_a, abs(FA[i, j] - ea[n]) / max(1.0, abs(ea[n])))
    assert worst < 1e-9, worst
    assert worst_a < 1e-9, worst_a
    # M:X is 0 for every theory of the form
    assert abs(Z.z3_numbers(1.3, -0.7, ['s2_g150_M:X'])['s2_g150_M:X']) < 1e-14


def su3_gx(g2):
    return preds(2)['circuits']['s2_g%03d_Gx' % round(100 * g2)]['quantities']['X']


def test_reference_map_is_the_analysis():
    """reference_of() is su3analysis.REFERENCE_MAP for every scored and reported step number (both Stage 1 forms);
    the SU(3) reference values are the stored predictions of the reference circuits (which su3analysis uses as
    'reference predicted'); and z3_numbers_analysed is raw x (stored SU(3) reference / the theory's own raw
    reference), computed here from those stored predictions."""
    assert Z.REFERENCE_MAP is A.REFERENCE_MAP and Z.STEP_REFERENCE_FLOOR == A.STEP_REFERENCE_FLOOR == 0.02
    names = MF.scored_names(1) + MF.scored_names(1, 'recorded') + MF.scored_names(2)
    names += ['s1_g150_Lstep_n08:correlation', 's1_g100_Ustep_n12:A', 's2_g150_Nstepz_n08:P1',
              's2_g150_Nstepz_n04:J', 's1_g150_Lstep_n04:first_reading']
    n_corr = 0
    for n in names:
        cid, q = n.split(':')
        stage = int(cid[1])
        e = preds(stage)['circuits'][cid]
        rule = A.REFERENCE_MAP.get(stage, {}).get(e['arm'])
        want = None
        if rule is not None and q in rule[1]:
            want = '%s:%s' % (MF.make_id(stage, rule[0], e['g2'], e['param']), q)
        assert Z.reference_of(n) == want, (n, Z.reference_of(n), want)
        if want is None:
            continue
        n_corr += 1
        rcid = want.split(':')[0]
        stored = preds(stage)['circuits'][rcid]['quantities'][q]
        assert abs(Z.su3_reference_values([want])[want] - stored) < 1e-10, (want, stored)
        for (e0, x0) in ((0.48813, -0.16256), (1.3, 0.41), (7.7, -2.9)):
            raw = Z.z3_numbers(e0, x0, [n, want])
            got = Z.z3_numbers_analysed(e0, x0, [n])[n]
            if abs(raw[want]) < 0.02:
                assert got is None
            else:
                assert abs(got - raw[n] * stored / raw[want]) < 1e-10 * max(1.0, abs(got)), (n, e0, x0)
    # per coupling: looked form Ustep 2 + Lstep 4, recorded form Ustep 2 + Lsteprec 4, Stage 2 Nstepz 2 + Nstepx 1;
    # two couplings each: 12 + 12 + 6; plus three of the five extra names (not Nstepz J, not first_reading)
    assert n_corr == 12 + 12 + 6 + 3, n_corr
    # numbers without a reference are raw
    other = [n for n in names if Z.reference_of(n) is None]
    a, r = Z.z3_numbers_analysed(0.7, 0.2, other), Z.z3_numbers(0.7, 0.2, other)
    assert all(a[n] == r[n] for n in other)


def test_as_analysed_reviewer_case_and_floor():
    """The reviewer's case (review_z3-attack finding 1): at e = 0.48813, x = -0.16256 the Z3 Stage 2 ground state is
    antisymmetric, raw Nstepx X = -1.000, as analysed +0.984; the theory is 0.0769 from the SU(3) scored numbers at
    g2 = 1.5 as analysed (1.98 raw), its worst number the Lstep n = 4 correlation.  A theory whose reference is below
    the floor has no value there, and best_fit's objective treats it as not matching."""
    names = Z.stage1_names(1.5) + [n for n in Z.stage2_names(1.5) if ':X' not in n or 'Nstepx' in n]
    su = Z.su3_numbers(names)
    e0, x0 = 0.48813, -0.16256
    a, r = Z.z3_numbers_analysed(e0, x0, names), Z.z3_numbers(e0, x0, names)
    nx = 's2_g150_Nstepx_n04:X'
    assert abs(r[nx] + 1.0) < 1e-3 and abs(a[nx] - 0.9842) < 5e-4 and abs(su[nx] - 0.9818) < 5e-4, (r[nx], a[nx], su[nx])
    assert Z.z3_numbers(e0, x0, ['s2_g150_Gx:X'])['s2_g150_Gx:X'] < -0.999 and su3_gx(1.5) > 0.98
    m = Z.max_difference(a, su, names)
    assert abs(m - 0.07688) < 5e-5, m
    # at the optimum several numbers tie; the Lstep n = 4 correlation is one of them (to the rounding of e and x)
    assert abs(abs(a['s1_g150_Lstep_n04:correlation'] - su['s1_g150_Lstep_n04:correlation']) - m) < 1e-4
    assert Z.max_difference(r, su, names) > 1.98
    # the Lstep correlation's reference (refL correlation) is 1 for every theory: not changed by the analysis
    assert a['s1_g150_Lstep_n04:correlation'] == r['s1_g150_Lstep_n04:correlation'] or \
        abs(a['s1_g150_Lstep_n04:correlation'] - r['s1_g150_Lstep_n04:correlation']) < 1e-12
    # floor: 4e = x makes the Stage 1 ground state an equal mixture, <A> = 0, so refU A = refL second reading = 0
    e1, x1 = 0.25, 1.0
    a1 = Z.z3_numbers_analysed(e1, x1, names)
    assert abs(Z.z3_numbers(e1, x1, ['s1_g150_refU_n04:A'])['s1_g150_refU_n04:A']) < 1e-12
    assert a1['s1_g150_Ustep_n04:A'] is None and a1['s1_g150_Lstep_n02:second_reading'] is None
    assert a1['s1_g150_Lstep_n02:correlation'] is not None          # its reference is 1
    assert Z.max_difference(a1, su, names) == Z.NO_VALUE_DISTANCE
    tv = np.array([su[n] for n in names])
    assert Z._objective([e1], [x1], names, tv)[0] == Z.NO_VALUE_DISTANCE
    assert Z._objective([e1], [x1], names, tv, numbers='raw')[0] < 10
    tab = Z._table(e1, x1, names, su)
    row = [t for t in tab if t['name'] == 's1_g150_Ustep_n04:A'][0]
    assert row['z3'] is None and row['difference'] is None and row['z3_raw'] is not None
    assert row['reference']['name'] == 's1_g150_refU_n04:A'


def test_recovers_known_theory():
    """best_fit recovers a known Z3 theory from its own numbers (joint Stage 1 + Stage 2 at g2 = 1.5, and
    Stage 2 alone with a negative plaquette coupling)."""
    names = Z.stage1_names(1.5) + [n for n in Z.stage2_names(1.5) if ':X' not in n or 'Nstepx' in n]
    for numbers in ('analysed', 'raw'):
        for (e0, x0), nm in (((1.3, 0.41), names), ((0.9, -0.12), [n for n in names if n.startswith('s2_')])):
            tg = Z.numbers_of(e0, x0, nm, numbers)
            r = Z.best_fit(tg, nm, e_max=4.0, x_max=1.5, grid=(201, 601), n_starts=80, n_polish=4, numbers=numbers)
            assert r['numbers'] == numbers and r['search']['numbers'] == numbers
            assert r['max_difference'] < 1e-7, (numbers, e0, x0, r['max_difference'], r['e'], r['x'])
            assert abs(r['e'] - e0) < 1e-5 and abs(r['x'] - x0) < 1e-5, (r['e'], r['x'])
            assert all(abs(row['difference']) < 1e-7 for row in r['table'])
    # a theory with x < 0 seen as analysed is NOT matched by its raw numbers (its Nstepx X flips sign)
    tg = Z.z3_numbers_analysed(0.9, -0.12, names)
    raw = Z.z3_numbers(0.9, -0.12, names)
    assert max(abs(raw[n] - tg[n]) for n in names) > 1.9


def test_hook():
    """z3_comparison: JSON-serialisable; None values and M:X left out; SU(3) difference exact; the best Z3
    theory found is no worse than the twin."""
    sc = MF.scored_names(1) + MF.scored_names(2)
    su = Z.su3_numbers(sc)
    rng = np.random.default_rng(3)
    meas = {n: su[n] + rng.uniform(-0.02, 0.02) for n in sc}
    meas[sc[0]] = None
    small = dict(e_max=4.0, x_max=1.5, grid=(161, 481), n_starts=60, n_polish=3)
    out = Z.z3_comparison(meas, 'both', small)
    assert json.loads(json.dumps(out, allow_nan=False)) == out
    f = out['fits']['both_g150']
    assert all(n.split('_')[1] == 'g150' for n in f['names']) and not any('_M:' in n for n in f['names'])
    assert f['n'] == 16 + 7
    want = max(abs(meas[n] - su[n]) for n in f['names'])
    assert abs(f['su3']['max_difference_from_measured'] - want) < 1e-12
    assert f['best_z3']['max_difference_from_measured'] <= f['twin_same_couplings']['max_difference_from_measured'] + 1e-12
    # SPEC amendment 11.9: numbers as analysed, raw ones beside them, the unlooked X of Gx for the best theory
    assert f['numbers'] == 'analysed' and 'as analysed' in out['numbers']
    for row in f['table']:
        assert set(row) >= {'measured', 'su3', 'best_z3', 'best_z3_raw', 'twin', 'twin_raw'}
    zb = Z.z3_numbers_analysed(f['best_z3']['e'], f['best_z3']['x'], f['names'])
    assert all(abs(r['best_z3'] - zb[r['name']]) < 1e-12 for r in f['table'])
    assert abs(f['best_z3']['max_difference_from_measured'] - Z.max_difference(zb, meas, f['names'])) < 1e-12
    zr = Z.z3_numbers(f['best_z3']['e'], f['best_z3']['x'], f['names'])
    assert abs(f['best_z3']['max_difference_raw_from_measured'] - Z.max_difference(zr, meas, f['names'])) < 1e-12
    (u,) = f['unlooked_x']
    assert u['name'] == 's2_g150_Gx:X' and abs(u['su3'] - su3_gx(1.5)) < 1e-10
    assert abs(u['best_z3_raw'] - Z.z3_numbers(f['best_z3']['e'], f['best_z3']['x'], [u['name']])[u['name']]) < 1e-14
    out1 = Z.z3_comparison(meas, 1, small)
    assert set(out1['fits']) == {'stage1_g100', 'stage1_g150'}
    assert out1['fits']['stage1_g100']['n'] == 15          # the first name was None
    assert all(f1['unlooked_x'] == [] for f1 in out1['fits'].values())
    out2 = Z.z3_comparison(meas, 2, small)
    assert set(out2['fits']) == {'stage2_g200', 'stage2_g150'}
    assert [u['name'] for u in out2['fits']['stage2_g200']['unlooked_x']] == ['s2_g200_Gx:X']
    assert Z.measured_from_result({'scored': [{'name': 'a', 'average': 0.5}]}) == {'a': 0.5}


def _load(fn):
    p = os.path.join(OUT, fn)
    assert os.path.exists(p), 'run: code/su3z3.py study (or study-raw for the *_raw.json files)'
    with open(p) as f:
        return json.load(f)


def _check_study_docs(docs, numbers):
    """Every margin of every stored fit is the largest |Z3 - SU(3)| of its stored theory, recomputed with numbers of
    the kind `numbers`; no local improvement exists near it inside its range (pattern search with the same
    objective)."""
    for fn, doc in docs.items():
        assert doc.get('numbers', 'raw') == numbers, (fn, doc.get('numbers'))
        for r in doc['fits']:
            su = Z.su3_numbers(r['names'])
            z = Z.numbers_of(r['e'], r['x'], r['names'], numbers)
            m = Z.max_difference(z, su, r['names'])
            assert abs(m - r['margin']) < 1e-10, (fn, r['label'], m, r['margin'])
            if 'margin_raw' in r:
                mr = Z.max_difference(Z.z3_numbers(r['e'], r['x'], r['names']), su, r['names'])
                assert abs(mr - r['margin_raw']) < 1e-10, (fn, r['label'], mr, r['margin_raw'])
            tv = np.array([su[n] for n in r['names']])
            (e_lo, e_hi), (x_lo, x_hi) = r['search']['e_range'], r['search']['x_range']
            E1, X1, f1 = Z._pattern_search([r['e']], [r['x']], 1e-3, 1e-3, r['names'], tv, e_lo, e_hi, x_lo, x_hi,
                                           numbers=numbers)
            assert f1[0] > r['margin'] - 1e-6, (fn, r['label'], f1[0], r['margin'])


def test_study_reproduces():
    """The stored study with the Z3 numbers as analysed (SPEC amendment 11.9; study.json on the stated range,
    study_near.json, study_double.json): every margin recomputes from its stored theory, as analysed and raw; no
    local improvement exists near it; a near-range margin is never below the wide-range one, a double-range one
    never above it; the joint margin at g2 = 1.5 is found again by a fresh search with best_fit's defaults (less
    dense than the stored study's grid); and the figures quoted in the report."""
    docs = {fn: _load(fn) for fn in ('study.json', 'study_near.json')}
    _check_study_docs(docs, 'analysed')
    wide = {r['label']: r for r in docs['study.json']['fits']}
    near = {r['label']: r for r in docs['study_near.json']['fits']}
    assert set(wide) == set(near)
    for lab in wide:
        # to the precision of the Nelder-Mead polish at a kink of the max-objective (about 1e-7 as analysed)
        assert near[lab]['margin'] >= wide[lab]['margin'] - 1e-6, lab
    # at least as dense as the raw-number study (1601 x 6001 on the stated range)
    assert docs['study.json']['search_range']['grid'] == list(Z.STUDY_WIDE['grid']) == [3201, 12001]
    assert docs['study.json']['search_range']['e_range'][1] == 40.0 and docs['study.json']['search_range']['x_range'] == [-15.0, 15.0]
    r = wide['g150_both_scored']
    tg = Z.su3_numbers(r['names'])
    again = Z.best_fit(tg, r['names'])
    assert abs(again['max_difference'] - r['margin']) < 1e-6, (again['max_difference'], r['margin'])
    # the structure of the result: each stage alone is matched closely, both together less so
    assert wide['g150_stage1_scored']['margin'] < 0.01 and wide['g150_stage2_scored']['margin'] < 0.01
    assert wide['g150_both_scored']['margin'] > wide['g150_stage1_scored']['margin']
    # SPEC amendment 11.9 at the adopted Stage 2 times (6.7, 10.3, 11.8, 18.1): the closest theory found on the stated
    # range, as analysed, is 0.0769 away (the reviewer's 0.07688 at e = 0.48813, x = -0.16256: x < 0, so its raw
    # numbers are 1.98 away); the twin at the same couplings still differs by 0.45
    doc = docs['study.json']
    assert doc['reading_times']['stage2']['1.5'] == [6.7, 10.3, 11.8, 18.1] == list(M.STAGE2_TIMES[1.5])
    assert sorted(n.split(':')[0] for n in r['names'] if '_T_' in n) == [
        's2_g150_T_t%05d' % round(1000 * t) for t in (6.7, 10.3, 11.8, 18.1)]
    assert abs(r['margin'] - 0.07688) < 5e-5 and abs(r['e'] - 0.48813) < 1e-3 and abs(r['x'] + 0.16256) < 1e-3, r
    assert r['worst'] == 's1_g150_Lstep_n04:correlation' and r['margin_raw'] > 1.9
    assert r['twin_distance'] > 0.45, r['twin_distance']
    # twice the stated range (study_double.json, the core fits): every margin recomputes from its theory, is never
    # above the stated range's (that theory is one of its starts), and the joint one falls (large e, x)
    dbl_doc = _load('study_double.json')
    _check_study_docs({'study_double.json': dbl_doc}, 'analysed')
    dbl = {x['label']: x for x in dbl_doc['fits']}
    assert set(dbl) == set(Z.DOUBLE_FITS)
    for lab, x in dbl.items():
        assert x['margin'] <= wide[lab]['margin'] + 1e-12, lab
        assert x['search']['e_range'][1] == 80.0 and x['search']['x_range'] == [-30.0, 30.0]
    assert dbl_doc['search_range']['grid'] == list(Z.DOUBLE['grid']) == [6401, 24001]
    assert dbl['g150_both_scored']['margin'] < wide['g150_both_scored']['margin'] - 0.005
    assert abs(dbl['g150_both_scored']['margin'] - DOUBLE_BOTH_MARGIN) < 5e-5, dbl['g150_both_scored']['margin']


def test_raw_study_on_record():
    """The raw-number study made before SPEC amendment 11.9 is kept (study_raw.json, study_near_raw.json,
    study_double_raw.json): it reproduces with raw numbers (0.0979 on the stated range at e = 0.3147, x = 0.1160;
    0.0731 on twice the range), and every as-analysed margin is the smaller or equal where both searched the same
    range and the raw theory is also valid as analysed."""
    docs = {fn: _load(fn) for fn in ('study_raw.json', 'study_near_raw.json', 'study_double_raw.json')}
    _check_study_docs(docs, 'raw')
    raw = {r['label']: r for r in docs['study_raw.json']['fits']}
    rd = {r['label']: r for r in docs['study_double_raw.json']['fits']}
    assert round(raw['g150_both_scored']['margin'], 4) == 0.0979 and round(rd['g150_both_scored']['margin'], 4) == 0.0731
    wide = {r['label']: r for r in _load('study.json')['fits']}
    for lab, r in raw.items():
        su = Z.su3_numbers(r['names'])
        m_as = Z.max_difference(Z.z3_numbers_analysed(r['e'], r['x'], r['names']), su, r['names'])
        assert wide[lab]['margin'] <= m_as + 1e-6, (lab, wide[lab]['margin'], m_as)     # polish precision


def test_times_search_reproduces():
    """The stored reading-time search: the margins of the SPEC's times and of the best sets are the largest
    |Z3 - SU(3)| of their stored theories."""
    p = os.path.join(OUT, 'times_search.json')
    assert os.path.exists(p), 'run: code/su3z3.py times'
    with open(p) as f:
        doc = json.load(f)
    fixed = doc['searcher']['fixed_names']
    sets = [doc['spec_times']] + doc['best_sets'][:5]
    for r in sets:
        if r.get('at_least'):
            continue
        names = fixed + Z._l_names(1.5, r['t1']) + Z._t_names(1.5, r['t2'])
        su = Z.su3_numbers(names)
        z = Z.z3_numbers(r['e'], r['x'], names)
        m = max(abs(z[n] - su[n]) for n in names)
        assert abs(m - r['margin']) < 1e-9, (r['t1'], r['t2'], m, r['margin'])
        assert Z.signal_ok(r['t1'], r['t2'])
    assert abs(doc['spec_times']['margin'] - 0.0345) < 0.0005      # the search started from the previous Stage 2 times
    p = os.path.join(OUT, 'times_verify.json')
    assert os.path.exists(p), 'run: code/su3z3.py verify'
    with open(p) as f:
        ver = json.load(f)
    for r in ver['sets']:
        if r['at_least']:
            continue
        names = fixed + Z._l_names(1.5, r['t1']) + Z._t_names(1.5, r['t2'])
        su = Z.su3_numbers(names)
        z = Z.z3_numbers(r['e'], r['x'], names)
        assert abs(max(abs(z[n] - su[n]) for n in names) - r['verified_margin']) < 1e-9, (r['t1'], r['t2'])
        assert r['verified_margin'] <= r['search_margin'] + 1e-9      # wider range, finer grid: never larger


def test_ranges_reproduce():
    """The stored nested-range tables, as analysed (times_ranges.json) and raw (times_ranges_raw.json, kept from
    before SPEC amendment 11.9): every margin is the largest |Z3 - SU(3)| of its stored theory with numbers of that
    kind, and a wider range never gives a larger margin."""
    base = [n for n in Z.stage1_names(1.5) if '_L_' not in n] + [n for n in Z.stage2_names(1.5) if '_Nstep' in n]
    for fn, numbers in (('times_ranges.json', 'analysed'), ('times_ranges_raw.json', 'raw')):
        doc = _load(fn)
        assert doc.get('numbers', 'raw') == numbers, fn
        for c in doc['candidates']:
            names = base + Z._l_names(1.5, c['t1']) + Z._t_names(1.5, c['t2']) + Z._t_names(1.5, c['extra_t2'])
            su = Z.su3_numbers(names)
            prev = None
            for r in c['ranges']:
                z = Z.numbers_of(r['e'], r['x'], names, numbers)
                assert abs(Z.max_difference(z, su, names) - r['margin']) < 1e-9, (fn, c['label'], r['range'])
                if prev is not None:
                    assert r['margin'] <= prev + 1e-9, (fn, c['label'], r['range'])
                prev = r['margin']


def test_no_qiskit_and_words():
    """su3z3 imports no qiskit; its source and stored outputs use none of the excluded words."""
    code = ("import sys\n"
            "class B:\n"
            "    def find_spec(self, name, path=None, target=None):\n"
            "        if name == 'qiskit' or name.startswith('qiskit'):\n"
            "            raise ImportError('blocked ' + name)\n"
            "sys.meta_path.insert(0, B())\n"
            "sys.path.insert(0, sys.argv[1])\n"
            "import su3z3\n"
            "print(su3z3.z3_numbers(1.0, 0.3, ['s1_g150_U:A']))\n")
    r = subprocess.run([sys.executable, '-I', '-B', '-c', code, CODE], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-1000:]
    words = ['mass' + ' gap', 'confine' + 'ment', 'flux' + ' tube', 'ge' + 'v', 'lean' + ' library']
    files = [os.path.join(CODE, 'su3z3.py')] + ([os.path.join(OUT, f) for f in os.listdir(OUT)] if os.path.isdir(OUT) else [])
    for fp in files:
        txt = open(fp).read().lower()
        for w in words:
            assert w not in txt, (fp, w)


TESTS = [test_twin_identity, test_stage2_twin, test_su3_targets, test_fast_matches_exact, test_reference_map_is_the_analysis,
         test_as_analysed_reviewer_case_and_floor, test_recovers_known_theory, test_hook, test_study_reproduces,
         test_raw_study_on_record, test_times_search_reproduces, test_ranges_reproduce, test_no_qiskit_and_words]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_z3: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
