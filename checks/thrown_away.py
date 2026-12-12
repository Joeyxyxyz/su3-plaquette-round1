"""thrown_away.py -- what each cut-down model throws away, watched directly (SPEC amendment 10).

A reported check, not part of any rule.  numpy and scipy only; no qiskit, no network.  Every arm of the
package is a device test; this file only asks how much the small models used to predict the arms leave
out, and what guaranteed limits that gives.

Method
------
A cut-down model keeps a set K of electric-basis states (P = projector onto them, Q = 1 - P) and uses
H_K = P H P.  For a state psi in K, H psi = H_K psi + Q H psi.  The second part is exactly what the
cut-down discards for psi.  Its size

    rho(psi) = || Q H psi ||

needs only the matrix elements from K to the next shell of states (one more application of the
plaquette operators), not the solution of a larger model.

For psi an eigenvector of H_K with eigenvalue eta, (H - eta) psi = Q H psi, so rho is the residual norm.
Theorems used (H self-adjoint, psi normalised, eta = <psi, H psi>, rho = ||(H - eta) psi||):

  (W)  Weinstein / Krylov-Bogolyubov: H has an eigenvalue in [eta - rho, eta + rho].
  (KT) Kato-Temple: if (alpha, beta) is an open interval that contains eta and exactly one eigenvalue
       lambda of H (with any multiplicity), and rho^2 < (beta - eta)(eta - alpha), then
            eta - rho^2 / (beta - eta)  <=  lambda  <=  eta + rho^2 / (eta - alpha).
       For the lowest level take alpha = -infinity: if beta <= E_1 (the second exact level) and
       eta < beta, then  eta - rho^2/(beta - eta) <= E_0 <= eta  (the upper side is Rayleigh-Ritz).
       For the j-th level within a symmetry sector take alpha = the kept model's (j-1)-th Ritz value
       (an upper bound of E_{j-1} by min-max) and beta = a guaranteed lower bound of E_{j+1}; the level
       is identified only if [eta - rho, eta + rho] lies inside (alpha, beta) (then by (W) there is an
       eigenvalue there, and it can only be E_j).
  (DK) Davis-Kahan sin(theta) for one vector: if the rest of the spectrum lies at or above beta > eta,
       the angle theta between psi and the exact lowest eigenvector obeys sin(theta) <= rho / (beta - eta);
       so the share of the exact lowest state outside K is at most (rho / (beta - eta))^2.

Safe (under-estimated) distance beta.  Never taken from the larger model's own levels.  With P2 = all
states with at most k0 + 1 boxes per link (K uses at most k0) and R = the rest (infinitely many states):
    E_k(H) >= E_k(H_P2 (+) H_R) - ||B||,   B = the block of H between P2 and R   (Weyl),
    H_R >= min electric energy on R - (3 N_p / g2),  since tr U + tr U^dag <= 6 as an operator,
    so for every plaquette  -(tr U_p + tr U_p^dag)/(2 g2) >= -3/g2.
The minimum electric energy on R is taken over the stored states with k0 + 2 .. Lambda boxes and, for
states beyond the stored cutoff Lambda, from a Gauss-law lower bound (stated per case).  B only touches
states with k0 + 2 boxes, all stored when Lambda >= k0 + 2 (checked).  Within a symmetry sector the same
argument holds with every block restricted to the sector (the box projectors commute with the symmetry).

States that are not eigenstates (the state right after a look).  For such phi the useful number is
rho_out(s) = || Q H exp(-i H_K s) phi ||: by Duhamel's formula
    || exp(-i H t) phi - exp(-i H_K t) phi ||  <=  D(t) = integral_0^t rho_out(s) ds,
a guaranteed limit on how far the true evolution can leave the kept model's prediction (computed from
the kept model plus one shell; the integral is bounded above with the Lipschitz constant of rho_out).
A reading with ||O|| <= 1 can then differ by at most 2 D(t).

What this check cannot do: the bounds (W), (KT), (DK) concern energies and the lowest state of isolated
levels; D(t) bounds a reading only while it is small, and grows linearly.  Nothing here bounds a
correlation or a transfer rate by itself except through D(t) or through the level bounds of the two
levels whose difference sets the rate.

Usage:
    python -I -B checks/thrown_away.py            -> checks/thrown_away_output.json, _output.txt
    python -I -B checks/thrown_away.py --extract  -> (re)copies the stored matrices into
                                                     checks/thrown_away_data/ from the design work
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

import numpy as np
from scipy.linalg import eigh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, 'thrown_away_data')
MATH = os.path.dirname(os.path.dirname(ROOT))          # .../math
WORK = os.path.join(MATH, 'yang-mills', 'qpu-2026-12-01', 'work')

R2, R3 = 2.0 ** 0.5, 3.0 ** 0.5


def c2(p, q):
    return (p * p + q * q + p * q + 3 * p + 3 * q) / 3.0


def c2min(m):
    """smallest quadratic Casimir among irreps with exactly m boxes (p + q = m); C2 grows with m."""
    return min(c2(p, m - p) for p in range(m + 1))


# ======================================================================================================
# extraction of the stored matrices (run once with --extract; the results live in thrown_away_data/)
# ======================================================================================================
def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def _sparse(A, tol=1e-14):
    A = np.asarray(A)
    assert np.abs(A.imag).max() < 1e-12 if np.iscomplexobj(A) else True
    A = A.real if np.iscomplexobj(A) else A
    idx = np.argwhere(np.abs(A) > tol)
    return idx.astype(np.int32), A[tuple(idx.T)]


def extract():
    os.makedirs(DATA, exist_ok=True)
    note = {'purpose': 'copies of matrices from the design work used by checks/thrown_away.py; real parts '
                       'only (every imaginary part checked below 1e-12); ladder matrices stored sparse',
            'sources': {}}
    # (b) charged plaquette, case 2 (3 at corner A, 3bar at corner C)
    srcA = os.path.join(WORK, 'model-charges-one-plaquette', 'buildA_results.npz')
    srcA3 = os.path.join(WORK, 'model-charges-one-plaquette', 'buildA_L3_results.npz')
    a, a3 = np.load(srcA), np.load(srcA3)
    out = {}
    for L, src in ((1, a), (2, a), (3, a3)):
        M = src[f'c2_L{L}_M']
        assert np.abs(M.imag).max() < 1e-12
        out[f'L{L}_M'] = M.real
        out[f'L{L}_E'] = src[f'c2_L{L}_E']
        out[f'L{L}_labels'] = src[f'c2_L{L}_labels']
        out[f'L{L}_assign'] = src[f'c2_L{L}_assign']
    # the Lambda = 2 matrix of buildA_L3 (re-derived there) must have the spectrum of buildA's
    for g2 in (2.0, 1.5):
        h = lambda M, E: 0.5 * g2 * np.diag(E) - (M + M.T) / (2 * g2)
        d = np.abs(np.linalg.eigvalsh(h(a3['c2_L2_M'].real, a3['c2_L2_E']))
                   - np.linalg.eigvalsh(h(out['L2_M'], out['L2_E']))).max()
        assert d < 1e-12, d
    np.savez_compressed(os.path.join(DATA, 'charges_case2.npz'), **out)
    note['sources']['charges_case2.npz'] = dict(
        files={os.path.relpath(srcA, MATH): _sha(srcA), os.path.relpath(srcA3, MATH): _sha(srcA3)},
        content='case 2 (fixed 3 at corner A, 3bar at the opposite corner C) of buildA.py / buildA_L3.py: '
                'L1 (3 states) and L2 (9) from buildA_results.npz, L3 (18) from buildA_L3_results.npz; '
                'M = rephased tr U_p (real), E = sum over the four links of C2, labels = link irreps '
                '(AB, BC, CD, DA order as in su3core); H = (g2/2) diag(E) - (M + M^T)/(2 g2)')
    # (c) two-plaquette ladder, zero charge
    out = {}
    srcs = {}
    for L in (1, 2, 3, 4):
        src = os.path.join(WORK, 'model-chain-lambda2', f'build_L{L}_vac.npz')
        d = np.load(src)
        srcs[os.path.relpath(src, MATH)] = _sha(src)
        T = d['T']
        assert np.abs(T.imag).max() < 1e-12
        for p in range(T.shape[0]):
            i, v = _sparse(T[p])
            out[f'L{L}_T{p}_idx'], out[f'L{L}_T{p}_val'] = i, v
        out[f'L{L}_n'] = np.array(T.shape[1])
        out[f'L{L}_E'] = d['E']
        out[f'L{L}_R'] = d['R']
        out[f'L{L}_labels'] = d['labels']
        out[f'L{L}_links'] = d['links']
        if 'C' in d.files:
            for nm in ('C', 'Refl'):
                i, v = _sparse(d[nm])
                out[f'L{L}_{nm}_idx'], out[f'L{L}_{nm}_val'] = i, v
    np.savez_compressed(os.path.join(DATA, 'ladder_vac.npz'), **out)
    note['sources']['ladder_vac.npz'] = dict(
        files=srcs,
        content='two-plaquette ladder, zero charge, Lambda = 1, 2, 3, 4 (9, 54, 226, 773 states) of '
                'model-chain-lambda2/build.py and build_L4.py: T_p = tr U_p (p = 0: plaquette 1 with outer '
                'rung r0; p = 1: plaquette 2 with outer rung r2), stored sparse (idx, val); E = sum of C2 '
                'over the seven links; R = link irreps (p, q) in the order of links; C, Refl = charge '
                'conjugation and reflection (Lambda <= 3 only); H = (g2/2) diag(E) - sum_p (T_p + T_p^T)/(2 g2)')
    # (d) fixed octet charge
    src = os.path.join(WORK, 'model-octet-charge', 'buildA_results.npz')
    d = np.load(src)
    out = {}
    for L in (2, 5):
        for k in ('W', 'C', 'P'):
            assert np.abs(d[f'L{L}_{k}'].imag).max() < 1e-12
            out[f'L{L}_{k}'] = d[f'L{L}_{k}'].real
        out[f'L{L}_E'] = d[f'L{L}_E']
        out[f'L{L}_irreps'] = d[f'L{L}_irreps']
        out[f'L{L}_labels'] = d[f'L{L}_labels']
        out[f'L{L}_sector_m1m1'] = d[f'L{L}_sector_-1_-1']
    np.savez_compressed(os.path.join(DATA, 'octet_charge.npz'), **out)
    note['sources']['octet_charge.npz'] = dict(
        files={os.path.relpath(src, MATH): _sha(src)},
        content='fixed octet charge at corner A, method R of model-octet-charge/buildA.py, Lambda = 2 '
                '(6 states) and 5 (30 states): W = tr U + tr U^dag, E = sum of C2 over the four links, '
                'irreps = loop irrep (p, q), C and P symmetry matrices, sector_m1m1 = basis of the '
                '(C, P) = (-1, -1) sector (the sector of the lowest state; three states at Lambda = 2); '
                'H = (g2/2) diag(E) - W/(2 g2)')
    for fn in ('charges_case2.npz', 'ladder_vac.npz', 'octet_charge.npz'):
        note['sources'][fn]['sha256_of_copy'] = _sha(os.path.join(DATA, fn))
    with open(os.path.join(DATA, 'ORIGIN.json'), 'w') as f:
        json.dump(note, f, indent=1)
    print('extracted to', DATA)


# ======================================================================================================
# loading the copies
# ======================================================================================================
def _dense(d, key, n):
    A = np.zeros((n, n))
    i = d[f'{key}_idx']
    A[i[:, 0], i[:, 1]] = d[f'{key}_val']
    return A


def load_ladder(L):
    d = np.load(os.path.join(DATA, 'ladder_vac.npz'))
    n = int(d[f'L{L}_n'])
    T = [_dense(d, f'L{L}_T{p}', n) for p in range(2)]
    links = [str(x) for x in d[f'L{L}_links']]
    R = d[f'L{L}_R']
    M = dict(T=T, E=d[f'L{L}_E'], R=R, links=links, labels=[str(x) for x in d[f'L{L}_labels']], n=n,
             boxes=R.sum(axis=2).max(axis=1), Lam=L)
    i0, i2 = links.index('r0'), links.index('r2')
    M['e1'] = np.array([0.0 if tuple(r[i0]) == (0, 0) else 1.0 for r in R])
    M['e2'] = np.array([0.0 if tuple(r[i2]) == (0, 0) else 1.0 for r in R])
    if f'L{L}_C_idx' in d.files:
        M['C'] = _dense(d, f'L{L}_C', n)
        M['Refl'] = _dense(d, f'L{L}_Refl', n)
    return M


def ladder_H(M, g2):
    V = sum(T + T.T for T in M['T'])
    return 0.5 * g2 * np.diag(M['E']) - V / (2 * g2)


def ladder_beyond(m):
    """Gauss-law lower bound on sum of C2 for a ladder state with some link of >= m boxes.  Links b0, r0, t0
    (and b1, r2, t1) meet at corners of degree 2, so they carry one irrep (up to conjugation); if the
    middle rung r1 has >= m boxes, the bottom-middle vertex needs boxes(b0) + boxes(b1) >= m."""
    return min(3 * c2min(m), c2min(m) + 3 * c2min((m + 1) // 2))


def load_case2(L):
    d = np.load(os.path.join(DATA, 'charges_case2.npz'))
    A = d[f'L{L}_assign']
    return dict(M=d[f'L{L}_M'], E=d[f'L{L}_E'], labels=[str(x) for x in d[f'L{L}_labels']], assign=A,
                boxes=A.sum(axis=2).max(axis=1), Lam=L)


def case2_beyond(m):
    """links come in equal pairs (uncharged corners B, D); across the charged corners A, C the box counts of
    the two pairs differ by at most one."""
    return 2 * c2min(m) + 2 * c2min(m - 1)


def case2_reflection(C):
    """signed involution exchanging the two paths: link irreps (x, x, y, y) -> (conj y, conj y, conj x, conj x),
    signs fixed along the coupling graph and verified."""
    A = C['assign']
    key = {tuple(map(tuple, a)): i for i, a in enumerate(A)}
    cj = lambda r: (int(r[1]), int(r[0]))
    perm = np.array([key[(cj(a[2]), cj(a[3]), cj(a[0]), cj(a[1]))] for a in A])
    W = C['M'] + C['M'].T
    n = len(perm)
    s = np.zeros(n)
    s[0] = 1.0
    stack = [0]
    while stack:
        i = stack.pop()
        for j in np.nonzero(np.abs(W[i]) > 1e-12)[0]:
            r = W[i, j] / W[perm[i], perm[j]]
            assert abs(abs(r) - 1) < 1e-9
            sj = s[i] * np.sign(r)
            if s[j] == 0:
                s[j] = sj
                stack.append(j)
            else:
                assert s[j] == sj
    assert np.all(s != 0)
    S = np.zeros((n, n))
    S[perm, np.arange(n)] = s
    assert np.abs(S @ W @ S.T - W).max() < 1e-12 and np.abs(S @ np.diag(C['E']) @ S.T - np.diag(C['E'])).max() < 1e-12
    if np.abs(S @ S - np.eye(n)).max() > 1e-12:
        raise AssertionError('reflection is not an involution with these signs')
    return S


def load_octet(L):
    d = np.load(os.path.join(DATA, 'octet_charge.npz'))
    irr = d[f'L{L}_irreps']
    return dict(W=d[f'L{L}_W'], E=d[f'L{L}_E'], C=d[f'L{L}_C'], P=d[f'L{L}_P'], boxes=irr.sum(axis=1),
                labels=[str(x) for x in d[f'L{L}_labels']], Lam=L)


def octet_beyond(m):
    """the three uncharged corners have degree 2, so all four links carry the loop irrep."""
    return 4 * c2min(m)


# ======================================================================================================
# the empty plaquette in the character basis (as in the first version), and its flux-reversal-even sector
# ======================================================================================================
def character_full(g2, L):
    """first version, verbatim in substance: states (p, q) with p + q <= L; W = tr U + tr U^dag."""
    B = [(p, q) for p in range(L + 1) for q in range(L + 1 - p)]
    idx = {b: i for i, b in enumerate(B)}
    n = len(B)
    W = np.zeros((n, n))
    for (p, q), i in idx.items():
        for t in [(p + 1, q), (p - 1, q + 1), (p, q - 1), (p, q + 1), (p + 1, q - 1), (p - 1, q)]:
            if t in idx:
                W[idx[t], i] += 1
    return np.diag([2 * g2 * c2(p, q) for p, q in B]) - W / (2 * g2), B, idx, W


def first_version_table(Lbig=30):
    rows = []
    for keepL, name in ((1, '1,3,3bar'), (2, '1,3,3bar,6,6bar,8')):
        for g2 in (2.0, 1.5, 1.0, 0.75, 0.5):
            H, B, idx, _ = character_full(g2, Lbig)
            keep = [idx[b] for b in B if b[0] + b[1] <= keepL]
            Hk = H[np.ix_(keep, keep)]
            Ek, Vk = np.linalg.eigh(Hk)
            psi = np.zeros(len(B))
            psi[keep] = Vk[:, 0]
            rho = float(np.linalg.norm(H @ psi - Ek[0] * psi))
            E, V = np.linalg.eigh(H)
            spacing = E[1] - Ek[0]          # level spacing: the next level of the larger model minus the lowest kept
            rows.append(dict(kept=name, g2=g2, rho=rho, bound_first_version=float(rho * rho / spacing),
                             true_error=float(Ek[0] - E[0]), outside_share=float(1 - np.sum(V[keep, 0] ** 2))))
    return rows


def character_even(g2, L=30):
    """flux-reversal-even sector: |p,p> and (|p,q> + |q,p>)/sqrt2 for p > q.  Returns H, electric diag,
    boxes, triality-reading A (+1 triality 0, -1 otherwise), names."""
    H, B, idx, W = character_full(g2, L)
    cols, names, boxes, A = [], [], [], []
    for (p, q) in B:
        if p < q:
            continue
        v = np.zeros(len(B))
        if p == q:
            v[idx[(p, q)]] = 1.0
        else:
            v[idx[(p, q)]] = v[idx[(q, p)]] = 1 / R2
        cols.append(v)
        names.append({(0, 0): '1', (1, 0): '3s', (2, 0): '6s', (1, 1): '8'}.get((p, q), f'({p},{q})s'))
        boxes.append(p + q)
        A.append(1.0 if (p - q) % 3 == 0 else -1.0)
    S = np.array(cols).T
    He = S.T @ H @ S
    el = np.diag(S.T @ np.diag(np.diag(H)) @ S)
    assert np.abs(S.T @ np.diag(np.diag(H)) @ S - np.diag(el)).max() < 1e-12
    return He, el, np.array(boxes), np.array(A), names


# ======================================================================================================
# generic tools
# ======================================================================================================
def safe_lower_levels(H, el, boxes, k0, Lam, beyond_sumC2, g2, Np, nlev=3):
    """guaranteed lower bounds of the lowest nlev levels of the untruncated H (in the space spanned by the
    basis given), by the Weyl argument of the module docstring.  el = electric diagonal (in H units)."""
    assert Lam >= k0 + 2, 'stored model must hold the states with k0 + 2 boxes'
    P2 = np.nonzero(boxes <= k0 + 1)[0]
    R = np.nonzero(boxes >= k0 + 2)[0]
    nB = float(np.linalg.norm(H[np.ix_(R, P2)], 2)) if len(R) else 0.0
    eP = np.linalg.eigvalsh(H[np.ix_(P2, P2)])
    minR = min(float(el[R].min()) if len(R) else np.inf, 0.5 * g2 * beyond_sumC2(Lam + 1))
    lamR = minR - 3.0 * Np / g2
    union = np.sort(np.concatenate([eP, np.full(nlev, lamR)]))
    return [float(u - nB) for u in union[:nlev]], dict(norm_B=nB, lambda_R_lower=lamR, n_P2=len(P2))


def kato_temple(eta, rho, alpha, beta):
    """returns (lower, upper, ok) for the eigenvalue isolated in (alpha, beta); alpha may be -inf."""
    if not (alpha < eta < beta):
        return None, None, False
    if np.isfinite(alpha) and not (rho * rho < (beta - eta) * (eta - alpha)):
        return None, None, False
    lo = eta - rho * rho / (beta - eta)
    up = eta + (rho * rho / (eta - alpha) if np.isfinite(alpha) else 0.0)
    return lo, min(up, eta), True


def level_analysis(H, el, boxes, k0, Lam, beyond, g2, Np, j=0, true_levels=None, true_vec=None, lows=None):
    """j-th kept level of the space given (sector or whole).  Returns rho, both limits, true error."""
    K = np.nonzero(boxes <= k0)[0]
    Q = np.nonzero(boxes > k0)[0]
    ek, vk = np.linalg.eigh(H[np.ix_(K, K)])
    eta = float(ek[j])
    psi = np.zeros(len(boxes))
    psi[K] = vk[:, j]
    r = H @ psi - eta * psi
    rho = float(np.linalg.norm(r[Q]))
    assert np.linalg.norm(r[K]) < 1e-10 * max(1.0, abs(eta))
    if lows is None:
        lows, info = safe_lower_levels(H, el, boxes, k0, Lam, beyond, g2, Np, nlev=j + 2)
    else:                                   # guaranteed lower bounds computed from a larger stored model
        lows, info = lows
    beta = lows[j + 1]
    alpha = float(ek[j - 1]) if j > 0 else -np.inf
    weinstein_identified = bool(eta + rho < beta and (j == 0 or eta - rho > alpha))
    lo, up, ok = kato_temple(eta, rho, alpha, beta)
    if j > 0:
        ok = ok and weinstein_identified
    out = dict(g2=g2, j=j, eta=eta, rho=rho, safe_beta=beta, safe_distance=float(beta - eta),
               weinstein_limit=rho if weinstein_identified else None,
               kato_temple_limit=float(eta - lo) if ok else None,
               davis_kahan_outside_share_limit=float((rho / (beta - eta)) ** 2) if (j == 0 and beta > eta) else None,
               weyl_info=info)
    if true_levels is not None:
        out['true_level'] = float(true_levels[j])
        out['true_error'] = float(eta - true_levels[j])
        out['true_distance'] = float(true_levels[j + 1] - eta) if len(true_levels) > j + 1 else None
    if true_vec is not None:
        out['true_outside_share'] = float(np.sum(true_vec[Q] ** 2))
    return out, psi


def duhamel(H, K, phi_K, times, h=0.01):
    """rho_out(s) = ||Q H exp(-i H_K s) phi|| on [0, max(times)], and a guaranteed upper bound of its
    integral D(t) (trapezoid plus the Lipschitz term L h / 2 on every interval)."""
    n = H.shape[0]
    Q = np.setdiff1d(np.arange(n), K)
    HK = H[np.ix_(K, K)]
    ek, vk = np.linalg.eigh(HK)
    BQK = H[np.ix_(Q, K)]
    c = 0.5 * (ek[0] + ek[-1])
    Lc = float(np.linalg.norm(BQK, 2) * max(abs(ek[0] - c), abs(ek[-1] - c)))
    tmax = max(times)
    s = np.arange(0.0, tmax + h / 2, h)
    a = vk.T @ phi_K
    St = (np.exp(-1j * np.outer(s, ek)) * a[None, :]) @ vk.T
    ro = np.linalg.norm(St @ BQK.T, axis=1)
    inc = h * (0.5 * (ro[1:] + ro[:-1]) + 0.5 * Lc * h)
    D = np.concatenate([[0.0], np.cumsum(inc)])
    Dt = [float(np.interp(t, s, D)) + Lc * h * h for t in times]
    return dict(rho_out0=float(ro[0]), rho_out_max=float(ro.max()), D=Dt, lipschitz=Lc), (s, ro)


def evolve_eig(e, v, phi, times):
    a = v.T @ phi
    return (np.exp(-1j * np.outer(times, e)) * a[None, :]) @ v.T


# ======================================================================================================
# (a) Stage 1: the empty plaquette
# ======================================================================================================
STAGE1_T = (0.5, 1.0, 1.25, 2.0, 3.0, 7.0)


def case_a(g2s=(1.0, 1.5)):
    rows, post, models_check = [], [], {}
    for g2 in g2s:
        H, el, boxes, A, names = character_even(g2)
        E, V = np.linalg.eigh(H)
        if V[0, 0] < 0:
            V[:, 0] *= -1
        for k0, nm in ((2, '1,8,3s,6s (Stage 1, 4 states)'), (1, '1,3s (= 1,3,3bar, 3 states)')):
            r, psi = level_analysis(H, el, boxes, k0, 30, lambda m: 4 * c2min(m), g2, 1, 0, E, V[:, 0])
            r['kept'] = nm
            rows.append(r)
            if k0 == 2:
                K = np.nonzero(boxes <= 2)[0]
                # the kept block must be the package's H1 (code order 1, 8, 3s, 6s)
                order = [names.index(x) for x in ('1', '8', '3s', '6s')]
                models_check[str(g2)] = float(np.abs(H[np.ix_(order, order)] - h1_package(g2)).max())
            # the state right after a look that finds A = +1 or A = -1, then the kept and the larger evolution
            K = np.nonzero(boxes <= k0)[0]
            if psi[K][0] < 0:
                psi = -psi
            for a_val in (+1.0, -1.0):
                proj = (A == a_val).astype(float)
                phi = proj * psi
                p_b = float(phi @ phi)
                phi = phi / np.sqrt(p_b)
                dd, _ = duhamel(H, K, phi[K], STAGE1_T)
                ek, vk = np.linalg.eigh(H[np.ix_(K, K)])
                yk = evolve_eig(ek, vk, phi[K], STAGE1_T)
                y = np.zeros((len(STAGE1_T), len(boxes)), complex)
                y[:, K] = yk
                x = evolve_eig(E, V, phi, STAGE1_T)
                dev = np.linalg.norm(x - y, axis=1)
                outw = np.sum(np.abs(x[:, np.setdiff1d(np.arange(len(boxes)), K)]) ** 2, axis=1)
                Ak = np.real(np.sum(np.abs(y) ** 2 * A[None, :], axis=1))
                Ab = np.real(np.sum(np.abs(x) ** 2 * A[None, :], axis=1))
                post.append(dict(g2=g2, kept=nm, look='A = %+d' % a_val, chance_of_this_look=p_b,
                                 rho_out0=dd['rho_out0'], rho_out_max=dd['rho_out_max'], times=list(STAGE1_T),
                                 duhamel_limit=dd['D'], true_state_deviation=dev.tolist(),
                                 true_weight_outside=outw.tolist(), A_kept=Ak.tolist(), A_larger=Ab.tolist(),
                                 reading_limit=[min(2.0, 2 * x_) for x_ in dd['D']],
                                 reading_true_error=np.abs(Ak - Ab).tolist()))
    return rows, post, models_check


def h1_package(g2):
    sys.path.insert(0, os.path.join(ROOT, 'code'))
    try:
        import su3models
    finally:
        sys.path.pop(0)
    return su3models.h1(g2)


def h2_package(g2):
    sys.path.insert(0, os.path.join(ROOT, 'code'))
    try:
        import su3models
    finally:
        sys.path.pop(0)
    return su3models.h2(g2)


# ======================================================================================================
# (b) Stage 2: fixed 3 and 3bar at opposite corners
# ======================================================================================================
STAGE2_T = {2.0: (5.0, 10.0, 15.0, 20.0), 1.5: (6.7, 10.3, 11.8, 18.1)}    # SPEC amendment 5


def sector_basis(S, el, boxes, parity):
    """orthonormal basis of the S = parity eigenspace in which every vector has one electric energy and
    one box count (S is a signed permutation/involution commuting with both)."""
    n = len(el)
    M = 1e3 * np.diag(boxes.astype(float)) + np.diag(el) + 0.01 * S
    w, v = np.linalg.eigh(M)
    sel = [k for k in range(n) if abs(v[:, k] @ S @ v[:, k] - parity) < 1e-8]
    B = v[:, sel]
    assert np.abs(B.T @ S @ B - parity * np.eye(len(sel))).max() < 1e-9
    return B


def case_b(g2s=(2.0, 1.5)):
    rows, post, split, checks = [], [], [], {}
    C1 = load_case2(1)
    for g2 in g2s:
        # the kept 3 x 3 block (P1, P2, J) against su3models.h2, up to the signs of the basis states
        H1k = 0.5 * g2 * np.diag(C1['E']) - (C1['M'] + C1['M'].T) / (2 * g2)
        Hp = h2_package(g2)[np.ix_([0, 1, 3], [0, 1, 3])]
        D = np.diag(np.sign(H1k[0, :] * Hp[0, :] + (np.arange(3) == 0)))
        checks[str(g2)] = float(np.abs(D @ H1k @ D - Hp).max())
    lows_store = {}
    for big in (3, 2):
        C = load_case2(big)
        S = case2_reflection(C)
        assert C['labels'][:2] == ['(1,1,3b,3b)', '(3,3,1,1)']
        for g2 in g2s:
            H = 0.5 * g2 * np.diag(C['E']) - (C['M'] + C['M'].T) / (2 * g2)
            el = 0.5 * g2 * C['E']
            E, V = np.linalg.eigh(H)
            secres = {}
            for par in (+1, -1):
                B = sector_basis(S, el, C['boxes'], par)
                Hs = B.T @ H @ B
                bs = np.array([int(C['boxes'][np.argmax(np.abs(B[:, k]))]) for k in range(B.shape[1])])
                assert all(len(set(C['boxes'][np.abs(B[:, k]) > 1e-9])) == 1 for k in range(B.shape[1]))
                els = np.diag(B.T @ np.diag(el) @ B)
                Es, Vs = np.linalg.eigh(Hs)
                if big == 3:
                    lows_store[(g2, par)] = safe_lower_levels(Hs, els, bs, 1, 3, case2_beyond, g2, 1, nlev=2)
                r, _ = level_analysis(Hs, els, bs, 1, big, case2_beyond, g2, 1, 0, Es, Vs[:, 0],
                                      lows=lows_store[(g2, par)])
                r['kept'] = 'P1,P2,J (3 states)'
                r['larger_model_states'] = len(C['E'])
                r['sector'] = 'path-symmetric' if par > 0 else 'path-antisymmetric'
                secres[par] = r
                if par > 0:
                    rows.append(r)
            # the two lowest levels set the hopping between the paths: splitting and its guaranteed limits
            sp_k = secres[-1]['eta'] - secres[+1]['eta']
            sp_t = secres[-1]['true_level'] - secres[+1]['true_level']
            lo_m = secres[-1]['kato_temple_limit']
            lo_p = secres[+1]['kato_temple_limit']
            split.append(dict(g2=g2, larger_model_states=len(C['E']), splitting_kept=sp_k, splitting_larger=sp_t,
                              limit_minus=lo_m, limit_plus=lo_p,
                              guaranteed_interval=[sp_k - lo_m, sp_k + lo_p] if lo_m is not None and lo_p is not None else None,
                              rho_sym=secres[+1]['rho'], rho_anti=secres[-1]['rho']))
            # after a which-path look that finds P1
            K = np.nonzero(C['boxes'] <= 1)[0]
            phi = np.zeros(len(C['E']))
            phi[0] = 1.0
            ts = STAGE2_T[g2]
            dd, _ = duhamel(H, K, phi[K], ts)
            ek, vk = np.linalg.eigh(H[np.ix_(K, K)])
            y = np.zeros((len(ts), len(C['E'])), complex)
            y[:, K] = evolve_eig(ek, vk, phi[K], ts)
            x = evolve_eig(E, V, phi, ts)
            Qi = np.setdiff1d(np.arange(len(C['E'])), K)
            pk, pb = np.abs(y[:, 1]) ** 2, np.abs(x[:, 1]) ** 2
            post.append(dict(g2=g2, larger_model_states=len(C['E']), look='finds P1', rho_out0=dd['rho_out0'],
                             rho_out_max=dd['rho_out_max'], times=list(ts), duhamel_limit=dd['D'],
                             true_state_deviation=np.linalg.norm(x - y, axis=1).tolist(),
                             true_weight_outside=np.sum(np.abs(x[:, Qi]) ** 2, axis=1).tolist(),
                             P2_kept=pk.tolist(), P2_larger=pb.tolist(),
                             reading_limit=[min(1.0, 2 * x_) for x_ in dd['D']],
                             reading_true_error=np.abs(pk - pb).tolist()))
    return rows, post, split, checks


# ======================================================================================================
# (d) fixed octet charge
# ======================================================================================================
def case_d(g2s=(2.0, 1.5)):
    rows = []
    O = load_octet(5)
    d = np.load(os.path.join(DATA, 'octet_charge.npz'))
    B = d['L5_sector_m1m1']
    assert np.abs(B.T @ B - np.eye(B.shape[1])).max() < 1e-12
    assert np.abs(O['C'] @ B + B).max() < 1e-12 and np.abs(O['P'] @ B + B).max() < 1e-12
    bs = []
    for k in range(B.shape[1]):
        sup = np.nonzero(np.abs(B[:, k]) > 1e-12)[0]
        assert len(set(O['boxes'][sup])) == 1 and len(set(np.round(O['E'][sup], 9))) == 1
        bs.append(int(O['boxes'][sup[0]]))
    bs = np.array(bs)
    for g2 in g2s:
        H = 0.5 * g2 * np.diag(O['E']) - O['W'] / (2 * g2)
        Hs = B.T @ H @ B
        els = np.diag(B.T @ np.diag(0.5 * g2 * O['E']) @ B)
        Es, Vs = np.linalg.eigh(Hs)
        # the lowest state of the whole octet sector lies in this (C, P) sector (checked)
        assert abs(Es[0] - np.linalg.eigvalsh(H)[0]) < 1e-10
        r, _ = level_analysis(Hs, els, bs, 2, 5, octet_beyond, g2, 1, 0, Es, Vs[:, 0])
        r['kept'] = '3s,6s,8 of the (C,P) = (-1,-1) sector (3 states)'
        r['larger_model_states'] = int(B.shape[1])
        rows.append(r)
    return rows


# ======================================================================================================
# (c) two plaquettes: vacuum, the look at plaquette 1, and "would it have warned us"
# ======================================================================================================
LADDER_T = np.round(np.arange(0.0, 20.0001, 0.05), 4)


def ladder_reading_after_look(H, e, v, psi, Mod, Kmask, times):
    """non-selective look at plaquette 1 (A_1 = 1 - 2 e_1) in state psi, then evolution with (e, v)
    (eigen-decomposition of the Hamiltonian used); returns dA1(t), dA2(t) and the branch states."""
    A1, A2 = 1 - 2 * Mod['e1'], 1 - 2 * Mod['e2']
    p = psi ** 2
    tot = np.zeros((2, len(times)))
    for proj in (1 - Mod['e1'], Mod['e1']):
        St = evolve_eig(e, v, proj * psi, times)
        Pt = np.abs(St) ** 2
        tot[0] += Pt @ A1
        tot[1] += Pt @ A2
    return tot - np.array([p @ A1, p @ A2])[:, None]


def case_c(g2s=(2.0, 1.5, 1.0)):
    ground, post, dA = [], [], []
    mods = {L: load_ladder(L) for L in (2, 3, 4)}
    for g2 in g2s:
        M4 = mods[4]
        lows4 = safe_lower_levels(ladder_H(M4, g2), 0.5 * g2 * M4['E'], M4['boxes'], 1, 4, ladder_beyond, g2, 2, nlev=2)
        for L in (2, 3, 4):
            M = mods[L]
            H = ladder_H(M, g2)
            el = 0.5 * g2 * M['E']
            E, V = np.linalg.eigh(H)
            r, psi = level_analysis(H, el, M['boxes'], 1, L, ladder_beyond, g2, 2, 0, E, V[:, 0], lows=lows4)
            r['kept'] = 'links in 1,3,3bar (9 states)'
            r['larger_model_states'] = M['n']
            ground.append(r)
            if L != 4:
                continue
            K = np.nonzero(M['boxes'] <= 1)[0]
            if psi[K][0] < 0:
                psi = -psi
            phi0 = V[:, 0] * np.sign(V[:, 0] @ psi)
            # after a look at plaquette 1: the two branches
            for a_val, proj in ((+1, 1 - M['e1']), (-1, M['e1'])):
                phi = proj * psi
                pb = float(phi @ phi)
                phi = phi / np.sqrt(pb)
                ts = (1.0, 2.0, 5.0, 10.0, 20.0)
                dd, _ = duhamel(H, K, phi[K], ts, h=0.01)
                ek, vk = np.linalg.eigh(H[np.ix_(K, K)])
                y = np.zeros((len(ts), M['n']), complex)
                y[:, K] = evolve_eig(ek, vk, phi[K], ts)
                x = evolve_eig(E, V, phi, ts)
                Qi = np.setdiff1d(np.arange(M['n']), K)
                post.append(dict(g2=g2, look='plaquette 1 reads A1 = %+d' % a_val, chance_of_this_look=pb,
                                 rho_out0=dd['rho_out0'], rho_out_max=dd['rho_out_max'], times=list(ts),
                                 duhamel_limit=dd['D'], true_state_deviation=np.linalg.norm(x - y, axis=1).tolist(),
                                 true_weight_outside=np.sum(np.abs(x[:, Qi]) ** 2, axis=1).tolist()))
            # dA1, dA2 after a non-selective look: kept model vs Lambda = 4, and the guaranteed limit
            ek, vk = np.linalg.eigh(H[np.ix_(K, K)])
            ekf = ek
            vkf = np.zeros((M['n'], len(K)))
            vkf[K, :] = vk
            dk = ladder_reading_after_look(H, ekf, vkf, psi, M, K, LADDER_T)
            db = ladder_reading_after_look(H, E, V, phi0, M, K, LADDER_T)
            # limit: ||phi0 - psi|| <= sqrt2 * sin(theta) <= sqrt2 * rho / (beta - eta)  (Davis-Kahan)
            dist = r['safe_distance']
            dnorm = R2 * r['rho'] / dist if dist > r['rho'] else 2.0
            lim = np.zeros(len(LADDER_T))
            for proj in (1 - M['e1'], M['e1']):
                nb = float(np.linalg.norm(proj * psi))
                _, (s, ro) = duhamel(H, K, (proj * psi)[K] / nb, (LADDER_T[-1],), h=0.01)
                Lc = duhamel(H, K, (proj * psi)[K] / nb, (0.1,), h=0.01)[0]['lipschitz']
                D = np.concatenate([[0.0], np.cumsum(0.01 * (0.5 * (ro[1:] + ro[:-1]) + 0.5 * Lc * 0.01))])
                Dt = np.interp(LADDER_T, s, D) + Lc * 1e-4
                eb = dnorm + Dt * nb                    # ||x_b - y_b||
                lim += eb * (2 * nb + eb)
            lim += 2 * dnorm                            # the reading of the undisturbed vacuum
            lim = np.minimum(lim, 4.0)
            for j, nm in ((0, 'dA1'), (1, 'dA2')):
                sel = LADDER_T > 0
                ratio_t = LADDER_T[sel][np.argmax(lim[sel] >= np.abs(dk[j][sel]))] if np.any(lim[sel] >= np.abs(dk[j][sel])) else None
                dA.append(dict(g2=g2, reading=nm, kept_absmax=float(np.abs(dk[j]).max()),
                               larger_absmax=float(np.abs(db[j]).max()),
                               true_error_max=float(np.abs(dk[j] - db[j]).max()),
                               limit_at_t=[float(np.interp(t, LADDER_T, lim)) for t in (0.5, 1.0, 2.0, 5.0, 20.0)],
                               earliest_t_where_limit_exceeds_kept_signal=None if ratio_t is None else float(ratio_t),
                               limit_ge_true_error_everywhere=bool(np.all(lim + 1e-12 >= np.abs(dk[j] - db[j])))))
    return ground, post, dA


def second_order_split(Hel_units, Wm, S, K, shell, E0):
    """effective coupling among the states S (degenerate electric energy E0, units: sum of C2) at second
    order in the plaquette term: sum_m W_am W_mb / (E0 - E_m), split by where the intermediate m lies:
    kept states outside S, or the discarded shell (one more application of the plaquette operators).
    Physical value = (first order -W_ab/(2 g2)) + (this) / (2 g2^3)."""
    def part(mid):
        mid = list(mid)
        if not mid:
            return np.zeros((len(S), len(S)))
        A = Wm[np.ix_(mid, S)]
        return A.T @ np.diag(1.0 / (E0 - Hel_units[mid])) @ A
    rest = [i for i in K if i not in S]
    return Wm[np.ix_(S, S)], part(rest), part(shell)


def stage2_hop_check(g2s=(2.0, 1.5)):
    """the same one-shell second-order bookkeeping for Stage 2's path hopping P1 <-> P2 (for comparison)."""
    C = load_case2(3)
    Wm = C['M'] + C['M'].T
    K = list(np.nonzero(C['boxes'] <= 1)[0])
    S = [0, 1]                                     # P1, P2
    shell = [i for i in range(len(C['E'])) if i not in K and np.any(np.abs(Wm[i, K]) > 1e-12)]
    first, kept2, disc2 = second_order_split(C['E'], Wm, S, K, shell, C['E'][0])
    rows = []
    for g2 in g2s:
        hop1 = -first[0, 1] / (2 * g2)
        hk = kept2[0, 1] / (2 * g2 ** 3)
        hd = disc2[0, 1] / (2 * g2 ** 3)
        dk = (kept2[0, 0]) / (2 * g2 ** 3)
        rows.append(dict(g2=g2, hop_first_order=float(hop1), hop_second_order_through_kept=float(hk),
                         hop_second_order_through_discarded=float(hd),
                         splitting_second_order_kept_only=float(-2 * (hop1 + hk)),
                         splitting_second_order_with_discarded=float(-2 * (hop1 + hk + hd)),
                         discarded_share_of_hop=float(hd / (hop1 + hk))))
    return dict(rows=rows, shell_states=[C['labels'][i] for i in shell])


