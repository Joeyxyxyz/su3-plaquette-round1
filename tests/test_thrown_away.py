"""test_thrown_away.py -- checks/thrown_away.py (SPEC amendment 10, a reported check).

Runs the check once in this process with qiskit imports refused and sockets disabled, writes nothing
(main(write=False)), and asserts:
  - every guaranteed limit holds against the larger stored model: Weinstein and Kato-Temple limits on
    the lowest energies, the Davis-Kahan limit on the share outside the kept states, the Duhamel limit
    on the state after a look and on the readings, the guaranteed intervals of the two splittings;
  - the one-plaquette numbers reproduce the first version's printed output
    (yang-mills/qpu-2026-12-01/work/stage-predictions/thrown_away_output.txt, copied below);
  - the kept blocks equal su3models.h1 and su3models.h2;
  - the data copies match the sha256 recorded in checks/thrown_away_data/ORIGIN.json;
  - the second-order bookkeeping of the passing between plaquettes agrees with the exact levels, for the
    charge-conjugation-even and (second review, SPEC 12.16) the charge-conjugation-odd half of a loop;
  - the second reviewer's numbers for the odd half are reproduced from the package's own data, and the closing
    sentences say what SPEC 12.16 says (about 14 times too fast, the levels in the wrong order, 2/9 as a share
    of weight that alone does not tell a good cut-down from a bad one, what the guaranteed warning cost);
  - no qiskit module was loaded.
Device test numbers only.  Offline.  Plain asserts, no pytest.

    "<su2hq venv>/python" -I -B tests/test_thrown_away.py
"""
import hashlib
import importlib.abc
import importlib.util
import json
import os
import socket
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'checks', 'thrown_away.py')


class _NoQiskit(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name == 'qiskit' or name.startswith('qiskit.') or name.startswith('qiskit_'):
            raise ImportError('qiskit is blocked in this test')
        return None


sys.meta_path.insert(0, _NoQiskit())


def _no_socket(*a, **k):
    raise OSError('network blocked in this test')


socket.socket = _no_socket
socket.create_connection = _no_socket

spec = importlib.util.spec_from_file_location('thrown_away', PATH)
ta = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ta)
REP = ta.main(write=False, verbose=False)
TXT = ta.render(REP)

# first version's printed output (g2, rho, rho^2/level spacing, true error, share outside), kept 1,3,3bar then 6 states
FIRST = [
    (2.0, 0.02990, 0.000175, 0.000074, 0.000006), (1.5, 0.07246, 0.001410, 0.000595, 0.000068),
    (1.0, 0.24693, 0.025631, 0.011230, 0.002080), (0.75, 0.53082, 0.152167, 0.076101, 0.020593),
    (0.5, 1.15084, 0.878969, 0.546086, 0.198405),
    (2.0, 0.00112, 0.000000, 0.000000, 0.000000), (1.5, 0.00496, 0.000007, 0.000002, 0.000000),
    (1.0, 0.04080, 0.000696, 0.000165, 0.000017), (0.75, 0.16435, 0.014038, 0.003772, 0.000533),
    (0.5, 0.65996, 0.222845, 0.098426, 0.022871)]

ALL_ROWS = REP['a_rows'] + REP['b_rows'] + REP['c_rows'] + REP['d_rows']


def test_first_version_reproduced():
    rows = REP['first_version_reproduction']
    assert len(rows) == len(FIRST)
    for r, (g2, rho, b, te, sh) in zip(rows, FIRST):
        assert r['g2'] == g2
        assert abs(r['rho'] - rho) <= 6e-6, (r, rho)
        assert abs(r['bound_first_version'] - b) <= 6e-7, (r, b)
        assert abs(r['true_error'] - te) <= 6e-7, (r, te)
        assert abs(r['outside_share'] - sh) <= 6e-7, (r, sh)


def test_lowest_state_limits_hold():
    assert len(ALL_ROWS) == 4 + 4 + 9 + 2
    for r in ALL_ROWS:
        assert r['true_error'] >= -1e-12, r                      # Rayleigh-Ritz
        if r['weinstein_limit'] is not None:
            assert r['weinstein_limit'] + 1e-12 >= r['true_error'], r
        if r['kato_temple_limit'] is not None:
            assert r['kato_temple_limit'] + 1e-12 >= r['true_error'], r
            assert r['kato_temple_limit'] <= r['rho'] + 1e-12 or r['safe_distance'] < r['rho'], r
        if r['davis_kahan_outside_share_limit'] is not None:
            assert r['davis_kahan_outside_share_limit'] + 1e-12 >= r['true_outside_share'], r
        # the safe distance is an under-estimate of the true distance to the next level
        if r.get('true_distance') is not None:
            assert r['safe_distance'] <= r['true_distance'] + 1e-9, r


