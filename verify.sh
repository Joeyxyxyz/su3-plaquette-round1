#!/usr/bin/env bash
# verify.sh -- one offline command that checks the SU(3) one-plaquette device test package, round 1.
#
#   bash verify.sh                 every step below
#   bash verify.sh <step> ...      only the named steps (names in brackets below), e.g.  bash verify.sh passrates
#
# The interpreter is the SU(2) round's pinned environment unless SU3_PY names another one:
#   SU3_PY=/path/to/python bash verify.sh
#
# Runs, in order:
#   1. [tests]        tests/run_all.py: every plain-Python test file (offline)
#   2. [evidence]     every entry of the parameter file's evidence_sha256 (preregistration/parameters_su3_round1.json)
#                     against the sha256 of the file now present (a null entry: the file must be absent); no git
#                     (SPEC 12.15)
#   3. [independent]  checks/predictions_independent.py: the separately written predictions, compared to 1e-9
#                     (run through its main(write=False): it writes nothing), and its fresh output must equal the
#                     stored checks/predictions_independent_output.json byte for byte (SPEC 12.15)
#   4. [predict]      code/run_su3.py predict: the predictions regenerated into a temporary folder and compared
#                     with predictions/
#   5. [export]       export verification on every stored isa/<snapshot>/ of a stored fake backend (fake_marrakesh,
#                     fake_kingston, fake_aachen): code/run_su3.py export-isa --fake <Snapshot> into a temporary
#                     folder (cost, structure, exact equivalence, OpenQASM 3 round trip, every file loaded back);
#                     its index hashes must equal the stored isa/<snapshot>/, and every stored file must have the
#                     sha256 its index records.  A folder of a real backend cannot be regenerated offline: its
#                     files are checked against its index only, and that is printed (SPEC 12.15)
#   6. [export-independent]  checks/export_independent.py on every stored isa/<folder>/: a second, separately
#                     written parser and simulator of the exported files (inventory, index, idle length, sha256,
#                     placement, the spare, reads, delays, the two-qubit count from SPEC section 3, barriers, no if
#                     and no reset, every outcome distribution against predictions/ to 1e-9)
#   7. [passrates]    the stored pass-rate study re-derived: every 4,000-shot, 10,000-trial entry of Stages 1 and 2
#                     in rehearsal/passrates/study.json, for every device model and snapshot it holds (the models
#                     the pre-registration's Section 8 table quotes: faithful, FakeFez included; errors_x1.5;
#                     twoq_x2; readout_x2; midread_x2; angles_0.9; z3_twin; the z3fit models), is computed again
#                     by su3passrates.run_case with its own fixed seed and must equal the stored entry in every
#                     field, including the second, 40,000-trial estimate stored inside the faithful entries (SPEC
#                     11.12; su3passrates.confirm_case, its own fixed seeds); entries at other shot counts, the
#                     Stage 0 entries and the study's derived block are not re-derived here (they and the
#                     rehearsal/z3/ studies are pinned by step 2, their margins re-evaluated by step 10);
#                     and rehearsal/passrates/tables.txt must equal su3passrates.format_tables(study.json)
#   8. [summaries]    the rehearsal summaries re-derived: su3rehearse.collect run on a copy of the stored rehearsal
#                     files in a temporary folder, for every variant that has a rehearsal/summary_<variant>.json; the
#                     new summary_<variant>.json and .txt must equal the stored ones byte for byte
#   9. [thrown-away]  checks/thrown_away.py main(write=False) must reproduce checks/thrown_away_output.json and
#                     checks/thrown_away_output.txt byte for byte
#  10. [z3-margins]   every fit stored in rehearsal/z3/study.json, study_near.json, study_double.json and their
#                     *_raw.json files: the Z3 family's numbers evaluated again at the fit's stored couplings (e, x)
#                     with code/su3z3.py (as analysed, or raw for the *_raw.json files), and their largest distance
#                     from the SU(3) predictions of predictions/ must equal the stored margin (and margin_raw where
#                     stored) to 1e-9 (SPEC 13.13).  It checks the quoted distances, not that no closer theory exists
#  11. [stage0-lines] rehearsal/stage0_agreement_lines.json recomputed from the stored snapshots (FakeMarrakesh,
#                     FakeKingston, FakeAachen, FakeFez) by su3rehearse stage0-lines into the temporary folder; the
#                     new file must equal the stored one byte for byte (SPEC 13.13)
# and prints OK, or FAILED with the steps that failed.
#
# Run time: about 20 minutes on an idle 8-core laptop, an hour or more on a busy one (two reviews measured the
# whole run at 17 and 69 minutes before steps 2, 3's comparison, the two further exports of step 5, step 6's
# further folders and step 7's further models were added).  Measured step by step on 2026-12-02 on the 8-core
# laptop at load average 1 to 3: evidence under 1 s, independent 1 s, predict 1 s, export 195 s (three folders,
# about 65 s each), export-independent 8 s (three folders), passrates 192 s (102 entries), summaries 1 s,
# thrown-away 7 s; steps 2 to 9 together about 7 minutes.  Step 1 was not run end to end in this round (other
# files were being changed); this round's own test files took, at load average 0.5 to 3: tests/test_devicecheck.py
# 3 min 13 s, tests/test_export_independent.py 1 min 21 s, tests/test_thrown_away.py 15 s.  A review measured
# step 1 at 65 minutes at load average 9 to 15.  Added on 2026-12-03 and measured on the same laptop at load
# average about 2: z3-margins 1 s (54 fits), stage0-lines 22 s (four snapshots); the export-independent step's
# new checks (SPEC 13.12) left it at about 8 s, and tests/test_export_independent.py now takes 2 min 15 s to
# 2 min 50 s (load average 2 to 4).
#
# Nothing here contacts IBM or any network service, nothing is submitted, and no account file is created or
# read: HOME points at a temporary folder for the whole run, every QISKIT_IBM_* variable is removed, and every
# file written goes into that temporary folder, which is removed at the end; nothing is written into the
# package.  Every arm of the package is a device test: its outcome on a perfect device is fixed by the circuit
# and computed beforehand.