def warning_analysis(g2s=(2.0, 1.5, 1.0)):
    """the question: would watching the thrown-away part have warned that the 9-state two-plaquette model
    gets the passing of a disturbance to the neighbour wrong?"""
    out = {}
    M = load_ladder(4)
    K = np.nonzero(M['boxes'] <= 1)[0]
    Q = np.nonzero(M['boxes'] > 1)[0]
    Tp = M['T']
    lab = M['labels']
    one = lambda s: next(i for i in K if lab[i] == s)
    states = {
        'loop 3 on plaquette 1 (plaquette 2 empty)': one('b0=3 b1=1 r0=3b r1=3 r2=1 t0=3b t1=1'),
        'loop 3 on plaquette 2 (plaquette 1 empty)': one('b0=1 b1=3 r0=1 r1=3b r2=3 t0=1 t1=3b'),
        'both plaquettes, shared rung empty (outer loop)': one('b0=3 b1=3 r0=3b r1=1 r2=3 t0=3b t1=3b'),
        'both plaquettes, shared rung 3bar': one('b0=3 b1=3b r0=3b r1=3b r2=3b t0=3b t1=3'),
    }
    per_state = {}
    for nm, i in states.items():
        e = np.zeros(M['n'])
        e[i] = 1.0
        row = {}
        for p in (0, 1):
            w = (Tp[p] + Tp[p].T) @ e
            tot = float(w @ w)
            kept = float(w[K] @ w[K])
            row[f'plaquette {p + 1} operator'] = dict(weight_total=tot, kept_share=kept / tot if tot else None,
                                                     discarded_share=(tot - kept) / tot if tot else None)
        Vt = sum(T + T.T for T in Tp) @ e
        row['rho_at_g2'] = {str(g2): float(np.linalg.norm(Vt[Q]) / (2 * g2)) for g2 in g2s}
        per_state[nm] = row
    out['ladder_states'] = per_state
    # the one-plaquette model: the loop |3>, kept {1,3,3bar} and kept {1,3,3bar,6,6bar,8}
    H, B, idx, W = character_full(1.0, 30)
    e = np.zeros(len(B))
    e[idx[(1, 0)]] = 1.0
    w = W @ e
    one_p = {}
    for kl in (1, 2):
        keep = [idx[b] for b in B if b[0] + b[1] <= kl]
        one_p['kept up to %d boxes' % kl] = dict(weight_total=float(w @ w), kept_share=float(w[keep] @ w[keep] / (w @ w)),
                                                 rho_at_g2={str(g2): float(np.sqrt(w @ w - w[keep] @ w[keep]) / (2 * g2)) for g2 in g2s})
    out['one_plaquette_loop_3'] = one_p
    # second-order passing of a loop from plaquette 1 to plaquette 2 (strong-coupling perturbation theory
    # around the electric energies): the 4 x 4 effective coupling among the single-loop states, split into
    # the part through kept intermediate states and the part through discarded ones
    single = [i for i in K if (M['e1'][i] + M['e2'][i]) == 1]
    E0 = M['E'][single[0]]
    assert np.allclose(M['E'][single], E0)
    Vm = sum(T + T.T for T in Tp)
    others = [i for i in range(M['n']) if i not in single]
    ok = [i for i in others if M['boxes'][i] <= 1]
    od = [i for i in others if M['boxes'][i] > 1]

    def heff(mid):
        A = Vm[np.ix_(mid, single)]
        return A.T @ np.diag(1.0 / (E0 - M['E'][mid])) @ A      # in units of (1/(2g2))^2 / (g2/2)
    Hk, Hd = heff(ok), heff(od)
    # transfer: coupling between plaquette-1 and plaquette-2 loops in the flux-reversal-even combinations
    # the stored C matrix is not available at Lambda = 4: the flux-reversal-even combinations are taken from
    # the explicit labels (loops 3 and 3bar on the same plaquette, equal signs; the sign is checked by the
    # agreement of the resulting splitting with the exact levels of the transfer_splitting block)
    names = [lab[i] for i in single]
    i1 = [k for k, i in enumerate(single) if M['e1'][i] == 1]
    i2 = [k for k, i in enumerate(single) if M['e2'][i] == 1]
    sub = lambda Hm: Hm[np.ix_(i2, i1)]
    ev = lambda Hm: float(np.sum(sub(Hm)) / 2.0)   # coupling of the flux-reversal-even combinations
    # E(reflection-odd) - E(reflection-even) = -2 x hop for these combinations (checked below against the exact
    # levels, and through the reflection's sign in c_sign_check); the first build stored +2 x hop under the name
    # splitting_* (the printed text was right); corrected in the second review round
    out['second_order_transfer_even'] = [dict(
        g2=g2, hop_through_kept=ev(Hk) / (2 * g2 ** 3), hop_through_discarded=ev(Hd) / (2 * g2 ** 3),
        hop_total=ev(Hk + Hd) / (2 * g2 ** 3), first_order_hop=0.0,
        kept_over_total=ev(Hk) / ev(Hk + Hd),
        splitting_kept_only=-2 * ev(Hk) / (2 * g2 ** 3), splitting_with_discarded=-2 * ev(Hk + Hd) / (2 * g2 ** 3))
        for g2 in g2s]
    # the charge-conjugation-odd half of an oriented loop (second review, finding 3): the combinations
    # (|3> - c |3bar>)/sqrt2 on each plaquette, with c and the reflection's sign s read from the stored C and
    # Refl of Lambda = 3 (c_sign_check), so that E(reflection-odd) - E(reflection-even) = -2 s x hop
    sc = c_sign_check(M, single, i1, i2)
    odd = lambda Hm: float(sc['odd2'] @ Hm @ sc['odd1'])
    sR = sc['refl_sign_odd']
    out['second_order_transfer_c_odd'] = [dict(
        g2=g2, hop_through_kept=odd(Hk) / (2 * g2 ** 3), hop_through_discarded=odd(Hd) / (2 * g2 ** 3),
        hop_total=odd(Hk + Hd) / (2 * g2 ** 3), first_order_hop=0.0,
        kept_over_total=odd(Hk) / odd(Hk + Hd), reflection_sign=sR,
        splitting_kept_only=-2 * sR * odd(Hk) / (2 * g2 ** 3),
        splitting_with_discarded=-2 * sR * odd(Hk + Hd) / (2 * g2 ** 3)) for g2 in g2s]
    out['c_sign_check'] = {k: v for k, v in sc.items() if k not in ('odd1', 'odd2')}
    out['stage2_for_comparison'] = stage2_hop_check()
    out['second_order_transfer'] = dict(
        units='sum of W W / (difference of sum of C2); physical value = this / (2 g2^3)',
        single_loop_states=names,
        plaquette1_to_plaquette2_through_kept=sub(Hk).tolist(),
        plaquette1_to_plaquette2_through_discarded=sub(Hd).tolist(),
        plaquette1_to_plaquette2_total=sub(Hk + Hd).tolist(),
        diagonal_through_kept=np.diag(Hk).tolist(), diagonal_through_discarded=np.diag(Hd).tolist())
    # transfer splitting from the exact levels: kept model vs Lambda = 3, with guaranteed limits (sectors),
    # for the charge-conjugation-even and (second review, finding 3) the charge-conjugation-odd half; and the
    # same splitting of the Lambda = 2 model (54 states) alone, whose levels the guaranteed lower bounds need
    M3 = load_ladder(3)
    for cv, key in ((1, 'transfer_splitting'), (-1, 'transfer_splitting_c_odd')):
        out[key] = transfer_splitting(M3, cv, g2s)
    return out


