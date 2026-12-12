"""predictions_independent.py -- a second, separately written prediction script (SPEC section 4).

Written from SPEC.md sections 1, 3 and 5 only, with numpy and scipy (no qiskit), without reading
code/su3models.py, su3circuits.py or su3predict.py.  Every arm is a device test: the numbers below
are the outcomes a perfect device would give for the circuits named in the SPEC.

What it does
  1. Builds the two models of SPEC section 1 (and their Z3 twins) from the matrices in the SPEC text.
  2. Builds its own second-order step: D(dt/2), M_1(dt/2), ..., M_m(dt), ..., M_1(dt/2), D(dt/2),
     with the pairs (a, b), a < b, in lexicographic code order (unused code word skipped).
  3. Simulates every circuit of Stages 0, 1 and 2 on a three-qubit state vector (index
     4*q2 + 2*q1 + q0) with its own branching for a look: a look projects the state onto each value
     of the measured bits and carries the unnormalised branch; the recorded variants are simulated
     as a real CNOT onto the spare qubit, not as a look.
  4. Computes every quantity named by the core builder and compares, number by number, with
     predictions/predictions_stage{0,1,2}.json (distributions and quantities), reporting the
     largest difference per quantity type.  Anything above TOL = 1e-9 is a finding.
  5. Checks from the SPEC alone: circuit counts per stage, the scored sets (32 and 16 numbers) and
     the ids in predictions/circuit_list.json against the SPEC tables.

Updated 2026-12-02 for SPEC amendment 1 from the SPEC text alone (the unused Stage 2 code word takes
J's diagonal energy; PREP is the lowest used state, checked to be the lowest state of the full matrix).

Run:  "<su2hq venv>/python" -I -B checks/predictions_independent.py
Writes checks/predictions_independent_output.json.  Exit code 0 iff no numerical difference above
TOL and the id list differs from the SPEC tables only by the documented extras (KNOWN_EXTRA_IDS).
"""
import json
import math
import os
import sys

import numpy as np
from scipy.linalg import expm, eigh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PRED = os.path.join(ROOT, 'predictions')
OUT = os.path.join(HERE, 'predictions_independent_output.json')

TOL = 1e-9
SQ2 = math.sqrt(2.0)
SQ3 = math.sqrt(3.0)

# ---------------------------------------------------------------- parameters (SPEC 1 and 3)
S1_G = (1.0, 1.5)
S2_G = (2.0, 1.5)
S1_T5 = (0.5, 1.0, 1.25, 2.0, 3.0)
S1_TX = 7.0
S1_IDLE = (1.0, 2.0)
S1_N = (2, 4, 8, 12)
S1_DT = 0.2
S2_T = {2.0: (5.0, 10.0, 15.0, 20.0), 1.5: (6.7, 10.3, 11.8, 18.1)}   # g2 = 1.5: SPEC section 10, amendment 5
S2_N = (4, 8)
S2_DT = 0.5

# Ids in circuit_list.json that the SPEC does not name.  s1_cal_rec0 and s1_cal_rec1 (readout
# calibration of the rec bit) were extras until SPEC amendment 2 named them in the recorded lists; they
# are now part of the SPEC-derived list below, so no extra is expected.  Any extra id fails the test.
KNOWN_EXTRA_IDS = ()


# ---------------------------------------------------------------- models
def h_stage1(g2, twin=False):
    """SPEC 1: g2*diag(0, 6, 8/3, 20/3) - (1/(2 g2)) W1, code order (1, 8, 3s, 6s)."""
    W = np.zeros((4, 4))
    W[0, 2] = W[2, 0] = SQ2
    W[2, 2] = 1.0
    if not twin:
        W[2, 3] = W[3, 2] = 1.0
        W[1, 2] = W[2, 1] = SQ2
        W[1, 3] = W[3, 1] = SQ2
    return g2 * np.diag([0.0, 6.0, 8.0 / 3.0, 20.0 / 3.0]) - W / (2.0 * g2)


def h_stage2(g2, twin=False):
    """SPEC 1: on (P1, P2, J) = code words (0, 1, 3); unused code word 2 decoupled, with the same
    diagonal energy as J, (g2/2) * 16/3 (SPEC amendment 1)."""
    if twin:
        a = b = 1.0
    else:
        a, b = 1.0 / 3.0, 1.0 / SQ3
    K = np.array([[0.0, a, b], [a, 0.0, b], [b, b, 0.0]])
    H3 = (g2 / 2.0) * np.diag([8.0 / 3.0, 8.0 / 3.0, 16.0 / 3.0]) - K / (2.0 * g2)
    H = np.zeros((4, 4))
    idx = (0, 1, 3)
    for i in range(3):
        for j in range(3):
            H[idx[i], idx[j]] = H3[i, j]
    H[2, 2] = (g2 / 2.0) * 16.0 / 3.0       # amendment 1: the unused code word has J's diagonal energy
    return H


