"""test_checkstudy.py -- round 2's stored study of the check of a line (code/su3checkstudy.py, DESIGN_FINAL R18 (ii))
and the table of R20, offline, sockets blocked, nothing written.  Checks: the table of R20 recomputed exactly (fractions,
by enumeration of the 64 outcomes of six lines, against the closed form and the figures the texts quote); the strict
most-frequent test (a tie, fewer runs than sent), the readout limit at exactly 0.050, the known-answer circuits outside
the check, on hand-made counts; the selection and the consequences on hand-made trials; the knife-edge lines of the
cross-check sit where they are meant to; the vectorised check against su3analysis's candidate rule on sampled trials
of the stress pools (small trial counts), including Stage 0 FAILs, ties, selections other than (A, B) and all three
consequences; round 1's measured counts through both; the stored study (rehearsal/checkstudy/) consistent with itself
and its text.  Uses only stored files (predictions/, rehearsal/<snapshot>/faithful/stage0_exact.json, round1_record/);
no qiskit.  The full re-derivation (about 3 minutes) is   <python> -I -B code/su3checkstudy.py verify
Plain asserts; run alone with
    <python> -I -B tests/test_checkstudy.py
or through tests/run_all.py."""
import json
import os
import socket
import sys
import time
from fractions import Fraction
from itertools import product


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import numpy as np  # noqa: E402
import su3checkstudy as CS  # noqa: E402
import su3analysis as A  # noqa: E402
import su3passrates as SP  # noqa: E402

STUDY = os.path.join(ROOT, 'rehearsal', 'checkstudy', 'study.json')
TEXT = os.path.join(ROOT, 'rehearsal', 'checkstudy', 'study.txt')
_LC = {}


def lc():
    if 'lc' not in _LC:
        _LC['lc'] = CS.LineCheck()
    return _LC['lc']


# ----------------------------------------------------------------------------------------------
# R20
# ----------------------------------------------------------------------------------------------
def _enumerate(b, n, k):
    """P(at least k of n pass) by summing over every outcome of n independent lines (no formula)."""
    tot = Fraction(0)
    for outcome in product((True, False), repeat=n):
        if sum(outcome) >= k:
            p = Fraction(1)
            for ok in outcome:
                p *= (1 - b) if ok else b
            tot += p
    return tot


def test_r20_table_exact():
    bs = [Fraction(1, 10), Fraction(2, 10), Fraction(3, 10), Fraction(4, 10), Fraction(5, 10)]
    assert list(CS.R20_B) == bs
    r1 = [_enumerate(b, 2, 2) for b in bs]
    r2 = [_enumerate(b, 6, 2) for b in bs]
    # round 1: both of two lines pass
    assert r1 == [Fraction(81, 100), Fraction(64, 100), Fraction(49, 100), Fraction(36, 100), Fraction(25, 100)]
    assert r1 == [(1 - b) ** 2 for b in bs] == [CS.send_chance_round1(b) for b in bs]
    # round 2: at least two of six pass; the exact values the brief and the texts give
    assert r2 == [Fraction('0.999945'), Fraction('0.9984'), Fraction('0.989065'), Fraction('0.95904'),
                  Fraction('0.890625')], r2
    assert r2 == [1 - b ** 6 - 6 * (1 - b) * b ** 5 for b in bs]
    assert r2 == [CS.send_chance_round2(b) for b in bs]
    # as quoted: the first as 0.999945 exactly (DESIGN_FINAL R20 writes 0.99995, its rounding half up to five
    # decimals), the others to four decimals
    assert r2[0] == Fraction(999945, 1000000) and str(float(r2[0])) == '0.999945'
    assert r2[0] - Fraction(99995, 100000) == Fraction(-5, 1000000)
    assert ['%.4f' % x for x in r2[1:]] == ['0.9984', '0.9891', '0.9590', '0.8906']
    assert ['%.2f' % x for x in r1] == ['0.81', '0.64', '0.49', '0.36', '0.25']
    # the module's table and the stored one
    tab = CS.r20_table()
    assert [Fraction(r['round2']) for r in tab] == r2 and [Fraction(r['round1']) for r in tab] == r1
    with open(STUDY) as f:
        assert json.load(f)['r20']['rows'] == json.loads(json.dumps(tab))
    print('  R20: round 1 %s; round 2 %s' % (', '.join(str(x) for x in r1), ', '.join(str(x) for x in r2)))