def c_sign_check(M4, single, i1, i2):
    """The charge-conjugation and reflection signs of the single-loop states, read from Lambda = 3's stored C and
    Refl (Lambda = 4 stores none), mapped to Lambda = 4 by label.  On plaquette p the loops 3 and 3bar are e_a, e_b
    with C e_a = c_p e_b; the C-even combination is (e_a + c_p e_b)/sqrt2 and the C-odd one (e_a - c_p e_b)/sqrt2.
    Refl maps the combination on plaquette 1 to s times the one on plaquette 2.  Returns c_p, s for both halves and
    the C-odd vectors in Lambda = 4's single-loop coordinates (odd1, odd2)."""
    M3 = load_ladder(3)
    lab3 = {l: i for i, l in enumerate(M3['labels'])}
    lab4 = M4['labels']
    idx3 = [lab3[lab4[single[k]]] for k in range(len(single))]
    C, Rf = M3['C'], M3['Refl']
    out = {}
    vecs = {}
    for pl, ii in (('1', i1), ('2', i2)):
        a, b = idx3[ii[0]], idx3[ii[1]]
        c = float(C[b, a])
        assert abs(abs(c) - 1) < 1e-12 and abs(C[a, a]) < 1e-12, (pl, c)
        c = float(np.sign(c))
        out['c_plaquette' + pl] = c
        for half, sg in (('even', +1), ('odd', -1)):
            v = np.zeros(len(single))
            v[ii[0]], v[ii[1]] = 1 / R2, sg * c / R2
            vecs[(half, pl)] = v
    # the reflection sign of each half, from Refl on the Lambda = 3 vectors
    for half in ('even', 'odd'):
        v1, v2 = np.zeros(M3['n']), np.zeros(M3['n'])
        for k in range(len(single)):
            v1[idx3[k]] += vecs[(half, '1')][k]
            v2[idx3[k]] += vecs[(half, '2')][k]
        assert abs(C @ v1 - (1 if half == 'even' else -1) * v1).max() < 1e-12
        sR = float(v2 @ Rf @ v1)
        assert abs(abs(sR) - 1) < 1e-12 and np.abs(Rf @ v1 - sR * v2).max() < 1e-12, (half, sR)
        out['refl_sign_' + half] = float(np.sign(sR))
    # the even combinations used above (equal signs, sum of the 2 x 2 block / 2) are these, with s = +1
    assert out['c_plaquette1'] == out['c_plaquette2'] == 1.0 and out['refl_sign_even'] == 1.0, out
    out['odd1'] = vecs[('odd', '1')]
    out['odd2'] = vecs[('odd', '2')]
    return out


