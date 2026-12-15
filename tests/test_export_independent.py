"""test_export_independent.py -- checks/export_independent.py, the second, separately written check of the exported
circuits (SPEC 11.11 and 12.14): it passes on every stored export (isa/fake_marrakesh, fake_kingston, fake_aachen),
imports none of the package's code, derives the two-qubit count of every circuit from its id with the table
written in that file (equal to every stored index), and catches each kind of fault it promises to catch, each
planted in a temporary copy (with the index hashes rewritten where the point is that the simulation, the
placement, the count, the delay, the barrier or the index check catches it on its own).
Offline, no qiskit.  Plain asserts; run alone with
    <python> -I -B tests/test_export_independent.py
or through tests/run_all.py."""
import ast
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'checks', 'export_independent.py')
BACKEND = 'fake_marrakesh'

spec = importlib.util.spec_from_file_location('export_independent', PATH)
EI = importlib.util.module_from_spec(spec)
spec.loader.exec_module(EI)


def run(pkg):
    with contextlib.redirect_stdout(io.StringIO()):
        return EI.main(pkg, BACKEND)


def failures(res):
    return [f for r in res['stages'] for f in r['failures']]


@contextlib.contextmanager
def copy_pkg():
    """A temporary package holding predictions/ and isa/fake_marrakesh/ only."""
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(os.path.join(ROOT, 'predictions'), os.path.join(tmp, 'predictions'))
        shutil.copytree(os.path.join(ROOT, 'isa', BACKEND), os.path.join(tmp, 'isa', BACKEND))
        yield tmp


def rewrite(pkg, stage, fname, new_text=None, entry_update=None, rehash=True, index_update=None):
    """Change one exported file (and/or its index entry); with rehash=True the entry's sha256 and the index's
    .sha256 file are made to fit again, so that only the check under test can catch the change."""
    base = os.path.join(pkg, 'isa', BACKEND)
    ipath = os.path.join(base, 'index_stage%d.json' % stage)
    idx = json.load(open(ipath))
    if new_text is not None:
        with open(os.path.join(base, 'stage%d' % stage, fname), 'w') as f:
            f.write(new_text)
    if index_update:
        index_update(idx)
    for e in idx['circuits']:
        if e['file'] == 'stage%d/%s' % (stage, fname):
            if entry_update:
                e.update(entry_update)
            if rehash:
                e['sha256'] = hashlib.sha256(open(os.path.join(base, e['file']), 'rb').read()).hexdigest()
    with open(ipath, 'w') as f:
        json.dump(idx, f, indent=1, sort_keys=True)
        f.write('\n')
    if rehash:
        h = hashlib.sha256(open(ipath, 'rb').read()).hexdigest()
        with open(os.path.join(base, 'index_stage%d.sha256' % stage), 'w') as f:
            f.write('%s  index_stage%d.json\n' % (h, stage))


def text_of(pkg, stage, fname):
    return open(os.path.join(pkg, 'isa', BACKEND, 'stage%d' % stage, fname)).read()


# ----------------------------------------------------------------------------------------------
def test_stored_export_passes():
    for backend in ('fake_marrakesh', 'fake_kingston', 'fake_aachen'):
        with contextlib.redirect_stdout(io.StringIO()):
            res = EI.main(ROOT, backend)
        assert res['status'] == 'PASS', (backend, failures(res)[:5], res['inventory_failures'])
        n = sum(r['n_files'] for r in res['stages'])
        worst = max(r['worst_difference'] for r in res['stages'])
        assert n == 1146 and worst < 1e-12, (backend, n, worst)      # round 2: six candidate lines
        print('  isa/%s: %d files, worst outcome difference %.1e' % (backend, n, worst))


