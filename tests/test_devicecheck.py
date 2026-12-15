"""test_devicecheck.py -- code/su3devicecheck.py (SPEC 11.8): the calibration snapshot of the chosen lines, the
predicted repeat agreement, and the predicted pass rate of a device with exactly the snapshot's errors.  Offline,
sockets blocked; stored fake snapshots only.

The proof that the snapshot path is the rehearsal's model: for each of FakeMarrakesh, FakeKingston and FakeAachen,
the snapshot is taken, written to JSON and read back (as the runner stores it in lines.json); the EXPORTED circuits
of isa/<backend>/ are simulated from it alone; their exact noisy distributions must equal the stored rehearsal
(rehearsal/<snapshot>/faithful/stage<k>_exact.json) to 1e-9, and with the pass-rate study's seeds the pass
probabilities (every tolerance of the grid), tau95 and D_exact must equal the faithful 10,000-trial entries of
rehearsal/passrates/study.json at 4,000 shots, whatever of those entries exist.  Every arm is a device test.
Plain asserts; run alone with
    <python> -I -B tests/test_devicecheck.py
or through tests/run_all.py.  Measured 2026-12-02: 3 min 13 s at load average 0.5 on the 8-core laptop; a
review measured about 11 minutes at load average 9 to 15.

Second review (SPEC 12.13): a snapshot that lacks a number the simulation reads, or marks a gate as not working,
is refused before any simulation (a stub backend built by the library's own convert_to_target); both readout
models are printed, with the sampling error labelled, the mark near 95%, bounds at 0 and 1, and the 2,000 / 2,048
shots sentence; a calibration time without a time zone is marked."""
import contextlib
import copy
import io
import json
import os
import socket
import sys
import tempfile
import time


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3devicecheck as DC  # noqa: E402
import su3isa as I  # noqa: E402
import su3passrates as SP  # noqa: E402
import su3rehearse as R  # noqa: E402

SNAPS = {'FakeMarrakesh': 'fake_marrakesh', 'FakeKingston': 'fake_kingston', 'FakeAachen': 'fake_aachen'}
_BE, _SNAP = {}, {}


def backend(name):
    if name not in _BE:
        _BE[name] = I.fake_backend(name)
    return _BE[name]


def snapshot(name):
    """The snapshot as the runner would store it: through JSON and back."""
    if name not in _SNAP:
        be = backend(name)
        _SNAP[name] = json.loads(json.dumps(DC.snapshot_from_backend(be, R.lines_of(be)), allow_nan=False))
    return _SNAP[name]


def maxdiff(d, p):
    assert set(d) == set(p), (sorted(set(d) ^ set(p))[:4])
    return max(abs(d[k] - p[k]) for k in d)


# ----------------------------------------------------------------------------------------------
def test_snapshot_contents():
    for name in SNAPS:
        be = backend(name)
        s = snapshot(name)
        props = be.properties()
        lines = R.lines_of(be)
        assert s['format'] == DC.SNAPSHOT_FORMAT == R.SNAPSHOT_FORMAT
        assert s['backend'] == be.name and s['missing'] == [], (name, s['missing'])
        assert s['lines'] == {'A': list(lines[0]), 'B': list(lines[1])}
        assert s['dt'] == be.target.dt and s['num_qubits'] == be.target.num_qubits
        assert s['two_qubit_gate'] == 'cz'
        assert s['calibration_time'] == props.last_update_date.isoformat()
        assert props.last_update_date.tzinfo is not None and not s['calibration_time'].endswith(DC.NO_ZONE)
        six = sorted(q for ln in lines for q in ln)
        assert sorted(int(q) for q in s['qubits']) == six
        for q in six:
            d = s['qubits'][str(q)]
            qp = be.target.qubit_properties[q]
            assert d['t1'] == qp.t1 and d['t2'] == qp.t2
            assert d['readout_error'] == I.readout_error(be, q)
            assert d['measure_duration'] * 1e9 == I.measure_duration_ns(be, q)
            assert d['prob_meas1_prep0'] == props.qubit_property(q)['prob_meas1_prep0'][0]
            assert d['prob_meas0_prep1'] == props.qubit_property(q)['prob_meas0_prep1'][0]
            assert d['readout_date'] == props.qubit_property(q)['prob_meas0_prep1'][1].isoformat()
            for g in ('sx', 'x', 'rz', 'measure'):
                p = be.target[g][(q,)]
                assert s['instructions'][g][str(q)] == {'error': p.error, 'duration': p.duration}, (name, g, q)
        for lab, (x, y, z) in zip('AB', lines):
            c = s['couplers'][lab]
            assert c['x-y']['error'] == I.coupler_error(be, x, y) and c['y-z']['error'] == I.coupler_error(be, y, z)
            for a, b in ((x, y), (y, x), (y, z), (z, y)):
                if (a, b) in be.target['cz']:
                    assert s['instructions']['cz']['%d,%d' % (a, b)]['error'] == be.target['cz'][(a, b)].error
        # nothing beyond the six qubits and the line couplers
        for g, per in s['instructions'].items():
            for k in per:
                qa = [int(v) for v in k.split(',')]
                assert set(qa) <= set(six), (g, k)
        # no account identifier: only numbers, the backend's name, times and fixed text
        text = json.dumps(s).lower()
        for bad in ('crn:', 'instance', 'token', 'channel', 'account', 'hub/', 'ibm_quantum'):
            assert bad not in text, (name, bad)
    print('  snapshots of %s: complete, nothing missing, no account identifier' % ', '.join(SNAPS))