# ----------------------------------------------------------------------------------------------
# the check on hand-made counts
# ----------------------------------------------------------------------------------------------
def _perfect(n=1000):
    """Every circuit gives its certain outcome in all n runs (one trial)."""
    L = lc()
    out = {}
    for cid in L.circuits:
        K = 2 ** sum(L.regs[cid].values())
        a = np.zeros((1, K), dtype=np.int64)
        a[0, L.expected[cid]] = n
        out[cid] = a
    return out


def _move(C, cid, to_key, n):
    """Move n runs of cid from its certain outcome to the outcome to_key."""
    L = lc()
    C = {k: v.copy() for k, v in C.items()}
    C[cid][0, L.expected[cid]] -= n
    C[cid][0, SP.index_of_key(L.regs[cid], to_key)] += n
    return C


def _ev(C):
    r = lc().evaluate(C)
    return {k: bool(r[k][0]) for k in ('passes', 'a_ok', 'b_ok', 'known_ok')}


def test_check_on_hand_made_counts():
    L = lc()
    assert L.shots_sent == 1000 and L.readout_max == 0.05 and L.agreement_min == 0.95
    assert sorted(L.check_ids + L.known_ids) == sorted(L.expected) and len(L.check_ids) == 14
    assert _ev(_perfect()) == {'passes': True, 'a_ok': True, 'b_ok': True, 'known_ok': True}
    # a tie in a circuit of the check: not the most frequent (Stage0Engine's argmax would take it)
    C = _move(_perfect(), 's0_walk_1', 'fin=11 rec=0', 500)
    assert _ev(C)['passes'] is False and _ev(C)['a_ok'] is False
    assert bool(SP.Stage0Engine().layout({c: C[c].astype(float) for c in C})['decodes']['s0_walk_1'][0]) is True
    C = _move(_perfect(), 's0_walk_1', 'fin=11 rec=0', 499)
    assert _ev(C)['passes'] is True
    # a tie in a known-answer circuit: not part of the check, but the known-answer circuit fails
    C = _move(_perfect(), 's0_known_a', 'mid=0 fin=11 rec=0', 500)
    assert _ev(C) == {'passes': True, 'a_ok': True, 'b_ok': True, 'known_ok': False}
    # fewer runs than sent
    C = _perfect()
    C['s0_spect_0'] = C['s0_spect_0'].copy()
    C['s0_spect_0'][0, L.expected['s0_spect_0']] = 999
    assert _ev(C)['a_ok'] is False
    # readout: exactly 0.050 does not pass, 0.049 does (e0 of rec0 from s0_cal_fin0, e1 of fin1 from s0_cal_fin1)
    C = _move(_perfect(), 's0_cal_fin0', 'fin=00 rec=1', 50)
    assert _ev(C)['b_ok'] is False and _ev(C)['a_ok'] is True
    C = _move(_perfect(), 's0_cal_fin0', 'fin=00 rec=1', 49)
    assert _ev(C)['b_ok'] is True
    C = _move(_perfect(), 's0_cal_fin1', 'fin=01 rec=1', 50)
    assert _ev(C)['b_ok'] is False
    C = _move(_perfect(), 's0_cal_fin1', 'fin=01 rec=1', 49)
    assert _ev(C)['b_ok'] is True
    print('  strict most frequent, fewer runs than sent, readout at exactly 0.050, known-answer outside the check')


