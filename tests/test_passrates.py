"""test_passrates.py -- the pass-rate study's vectorised analysis (code/su3passrates.py), offline, sockets blocked,
nothing written.  Checks: the vectorised path equals su3analysis.analyze_stage to 1e-12 on random trials (Stages 0,
1 in both forms, 2; also hand-made trials in which a readout matrix is refused and a step reference falls below
the floor); a device with no noise passes any positive tolerance at large shots; the pass probability is monotone
in the tolerance; the cost formula; the tolerances and shots of su3manifest.PARAMS are the stored study's
recommendation; the stored study's second estimates (SPEC amendment 11.12) and its Z3 device models (the theories
closest as analysed, SPEC amendment 11.9).  Uses only stored files (predictions/ and the rehearsal's exact distributions
of FakeMarrakesh and FakeKingston).  Plain asserts; run alone with
    <python> -I -B tests/test_passrates.py
or through tests/run_all.py.  The study itself is   <python> -I -B code/su3passrates.py compute|check|study"""
import os
import socket
import sys
import time


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import numpy as np  # noqa: E402
import su3passrates as P  # noqa: E402
import su3analysis as A  # noqa: E402
import su3manifest as MF  # noqa: E402

STUDY = os.path.join(ROOT, 'rehearsal', 'passrates', 'study.json')
TABLES = os.path.join(ROOT, 'rehearsal', 'passrates', 'tables.txt')
_ST = {}


def stored_study():
    if 'st' not in _ST:
        import json
        with open(STUDY) as f:
            _ST['st'] = json.load(f)
    return _ST['st']


def _ideal_dists(stage):
    """The noise-free device: the stored predictions' exact distributions, the same on both layouts."""
    C = P.predictions(stage)['circuits']
    d = {cid: dict(e['distribution']) for cid, e in C.items()}
    return {'A': d, 'B': d}


def test_vectorised_equals_analyze_stage():
    worst = 0.0
    for (snap, st, spl, form, n) in (('FakeMarrakesh', 0, 500, 'look', 6), ('FakeMarrakesh', 1, 500, 'look', 6),
                                     ('FakeKingston', 1, 2000, 'recorded', 4), ('FakeMarrakesh', 2, 500, 'look', 6),
                                     ('FakeKingston', 2, 4000, 'look', 4)):
        d = P.load_dists('faithful', snap, st)['dists']
        rng = np.random.default_rng(P._seed('test', snap, st, spl, form))
        r = P.check_trials(st, d, spl, n, rng, form=form)
        assert not r['mismatches'], r['mismatches'][:5]
        worst = max(worst, r['max_abs_difference'])
    deg = P._check_degenerate()
    assert not deg['mismatches'], deg['mismatches']
    assert deg['missing_per_trial'][0] > 0 and deg['missing_per_trial'][1] > 0
    assert worst <= 1e-12, worst
    print('  vectorised path equals analyze_stage: max |difference| %.1e; degenerate trials give no value where '
          'su3analysis gives none (%s numbers missing)' % (worst, deg['missing_per_trial']))


def test_noise_free_device_passes_any_positive_tolerance():
    for st, form in ((1, 'look'), (1, 'recorded'), (2, 'look')):
        eng = P.Engine(st, None, form)
        d = _ideal_dists(st)
        ex = eng.evaluate(P.exact_freqs(d, eng.regs, eng.circuits))
        assert ex['D'][0] < 1e-12, (st, form, ex['D'][0])
        q = []
        for spl in (10 ** 6, 10 ** 8, 10 ** 10):
            rng = np.random.default_rng(spl + st)
            res = eng.evaluate(eng.draw(d, spl, 200, rng))
            assert np.all(np.isfinite(res['D']))
            q.append(float(np.quantile(res['D'], 0.95)))
        assert q[0] > q[1] > q[2], q                 # D shrinks as the shots grow
        assert q[2] < 1e-3, q                        # at 10^10 shots per layout every trial passes tau = 0.001
        assert q[2] * 10 < 0.03
    eng0 = P.Stage0Engine()
    d0 = _ideal_dists(0)
    rng = np.random.default_rng(3)
    r0 = eng0.evaluate(P.draw_counts(d0, eng0.regs, eng0.circuits, 1000, 50, rng))
    assert r0['pass'].all() and r0['known_ok'].all()
    assert not any(c['recorded'].any() or c['stage2_dropped'].any() for c in r0['consequences'].values())
    print('  noise-free device: D = 0 at infinite shots, 95%% quantile of D %.1e at 10^10 shots per layout; Stage 0 '
          'passes and no consequence fires' % q[2])