class _NoProps:
    """A backend face with a target whose numbers are partly missing and whose properties() raises."""

    def __init__(self, be, drop_qubit):
        self.name = be.name
        self.target = copy.deepcopy(be.target)
        qps = self.target.qubit_properties
        qps[drop_qubit].t1 = None
        self.target.qubit_properties = qps
        self.target['measure'][(drop_qubit,)].error = None
        self.coupling_map = be.coupling_map

    def properties(self):
        raise RuntimeError('no properties for this backend')


def test_snapshot_records_missing_numbers():
    be = backend('FakeMarrakesh')
    lines = R.lines_of(be)
    q = lines[0][1]
    s = DC.snapshot_from_backend(_NoProps(be, q), lines)
    json.dumps(s, allow_nan=False)
    d = s['qubits'][str(q)]
    assert d['t1'] is None and d['readout_error'] is None and d['prob_meas1_prep0'] is None
    assert d['t2'] == be.target.qubit_properties[q].t2           # what is there is still recorded
    assert s['calibration_time'] is None
    for want in ('backend.properties()', 'T1 of qubit %d' % q, 'averaged readout error of qubit %d' % q,
                 'P(1|0) of qubit %d' % q, 'P(0|1) of qubit %d' % q):
        assert any(m.startswith(want) for m in s['missing']), (want, s['missing'])
    ag = DC.predicted_agreement(s)
    row = [r for r in ag['rows'] if r['physical_qubit'] == q][0]
    assert row['agreement'] is None and row['flag'] is None and ag['any_missing']
    print('  missing numbers recorded as missing: %d entries' % len(s['missing']))


def test_predicted_agreement():
    s = copy.deepcopy(snapshot('FakeKingston'))
    ag = DC.predicted_agreement(s)
    assert len(ag['rows']) == 4 and not ag['any_flag']
    for r in ag['rows']:
        e0, e1 = r['e0'], r['e1']
        assert abs(r['agreement'] - ((1 - e0) ** 2 + e0 ** 2 + (1 - e1) ** 2 + e1 ** 2) / 2) < 1e-15
        assert r['agreement'] == R.model_agreement(e0, e1)
        assert r['flag'] is False and 0.97 < r['agreement'] < 1
    # a q0 read at P(1|0) = 0.005, P(0|1) = 0.02: agreement 0.9755, not marked; at P(0|1) = 0.03: 0.9659, marked
    z = str(s['lines']['B'][2])
    s['qubits'][z].update(prob_meas1_prep0=0.005, prob_meas0_prep1=0.02)
    r = [x for x in DC.predicted_agreement(s)['rows'] if x['physical_qubit'] == int(z)][0]
    assert abs(r['agreement'] - 0.9755) < 1e-4 and r['flag'] is False
    s['qubits'][z]['prob_meas0_prep1'] = 0.03
    ag = DC.predicted_agreement(s)
    r = [x for x in ag['rows'] if x['physical_qubit'] == int(z)][0]
    assert abs(r['agreement'] - 0.96585) < 1e-4 and r['flag'] is True and ag['any_flag']
    print('  predicted agreement: formula, marks below 0.97')


