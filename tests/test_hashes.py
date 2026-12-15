"""test_hashes.py -- the idle delay and the hashes a pre-registration pins.  Plain asserts; offline (every
socket connect refused); writes only into temporary folders.  Run alone with
    "/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python" -I -B tests/test_hashes.py
or through tests/run_all.py.

(1) A different idle delay changes only the idle circuits' (I arms') logical hashes, and no prediction.
(2) predictions/ and circuit_list.json say that their logical hashes are for the default delay.
(3) su3manifest.pinned_hashes on every stored export (isa/<snapshot>/index_stage<k>.json): the index
    sha256 equals its .sha256 file, every exported file has its recorded sha256, the entry count is right;
    a changed file or a wrong .sha256 file is refused (on a temporary copy).
Device test only."""
import json
import os
import shutil
import socket
import sys
import tempfile


def _no_network(*a, **k):
    raise RuntimeError('network access attempted in an offline test')


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'code'))
import su3circuits as C  # noqa: E402
import su3predict as P  # noqa: E402
import su3manifest as MF  # noqa: E402

SNAP_DIRS = ('fake_marrakesh', 'fake_kingston', 'fake_aachen')
N_FILES = {0: 96, 1: 786, 2: 264}       # round 2: six candidate lines (16, 131, 44 circuits x 6)


def test_delay_changes_only_idle_hashes():
    a = C.all_circuits()                       # default delay
    b = C.all_circuits(2280)                   # FakeKingston's measurement length
    assert [s.id for s in a] == [s.id for s in b]
    changed = []
    for sa, sb in zip(a, b):
        ha, hb = C.circuit_hash(sa.circuit), C.circuit_hash(sb.circuit)
        if ha != hb:
            changed.append(sa.id)
        da, db = P.simulate(sa.circuit), P.simulate(sb.circuit)
        assert set(da) == set(db), sa.id
        assert max(abs(da[k] - db[k]) for k in da) == 0.0, sa.id          # same gates, delay is the identity
        assert P.quantities(sa, da) == P.quantities(sb, db), sa.id
    idle = [s.id for s in a if s.arm == 'I']
    assert sorted(changed) == sorted(idle), (changed, idle)
    assert len(idle) == 6                      # s1 g100/g150 at t = 1, 2; s2 g200, g150
    for s in b:
        if s.arm == 'I':
            d = [ins.operation for ins in s.circuit.data if ins.operation.name == 'delay']
            assert len(d) == 2 and all(op.duration == 2280 and op.unit == 'ns' for op in d)


def test_prediction_files_name_the_delay():
    with open(os.path.join(ROOT, 'predictions', 'circuit_list.json')) as f:
        cl = json.load(f)
    assert cl['logical_hash_delay_ns'] == C.DEFAULT_DELAY_NS == 2584
    assert 'default idle delay' in cl['logical_hash_note'] and 'exported circuits' in cl['logical_hash_note']
    for e in cl['circuits']:
        assert e['delay_ns'] == (2584 if e['arm'] == 'I' else None), e['id']
    for st in (0, 1, 2):
        with open(os.path.join(ROOT, 'predictions', 'predictions_stage%d.json' % st)) as f:
            d = json.load(f)
        assert d['logical_hash_delay_ns'] == 2584 and d['logical_hash_note'] == cl['logical_hash_note']
        for cid, e in d['circuits'].items():
            assert 'registers' in e and 'meta' in e, cid


def test_pinned_hashes_on_stored_exports():
    """The stored exports are complete, consistent and, for the default-delay backends, carry the same
    logical hashes as predictions/ (Kingston: the same except its idle circuits).  Round 2: six candidate lines A to F,
    every circuit once on each."""
    with open(os.path.join(ROOT, 'predictions', 'circuit_list.json')) as f:
        logical = {e['id']: e['qpy_sha256'] for e in json.load(f)['circuits']}
    for snap in SNAP_DIRS:
        folder = os.path.join(ROOT, 'isa', snap)
        ph = MF.pinned_hashes_for_backend(folder)
        for st, h in ph.items():
            assert h['backend'] == snap and h['stage'] == st and h['n_files'] == N_FILES[st], (snap, st, h['n_files'])
            with open(os.path.join(folder, 'index_stage%d.sha256' % st)) as f:
                assert f.read().split()[0] == h['index_sha256']
            for key, e in h['circuits'].items():
                cid, lay = key.rsplit('__', 1)
                assert lay in ('A', 'B', 'C', 'D', 'E', 'F') and e['file'] == 'stage%d/%s.qasm' % (st, key)
                if h['idle_delay_ns'] == C.DEFAULT_DELAY_NS or not cid.split('_')[2:3] == ['I']:
                    assert e['logical_qpy_sha256'] == logical[cid], (snap, key)
                else:
                    assert e['logical_qpy_sha256'] != logical[cid] and e['delay_ns'] == h['idle_delay_ns'], (snap, key)
        assert ph[0]['idle_delay_ns'] == (2280 if snap == 'fake_kingston' else 2584)
        for st, h in ph.items():           # round 2: every circuit once on each of the six candidate lines
            ids = {key.rsplit('__', 1)[0] for key in h['circuits']}
            assert sorted(h['circuits']) == sorted('%s__%s' % (i, lab) for i in ids for lab in 'ABCDEF'), (snap, st)


def test_pinned_hashes_refuse_changes():
    src = os.path.join(ROOT, 'isa', 'fake_marrakesh')
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(os.path.join(src, 'index_stage0.json'), d)
        shutil.copy(os.path.join(src, 'index_stage0.sha256'), d)
        shutil.copytree(os.path.join(src, 'stage0'), os.path.join(d, 'stage0'))
        idx = os.path.join(d, 'index_stage0.json')
        h = MF.pinned_hashes(idx)
        assert h['index_sha256'] == MF.sha256_file(os.path.join(src, 'index_stage0.json'))
        # a changed exported file
        f = os.path.join(d, 'stage0', 's0_known_a__A.qasm')
        with open(f, 'a') as fh:
            fh.write('// changed\n')
        for bad in (lambda: MF.pinned_hashes(idx),):
            try:
                bad()
                raise AssertionError('a changed file was accepted')
            except ValueError:
                pass
        assert MF.pinned_hashes(idx, verify_files=False)['n_files'] == 96
        # a wrong .sha256 file
        with open(os.path.join(d, 'index_stage0.sha256'), 'w') as fh:
            fh.write('0' * 64 + '  index_stage0.json\n')
        try:
            MF.pinned_hashes(idx, verify_files=False)
            raise AssertionError('a wrong index hash file was accepted')
        except ValueError:
            pass


TESTS = [test_delay_changes_only_idle_hashes, test_prediction_files_name_the_delay,
         test_pinned_hashes_on_stored_exports, test_pinned_hashes_refuse_changes]

if __name__ == '__main__':
    bad = 0
    for t in TESTS:
        try:
            t()
            print('PASS', t.__name__)
        except Exception as e:  # noqa: BLE001
            bad += 1
            import traceback
            traceback.print_exc()
            print('FAIL', t.__name__, type(e).__name__, e)
    print('test_hashes: %d passed, %d failed' % (len(TESTS) - bad, bad))
    sys.exit(1 if bad else 0)