def test_two_qubit_table():
    """SPEC 12.14: the count of every circuit from its id and the table written in the file from SPEC section 3
    (PREP 1; a WAIT 3, the Stage 1 twin's 2; a recorded look 1; a step 22 in Stage 1, 14 in Stage 2; Stage 0's
    known-answer circuits 1, the rest 0) equals every stored index's count, and an unknown id is refused."""
    assert EI.TWO_QUBIT_TABLE == {'PREP': 1, 'WAIT': 3, 'WAIT_stage1_twin': 2, 'RECORDED_LOOK': 1, 'STEP_stage1': 22,
                                  'STEP_stage2': 14, 'STAGE0_KNOWN': 1, 'STAGE0_OTHER': 0, 'CALIBRATION': 0}
    n = 0
    for backend in ('fake_marrakesh', 'fake_kingston', 'fake_aachen'):
        for st in (0, 1, 2):
            idx = json.load(open(os.path.join(ROOT, 'isa', backend, 'index_stage%d.json' % st)))
            for e in idx['circuits']:
                assert sum(EI.expected_blocks(st, e['id'])) == e['two_qubit_gates'], (backend, e['id'])
                n += 1
    assert n == 3 * 1146
    assert EI.expected_blocks(1, 's1_g100_Lsteprec_n04') == [1, 1, 22, 22, 22, 22]
    assert EI.expected_blocks(2, 's2_g150_T_t06700') == [1, 3] and EI.expected_blocks(1, 's1_g100_Z3L_t00500') == [1, 2]
    for bad in ((1, 's1_g100_Lnew_t01000'), (1, 's1_g100_Ustep'), (0, 's0_walk_3'), (2, 's1_g100_U')):
        try:
            EI.expected_blocks(*bad)
        except EI.Unsupported:
            continue
        raise AssertionError(bad)


def test_imports_nothing_of_the_package():
    tree = ast.parse(open(PATH).read())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split('.')[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or '').split('.')[0])
    assert mods <= {'ast', 'hashlib', 'json', 'math', 'os', 're', 'sys', 'numpy'}, mods
    assert 'eval(' not in open(PATH).read().replace('def ev(', '')


def test_command_line_exit_status():
    r = subprocess.run([sys.executable, '-I', '-B', PATH, ROOT, BACKEND], capture_output=True, text=True)
    assert r.returncode == 0 and 'export_independent fake_marrakesh: PASS' in r.stdout, r.stdout[-500:]
    with copy_pkg() as pkg:
        f = 's1_g100_L_t01000__A.qasm'
        rewrite(pkg, 1, f, text_of(pkg, 1, f).replace('rz(0.8520416334214858)', 'rz(0.8520416334214)'), rehash=False)
        r = subprocess.run([sys.executable, '-I', '-B', PATH, pkg, BACKEND], capture_output=True, text=True)
        assert r.returncode == 1 and 'FAIL' in r.stdout, r.stdout[-500:]


