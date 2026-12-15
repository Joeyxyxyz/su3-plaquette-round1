"""su3analysis.py -- counts to verdicts for the SU(3) one-plaquette device test, round 1 (SPEC.md section 5), with
round 2's Stage 0 rule on pinned candidate lines beside round 1's (ROUND 2 below).

Every arm is a device test: its outcome on a perfect device is fixed by the circuit and computed beforehand
(su3predict).  This module turns measured counts into readout-corrected numbers, compares them with those
predictions, and applies the pre-registered rules.  It never contacts any service; it reads only the counts
it is given and the prediction file of the stage.  It imports no qiskit, directly or indirectly: the numbers of
a circuit are computed by su3quantities.quantities() (pure Python; su3predict re-exports the same function),
and the circuit descriptions come from the stored predictions_stage<k>.json alone, whose every entry carries
its registers and meta (calibration, expected, qubit, prepared, neighbour, twin, variant).

INPUT FORMAT (measured data of one stage job)
---------------------------------------------
    data = {
      'format': 'su3-counts-1',
      'stage': 0 | 1 | 2,
      'variant': 'look' | 'recorded',          # Stage 1 only, informational (the rule's variant is a parameter)
      'layouts': {
        '<layout name>': {                       # two layouts per stage (SPEC 2); names are free text
          'physical_qubits': [x, y, z],          # optional, reported only
          'counts': {circuit_id: {outcome_key: count}},
        },
        ...
      },
    }
circuit_id is the id of su3circuits / predictions (e.g. 's1_g100_L_t01250').  outcome_key is the core's
KEY_FORMAT: 'mid=<bits> fin=<bits> rec=<bits>', only the registers of that circuit, always in the order
mid, fin, rec, one space apart, each register written most significant bit first (as qiskit prints a
register): 'fin=10' means fin[1] = q1 = 1, fin[0] = q0 = 0.  Counts are non-negative integers (float
weights are accepted, for exact-probability tests; the bootstrap is then skipped).
Converters: counts_from_register_bitstrings() takes, for one circuit, the per-register lists of bit strings
a sampler returns (one string per shot, most significant bit first, e.g. SamplerV2's
data.<reg>.get_bitstrings()) and joins them shot by shot; counts_from_joined() converts qiskit's joined
count keys ('rec fin mid', last register leftmost); make_data() assembles the dict above.

READOUT CORRECTION (SPEC 5)
---------------------------
One 2x2 matrix per classical bit and per layout, from the calibration circuits of the same job:
    M = [[1 - e0, e1], [e0, 1 - e1]]   (row = bit read, column = true bit), e0 = P(read 1 | 0), e1 = P(read 0 | 1)
Which calibration circuit gives which element (CAL_SOURCES):
    Stage 1  fin0, fin1: e0 from s1_cal_fin0 (|00>), e1 from s1_cal_fin1 (X on both)
             mid0 (mid-run read of q1): e0 from s1_cal_mid0, e1 from s1_cal_mid1 (X on q1, LOOK)
             rec0 (spare, recorded variants): e0 from s1_cal_rec0, e1 from s1_cal_rec1
    Stage 2  fin0, fin1: e0 from s2_cal_fin0, e1 from s2_cal_fin1
             mid0 (q0), mid1 (q1): e0 from s2_cal_mid0, e1 from s2_cal_mid1 (X on both, LOOK)
    Stage 0  fin0, fin1, rec0: e0 from s0_cal_fin0, e1 from s0_cal_fin1 (X on all three)
             mid of a look on q0: e0 from s0_mcm_prep0_0, e1 from s0_mcm_prep1_0; on q1: s0_mcm_prep0_1/1_1
             (a Stage 0 circuit's mid bit uses the matrix of the qubit it looks at; known_a, known_b look at q0)
Final and mid-run reads always have separate matrices, even when they read the same qubit.
The joint distribution of a circuit is corrected by applying M^-1 of each classical bit along that bit's axis
(tensored inversion), over every outcome of its registers.  No clipping, no renormalisation beyond the total:
corrected quasi-probabilities may be negative and are passed as they are to su3quantities.quantities().
Readout-contrast rule (SPEC amendment 11.10): a matrix with 1 - e0 - e1 <= 0.02 (MIN_READOUT_CONTRAST) is
treated as not invertible and is not inverted: every circuit that uses that bit (in any register) has no
readout-corrected numbers on that layout, hence no value there and no layout average, and a scored number
without a value fails Stage 1 or 2.  It is a guard against a broken calibration; on the simulated faithful
devices the smallest contrast seen was about 0.96, so it is not expected to fire.

NUMBERS PER CIRCUIT AND LAYOUT
------------------------------
quantities(spec, corrected distribution) of su3quantities.  Stage 2 unused code word (SPEC 5), as the core
computes it: in a plain reading P1, P2, J are taken among runs whose fin is not 10 and the rate of fin = 10 is
reported ('unused'); T conditions on mid = 00 and fin not 10; mid_unused is the rate of mid = 10.
The X formula (X readings: Gx, Nstepx, refNx, F, I, M; SPEC amendment 11.10), with w the readout-corrected
weights of the circuit's outcomes (raw counts divided by the number of runs, then the tensored inversion):
    X = [N(fin = 00) - N(fin = 01)] / N(all runs) = w(fin=00) - w(fin=01),   summed over every mid value
so runs with q1 = 1 (fin = 10 or 11) count in the denominator only, never in the numerator, and no run is
discarded (their rate is reported as P_q1_1).  'fin=01' means q1 = 0, q0 = 1 (most significant bit first).
Step arms, reference correction (REFERENCE_MAP), per layout, per observable:
    value = measured x (reference predicted / reference measured)
both 'measured' numbers readout-corrected; no value when |reference measured| < 0.02 (STEP_REFERENCE_FLOOR).
    Stage 1  Ustep n    A                           <- refU n    A
             Lstep n    second_reading, correlation <- refL n    second_reading, correlation (same name)
             Lsteprec n second_reading, correlation <- refLrec n second_reading, correlation
    Stage 2  Nstepz n   P1, P2                      <- refNz n   P1, P2
             Nstepx n   X                           <- refNx n   X
Every other number of every circuit is the readout-corrected value.
Layouts: analysed separately, then averaged with equal weight; a number missing on any layout has no average.

RULES
-----
Layouts (SPEC amendment 11.10): a Stage 1 or Stage 2 data set that does not hold exactly two layouts
         (params['expected_layouts']) gets 'NO VERDICT', with the note 'N layout(s) given, 2 expected: ...';
         D and the table are still computed and reported.
Stage 1: D1 = max |average - predicted| over the 32 scored numbers (su3manifest.scored_names(1, variant));
         PASS iff every one has a value and D1 <= tau (1e-12 slack for rounding).
Stage 2: D2 likewise over the 16; if Stage 0 dropped the looked arms, M and T are marked dropped and the
         stage is reported WITHOUT VERDICT.  Their circuits, which the job does not hold, are listed under
         'dropped_circuits' (with the reason), never as missing (SPEC amendment 9).  Likewise for arms left out
         of the job by a pre-registered consequence given in params['omitted_arms'] (SPEC amendment 8: the idle
         controls, arm I, under the fallback sampler).
Stage 0 (SPEC 5 with amendment 3): PASS iff, on each of the two layouts, raw counts, every deterministic
         circuit other than the two known-answer circuits decodes (its most frequent outcome, mid bits
         included, is the expected one), and every final readout error (q0, q1 and the spare: e0 and e1 of
         fin0, fin1, rec0) is below readout_max (0.05).  A number missing on either layout has no value, and a
         readout error without a value fails the rule.  The known-answer circuits are judged separately: if
         one fails (on either layout) while the others pass, Stages 1 and 2 run with gate randomisation off.
         Repeat agreement of a look on qubit k = the raw fraction of runs in which the mid-run read and the
         final read of qubit k agree, averaged over the two preparations (mcm_prep0_k, mcm_prep1_k); a
         consequence fires if it is below agreement_min (0.95, a parameter) on either layout (or has no value
         there): below it on q1 -> Stage 1 uses the recorded variants; below it on q0 or q1 -> Stage 2's
         looked arms (M, T) are dropped and Stage 2 is reported without a verdict.
Stage 0 of round 2 (candidate lines; DESIGN_FINAL R6 to R9, BC3): used ONLY when params['candidates'] is given (see
         ROUND 2 below); without it every result (JSON and text) is round 1's, byte for byte, the title line of
         format_result included (RESULT_TITLE) unless params['round'] is given (see THE ROUND below).
THE ROUND: params['round'] (optional; an integer of at least 1, else ValueError) puts result['round'] into the result
         and format_result's title line becomes result_title(round) ('SU(3) one-plaquette device test, round 2' for
         2); nothing else of the result depends on it.  A result without it carries no 'round' key and keeps round
         1's title RESULT_TITLE (the stored study tables under rehearsal/ hold that line).  The runner of round 2
         passes round 2 for every stage.

ROUND 2: STAGE 0 ON PINNED CANDIDATE LINES (how the runner calls it)
--------------------------------------------------------------------
    params['candidates'] = [{'label': 'A', 'physical_qubits': [x, y, z], 'rank': 1}, {'label': 'B', ...}, ...]
A list (never a dict) of the pinned candidate lines IN THE PINNED ORDER (the export's order: A, B, C, D, E, F in round
2), each with its pinned physical qubits [x, y, z] as exported (the same list the job's layouts carry under
'physical_qubits'); 'rank' is optional and only printed.  The number of candidates is the list's length (six in round
2; any length of at least one is accepted).  Labels must be distinct non-empty strings, each line three distinct
integers, and no qubit may be shared between two candidates; otherwise ValueError (a fault of the caller, not a
verdict).  params['shots_sent_per_circuit'] (optional, default su3manifest.PARAMS['shots']['per_layout']['stage0'] =
1000) is the number of runs sent per circuit per line; it must be an integer of at least 1 (not a bool, a float, a
string or None), otherwise ValueError.  The data are the ordinary INPUT FORMAT, one layout per
candidate, the layout NAME being the candidate's label and data['layouts'][label]['physical_qubits'] its physical
qubits as recorded with the job (the runner writes them from the pinned export into counts.json at fetch).
The rule, in this order (round 1's _stage0_result itself is unchanged and holds every threshold):
  (1) the data set (R7): its layout names must be exactly the pinned labels (none missing, none extra or renamed) and
      every label's physical_qubits must equal its pinned line; otherwise verdict FAIL, the reasons listed under
      result['data_set_problems'] (and in 'problems'), and no line is selected;
  (2) strict decoding (R6), on a COPY of the per-layout evaluations: a Stage 0 circuit decodes only if its expected
      outcome has strictly more runs than every other outcome (a tie does not decode), the circuit is present, and it
      has at least shots_sent_per_circuit runs (more are used); applied to all sixteen circuits (the known-answer
      circuits too, where a failure only feeds consequence 3);
  (3) each candidate alone: round 1's _stage0_result on that one layout (expected_layouts 1); "passes the check" is
      its verdict PASS (and, for (1), the label is present with its pinned qubits);
  (4) selected_lines = the first two candidates that pass, in the pinned order (never a sort, never the data's
      order); empty when fewer than two pass or the data set fails (1);
  (5) consequences: round 1's _stage0_result run on the two selected lines only (in pinned order); its three
      consequences are taken as they are;
  (6) verdict PASS when two lines are selected, else FAIL.
A Stage 0 result with candidates keeps round 1's keys and adds: 'stage0_rule' ('round 2: pinned candidate lines'),
'candidates' (one row per candidate in pinned order: label, rank, physical_qubits (pinned), physical_qubits_in_data,
in_data, passes, reasons (why not; [] when it passes), rule (the single-line _stage0_result 'rule'), verdict_alone,
readout (its readout rows), repeat_agreement ({'q0', 'q1', 'q0_by_prepared', 'q1_by_prepared'}), known_answer_ok,
known_answer ({cid: {most_frequent, expected, decodes, tie, runs}}), circuits ({cid: {most_frequent, expected,
runs, count_expected, count_other_max, tie, short, missing, decodes, share}} for the sixteen circuits; share = raw
fraction of runs giving the certain outcome); a candidate missing from the data has rule, verdict_alone,
repeat_agreement and known_answer_ok None and readout, known_answer and circuits empty), 'n_candidates', 'n_passed'
and 'passed_lines' (pinned order) (both counted on each line's own numbers, whether or not the data set passes (1)),
'not_passed_lines', 'passed_not_used' (passed the check and not selected; [] when the data set fails (1), since then
no line can be used), 'selected_lines' (pinned order; [] when fewer than two are selected), 'data_set_ok',
'data_set_problems', 'shots_sent_per_circuit'.  The decision is 'verdict' and 'selected_lines' alone: a caller must
not read n_passed, passed_lines or passed_not_used as a selection.  Round 1's keys: 'decoding', 'stage0_rows',
'readout_checks', 'repeat_agreement' are the tables of _stage0_result over every layout of the data (strict
decoding), reported only; 'verdict' is the candidate verdict; 'rule' is the candidate rule's record, with THE KEYS
kind, data_set_ok, n_candidates, n_passed, min_passed, selected_lines, failed_decodes (strict, every candidate,
known-answer circuits included), readout_max, agreement_min, shots_sent_per_circuit, check, selection, verdict_rule
and NO OTHERS: round 1's rule['decoding_ok'], rule['known_answer_ok'], rule['final_readout_ok'] and
rule['known_answer_circuits'] do NOT exist in a result with candidates (a caller reading them gets a KeyError);
each line's values of them are in candidates[i]['rule'] (round 1's rule on that line alone), and the selected
lines' known-answer outcome is consequences['gate_randomisation'].
'consequences' = {'stage1_variant', 'stage2_looked_arms', 'gate_randomisation', 'selected_lines', 'computed_on',
'rule'}: with two lines selected, the first three are round 1's values on those two lines; with fewer than two,
all three are None, selected_lines is [] and a 'note' says that Stages 1 and 2 are not sent and no consequence
applies.  The runner must pass params['candidates'] for every Stage 0 analysis, validation and re-derivation (taken
from the pinned export), refuse a Stage 0 analysis without it, and compare consequences['selected_lines'] as well as
the three consequences and the verdict when it re-derives.  The first line of format_result is
result_title(result.get('round')) + ' -- Stage %d analysis' for results of every stage, with and without candidates
(plus the Stage 1 variant; run_su3._RESULT_HEAD is '\\n\\n' + result_title(2) + ' -- Stage %d analysis').

Error bars (reported, never used in a rule): multinomial bootstrap over the shots of every circuit within each
layout (calibration circuits included, so the readout matrices are resampled too), plus the between-layout
spread |layout 1 - layout 2|.  These do not include randomisation-to-randomisation variance.

Z3 COMPARISON (SPEC amendment 7b; reported without a verdict, never part of a rule, outside the bootstrap):
with params['z3_comparison'] true (the default, for a real analysis), Stages 1 and 2 also carry
result['z3_comparison'] = su3z3.z3_comparison(the scored averages that have a value, not dropped, stage), on the
stated range 0 < e <= 40, |x| <= 15 (su3z3's defaults; params['z3_params'] overrides the search settings).
The Z3 numbers are compared AS THIS ANALYSIS WOULD REPORT THEM (SPEC amendment 11.9): a Z3 step-arm number is
raw x (SU(3) reference predicted / the Z3 theory's own reference value), no value when that reference is below
0.02, because the measured step-arm numbers here are reference-corrected; the raw Z3 numbers are listed beside
them, and the unlooked X of arm Gx (raw) of the best theory is listed next to the SU(3) value, since the
correction hides its sign.  It
takes tens of seconds; params['z3_comparison'] = False switches it off (tests, the pass-rate study).  A failure
inside it is recorded in the result and changes nothing else.  The joint comparison of Stages 1 and 2 at
g2 = 1.5 is made by the runner once both stages are analysed (z3_joint_comparison below), and only after a Stage 1
PASS (SPEC 18; otherwise the runner records why in result['z3_joint_comparison_not_made']).

REPORTED-ONLY COMPARISONS (no verdict): identities (Stage 1: half-sum of the kicks and flip average against
L's second reading, idle against U, response S(t) = (Km - Kp)/2; Stage 2: flip average against M's X, idle
against Gx); the first frequency fitted to L's correlation at the six times (form a + b cos(w t)), with its
bootstrap uncertainty and its distance from the Z3 twin's value; the zero-temperature ratio (sine weight from
the kicks over cosine weight from the looks at the fitted frequency, with its caveat); the twin arms against
their own predictions.  The same fit procedures applied to the predicted numbers give the value to compare.

API
---
load_predictions(stage, folder=None)            the stored predictions (predictions_stage<k>.json alone)
default_params(stage)                            tau, floors, bootstrap size and seed, Stage 0 consequences
                                                 ('tau_status', the text printed beside tau, may be overridden:
                                                 TAU_STATUS_ADOPTED for a job under an adopted pre-registration)
analyze_stage(stage, data, predictions=None, params=None) -> JSON-serialisable dict
format_result(result) -> str;  write_text(result, path);  write_json(result, path)
correct_distribution(counts, registers, mats), readout_errors(stage, counts, specs), stage_rule(rows, tau)
counts_from_register_bitstrings(bits_by_reg), counts_from_joined(counts, names), make_data(stage, layouts)
round 2 (candidates): pinned_candidates(cands) -> normalised list (ValueError on a malformed list);
shots_sent(params) -> int (ValueError unless an integer >= 1); lines_sentence(result) -> R17's sentence;
constants RESULT_TITLE (round 1's title), TITLE_FORMAT, CANDIDATES_USED (2), STAGE0_CANDIDATE_RULE ('round 2: pinned
candidate lines'); result_title(round=None) -> the title line's words (round 1's for None)
"""
from __future__ import annotations