def test_limits_available_where_expected():
    for r in ALL_ROWS:
        assert r['kato_temple_limit'] is not None, (r['kept'], r['g2'])
        assert r['weinstein_limit'] is not None, (r['kept'], r['g2'])


def test_post_look_limits_hold():
    for key in ('a_post_look', 'b_post_look', 'c_post_look'):
        assert REP[key], key
        for r in REP[key]:
            for d, t in zip(r['duhamel_limit'], r['true_state_deviation']):
                assert d + 1e-9 >= t, (key, r['g2'], r['look'], d, t)
            if 'reading_limit' in r:
                for d, t in zip(r['reading_limit'], r['reading_true_error']):
                    assert d + 1e-9 >= t, (key, r['g2'], r['look'], d, t)
    for r in REP['c_readings_after_look']:
        assert r['limit_ge_true_error_everywhere'], r


def test_splitting_intervals_contain_the_larger_model():
    for r in REP['b_path_splitting']:
        lo, hi = r['guaranteed_interval']
        assert lo - 1e-12 <= r['splitting_larger'] <= hi + 1e-12, r
    n = 0
    for r in REP['c_warning']['transfer_splitting'] + REP['c_warning']['transfer_splitting_c_odd']:
        if r['guaranteed_interval'] is not None:
            lo, hi = r['guaranteed_interval']
            assert lo - 1e-12 <= r['splitting_lambda3'] <= hi + 1e-12, r
            n += 1
    assert n >= 4


def test_kept_blocks_equal_the_package_models():
    for v in REP['a_kept_block_vs_su3models_h1'].values():
        assert v < 1e-12, v
    for v in REP['b_kept_block_vs_su3models_h2'].values():
        assert v < 1e-12, v


def test_data_copies_match_origin():
    data = os.path.join(ROOT, 'checks', 'thrown_away_data')
    note = json.load(open(os.path.join(data, 'ORIGIN.json')))
    assert set(note['sources']) == {'charges_case2.npz', 'ladder_vac.npz', 'octet_charge.npz'}
    for fn, info in note['sources'].items():
        h = hashlib.sha256(open(os.path.join(data, fn), 'rb').read()).hexdigest()
        assert h == info['sha256_of_copy'], fn


def test_second_order_bookkeeping_agrees_with_exact_levels():
    w = REP['c_warning']
    so = {r['g2']: r for r in w['second_order_transfer_even']}
    tr = {r['g2']: r for r in w['transfer_splitting']}
    r, t = so[2.0], tr[2.0]
    # E(reflection-odd) - E(reflection-even) = -2 x hop, and the stored splitting_* fields say so (the first build
    # stored +2 x hop there)
    assert abs(-2 * r['hop_through_kept'] - t['splitting_kept']) < 0.1 * abs(t['splitting_kept']), (r, t)
    assert r['splitting_kept_only'] == -2 * r['hop_through_kept'] and r['splitting_with_discarded'] == -2 * r['hop_total']
    assert abs(-2 * r['hop_total'] - t['splitting_lambda3']) < 0.15 * abs(t['splitting_lambda3']), (r, t)
    # the finding itself: kept-only hop has the wrong sign and is more than ten times too large
    assert r['kept_over_total'] < -10, r
    # and the lowest-state energy limit alone does not flag it
    c4 = [x for x in REP['c_rows'] if x['larger_model_states'] == 773 and x['g2'] == 2.0][0]
    assert c4['kato_temple_limit'] < 1e-3 * c4['safe_distance']