def test_export_must_match_snapshot():
    s = copy.deepcopy(snapshot('FakeMarrakesh'))
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    other = copy.deepcopy(s)
    other['lines']['A'] = list(reversed(other['lines']['A']))
    for bad in (other, dict(copy.deepcopy(s), backend='fake_kingston')):
        try:
            DC.exported_distributions(bad, isa, 2, ids=['s2_g200_M'])
        except ValueError:
            continue
        raise AssertionError('a snapshot of other lines or another backend was accepted')
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, 'fake_marrakesh')
        os.makedirs(os.path.join(dst, 'stage2'))
        for f in ('index_stage2.json', 'index_stage2.sha256'):
            with open(os.path.join(isa, f), 'rb') as a, open(os.path.join(dst, f), 'wb') as b:
                b.write(a.read())
        for lab in 'AB':
            f = 'stage2/s2_g200_M__%s.qasm' % lab
            with open(os.path.join(isa, f)) as a:
                text = a.read()
            with open(os.path.join(dst, f), 'w') as b:
                b.write(text.replace('sx', 'x', 1) if lab == 'B' else text)
        try:
            DC.exported_distributions(s, dst, 2, ids=['s2_g200_M'])
        except ValueError as e:
            assert 'sha256' in str(e), e
        else:
            raise AssertionError('a changed exported file was simulated')
    print('  export checked against the snapshot\'s backend and lines and against its index hashes')


def _study_entries(snap_name):
    """The faithful 10,000-trial entries of study.json at 4,000 shots for one snapshot: {rule: entry}."""
    with open(os.path.join(ROOT, 'rehearsal', 'passrates', 'study.json')) as f:
        st = json.load(f)
    per = st['cases']['faithful'].get(snap_name, {})
    return {rule: e['4000'] for rule, e in per.items()
            if rule in SP.RULES and '4000' in e and e['4000'].get('trials') == 10000}


def test_reproduces_stored_rehearsal_and_study():
    """The proof (see the module docstring)."""
    n_cmp = 0
    for name, folder in SNAPS.items():
        t0 = time.time()
        s = snapshot(name)
        want = _study_entries(name)
        assert {'s1_look', 's2'} <= set(want), (name, sorted(want))
        seeds = {k: SP._seed(SP.BASE_SEED, 'faithful', name, k, 4000, 10000) for k in (1, 2)}
        r = DC.predict_passrate(s, os.path.join(ROOT, 'isa', folder), shots=4000, trials=10000, seed=seeds,
                                keep_dists=True, readout=('averaged',))
        worst = 0.0
        for k in (1, 2):
            with open(os.path.join(ROOT, 'rehearsal', name, 'faithful', 'stage%d_exact.json' % k)) as f:
                stored = json.load(f)['distributions']
            for lab in 'AB':
                for cid, d in r['dists'][k][lab].items():
                    worst = max(worst, maxdiff(d, stored[lab][cid]))
        assert worst < 1e-9, (name, worst)
        for rule, e in want.items():
            got = r['rules'][rule]
            assert got['pass_probability'] == e['pass_probability'], (name, rule)
            assert got['tau95'] == e['tau95'], (name, rule, got['tau95'], e['tau95'])
            assert abs(got['D_exact'] - e['D_exact']) < 1e-9, (name, rule, got['D_exact'], e['D_exact'])
            p = e['pass_probability']['%.3f' % got['tau']]
            assert got['pass_at_tau'] == p, (name, rule)
            n_cmp += 1
        print('  %s: distributions within %.1e of the stored rehearsal; pass rates %s equal study.json (%.0f s)' % (
            name, worst, ', '.join('%s %.4f' % (k, r['rules'][k]['pass_at_tau']) for k in sorted(want)),
            time.time() - t0))
    assert n_cmp >= 6


def test_every_stage1_circuit_on_one_snapshot():
    """Beyond the circuits the rules use: every exported Stage 1 circuit of FakeMarrakesh, both layouts."""
    s = snapshot('FakeMarrakesh')
    with open(os.path.join(ROOT, 'rehearsal', 'FakeMarrakesh', 'faithful', 'stage1_exact.json')) as f:
        stored = json.load(f)['distributions']
    rest = sorted(set(stored['A']) - set(SP.needed_ids(1)))     # the others are compared in the test above
    assert rest
    ed = DC.exported_distributions(s, os.path.join(ROOT, 'isa', 'fake_marrakesh'), 1, ids=rest)
    n, worst = 0, 0.0
    for lab in 'AB':
        assert set(ed['dists'][lab]) == set(rest)
        for cid, d in ed['dists'][lab].items():
            worst = max(worst, maxdiff(d, stored[lab][cid]))
            n += 1
    assert worst < 1e-9 and n == 2 * len(rest), (worst, n)
    print('  FakeMarrakesh Stage 1: the other %d exported files within %.1e of the stored rehearsal' % (n, worst))


def test_tau_grid():
    import numpy as np
    D = np.array([0.01] * 94 + [0.052] + [0.07] * 5)
    assert DC.tau_at(D) == 0.055                          # 95 of 100 within 0.055, only 94 within 0.050
    D = np.array([0.01] * 95 + [np.inf] * 5)
    assert DC.tau_at(D) == 0.01                           # 0.005-grid value at or above the order statistic
    assert DC.tau_at(np.array([0.01] * 90 + [np.inf] * 10)) is None