def test_selection_and_consequences():
    def line(passes, q0=0.99, q1=0.99, known=True):
        T = len(passes)
        return {'passes': np.array(passes, bool), 'known_ok': np.array([known] * T, bool),
                'agreement': {'q0': np.array([q0] * T, float), 'q1': np.array([q1] * T, float)}}
    pool = [line([0, 1, 0, 0]), line([0, 1, 1, 0], q1=0.949), line([1, 0, 1, 0], q0=0.95),
            line([1, 0, 0, 0], known=False), line([0, 0, 0, 1]), line([0, 1, 1, 0])]
    s = CS.select(pool)
    assert list(s['n_pass']) == [2, 3, 3, 1]
    assert list(s['stage0_pass']) == [True, True, True, False]
    assert list(s['first']) == [2, 0, 1, -1] and list(s['second']) == [3, 1, 2, -1]
    assert list(s['c1']) == [False, True, True, False]          # q1 at 0.949 on line B (selected in trials 1, 2)
    assert list(s['c2']) == [False, True, True, False]          # q0 at exactly 0.95 is "at least 0.95"
    assert list(s['c3']) == [True, False, False, False]         # line D's known-answer failure, selected in trial 0
    print('  selection: first two passing in pinned order; consequences on them only; 0.950 is at least 0.95')


def test_edge_lines_where_meant():
    L = lc()
    base = CS._stored_ab('FakeMarrakesh')['A']
    d = CS.edge_readout(L, base, 'fin0', 'e1')
    assert abs(CS.exact_line(L, d)['readout']['fin0']['e1'] - 0.05) < 1e-12
    d = CS.edge_readout(L, base, 'rec0', 'e0', 0.051)
    assert abs(CS.exact_line(L, d)['readout']['rec0']['e0'] - 0.051) < 1e-12
    d = CS.edge_agreement(L, base, 1)
    assert abs(CS.exact_line(L, d)['repeat_agreement']['q1'] - 0.95) < 1e-12
    d = CS.edge_tie(L, base, 's0_walk_1')
    w = d['s0_walk_1']
    e = SP.key_of_index(L.regs['s0_walk_1'], L.expected['s0_walk_1'])
    other = max(v for k, v in w.items() if k != e)
    assert abs(w[e] - other) < 1e-12 and abs(sum(w.values()) - 1) < 1e-12
    print('  knife-edge lines: readout 0.050 / 0.051, agreement 0.95, tie, as built')


def test_cross_check_stress_pools():
    t0 = time.time()
    res = CS.cross_check(CS.stress_pools(lc()), 100, seed_tag='test_checkstudy', lc=lc())
    bad = [m for x in res for m in x['mismatches']]
    assert not bad, bad[:5]
    seen = {k: sum(x['seen'][k] for x in res) for k in res[0]['seen']}
    for k in ('stage0_pass', 'stage0_fail', 'line_fails', 'ties', 'readout_fails', 'known_fails_on_selected', 'c1',
              'c2', 'selections_other_than_A_B'):
        assert seen[k] > 0, (k, seen)
    print('  cross-check, 3 stress pools x 100 trials: no mismatch; seen %s (%.0f s)' % (seen, time.time() - t0))


def test_round1_measured_counts():
    """Round 1's measured counts: the vectorised check and su3analysis's candidate rule agree (A passes, B does not,
    so fewer than two pass)."""
    L = lc()
    rows, data_layouts, cands = {}, {}, []
    for k, lab in enumerate(('A', 'B')):
        meas, pq = CS.measured_freqs(lab)
        ev = L.evaluate(CS._counts_array(L, meas))
        rows[lab] = ev
        data_layouts[lab] = {'counts': meas, 'physical_qubits': pq}
        cands.append({'label': lab, 'physical_qubits': pq, 'rank': k + 1})
    assert bool(rows['A']['passes'][0]) is True and bool(rows['B']['passes'][0]) is False
    assert bool(rows['B']['a_ok'][0]) is True and bool(rows['B']['b_ok'][0]) is False   # B failed on readout only
    r = A.analyze_stage(0, A.make_data(0, data_layouts), None, {'candidates': cands, 'nboot': 0,
                                                               'z3_comparison': False, 'shots_sent_per_circuit': 1000})
    got = {x['label']: x['passes'] for x in r['candidates']}
    assert got == {'A': True, 'B': False} and r['selected_lines'] == [] and r['verdict'] == 'FAIL'
    print("  round 1's measured counts: A passes, B does not (readout), in both")