def transfer_splitting(M3, cv, g2s):
    """Splitting of the two single-loop levels of the charge-conjugation sector cv (reflection-odd minus -even):
    the 9-state cut-down, the Lambda = 2 model (54 states, the box <= 2 block of Lambda = 3), Lambda = 3, and the
    guaranteed interval from the Kato-Temple limits of both levels (lower bounds of the next levels from the Weyl
    argument, which uses the Lambda = 2 block's levels).  The time a loop takes to pass to the neighbouring
    plaquette, pi / |splitting| (time units of H), is given for the kept model and for Lambda = 3."""
    Csec, Rsec = M3['C'], M3['Refl']
    tr = []
    for g2 in g2s:
        H = ladder_H(M3, g2)
        el = 0.5 * g2 * M3['E']
        res, lam2 = {}, {}
        for rv in (1, -1):
            Mx = 1e3 * np.diag(M3['boxes'].astype(float)) + np.diag(M3['E']) + 0.01 * Csec + 0.0037 * Rsec
            w_, v_ = np.linalg.eigh(Mx)
            sel = [k for k in range(M3['n']) if abs(v_[:, k] @ Csec @ v_[:, k] - cv) < 1e-8
                   and abs(v_[:, k] @ Rsec @ v_[:, k] - rv) < 1e-8]
            Bs = v_[:, sel]
            assert np.abs(Bs.T @ Csec @ Bs - cv * np.eye(len(sel))).max() < 1e-8
            assert np.abs(Bs.T @ Rsec @ Bs - rv * np.eye(len(sel))).max() < 1e-8
            bs = np.array([int(M3['boxes'][np.argmax(np.abs(Bs[:, k]))]) for k in range(len(sel))])
            assert np.all([len(set(M3['boxes'][np.abs(Bs[:, k]) > 1e-9])) == 1 for k in range(len(sel))])
            Hs = Bs.T @ H @ Bs
            els = np.diag(Bs.T @ np.diag(el) @ Bs)
            Es, Vs = np.linalg.eigh(Hs)
            Ks = np.nonzero(bs <= 1)[0]
            ek, vk = np.linalg.eigh(Hs[np.ix_(Ks, Ks)])
            # the kept level that carries the single loops
            e1s = np.diag(Bs.T @ np.diag(M3['e1'] + M3['e2']) @ Bs)
            wsingle = [float(np.sum(vk[:, j] ** 2 * (np.abs(e1s[Ks] - 1) < 1e-9))) for j in range(len(Ks))]
            j = int(np.argmax(wsingle))
            r, _ = level_analysis(Hs, els, bs, 1, 3, ladder_beyond, g2, 2, j, Es, None)
            r['single_loop_weight'] = wsingle[j]
            res[rv] = r
            # the Lambda = 2 model alone (boxes <= 2): its level with the most weight on the kept level's state
            K2 = np.nonzero(bs <= 2)[0]
            e2, v2 = np.linalg.eigh(Hs[np.ix_(K2, K2)])
            x = np.zeros(len(K2))
            x[np.searchsorted(K2, Ks)] = vk[:, j]
            lam2[rv] = float(e2[int(np.argmax((v2.T @ x) ** 2))])
        a, b = res[1], res[-1]
        sk = b['eta'] - a['eta']
        st = b['true_level'] - a['true_level']
        la, lb = a['kato_temple_limit'], b['kato_temple_limit']
        tr.append(dict(g2=g2, charge_conjugation=cv,
                       levels='single-loop levels, charge-conjugation-%s, reflection-even (j=%d) and -odd (j=%d)'
                       % ('even' if cv > 0 else 'odd', a['j'], b['j']), splitting_kept=sk, splitting_lambda2=
                       lam2[-1] - lam2[1], splitting_lambda3=st,
                       levels_in_the_wrong_order=bool(sk * st < 0), kept_over_lambda3=sk / st,
                       passing_time_kept=float(np.pi / abs(sk)), passing_time_lambda3=float(np.pi / abs(st)),
                       rho_even=a['rho'], rho_odd=b['rho'], limit_even=la, limit_odd=lb,
                       weinstein_even=a['weinstein_limit'], weinstein_odd=b['weinstein_limit'],
                       guaranteed_interval=[sk - lb, sk + la] if (la is not None and lb is not None) else None,
                       detail_even=a, detail_odd=b))
    return tr