def test_pass_probability_monotone_in_tolerance():
    rng = np.random.default_rng(11)
    eng = P.Engine(2, None, 'look')
    d = P.load_dists('faithful', 'FakeMarrakesh', 2)['dists']
    res = eng.evaluate(eng.draw(d, 500, 2000, rng))
    s = P.summarise_rule(res, eng.scored, 2000)
    pr = [s['pass_probability']['%.3f' % t] for t in P.TAUS]
    assert all(b >= a for a, b in zip(pr, pr[1:])), pr
    fine = np.linspace(0.0, 0.2, 401)
    pf = [(res['D'] <= t + A.RULE_SLACK).mean() for t in fine]
    assert all(b >= a for a, b in zip(pf, pf[1:]))
    assert pf[0] == 0.0 and pf[-1] == 1.0
    q, lo, hi = P.q95_rank(res['D'])
    assert lo <= q <= hi and (res['D'] <= q).mean() >= 0.95 and (res['D'] < q).mean() < 0.95
    print('  pass probability monotone in the tolerance (Stage 2, FakeMarrakesh, 1,000 shots: %.3f at 0.03 .. %.3f '
          'at 0.10; tau95 %.4f)' % (pr[0], pr[-1], q))


def test_cost_formula():
    c = P.cost_seconds(2000, 4000, 4000)
    assert c['circuits'] == {'stage0': 16, 'stage1': 101, 'stage2': 44}, c['circuits']
    assert abs(c['seconds'] - (6 + 0.35e-3 * (16 * 2000 + 101 * 4000 + 44 * 4000))) < 1e-9
    assert abs(c['seconds_x1.5'] - 1.5 * c['seconds']) < 1e-9
    assert P.cost_seconds(2000, 4000, 4000, 'recorded')['circuits']['stage1'] == 103
    print('  cost: 4,000 shots per circuit (Stage 0 2,000): %.1f s, with the factor 1.5 %.1f s' % (
        c['seconds'], c['seconds_x1.5']))