PY="${SU3_PY:-/run/media/joeyxyxyz/Seagate Portable Drive/math/quantum/su2hq_round1/.venv/bin/python}"

set -u
PKG="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/su3-verify-XXXXXX")"
# without its own temporary folder nothing may run: HOME and every file written would land elsewhere
if [ -z "$TMP" ] || [ ! -d "$TMP" ]; then
    echo "FAILED: no temporary folder could be made under ${TMPDIR:-/tmp}; set TMPDIR to a folder you can write"
    exit 2
fi
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

export HOME="$TMP/home"
mkdir -p "$HOME"
for v in $(env | sed -n 's/^\(QISKIT_IBM_[A-Za-z0-9_]*\)=.*/\1/p'); do unset "$v"; done
export PYTHONDONTWRITEBYTECODE=1

if [ ! -x "$PY" ]; then
    echo "FAILED: the interpreter $PY is not there (set SU3_PY to the pinned Python)"
    exit 2
fi

ALL_STEPS="tests evidence independent predict export export-independent passrates summaries thrown-away"
ALL_STEPS="$ALL_STEPS z3-margins stage0-lines"
WANT="${*:-$ALL_STEPS}"
for w in $WANT; do
    case " $ALL_STEPS " in
        *" $w "*) ;;
        *) echo "FAILED: unknown step '$w' (steps: $ALL_STEPS)"; exit 2 ;;
    esac
done
wanted() { case " $WANT " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }

FAILED=()
step() {
    local key="$1" name="$2"
    shift 2
    wanted "$key" || return 0
    local t0=$SECONDS
    echo "=== $name"
    if "$@"; then
        echo "=== $name: ok ($((SECONDS - t0)) s)"
    else
        echo "=== $name: FAILED ($((SECONDS - t0)) s)"
        FAILED+=("$name")
    fi
}

cd "$PKG" || { echo "FAILED: cannot enter $PKG"; exit 2; }

step tests "tests/run_all.py" "$PY" -I -B tests/run_all.py

# 2. the evidence the pre-registration quotes: every pinned sha256 against the file now present (no git needed)
step evidence "evidence files against the parameter file's evidence_sha256" "$PY" -I -B -c '
import hashlib, json, os, sys
with open("preregistration/parameters_su3_round1.json") as f:
    ev = json.load(f).get("evidence_sha256")
if not isinstance(ev, dict) or not ev:
    print("preregistration/parameters_su3_round1.json holds no evidence_sha256: nothing to compare")
    sys.exit(1)
bad = 0
for rel, want in sorted(ev.items()):
    if rel.startswith("/") or ".." in rel.split("/"):
        print("%s: not a path inside the package" % rel)
        bad += 1
        continue
    if os.path.isfile(rel):
        h = hashlib.sha256()
        with open(rel, "rb") as f:
            for blk in iter(lambda: f.read(1 << 20), b""):
                h.update(blk)
        got = h.hexdigest()
    else:
        got = None
    if got != want:
        bad += 1
        print("%s: %s" % (rel, "MISSING (the parameter file pins it)" if got is None else
              "PRESENT although the parameter file records it as absent" if want is None else
              "DIFFERS from the sha256 the parameter file pins"))
