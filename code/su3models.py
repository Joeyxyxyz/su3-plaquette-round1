"""su3models.py -- exact models of the SU(3) one-plaquette device test, round 1 (numpy and scipy only).

Everything here is classical and exact (dense 4 x 4 matrices).  Every arm built from these models is a
device test: its outcome on a perfect device is fixed by the circuit and computed beforehand.

Code order (index = 2*b(q1) + b(q0), which is also qiskit's little-endian integer index of |q1 q0>):

    Stage 1: 0 = '1' (00), 1 = '8' (01), 2 = '3s' (10), 3 = '6s' (11)
             reading A = diag(+1, +1, -1, -1) = Z on q1 (the triality bit)
    Stage 2: 0 = 'P1' (00), 1 = 'P2' (01), 2 = unused (10), 3 = 'J' (11)
             q1 = "both paths" flag, q0 = path bit; X2 = |P1><P2| + |P2><P1|

Hamiltonians (SPEC.md section 1; lattice spacing 1, g2 = g^2, large g2 = strong coupling):

    H1(g2) = g2 * diag(0, 6, 8/3, 20/3) - W1 / (2 g2)
        W1[0,2] = W1[1,2] = W1[1,3] = sqrt2 (symmetric), W1[2,2] = 1, W1[2,3] = 1 (symmetric)
        Z3 twin: same diagonal, W only on (1, 3s): W[0,2] = W[2,0] = sqrt2, W[2,2] = 1.
    H2(g2) on (P1, P2, J) = (g2/2) diag(8/3, 8/3, 16/3) - (1/(2 g2)) [[0, 1/3, 1/sqrt3], [1/3, 0, 1/sqrt3],
        [1/sqrt3, 1/sqrt3, 0]]; the unused code word has no coupling and the same diagonal energy as J,
        (g2/2) * 16/3 (SPEC amendment 1).  So the diagonal part of H2 depends on q1 only (a step's diagonal
        factors need no two-qubit gate), and the lowest state of the full 4 x 4 matrix is the lowest state
        within the used code words (P1, P2, J), which is what PREP prepares.
        Z3 twin: the three off-diagonal numbers all 1.

Second-order step (SPEC.md section 1).  With D the diagonal part of H and M_1 .. M_m the Hermitian
matrices each holding one nonzero off-diagonal pair (a, b), a < b, in lexicographic code order (pairs
touching an unused code word skipped), one step of length dt applies, in this order,

    D(dt/2), M_1(dt/2), ..., M_{m-1}(dt/2), M_m(dt), M_{m-1}(dt/2), ..., M_1(dt/2), D(dt/2)

where X(s) = exp(-i X s).  Stage 1: pairs (0,2), (1,2), (1,3), (2,3), dt = 0.2.  Stage 2: pairs (0,1),
(0,3), (1,3), dt = 0.5.  (Same order as work/final-numbers2/trotter_edges.py of the design work.)

Key numbers of the design note SU3_QPU_DESIGN.md used as test targets (digits as printed there)
----------------------------------------------------------------------------------------------
    Stage 1, g2 = 1.0 (frequency 2.396; Z3 twin frequency 2.587)
        <A> of the vacuum                                   0.8205
        L at t = 0.5, 1.0, 1.25, 2.0, 3.0, 7.0: second reading  0.6646 0.4136 0.3222 0.5898 0.7414 0.4244
                                               correlation     0.7721 0.4577 0.3683 0.7086 0.8729 0.5160
                                               S(t)           +0.2917 +0.2088 +0.0585 -0.3173 +0.2347 -0.2834
                                               Z3 twin C(t)    0.7830 0.4472 0.4038 0.8345 0.7287 0.9223
        weights w_n: 0.6732, 0.3118 (omega 2.396), 0.0136 (5.986), 0.0014 (7.337)
        Ustep n = 2, 4, 8, 12 (dt = 0.2):  <A> 0.8203 0.8186 0.8182 0.8206
        Lstep n = 2, 4, 8, 12: second reading 0.7119 0.5101 0.3444 0.7987; correlation 0.8392 0.5659 0.4176 0.9397
        Q (from |00>): A falls to 0.36 (0.3656 at t = 6.5 on a 0.25 grid)
        energy put in by a look  1/2 sum w omega = 0.419
    Stage 1, g2 = 1.5 (frequency 3.724): <A> = 0.9678 (0.96784); Ustep n = 2, 4: 0.9666 0.9650;
        Lstep n = 2, 4: second reading 0.9103 0.8437, correlation 0.9387 0.8700
    Stage 2, g2 = 2.0: ground (P1, P2, J) = 0.4973 0.4973 0.0054; X = 0.9946; splitting 0.1817;
        T (look finds P1, chance of P2) at t = 5, 10, 15, 20:  0.190 0.614 0.950 0.937
        Z3 twin T at the same times:                          0.929 0.167 0.628 0.557
        Nstep n = 4 (dt = 0.5): P1 0.4972 (0.49716), P2 0.4972, X 0.9943; n = 8: 0.49683 0.49685, X 0.9937
    Stage 2, g2 = 1.5: ground 0.4921 0.4921 0.0158; X = 0.9842; splitting 0.2567;
        T at t = 6.7, 10.3, 11.8, 18.1 (SPEC amendment 5):  0.554 0.913 0.994 0.530;
            Z3 twin there: 0.289 0.460 0.914 0.273 (computed here, not printed in the design note)
        Nstep n = 4: P1 0.49091, P2 0.49093, X 0.9818; n = 8: 0.49055 0.49062, X 0.9812
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import expm

R2 = 2.0 ** 0.5
R3 = 3.0 ** 0.5

# ----------------------------------------------------------------------------------------------
# constants (SPEC.md sections 1 and 3)
# ----------------------------------------------------------------------------------------------
STAGE1_COUPLINGS = (1.0, 1.5)
STAGE2_COUPLINGS = (2.0, 1.5)
STAGE1_TWIN_COUPLING = 1.0
STAGE2_TWIN_COUPLING = 2.0

STAGE1_TIMES = (0.5, 1.0, 1.25, 2.0, 3.0)        # T5, scored reading times of arm L
STAGE1_EXTRA_TIME = 7.0                          # reported only
STAGE1_IDLE_TIMES = (1.0, 2.0)                   # arm I
STAGE1_STEP_COUNTS = (2, 4, 8, 12)
STAGE1_SCORED_STEP_COUNTS = (2, 4)
STAGE1_DT = 0.2

STAGE2_TIMES = {2.0: (5.0, 10.0, 15.0, 20.0), 1.5: (6.7, 10.3, 11.8, 18.1)}   # g2 = 1.5: SPEC amendment 5
STAGE2_STEP_COUNTS = (4, 8)
STAGE2_SCORED_STEP_COUNTS = (4,)
STAGE2_DT = 0.5

STEP_DT = {1: STAGE1_DT, 2: STAGE2_DT}

STAGE1_LABELS = ('1', '8', '3s', '6s')
STAGE2_LABELS = ('P1', 'P2', 'unused', 'J')
STAGE1_SUPPORT = (0, 1, 2, 3)
STAGE1_TWIN_SUPPORT = (0, 2)                     # the Z3 twin couples only 1 and 3s
STAGE2_SUPPORT = (0, 1, 3)
STAGE2_UNUSED = (2,)

A1 = np.diag([1.0, 1.0, -1.0, -1.0])             # triality reading = Z on q1
X2 = np.zeros((4, 4))
X2[0, 1] = X2[1, 0] = 1.0                        # path coherence |P1><P2| + |P2><P1|
Z_Q0 = np.diag([1.0, -1.0, 1.0, -1.0])           # Z on q0 in code order
Z_Q1 = A1.copy()                                 # Z on q1
S_Q1 = np.diag([1.0, 1.0, 1j, 1j])               # S gate on q1 (= exp(-i pi/4 A) up to a phase)
SDG_Q1 = np.diag([1.0, 1.0, -1j, -1j])

DIAG1 = np.array([0.0, 6.0, 8.0 / 3.0, 20.0 / 3.0])


def _W1(twin=False):
    W = np.zeros((4, 4))
    W[0, 2] = W[2, 0] = R2
    W[2, 2] = 1.0
    if not twin:
        W[1, 2] = W[2, 1] = R2
        W[1, 3] = W[3, 1] = R2
        W[2, 3] = W[3, 2] = 1.0
    return W


def h1(g2, twin=False):
    """Stage 1 Hamiltonian, 4 x 4 real, code order (1, 8, 3s, 6s)."""
    return g2 * np.diag(DIAG1) - _W1(twin) / (2.0 * g2)


def h2(g2, twin=False):
    """Stage 2 Hamiltonian, 4 x 4 real, code order (P1, P2, unused, J); unused code word decoupled, with the
    same diagonal energy as J (SPEC amendment 1)."""
    hop, split = (1.0, 1.0) if twin else (1.0 / 3.0, 1.0 / R3)
    H = np.zeros((4, 4))
    H[0, 0] = H[1, 1] = (g2 / 2.0) * (8.0 / 3.0)
    H[3, 3] = (g2 / 2.0) * (16.0 / 3.0)
    H[2, 2] = H[3, 3]                       # unused code word: J's diagonal energy, no coupling
    c = -1.0 / (2.0 * g2)
    H[0, 1] = H[1, 0] = c * hop
    H[0, 3] = H[3, 0] = c * split
    H[1, 3] = H[3, 1] = c * split
    return H


def hamiltonian(stage, g2, twin=False):
    return h1(g2, twin) if stage == 1 else h2(g2, twin)


def support(stage, twin=False):
    if stage == 1:
        return STAGE1_TWIN_SUPPORT if twin else STAGE1_SUPPORT
    return STAGE2_SUPPORT


def unused(stage):
    return STAGE2_UNUSED if stage == 2 else ()


# ----------------------------------------------------------------------------------------------
# ground state and exact evolution
# ----------------------------------------------------------------------------------------------
def ground_state(H, support=(0, 1, 2, 3)):
    """Real ground state of H restricted to the code words in `support`, embedded in R^4.
    Sign fixed so that the first component of the support is positive.  Raises if degenerate."""
    idx = list(support)
    Hs = H[np.ix_(idx, idx)]
    E, V = np.linalg.eigh(Hs)
    if len(E) > 1 and E[1] - E[0] < 1e-9:
        raise ValueError('degenerate ground state')
    v = V[:, 0].copy()
    if v[0] < 0:
        v = -v
    psi = np.zeros(4)
    psi[idx] = v
    return psi


def spectrum(H, support=(0, 1, 2, 3)):
    idx = list(support)
    E, V = np.linalg.eigh(H[np.ix_(idx, idx)])
    Vf = np.zeros((4, len(idx)))
    Vf[idx, :] = V
    return E, Vf


def evolve(H, t):
    """exp(-i H t) by eigen-decomposition (exact to rounding)."""
    E, V = np.linalg.eigh(H)
    return (V * np.exp(-1j * E * t)) @ V.T


def spectral_weights(H, Aop=A1, support=(0, 1, 2, 3)):
    """omega_n = E_n - E_0 and w_n = |<n|A|vacuum>|^2 within the support."""
    E, V = spectrum(H, support)
    psi = V[:, 0] * np.sign(V[support[0], 0])
    w = np.array([(V[:, n] @ Aop @ psi) ** 2 for n in range(V.shape[1])])
    return E - E[0], w


# ----------------------------------------------------------------------------------------------
# the second-order step
# ----------------------------------------------------------------------------------------------
def coupling_pairs(H, unused=(), tol=1e-14):
    """Nonzero off-diagonal pairs (a, b), a < b, lexicographic in code order, unused code words skipped."""
    out = []
    for a in range(4):
        for b in range(a + 1, 4):
            if a in unused or b in unused:
                continue
            if abs(H[a, b]) > tol:
                out.append((a, b))
    return out


def step_factors(H, dt, unused=()):
    """The ordered factors of one second-order step, in order of application.

    Each factor is a dict: {'kind': 'diag', 'diag': array(4), 'time': s} meaning exp(-i diag(d) s), or
    {'kind': 'pair', 'a': a, 'b': b, 'h': H[a,b], 'time': s} meaning exp(-i h (|a><b| + |b><a|) s).
    D holds the whole diagonal of H (unused code words included; they never mix with used ones).
    """
    D = {'kind': 'diag', 'diag': np.array(np.diag(H), dtype=float)}
    Ms = [{'kind': 'pair', 'a': a, 'b': b, 'h': float(H[a, b])} for (a, b) in coupling_pairs(H, unused)]
    seq = [dict(D, time=dt / 2)]
    m = len(Ms)
    for k in range(m - 1):
        seq.append(dict(Ms[k], time=dt / 2))
    if m:
        seq.append(dict(Ms[m - 1], time=dt))
    for k in range(m - 2, -1, -1):
        seq.append(dict(Ms[k], time=dt / 2))
    seq.append(dict(D, time=dt / 2))
    return seq


def inverse_step_factors(H, dt, unused=()):
    """Factors of the inverse step: the step's factors in reverse order with negated times."""
    return [dict(f, time=-f['time']) for f in reversed(step_factors(H, dt, unused))]