def lowest(H, support):
    """Lowest eigenvector of H restricted to `support` (code words), as a 4-vector.  Raises if the
    lowest level is degenerate.  The global sign is irrelevant to every probability."""
    sub = H[np.ix_(support, support)]
    w, v = eigh(sub)
    if w[1] - w[0] < 1e-9:
        raise ValueError('degenerate ground level')
    psi = np.zeros(4, dtype=complex)
    for k, i in enumerate(support):
        psi[i] = v[k, 0]
    return psi


def ground(stage, g2, twin=False):
    if stage == 1:
        return lowest(h_stage1(g2, twin), (0, 1, 2, 3))
    # SPEC amendment 1: PREP = the lowest state within the used code words, which is also the lowest
    # state of the full 4 x 4 matrix; checked here on every call.
    psi = lowest(h_stage2(g2, twin), (0, 1, 3))
    full = lowest(h_stage2(g2, twin), (0, 1, 2, 3))
    if abs(abs(np.vdot(full, psi)) - 1.0) > 1e-12:
        raise ValueError('Stage 2: the lowest state of the full matrix is not the lowest used state')
    return psi


def ham(stage, g2, twin=False):
    return h_stage1(g2, twin) if stage == 1 else h_stage2(g2, twin)


def trotter_step(H, dt, skip=()):
    """SPEC 1 second-order step, returned as a 4x4 unitary (product in order of application)."""
    D = np.diag(np.diag(H))
    pairs = []
    for a in range(4):
        for b in range(a + 1, 4):
            if a in skip or b in skip:
                continue
            if H[a, b] != 0.0:
                M = np.zeros((4, 4))
                M[a, b] = H[a, b]
                M[b, a] = H[b, a]
                pairs.append(M)
    seq = [(D, dt / 2)]
    for M in pairs[:-1]:
        seq.append((M, dt / 2))
    seq.append((pairs[-1], dt))
    for M in reversed(pairs[:-1]):
        seq.append((M, dt / 2))
    seq.append((D, dt / 2))
    U = np.eye(4, dtype=complex)
    for X, s in seq:
        U = expm(-1j * X * s) @ U
    return U


# ---------------------------------------------------------------- three-qubit branching simulator
I2 = np.eye(2, dtype=complex)
XG = np.array([[0, 1], [1, 0]], dtype=complex)
ZG = np.diag([1, -1]).astype(complex)
HG = np.array([[1, 1], [1, -1]], dtype=complex) / SQ2
SG = np.diag([1, 1j])
SDG = np.diag([1, -1j])


def on_qubit(G, k):
    """8x8 operator of single-qubit G on qubit k; index = 4*q2 + 2*q1 + q0."""
    ops = [I2, I2, I2]          # [q2, q1, q0]
    ops[2 - k] = G
    return np.kron(np.kron(ops[0], ops[1]), ops[2])


def code_op(U4):
    """A 4x4 operator on (q1, q0) acting on the 8-dim space (spare untouched)."""
    return np.kron(I2, U4)


def cnot(c, t):
    U = np.zeros((8, 8), dtype=complex)
    for i in range(8):
        bits = [(i >> 0) & 1, (i >> 1) & 1, (i >> 2) & 1]
        if bits[c]:
            bits[t] ^= 1
        j = bits[0] + 2 * bits[1] + 4 * bits[2]
        U[j, i] = 1.0
    return U


class Sim:
    """Branches: dict {tuple of (register, index, bit) recorded so far: unnormalised 8-vector}."""

    def __init__(self, psi4=None):
        v = np.zeros(8, dtype=complex)
        if psi4 is None:
            v[0] = 1.0
        else:
            v[:4] = psi4      # spare q2 = 0
        self.br = {(): v}

    def apply(self, U):
        self.br = {k: U @ v for k, v in self.br.items()}

    def measure(self, k, reg, i):
        new = {}
        for key, v in self.br.items():
            for b in (0, 1):
                mask = np.array([((j >> k) & 1) == b for j in range(8)])
                w = np.where(mask, v, 0)
                if np.vdot(w, w).real > 1e-30:
                    new[key + ((reg, i, b),)] = w
        self.br = new

    def final(self, regs):
        """regs: dict reg -> list of (bit index, qubit) read at the end (fin, rec).
        Returns {key string: probability}."""
        out = {}
        for key, v in self.br.items():
            p = np.abs(v) ** 2
            for j in range(8):
                if p[j] < 1e-30:
                    continue
                rec = {}
                for (reg, i, b) in key:
                    rec.setdefault(reg, {})[i] = b
                for reg, lst in regs.items():
                    for (i, q) in lst:
                        rec.setdefault(reg, {})[i] = (j >> q) & 1
                parts = []
                for reg in ('mid', 'fin', 'rec'):
                    if reg in rec:
                        n = max(rec[reg]) + 1
                        parts.append(reg + '=' + ''.join(str(rec[reg][n - 1 - i]) for i in range(n)))
                s = ' '.join(parts)
                out[s] = out.get(s, 0.0) + p[j]
        return out