def test_catches_planted_faults():
    f1 = 's1_g100_L_t01000__A.qasm'
    cases = []

    def case(label, stage, fname, edit=None, entry=None, rehash=True, expect=None, index_update=None):
        cases.append((label, stage, fname, edit, entry, rehash, expect, index_update))

    # a changed angle: caught by the file's sha256, and (index rewritten) by the simulation
    case('angle, hash kept', 1, f1, lambda t: t.replace('rz(0.8520416334214858)', 'rz(0.86)'), rehash=False,
         expect='sha256 differs')
    case('angle, rehashed', 1, f1, lambda t: t.replace('rz(-2.1827475676305923)', 'rz(-2.17)'),
         expect='differs from the prediction')
    case('if', 1, f1, lambda t: t.replace('fin[0] = measure $14;', 'if (mid[0]) { x $14; }\nfin[0] = measure $14;'),
         expect='control flow')
    case('reset', 1, f1, lambda t: t.replace('barrier $14, $13;\nfin', 'reset $14;\nbarrier $14, $13;\nfin'),
         expect='control flow, reset')
    case('other gate', 1, f1, lambda t: t.replace('sx $13;', 'h $13;', 1), expect='unsupported instruction')
    case('qubit outside the line', 1, f1, lambda t: t.replace('rz(pi/2) $14;', 'rz(pi/2) $15;', 1),
         expect='outside its line')
    case('reads swapped', 1, f1, lambda t: t.replace('fin[0] = measure $14;\nfin[1] = measure $13;',
                                                     'fin[0] = measure $13;\nfin[1] = measure $14;'),
         expect='fin[0] reads qubit 13')
    case('placement in the index', 1, f1, None, entry={'physical_qubits': {'q0': 13, 'q1': 14}},
         expect='placement')
    case('two-qubit count in the index', 1, f1, None, entry={'two_qubit_gates': 5}, expect='4 cz, the index says 5')
    case('index hash file', 2, 's2_g200_M__A.qasm', None, entry={'delay_ns': 1}, rehash=False,
         expect='does not have the sha256 of index_stage2.sha256')
    # SPEC 12.14 (second review, finding 2): faults that leave every outcome on a perfect device unchanged
    fi = 's1_g100_I_t01000__A.qasm'
    case('delay removed', 1, fi, lambda t: t.replace('delay[646dt] $13;\n', '').replace('delay[646dt] $14;\n', ''),
         expect='idle control: delays []')
    case('delay shortened', 1, fi, lambda t: t.replace('delay[646dt]', 'delay[1dt]'), expect='idle control: delays')
    case('delay in a scored circuit', 1, f1, lambda t: t.replace('fin[0] = measure', 'delay[250000dt] $13;\nfin[0] = '
                                                                 'measure', 1), expect='not an idle control')
    case('barrier between steps removed', 1, 's1_g100_Ustep_n04__A.qasm',
         lambda t: t.replace('barrier $14, $13;\n', '', 1), expect='cz between barriers')
    case('barrier on one qubit', 1, f1, lambda t: t.replace('barrier $14, $13;', 'barrier $14;', 1),
         expect='does not cover')
    case('x on the spare', 1, f1, lambda t: t.replace('fin[0] = measure', 'x $12;\nfin[0] = measure', 1),
         expect='acts on the spare qubit 12')
    case('cancelling cz pair, index count edited', 1, 's1_g100_U__A.qasm',
         lambda t: t.replace('fin[0] = measure', 'cz $13, $14;\ncz $13, $14;\nfin[0] = measure', 1),
         entry={'two_qubit_gates': 3}, expect='3 cz, SPEC section 3 gives 1')
    case('duplicate read', 1, f1, lambda t: t.replace('fin[1] = measure $13;', 'fin[1] = measure $13;\nfin[1] = '
                                                      'measure $13;'), expect='fin[1] is measured 2 times')
    case('gate after the final read', 1, f1, lambda t: t + 'x $14;\n', expect='follows the first final read')
    case('Stage 0 look on the other qubit', 0, 's0_mcm_prep0_0__A.qasm',
         lambda t: t.replace('mid[0] = measure $14;', 'mid[0] = measure $13;'), expect='not the look its name says')
    case('index backend', 1, f1, None, index_update=lambda idx: idx.update(backend='ibm_fez'),
         expect="names backend 'ibm_fez'")
    case('index stage', 1, f1, None, index_update=lambda idx: idx.update(stage=2), expect='names stage 2')
    case('index idle length', 1, f1, None, index_update=lambda idx: (idx.update(idle_delay_ns=4000),
                                                                     idx['durations'].update(idle_delay_dt=1000)),
         expect='idle length')
    case('scored flag', 1, f1, None, entry={'scored': False}, expect='the entry says scored=False')
    case('spare placed in a looked circuit', 1, f1, None, entry={'physical_qubits': {'q0': 14, 'q1': 13, 'q2': 12}},
         expect='places the spare')
    for label, stage, fname, edit, entry, rehash, expect, idx_up in cases:
        with copy_pkg() as pkg:
            new = edit(text_of(pkg, stage, fname)) if edit else None
            if edit:
                assert new != text_of(pkg, stage, fname), label
            rewrite(pkg, stage, fname, new, entry, rehash, idx_up)
            res = run(pkg)
            fl = failures(res)
            assert res['status'] == 'FAIL' and any(expect in f for f in fl), (label, fl[:4])
    # a missing file and an unlisted file (round 2, BC7: the planted file carries a label beyond F, since C to F are
    # the export's own candidate lines now)
    with copy_pkg() as pkg:
        os.remove(os.path.join(pkg, 'isa', BACKEND, 'stage2', 's2_g200_M__B.qasm'))
        shutil.copy(os.path.join(pkg, 'isa', BACKEND, 'stage2', 's2_g200_M__A.qasm'),
                    os.path.join(pkg, 'isa', BACKEND, 'stage2', 's2_g200_M__G.qasm'))
        fl = failures(run(pkg))
        assert any('listed but missing' in f for f in fl) and any('not listed in the index' in f for f in fl), fl
    # a predicted circuit absent from the index
    with copy_pkg() as pkg:
        p = os.path.join(pkg, 'predictions', 'predictions_stage0.json')
        doc = json.load(open(p))
        doc['circuits']['s0_extra'] = dict(doc['circuits']['s0_all_zeros'])
        json.dump(doc, open(p, 'w'))
        fl = failures(run(pkg))
        assert any('s0_extra is in the index on layouts []' in f for f in fl), fl
    # anything else in the export folder (SPEC 12.14)
    for extra in ('stage3.qasm', 'stage3/', '.notes'):
        with copy_pkg() as pkg:
            p = os.path.join(pkg, 'isa', BACKEND, extra)
            if extra.endswith('/'):
                os.makedirs(p)
            else:
                open(p, 'w').write('x\n')
            res = run(pkg)
            assert res['status'] == 'FAIL' and any('not part of an export' in f for f in res['inventory_failures']), \
                (extra, res['inventory_failures'])
    print('  planted faults caught: %d kinds' % (len(cases) + 5))