def test_command_line():
    s = snapshot('FakeAachen')
    with tempfile.TemporaryDirectory() as tmp:
        lines_json = os.path.join(tmp, 'lines.json')
        with open(lines_json, 'w') as f:
            json.dump({'backend': s['backend'], 'calibration': s}, f)
        out_json = os.path.join(tmp, 'pr.json')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = DC._main(['passrate', '--lines', lines_json, '--isa', os.path.join(ROOT, 'isa', 'fake_aachen'),
                           '--trials', '400', '--json', out_json])
        text = buf.getvalue()
        assert rc == 0
        assert text.splitlines()[0] == DC.REPORT_HEADING
        for want in ('Stage 1 looked', 'Stage 1 recorded', 'Stage 2', 'predicted repeat agreement', 'layout B q0',
                     'sampling error', 'of this simulation', 'the service returns 2,048'):
            assert want in text, want
        # both readout models, one row each per rule (SPEC 12.13)
        for label in DC.READOUT_LABELS.values():
            assert text.count(label) == 3, (label, text.count(label))
        doc = json.load(open(out_json))
        assert doc['trials'] == 400 and set(doc['rules']) == {'s1_look', 's1_recorded', 's2'}
        assert set(doc['rules_by_readout']) == set(DC.READOUT_MODELS) and doc['rules'] == doc['rules_by_readout'][
            'averaged']
        for m in DC.READOUT_MODELS:
            for rule, r in doc['rules_by_readout'][m].items():
                assert 0.0 <= r['pass_at_tau'] <= 1.0 and r['pass_at_tau_sd'] >= 0.0 and r['readout_model'] == m
                # the in-job readout correction removes either readout model exactly: D exact is the same
                assert abs(r['D_exact'] - doc['rules'][rule]['D_exact']) < 1e-9, (m, rule)
    low = (open(os.path.join(ROOT, 'code', 'su3devicecheck.py')).read() + text).lower()
    for w in ('mass' + ' gap', 'confine' + 'ment', 'flux' + ' tube', ' ge' + 'v '):
        assert w not in low, w
    print('  command line: passrate --lines --isa --trials --json')


def _stub_backend(edit):
    """A backend face built as IBMBackend builds its target: qiskit_ibm_runtime's own convert_to_target from
    FakeMarrakesh's configuration and its BackendProperties after `edit(properties dict)` (second review, finding 8)."""
    from qiskit_ibm_runtime.models import BackendProperties
    from qiskit_ibm_runtime.utils.backend_converter import convert_to_target
    base = backend('FakeMarrakesh')
    pd = copy.deepcopy(base.properties().to_dict())
    edit(pd)
    props = BackendProperties.from_dict(pd)

    class Stub:
        name = base.name

        def __init__(self):
            self.target = convert_to_target(copy.deepcopy(base.configuration()), props)

        def properties(self):
            return props
    return Stub()


def _no_simulation():
    """A context in which any simulation raises: a refusal must come before the first one."""
    @contextlib.contextmanager
    def ctx():
        saved = DC.exported_distributions, R.exact_distribution

        def boom(*a, **k):
            raise AssertionError('a simulation ran before the refusal')
        DC.exported_distributions = R.exact_distribution = boom
        try:
            yield
        finally:
            DC.exported_distributions, R.exact_distribution = saved
    return ctx()


def test_stub_backend_incomplete_snapshot_refused():
    """SPEC 12.13 and the second review's finding 1: one line qubit marked not operational (convert_to_target then
    drops every instruction on it) and the sx error of another line qubit removed.  The snapshot lists both; the
    pass rate is refused with a ValueError that names both, before any simulation.  Without the check the first
    crashed (TranspilerError) and the second was simulated as a perfect sx gate."""
    be0 = backend('FakeMarrakesh')
    lines = R.lines_of(be0)
    x, y, z = lines[0]

    def edit(pd):
        pd['qubits'][z].append({'date': pd['last_update_date'], 'name': 'operational', 'unit': '', 'value': 0})
        for g in pd['gates']:
            if g['gate'] == 'sx' and list(g['qubits']) == [y]:
                g['parameters'] = [p for p in g['parameters'] if p['name'] != 'gate_error']
    be = _stub_backend(edit)
    assert (z,) not in be.target['measure'] and be.target['sx'][(y,)].error is None    # what the library does
    s = json.loads(json.dumps(DC.snapshot_from_backend(be, lines), allow_nan=False))
    for want in ('sx error of qubit %d' % y, 'sx of qubit %d (no entry)' % z, 'measurement length of qubit %d' % z,
                 'cz of coupler %d-%d (no entry in either direction)' % (y, z)):
        assert want in s['missing'], (want, s['missing'])
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    t0 = time.time()
    with _no_simulation():
        try:
            DC.predict_passrate(s, isa, trials=200)
        except ValueError as e:
            msg = str(e)
        else:
            raise AssertionError('an incomplete snapshot gave a pass rate')
    for want in ('lacks', 'sx error on qubit %d' % y, 'sx on qubit %d' % z, 'measure on qubit %d' % z,
                 'cz on coupler %d->%d' % (y, z), 'no pass rate is given', 'lines --backend'):
        assert want in msg, (want, msg)
    assert time.time() - t0 < 30
    # the command line refuses the same way, with exit status 2
    with tempfile.TemporaryDirectory() as tmp:
        lj = os.path.join(tmp, 'lines.json')
        with open(lj, 'w') as f:
            json.dump({'calibration': s}, f)
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err), _no_simulation():
            rc = DC._main(['passrate', '--lines', lj, '--isa', isa, '--trials', '200'])
        assert rc == 2 and err.getvalue().startswith('REFUSED: The calibration snapshot'), (rc, err.getvalue())
    print('  stub backend (convert_to_target): faulty qubit %d and missing sx error of %d named; refused' % (z, y))