def test_params_match_study_recommendation():
    """review_clean-regeneration finding 3: the tolerances and shots in su3manifest.PARAMS are the stored study's
    recommendation (a changed tau or shot count with regenerated predictions would otherwise pass verify.sh)."""
    rec = stored_study()['recommendation']
    tol, shots = MF.PARAMS['tolerances'], MF.PARAMS['shots']
    assert tol['tau1'] == rec['tau1'], (tol['tau1'], rec['tau1'])
    assert tol['tau2'] == rec['tau2'], (tol['tau2'], rec['tau2'])
    assert rec['tau1_recorded_form'] == rec['tau1']            # tau1 applies to both Stage 1 forms
    assert shots['per_logical_circuit'] == {'stage0': rec['shots_stage0'], 'stage1': rec['shots_per_logical_circuit'],
                                            'stage2': rec['shots_per_logical_circuit']}, shots['per_logical_circuit']
    assert shots['per_layout'] == {k: v // 2 for k, v in shots['per_logical_circuit'].items()}
    print('  PARAMS: tau1 %.3f, tau2 %.3f, shots %s = the stored recommendation' % (
        tol['tau1'], tol['tau2'], shots['per_logical_circuit']))


def test_second_estimates_stored():
    """SPEC amendment 11.12: every faithful case at 4,000 shots (Stage 1 looked and recorded, Stage 2; the three
    snapshots and FakeFez) carries a 40,000-trial second estimate with another seed and its binomial standard
    error, and the recommendation says plainly which cases meet 95% and which do not."""
    st = stored_study()
    assert st['second_estimate']['trials'] == P.CONFIRM_TRIALS == 40000
    rec = st['recommendation']
    chk = rec['faithful_95_check']
    seen = set()
    for rule in P.RULES:
        for snap in P.SNAPSHOTS + P.EXTRA_SNAPSHOTS:
            c = st['cases']['faithful'][snap][rule]['4000']
            c2 = c['second_estimate']
            assert c2['trials'] == 40000 and c['trials'] == 10000 and P.CONFIRM_SEED_TAG in c2['seed']
            for k, p in c2['pass_probability'].items():
                assert abs(c2['standard_error'][k] - (p * (1 - p) / 40000) ** 0.5) < 1e-15
                p1 = c['pass_probability'][k]
                assert abs(c2['standard_error_of_first_estimate'][k] - (p1 * (1 - p1) / 10000) ** 0.5) < 1e-15
                # two independent estimates of the same probability agree within 5 combined standard errors
                assert abs(p - p1) <= 5 * ((p * (1 - p) / 40000) + (p1 * (1 - p1) / 10000)) ** 0.5 + 1e-12, (rule, snap, k)
            seen.add((rule, snap))
    rows = {(r['rule'], r['snapshot']): r for r in chk['rows']}
    assert set(rows) == seen
    for (rule, snap), r in rows.items():
        tau = rec['tau2'] if rule == 's2' else rec['tau1']
        c = st['cases']['faithful'][snap][rule]['4000']
        assert r['tau'] == tau and r['pass_40000'] == c['second_estimate']['pass_probability']['%.3f' % tau]
        assert r['meets_95'] == (r['pass_40000'] >= 0.95)
    assert len(chk['meets_95']) + len(chk['below_95']) == len(rows)
    assert 'meets 95%' in chk['statement'] and 'NOT meet 95%' in chk['statement']
    txt = open(TABLES).read()
    assert chk['statement'] in txt and 'second estimate (SPEC amendment 11.12)' in txt and '%%' not in txt
    print('  second estimates: %d faithful cases at 4,000 shots, 40,000 trials each; below 95%%: %s' % (
        len(rows), [b.split(':')[0] for b in chk['below_95']]))


def test_confirm_case_seed_and_error():
    """confirm_case draws with its own fixed seeds (not the first estimate's), reproducibly, chunk by chunk, and
    reports the binomial standard error; run_case's default seed is the documented one."""
    a = P.confirm_case('faithful', 'FakeMarrakesh', 2, shots=1000, trials=300, chunk=100)
    b = P.confirm_case('faithful', 'FakeMarrakesh', 2, shots=1000, trials=300, chunk=100)
    assert a == b and a['s2']['trials'] == 300
    for k, p in a['s2']['pass_probability'].items():
        assert abs(a['s2']['standard_error'][k] - (p * (1 - p) / 300) ** 0.5) < 1e-15
    r1 = P.run_case('faithful', 'FakeMarrakesh', 2, 1000, 300, keep=True)
    r2 = P.run_case('faithful', 'FakeMarrakesh', 2, 1000, 300, keep=True,
                    seed_parts=(P.BASE_SEED, 'faithful', 'FakeMarrakesh', 2, 1000, 300))
    assert np.array_equal(r1['s2']['_D'], r2['s2']['_D'])
    c0 = P.run_case('faithful', 'FakeMarrakesh', 2, 1000, 100, keep=True,
                    seed_parts=(P.BASE_SEED, P.CONFIRM_SEED_TAG, 'faithful', 'FakeMarrakesh', 2, 1000, 300, 0))
    assert not np.array_equal(c0['s2']['_D'], r1['s2']['_D'][:100])


def test_z3_device_models_as_analysed():
    """SPEC amendment 11.9: the Z3 device models run the theories closest AS ANALYSED (the current rehearsal/z3
    study files, made with numbers 'analysed'); the stored study and the stored exact distributions used exactly
    those theories; a jointly fitted model has one theory for both stages at g2 = 1.5 and each stage's own fit at
    1.0 and 2.0; the docstring and the tables say so."""
    st = stored_study()
    z3m = [m for m, d in P.MODELS.items() if d['kind'] == 'z3']
    assert set(st['z3_theories']) == set(z3m)
    for m in z3m:
        th = P.z3_theories(m)
        for s_, per in th.items():
            for g, v in per.items():
                stored = st['z3_theories'][m][str(s_)]['%g' % g]
                assert (stored['e'], stored['x'], stored['fit']) == (v[0], v[1], v[2]) and stored['numbers'] == 'analysed'
        if m.startswith('z3fit_joint'):
            assert th[1][1.5][:3] == th[2][1.5][:3] and th[1][1.5][2] == 'g150_both_scored'
            assert th[1][1.0][2] == 'g100_stage1_scored' and th[2][2.0][2] == 'g200_stage2_scored'
        for snap in P.SNAPSHOTS:
            for stg in (1, 2):
                d = P.load_dists(m, snap, stg)
                import json
                with open(os.path.join(ROOT, d['source'])) as f:
                    info = json.load(f)['info']
                for g, v in info['theories'][str(stg)].items():
                    t = th[stg][float(g)]
                    assert (v['e'], v['x'], v['fit']) == (t[0], t[1], t[2]) and v['numbers'] == 'analysed', (m, snap, stg, g)
                assert info['ideal_check']['max_abs_difference_ideal_circuit_vs_su3z3'] < 1e-9
                src = st['cases'][m][snap]['s2' if stg == 2 else 's1_look']['4000']
                assert src['source_sha256'] == d['sha256'], (m, snap, stg)
    doc = ' '.join(P.__doc__.split())
    assert ('A "jointly fitted" Z3 device uses ONE theory for both stages at g2 = 1.5 only' in doc and
            "each stage's own best fit at g2 = 1.0 and 2.0" in doc and 'closest AS ANALYSED' in doc)
    assert P.JOINT_FIT_NOTE in open(TABLES).read() and P.JOINT_FIT_NOTE == stored_study()['joint_fit_note']
    print('  Z3 device models: theories closest as analysed, as stored in study.json and the exact distributions')


def main():
    t0 = time.time()
    tests = [test_vectorised_equals_analyze_stage, test_noise_free_device_passes_any_positive_tolerance,
             test_pass_probability_monotone_in_tolerance, test_cost_formula, test_params_match_study_recommendation,
             test_second_estimates_stored, test_confirm_case_seed_and_error, test_z3_device_models_as_analysed]
    for t in tests:
        t()
        print('ok %s' % t.__name__)
    print('test_passrates: %d tests passed (%.1f s)' % (len(tests), time.time() - t0))


if __name__ == '__main__':
    main()