import json
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:            # python -I does not put the script's folder on the path
    sys.path.insert(0, _HERE)

import numpy as np

import su3manifest as MF
import su3models as MOD
import su3quantities as Q

FORMAT = 'su3-counts-1'
REG_ORDER = ('mid', 'fin', 'rec')
STEP_REFERENCE_FLOOR = MF.PARAMS['step_reference_floor']          # 0.02
MIN_READOUT_CONTRAST = 0.02
RULE_SLACK = 1e-12
# SPEC 12.12: the text printed beside the tolerance (params['tau_status']) is the caller's to choose.  By default it
# is the status of su3manifest.PARAMS['tolerances'] (the draft's text); the runner passes TAU_STATUS_ADOPTED for a
# device job sent under an adopted pre-registration, so that an adopted result does not call its rule a draft.
TAU_STATUS_ADOPTED = 'pre-registered value'
DEFAULT_NBOOT = 200
DEFAULT_SEED = 20261202
# the first line of format_result is result_title(result) + ' -- Stage %d analysis'.  A result carries the round it
# belongs to only when the caller passes it (params['round']; the runner of round 2 passes 2 for every stage); a
# result without one is round 1's and keeps round 1's title, RESULT_TITLE, byte for byte (the stored study tables
# under rehearsal/ hold it and verify.sh re-derives them).  run_su3._RESULT_HEAD and the first line of run_su3's
# result head are built from TITLE_FORMAT through result_title (BC5, as corrected: no second copy of the words);
# tests/test_analysis.py checks the coupling.
TITLE_FORMAT = 'SU(3) one-plaquette device test, round %d'
RESULT_TITLE = TITLE_FORMAT % 1


def result_title(round_=None):
    """The title of a result of the given round (an int of at least 1); round 1's title RESULT_TITLE for None."""
    return RESULT_TITLE if round_ is None else TITLE_FORMAT % _round_of(round_)


def _round_of(v):
    """params['round'] checked: an int (not a bool) of at least 1, else ValueError."""
    if isinstance(v, bool) or not isinstance(v, (int, np.integer)) or int(v) < 1:
        raise ValueError("params['round'] must be an integer of at least 1, got %r" % (v,))
    return int(v)


# round 2, Stage 0 on pinned candidate lines (DESIGN_FINAL R7, R8): Stage 0 passes when at least this many candidates
# pass the check, and Stages 1 and 2 run on the first this-many that pass, in the pinned order
CANDIDATES_USED = 2
STAGE0_CANDIDATE_RULE = 'round 2: pinned candidate lines'
FRAMING = ('device test: every number is compared with the exact outcome of the circuit as built; '
           'nothing here bears on any property of the continuum theory')

CAL_SOURCES = {
    0: {'fin0': ('s0_cal_fin0', 's0_cal_fin1'), 'fin1': ('s0_cal_fin0', 's0_cal_fin1'),
        'rec0': ('s0_cal_fin0', 's0_cal_fin1'),
        'mid0@q0': ('s0_mcm_prep0_0', 's0_mcm_prep1_0'), 'mid0@q1': ('s0_mcm_prep0_1', 's0_mcm_prep1_1')},
    1: {'fin0': ('s1_cal_fin0', 's1_cal_fin1'), 'fin1': ('s1_cal_fin0', 's1_cal_fin1'),
        'mid0': ('s1_cal_mid0', 's1_cal_mid1'), 'rec0': ('s1_cal_rec0', 's1_cal_rec1')},
    2: {'fin0': ('s2_cal_fin0', 's2_cal_fin1'), 'fin1': ('s2_cal_fin0', 's2_cal_fin1'),
        'mid0': ('s2_cal_mid0', 's2_cal_mid1'), 'mid1': ('s2_cal_mid0', 's2_cal_mid1')},
}
FINAL_BITS = {0: ('fin0', 'fin1', 'rec0'), 1: ('fin0', 'fin1', 'rec0'), 2: ('fin0', 'fin1')}

# step arm -> (reference arm, quantities corrected by it)
REFERENCE_MAP = {
    1: {'Ustep': ('refU', ('A',)),
        'Lstep': ('refL', ('second_reading', 'correlation')),
        'Lsteprec': ('refLrec', ('second_reading', 'correlation'))},
    2: {'Nstepz': ('refNz', ('P1', 'P2')),
        'Nstepx': ('refNx', ('X',))},
}

ZERO_T_CAVEAT = ('consistency check of how well the vacuum was prepared and read, not a thermometer: on a '
                 'device the ratio also absorbs readout and kick errors (a 1% misread of the look shifts it '
                 'by about 2%), and the two-term fit form leaves a small offset, so compare with the same '
                 'procedure applied to the predicted numbers')


# ----------------------------------------------------------------------------------------------
# converters
# ----------------------------------------------------------------------------------------------
def key_from_bits(bits_by_reg):
    """{'mid': '0', 'fin': '10'} -> 'mid=0 fin=10' (registers in the order mid, fin, rec)."""
    unknown = set(bits_by_reg) - set(REG_ORDER)
    if unknown:
        raise ValueError('unknown register(s): %s' % sorted(unknown))
    return ' '.join('%s=%s' % (r, bits_by_reg[r]) for r in REG_ORDER if r in bits_by_reg)