def test_charge_conjugation_odd_half():
    """SPEC 12.16, second review finding 3: the odd half of an oriented loop, reproduced from the package's data
    (the reviewer's figures at g2 = 2: kept splitting +0.00534 against -0.00065 at Lambda = 3; second-order hop
    kept +0.002604, discarded -0.002859; interval [-0.0904, +0.0516]; at g2 = 1.5 kept +0.01281 against
    -0.00185), with the levels in the wrong order, about 8 times too fast, and an interval containing zero."""
    w = REP['c_warning']
    to = {r['g2']: r for r in w['transfer_splitting_c_odd']}
    so = {r['g2']: r for r in w['second_order_transfer_c_odd']}
    r, t = so[2.0], to[2.0]
    assert t['charge_conjugation'] == -1
    assert abs(t['splitting_kept'] - 0.00534) < 5e-6 and abs(t['splitting_lambda3'] + 0.00065) < 5e-6, t
    assert abs(r['hop_through_kept'] - 0.002604) < 1e-6 and abs(r['hop_through_discarded'] + 0.002859) < 1e-6, r
    lo, hi = t['guaranteed_interval']
    assert abs(lo + 0.0904) < 5e-5 and abs(hi - 0.0516) < 5e-5 and lo < 0 < hi, t
    assert abs(to[1.5]['splitting_kept'] - 0.01281) < 5e-6 and abs(to[1.5]['splitting_lambda3'] + 0.00185) < 5e-6
    assert t['levels_in_the_wrong_order'] and 7.5 < abs(t['kept_over_lambda3']) < 8.5, t
    # the second order agrees with the exact levels through the reflection's sign (-1 for the odd half)
    assert w['c_sign_check'] == {'c_plaquette1': 1.0, 'c_plaquette2': 1.0, 'refl_sign_even': 1.0,
                                 'refl_sign_odd': -1.0}, w['c_sign_check']
    assert abs(r['splitting_kept_only'] - t['splitting_kept']) < 0.1 * abs(t['splitting_kept']), (r, t)
    assert abs(r['splitting_with_discarded'] - t['splitting_lambda3']) < 0.3 * abs(t['splitting_lambda3']), (r, t)
    # the next larger model (Lambda = 2, 54 states), whose levels the guaranteed bounds need, is right by itself
    for x in (t, w['transfer_splitting'][0]):
        assert x['g2'] == 2.0 and x['splitting_lambda2'] * x['splitting_lambda3'] > 0
        assert abs(x['splitting_lambda2'] - x['splitting_lambda3']) < 0.15 * abs(x['splitting_lambda3']), x


def test_closing_sentences():
    """SPEC 12.16: the wording of the plain answer."""
    ans = ' '.join(ta.plain_answer(REP))
    for want in ('about 14 times too fast', 'the two single-loop levels in the wrong order',
                 'about 95 time units instead of about 1,300', '(2/9) of the weight (squared size)',
                 'This share alone does not tell a good cut-down from a bad one', 'about 8 times too fast',
                 'levels again in the wrong order', 'also contains zero', 'What the guaranteed warning cost',
                 '54 states', 'by itself already gives the right answer', 'an estimate, not a guarantee'):
        assert want in ans, want
    assert 'wrong sign' not in TXT, 'the output still says "wrong sign"'
    assert ta._about(95.44) == '95' and ta._about(1284.8) == '1,300' and ta._about(4835.9) == '4,800'


def test_stored_output_reproduced():
    """SPEC 11.11 and review finding 4: the stored checks/thrown_away_output.json and .txt are exactly what
    main(write=False) produces now, so a stale or edited stored output fails here (main writes the JSON with
    json.dump(rep, f, indent=1) and the text as render(rep))."""
    with open(os.path.join(ROOT, 'checks', 'thrown_away_output.json')) as f:
        stored_json = f.read()
    with open(os.path.join(ROOT, 'checks', 'thrown_away_output.txt')) as f:
        stored_txt = f.read()
    assert json.dumps(REP, indent=1) == stored_json, 'checks/thrown_away_output.json differs from main(write=False)'
    if TXT != stored_txt:
        a, b = TXT.splitlines(), stored_txt.splitlines()
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise AssertionError('checks/thrown_away_output.txt differs from render(main(write=False)) at line %d'
                             % (first + 1))


def test_wording_and_no_qiskit():
    assert not any(m == 'qiskit' or m.startswith('qiskit.') for m in sys.modules)
    src = open(PATH).read().lower() + TXT.lower()
    for bad in ('mass gap', 'confinement', 'flux tube', 'gev'):
        assert bad not in src, bad
    # the energy difference of a cut-down model is called a level spacing: the word 'gap' is in no output (nor source)
    stored = ''.join(open(os.path.join(ROOT, 'checks', f)).read().lower()
                     for f in ('thrown_away_output.json', 'thrown_away_output.txt'))
    for text in (src, json.dumps(REP).lower(), stored):
        assert 'gap' not in text


if __name__ == '__main__':
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print('ok  ', name)
            except AssertionError as e:
                fails += 1
                print('FAIL', name, repr(e)[:400])
    print('test_thrown_away: %s' % ('all passed' if not fails else '%d failed' % fails))
    sys.exit(1 if fails else 0)