def factor_generator(f):
    """Hermitian 4 x 4 generator G of a factor (the factor is exp(-i G time))."""
    if f['kind'] == 'diag':
        return np.diag(f['diag']).astype(float)
    G = np.zeros((4, 4))
    G[f['a'], f['b']] = G[f['b'], f['a']] = f['h']
    return G


def factor_unitary(f):
    return expm(-1j * factor_generator(f) * f['time'])


def product_of_factors(factors):
    U = np.eye(4, dtype=complex)
    for f in factors:
        U = factor_unitary(f) @ U
    return U


def step_unitary(H, dt, unused=()):
    return product_of_factors(step_factors(H, dt, unused))


def inverse_step_unitary(H, dt, unused=()):
    return product_of_factors(inverse_step_factors(H, dt, unused))


# ----------------------------------------------------------------------------------------------
# measurement helpers on exact states
# ----------------------------------------------------------------------------------------------
P_PLUS = (np.eye(4) + A1) / 2          # q1 = 0
P_MINUS = (np.eye(4) - A1) / 2         # q1 = 1


def expval(phi, O):
    return float(np.real(np.vdot(phi, O @ phi)))


def looked_readings(psi, U, Aop=A1):
    """Look at A (projective), apply U, read A again.  Returns first reading, second reading, correlation."""
    Pp, Pm = (np.eye(4) + Aop) / 2, (np.eye(4) - Aop) / 2
    first = second = corr = 0.0
    for a, P in ((1, Pp), (-1, Pm)):
        chi = U @ (P @ psi)
        p = float(np.real(np.vdot(P @ psi, P @ psi)))
        first += a * p
        for b, Q in ((1, Pp), (-1, Pm)):
            pq = float(np.real(np.vdot(Q @ chi, Q @ chi)))
            second += b * pq
            corr += a * b * pq
    return dict(first_reading=first, second_reading=second, correlation=corr)