def counts_from_register_bitstrings(bits_by_reg, sizes=None):
    """Join per-register shot lists into joint counts.  bits_by_reg = {'mid': [...], 'fin': [...]}: one bit
    string per shot, most significant bit first (SamplerV2: data.<reg>.get_bitstrings()), shots in the same
    order in every register.  sizes (optional) = {reg: n_bits} to check widths.  Returns {key: count}."""
    regs = [r for r in REG_ORDER if r in bits_by_reg]
    if set(bits_by_reg) - set(regs):
        raise ValueError('unknown register(s): %s' % sorted(set(bits_by_reg) - set(regs)))
    lens = {len(bits_by_reg[r]) for r in regs}
    if len(lens) != 1:
        raise ValueError('registers hold different numbers of shots: %s' % {r: len(bits_by_reg[r]) for r in regs})
    out = {}
    for shot in zip(*(bits_by_reg[r] for r in regs)):
        for r, s in zip(regs, shot):
            if not s or set(s) - {'0', '1'}:
                raise ValueError('not a bit string: %r (register %s)' % (s, r))
            if sizes is not None and len(s) != sizes[r]:
                raise ValueError('register %s has width %d, expected %d' % (r, len(s), sizes[r]))
        k = ' '.join('%s=%s' % (r, s) for r, s in zip(regs, shot))
        out[k] = out.get(k, 0) + 1
    return out


def counts_from_joined(counts, register_names_in_circuit_order):
    """qiskit's joined counts ('rec fin mid': space-separated, the last register of the circuit leftmost)
    -> {key: count} in this module's format."""
    names = list(register_names_in_circuit_order)
    out = {}
    for k, v in counts.items():
        parts = k.split(' ')
        if len(parts) != len(names):
            raise ValueError('key %r does not match registers %s' % (k, names))
        bits = dict(zip(reversed(names), parts))
        kk = key_from_bits(bits)
        out[kk] = out.get(kk, 0) + v
    return out


def make_data(stage, layouts, variant=None):
    """layouts = {name: {circuit_id: counts}} or {name: {'counts': ..., 'physical_qubits': ...}}."""
    lay = {}
    for name, v in layouts.items():
        if 'counts' in v and isinstance(v['counts'], dict) and all(isinstance(x, dict) for x in v['counts'].values()):
            lay[name] = dict(v)
        else:
            lay[name] = {'counts': dict(v)}
    d = {'format': FORMAT, 'stage': int(stage), 'layouts': lay}
    if variant is not None:
        d['variant'] = variant
    return d


# ----------------------------------------------------------------------------------------------
# predictions and lightweight circuit descriptions
# ----------------------------------------------------------------------------------------------
class SpecView:
    """What su3quantities.quantities() reads from a circuit (stage, arm, basis, registers, meta), taken from
    one entry of the stored predictions_stage<k>.json, so that the analysis needs no circuit objects (and no
    qiskit).  Every entry carries 'registers' and 'meta'; an entry without them is refused."""
    __slots__ = ('id', 'stage', 'arm', 'g2', 'param', 'basis', 'quantities', 'registers', 'meta', 'scored')

    def __init__(self, cid, stage, entry):
        for k in ('registers', 'meta'):
            if k not in entry:
                raise ValueError('prediction entry %s has no %r: regenerate the predictions' % (cid, k))
        self.id = cid
        self.stage = stage
        self.arm = entry['arm']
        self.g2 = entry.get('g2')
        self.param = entry.get('param')
        self.basis = entry.get('basis', 'z')
        self.quantities = tuple(entry.get('scored_quantities', ()))
        self.scored = bool(entry.get('scored'))
        regs = entry['registers']
        self.registers = {r: int(regs[r]) for r in REG_ORDER if r in regs}
        self.meta = {k: v for k, v in entry['meta'].items() if v is not None}


def load_predictions(stage, folder=None):
    """The stored predictions of a stage (predictions/predictions_stage<stage>.json), as written by
    su3predict.write_all: every circuit entry holds its distribution, quantities, registers and meta.
    The sha256 of the file is recorded under 'source_files'."""
    folder = folder or os.path.join(os.path.dirname(_HERE), 'predictions')
    p = os.path.join(folder, 'predictions_stage%d.json' % stage)
    with open(p) as f:
        doc = json.load(f)
    doc['source_files'] = {os.path.basename(p): MF.sha256_file(p)}
    return doc


def default_params(stage):
    tol = MF.PARAMS['tolerances']
    tau = tol['tau%d' % stage] if stage in (1, 2) else None
    return {
        'tau': tau,
        'tau_status': tol['status'] if tau is not None else 'no tolerance (Stage 0 has its own rule)',
        'reference_floor': STEP_REFERENCE_FLOOR,
        'nboot': DEFAULT_NBOOT,
        'seed': DEFAULT_SEED,
        'stage1_variant': 'look',
        'stage2_looked_dropped': False,
        'readout_max': MF.PARAMS['stage0_rule']['final_readout_error_max'],
        'agreement_min': MF.PARAMS['stage0_rule']['look_repeat_agreement_min'],
        'omega_range': (0.5, 8.0),
        'expected_layouts': MF.PARAMS['placement']['layouts_per_stage'],
        'omitted_arms': [],
        'omitted_reason': None,
        'z3_comparison': True,
        'z3_params': None,
    }


# ----------------------------------------------------------------------------------------------
# readout
# ----------------------------------------------------------------------------------------------
def _bits_of(registers):
    """Classical bits in key-string order: (reg, i), each register most significant bit first."""
    return [(r, i) for r in REG_ORDER if r in registers for i in range(registers[r] - 1, -1, -1)]


def _bit_from_key(key, reg, i):
    for part in key.split(' '):
        name, s = part.split('=')
        if name == reg:
            return int(s[len(s) - 1 - i])
    raise KeyError(reg)


def _frac_bit1(counts, reg, i):
    tot = float(sum(counts.values()))
    if tot <= 0:
        return None
    return sum(w for k, w in counts.items() if _bit_from_key(k, reg, i) == 1) / tot


def _mat_bit(label):
    """('fin', 1) for 'fin1', ('mid', 0) for 'mid0@q1'."""
    core = label.split('@')[0]
    return core[:-1], int(core[-1])


def readout_errors(stage, counts):
    """{label: {'e0', 'e1', 'cal0', 'cal1'}} for every classical bit of the stage whose calibration circuits
    are present (CAL_SOURCES), from the raw counts of one layout; also a list of problems."""
    out, problems = {}, []
    for label, (c0, c1) in CAL_SOURCES[stage].items():
        if c0 not in counts or c1 not in counts:
            continue
        reg, i = _mat_bit(label)
        p0 = _frac_bit1(counts[c0], reg, i)
        p1 = _frac_bit1(counts[c1], reg, i)
        if p0 is None or p1 is None:
            problems.append('calibration of %s: %s or %s has no shots' % (label, c0, c1))
            continue
        e = {'e0': p0, 'e1': 1.0 - p1, 'cal0': c0, 'cal1': c1}
        if 1.0 - e['e0'] - e['e1'] <= MIN_READOUT_CONTRAST:
            problems.append('readout matrix of %s not invertible (e0 = %.4f, e1 = %.4f)' % (label, e['e0'], e['e1']))
            e['invertible'] = False
        else:
            e['invertible'] = True
        out[label] = e
    return out, problems


def matrix_label(stage, spec, reg, i):
    if stage == 0 and reg == 'mid':
        return 'mid0@q%d' % spec.meta['qubit']
    return '%s%d' % (reg, i)


def readout_matrix(e0, e1):
    return np.array([[1.0 - e0, e1], [e0, 1.0 - e1]])


def correct_distribution(counts, registers, mats):
    """Tensored inversion.  counts: {key: weight}; registers: {reg: size}; mats: {(reg, i): 2x2 M}.
    Returns {key: quasi-probability} over every outcome of the registers (sums to 1; entries may be
    negative; no clipping)."""
    bits = _bits_of(registers)
    n = len(bits)
    T = np.zeros([2] * n)
    tot = 0.0
    for k, w in counts.items():
        idx = []
        for part in k.split(' '):
            idx.extend(int(c) for c in part.split('=')[1])
        if len(idx) != n:
            raise ValueError('key %r does not match registers %s' % (k, registers))
        T[tuple(idx)] += float(w)
        tot += float(w)
    if tot <= 0:
        return None
    T /= tot
    for ax, b in enumerate(bits):
        Minv = np.linalg.inv(mats[b])
        T = np.moveaxis(np.tensordot(Minv, T, axes=([1], [ax])), 0, ax)
    out = {}
    for flat in range(2 ** n):
        idx = tuple((flat >> (n - 1 - j)) & 1 for j in range(n))
        parts, j = [], 0
        for r in REG_ORDER:
            if r in registers:
                parts.append('%s=%s' % (r, ''.join(str(x) for x in idx[j:j + registers[r]])))
                j += registers[r]
        out[' '.join(parts)] = float(T[idx])
    return out