def test_stored_study_consistent():
    with open(STUDY) as f:
        doc = json.load(f)
    st = doc['settings']
    assert st['trials_per_line'] == CS.TRIALS and st['runs_per_circuit'] == 1000 == CS.SHOTS
    assert st['snapshots'] == list(CS.SNAPSHOTS) and st['cross_check_trials_per_pool'] == CS.CROSS_N
    assert [s['snapshot'] for s in doc['snapshots']] == list(CS.SNAPSHOTS)
    for s in doc['snapshots']:
        assert [x['label'] for x in s['lines']] == list(CS.LABELS)
        ranks = [x['rank'] for x in s['lines']]
        assert ranks == sorted(ranks) and len(set(q for x in s['lines'] for q in x['line'])) == 18
        assert s['stored_ab_max_difference'] <= 1e-12
        for x in s['lines']:
            sm = x['sampled']
            assert sm['passes'] + sm['fails'] == sm['trials'] == st['trials_per_line']
            assert sm['pass_rate'] == sm['passes'] / sm['trials']
            assert sum(sm['fails_by_condition'].values()) == sm['fails']
        j = s['joint']
        assert sum(j['n_passing_distribution'].values()) == j['trials']
        assert j['at_least_two'] == sum(v for k, v in j['n_passing_distribution'].items() if int(k) >= 2)
        assert sum(j['selected_pairs'].values()) == j['at_least_two']
    assert all(not x['mismatches'] for x in doc['cross_check'])
    # the caution: derived again from stored files the review quoted (0.917 measured, 0.956 model, -0.063 gap)
    ca = doc['caution']['lines']['A']
    assert '%.3f' % ca['measured']['min_share'] == '0.917' and ca['measured']['min_share_circuit'] == 's0_known_b'
    assert '%.3f' % ca['model']['separate']['min_share'] == '0.956'
    assert '%.3f' % ca['model']['separate']['largest_gap'] == '-0.063'
    assert ca['model']['separate']['largest_gap_circuit'] == 's0_mcm_prep1_1'
    for m in ('separate', 'averaged'):
        fam = ca['model'][m]['by_family']
        assert fam['look']['measured_below_model'] == 8 and fam['known-answer']['measured_below_model'] == 2
    assert doc['caution']['text'] == CS.caution_text(doc['caution'])
    assert 'optimistic' in doc['caution']['text'][0]
    # judgement B9: a judgement from one healthy line in one job, not a bound
    assert 'upper bound' not in doc['caution']['text'][0]
    assert ('most likely too high for real lines (judged from one healthy line in one job; no bound has been '
            'shown)') in doc['caution']['text'][0]
    # the text is written from the JSON
    with open(TEXT) as f:
        assert f.read() == CS.format_text(doc)
    print('  stored study: counts add up, cross-check clean, caution and text written from the JSON')


def test_measured_share_matches_round1_record():
    """The measured shares of the caution come from the stored counts: every one is count / runs of the certain
    outcome, computed here a second way (su3quantities through su3analysis)."""
    preds = A.load_predictions(0)
    specs = {cid: A.SpecView(cid, 0, e) for cid, e in preds['circuits'].items()}
    with open(STUDY) as f:
        doc = json.load(f)
    for lab in ('A', 'B'):
        meas, _ = CS.measured_freqs(lab)
        for cid, v in doc['caution']['lines'][lab]['measured']['share'].items():
            q = A.Q.quantities(specs[cid], meas[cid])
            assert abs(q['p_expected'] - v) < 1e-12, (lab, cid)
    print("  measured shares of round 1's lines equal su3quantities' p_expected")


def main():
    t0 = time.time()
    tests = [test_r20_table_exact, test_check_on_hand_made_counts, test_selection_and_consequences,
             test_edge_lines_where_meant, test_cross_check_stress_pools, test_round1_measured_counts,
             test_stored_study_consistent, test_measured_share_matches_round1_record]
    for t in tests:
        t()
        print('ok %s' % t.__name__)
    print('test_checkstudy: %d tests passed (%.1f s)' % (len(tests), time.time() - t0))


if __name__ == '__main__':
    main()