print("%d evidence files compared, %d differ" % (len(ev), bad))
if bad:
    print("An evidence file the pre-registration quotes has changed: find out why (the other steps of verify.sh "
          "re-derive most of them) before writing the parameter file again.")
sys.exit(1 if bad else 0)
'

step independent "independent predictions (1e-9) and their stored output" "$PY" -I -B -c '
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("predictions_independent", "checks/predictions_independent.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
r = m.main(write=False, verbose=True)
# the stored output is what main(write=True) writes: json.dump(report, indent=1, default=float) and a newline
with open("checks/predictions_independent_output.json") as f:
    same = f.read() == json.dumps(r, indent=1, sort_keys=False, default=float) + "\n"
print("checks/predictions_independent_output.json: %s" % ("same as computed" if same else
      "DIFFERS from what checks/predictions_independent.py computes"))
sys.exit(0 if r["status"] == "PASS" and r["worst_difference"] <= 1e-9 and same else 1)
'

step predict "run_su3.py predict" "$PY" -I -B code/run_su3.py predict

# 5. every stored export of a stored fake backend regenerated and compared; a real backend's folder only against
# its own index (it cannot be regenerated offline)
export_check() {
    local bad=0 n=0 d name snap
    for d in isa/*/; do
        name="$(basename "$d")"
        n=$((n + 1))
        case "$name" in
            fake_*)
                # isa/fake_kingston -> FakeKingston, the stored snapshot's class name
                snap="$(echo "$name" | sed -e 's/_\(.\)/\U\1/g' -e 's/^\(.\)/\U\1/')"
                echo "--- $name: export-isa --fake $snap into a temporary folder"
                "$PY" -I -B code/run_su3.py export-isa --fake "$snap" --out "$TMP/isa/$name" || { bad=1; continue; }
                ;;
            *)
                echo "--- $name: a real backend's export cannot be regenerated offline; its files are checked" \
                     "against its index only"
                ;;
        esac
        "$PY" -I -B -c '
import os, sys
sys.path.insert(0, "code")
import su3manifest as MF
new, old = sys.argv[1], sys.argv[2]
bad = 0
stored = MF.pinned_hashes_for_backend(old)          # every stored file has the sha256 its index records
for st in (0, 1, 2):
    b = open("%s/index_stage%d.sha256" % (old, st)).read().split()[0]
    if not os.path.isdir(new):
        print("index_stage%d: %s (%d files; files match the index)" % (st, b[:16], stored[st]["n_files"]))
        bad += b != stored[st]["index_sha256"]
        continue
    a = open("%s/index_stage%d.sha256" % (new, st)).read().split()[0]
    same = a == b == stored[st]["index_sha256"]
    print("index_stage%d: %s (%d files)" % (st, "same as stored" if same else "DIFFERS from stored", stored[st]["n_files"]))
    bad += not same
sys.exit(1 if bad else 0)
' "$TMP/isa/$name" "isa/$name" || bad=1
    done
    [ "$n" -gt 0 ] || { echo "no folder under isa/"; return 1; }
    return $bad
}
step export "export verification (every stored isa/ folder)" export_check

export_independent_all() {
    local bad=0 n=0 d
    for d in isa/*/; do
        n=$((n + 1))
        "$PY" -I -B checks/export_independent.py "$PKG" "$(basename "$d")" || bad=1
    done
    [ "$n" -gt 0 ] || { echo "no folder under isa/"; return 1; }
    return $bad
}
step export-independent "independent check of every stored export" export_independent_all

# 7. the 4,000-shot pass rates of every device model and snapshot of the study: re-derived with the study's own
# seeds, compared field by field
step passrates "stored pass rates re-derived (every model, 4,000 shots, 10,000 trials) and tables.txt" "$PY" -I -B -c '
import json, math, sys, time
sys.path.insert(0, "code")
import su3passrates as SP
import su3analysis as A
import su3manifest as MF
with open("rehearsal/passrates/study.json") as f:
    study = json.load(f)
STAGE = {"s1_look": 1, "s1_recorded": 1, "s2": 2}
# each rule is shown at its own tolerance, read from the parameters
TAU = {k: MF.PARAMS["tolerances"]["tau%d" % k] for k in (1, 2)}
todo = {}                                  # (model, snapshot, stage) -> {rule: stored entry}
for model, snaps in sorted(study["cases"].items()):
    for snap, per in sorted(snaps.items()):
        for rule, by_shots in sorted(per.items()):
            e = by_shots.get("4000") if isinstance(by_shots, dict) else None
            if rule in STAGE and isinstance(e, dict) and e.get("trials") == 10000:
                todo.setdefault((model, snap, STAGE[rule]), {})[rule] = e
# the models the pre-registration table quotes must all be there
want = {"faithful", "errors_x1.5", "twoq_x2", "readout_x2", "midread_x2", "angles_0.9", "z3_twin"}
have = {m for m, _, _ in todo}
lost = sorted(want - have) + ([] if any(m.startswith("z3fit") for m in have) else ["z3fit_*"])
lost += [] if ("faithful", "FakeFez", 1) in todo else ["faithful on FakeFez"]
if lost:
    print("study.json holds no 4,000-shot, 10,000-trial entry for: %s" % ", ".join(lost))
    sys.exit(1)
bad = n = 0
t_all = time.time()
for (model, snap, st), rules in sorted(todo.items()):
    t0 = time.time()
    r = SP.run_case(model, snap, st, 4000, 10000)
    # the second, 40,000-trial estimate (SPEC 11.12) that study() stores inside the faithful entries: computed again
    # with its own fixed seeds (su3passrates.confirm_case) whenever the stored entry holds one
    conf = SP.confirm_case(model, snap, st) if any("second_estimate" in e for e in rules.values()) else {}
    for rule, stored in sorted(rules.items()):
        # as study() stores it: the rule summary plus its source, through JSON
        new = dict(r[rule], source=r["source"], source_sha256=r["source_sha256"])
        if rule in conf:
            v = dict(conf[rule])
            v["standard_error_of_first_estimate"] = {kk: math.sqrt(p * (1.0 - p) / new["trials"])
                                                     for kk, p in new["pass_probability"].items()}
            new["second_estimate"] = v
        new = json.loads(json.dumps(A._clean(new), allow_nan=False))
        diff = sorted(k for k in set(new) | set(stored) if new.get(k) != stored.get(k))
        n += 1
        bad += bool(diff)
        p = stored.get("pass_probability")
        p = p.get("%.3f" % TAU[st]) if isinstance(p, dict) else p
        print("%-18s %-14s %-12s pass at %.3f %s: %s (%.0f s)" % (model, snap, rule, TAU[st], p,
              "same as stored" if not diff else "DIFFERS in " + ", ".join(diff), time.time() - t0))
print("%d entries compared, %d differ (%.0f s)" % (n, bad, time.time() - t_all))
# tables.txt is format_tables of the study as written (study() and format_tables are the same code path)
with open("rehearsal/passrates/tables.txt") as f:
    same = f.read() == SP.format_tables(study)
print("rehearsal/passrates/tables.txt: %s" % ("same as su3passrates.format_tables(study.json)" if same else
      "DIFFERS from su3passrates.format_tables(study.json)"))
sys.exit(1 if bad or not same else 0)
'

# 8. the rehearsal summaries: collect() on a copy of what it reads, in the temporary folder
step summaries "rehearsal summaries re-derived (su3rehearse collect)" "$PY" -I -B -c '
import filecmp, glob, os, shutil, sys
sys.path.insert(0, "code")
import su3rehearse as R
tmp = os.path.join(sys.argv[1], "rehearsal")
variants = sorted(os.path.basename(p)[len("summary_"):-len(".json")] for p in glob.glob("rehearsal/summary_*.json"))
if not variants:
    print("no rehearsal/summary_*.json")
    sys.exit(1)
for snap in sorted(os.listdir("rehearsal")):
    for v in variants:
        for st in (0, 1, 2):
            for name in ("stage%d_exact.json" % st, "stage%d_table.txt" % st):
                src = os.path.join("rehearsal", snap, v, name)
                if os.path.isfile(src):
                    os.makedirs(os.path.join(tmp, snap, v), exist_ok=True)
                    shutil.copyfile(src, os.path.join(tmp, snap, v, name))
bad = 0
for v in variants:
    rows = R.collect(tmp, v)
    for ext in ("json", "txt"):
        name = "summary_%s.%s" % (v, ext)
        same = filecmp.cmp(os.path.join(tmp, name), os.path.join("rehearsal", name), shallow=False)
        bad += not same
        print("%-32s %d stage summaries: %s" % (name, len(rows), "same as stored" if same else "DIFFERS from stored"))
sys.exit(1 if bad else 0)
' "$TMP"

# 9. the thrown-away check: its stored output must be what it computes now
step thrown-away "thrown-away output reproduced" "$PY" -I -B -c '
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("thrown_away", "checks/thrown_away.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
rep = m.main(write=False, verbose=False)
bad = 0
for name, text in (("checks/thrown_away_output.json", json.dumps(rep, indent=1)),
                   ("checks/thrown_away_output.txt", m.render(rep))):
    with open(name) as f:
        same = f.read() == text
    bad += not same
    print("%s: %s" % (name, "same as computed" if same else "DIFFERS from what checks/thrown_away.py computes"))
sys.exit(1 if bad else 0)
'

# 10. the quoted Z3 distances: every stored fit evaluated again at its own couplings (e, x) (SPEC 13.13)
step z3-margins "stored Z3 margins re-evaluated at their couplings" "$PY" -I -B -c '
import json, sys
sys.path.insert(0, "code")
import su3z3 as Z
pred = {}                                  # the SU(3) predictions of every quantity, by scored name
for k in (1, 2):
    with open("predictions/predictions_stage%d.json" % k) as f:
        for cid, c in json.load(f)["circuits"].items():
            for q, v in c["quantities"].items():
                pred["%s:%s" % (cid, q)] = v
bad = n = 0
for s in ("study", "study_raw", "study_near", "study_near_raw", "study_double", "study_double_raw"):
    path = "rehearsal/z3/%s.json" % s
    try:
        with open(path) as f:
            fits = json.load(f)["fits"]
        assert fits
    except (OSError, ValueError, KeyError, AssertionError) as ex:
        print("%s: no fits could be read (%r)" % (path, ex))
        bad += 1
        continue
    # the *_raw.json files predate the field "numbers" and hold raw numbers only
    for r in fits:
        kind = r.get("numbers", "raw" if s.endswith("_raw") else None)
        n += 1
        try:
            names = r["names"]
            got = {"margin": Z.max_difference(Z.numbers_of(r["e"], r["x"], names, kind), pred, names)}
            if "margin_raw" in r:
                got["margin_raw"] = Z.max_difference(Z.z3_numbers(r["e"], r["x"], names), pred, names)
            diff = sorted(k for k, v in got.items() if not abs(v - r[k]) <= 1e-9)
        except (KeyError, TypeError, ValueError) as ex:
            diff = ["the fit cannot be evaluated (%r)" % ex]
        bad += bool(diff)
        print("%-28s %-52s %s at e=%.5f x=%+.5f: %s" % (s + ".json", r.get("label"), kind, r.get("e"), r.get("x"),
              "margin %.6f same as stored" % got["margin"] if not diff else "DIFFERS in " + ", ".join(diff)))
print("%d fits compared, %d differ" % (n, bad))
if bad:
    print("A stored Z3 margin is not the distance of its own theory from the SU(3) predictions: find out which "
          "program wrote it before quoting it, and run bash verify.sh z3-margins again.")
sys.exit(1 if bad else 0)
'

# 11. the Stage 0 agreement of the lines: recomputed from the stored snapshots by the code that made it
step stage0-lines "rehearsal/stage0_agreement_lines.json recomputed (su3rehearse stage0-lines)" "$PY" -I -B -c '
import filecmp, os, sys
sys.path.insert(0, "code")
import su3rehearse as R
out = os.path.join(sys.argv[1], "stage0-lines")
R._main(["stage0-lines", "--fake", ",".join(R.SNAPSHOTS), "--out", out])
same = filecmp.cmp(os.path.join(out, "stage0_agreement_lines.json"), "rehearsal/stage0_agreement_lines.json",
                   shallow=False)
print("rehearsal/stage0_agreement_lines.json: %s" % ("same as recomputed from %s" % ", ".join(R.SNAPSHOTS) if same
      else "DIFFERS from what su3rehearse stage0-lines computes; find out why before quoting it"))
sys.exit(0 if same else 1)
' "$TMP"

echo
if [ ${#FAILED[@]} -ne 0 ]; then
    echo "FAILED: ${FAILED[*]}"
    exit 1
fi
if [ "$WANT" != "$ALL_STEPS" ]; then
    echo "OK (only the steps: $WANT)"
    exit 0
fi
echo "OK: tests, evidence hashes, independent predictions and their stored output, predict comparison, export"
echo "    verification and the independent export check on every stored export, stored pass rates of every device"
echo "    model, rehearsal summaries, thrown-away output, the stored Z3 margins and the Stage 0 agreement of the"
echo "    lines all pass"
exit 0