# ----------------------------------------------------------------------------------------------
# one layout
# ----------------------------------------------------------------------------------------------
def _numeric(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v is not None and math.isfinite(v)


def _layout_eval(stage, counts, specs, preds, floor, want_raw=True):
    errs, problems = readout_errors(stage, counts)
    raw, rc = {}, {}
    for cid, spec in specs.items():
        c = counts.get(cid)
        if c is None or sum(c.values()) <= 0:
            continue
        if want_raw:
            raw[cid] = Q.quantities(spec, c)
        mats, ok = {}, True
        for (reg, i) in _bits_of(spec.registers):
            lab = matrix_label(stage, spec, reg, i)
            e = errs.get(lab)
            if e is None or not e['invertible']:
                ok = False
                break
            mats[(reg, i)] = readout_matrix(e['e0'], e['e1'])
        if not ok:
            continue
        rc[cid] = Q.quantities(spec, correct_distribution(c, spec.registers, mats))
    val, refinfo = {}, {}
    for cid, q in rc.items():
        val[cid] = dict(q)
    for cid, spec in specs.items():
        rule = REFERENCE_MAP.get(stage, {}).get(spec.arm)
        if rule is None:
            continue
        ref_id = MF.make_id(stage, rule[0], spec.g2, spec.param)
        refinfo[cid] = {}
        for qn in rule[1]:
            ref_pred = preds['circuits'][ref_id]['quantities'][qn] if ref_id in preds['circuits'] else None
            ref_meas = rc.get(ref_id, {}).get(qn)
            meas = rc.get(cid, {}).get(qn)
            if meas is None or ref_meas is None or ref_pred is None or abs(ref_meas) < floor:
                v = None
            else:
                v = meas * ref_pred / ref_meas
            refinfo[cid][qn] = {'reference': ref_id, 'reference_predicted': ref_pred,
                                'reference_measured': ref_meas, 'readout_corrected': meas, 'value': v}
            if cid in val:
                val[cid][qn] = v
    return {'readout': errs, 'problems': problems, 'raw': raw, 'rc': rc, 'val': val, 'ref': refinfo,
            'shots': {cid: float(sum(c.values())) for cid, c in counts.items()}}


def _average(layout_evals, specs):
    names = list(layout_evals)
    avg = {}
    for cid in specs:
        qs = [layout_evals[n]['val'].get(cid) for n in names]
        if any(q is None for q in qs) or not qs:
            avg[cid] = {}
            continue
        keys = set(qs[0])
        out = {}
        for k in keys:
            vs = [q.get(k) for q in qs]
            if all(_numeric(v) for v in vs):
                out[k] = float(np.mean(vs))
            elif all(v is None or _numeric(v) for v in vs):
                out[k] = None
        avg[cid] = out
    return avg


# ----------------------------------------------------------------------------------------------
# fits (reported only)
# ----------------------------------------------------------------------------------------------
def _ls_cos(t, y, w):
    """a, b, rss of y = a + b cos(w t) for an array of w (closed-form normal equations)."""
    C = np.cos(np.outer(np.atleast_1d(w), t))
    n = float(len(t))
    Sc, Scc = C.sum(1), (C * C).sum(1)
    Sy, Scy, Syy = y.sum(), C @ y, float(y @ y)
    det = n * Scc - Sc * Sc
    with np.errstate(divide='ignore', invalid='ignore'):
        b = np.where(det > 1e-12, (n * Scy - Sc * Sy) / det, 0.0)
    a = (Sy - b * Sc) / n
    rss = Syy - a * Sy - b * Scy
    return a, b, rss


def fit_cosine(t, y, lo=0.5, hi=8.0, step=0.002):
    """Least squares of y = a + b cos(w t) over w in [lo, hi] (grid of the given step, then golden-section
    refinement around the best grid point); a, b linear at each w.  Returns {'omega', 'a', 'b', 'rss'}, or
    None if a value is missing."""
    if any(v is None for v in y):
        return None
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    grid = np.arange(lo, hi + step / 2, step)
    w0 = float(grid[int(np.argmin(_ls_cos(t, y, grid)[2]))])
    a, b = max(lo, w0 - step), min(hi, w0 + step)
    f = lambda w: float(_ls_cos(t, y, w)[2][0])  # noqa: E731
    g = (math.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    for _ in range(50):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    w = (a + b) / 2
    aa, bb, rr = _ls_cos(t, y, w)
    return {'omega': w, 'a': float(aa[0]), 'b': float(bb[0]), 'rss': float(rr[0])}


def _cos_amp(t, y, w):
    A = np.column_stack([np.ones(len(t)), np.cos(w * np.asarray(t, float))])
    coef, *_ = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)
    return float(coef[1])


def _sin_amp(t, y, w):
    s = np.sin(w * np.asarray(t, float))
    return float(np.dot(s, np.asarray(y, float)) / np.dot(s, s))


def zero_temperature_ratio(tC, C, tS, S, w):
    """Sine weight of S(t) over cosine weight of C(t) at frequency w (1 for a vacuum, for each frequency)."""
    if w is None or any(v is None for v in C) or any(v is None for v in S):
        return None
    c1 = _cos_amp(tC, C, w)
    return _sin_amp(tS, S, w) / c1 if c1 != 0 else None


# ----------------------------------------------------------------------------------------------
# derived (reported-only) numbers from layout-averaged values
# ----------------------------------------------------------------------------------------------
def _g(q, cid, name):
    return q.get(cid, {}).get(name) if q.get(cid) else None


def _sub(a, b):
    return None if a is None or b is None else a - b


def _half_sum(a, b):
    return None if a is None or b is None else (a + b) / 2


def _derived(stage, avg, preds, params, with_pred=True):
    """Flat {name: value} of the reported comparisons: 'meas|...' from the averaged values (avg) and, with
    with_pred, 'pred|...' from the same procedure applied to the predicted numbers."""
    pq = {cid: e['quantities'] for cid, e in preds['circuits'].items()}
    srcs = ((avg, 'meas'), (pq, 'pred')) if with_pred else ((avg, 'meas'),)
    out = {}
    if stage == 1:
        Larm = 'Lrec' if params['stage1_variant'] == 'recorded' else 'L'
        T5 = list(MOD.STAGE1_TIMES)
        T6 = T5 + [MOD.STAGE1_EXTRA_TIME]
        lo, hi = params['omega_range']
        for g2 in MOD.STAGE1_COUPLINGS:
            gt = MF.gtag(g2)
            U = MF.make_id(1, 'U', g2)
            for src, tag in srcs:
                for t in T5:
                    L = MF.make_id(1, Larm, g2, t)
                    sec = _g(src, L, 'second_reading')
                    kick = _half_sum(_g(src, MF.make_id(1, 'Kp', g2, t), 'A'), _g(src, MF.make_id(1, 'Km', g2, t), 'A'))
                    flip = _half_sum(_g(src, MF.make_id(1, 'F', g2, t), 'A'), _g(src, U, 'A'))
                    tt = MF.ttag(t)
                    out['%s|kick_half_sum_minus_L_second|%s|%s' % (tag, gt, tt)] = _sub(kick, sec)
                    out['%s|flip_average_minus_L_second|%s|%s' % (tag, gt, tt)] = _sub(flip, sec)
                    out['%s|kick_half_sum|%s|%s' % (tag, gt, tt)] = kick
                    out['%s|flip_average|%s|%s' % (tag, gt, tt)] = flip
                    out['%s|L_second_reading|%s|%s' % (tag, gt, tt)] = sec
                    Sv = _sub(_g(src, MF.make_id(1, 'Km', g2, t), 'A'), _g(src, MF.make_id(1, 'Kp', g2, t), 'A'))
                    out['%s|S|%s|%s' % (tag, gt, tt)] = None if Sv is None else Sv / 2
                for t in MOD.STAGE1_IDLE_TIMES:
                    out['%s|idle_minus_U|%s|%s' % (tag, gt, MF.ttag(t))] = _sub(
                        _g(src, MF.make_id(1, 'I', g2, t), 'A'), _g(src, U, 'A'))
                C6 = [_g(src, MF.make_id(1, Larm, g2, t), 'correlation') for t in T6]
                fit = fit_cosine(T6, C6, lo, hi)
                w = fit['omega'] if fit else None
                out['%s|omega_fit|%s' % (tag, gt)] = w
                S5 = [out['%s|S|%s|%s' % (tag, gt, MF.ttag(t))] for t in T5]
                out['%s|zero_T_ratio|%s' % (tag, gt)] = zero_temperature_ratio(T6, C6, T5, S5, w)
            if g2 == MOD.STAGE1_TWIN_COUPLING:
                for src, tag in srcs:
                    C6 = [_g(src, MF.make_id(1, 'Z3L', g2, t), 'correlation') for t in T6]
                    fit = fit_cosine(T6, C6, lo, hi)
                    out['%s|omega_fit_Z3L|%s' % (tag, gt)] = fit['omega'] if fit else None
    elif stage == 2:
        for g2 in MOD.STAGE2_COUPLINGS:
            gt = MF.gtag(g2)
            for src, tag in srcs:
                gx = _g(src, MF.make_id(2, 'Gx', g2), 'X')
                fl = _half_sum(_g(src, MF.make_id(2, 'F', g2), 'X'), gx)
                out['%s|flip_average_X|%s' % (tag, gt)] = fl
                out['%s|flip_average_minus_M_X|%s' % (tag, gt)] = _sub(fl, _g(src, MF.make_id(2, 'M', g2), 'X'))
                out['%s|idle_minus_Gx_X|%s' % (tag, gt)] = _sub(_g(src, MF.make_id(2, 'I', g2), 'X'), gx)
    return out


# ----------------------------------------------------------------------------------------------
# rules
# ----------------------------------------------------------------------------------------------
def stage_rule(rows, tau, verdict_possible=True):
    """D = max |average - predicted| over the rows not marked dropped; PASS iff every such row has a value
    and D <= tau (+1e-12 for rounding).  Returns {'D', 'worst', 'missing', 'n_scored', 'verdict'}."""
    used = [r for r in rows if not r.get('dropped')]
    missing = [r['name'] for r in used if r.get('average') is None]
    diffs = [(abs(r['average'] - r['predicted']), r['name']) for r in used if r.get('average') is not None]
    D, worst = (max(diffs) if diffs else (None, None))
    passed = bool(used) and not missing and D is not None and D <= tau + RULE_SLACK
    if not verdict_possible:
        verdict = 'NO VERDICT'
    else:
        verdict = 'PASS' if passed else 'FAIL'
    return {'D': D, 'worst': worst, 'missing': missing, 'n_scored': len(used), 'tau': tau, 'verdict': verdict}


# ----------------------------------------------------------------------------------------------
# bootstrap
# ----------------------------------------------------------------------------------------------
def _is_integer_counts(layouts):
    for lay in layouts.values():
        for c in lay.values():
            for v in c.values():
                if float(v) != int(v) or v < 0:
                    return False
    return True


def _resample(counts, rng):
    out = {}
    for cid, c in counts.items():
        keys = list(c)
        n = int(sum(c.values()))
        if n <= 0:
            out[cid] = dict(c)
            continue
        p = np.array([c[k] for k in keys], float) / n
        draw = rng.multinomial(n, p)
        out[cid] = {k: int(v) for k, v in zip(keys, draw) if v}
    return out


def _flat(stage, evals, avg, derived, scored_ids):
    f = {}
    for lay, ev in evals.items():
        for cid, q in ev['val'].items():
            for k, v in q.items():
                if _numeric(v):
                    f['%s|%s|%s' % (lay, cid, k)] = v
        if stage == 0:
            for cid, q in ev['raw'].items():
                for k, v in q.items():
                    if _numeric(v):
                        f['%s|raw|%s|%s' % (lay, cid, k)] = v
        for lab, e in ev['readout'].items():
            f['%s|readout|%s|e0' % (lay, lab)] = e['e0']
            f['%s|readout|%s|e1' % (lay, lab)] = e['e1']
    for cid, q in avg.items():
        for k, v in q.items():
            if _numeric(v):
                f['avg|%s|%s' % (cid, k)] = v
    for k, v in derived.items():
        if _numeric(v):
            f['derived|%s' % k] = v
    return f


# ----------------------------------------------------------------------------------------------
# the stage analysis
# ----------------------------------------------------------------------------------------------
def _point(stage, layouts, specs, preds, params, want_raw=True, with_pred=True):
    evals = {n: _layout_eval(stage, c, specs, preds, params['reference_floor'], want_raw)
             for n, c in layouts.items()}
    avg = _average(evals, specs)
    der = _derived(stage, avg, preds, params, with_pred)
    return evals, avg, der


def _row(name, cid, q, pred, evals, avg, sd, ref=True):
    meas = {lay: ev['val'].get(cid, {}).get(q) if ev['val'].get(cid) else None for lay, ev in evals.items()}
    a = avg.get(cid, {}).get(q) if avg.get(cid) else None
    vals = [v for v in meas.values() if v is not None]
    row = {'name': name, 'circuit': cid, 'quantity': q, 'predicted': pred, 'measured': meas, 'average': a,
           'difference': None if a is None or pred is None else a - pred,
           'has_value': a is not None,
           'layout_spread': (max(vals) - min(vals)) if len(vals) == len(meas) and len(vals) > 1 else None,
           'bootstrap_sd': {lay: sd.get('%s|%s|%s' % (lay, cid, q)) for lay in evals},
           }
    row['bootstrap_sd']['average'] = sd.get('avg|%s|%s' % (cid, q))
    if ref:
        info = {lay: ev['ref'].get(cid, {}).get(q) for lay, ev in evals.items()}
        if any(v is not None for v in info.values()):
            row['reference'] = info
    return row


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return v if math.isfinite(v) else None
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def analyze_stage(stage, data, predictions=None, params=None):
    """Analyse one stage job.  data in the INPUT FORMAT of the module docstring; predictions as returned by
    load_predictions(stage) (loaded if None); params as default_params(stage), any key overridable.
    Returns a JSON-serialisable dict: scored table, verdict, readout, reported table, comparisons, problems."""
    p = default_params(stage)
    p.update(params or {})
    rnd = None if p.get('round') is None else _round_of(p['round'])      # a fault of the caller: refused at once
    preds = predictions if predictions is not None else load_predictions(stage)
    problems = []
    if data.get('format', FORMAT) != FORMAT:
        problems.append('unknown data format %r' % data.get('format'))
    if int(data.get('stage', stage)) != stage or int(preds.get('stage', stage)) != stage:
        raise ValueError('stage mismatch: data %r, predictions %r, asked %r' % (data.get('stage'), preds.get('stage'), stage))
    specs = {cid: SpecView(cid, stage, e) for cid, e in preds['circuits'].items()}
    layouts = {}
    for name, lay in data['layouts'].items():
        c = lay['counts'] if 'counts' in lay else lay
        unknown = sorted(set(c) - set(specs))
        if unknown:
            problems.append('layout %s: %d unknown circuit id(s) ignored: %s' % (name, len(unknown), ', '.join(unknown[:10])))
        layouts[name] = {cid: dict(v) for cid, v in c.items() if cid in specs}
    cands = None
    if stage == 0 and p.get('candidates') is not None:
        # round 2 (BC3): the pinned candidates in pinned order; the layouts (and so the bootstrap's draws) follow it
        cands = pinned_candidates(p['candidates'])
        shots_sent(p)              # a fault of the caller is refused before any work
        order = [c['label'] for c in cands if c['label'] in layouts] + [n for n in layouts if n not in
                                                                         {c['label'] for c in cands}]
        layouts = {n: layouts[n] for n in order}
        layouts_ok = True          # the data set is judged by the candidate rule (R7), not by a count
    else:
        layouts_ok = len(layouts) == p['expected_layouts']
        if not layouts_ok:
            problems.append('%d layout(s) given, %d expected' % (len(layouts), p['expected_layouts']))

    if stage == 1:
        variant = p['stage1_variant']
        scored = MF.scored_names(1, variant)
    elif stage == 2:
        variant = 'look'
        scored = MF.scored_names(2)
    else:
        variant = None
        scored = []
    dropped_arms = list(p.get('omitted_arms') or [])
    if stage == 2 and p['stage2_looked_dropped']:
        dropped_arms += [a for a in LOOKED_ARMS_STAGE2 if a not in dropped_arms]
    all_needed = _needed_ids(stage, variant, specs)
    needed = [cid for cid in all_needed if specs[cid].arm not in dropped_arms]
    dropped_ids = [cid for cid in all_needed if specs[cid].arm in dropped_arms]
    for name, c in layouts.items():
        miss = [cid for cid in needed if cid not in c or sum(c[cid].values()) <= 0]
        if miss:
            problems.append('layout %s: %d circuit(s) missing or without shots: %s' % (name, len(miss), ', '.join(miss[:12])))

    evals, avg, der = _point(stage, layouts, specs, preds, p)
    for name, ev in evals.items():
        problems.extend('layout %s: %s' % (name, x) for x in ev['problems'])

    # bootstrap
    nboot = int(p['nboot'])
    sd, boot_note = {}, None
    if nboot > 0 and layouts:
        if not _is_integer_counts(layouts):
            boot_note = 'counts are not integers: no bootstrap'
        else:
            rng = np.random.default_rng(p['seed'])
            base = _flat(stage, evals, avg, der, scored)
            acc = {k: [] for k in base}
            for _ in range(nboot):
                rl = {n: _resample(c, rng) for n, c in layouts.items()}
                e2, a2, d2 = _point(stage, rl, specs, preds, p, want_raw=(stage == 0), with_pred=False)
                f2 = _flat(stage, e2, a2, d2, scored)
                for k in acc:
                    v = f2.get(k)
                    if v is not None:
                        acc[k].append(v)
            for k, vs in acc.items():
                sd[k] = float(np.std(vs, ddof=1)) if len(vs) > 1 else None
            boot_note = ('multinomial over shots within each layout, every circuit (calibration included) '
                         'resampled; %d replicates, seed %d; no randomisation-to-randomisation variance' % (nboot, p['seed']))

    result = {
        'framing': FRAMING, 'stage': stage, 'variant': variant, 'layouts': list(layouts),
        'physical_qubits': ({n: data['layouts'][n].get('physical_qubits') for n in layouts} if cands is not None
                            else {n: lay.get('physical_qubits') for n, lay in data['layouts'].items()}),
        'params': {k: (list(v) if isinstance(v, tuple) else v) for k, v in p.items()},
        'prediction_sources': preds.get('source_files'),
        'shots': {n: {cid: ev['shots'].get(cid) for cid in specs if cid in ev['shots']} for n, ev in evals.items()},
        'readout': {n: ev['readout'] for n, ev in evals.items()},
        'readout_sd': {n: {lab: {'e0': sd.get('%s|readout|%s|e0' % (n, lab)), 'e1': sd.get('%s|readout|%s|e1' % (n, lab))}
                           for lab in ev['readout']} for n, ev in evals.items()},
        'bootstrap': boot_note,
    }
    if rnd is not None:
        result['round'] = rnd      # only with params['round']: a result without it is round 1's, unchanged
    if dropped_ids:
        reasons = []
        if stage == 2 and p['stage2_looked_dropped']:
            reasons.append('looked arms %s dropped by Stage 0 (poor repeat agreement)' % ', '.join(LOOKED_ARMS_STAGE2))
        if p.get('omitted_arms'):
            reasons.append('arms %s left out of the job: %s' % (', '.join(p['omitted_arms']),
                                                                 p.get('omitted_reason') or 'pre-registered consequence'))
        result['dropped_circuits'] = {'ids': dropped_ids, 'reason': '; '.join(reasons),
                                      'note': 'dropped by a pre-registered consequence: not missing, not a deviation'}
    if stage == 0 and cands is not None:
        res0 = _stage0_candidates_result(cands, evals, layouts, data['layouts'], specs, preds, p, sd)
        problems.extend(res0['data_set_problems'])
        problems.extend(res0.pop('_internal_problems'))
        result.update(res0)
    elif stage == 0:
        result.update(_stage0_result(evals, specs, preds, p, sd))
    else:
        dropped = stage == 2 and bool(p['stage2_looked_dropped'])
        rows = []
        for nm in scored:
            cid, q = nm.split(':')
            pred = preds['circuits'][cid]['quantities'][q]
            r = _row(nm, cid, q, pred, evals, avg, sd)
            if dropped and specs[cid].arm in ('M', 'T'):
                r['dropped'] = True
            rows.append(r)
        # SPEC amendment 11.10: the rule averages exactly two layouts; any other number gets no verdict
        rule = stage_rule(rows, p['tau'], verdict_possible=not dropped and layouts_ok)
        result['scored'] = rows
        result['rule'] = rule
        result['verdict'] = rule['verdict']
        notes = []
        if not layouts_ok:
            notes.append('%d layout(s) given, %d expected: no verdict (SPEC amendment 11.10)' % (
                len(layouts), p['expected_layouts']))
        if dropped:
            notes.append('Stage 0 dropped the looked arms (M, T): reported without a verdict')
        if notes:
            result['verdict_note'] = '; '.join(notes)
        result['reported'] = _reported_rows(stage, specs, preds, evals, avg, sd, set(scored))
        result['comparisons'] = _comparisons(stage, der, sd, preds, p, specs, evals, avg)
        if p.get('z3_comparison'):
            result['z3_comparison'] = z3_comparison_of(result, stage, p.get('z3_params'))
    result['problems'] = problems
    return _clean(result)


LOOKED_ARMS_STAGE2 = ('M', 'T')


def scored_measured(result):
    """{scored name: average} of an analysis result, leaving out dropped rows and numbers without a value."""
    return {r['name']: r['average'] for r in result.get('scored', [])
            if not r.get('dropped') and r.get('average') is not None}


def z3_comparison_of(result, stage_or_both, z3_params=None, other=None):
    """su3z3.z3_comparison of the scored averages of `result` (and of `other`, for the joint comparison
    'both'); reported without a verdict.  Never raises: a failure is returned as {'error': ...}."""
    import time as _time
    t0 = _time.time()
    try:
        import su3z3 as Z
        meas = scored_measured(result)
        if other is not None:
            meas.update(scored_measured(other))
        out = Z.z3_comparison(meas, stage_or_both, z3_params)
        out['verdict'] = 'none (SPEC amendment 7b: reported without a verdict, never part of a rule)'
        out['range'] = 'stated range 0 < e <= 40, |x| <= 15' if not z3_params else 'search settings %s' % (z3_params,)
    except Exception as e:     # noqa: BLE001 -- the comparison must never change the analysis
        out = {'error': '%s: %s' % (type(e).__name__, e), 'stage': stage_or_both,
               'verdict': 'none (the comparison failed; nothing else is affected)'}
    out['seconds'] = round(_time.time() - t0, 1)
    return out


def format_z3_comparison(z):
    """Plain-text lines of a z3_comparison_of() result."""
    if not z:
        return []
    if z.get('error'):
        return ['Z3 comparison (reported, no verdict): failed: %s' % z['error']]
    L = ['Z3 theories of the same form, couplings free on the %s (reported, no verdict):' % z.get('range', 'stated range')]
    if z.get('numbers'):
        L.append('  Z3 numbers compared %s' % z['numbers'])
    for key, f in sorted((z.get('fits') or {}).items()):
        b = f['best_z3']
        tw = f['twin_same_couplings']
        L.append('  %-14s n=%2d  best Z3 e=%.4f x=%+.4f: largest |Z3 - measured| %.4f (%s); SU(3): %.4f; '
                 'twin at the same couplings: %.4f' % (
                     key, f['n'], b['e'], b['x'], b['max_difference_from_measured'], b['worst'],
                     f['su3']['max_difference_from_measured'], tw['max_difference_from_measured']))
        if b.get('max_difference_raw_from_measured') is not None:
            L.append('  %-14s       the same best theory with its raw numbers (no reference correction): %.4f (%s); '
                     'twin raw: %s' % ('', b['max_difference_raw_from_measured'], b.get('worst_raw'),
                                       _f(tw.get('max_difference_raw_from_measured'), 0)))
        for u in f.get('unlooked_x') or []:
            L.append('  %-14s       unlooked X of %s (raw, reported): best Z3 %+.4f, SU(3) %+.4f, twin %+.4f' % (
                '', u['name'].split(':')[0], u['best_z3_raw'], u['su3'], u['twin_raw']))
    return L


def _needed_ids(stage, variant, specs):
    """Every circuit of the stage's full list (Stage 1: the 'look' or the 'recorded' list); analyze_stage
    then sets apart the circuits of dropped or omitted arms."""
    out = []
    for cid, s in specs.items():
        if stage == 1:
            rec_arm = s.arm in ('Lrec', 'Lsteprec', 'refLrec', 'cal_rec0', 'cal_rec1')
            look_only = s.arm in ('L', 'Lstep', 'refL')
            if variant == 'look' and rec_arm:
                continue
            if variant == 'recorded' and look_only:
                continue
        out.append(cid)
    return out


def _reported_rows(stage, specs, preds, evals, avg, sd, scored):
    rows = []
    for cid, s in specs.items():
        if s.meta.get('calibration'):
            continue
        pq = preds['circuits'][cid]['quantities']
        for q, pv in pq.items():
            if q.startswith('bit1_') or not _numeric(pv) or ('%s:%s' % (cid, q)) in scored:
                continue
            if not any(ev['val'].get(cid) for ev in evals.values()):
                continue
            r = _row('%s:%s' % (cid, q), cid, q, pv, evals, avg, sd)
            r['twin'] = bool(s.meta.get('twin'))
            rows.append(r)
    return rows


def _comparisons(stage, der, sd, preds, p, specs, evals, avg):
    def pair(name):
        m, pr = der.get('meas|' + name), der.get('pred|' + name)
        return {'measured': m, 'predicted': pr, 'difference': _sub(m, pr), 'bootstrap_sd': sd.get('derived|meas|' + name)}

    out = {'note': 'reported only; never part of a rule'}
    if stage == 1:
        ident, freq, zt = [], [], []
        for g2 in MOD.STAGE1_COUPLINGS:
            gt = MF.gtag(g2)
            for t in MOD.STAGE1_TIMES:
                tt = MF.ttag(t)
                ident.append(dict(name='kick half-sum minus L second reading %s %s' % (gt, tt),
                                  **pair('kick_half_sum_minus_L_second|%s|%s' % (gt, tt))))
                ident.append(dict(name='flip average (F+U)/2 minus L second reading %s %s' % (gt, tt),
                                  **pair('flip_average_minus_L_second|%s|%s' % (gt, tt))))
                ident.append(dict(name='response S = (Km-Kp)/2 %s %s' % (gt, tt), **pair('S|%s|%s' % (gt, tt))))
            for t in MOD.STAGE1_IDLE_TIMES:
                tt = MF.ttag(t)
                ident.append(dict(name='idle I minus U %s %s' % (gt, tt), **pair('idle_minus_U|%s|%s' % (gt, tt))))
            w = pair('omega_fit|%s' % gt)
            twin_w = MOD.first_frequency(g2, twin=True)
            model_w = MOD.first_frequency(g2)
            sdw = w['bootstrap_sd']
            f = dict(coupling=g2, fitted_omega=w['measured'], fitted_omega_sd=sdw,
                     same_fit_on_predicted=w['predicted'], model_first_frequency=model_w,
                     twin_first_frequency=twin_w,
                     distance_from_twin=_sub(w['measured'], twin_w),
                     distance_from_twin_in_sd=(_sub(w['measured'], twin_w) / sdw) if (sdw and w['measured'] is not None) else None,
                     distance_from_model=_sub(w['measured'], model_w),
                     form='a + b cos(w t) fitted to the averaged correlation of arm %s at t = %s' % (
                         'Lrec' if p['stage1_variant'] == 'recorded' else 'L',
                         ', '.join('%g' % t for t in list(MOD.STAGE1_TIMES) + [MOD.STAGE1_EXTRA_TIME])))
            if g2 == MOD.STAGE1_TWIN_COUPLING:
                z = pair('omega_fit_Z3L|%s' % gt)
                f['twin_arm_fitted_omega'] = z['measured']
                f['twin_arm_fitted_omega_sd'] = z['bootstrap_sd']
                f['twin_arm_same_fit_on_predicted'] = z['predicted']
            freq.append(f)
            r = pair('zero_T_ratio|%s' % gt)
            zt.append(dict(coupling=g2, measured=r['measured'], measured_sd=r['bootstrap_sd'],
                           same_procedure_on_predicted=r['predicted'], caveat=ZERO_T_CAVEAT))
        out.update(identities=ident, first_frequency=freq, zero_temperature_ratio=zt)
    elif stage == 2:
        ident = []
        for g2 in MOD.STAGE2_COUPLINGS:
            gt = MF.gtag(g2)
            ident.append(dict(name='flip average (F+Gx)/2 X %s (ideal 0)' % gt, **pair('flip_average_X|%s' % gt)))
            ident.append(dict(name='flip average X minus M X %s' % gt, **pair('flip_average_minus_M_X|%s' % gt)))
            ident.append(dict(name='idle I X minus Gx X %s' % gt, **pair('idle_minus_Gx_X|%s' % gt)))
        unused = []
        for cid, s in specs.items():
            for q in ('unused', 'mid_unused', 'unused_given_p1', 'P_q1_1'):
                if q in preds['circuits'][cid]['quantities'] and not s.meta.get('calibration'):
                    unused.append(dict(name='%s:%s' % (cid, q), predicted=preds['circuits'][cid]['quantities'][q],
                                       average=avg.get(cid, {}).get(q) if avg.get(cid) else None))
        out.update(identities=ident, unused_code_word_rates=unused)
    twins = []
    for cid, s in specs.items():
        if not s.meta.get('twin'):
            continue
        main = {'Z3U': ('A',), 'Z3L': ('second_reading', 'correlation'), 'Z3Gz': ('P1', 'P2'),
                'Z3Gx': ('X',), 'Z3T': ('p2_given_p1',)}.get(s.arm, ())
        for q in main:
            twins.append(_row('%s:%s' % (cid, q), cid, q, preds['circuits'][cid]['quantities'][q], evals, avg, sd))
    out['twin_arms'] = twins
    out['twin_max_abs_difference'] = max((abs(r['difference']) for r in twins if r['difference'] is not None), default=None)
    return out


# ----------------------------------------------------------------------------------------------
# Stage 0
# ----------------------------------------------------------------------------------------------
KNOWN_ANSWER = ('s0_known_a', 's0_known_b')


def _stage0_result(evals, specs, preds, p, sd):
    det = [cid for cid, s in specs.items() if s.meta.get('expected') is not None]
    decode, rows = {}, []
    for lay, ev in evals.items():
        decode[lay] = {}
        for cid in det:
            q = ev['raw'].get(cid)
            decode[lay][cid] = {'most_frequent': q.get('most_frequent') if q else None,
                                'expected': specs[cid].meta['expected'],
                                'decodes': bool(q.get('decodes')) if q else False}
    for cid in det:
        pq = preds['circuits'][cid]['quantities']
        for q in ('p_expected', 'repeat_agreement', 'mid_correct', 'mid_placement', 'fin_restored', 'neighbour_coherence'):
            if q not in pq:
                continue
            meas = {lay: (ev['raw'].get(cid) or {}).get(q) for lay, ev in evals.items()}
            vals = [v for v in meas.values() if v is not None]
            a = float(np.mean(vals)) if len(vals) == len(meas) and vals else None
            rows.append({'name': '%s:%s' % (cid, q), 'circuit': cid, 'quantity': q, 'predicted': pq[q],
                         'measured_raw': meas, 'average_raw': a,
                         'difference': None if a is None else a - pq[q],
                         'readout_corrected': {lay: (ev['rc'].get(cid) or {}).get(q) for lay, ev in evals.items()},
                         'bootstrap_sd_raw': {lay: sd.get('%s|raw|%s|%s' % (lay, cid, q)) for lay in evals},
                         'layout_spread': (max(vals) - min(vals)) if len(vals) == len(meas) and len(vals) > 1 else None})
    # readout
    ro_ok, ro_rows = {}, []
    for lay, ev in evals.items():
        ok = True
        for lab in FINAL_BITS[0]:
            e = ev['readout'].get(lab)
            if e is None:
                ok = False
                ro_rows.append({'layout': lay, 'bit': lab, 'e0': None, 'e1': None, 'below_limit': False})
                continue
            below = e['e0'] < p['readout_max'] and e['e1'] < p['readout_max']
            ok = ok and below
            ro_rows.append({'layout': lay, 'bit': lab, 'e0': e['e0'], 'e1': e['e1'], 'below_limit': below})
        for lab in ('mid0@q0', 'mid0@q1'):
            e = ev['readout'].get(lab)
            ro_rows.append({'layout': lay, 'bit': lab, 'e0': e['e0'] if e else None, 'e1': e['e1'] if e else None,
                            'below_limit': None, 'note': 'mid-run read: reported, not in the rule'})
        ro_ok[lay] = ok
    # repeat agreement
    agree = {}
    for lay, ev in evals.items():
        agree[lay] = {}
        for k in (0, 1):
            v = [(ev['raw'].get('s0_mcm_prep%d_%d' % (b, k)) or {}).get('repeat_agreement') for b in (0, 1)]
            agree[lay]['q%d' % k] = (sum(v) / 2) if all(x is not None for x in v) else None
            agree[lay]['q%d_by_prepared' % k] = v
    lo = p['agreement_min']

    def poor(lay, k):
        v = agree[lay]['q%d' % k]
        return v is None or v < lo
    q1_poor = any(poor(l, 1) for l in evals)
    any_poor = any(poor(l, 0) or poor(l, 1) for l in evals)
    others_ok = all(decode[l][c]['decodes'] for l in evals for c in det if c not in KNOWN_ANSWER)
    known_ok = all(decode[l][c]['decodes'] for l in evals for c in det if c in KNOWN_ANSWER)
    readout_ok = bool(evals) and all(ro_ok.values())
    decode_ok = others_ok              # the known-answer circuits are judged separately (amendment 3)
    passed = bool(evals) and decode_ok and readout_ok and len(evals) == p['expected_layouts']
    cons = {
        'stage1_variant': 'recorded' if q1_poor else 'look',
        'stage2_looked_arms': 'dropped' if any_poor else 'kept',
        'gate_randomisation': 'off' if (not known_ok and others_ok) else 'on',
        'rule': ('repeat agreement = mean over mcm_prep0_k and mcm_prep1_k of the raw fraction of runs whose '
                 'mid-run read equals the final read of qubit k, per layout; below %.2f (or no value) on q1 on '
                 'either layout -> recorded variants in Stage 1; below %.2f (or no value) on q0 or q1 on either '
                 'layout -> Stage 2 looked arms dropped, Stage 2 without a verdict; a known-answer circuit not '
                 'decoding on some layout while every other deterministic circuit decodes on every layout -> '
                 'gate randomisation off' % (lo, lo)),
    }
    if not passed:
        cons['note'] = 'Stage 0 did not pass: Stages 1 and 2 are not sent; the consequences are shown for the record'
    fails = [(l, c) for l in evals for c in det if not decode[l][c]['decodes']]
    return {'decoding': decode, 'stage0_rows': rows, 'readout_checks': ro_rows,
            'repeat_agreement': agree, 'consequences': cons,
            'rule': {'decoding_ok': decode_ok, 'known_answer_ok': known_ok, 'final_readout_ok': readout_ok,
                     'failed_decodes': ['%s on %s' % (c, l) for l, c in fails],
                     'readout_max': p['readout_max'], 'agreement_min': lo,
                     'known_answer_circuits': 'judged separately (SPEC amendment 3): a failure alone switches '
                                              'gate randomisation off and does not fail Stage 0'},
            'verdict': 'PASS' if passed else 'FAIL'}


# ----------------------------------------------------------------------------------------------
# Stage 0 of round 2: pinned candidate lines (DESIGN_FINAL R6 to R9, BC3).  Round 1's _stage0_result above is
# unchanged; this rule calls it, on a strict copy of the evaluations, once per candidate and once on the two
# selected lines.  No threshold is written here.
# ----------------------------------------------------------------------------------------------
def _is_int(x):
    return isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_))