# ======================================================================================================
# main
# ======================================================================================================
def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, float) and not np.isfinite(o):
        return str(o)
    return o


def main(write=True, verbose=True):
    rep = dict(note='Amendment 10 check: what each cut-down model discards.  Reported only, not part of any rule.  '
                    'Every arm is a device test.')
    rep['first_version_reproduction'] = first_version_table()
    rep['a_rows'], rep['a_post_look'], rep['a_kept_block_vs_su3models_h1'] = case_a()
    rep['b_rows'], rep['b_post_look'], rep['b_path_splitting'], rep['b_kept_block_vs_su3models_h2'] = case_b()
    rep['c_rows'], rep['c_post_look'], rep['c_readings_after_look'] = case_c()
    rep['c_warning'] = warning_analysis()
    rep['d_rows'] = case_d()
    rep = _clean(rep)
    txt = render(rep)
    if write:
        with open(os.path.join(HERE, 'thrown_away_output.json'), 'w') as f:
            json.dump(rep, f, indent=1)
        with open(os.path.join(HERE, 'thrown_away_output.txt'), 'w') as f:
            f.write(txt)
    if verbose:
        print(txt)
    return rep


def _about(x):
    """x to two significant figures, with thousands separators ('about 95', 'about 1,300')."""
    if x == 0:
        return '0'
    d = 1 - int(np.floor(np.log10(abs(x))))
    v = round(x, d)
    return '{:,}'.format(int(v)) if d <= 0 or v == int(v) else ('%.*f' % (d, v))