def test_missing_number_refused_on_a_good_backend():
    """Each single kind of missing number that used to give an optimistic figure or a crash is refused alone."""
    base = snapshot('FakeMarrakesh')
    x, y, z = base['lines']['A']
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    assert DC.simulation_numbers(base, isa, (1, 2))['missing'] == []
    cases = [('T1 of qubit %d' % z, lambda s: s['qubits'][str(z)].update(t1=None)),
             ('T2 of qubit %d' % x, lambda s: s['qubits'][str(x)].update(t2=None)),
             ('P(1|0) of qubit %d' % y, lambda s: s['qubits'][str(y)].update(prob_meas1_prep0=None)),
             ('x length on qubit %d' % y, lambda s: s['instructions']['x'][str(y)].update(duration=None)),
             ('cz error on coupler %d->%d' % (z, y), lambda s: s['instructions']['cz']['%d,%d' % (z, y)].update(
                 error=None)),
             ('dt', lambda s: s.update(dt=None))]
    for want, edit in cases:
        s = copy.deepcopy(base)
        edit(s)
        with _no_simulation():
            try:
                DC.predict_passrate(s, isa, trials=200, stages=(1,))
            except ValueError as e:
                assert want in str(e), (want, str(e))
            else:
                raise AssertionError('not refused: ' + want)
    print('  %d single missing numbers each refused before any simulation' % len(cases))


def test_broken_coupler_named():
    """A coupler with error 1.0 (how a backend marks one that does not work) is named in a plain sentence instead of
    an unexplained pass rate of 0 (second review, finding 1)."""
    s = copy.deepcopy(snapshot('FakeMarrakesh'))
    x, y, z = s['lines']['B']
    for k in ('%d,%d' % (y, z), '%d,%d' % (z, y)):
        if k in s['instructions']['cz']:
            s['instructions']['cz'][k]['error'] = 1.0
    with _no_simulation():
        try:
            DC.predict_passrate(s, os.path.join(ROOT, 'isa', 'fake_marrakesh'), trials=200)
        except ValueError as e:
            msg = str(e)
        else:
            raise AssertionError('a coupler with error 1.0 gave a pass rate')
    assert 'has error 1' in msg and 'does not work' in msg and 'none is given' in msg, msg
    print('  coupler with error 1.0 named and refused')


def test_time_without_zone_marked():
    """A calibration time without a time zone is stored with the mark and listed as missing (finding 7)."""
    be = _stub_backend(lambda pd: pd.update(last_update_date='2026-12-02T08:00:00'))
    s = DC.snapshot_from_backend(be, R.lines_of(backend('FakeMarrakesh')))
    assert s['calibration_time'] == '2026-12-02T08:00:00' + DC.NO_ZONE, s['calibration_time']
    assert 'time zone of the calibration time' in s['missing']
    import datetime
    assert DC._iso(datetime.datetime(2026, 12, 2, 8, tzinfo=datetime.timezone.utc)) == '2026-12-02T08:00:00+00:00'