def pinned_candidates(cands):
    """The pinned candidates of params['candidates'] as a list of {'label', 'physical_qubits', 'rank'} in the given
    order.  ValueError when the list is not a non-empty list of such dicts with distinct labels and pairwise
    disjoint lines of three distinct integers."""
    if not isinstance(cands, (list, tuple)) or not cands:
        raise ValueError('params["candidates"] must be a non-empty list of {"label", "physical_qubits"} in the pinned '
                         'order, got %r' % (cands,))
    out, seen, used = [], set(), {}
    for c in cands:
        if not isinstance(c, dict) or 'label' not in c or 'physical_qubits' not in c \
                or set(c) - {'label', 'physical_qubits', 'rank'}:
            raise ValueError('a candidate must be {"label", "physical_qubits"[, "rank"]}, got %r' % (c,))
        lab, q = c['label'], c['physical_qubits']
        if not isinstance(lab, str) or not lab:
            raise ValueError('candidate label %r is not a non-empty string' % (lab,))
        if lab in seen:
            raise ValueError('candidate label %r is given twice' % lab)
        if not isinstance(q, (list, tuple)) or len(q) != 3 or not all(_is_int(x) for x in q) or len(set(q)) != 3:
            raise ValueError('candidate %s: physical_qubits %r is not three distinct integers' % (lab, q))
        for x in q:
            if int(x) in used:
                raise ValueError('candidates %s and %s share physical qubit %d' % (used[int(x)], lab, int(x)))
            used[int(x)] = lab
        rank = c.get('rank')
        if rank is not None and not _is_int(rank):
            raise ValueError('candidate %s: rank %r is not an integer' % (lab, rank))
        seen.add(lab)
        out.append({'label': lab, 'physical_qubits': [int(x) for x in q],
                    'rank': None if rank is None else int(rank)})
    return out


