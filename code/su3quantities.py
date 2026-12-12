"""su3quantities.py -- the scored and reported numbers of a circuit of the SU(3) one-plaquette device test,
round 1, computed from a joint outcome distribution.  Pure Python: imports no qiskit (and nothing else of the
package), so the analysis of counts can run where qiskit is not installed.  su3predict re-exports every name
here, so code that imports them from su3predict is unchanged.

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed beforehand.

The `spec` argument is anything with the attributes stage, arm, basis, registers ({name: size}), meta
(a mapping: calibration, expected, qubit, prepared, neighbour, ...) and quantities (the scored names): a
su3circuits.Spec, or su3analysis.SpecView built from the stored prediction files.

Outcome key format (KEY_FORMAT): 'mid=<bits> fin=<bits> rec=<bits>', registers present in the circuit
only, always in the order mid, fin, rec, separated by one space; each register written most
significant bit first, as qiskit prints a register: 'fin=10' means fin[1] = 1 (q1) and fin[0] = 0 (q0),
so the fin string of Stages 1 and 2 is the code word in binary.  Stage 2 'mid=01' means mid[1] = q1 = 0,
mid[0] = q0 = 1 (P2).

quantities(spec, dist) takes a plain mapping key -> weight (measured frequencies, readout-corrected
quasi-probabilities with small negative entries, or the exact distribution).  Every number is computed
from weights divided by their total (or by the stated conditional total); nothing assumes the input is
exact or positive.  A conditional number whose conditioning weight is not positive is None.

Quantity names
    all circuits: bit1_<reg><i> (weight of bit i of register reg being 1), p_expected (where the circuit
        has a deterministic expected outcome: calibration and Stage 0)
    Stage 1: A (from fin[1], +1 for 0, -1 for 1); P_fin_00, P_fin_01, P_fin_10, P_fin_11;
        looked (mid) and recorded (rec) arms: first_reading, second_reading (= A), correlation (E[a a']),
        second_given_first_plus, second_given_first_minus
    Stage 2 plain reading: P1, P2, J (among runs whose fin is not 10), unused (rate of fin = 10);
        X reading: X = w(fin=00) - w(fin=01) over all runs, P_q1_1;
        looked (mid): mid_P1, mid_P2, mid_unused, mid_J;
        T: p2_given_p1, p1_given_p1, j_given_p1 (among runs with mid = 00 and fin not 10),
           unused_given_p1, p1_given_p2 (runs with mid = 01, fin not 10);
        M: X (over all runs), X_given_mid_P1, X_given_mid_P2
    Stage 0: most_frequent (key), decodes (most frequent == expected), and by circuit kind:
        mcm_prep: repeat_agreement (mid equals the final read of the looked qubit), mid_correct;
        mcm_flip: mid_placement (weight of mid = 1), fin_restored (final read of the qubit is 0);
        spect: neighbour_coherence (w(neighbour reads 0) - w(neighbour reads 1)), mid_correct
"""
from __future__ import annotations

KEY_FORMAT = ("'mid=<bits> fin=<bits> rec=<bits>': registers present only, in the order mid, fin, rec; "
              "each register most significant bit first (fin=10 means fin[1]=q1=1, fin[0]=q0=0)")
REG_ORDER = ('mid', 'fin', 'rec')


# ----------------------------------------------------------------------------------------------
# keys
# ----------------------------------------------------------------------------------------------
def parse_key(key):
    out = {}
    for part in key.split(' '):
        name, bits = part.split('=')
        out[name] = bits
    return out


def bit(parsed, reg, i):
    s = parsed[reg]
    return int(s[len(s) - 1 - i])


def _items(dist):
    return [(parse_key(k), float(v)) for k, v in dist.items()]


def _ratio(num, den):
    return (num / den) if den > 0 else None


# ----------------------------------------------------------------------------------------------
# quantities
# ----------------------------------------------------------------------------------------------
def _marginals(spec, items, tot):
    out = {}
    for reg, size in spec.registers.items():
        for i in range(size):
            out['bit1_%s%d' % (reg, i)] = _ratio(sum(w for k, w in items if bit(k, reg, i) == 1), tot)
    return out


def _stage1(spec, items, tot):
    q = {}
    q['A'] = _ratio(sum(w * (1 - 2 * bit(k, 'fin', 1)) for k, w in items), tot)
    for code in ('00', '01', '10', '11'):
        q['P_fin_' + code] = _ratio(sum(w for k, w in items if k['fin'] == code), tot)
    regs = spec.registers
    src = 'mid' if 'mid' in regs else ('rec' if 'rec' in regs else None)
    if src and not spec.meta.get('calibration'):
        a = lambda k: 1 - 2 * bit(k, src, 0)  # noqa: E731
        b = lambda k: 1 - 2 * bit(k, 'fin', 1)  # noqa: E731
        q['first_reading'] = _ratio(sum(w * a(k) for k, w in items), tot)
        q['second_reading'] = q['A']
        q['correlation'] = _ratio(sum(w * a(k) * b(k) for k, w in items), tot)
        for sgn, nm in ((1, 'plus'), (-1, 'minus')):
            den = sum(w for k, w in items if a(k) == sgn)
            q['second_given_first_' + nm] = _ratio(sum(w * b(k) for k, w in items if a(k) == sgn), den)
    return q