FIN = {'fin': [(0, 0), (1, 1)]}
FIN_REC = {'fin': [(0, 0), (1, 1)], 'rec': [(0, 2)]}


# ---------------------------------------------------------------- circuit table (my own, from SPEC 3)
def gtag(g):
    return 'g%03d' % int(round(100 * g))


def ttag(t):
    return 't%05d' % int(round(1000 * t))


def ntag(n):
    return 'n%02d' % n


def stage1_circuits():
    """list of (id, info); info: dict(kind, g2, param, twin, scored quantities, variant)."""
    c = []
    for name in ('cal_fin0', 'cal_fin1', 'cal_mid0', 'cal_mid1'):
        c.append(('s1_' + name, dict(arm=name, cal=True, variant='look')))
    # SPEC amendment 2: the recorded lists also hold s1_cal_rec0 and s1_cal_rec1
    rec = [('s1_cal_rec0', dict(arm='cal_rec0', cal=True)), ('s1_cal_rec1', dict(arm='cal_rec1', cal=True))]
    for g in S1_G:
        G = 's1_' + gtag(g)
        c.append((G + '_U', dict(arm='U', g2=g)))
        for t in S1_T5 + (S1_TX,):
            sc = ('second_reading', 'correlation') if t in S1_T5 else ()
            c.append((G + '_L_' + ttag(t), dict(arm='L', g2=g, param=t, scored=sc)))
            rec.append((G + '_Lrec_' + ttag(t), dict(arm='Lrec', g2=g, param=t, scored=sc, variant='recorded')))
        for n in S1_N:
            c.append((G + '_Ustep_' + ntag(n), dict(arm='Ustep', g2=g, param=n, scored=('A',) if n <= 4 else ())))
        for n in S1_N:
            sc = ('second_reading', 'correlation') if n <= 4 else ()
            c.append((G + '_Lstep_' + ntag(n), dict(arm='Lstep', g2=g, param=n, scored=sc)))
            rec.append((G + '_Lsteprec_' + ntag(n), dict(arm='Lsteprec', g2=g, param=n, scored=sc, variant='recorded')))
        for n in S1_N:
            c.append((G + '_refU_' + ntag(n), dict(arm='refU', g2=g, param=n)))
        for n in S1_N:
            c.append((G + '_refL_' + ntag(n), dict(arm='refL', g2=g, param=n)))
            rec.append((G + '_refLrec_' + ntag(n), dict(arm='refLrec', g2=g, param=n, variant='recorded')))
        for arm in ('Kp', 'Km', 'Q', 'F'):
            for t in S1_T5:
                c.append((G + '_%s_' % arm + ttag(t), dict(arm=arm, g2=g, param=t)))
        for t in S1_IDLE:
            c.append((G + '_I_' + ttag(t), dict(arm='I', g2=g, param=t)))
    c.append(('s1_g100_Z3U', dict(arm='Z3U', g2=1.0, twin=True)))
    for t in S1_T5 + (S1_TX,):
        c.append(('s1_g100_Z3L_' + ttag(t), dict(arm='Z3L', g2=1.0, param=t, twin=True)))
    return c, rec


def stage2_circuits():
    c = []
    for name in ('cal_fin0', 'cal_fin1', 'cal_mid0', 'cal_mid1'):
        c.append(('s2_' + name, dict(arm=name, cal=True)))
    for g in S2_G:
        G = 's2_' + gtag(g)
        c.append((G + '_M', dict(arm='M', g2=g, scored=('X',))))
        for t in S2_T[g]:
            c.append((G + '_T_' + ttag(t), dict(arm='T', g2=g, param=t, scored=('p2_given_p1',))))
        for n in S2_N:
            c.append((G + '_Nstepz_' + ntag(n), dict(arm='Nstepz', g2=g, param=n, scored=('P1', 'P2') if n == 4 else ())))
            c.append((G + '_Nstepx_' + ntag(n), dict(arm='Nstepx', g2=g, param=n, scored=('X',) if n == 4 else ())))
        for n in S2_N:
            c.append((G + '_refNz_' + ntag(n), dict(arm='refNz', g2=g, param=n)))
            c.append((G + '_refNx_' + ntag(n), dict(arm='refNx', g2=g, param=n)))
        for arm in ('Gz', 'Gx', 'F', 'I'):
            c.append((G + '_' + arm, dict(arm=arm, g2=g)))
    c.append(('s2_g200_Z3Gz', dict(arm='Z3Gz', g2=2.0, twin=True)))
    c.append(('s2_g200_Z3Gx', dict(arm='Z3Gx', g2=2.0, twin=True)))
    for t in S2_T[2.0]:
        c.append(('s2_g200_Z3T_' + ttag(t), dict(arm='Z3T', g2=2.0, param=t, twin=True)))
    return c