def shots_sent(p):
    """params['shots_sent_per_circuit'] (default su3manifest's Stage 0 shots per layout, 1000) as an int; ValueError
    unless it is an integer of at least 1 (a bool, a float, a string or None is refused: a value of 1 or less would
    switch off R6's condition on the runs sent)."""
    sent = p.get('shots_sent_per_circuit', MF.PARAMS['shots']['per_layout']['stage0'])
    if not _is_int(sent) or int(sent) < 1:
        raise ValueError('params["shots_sent_per_circuit"] must be an integer of at least 1, got %r' % (sent,))
    return int(sent)


def _same_qubits(given, pinned):
    if not isinstance(given, (list, tuple)) or len(given) != len(pinned) or not all(_is_int(x) for x in given):
        return False
    return [int(x) for x in given] == list(pinned)


def _canonical_key(key):
    pk = Q.parse_key(key)
    return ' '.join('%s=%s' % (r, pk[r]) for r in REG_ORDER if r in pk)


def _strict_evals(evals, layouts, specs, sent):
    """R6 on a COPY of the per-layout evaluations: a Stage 0 circuit with an expected outcome decodes only when it is
    present, has at least `sent` runs, and its expected outcome has strictly more runs than any other outcome (a tie
    does not decode).  Returns (strict evals, {layout: {cid: detail}}).  The input is not modified."""
    out, detail = {}, {}
    for lay, ev in evals.items():
        raw = {cid: dict(q) for cid, q in ev['raw'].items()}
        detail[lay] = {}
        for cid, s in specs.items():
            exp = s.meta.get('expected')
            if exp is None:
                continue
            c = layouts.get(lay, {}).get(cid)
            runs = float(sum(c.values())) if c else 0.0
            missing = runs <= 0
            agg = {}
            for k, w in (c or {}).items():
                kk = _canonical_key(k)
                agg[kk] = agg.get(kk, 0.0) + float(w)
            n_exp = agg.get(exp, 0.0)
            n_other = max((w for k, w in agg.items() if k != exp), default=0.0)
            short = (not missing) and runs < sent
            tie = (not missing) and n_exp > 0 and n_exp == n_other
            q = raw.get(cid)
            dec = bool(q and q.get('decodes')) and (not missing) and (not short) and n_exp > n_other
            if q is not None:
                q['decodes'] = dec
            detail[lay][cid] = {'most_frequent': q.get('most_frequent') if q else None, 'expected': exp,
                                'runs': runs, 'count_expected': n_exp, 'count_other_max': n_other,
                                'missing': missing, 'short': short, 'tie': tie, 'decodes': dec,
                                'share': q.get('p_expected') if q else None}
        out[lay] = dict(ev, raw=raw)
    return out, detail