def test_section_13_12_faults():
    """SPEC 13.12 (third attack, finding 6): faults that leave every outcome on a perfect device as it is but change
    the device run; each is re-hashed into its index, and each must be caught by the message of its new check."""
    fl_ = 's1_g100_L_t01250__%s.qasm'
    fi = 's1_g100_I_t01000__A.qasm'

    def idle_after_wait(t):
        t = t.replace('delay[646dt] $14;\n', '', 1)
        i = t.rindex('barrier $14, $13;\nfin[0]')
        return t[:i] + 'barrier $14, $13;\ndelay[646dt] $14;\n' + t[i:]

    def idle_before_prep(t):
        t = t.replace('delay[646dt] $13;\ndelay[646dt] $14;\n', '', 1)
        return t.replace('bit[2] fin;\n', 'bit[2] fin;\ndelay[646dt] $13;\ndelay[646dt] $14;\nbarrier $14, $13;\n', 1)

    def lines_share(idx):
        idx['lines']['B'] = idx['lines']['B'][:2] + [idx['lines']['A'][0]]

    # (label, [(stage, file, edit)], index_update of stage 1, expected message)
    cases = [
        ('x pair on z in layout A only', [(1, fl_ % 'A', lambda t: t.replace('cz $14, $13;\n', 'cz $14, $13;\nx $14;\n'
                                                                             'x $14;\n', 1))], None,
         'differ between the layouts'),
        ('x pair on z in both layouts', [(1, fl_ % 'A', lambda t: t.replace('cz ', 'x $14;\nx $14;\ncz ', 1)),
                                         (1, fl_ % 'B', lambda t: t.replace('cz ', 'x $98;\nx $98;\ncz ', 1))], None,
         'with 3 pulses on qubit 98'),
        ('x pairs split by barriers, both layouts',
         [(1, fl_ % lab, lambda t, q=q, b=b: t.replace(b, b + ('x $%d;\nx $%d;\n' % (q, q) + b) * 3, 1))
          for lab, q, b in (('A', 14, 'barrier $14, $13;\n'), ('B', 98, 'barrier $98, $111;\n'))], None,
         'pulses on qubit 98 between two of its cz, reads or delays, across barriers'),
        ('forty sx in a step',[(1, 's1_g100_Ustep_n02__A.qasm',
                                 lambda t: t.replace('cz $14, $13;\n', 'cz $14, $13;\n' + 'sx $13;\n' * 40, 1))], None,
         'with 42 pulses on qubit 13'),
        ('spare pulses in Stage 0, both layouts',
         [(0, 's0_all_zeros__%s.qasm' % lab, lambda t, q=q: t.replace('barrier', 'x $%d;\nx $%d;\n' % (q, q) * 30 +
                                                                      'barrier', 1)) for lab, q in (('A', 12), ('B', 112))],
         None, 'a run of 60 single-qubit gates with 60 pulses on qubit 112'),
        ('idle delay on z after the WAIT', [(1, fi, idle_after_wait)], None,
         'the first operation on qubit 14 after the preparation block is rz, not its delay'),
        ('idle delays before PREP', [(1, fi, idle_before_prep)], None,
         'the first operation on qubit 13 after the preparation block is rz, not its delay'),
        ('barriers doubled in layout A only', [(1, fl_ % 'A', lambda t: t.replace('barrier $14, $13;\n',
                                                                                  'barrier $14, $13;\n' * 3, 1))],
         None, 'differ between the layouts'),
        ('tiny angle change in layout B only', [(1, fl_ % 'B', lambda t: t.replace('rz(3.1150490579762895)',
                                                                                   'rz(3.1150490589762895)', 1))],
         None, 'rz(3.1150490579762895) in A, rz(3.11504905897628'),
        ('OPENQASM 2.0 header', [(1, fl_ % 'A', lambda t: t.replace('OPENQASM 3.0;', 'OPENQASM 2.0;'))], None,
         'does not begin with exactly the header lines'),
        ('include line dropped', [(1, fl_ % 'A', lambda t: t.replace('include "stdgates.inc";\n', ''))], None,
         'does not begin with exactly the header lines'),
        ('a second header line', [(1, fl_ % 'A', lambda t: t.replace('bit[', 'OPENQASM 3.0;\nbit[', 1))], None,
         'unsupported instruction: OPENQASM 3.0'),
        ('seed', [], lambda idx: idx.update(seed=7), 'compiler seed 7, the pinned seed is 2026'),
        ('seed missing', [], lambda idx: idx.pop('seed'), 'compiler seed None'),
        ('lines share a qubit', [], lines_share, 'have a qubit in common'),
    ]
    for label, edits, idx_up, expect in cases:
        with copy_pkg() as pkg:
            for stage, fname, ed in edits:
                new = ed(text_of(pkg, stage, fname))
                assert new != text_of(pkg, stage, fname), label
                rewrite(pkg, stage, fname, new)
            if idx_up:
                rewrite(pkg, 1, fl_ % 'A', index_update=idx_up)
            res = run(pkg)
            fl = failures(res)
            assert res['status'] == 'FAIL' and any(expect in f for f in fl), (label, fl[:4])
    # SPEC 13.3: an index that also records how its lines were chosen still passes
    with copy_pkg() as pkg:
        for st in (0, 1, 2):
            rewrite(pkg, st, 's%d_cal_fin0__A.qasm' % st, index_update=lambda idx: idx.update(lines_chosen_by='ranking'))
        res = run(pkg)
        assert res['status'] == 'PASS', failures(res)[:4]
    print('  section 13.12 faults caught: %d kinds' % len(cases))


