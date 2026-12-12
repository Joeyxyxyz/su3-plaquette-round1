"""test_independent_predictions.py -- reruns the independent prediction check
(checks/predictions_independent.py: numpy/scipy only, written from SPEC sections 1, 3 and 5) and
compares it, number by number, with predictions/predictions_stage{0,1,2}.json.  Fails on any
difference above 1e-9, on any outcome or quantity present on one side only, and on any departure of
the circuit list from the SPEC tables (with amendment 2: counts 16, 101 look / 103 recorded, 44; the
recorded list holds s1_cal_rec0 and s1_cal_rec1).
Device test numbers only.  Offline.

    "<su2hq venv>/python" -I -B tests/test_independent_predictions.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'checks', 'predictions_independent.py')

spec = importlib.util.spec_from_file_location('predictions_independent', PATH)
pi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pi)

REPORT = pi.main(write=False, verbose=False)


def test_numbers_agree():
    table = REPORT['largest_difference_per_quantity']
    bad = {k: v for k, v in table.items() if not v['max_abs_diff'] <= 1e-9}
    assert not bad, bad
    assert REPORT['worst_difference'] <= 1e-9, REPORT['worst_difference']
    assert not REPORT['findings_above_tolerance'], REPORT['findings_above_tolerance'][:10]
    assert REPORT['numbers_compared'] > 2000, REPORT['numbers_compared']


def test_nothing_on_one_side_only():
    assert not REPORT['present_on_one_side_only'], REPORT['present_on_one_side_only'][:10]
    assert not REPORT['expected_outcome_mismatches'], REPORT['expected_outcome_mismatches']


def test_counts_and_ids():
    c = REPORT['id_and_count_checks']
    assert c['n_total'] == 191, c['n_total']
    assert c['per_stage'][0]['count'] == 16 and c['per_stage'][2]['count'] == 44, c['per_stage']
    assert c['per_stage'][1]['count'] == 131, c['per_stage'][1]
    assert c['stage1_look_count_from_spec'] == 101 and c['stage1_recorded_count_from_spec'] == 103
    assert c['per_stage'][1]['spec_count'] == 131 and not c['per_stage'][1]['extra']
    assert not c['missing'], c['missing']
    assert not c['duplicates'], c['duplicates']
    assert not c['extra'] and not pi.KNOWN_EXTRA_IDS, c['extra']
    assert not REPORT['unexpected_extra_ids'], REPORT['unexpected_extra_ids']


def test_scored_sets():
    c = REPORT['id_and_count_checks']
    assert c['scored_counts'] == {'stage1': 32, 'stage1_recorded': 32, 'stage2': 16, 'stage0': 0}, c['scored_counts']
    assert all(c['scored_names_match_spec'].values()), c['scored_names_match_spec']
    assert not c['scored_flag_mismatches'], c['scored_flag_mismatches']
    assert len(pi.spec_scored_names(1)) == 32 and len(pi.spec_scored_names(2)) == 16


def test_status():
    assert REPORT['status'] == 'PASS', REPORT['status']


if __name__ == '__main__':
    failed = 0
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_') and callable(v)]
    for t in tests:
        try:
            t()
            print('PASS', t.__name__)
        except AssertionError as e:
            failed += 1
            print('FAIL', t.__name__, str(e)[:500])
    print('test_independent_predictions: %d tests, %d failed' % (len(tests), failed))
    sys.exit(1 if failed else 0)