def _check_reasons(alone, det, p, sent):
    """Why a candidate did not pass round 1's rule alone, read from that rule's own outputs."""
    reasons = []
    for item in alone['rule']['failed_decodes']:
        cid = item.split(' on ')[0]
        if cid in KNOWN_ANSWER:
            continue
        d = det[cid]
        if d['missing']:
            reasons.append('%s missing (no runs)' % cid)
        elif d['short']:
            reasons.append('%s has %g runs, fewer than the %g sent' % (cid, d['runs'], sent))
        elif d['tie']:
            reasons.append('%s: a tie for the most frequent outcome (%g runs of %s and of another outcome)'
                           % (cid, d['count_expected'], d['expected']))
        else:
            reasons.append('%s: most frequent outcome %s, expected %s' % (cid, d['most_frequent'], d['expected']))
    for x in alone['readout_checks']:
        if x.get('below_limit') is False:
            if x['e0'] is None or x['e1'] is None:
                reasons.append('final readout error of %s without a value' % x['bit'])
            else:
                reasons.append('final readout error of %s: e0 %.4f, e1 %.4f (both must be below %.3f)'
                               % (x['bit'], x['e0'], x['e1'], p['readout_max']))
    return reasons


def _stage0_candidates_result(cands, evals, layouts, data_layouts, specs, preds, p, sd):
    """Round 2's Stage 0 (BC3): the data set (R7), the strict copy (R6), the check of each candidate by round 1's
    _stage0_result alone, the selection (R8), the consequences on the selected lines (R9), the verdict."""
    labels = [c['label'] for c in cands]
    sent = shots_sent(p)
    internal = []
    # (1) the data set
    ds_problems, bad = [], {}
    for c in cands:
        lab = c['label']
        if lab not in data_layouts:
            ds_problems.append('candidate %s (pinned physical qubits %s) is missing from the data set'
                               % (lab, c['physical_qubits']))
            bad[lab] = 'missing from the data set'
            continue
        given = data_layouts[lab].get('physical_qubits')
        if not _same_qubits(given, c['physical_qubits']):
            ds_problems.append('layout %s has physical qubits %s, not its pinned line %s'
                               % (lab, given, c['physical_qubits']))
            bad[lab] = 'its physical qubits in the data (%s) are not its pinned line %s' % (given, c['physical_qubits'])
    for name in data_layouts:
        if name not in labels:
            ds_problems.append('layout %r (physical qubits %s) is not one of the pinned candidates %s (a renamed or '
                               'extra layout)' % (name, data_layouts[name].get('physical_qubits'), ', '.join(labels)))
    data_set_ok = not ds_problems
    # (2) strict decoding, on a copy
    strict, detail = _strict_evals(evals, layouts, specs, sent)
    # (3) each candidate alone, by round 1's rule
    p1 = dict(p, expected_layouts=1)
    rows, passed = [], []
    for c in cands:
        lab = c['label']
        row = {'label': lab, 'rank': c['rank'], 'physical_qubits': c['physical_qubits'],
               'physical_qubits_in_data': (data_layouts.get(lab) or {}).get('physical_qubits'),
               'in_data': lab in strict}
        if lab not in strict:
            row.update(passes=False, reasons=[bad.get(lab, 'missing from the data set')], rule=None,
                       verdict_alone=None, readout=[], repeat_agreement=None, known_answer_ok=None, known_answer={},
                       circuits={})
            rows.append(row)
            continue
        alone = _stage0_result({lab: strict[lab]}, specs, preds, p1, sd)
        det = detail[lab]
        reasons = _check_reasons(alone, det, p, sent)
        ok_rule = alone['verdict'] == 'PASS'
        if not ok_rule and not reasons:
            reasons.append("round 1's Stage 0 rule on this line alone did not pass")
        if lab in bad:
            reasons.insert(0, bad[lab])
        passes = ok_rule and lab not in bad
        row.update(passes=passes, reasons=[] if passes else reasons, rule=alone['rule'],
                   verdict_alone=alone['verdict'], readout=alone['readout_checks'],
                   repeat_agreement=alone['repeat_agreement'][lab], known_answer_ok=alone['rule']['known_answer_ok'],
                   known_answer={cid: {k: det[cid][k] for k in ('most_frequent', 'expected', 'decodes', 'tie', 'runs')}
                                 for cid in KNOWN_ANSWER if cid in det},
                   circuits=det)
        rows.append(row)
        if passes:
            passed.append(lab)
    # (4) the selection: the first two that pass, in the pinned order
    selected = passed[:CANDIDATES_USED] if (data_set_ok and len(passed) >= CANDIDATES_USED) else []
    # (5) the consequences: round 1's rule on the two selected lines only
    if selected:
        both = _stage0_result({lab: strict[lab] for lab in selected}, specs, preds,
                              dict(p, expected_layouts=CANDIDATES_USED), sd)
        if both['verdict'] != 'PASS':      # cannot happen: each passed alone on the same numbers
            internal.append("round 1's rule on the selected lines %s did not pass although each passed alone: "
                            "no selection" % ', '.join(selected))
            selected = []
    if selected:
        cons = {k: both['consequences'][k] for k in ('stage1_variant', 'stage2_looked_arms', 'gate_randomisation')}
        cons.update(selected_lines=list(selected),
                    computed_on="round 1's Stage 0 rule run on the two selected lines only (%s); the numbers of the "
                                "other candidates do not enter" % ', '.join(selected),
                    rule=both['consequences']['rule'].replace('either layout', 'either selected line'))
    else:
        cons = {'stage1_variant': None, 'stage2_looked_arms': None, 'gate_randomisation': None,
                'selected_lines': [], 'computed_on': 'no line selected',
                'rule': 'computed on the two selected lines only; none were selected',
                'note': 'Stage 0 did not pass: Stages 1 and 2 are not sent; no consequence applies'}
    verdict = 'PASS' if selected else 'FAIL'
    # round 1's tables over every layout of the data (strict decoding), reported only
    pool = _stage0_result(strict, specs, preds, dict(p, expected_layouts=len(strict)), sd)
    fails = ['%s on %s' % (cid, lab) for lab in strict for cid, d in detail[lab].items() if not d['decodes']]
    not_passed = [lab for lab in labels if lab not in passed]
    rule = {'kind': STAGE0_CANDIDATE_RULE, 'data_set_ok': data_set_ok, 'n_candidates': len(cands),
            'n_passed': len(passed), 'min_passed': CANDIDATES_USED, 'selected_lines': list(selected),
            'failed_decodes': fails, 'readout_max': p['readout_max'], 'agreement_min': p['agreement_min'],
            'shots_sent_per_circuit': sent,
            'check': ("round 1's Stage 0 rule on each candidate alone, from raw counts: every circuit with a certain "
                      "outcome other than the two known-answer circuits has it as its most frequent outcome, "
                      "strictly (a tie, a missing circuit or fewer runs than were sent do not count), and every "
                      "final readout error of its three qubits, both kinds, is below %.2f (without a value: not)"
                      % p['readout_max']),
            'selection': ('the first %d candidates in the pinned order that pass the check; nothing else enters the '
                          'choice' % CANDIDATES_USED),
            'verdict_rule': ('PASS when at least %d candidates pass the check, on a data set holding exactly the pinned '
                             'candidates with their pinned physical qubits; otherwise FAIL' % CANDIDATES_USED)}
    return {'stage0_rule': STAGE0_CANDIDATE_RULE,
            'decoding': pool['decoding'], 'stage0_rows': pool['stage0_rows'],
            'readout_checks': pool['readout_checks'], 'repeat_agreement': pool['repeat_agreement'],
            'consequences': cons, 'rule': rule, 'verdict': verdict,
            'candidates': rows, 'n_candidates': len(cands), 'n_passed': len(passed),
            'passed_lines': list(passed), 'not_passed_lines': not_passed,
            'passed_not_used': [lab for lab in passed if lab not in selected] if data_set_ok else [],
            'selected_lines': list(selected), 'data_set_ok': data_set_ok, 'data_set_problems': ds_problems,
            'shots_sent_per_circuit': sent, '_internal_problems': internal}


# ----------------------------------------------------------------------------------------------
# output
# ----------------------------------------------------------------------------------------------
def _f(v, w=8, d=4):
    if v is None:
        return '%*s' % (w, '--')
    if isinstance(v, bool):
        return '%*s' % (w, 'yes' if v else 'no')
    if isinstance(v, (int, float)):
        return '%*.*f' % (w, d, v)
    return '%*s' % (w, v)


def _names(labels):
    return ', '.join(labels) if labels else 'none'