def test_report_format():
    """format_report on a made-up result: the bound at 0 and 1, the mark within twice the sampling error of 95%,
    the labelled error column, one row per readout model and rule, the 2,000 / 2,048 sentence (SPEC 12.13)."""
    def rule(p, tau=0.05, trials=1000):
        se = (p * (1 - p) / trials) ** 0.5
        return {'shots_per_logical_circuit': 4000, 'shots_per_line': 2000, 'tau': tau, 'pass_at_tau': p,
                'pass_at_tau_sd': se, 'within_sampling_error_of_95': abs(p - 0.95) < 2 * se,
                'pass_at_tau_bound': ['below', 3 / trials] if p == 0 else ['above', 1 - 3 / trials] if p == 1 else None,
                'tau_grid_95': 0.05, 'D_exact': 0.01}
    r = {'heading': DC.REPORT_HEADING, 'backend': 'x', 'calibration_time': None, 'lines': {'A': [1, 2, 3], 'B': [4, 5, 6]},
         'trials': 1000, 'agreement': {'flag_below': 0.97, 'rows': []}, 'missing': [],
         'rules_by_readout': {'averaged': {'s1_look': rule(0.0), 's1_recorded': rule(0.95), 's2': rule(0.99)},
                              'separate': {'s1_look': rule(1.0), 's1_recorded': rule(0.90), 's2': rule(0.97)}}}
    r['rules'] = r['rules_by_readout']['averaged']
    text = DC.format_report(r)
    rows = text.splitlines()
    look = [ln for ln in rows if ln.strip().startswith(DC.READOUT_LABELS['averaged'])]
    assert len(look) == 3 and '< 0.0030' in look[0] and '0.0000' not in look[0], look[0]
    sep = [ln for ln in rows if ln.strip().startswith(DC.READOUT_LABELS['separate'])]
    assert len(sep) == 3 and '> 0.9970' in sep[0], sep[0]
    assert '(within sampling error of 95%)' in look[1] and '(within sampling error of 95%)' not in sep[1]
    assert '(within sampling error of 95%)' not in look[2]       # 0.99: 0.04 away, 2 errors are 0.006
    assert 'sampling error' in text and 'of this simulation' in text
    assert 'It draws 2,000 shots per line' in text and 'returns 2,048 (32 randomised copies of 64 shots)' in text
    assert DC.service_shots(2000) == (2048, 32, 64) and DC.service_shots(1000) == (1024, 16, 64)
    print('  report: bounds, mark near 95%, labelled error, both readout rows, shots sentence')


def test_round2_six_lines_and_pairs():
    """Round 2 (BC2, R3): the snapshot covers the six candidate lines (eighteen qubits, the couplers of every line, the
    predicted agreement of the twelve model qubits); where two lines are needed, an explicit pair of candidate labels
    (default A and B) picks them; a pair the snapshot or the export does not hold, or lines that share a qubit, are
    refused."""
    be = backend('FakeMarrakesh')
    six = [list(r['line']) for r in I.rank_lines(be)['candidates']]
    s6 = json.loads(json.dumps(DC.snapshot_from_backend(be, six), allow_nan=False))
    assert DC.CANDIDATE_LABELS == ('A', 'B', 'C', 'D', 'E', 'F') and DC.LAYOUT_LABELS == ('A', 'B')
    assert s6['lines'] == dict(zip('ABCDEF', six)) and list(s6['lines']) == list('ABCDEF')
    assert sorted(int(q) for q in s6['qubits']) == sorted(q for ln in six for q in ln) and len(s6['qubits']) == 18
    assert sorted(s6['couplers']) == list('ABCDEF') and s6['missing'] == []
    # a dict keeps its labels, in candidate order, whatever order it is given in
    s_dict = DC.snapshot_from_backend(be, {'C': six[2], 'A': six[0]})
    assert list(s_dict['lines']) == ['A', 'C']
    # the two-line snapshot is the six-line one restricted to A and B (same numbers)
    s2 = snapshot('FakeMarrakesh')
    for q, d in s2['qubits'].items():
        assert s6['qubits'][q] == d, q
    ag = DC.predicted_agreement(s6)
    assert [(r['layout'], r['model_qubit']) for r in ag['rows']] == [(lab, mq) for lab in 'ABCDEF' for mq in ('q1', 'q0')]
    assert [r['physical_qubit'] for r in DC.predicted_agreement(s6, labels=('A', 'C'))['rows']] == [
        six[0][1], six[0][2], six[2][1], six[2][2]]
    for bad in ([six[0], [six[0][0], 99, 100]], six + [[200, 201, 202]], [six[0]], {'A': six[0], 'G': six[1]}):
        try:
            DC.snapshot_from_backend(be, bad)
        except ValueError:
            continue
        raise AssertionError('lines %s were accepted' % (bad,))
    # an explicit pair: the exported files of exactly those two lines, under their own labels
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    ab = DC.exported_distributions(s6, isa, 0, ids=['s0_known_a', 's0_mcm_prep1_1'])
    ac = DC.exported_distributions(s6, isa, 0, ids=['s0_known_a', 's0_mcm_prep1_1'], pair=('C', 'A'))
    assert sorted(ab['dists']) == ['A', 'B'] and sorted(ac['dists']) == ['A', 'C']
    assert ac['lines'] == {'A': six[0], 'C': six[2]} and ac['dists']['A'] == ab['dists']['A']
    assert sorted(ac['files']) == ['s0_known_a__A', 's0_known_a__C', 's0_mcm_prep1_1__A', 's0_mcm_prep1_1__C']
    for pair in (('A', 'A'), ('A',), ('A', 'G')):
        try:
            DC.exported_distributions(s6, isa, 0, ids=['s0_known_a'], pair=pair)
        except ValueError:
            continue
        raise AssertionError('pair %s was accepted' % (pair,))
    try:                                   # the two-line snapshot holds no line C
        DC.exported_distributions(s2, isa, 0, ids=['s0_known_a'], pair=('A', 'C'))
        raise AssertionError('a pair outside the snapshot was accepted')
    except ValueError as e:
        assert 'holds no line C' in str(e), e
    # the pass rate of a pair other than A and B names that pair (one stage, few trials: the path, not the figure)
    r = DC.predict_passrate(s6, isa, trials=100, stages=(2,), readout='averaged', pair=('B', 'D'))
    assert r['pair'] == ['B', 'D'] and r['lines'] == {'B': six[1], 'D': six[3]}
    assert [row['layout'] for row in r['agreement']['rows']] == ['B', 'B', 'D', 'D']
    text = DC.format_report(r)
    assert 'lines B %s, D %s; 100 trials per figure.' % (six[1], six[3]) in text, text[:600]
    print('  six-line snapshot, the pair A,C and B,D, refusals')