def plain_answer(rep):
    """the answer to "would watching the thrown-away part have warned us?", with the numbers filled in."""
    w = rep['c_warning']
    st = w['ladder_states']['loop 3 on plaquette 1 (plaquette 2 empty)']
    g = {r['g2']: r for r in w['second_order_transfer_even']}
    go = {r['g2']: r for r in w['second_order_transfer_c_odd']}
    tr = {r['g2']: r for r in w['transfer_splitting']}
    to = {r['g2']: r for r in w['transfer_splitting_c_odd']}
    s2 = {r['g2']: r for r in w['stage2_for_comparison']['rows']}
    b2 = {r['g2']: r for r in rep['b_path_splitting'] if r['larger_model_states'] == 18}
    c4 = {r['g2']: r for r in rep['c_rows'] if r['larger_model_states'] == 773}
    one = w['one_plaquette_loop_3']
    share = st['plaquette 2 operator']['kept_share']
    L = ['Would watching the thrown-away part have warned us? (numbers from the tables above)']
    L.append(f"- For a single loop next to an empty neighbour, the 9 kept states hold only {share:.3f} "
             f"({'2/9' if abs(share - 2 / 9) < 1e-12 else 'not 2/9'}) of the weight (squared size) of what the "
             f"neighbour's plaquette term produces from that state; {st['plaquette 2 operator']['discarded_share']:.3f} "
             f"falls on discarded states (shared rung in 8 or 6). For its own plaquette term it keeps "
             f"{st['plaquette 1 operator']['kept_share']:.3f}; the one-plaquette 3-state model keeps "
             f"{one['kept up to 1 boxes']['kept_share']:.3f} for the loop 3, Stage 1's 4-state model "
             f"{one['kept up to 2 boxes']['kept_share']:.3f}. This share alone does not tell a good cut-down from a "
             f"bad one: the plaquette's own term keeps 1/2 here and also in the one-plaquette 3-state model, whose "
             f"lowest level is right to {rep['first_version_reproduction'][0]['true_error']:.0e} at g^2 = 2.")
    L.append(f"- rho of that single-loop state is {st['rho_at_g2']['2.0']:.3f} at g^2 = 2 and {st['rho_at_g2']['1.5']:.3f} at "
             f"1.5. rho alone does not separate the bad case from a good one either: Stage 2's states have rho "
             f"{b2[2.0]['rho_sym']:.3f} at g^2 = 2 and its path hopping is predicted within "
             f"{abs(b2[2.0]['splitting_larger'] - b2[2.0]['splitting_kept']) / b2[2.0]['splitting_larger'] * 100:.1f}%.")
    L.append(f"- What separates them is the size of the discarded part's effect on the quantity that carries the "
             f"process, set against the size of that quantity. Passing of a loop to the neighbour is a second-order "
             f"process (no direct coupling): through kept states the hop is {g[2.0]['hop_through_kept']:+.5f}, "
             f"through the discarded shell {g[2.0]['hop_through_discarded']:+.5f} (g^2 = 2), total "
             f"{g[2.0]['hop_total']:+.5f}. The discarded states cancel almost all of what the kept states "
             f"contribute, so the cut-down alone makes a loop pass to the neighbouring plaquette about "
             f"{abs(g[2.0]['kept_over_total']):.0f} times too fast at this order, at every coupling, and puts the two "
             f"single-loop levels in the wrong order. (The sign of a hop depends on the phase chosen for the basis "
             f"states; the order of the two levels does not.) This test is cheap, since it needs only the kept "
             f"states and the matrix elements into one more shell, but it is an estimate, not a guarantee. For "
             f"Stage 2's path hop the discarded shell contributes {s2[2.0]['hop_second_order_through_discarded']:+.1e} "
             f"at second order against a first-order hop of {s2[2.0]['hop_first_order']:+.4f}.")
    t = tr[2.0]
    gi = t['guaranteed_interval']
    L.append(f"- The exact levels say the same. The passing rate is set by the splitting of the two single-loop "
             f"levels: kept {t['splitting_kept']:+.4f}, Lambda = 3 {t['splitting_lambda3']:+.4f} (g^2 = 2). The "
             f"cut-down passes a loop to the neighbouring plaquette in about {_about(t['passing_time_kept'])} time "
             f"units instead of about {_about(t['passing_time_lambda3'])} (pi / |splitting|; a factor of "
             f"{abs(t['kept_over_lambda3']):.1f} from the levels, {abs(g[2.0]['kept_over_total']):.1f} at second order), "
             f"with the two levels in the wrong order. Kato-Temple "
             f"on each level (rho {t['rho_even']:.3f} and {t['rho_odd']:.3f}) guarantees the splitting only in "
             f"[{gi[0]:+.4f}, {gi[1]:+.4f}], an interval that contains zero and is "
             f"{(gi[1] - gi[0]) / abs(t['splitting_kept']):.0f} times wider than the kept value: neither the "
             f"kept model's rate nor the order of its levels is protected. A rule \"the limit on the levels that "
             f"set the effect must be small against the effect\" would have flagged it. For Stage 2 the same limits "
             f"give [{b2[2.0]['guaranteed_interval'][0]:.4f}, {b2[2.0]['guaranteed_interval'][1]:.4f}] around "
             f"{b2[2.0]['splitting_kept']:.4f}: protected.")
    o, oo = to[2.0], go[2.0]
    oi = o['guaranteed_interval']
    L.append(f"- A loop of one orientation (3) is half charge-conjugation-even, the half above, and half "
             f"charge-conjugation-odd. For the odd half the cut-down is about {abs(o['kept_over_lambda3']):.0f} times "
             f"too fast (splitting kept {o['splitting_kept']:+.5f}, Lambda = 3 {o['splitting_lambda3']:+.5f} at "
             f"g^2 = 2: about {_about(o['passing_time_kept'])} against about {_about(o['passing_time_lambda3'])} time "
             f"units), with the levels again in the wrong order (second-order hop through kept states "
             f"{oo['hop_through_kept']:+.6f}, through the discarded shell {oo['hop_through_discarded']:+.6f}), and its "
             f"guaranteed interval [{oi[0]:+.4f}, {oi[1]:+.4f}] also contains zero.")
    L.append(f"- What the guaranteed warning cost: the guaranteed lower bounds on the next levels, which make those "
             f"intervals guaranteed, come from the levels of the next larger model (Lambda = 2, 54 states) and the "
             f"size of its coupling to the states beyond it. That model by itself already gives the right answer: "
             f"its splittings at g^2 = 2 are {t['splitting_lambda2']:+.5f} (charge-conjugation-even) and "
             f"{o['splitting_lambda2']:+.5f} (odd), against {t['splitting_lambda3']:+.5f} and "
             f"{o['splitting_lambda3']:+.5f} at Lambda = 3. So watching the discarded part would have warned us, "
             f"but only if it was watched for the process that matters and set against the size of that process; "
             f"the cheap warning is an estimate, and the guaranteed one needed the next larger model.")
    L.append(f"- The simple energy bound on the lowest state would NOT have flagged it: for the two-plaquette vacuum the "
             f"Kato-Temple limit is {c4[2.0]['kato_temple_limit']:.1e} at g^2 = 2 and {c4[1.5]['kato_temple_limit']:.1e} at 1.5 "
             f"(true errors {c4[2.0]['true_error']:.1e}, {c4[1.5]['true_error']:.1e}), tiny against the level spacing "
             f"(safe distance {c4[2.0]['safe_distance']:.2f}); the vacuum's discarded share is {c4[2.0]['true_outside_share']:.1e}.")
    L.append("- The time-domain limit 2 D(t) does not discriminate either: it exceeds every predicted change of a "
             "reading within the first steps in good and bad cases alike (it grows linearly with rho_out).")
    return L