def lines_sentence(res):
    """R17: one sentence naming the lines used, the lines that passed and are not used, and those that did not pass.
    When the data set is not the pinned candidates, it says that no line is used and names the lines whose own
    numbers pass the check as lines that cannot be used."""
    if not res['data_set_ok']:
        return ('No line is used: the data set is not the pinned candidates (see above); Stage 0 FAIL, Stages 1 and 2 '
                'are not sent; lines whose own numbers pass the check (none can be used): %s; lines that did not pass '
                'the check: %s.' % (_names(res['passed_lines']), _names(res['not_passed_lines'])))
    sel = res['selected_lines']
    used = (' and '.join(sel) if sel else
            'none (fewer than %d candidates passed the check; Stages 1 and 2 are not sent)' % CANDIDATES_USED)
    return ('Lines used for Stages 1 and 2: %s; lines that passed the check and are not used: %s; lines that did not '
            'pass the check: %s.' % (used, _names(res['passed_not_used']), _names(res['not_passed_lines'])))


def _format_candidates(res):
    """R17: the Stage 0 text of round 2 (pinned candidate lines)."""
    L = ['VERDICT: %s' % res['verdict']]
    r = res['rule']
    L.append("  rule (round 2): each of the %d pinned candidate lines is checked alone by round 1's Stage 0 rule; "
             'Stage 0 passes when at least %d pass the check; Stages 1 and 2 run on the first %d that pass, in the '
             'pinned order, and nothing else enters the choice' % (r['n_candidates'], r['min_passed'], r['min_passed']))
    L.append('  check: ' + r['check'] + '; %g runs were sent per circuit per line' % r['shots_sent_per_circuit'])
    if not res['data_set_ok']:
        L.append('  the data set is not the pinned candidates with their pinned physical qubits: FAIL')
        for x in res['data_set_problems']:
            L.append('    - ' + x)
    if res['data_set_ok']:
        L.append('  %d of %d candidates passed the check.' % (res['n_passed'], res['n_candidates']))
    else:
        L.append("  %d of %d candidates passed the check on their own numbers (n_passed is counted on each line's own "
                 'numbers; the data set failed, so no line can be used).' % (res['n_passed'], res['n_candidates']))
    L.append('  ' + lines_sentence(res))
    c = res['consequences']
    if res['selected_lines']:
        L.append("  consequences (round 1's, computed on the selected lines %s only): Stage 1 variant %s; Stage 2 "
                 'looked arms %s; gate randomisation %s' % (' and '.join(res['selected_lines']), c['stage1_variant'],
                                                           c['stage2_looked_arms'], c['gate_randomisation']))
    else:
        L.append('  consequences: none (%s)' % c.get('note', 'no line selected'))
    L.append('')
    L.append('candidates (those that did not pass the check first, then those that passed; pinned order within each):')
    rows = [x for x in res['candidates'] if not x['passes']] + [x for x in res['candidates'] if x['passes']]
    for x in rows:
        L.append('  %s  rank %s  physical qubits %s: %s' % (
            x['label'], x['rank'] if x['rank'] is not None else '--', x['physical_qubits'],
            ('passed the check' + (' (selected)' if x['label'] in res['selected_lines'] else ' (not used)')
             if res['data_set_ok'] else
             'passed the check on its own numbers (cannot be used: the data set is not the pinned candidates)')
            if x['passes'] else 'did not pass the check: ' + '; '.join(x['reasons'])))
        if not x['in_data']:
            continue
        L.append('     readout errors (e0 = P(1|0), e1 = P(0|1)): ' + '; '.join(
            '%s %s/%s%s' % (y['bit'], _f(y['e0'], 0), _f(y['e1'], 0), ' (mid-run, reported only)' if y.get('note') else '')
            for y in x['readout']))
        a = x['repeat_agreement']
        L.append('     repeat agreement of a look: q0 %s, q1 %s' % (_f(a['q0'], 0), _f(a['q1'], 0)))
        L.append('     known-answer circuits: ' + ', '.join(
            '%s %s' % (cid, 'ok' if k['decodes'] else ('FAILS (a tie)' if k['tie'] else 'FAILS'))
            for cid, k in x['known_answer'].items()))
        L.append('     share of the certain outcome: ' + ', '.join(
            '%s %s' % (cid, _f(d['share'], 0)) for cid, d in x['circuits'].items()))
    return L


def format_result(res):
    """Plain-text tables of an analyze_stage() result."""
    L = []
    lays = res['layouts']
    st = res['stage']
    L.append(result_title(res.get('round')) + ' -- Stage %d analysis%s' % (
        st, (' (Stage 1 variant: %s)' % res['variant']) if st == 1 else ''))
    L.append(res['framing'])
    L.append('layouts: %s' % ', '.join('%s %s' % (n, res['physical_qubits'].get(n) or '') for n in lays))
    L.append('')
    if st == 0 and res.get('stage0_rule') == STAGE0_CANDIDATE_RULE:
        L.extend(_format_candidates(res))
        L.append('')
        L.append('tables of every layout of the data set (strict decoding; reported, the rule is above):')
    if st == 0:
        if res.get('stage0_rule') != STAGE0_CANDIDATE_RULE:
            L.append('VERDICT: %s' % res['verdict'])
            r = res['rule']
            L.append('  decoding ok: %s; known-answer ok: %s; final readout below %.2f: %s' % (
                r['decoding_ok'], r['known_answer_ok'], r['readout_max'], r['final_readout_ok']))
            if r['failed_decodes']:
                L.append('  failed decodes: ' + ', '.join(r['failed_decodes']))
            c = res['consequences']
            L.append('  consequences: Stage 1 variant %s; Stage 2 looked arms %s; gate randomisation %s' % (
                c['stage1_variant'], c['stage2_looked_arms'], c['gate_randomisation']))
            if c.get('note'):
                L.append('  ' + c['note'])
            L.append('')
        L.append('readout errors (raw, from the calibration circuits of this job):')
        L.append('  %-10s %-9s %8s %8s  %s' % ('layout', 'bit', 'e0', 'e1', 'below limit'))
        for x in res['readout_checks']:
            L.append('  %-10s %-9s %s %s  %s' % (x['layout'], x['bit'], _f(x['e0']), _f(x['e1']),
                                                  x['note'] if x.get('note') else x['below_limit']))
        L.append('repeat agreement (raw): ' + '; '.join(
            '%s: q0 %s, q1 %s' % (l, _f(a['q0'], 0), _f(a['q1'], 0)) for l, a in res['repeat_agreement'].items()))
        L.append('')
        L.append('decoding (most frequent raw outcome):')
        for l, d in res['decoding'].items():
            for cid, x in d.items():
                L.append('  %-8s %-18s %-22s expected %-22s %s' % (l, cid, x['most_frequent'], x['expected'],
                                                                   'ok' if x['decodes'] else 'WRONG'))
        L.append('')
        L.append('%-36s %9s ' % ('number (raw)', 'predicted') + ' '.join('%9s' % l[:9] for l in lays) + ' %9s %9s' % ('average', 'diff'))
        for r in res['stage0_rows']:
            L.append('%-36s %s ' % (r['name'], _f(r['predicted'], 9)) + ' '.join(_f(r['measured_raw'].get(l), 9) for l in lays)
                     + ' %s %s' % (_f(r['average_raw'], 9), _f(r['difference'], 9)))
    else:
        rule = res['rule']
        L.append('VERDICT: %s   D%d = %s (worst: %s)   tau = %s (%s)' % (
            res['verdict'], st, _f(rule['D'], 0), rule['worst'], rule['tau'], res['params']['tau_status']))
        if rule['missing']:
            L.append('  scored numbers without a value: ' + ', '.join(rule['missing']))
        if res.get('verdict_note'):
            L.append('  ' + res['verdict_note'])
        L.append('')
        L.append('scored numbers (%d):' % len(res['scored']))
        L.extend(_table(res['scored'], lays))
        L.append('')
        L.append('readout matrices (e0 = P(1|0), e1 = P(0|1)):')
        for l in lays:
            L.append('  %s: ' % l + '; '.join('%s %s/%s' % (lab, _f(e['e0'], 0), _f(e['e1'], 0))
                                              for lab, e in res['readout'][l].items()))
        cmp_ = res['comparisons']
        L.append('')
        L.append('reported only, no verdict:')
        for x in cmp_.get('identities', []):
            L.append('  %-58s meas %s  pred %s  +-%s' % (x['name'], _f(x['measured']), _f(x['predicted']), _f(x['bootstrap_sd'], 6)))
        for x in cmp_.get('first_frequency', []):
            L.append('  first frequency g2=%g: fitted %s +- %s; same fit on predictions %s; model %.4f; '
                     'Z3 twin %.4f (distance %s, %s sd)' % (x['coupling'], _f(x['fitted_omega'], 0), _f(x['fitted_omega_sd'], 0),
                                                           _f(x['same_fit_on_predicted'], 0), x['model_first_frequency'],
                                                           x['twin_first_frequency'], _f(x['distance_from_twin'], 0),
                                                           _f(x['distance_from_twin_in_sd'], 0, 1)))
            if 'twin_arm_fitted_omega' in x:
                L.append('    twin arm Z3L: fitted %s +- %s; same fit on its predictions %s' % (
                    _f(x['twin_arm_fitted_omega'], 0), _f(x['twin_arm_fitted_omega_sd'], 0), _f(x['twin_arm_same_fit_on_predicted'], 0)))
        for x in cmp_.get('zero_temperature_ratio', []):
            L.append('  zero-temperature ratio g2=%g: %s +- %s (same procedure on predictions %s)' % (
                x['coupling'], _f(x['measured'], 0), _f(x['measured_sd'], 0), _f(x['same_procedure_on_predicted'], 0)))
        if cmp_.get('zero_temperature_ratio'):
            L.append('    caveat: ' + ZERO_T_CAVEAT)
        for x in cmp_.get('unused_code_word_rates', []):
            L.append('  unused code word %-36s pred %s  meas %s' % (x['name'], _f(x['predicted']), _f(x['average'])))
        L.append('')
        L.append('twin arms against their own predictions (max |diff| %s):' % _f(cmp_.get('twin_max_abs_difference'), 0))
        L.extend(_table(cmp_.get('twin_arms', []), lays))
        if res.get('z3_comparison'):
            L.append('')
            L.extend(format_z3_comparison(res['z3_comparison']))
        if res.get('z3_joint_comparison'):
            L.append('')
            L.append('joint comparison, Stages 1 and 2 at g2 = 1.5 together:')
            L.extend(format_z3_comparison(res['z3_joint_comparison']))
        elif res.get('z3_joint_comparison_not_made'):
            L.append('')
            L.append(res['z3_joint_comparison_not_made'])      # SPEC 18: written by the runner
        L.append('')
        L.append('every other number (reported):')
        L.extend(_table(res['reported'], lays))
    L.append('')
    if res.get('dropped_circuits'):
        dc = res['dropped_circuits']
        L.append('dropped (not missing; %s): %s' % (dc['reason'], ', '.join(dc['ids'])))
    L.append('error bars: %s' % (res.get('bootstrap') or 'none'))
    L.append('problems: %s' % ('none' if not res['problems'] else ''))
    for x in res['problems']:
        L.append('  - ' + x)
    return '\n'.join(L) + '\n'


def _table(rows, lays):
    out = ['  %-40s %9s ' % ('number', 'predicted') + ' '.join('%9s' % l[:9] for l in lays)
           + ' %9s %9s %8s %8s' % ('average', 'diff', '+-boot', 'spread')]
    for r in rows:
        out.append('  %-40s %s ' % (r['name'] + (' [dropped]' if r.get('dropped') else ''), _f(r['predicted'], 9))
                   + ' '.join(_f(r['measured'].get(l), 9) for l in lays)
                   + ' %s %s %s %s' % (_f(r['average'], 9), _f(r['difference'], 9),
                                       _f(r['bootstrap_sd'].get('average'), 8), _f(r['layout_spread'], 8)))
    return out


def write_text(res, path):
    with open(path, 'w') as f:
        f.write(format_result(res))


def write_json(res, path):
    with open(path, 'w') as f:
        json.dump(res, f, indent=1, allow_nan=False)
        f.write('\n')