def test_round2_every_pair():
    """R19: predict_passrate_pairs gives the 15 pairs of the six candidate lines in the order (A, B), (A, C), ...,
    (E, F); each line's distributions are computed once and shared, and every row equals predict_passrate for that pair
    alone, field by field (same seeds); the table names every pair and says it is information only; a line whose
    numbers are refused gets no figure in its pairs (the others keep theirs); fewer than two simulable lines, or an
    export of other lines, is refused.  One stage, one readout model and few trials: the path, not the figure."""
    be = backend('FakeMarrakesh')
    six = [list(r['line']) for r in I.rank_lines(be)['candidates']]
    s6 = json.loads(json.dumps(DC.snapshot_from_backend(be, six), allow_nan=False))
    isa = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    assert DC.all_pairs('ABCDEF') == [('A', 'B'), ('A', 'C'), ('A', 'D'), ('A', 'E'), ('A', 'F'), ('B', 'C'),
                                      ('B', 'D'), ('B', 'E'), ('B', 'F'), ('C', 'D'), ('C', 'E'), ('C', 'F'),
                                      ('D', 'E'), ('D', 'F'), ('E', 'F')]
    t0 = time.time()
    r = DC.predict_passrate_pairs(s6, isa, trials=100, stages=(2,), readout='averaged')
    t_all = time.time() - t0
    assert [tuple(row['pair']) for row in r['pairs']] == DC.all_pairs('ABCDEF') and r['labels'] == list('ABCDEF')
    assert r['lines'] == dict(zip('ABCDEF', six)) and r['refused_lines'] == {}
    assert [row['layout'] for row in r['agreement']['rows']] == [lab for lab in 'ABCDEF' for _ in (0, 1)]
    for pr in (('A', 'B'), ('B', 'D'), ('E', 'F')):
        one = DC.predict_passrate(s6, isa, trials=100, stages=(2,), readout='averaged', pair=pr)
        row = [x for x in r['pairs'] if tuple(x['pair']) == pr][0]
        a, b = row['rules_by_readout']['averaged']['s2'], one['rules_by_readout']['averaged']['s2']
        assert json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str), (pr, a, b)
    text = DC.format_pairs_report(r)
    assert text.startswith(DC.PAIRS_HEADING + '\n') and 'Information only: no rule' in text
    assert 'candidate lines %s; 100 trials per figure.' % ', '.join(
        '%s %s' % (lab, ln) for lab, ln in zip('ABCDEF', six)) in text, text[:900]
    for pr in DC.all_pairs('ABCDEF'):
        assert ('\n  %-6s averaged ' % ('%s, %s' % pr)) in text, (pr, text)
    assert 'Stage 2 (tau 0.040)' in text and 'tau 95%' in text and 'Stage 1' not in text.split('readout models')[1]
    # a line whose snapshot lacks a number the simulation reads: no figure in its pairs, the others are kept
    bad = copy.deepcopy(s6)
    bad['qubits'][str(six[5][1])]['prob_meas0_prep1'] = None
    rb = DC.predict_passrate_pairs(bad, isa, trials=100, stages=(2,), readout='averaged')
    assert sorted(rb['refused_lines']) == ['F'] and 'P(0|1) of qubit %d' % six[5][1] in rb['refused_lines']['F']
    for row in rb['pairs']:
        assert (row['refused'] is not None) == ('F' in row['pair']), row
        if row['refused'] is None:
            same = [x for x in r['pairs'] if x['pair'] == row['pair']][0]
            assert row['rules_by_readout'] == same['rules_by_readout'], row['pair']
    tb = DC.format_pairs_report(rb)
    assert '  A, F   no figure: line F: its calibration numbers are refused (below)' in tb, tb
    assert 'lines without a figure' in tb and '    line F: The calibration snapshot of fake_marrakesh lacks' in tb
    # fewer than two simulable lines: refused
    worse = copy.deepcopy(s6)
    for ln in six[1:]:
        worse['qubits'][str(ln[1])]['prob_meas0_prep1'] = None
    try:
        DC.predict_passrate_pairs(worse, isa, trials=100, stages=(2,), readout='averaged')
        raise AssertionError('a snapshot with one simulable line was accepted')
    except ValueError as e:
        assert 'fewer than two candidate lines can be simulated' in str(e), e
    # an export of other lines (the two-line snapshot's export names A and B only, the snapshot six): refused
    other = copy.deepcopy(s6)
    other['lines']['C'] = [six[2][2], six[2][1], six[2][0]]
    try:
        DC.predict_passrate_pairs(other, isa, trials=100, stages=(2,), readout='averaged')
        raise AssertionError('an export of other lines was accepted')
    except ValueError as e:
        assert 'the export uses lines' in str(e), e
    print('  15 pairs, rows equal to the single-pair simulation, a refused line; all pairs (one stage, one model, '
          '100 trials) %.0f s' % t_all)