def test_round2_six_lines():
    """Round 2 (BC7): the number of lines and their labels are the check's own constants (not read from the index it
    checks); exactly the six lines A to F, pairwise disjoint; every circuit once on each; every candidate's operations
    compared with A's."""
    assert EI.N_LINES == 6 and EI.LAYOUTS == ('A', 'B', 'C', 'D', 'E', 'F')
    src = open(PATH).read()
    assert "LAYOUTS = ('A', 'B', 'C', 'D', 'E', 'F')" in src and 'N_LINES = 6' in src
    fl_ = 's1_g100_L_t01250__%s.qasm'

    def keep_two(idx):                      # an index of round 1's two lines: the check does not follow it
        idx['lines'] = {k: v for k, v in idx['lines'].items() if k in 'AB'}

    def seventh(idx):                       # a line G beside A to F
        idx['lines']['G'] = [900, 901, 902]

    def c_shares_with_f(idx):               # two candidates other than A and B share a qubit
        idx['lines']['C'] = idx['lines']['C'][:2] + [idx['lines']['F'][1]]
    for label, idx_up, expect in (('two lines only', keep_two, "names the lines ['A', 'B'], not the 6 lines"),
                                  ('a seventh line', seventh, 'not the 6 lines A, B, C, D, E, F'),
                                  ('C and F share a qubit', c_shares_with_f, 'C [34, 35, 1] and F [0, 1, 2] have a qubit')):
        with copy_pkg() as pkg:
            rewrite(pkg, 1, fl_ % 'A', index_update=idx_up)
            fl = failures(run(pkg))
            assert any(expect in f for f in fl), (label, fl[:4])
    # a file of layout E that differs from A's (each layout is compared with A's)
    with copy_pkg() as pkg:
        f = fl_ % 'E'
        rewrite(pkg, 1, f, text_of(pkg, 1, f).replace('cz $47, $46;\n', 'cz $47, $46;\nx $47;\nx $47;\n', 1))
        fl = failures(run(pkg))
        assert any('in layout A' in x and 'in layout E' in x and 'differ between the layouts' in x for x in fl), fl[:4]
    # an id missing on layout D, and an entry of a layout G with its file (listed in the index)
    with copy_pkg() as pkg:
        base = os.path.join(pkg, 'isa', BACKEND)
        idx = json.load(open(os.path.join(base, 'index_stage0.json')))
        idx['circuits'] = [e for e in idx['circuits'] if e['file'] != 'stage0/s0_all_zeros__D.qasm']
        e = dict(next(e for e in idx['circuits'] if e['file'] == 'stage0/s0_all_zeros__A.qasm'), layout='G',
                 file='stage0/s0_all_zeros__G.qasm')
        idx['circuits'].append(e)
        shutil.copy(os.path.join(base, 'stage0', 's0_all_zeros__A.qasm'), os.path.join(base, e['file']))
        os.remove(os.path.join(base, 'stage0', 's0_all_zeros__D.qasm'))
        with open(os.path.join(base, 'index_stage0.json'), 'w') as fh:
            json.dump(idx, fh, indent=1, sort_keys=True)
            fh.write('\n')
        rewrite(pkg, 0, 's0_all_zeros__A.qasm')
        fl = failures(run(pkg))
        assert any("s0_all_zeros is in the index on layouts ['A', 'B', 'C', 'E', 'F', 'G'], expected A, B, C, D, E, F "
                   "once each" in x for x in fl), fl[:4]
        assert any('is not the index line of layout G' in x for x in fl), fl[:6]


def test_angle_reader():
    import math
    assert EI.angle('pi/2') == math.pi / 2 and EI.angle('-pi') == -math.pi and EI.angle('3*pi/4') == 3 * math.pi / 4
    assert EI.angle('2.533550525194266') == 2.533550525194266 and EI.angle('-1e-3') == -0.001
    for bad in ('__import__("os")', 'pi**2', 'abs(1)', 'x'):
        try:
            EI.angle(bad)
        except (EI.Unsupported, SyntaxError):
            continue
        raise AssertionError(bad)


if __name__ == '__main__':
    fails = 0
    for name, fn in [(k, v) for k, v in list(globals().items()) if k.startswith('test_') and callable(v)]:
        try:
            fn()
            print('ok  ', name)
        except Exception as e:  # noqa: BLE001
            fails += 1
            import traceback
            traceback.print_exc()
            print('FAIL', name, repr(e)[:400])
    print('test_export_independent: %s' % ('all passed' if not fails else '%d failed' % fails))
    sys.exit(1 if fails else 0)