def stage0_circuits():
    names = ['all_zeros', 'walk_0', 'walk_1', 'walk_2', 'cal_fin0', 'cal_fin1']
    for k in (0, 1):
        names += ['mcm_prep0_%d' % k, 'mcm_prep1_%d' % k, 'mcm_flip_%d' % k, 'spect_%d' % k]
    names += ['known_a', 'known_b']
    return [('s0_' + n, dict(arm=n)) for n in names]


# ---------------------------------------------------------------- simulation of one circuit
def sim_stage1(info):
    arm = info['arm']
    if arm.startswith('cal_'):
        s = Sim()
        if arm == 'cal_fin1':
            s.apply(on_qubit(XG, 0)); s.apply(on_qubit(XG, 1))
        if arm == 'cal_mid1':
            s.apply(on_qubit(XG, 1))
        if arm in ('cal_mid0', 'cal_mid1'):
            s.measure(1, 'mid', 0)
        if arm == 'cal_rec1':
            s.apply(on_qubit(XG, 2))
        return s.final(FIN_REC if arm.startswith('cal_rec') else FIN)
    g2, twin = info['g2'], info.get('twin', False)
    H = ham(1, g2, twin)
    psi = ground(1, g2, twin)
    p = info.get('param')
    wait = lambda t: code_op(expm(-1j * H * t))
    st = code_op(trotter_step(H, S1_DT))
    look_kind = None
    if arm in ('L', 'Lstep', 'refL', 'Z3L'):
        look_kind = 'mid'
    if arm in ('Lrec', 'Lsteprec', 'refLrec'):
        look_kind = 'rec'

    s = Sim(None if arm == 'Q' else psi)

    def look():
        if look_kind == 'mid':
            s.measure(1, 'mid', 0)
        elif look_kind == 'rec':
            s.apply(cnot(1, 2))

    base = arm.replace('Z3', '').replace('rec', '') if arm not in ('Z3U',) else 'U'
    if base == 'L':
        look(); s.apply(wait(p))
    elif base == 'Ustep':
        for _ in range(p): s.apply(st)
    elif base == 'Lstep':
        look()
        for _ in range(p): s.apply(st)
    elif base == 'refU' or base == 'refL':
        if base == 'refL':
            look()
        for _ in range(p // 2): s.apply(st)
        for _ in range(p // 2): s.apply(st.conj().T)
    elif base == 'U':
        pass
    elif base == 'Kp':
        s.apply(on_qubit(SG, 1)); s.apply(wait(p))
    elif base == 'Km':
        s.apply(on_qubit(SDG, 1)); s.apply(wait(p))
    elif base == 'Q':
        s.apply(wait(p))
    elif base == 'F':
        s.apply(on_qubit(ZG, 1)); s.apply(wait(p))
    elif base == 'I':
        s.apply(wait(p))      # the idle delay is the identity on a perfect device
    else:
        raise ValueError(arm)
    return s.final(FIN_REC if look_kind == 'rec' else FIN)


def sim_stage2(info):
    arm = info['arm']
    if arm.startswith('cal_'):
        s = Sim()
        if arm in ('cal_fin1', 'cal_mid1'):
            s.apply(on_qubit(XG, 0)); s.apply(on_qubit(XG, 1))
        if arm in ('cal_mid0', 'cal_mid1'):
            s.measure(0, 'mid', 0); s.measure(1, 'mid', 1)
        return s.final(FIN)
    g2, twin = info['g2'], info.get('twin', False)
    H = ham(2, g2, twin)
    psi = ground(2, g2, twin)
    p = info.get('param')
    st = code_op(trotter_step(H, S2_DT, skip=(2,)))
    s = Sim(psi)
    hq0 = on_qubit(HG, 0)
    base = arm.replace('Z3', '')
    if base == 'M':
        s.measure(0, 'mid', 0); s.measure(1, 'mid', 1); s.apply(hq0)
    elif base == 'T':
        s.measure(0, 'mid', 0); s.measure(1, 'mid', 1); s.apply(code_op(expm(-1j * H * p)))
    elif base in ('Nstepz', 'Nstepx'):
        for _ in range(p): s.apply(st)
        if base.endswith('x'): s.apply(hq0)
    elif base in ('refNz', 'refNx'):
        for _ in range(p // 2): s.apply(st)
        for _ in range(p // 2): s.apply(st.conj().T)
        if base.endswith('x'): s.apply(hq0)
    elif base == 'Gz':
        pass
    elif base == 'Gx':
        s.apply(hq0)
    elif base == 'F':
        s.apply(on_qubit(ZG, 0)); s.apply(hq0)
    elif base == 'I':
        s.apply(hq0)          # idle delay = identity
    else:
        raise ValueError(arm)
    return s.final(FIN)


def sim_stage0(info):
    arm = info['arm']
    s = Sim()
    X = lambda k: s.apply(on_qubit(XG, k))
    if arm.startswith('walk_'):
        X(int(arm[-1]))
    elif arm == 'cal_fin1':
        X(0); X(1); X(2)
    elif arm.startswith('mcm_prep'):
        k = int(arm[-1])
        if arm[8] == '1':
            X(k)
        s.measure(k, 'mid', 0)
    elif arm.startswith('mcm_flip'):
        k = int(arm[-1])
        X(k); s.measure(k, 'mid', 0); X(k)
    elif arm.startswith('spect'):
        k = int(arm[-1]); nb = 1 - k
        s.apply(on_qubit(HG, nb)); s.measure(k, 'mid', 0); s.apply(on_qubit(HG, nb))
    elif arm == 'known_a':
        X(1); s.apply(cnot(1, 0)); s.measure(0, 'mid', 0)
    elif arm == 'known_b':
        X(0); s.measure(0, 'mid', 0); s.apply(cnot(0, 1)); X(0)
    return s.final(FIN_REC)


# ---------------------------------------------------------------- quantities from a distribution
def parse(key):
    d = {}
    for part in key.split():
        reg, bits = part.split('=')
        n = len(bits)
        d[reg] = [int(bits[n - 1 - i]) for i in range(n)]   # d[reg][i] = bit i
    return d


def W(dist, cond):
    return sum(w for k, w in dist.items() if cond(parse(k)))


def ratio(a, b):
    return a / b if b > 0 else None


def bits_quantities(dist):
    q = {}
    regs = parse(next(iter(dist)))
    for reg in ('mid', 'fin', 'rec'):
        if reg in regs:
            for i in range(len(regs[reg])):
                q['bit1_%s%d' % (reg, i)] = W(dist, lambda d, r=reg, i=i: d[r][i] == 1)
    return q


def code(bits):
    return 2 * bits[1] + bits[0]


def quantities(stage, cid, info, dist, expected=None):
    q = bits_quantities(dist)
    tot = sum(dist.values())
    arm = info['arm']
    if stage == 0 or info.get('cal'):
        q['p_expected'] = dist.get(expected, 0.0) / tot
    if stage == 0:
        mf = max(dist, key=dist.get)
        q['most_frequent'] = mf
        q['decodes'] = (mf == expected)
        if arm.startswith('mcm_prep'):
            k = int(arm[-1]); b = int(arm[8])
            q['repeat_agreement'] = W(dist, lambda d: d['mid'][0] == d['fin'][k]) / tot
            q['mid_correct'] = W(dist, lambda d: d['mid'][0] == b) / tot
        if arm.startswith('mcm_flip'):
            k = int(arm[-1])
            q['mid_placement'] = W(dist, lambda d: d['mid'][0] == 1) / tot
            q['fin_restored'] = W(dist, lambda d: d['fin'][k] == 0) / tot
        if arm.startswith('spect'):
            k = int(arm[-1]); nb = 1 - k
            q['neighbour_coherence'] = W(dist, lambda d: d['fin'][nb] == 0) / tot
            q['mid_correct'] = W(dist, lambda d: d['mid'][0] == 0) / tot
        return q
    if stage == 1:
        a2 = lambda d: 1 - 2 * d['fin'][1]
        q['A'] = W(dist, lambda d: d['fin'][1] == 0) / tot - W(dist, lambda d: d['fin'][1] == 1) / tot
        for c in range(4):
            q['P_fin_%d%d' % (c >> 1, c & 1)] = W(dist, lambda d, c=c: code(d['fin']) == c) / tot
        first = None
        if arm in ('L', 'Lstep', 'refL', 'Z3L'):
            first = 'mid'
        if arm in ('Lrec', 'Lsteprec', 'refLrec'):
            first = 'rec'
        if first:
            a1 = lambda d: 1 - 2 * d[first][0]
            q['first_reading'] = sum(w * a1(parse(k)) for k, w in dist.items()) / tot
            q['second_reading'] = q['A']
            q['correlation'] = sum(w * a1(parse(k)) * a2(parse(k)) for k, w in dist.items()) / tot
            pp = W(dist, lambda d: d[first][0] == 0)
            pm = W(dist, lambda d: d[first][0] == 1)
            q['second_given_first_plus'] = ratio(sum(w * a2(parse(k)) for k, w in dist.items() if parse(k)[first][0] == 0), pp)
            q['second_given_first_minus'] = ratio(sum(w * a2(parse(k)) for k, w in dist.items() if parse(k)[first][0] == 1), pm)
        return q
    # stage 2
    if info.get('cal'):
        return q
    x_basis = arm in ('M', 'Nstepx', 'refNx', 'Gx', 'F', 'I', 'Z3Gx')
    if x_basis:
        q['X'] = (W(dist, lambda d: code(d['fin']) == 0) - W(dist, lambda d: code(d['fin']) == 1)) / tot
        q['P_q1_1'] = W(dist, lambda d: d['fin'][1] == 1) / tot
    else:
        keep = W(dist, lambda d: code(d['fin']) != 2)
        q['P1'] = ratio(W(dist, lambda d: code(d['fin']) == 0), keep)
        q['P2'] = ratio(W(dist, lambda d: code(d['fin']) == 1), keep)
        q['J'] = ratio(W(dist, lambda d: code(d['fin']) == 3), keep)
        q['unused'] = W(dist, lambda d: code(d['fin']) == 2) / tot
    if arm in ('M', 'T', 'Z3T'):
        for name, c in (('mid_P1', 0), ('mid_P2', 1), ('mid_unused', 2), ('mid_J', 3)):
            q[name] = W(dist, lambda d, c=c: code(d['mid']) == c) / tot
    if arm in ('T', 'Z3T'):
        m1 = lambda d: code(d['mid']) == 0
        keep1 = W(dist, lambda d: m1(d) and code(d['fin']) != 2)
        q['p2_given_p1'] = ratio(W(dist, lambda d: m1(d) and code(d['fin']) == 1), keep1)
        q['p1_given_p1'] = ratio(W(dist, lambda d: m1(d) and code(d['fin']) == 0), keep1)
        q['j_given_p1'] = ratio(W(dist, lambda d: m1(d) and code(d['fin']) == 3), keep1)
        q['unused_given_p1'] = ratio(W(dist, lambda d: m1(d) and code(d['fin']) == 2), W(dist, m1))
        m2 = lambda d: code(d['mid']) == 1
        keep2 = W(dist, lambda d: m2(d) and code(d['fin']) != 2)
        q['p1_given_p2'] = ratio(W(dist, lambda d: m2(d) and code(d['fin']) == 0), keep2)
    if arm == 'M':
        for name, c in (('X_given_mid_P1', 0), ('X_given_mid_P2', 1)):
            m = lambda d, c=c: code(d['mid']) == c
            q[name] = ratio(W(dist, lambda d: m(d) and code(d['fin']) == 0) - W(dist, lambda d: m(d) and code(d['fin']) == 1), W(dist, m))
    return q


# ---------------------------------------------------------------- everything
def compute_all():
    out = {0: {}, 1: {}, 2: {}}
    for cid, info in stage0_circuits():
        dist = sim_stage0(info)
        exp = max(dist, key=dist.get)
        assert dist[exp] > 1 - 1e-12, cid          # every Stage 0 circuit is deterministic
        out[0][cid] = dict(info=info, dist=dist, expected=exp, q=quantities(0, cid, info, dist, exp))
    look, rec = stage1_circuits()
    s1 = look + rec
    for cid, info in s1:
        dist = sim_stage1(info)
        exp = None
        if info.get('cal'):
            exp = max(dist, key=dist.get)
            assert dist[exp] > 1 - 1e-12
        out[1][cid] = dict(info=info, dist=dist, expected=exp, q=quantities(1, cid, info, dist, exp))
    for cid, info in stage2_circuits():
        dist = sim_stage2(info)
        exp = None
        if info.get('cal'):
            exp = max(dist, key=dist.get)
            assert dist[exp] > 1 - 1e-12
        out[2][cid] = dict(info=info, dist=dist, expected=exp, q=quantities(2, cid, info, dist, exp))
    return out


def spec_scored_names(stage, variant='look'):
    names = []
    if stage == 1:
        look, rec = stage1_circuits()
        recmap = {'L': 'Lrec', 'Lstep': 'Lsteprec'}
        for cid, info in look:
            for qn in info.get('scored', ()):
                if variant == 'recorded' and info['arm'] in recmap:
                    cid = cid.replace('_%s_' % info['arm'], '_%s_' % recmap[info['arm']])
                names.append(cid + ':' + qn)
    elif stage == 2:
        for cid, info in stage2_circuits():
            for qn in info.get('scored', ()):
                names.append(cid + ':' + qn)
    return names


def spec_id_sets():
    """The ids the SPEC tables name (with the conventions the SPEC leaves open: no param part for
    arms without a parameter, Nstep/refN readings as Nstepz/Nstepx/refNz/refNx)."""
    look, rec = stage1_circuits()
    return {0: [c for c, _ in stage0_circuits()],
            1: [c for c, _ in look] + [c for c, _ in rec],
            2: [c for c, _ in stage2_circuits()]}


def compare(mine):
    table = {}       # quantity type -> [max diff, where]
    findings = []
    only_one_side = []
    n_numbers = 0

    def upd(kind, diff, where):
        nonlocal n_numbers
        n_numbers += 1
        cur = table.get(kind)
        if cur is None or diff > cur[0]:
            table[kind] = [diff, where]
        if diff > TOL:
            findings.append('%s %s differs by %.3e' % (where, kind, diff))

    for stage in (0, 1, 2):
        with open(os.path.join(PRED, 'predictions_stage%d.json' % stage)) as f:
            theirs = json.load(f)['circuits']
        for cid in sorted(set(theirs) - set(mine[stage])):
            only_one_side.append('stage %d: %s only in core JSON' % (stage, cid))
        for cid in sorted(set(mine[stage]) - set(theirs)):
            only_one_side.append('stage %d: %s only in independent run' % (stage, cid))
        for cid in mine[stage]:
            if cid not in theirs:
                continue
            m, t = mine[stage][cid], theirs[cid]
            md, td = m['dist'], t['distribution']
            for k in set(md) | set(td):
                upd('s%d:distribution' % stage, abs(md.get(k, 0.0) - td.get(k, 0.0)), cid + ' ' + k)
            mq, tq = m['q'], t['quantities']
            for k in sorted(set(mq) - set(tq)):
                only_one_side.append('%s: quantity %s only in independent run' % (cid, k))
            for k in sorted(set(tq) - set(mq)):
                only_one_side.append('%s: quantity %s only in core JSON' % (cid, k))
            for k in set(mq) & set(tq):
                a, b = mq[k], tq[k]
                if isinstance(a, (bool, str)) or isinstance(b, (bool, str)) or a is None or b is None:
                    ok = (a == b)
                    upd('s%d:%s' % (stage, k), 0.0 if ok else float('inf'), cid)
                else:
                    upd('s%d:%s' % (stage, k), abs(float(a) - float(b)), cid)
    return table, findings, only_one_side, n_numbers


def check_lists():
    res = {}
    with open(os.path.join(PRED, 'circuit_list.json')) as f:
        cl = json.load(f)['circuits']
    spec = spec_id_sets()
    ids = [c['id'] for c in cl]
    res['n_total'] = len(ids)
    res['duplicates'] = sorted(set(i for i in ids if ids.count(i) > 1))
    res['per_stage'] = {}
    extra_all, missing_all = [], []
    for stage in (0, 1, 2):
        have = [c['id'] for c in cl if c['stage'] == stage]
        extra = sorted(set(have) - set(spec[stage]))
        missing = sorted(set(spec[stage]) - set(have))
        extra_all += extra
        missing_all += missing
        res['per_stage'][stage] = dict(count=len(have), spec_count=len(spec[stage]),
                                       extra=extra, missing=missing)
    look_spec = [c for c, _ in stage1_circuits()[0]]
    res['stage1_look_count_from_spec'] = len(look_spec)
    # recorded list: L, Lstep and refL replaced in place by their recorded forms, plus cal_rec0/1
    # (SPEC amendment 2: 103)
    res['stage1_recorded_count_from_spec'] = len([c for c in look_spec if not any(
        '_%s_' % a in c for a in ('L', 'Lstep', 'refL'))]) + len(stage1_circuits()[1])
    res['extra'] = extra_all
    res['missing'] = missing_all
    # scored flags in the circuit list against the SPEC tables
    mine_scored = {}
    for stage in (1, 2):
        for n in spec_scored_names(stage) + (spec_scored_names(1, 'recorded') if stage == 1 else []):
            cid, qn = n.split(':')
            if qn not in mine_scored.setdefault(cid, []):
                mine_scored[cid].append(qn)
    bad = []
    for c in cl:
        want = sorted(mine_scored.get(c['id'], []))
        if sorted(c['scored_quantities']) != want or bool(c['scored']) != bool(want):
            bad.append(c['id'])
    res['scored_flag_mismatches'] = bad
    sn = {}
    for stage in (0, 1, 2):
        with open(os.path.join(PRED, 'predictions_stage%d.json' % stage)) as f:
            d = json.load(f)
        sn[stage] = d['scored_names']
        if stage == 1:
            sn['1rec'] = d.get('scored_names_recorded')
    res['scored_counts'] = {'stage1': len(sn[1]), 'stage1_recorded': len(sn['1rec'] or []), 'stage2': len(sn[2]),
                            'stage0': len(sn[0])}
    res['scored_names_match_spec'] = {
        'stage1': sn[1] == spec_scored_names(1),
        'stage1_recorded': sn['1rec'] == spec_scored_names(1, 'recorded'),
        'stage2': sn[2] == spec_scored_names(2),
        'stage0_empty': sn[0] == []}
    return res, cl


def main(write=True, verbose=True):
    mine = compute_all()
    table, findings, one_side, n_numbers = compare(mine)
    lists, cl = check_lists()
    # expected outcomes of calibration and Stage 0 circuits against the circuit list
    exp_bad = []
    cl_by = {c['id']: c for c in cl}
    for stage in (0, 1, 2):
        for cid, m in mine[stage].items():
            if m['expected'] is not None and cid in cl_by and cl_by[cid]['expected'] != m['expected']:
                exp_bad.append('%s: core %r, independent %r' % (cid, cl_by[cid]['expected'], m['expected']))
    worst = max(v[0] for v in table.values())
    unexpected_extra = sorted(set(lists['extra']) - set(KNOWN_EXTRA_IDS))
    ok = (worst <= TOL and not findings and not one_side and not exp_bad and not lists['missing']
          and not unexpected_extra and not lists['duplicates'] and not lists['scored_flag_mismatches']
          and all(lists['scored_names_match_spec'].values())
          and lists['scored_counts']['stage1'] == 32 and lists['scored_counts']['stage1_recorded'] == 32
          and lists['scored_counts']['stage2'] == 16)
    # a few design-note numbers as a sanity print (not part of the comparison)
    sanity = {
        's1_g100_U:A (note 0.8205)': mine[1]['s1_g100_U']['q']['A'],
        's1_g100_Ustep_n02:A (SPEC 0.8203)': mine[1]['s1_g100_Ustep_n02']['q']['A'],
        's1_g100_Ustep_n04:A (SPEC 0.8186)': mine[1]['s1_g100_Ustep_n04']['q']['A'],
        's1_g100_L_t01250:second_reading (note 0.3222)': mine[1]['s1_g100_L_t01250']['q']['second_reading'],
        's1_g100_Lstep_n04:correlation (note 0.566)': mine[1]['s1_g100_Lstep_n04']['q']['correlation'],
        's2_g200_Gx:X (note 0.9946)': mine[2]['s2_g200_Gx']['q']['X'],
        's2_g200_T_t15000:p2_given_p1 (note 0.95)': mine[2]['s2_g200_T_t15000']['q']['p2_given_p1'],
        's2_g200_Z3T_t05000:p2_given_p1 (note 0.93)': mine[2]['s2_g200_Z3T_t05000']['q']['p2_given_p1'],
    }
    report = dict(
        framing='device test: independent exact outcome distributions of the circuits named in SPEC 3',
        tolerance=TOL,
        status='PASS' if ok else 'FAIL',
        numbers_compared=n_numbers,
        worst_difference=worst,
        largest_difference_per_quantity={k: dict(max_abs_diff=v[0], at=v[1]) for k, v in sorted(table.items())},
        findings_above_tolerance=findings,
        present_on_one_side_only=one_side,
        expected_outcome_mismatches=exp_bad,
        id_and_count_checks=lists,
        known_extra_ids=list(KNOWN_EXTRA_IDS),
        unexpected_extra_ids=unexpected_extra,
        sanity_design_numbers=sanity,
        independent_predictions={str(s): {cid: dict(distribution={k: v for k, v in sorted(m['dist'].items()) if v > 1e-15},
                                                    quantities=m['q']) for cid, m in mine[s].items()}
                                 for s in (0, 1, 2)},
    )
    if write:
        with open(OUT, 'w') as f:
            json.dump(report, f, indent=1, sort_keys=False, default=float)
            f.write('\n')
    if verbose:
        print('numbers compared: %d; worst difference %.3e (tolerance %.0e)' % (n_numbers, worst, TOL))
        for k, v in sorted(table.items()):
            print('  %-40s %.3e  at %s' % (k, v[0], v[1]))
        print('findings above tolerance: %d' % len(findings))
        for x in findings[:40]:
            print('  ', x)
        print('present on one side only: %d' % len(one_side))
        for x in one_side[:40]:
            print('  ', x)
        print('expected-outcome mismatches: %s' % exp_bad)
        print('id checks:', json.dumps({k: v for k, v in lists.items()}, default=str))
        print('sanity:', json.dumps(sanity, indent=1))
        print('STATUS', report['status'])
    return report


if __name__ == '__main__':
    r = main()
    sys.exit(0 if r['status'] == 'PASS' else 1)