def _stage2(spec, items, tot):
    q = {}
    base = spec.arm[2:] if spec.arm.startswith('Z3') else spec.arm
    fin = lambda code: sum(w for k, w in items if k['fin'] == code)  # noqa: E731
    if spec.meta.get('calibration'):
        return q
    if spec.basis == 'z':
        un = fin('10')
        keep = tot - un
        q['P1'] = _ratio(fin('00'), keep)
        q['P2'] = _ratio(fin('01'), keep)
        q['J'] = _ratio(fin('11'), keep)
        q['unused'] = _ratio(un, tot)
    else:
        q['X'] = _ratio(fin('00') - fin('01'), tot)
        q['P_q1_1'] = _ratio(fin('10') + fin('11'), tot)
    if 'mid' in spec.registers:
        mid = lambda code: sum(w for k, w in items if k['mid'] == code)  # noqa: E731
        q['mid_P1'] = _ratio(mid('00'), tot)
        q['mid_P2'] = _ratio(mid('01'), tot)
        q['mid_unused'] = _ratio(mid('10'), tot)
        q['mid_J'] = _ratio(mid('11'), tot)
        both = lambda m, f: sum(w for k, w in items if k['mid'] == m and k['fin'] == f)  # noqa: E731
        if base == 'T':
            den1 = mid('00') - both('00', '10')
            q['p2_given_p1'] = _ratio(both('00', '01'), den1)
            q['p1_given_p1'] = _ratio(both('00', '00'), den1)
            q['j_given_p1'] = _ratio(both('00', '11'), den1)
            q['unused_given_p1'] = _ratio(both('00', '10'), mid('00'))
            den2 = mid('01') - both('01', '10')
            q['p1_given_p2'] = _ratio(both('01', '00'), den2)
        if base == 'M':
            for m, nm in (('00', 'P1'), ('01', 'P2')):
                q['X_given_mid_' + nm] = _ratio(both(m, '00') - both(m, '01'), mid(m))
    return q


def _stage0(spec, items, tot):
    q = {}
    arm = spec.arm
    if items:
        mf = max(items, key=lambda kw: kw[1])[0]
        mfkey = ' '.join('%s=%s' % (r, mf[r]) for r in REG_ORDER if r in mf)
        q['most_frequent'] = mfkey
        q['decodes'] = mfkey == spec.meta['expected']
    fbit = lambda k, qubit: bit(k, 'fin', qubit) if qubit < 2 else bit(k, 'rec', 0)  # noqa: E731
    if arm.startswith('mcm_prep'):
        k0 = spec.meta['qubit']
        q['repeat_agreement'] = _ratio(sum(w for k, w in items if bit(k, 'mid', 0) == fbit(k, k0)), tot)
        q['mid_correct'] = _ratio(sum(w for k, w in items if bit(k, 'mid', 0) == spec.meta['prepared']), tot)
    elif arm.startswith('mcm_flip'):
        k0 = spec.meta['qubit']
        q['mid_placement'] = _ratio(sum(w for k, w in items if bit(k, 'mid', 0) == 1), tot)
        q['fin_restored'] = _ratio(sum(w for k, w in items if fbit(k, k0) == 0), tot)
    elif arm.startswith('spect'):
        nb = spec.meta['neighbour']
        q['neighbour_coherence'] = _ratio(sum(w * (1 - 2 * fbit(k, nb)) for k, w in items), tot)
        q['mid_correct'] = _ratio(sum(w for k, w in items if bit(k, 'mid', 0) == 0), tot)
    return q


def quantities(spec, dist):
    """Every scored and reported number of the circuit `spec`, from a joint distribution `dist`
    (key -> weight, keys in KEY_FORMAT).  See the module docstring for the names."""
    items = _items(dist)
    tot = sum(w for _, w in items)
    q = _marginals(spec, items, tot)
    exp = spec.meta.get('expected')
    if exp is not None:
        q['p_expected'] = _ratio(float(dist.get(exp, 0.0)), tot)
    if spec.stage == 0:
        q.update(_stage0(spec, items, tot))
    elif spec.stage == 1:
        q.update(_stage1(spec, items, tot))
    else:
        q.update(_stage2(spec, items, tot))
    return q


def scored_values(spec, dist):
    q = quantities(spec, dist)
    return {name: q[name] for name in spec.quantities}