def stage1_closed_forms(g2, t, twin=False):
    """C(t) = sum w cos(omega t), S(t) = sum w sin(omega t), mean of the second reading."""
    H = h1(g2, twin)
    sup = support(1, twin)
    om, w = spectral_weights(H, A1, sup)
    psi = ground_state(H, sup)
    meanA = expval(psi, A1)
    U = evolve(H, t)
    At = U.conj().T @ A1 @ U
    mean2 = 0.5 * meanA + 0.5 * float(np.real(np.vdot(psi, A1 @ At @ A1 @ psi)))
    return dict(C=float(np.sum(w * np.cos(om * t))), S=float(np.sum(w * np.sin(om * t))), mean2=mean2,
                meanA=meanA)


# ----------------------------------------------------------------------------------------------
# reference values for every arm, from the matrices alone (no circuits)
# ----------------------------------------------------------------------------------------------
def _steps(H, n, dt, unused=()):
    return np.linalg.matrix_power(step_unitary(H, dt, unused), n)


def _ref_steps(H, n, dt, unused=()):
    k = n // 2
    return np.linalg.matrix_power(inverse_step_unitary(H, dt, unused), k) @ \
        np.linalg.matrix_power(step_unitary(H, dt, unused), k)


def stage1_reference(arm, g2, param=None, twin=False):
    """Model-level values of an arm of Stage 1.  Keys: 'A' (the final reading <A>) and, for looked or
    recorded arms, 'first_reading', 'second_reading', 'correlation'.  Arms: L, Lrec, U, Ustep, Lstep,
    Lsteprec, refU, refL, refLrec, Kp, Km, Q, F, I, Z3L, Z3U (Z3 arms take twin=True automatically)."""
    if arm.startswith('Z3'):
        twin = True
        arm = arm[2:]
    H = h1(g2, twin)
    psi = ground_state(H, support(1, twin)).astype(complex)
    dt = STAGE1_DT
    if arm in ('L', 'Lrec'):
        r = looked_readings(psi, evolve(H, param))
        r['A'] = r['second_reading']
        return r
    if arm in ('Lstep', 'Lsteprec'):
        r = looked_readings(psi, _steps(H, param, dt))
        r['A'] = r['second_reading']
        return r
    if arm in ('refL', 'refLrec'):
        r = looked_readings(psi, _ref_steps(H, param, dt))
        r['A'] = r['second_reading']
        return r
    if arm == 'U':
        return dict(A=expval(psi, A1))
    if arm == 'Ustep':
        return dict(A=expval(_steps(H, param, dt) @ psi, A1))
    if arm == 'refU':
        return dict(A=expval(_ref_steps(H, param, dt) @ psi, A1))
    if arm == 'Kp':
        return dict(A=expval(evolve(H, param) @ (S_Q1 @ psi), A1))
    if arm == 'Km':
        return dict(A=expval(evolve(H, param) @ (SDG_Q1 @ psi), A1))
    if arm == 'Q':
        e0 = np.zeros(4, complex)
        e0[0] = 1
        return dict(A=expval(evolve(H, param) @ e0, A1))
    if arm == 'F':
        return dict(A=expval(evolve(H, param) @ (Z_Q1 @ psi), A1))
    if arm == 'I':
        return dict(A=expval(evolve(H, param) @ psi, A1))
    raise KeyError(arm)