def test_attack1_b8_pairs_sharing_note():
    """Judgement B8 of attack round 1 (verify/F6): the note printed with the pairs table says exactly which draws are
    shared.  The draws of the pairs (A, B), (A, C) and (B, C) with one seed, as _stage_rules makes them: A's are the
    same in (A, B) and (A, C) (the first line of both); B's and C's differ between pairs."""
    import numpy as np
    import su3passrates as SP
    assert 'shared only where it is the first line of both pairs (A in (A, B) and in (A, C)); everywhere else they ' \
           'differ' in DC.PAIRS_SHARING_NOTE and 'share their draws for a common line' not in DC.PAIRS_SHARING_NOTE
    regs = {'c0': {'fin': 2}, 'c1': {'fin': 2}}
    keys = ('fin=00', 'fin=01', 'fin=10', 'fin=11')
    dist = {'A': (0.9, 0.05, 0.03, 0.02), 'B': (0.8, 0.1, 0.06, 0.04), 'C': (0.95, 0.03, 0.01, 0.01)}
    dists = {lab: {c: dict(zip(keys, p)) for c in regs} for lab, p in dist.items()}

    def draw(pair):
        return SP.draw_counts({lab: dists[lab] for lab in pair}, regs, sorted(regs), 1000, 200,
                              np.random.default_rng(20261213))
    ab, ac, bc = draw('AB'), draw('AC'), draw('BC')
    assert all((ab['A'][c] == ac['A'][c]).all() for c in regs)
    assert not all((ab['B'][c] == bc['B'][c]).all() for c in regs)
    assert not all((ac['C'][c] == bc['C'][c]).all() for c in regs)
    print('  the note says which draws are shared, and the draws bear it out')


def main():
    order = ['test_snapshot_contents', 'test_snapshot_records_missing_numbers', 'test_predicted_agreement',
             'test_tau_grid', 'test_report_format', 'test_time_without_zone_marked',
             'test_stub_backend_incomplete_snapshot_refused', 'test_missing_number_refused_on_a_good_backend',
             'test_broken_coupler_named', 'test_export_must_match_snapshot', 'test_reproduces_stored_rehearsal_and_study',
             'test_every_stage1_circuit_on_one_snapshot', 'test_command_line']
    tests = [v for k, v in globals().items() if k.startswith('test_') and callable(v)]
    tests.sort(key=lambda f: order.index(f.__name__) if f.__name__ in order else 99)
    failed = 0
    for t in tests:
        t0 = time.time()
        try:
            t()
            print('PASS %s (%.1f s)' % (t.__name__, time.time() - t0))
        except Exception as ex:  # noqa: BLE001
            failed += 1
            import traceback
            traceback.print_exc()
            print('FAIL %s: %r' % (t.__name__, ex))
    print('test_devicecheck: %d/%d passed' % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