def _f(x, fmt='%.3g'):
    return '-' if x is None else (fmt % x)


def render(rep):
    L = []
    L.append('thrown_away.py: what each cut-down model discards (SPEC amendment 10; reported only).')
    L.append('rho = ||Q H psi||; W = Weinstein limit (rho, when the level is identified); KT = Kato-Temple limit '
             'rho^2/(beta - eta) with beta a guaranteed lower bound of the next level; "-" = condition not met.')
    L.append('')
    L.append('First version reproduced (one plaquette, all representations up to 30 boxes):')
    L.append(' g^2   kept              rho        rho^2/level spacing(1st)  true error   share outside')
    for r in rep['first_version_reproduction']:
        L.append(f" {r['g2']:<5} {r['kept']:<17} {r['rho']:10.5f} {r['bound_first_version']:12.6f} "
                 f"{r['true_error']:12.6f} {r['outside_share']:12.6f}")
    L.append('')
    L.append('Lowest states (all cases):')
    L.append(' case  g^2   kept / larger                                  eta          rho        safe dist  '
             'W limit    KT limit   true error  DK share limit  true share outside')
    for tag, key in (('(a)', 'a_rows'), ('(b)', 'b_rows'), ('(c)', 'c_rows'), ('(d)', 'd_rows')):
        for r in rep[key]:
            big = r.get('larger_model_states', 'char. L=30')
            L.append(f" {tag:<5} {r['g2']:<5} {(r['kept'] + ' / ' + str(big))[:46]:<46} {r['eta']:+.6f} "
                     f"{r['rho']:10.5f} {r['safe_distance']:9.4f}  {_f(r['weinstein_limit'], '%.2e'):>9}  "
                     f"{_f(r['kato_temple_limit'], '%.2e'):>9}  {r['true_error']:.2e}   "
                     f"{_f(r['davis_kahan_outside_share_limit'], '%.2e'):>9}       {r['true_outside_share']:.2e}")
    L.append('')
    L.append('(a) Stage 1, state right after a look (kept model vs the character model), at the reading times:')
    for r in rep['a_post_look']:
        L.append(f" g^2={r['g2']:<4} {r['kept'][:22]:<22} {r['look']}  chance {r['chance_of_this_look']:.4f}  "
                 f"rho_out(0) {r['rho_out0']:.4f}  max {r['rho_out_max']:.4f}")
        L.append('    t            ' + ' '.join(f'{t:8.2f}' for t in r['times']))
        L.append('    limit 2D(t)  ' + ' '.join(f'{x:8.4f}' for x in r['reading_limit']))
        L.append('    |dA| true    ' + ' '.join(f'{x:8.4f}' for x in r['reading_true_error']))
        L.append('    outside wt   ' + ' '.join(f'{x:8.5f}' for x in r['true_weight_outside']))
    L.append('')
    L.append('(b) Stage 2, kept 3 x 3 block vs su3models.h2 (max abs diff): ' +
             ', '.join(f'g^2={k}: {v:.1e}' for k, v in rep['b_kept_block_vs_su3models_h2'].items()))
    L.append('    splitting of the two lowest levels (sets the path hopping): kept, larger, guaranteed interval')
    for r in rep['b_path_splitting']:
        gi = r['guaranteed_interval']
        L.append(f"    g^2={r['g2']:<4} larger {r['larger_model_states']:>2} states: kept {r['splitting_kept']:.6f}  "
                 f"larger {r['splitting_larger']:.6f}  interval {('[%.6f, %.6f]' % tuple(gi)) if gi else '-'}  "
                 f"rho sym/anti {r['rho_sym']:.4f}/{r['rho_anti']:.4f}")
    L.append('    after a look that finds P1: chance of P2 at the reading times')
    for r in rep['b_post_look']:
        L.append(f"    g^2={r['g2']:<4} larger {r['larger_model_states']:>2}: rho_out(0) {r['rho_out0']:.4f} max "
                 f"{r['rho_out_max']:.4f}; t {list(r['times'])}")
        L.append('      P2 kept     ' + ' '.join(f'{x:8.4f}' for x in r['P2_kept']))
        L.append('      P2 larger   ' + ' '.join(f'{x:8.4f}' for x in r['P2_larger']))
        L.append('      limit 2D(t) ' + ' '.join(f'{x:8.4f}' for x in r['reading_limit']))
        L.append('      outside wt  ' + ' '.join(f'{x:8.5f}' for x in r['true_weight_outside']))
    L.append('')
    L.append('(c) two plaquettes, after a look at plaquette 1 (kept 9 states vs Lambda = 4, 773 states):')
    for r in rep['c_post_look']:
        L.append(f" g^2={r['g2']:<4} {r['look']}  chance {r['chance_of_this_look']:.4f}  rho_out(0) {r['rho_out0']:.4f}"
                 f"  max {r['rho_out_max']:.4f}")
        L.append('    t            ' + ' '.join(f'{t:8.2f}' for t in r['times']))
        L.append('    limit D(t)   ' + ' '.join(f'{x:8.4f}' for x in r['duhamel_limit']))
        L.append('    true |dpsi|  ' + ' '.join(f'{x:8.4f}' for x in r['true_state_deviation']))
        L.append('    outside wt   ' + ' '.join(f'{x:8.5f}' for x in r['true_weight_outside']))
    L.append('  readings after a non-selective look at plaquette 1 (dA = change of <A>), t in [0, 20]:')
    L.append('   g^2  reading  kept max|dA|  larger max|dA|  max true error  limit at t=0.5,1,2,5,20         '
             'first t with limit >= kept signal')
    for r in rep['c_readings_after_look']:
        L.append(f"   {r['g2']:<4} {r['reading']:<7} {r['kept_absmax']:12.5f} {r['larger_absmax']:14.5f} "
                 f"{r['true_error_max']:14.5f}   " + ' '.join(f'{x:6.3f}' for x in r['limit_at_t']) +
                 f"   {_f(r['earliest_t_where_limit_exceeds_kept_signal'], '%.2f')}")
    w = rep['c_warning']
    L.append('')
    L.append('(c) what the plaquette operators produce from single kept states (weights of (T_p + T_p^dag) psi):')
    for nm, row in w['ladder_states'].items():
        a, b = row['plaquette 1 operator'], row['plaquette 2 operator']
        L.append(f"   {nm:<48} pl.1: kept share {a['kept_share']:.3f}  pl.2: kept share {b['kept_share']:.3f}  "
                 f"rho at g^2=2,1.5,1: " + ' '.join(f'{v:.3f}' for v in row['rho_at_g2'].values()))
    for nm, row in w['one_plaquette_loop_3'].items():
        L.append(f"   one plaquette, loop 3, {nm:<26} kept share {row['kept_share']:.3f}  rho at g^2=2,1.5,1: " +
                 ' '.join(f'{v:.3f}' for v in row['rho_at_g2'].values()))
    s = w['second_order_transfer']
    L.append('   second-order passing plaquette 1 -> plaquette 2 (rows: loops 3, 3bar on 2; cols: on 1; multiply by 1/(2 g2^3)):')
    L.append('     through kept states      ' + str(np.round(np.array(s['plaquette1_to_plaquette2_through_kept']), 5).tolist()))
    L.append('     through discarded states ' + str(np.round(np.array(s['plaquette1_to_plaquette2_through_discarded']), 5).tolist()))
    L.append('     total                    ' + str(np.round(np.array(s['plaquette1_to_plaquette2_total']), 5).tolist()))
    L.append('   flux-reversal-even hop plaquette 1 -> 2 in energy units (E(reflection-odd) - E(reflection-even) = -2 x hop):')
    for r in w['second_order_transfer_even']:
        L.append(f"     g^2={r['g2']:<4} through kept {r['hop_through_kept']:+.6f}  through discarded {r['hop_through_discarded']:+.6f}"
                 f"  total {r['hop_total']:+.6f}  kept/total {r['kept_over_total']:+.2f}")
    L.append('   charge-conjugation-odd hop plaquette 1 -> 2 in energy units (E(reflection-odd) - E(reflection-even) = '
             '%+d x 2 x hop here: the reflection maps the odd combination on plaquette 1 to %+d times the one on 2):'
             % (-w['c_sign_check']['refl_sign_odd'], w['c_sign_check']['refl_sign_odd']))
    for r in w['second_order_transfer_c_odd']:
        L.append(f"     g^2={r['g2']:<4} through kept {r['hop_through_kept']:+.6f}  through discarded {r['hop_through_discarded']:+.6f}"
                 f"  total {r['hop_total']:+.6f}  kept/total {r['kept_over_total']:+.2f}")
    s2 = w['stage2_for_comparison']
    L.append('   for comparison, Stage 2 path hop P1 <-> P2 with the same bookkeeping (energy units):')
    for r in s2['rows']:
        L.append(f"     g^2={r['g2']:<4} first order {r['hop_first_order']:+.6f}  via J (kept) {r['hop_second_order_through_kept']:+.6f}"
                 f"  via discarded {r['hop_second_order_through_discarded']:+.6f}  discarded/kept {r['discarded_share_of_hop']:+.4f}"
                 f"  splitting kept {r['splitting_second_order_kept_only']:.5f} with discarded {r['splitting_second_order_with_discarded']:.5f}")
    L.append('   splitting of the two single-loop levels (sets the passing rate; reflection-odd minus reflection-even): '
             'kept, Lambda = 2, Lambda = 3, guaranteed interval; passing time pi/|splitting| kept and Lambda = 3')
    for key, name in (('transfer_splitting', 'charge-conjugation-even'), ('transfer_splitting_c_odd',
                                                                          'charge-conjugation-odd')):
        L.append('    ' + name + ':')
        for r in w[key]:
            gi = r['guaranteed_interval']
            L.append(f"     g^2={r['g2']:<4} kept {r['splitting_kept']:+.6f}  Lambda=2 {r['splitting_lambda2']:+.6f}  "
                     f"Lambda=3 {r['splitting_lambda3']:+.6f}  rho even/odd {r['rho_even']:.4f}/{r['rho_odd']:.4f}  "
                     f"KT even/odd {_f(r['limit_even'], '%.2e')}/{_f(r['limit_odd'], '%.2e')}  "
                     f"interval {('[%+.5f, %+.5f]' % tuple(gi)) if gi else '-'}  "
                     f"time {r['passing_time_kept']:.0f}/{r['passing_time_lambda3']:.0f}")
    L.append('')
    L.extend(plain_answer(rep))
    L.append('')
    L.append('Kept blocks against the package: (a) vs su3models.h1 ' +
             ', '.join(f'g^2={k}: {v:.1e}' for k, v in rep['a_kept_block_vs_su3models_h1'].items()))
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    if '--extract' in sys.argv:
        extract()
    else:
        main()