def stage2_plain(phi):
    p = np.abs(phi) ** 2
    keep = 1.0 - p[2]
    return dict(P1=float(p[0] / keep), P2=float(p[1] / keep), J=float(p[3] / keep), unused=float(p[2]))


def stage2_reference(arm, g2, param=None, twin=False):
    """Model-level values of an arm of Stage 2.  Plain readings: P1, P2, J (among runs not on the unused
    code word), unused; X readings: X = <X2>; T: p2_given_p1; M: X over all runs (0).  Arms: M, T,
    Nstepz, Nstepx, refNz, refNx, Gz, Gx, F, I, Z3Gz, Z3Gx, Z3T."""
    if arm.startswith('Z3'):
        twin = True
        arm = arm[2:]
    H = h2(g2, twin)
    psi = ground_state(H, STAGE2_SUPPORT).astype(complex)
    dt = STAGE2_DT
    if arm == 'Gz':
        return stage2_plain(psi)
    if arm == 'Gx':
        return dict(X=expval(psi, X2))
    if arm == 'Nstepz':
        return stage2_plain(_steps(H, param, dt, STAGE2_UNUSED) @ psi)
    if arm == 'Nstepx':
        return dict(X=expval(_steps(H, param, dt, STAGE2_UNUSED) @ psi, X2))
    if arm == 'refNz':
        return stage2_plain(_ref_steps(H, param, dt, STAGE2_UNUSED) @ psi)
    if arm == 'refNx':
        return dict(X=expval(_ref_steps(H, param, dt, STAGE2_UNUSED) @ psi, X2))
    if arm == 'F':
        return dict(X=expval(Z_Q0 @ psi, X2))
    if arm == 'I':
        return dict(X=expval(psi, X2))
    if arm == 'M':
        X = 0.0
        mids = {}
        for k, name in ((0, 'mid_P1'), (1, 'mid_P2'), (2, 'mid_unused'), (3, 'mid_J')):
            proj = np.zeros(4, complex)
            proj[k] = psi[k]
            X += expval(proj, X2)
            mids[name] = float(abs(psi[k]) ** 2)
        return dict(X=X, **mids)
    if arm == 'T':
        U = evolve(H, param)
        col = U[:, 0]                                   # the look found P1
        keep = 1.0 - abs(col[2]) ** 2
        return dict(p2_given_p1=float(abs(col[1]) ** 2 / keep), p1_given_p1=float(abs(col[0]) ** 2 / keep),
                    j_given_p1=float(abs(col[3]) ** 2 / keep), mid_P1=float(abs(psi[0]) ** 2))
    raise KeyError(arm)


def hopping_splitting(g2, twin=False):
    """Splitting between the two lowest states of the Stage 2 model (the hopping rate)."""
    E, _ = spectrum(h2(g2, twin), STAGE2_SUPPORT)
    return float(E[1] - E[0])


def first_frequency(g2, twin=False):
    """omega_1 of the Stage 1 model (2.396 at g2 = 1; Z3 twin 2.587)."""
    E, _ = spectrum(h1(g2, twin), support(1, twin))
    return float(E[1] - E[0])
