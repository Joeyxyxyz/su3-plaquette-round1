#!/usr/bin/env bash
# verify.sh -- one offline command that checks the SU(3) one-plaquette device test package, round 2 (a clone of round 1's
# repository at commit 230020186ce0 (2300201), with round 1's record moved aside into round1_record/).
#
#   bash verify.sh                 every step below
#   bash verify.sh <step> ...      only the named steps (names in brackets below), e.g.  bash verify.sh passrates
#
# The interpreter is the SU(2) round's pinned environment unless SU3_PY names another one:
#   SU3_PY=/path/to/python bash verify.sh
#
# Before any step (judgement X2 of check round 2): when a __pycache__ folder or a *.pyc file lies under code/, checks/
# or tests/, the script prints FAILED with the path, runs no step and ends with exit status 2: Python reads such byte
# code in place of the source file (also under -B), so the steps would not be run by the files they compare.  The
# runner's own gate refuses for the same reason (a __pycache__ folder under code/).
#
# Runs, in order:
#   1. [tests]        tests/run_all.py: every plain-Python test file (offline)
#   2. [evidence]     every entry of the parameter file's evidence_sha256 (preregistration/parameters_su3_round2.json)
#                     against the sha256 of the file now present (a null entry: the file must be absent); no git
#                     (SPEC 12.15).  Also: a file in rehearsal/checkstudy/ or rehearsal/faultpath/ that the parameter
#                     file does not pin by name (a file the study does not write) fails the step (judgement B6)
#  2b. [pins]         the parameter file's code_sha256 (every file below code/), predictions_sha256 (predictions/*.json)
#                     and launcher_sha256 (su3.sh) against the files now present, computed here, not by the runner;
#                     no git (judgement B6 of attack round 1: the gate compares them too)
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
# Round 2 (these need the package's .git folder; DESIGN_FINAL R1, BC1, BC2, R18).  Steps 12 to 14 compare BYTES
# themselves (judgement B4 of attack round 1): the sha256 of every file in the worktree against the sha256 of git's
# blob of that file at commit 2300201, read with git cat-file; and each of them fails when anything could hide a change
# from git: a .gitattributes file anywhere in the package, .git/info/attributes, a core.attributesFile setting, a
# skip-worktree or assume-unchanged flag on any file of the index, or a replace ref (anything "git for-each-ref
# refs/replace" lists).  The script's own git calls take no GIT_* variable from the caller and do not honour replace
# refs (GIT_NO_REPLACE_OBJECTS=1, as the runner's git calls; judgement X1 of check round 2):
#  12. [round1-record] round 1's record, moved aside unchanged: for each moved path (hardware_run/, isa/ibm_marrakesh/,
#                     and preregistration/PREREGISTRATION_su3_round1.md, parameters_su3_round1.json and
#                     parameter_block.txt), git's object id of <old path> at commit 2300201 equals that of
#                     round1_record/<path> at HEAD; nothing under round1_record/ differs from HEAD (worktree or index);
#                     no untracked file (ignored ones included) lies under round1_record/; and every file of
#                     round1_record/ in the worktree has the bytes of <old path> at 2300201, and it holds no other file
#  13. [frozen]       predictions/ and the five files code/su3models.py, su3circuits.py, su3predict.py, su3manifest.py
#                     and su3quantities.py are byte-identical to commit 2300201 (every prediction file stores their
#                     sha256 and the hash of su3manifest.PARAMS), compared by git and byte for byte against the blobs
#                     of 2300201, and no other file (untracked or ignored) lies under predictions/
#  14. [studies]      the stored studies of round 1 byte-identical to commit 2300201: no file of rehearsal/ that 2300201
#                     holds is changed or gone (new files of round 2 may be added beside them), and code/su3rehearse.py
#                     and code/su3passrates.py, which made them, are unchanged; by git and byte for byte
#  15. [check-study]  rehearsal/checkstudy/study.json and study.txt recomputed by code/su3checkstudy.py verify (the six
#                     candidates of the four stored snapshots, their exact Stage 0 distributions, 100,000 trials per
#                     line, the cross-check against su3analysis's candidate rule, the caution from round1_record/) and
#                     compared byte for byte (DESIGN_FINAL R18 (ii)); a file beside the two is flagged (judgement
#                     B6); about 3.5 to 4.5 minutes
#  16. [fault-path]   the stored whole-path rehearsal with planted readout faults (DESIGN_FINAL R18 (i)):
#                     code/su3faultpath.py verify runs the runner's own "rehearse --fake FakeMarrakesh --seed 20261202"
#                     with --stage 0 in three scenarios (no fault; P(0|1) = 0.30 on q1 of candidate A; on q1 of each of
#                     A to E; the fault is put in after the ranking and the export), and after the FAIL of the third
#                     the attempt at Stage 1; it compares the Stage 0 part of every scenario (verdict, label, which
#                     candidates passed and why not, n of 6, selection, consequences, the lines Stage 0 ran on, the
#                     faults), the refusal of Stage 1 and every top-level field (the limits, the command, the seed,
#                     the snapshot, the exact model's figure, ...) with rehearsal/faultpath/summary.json, applies the
#                     expected outcomes to the STORED document as well (every stage it holds), flags a file in
#                     rehearsal/faultpath/ other than the two, and checks that summary.txt is the text of
#                     summary.json (judgements B5, B6).  It does NOT re-derive the Stage 1 and Stage 2 parts
#                     of the first two scenarios: "code/su3faultpath.py verify --full" does (every stage, both files
#                     byte for byte; measured 575 s for the same work in "run" on 2026-12-12).  For those stored parts
#                     it checks only that they agree with each other and with the Stage 0 part (judgement X4 of check
#                     round 2: the label is the verdict with the words of the Stage 0 label after it, FAIL exactly
#                     when a number lies beyond tau and D is above tau, the worst difference has the size of D, tau
#                     is the stage's tolerance, the three stages expected to pass read PASS, variant, dropped arms,
#                     gate randomisation and faults as Stage 0 fixed them); a change of D that stays on its side of
#                     tau, with the worst difference following it (its sign is held to nothing), is seen by --full
#                     only.  Local mode ignores gate
#                     randomisation and the idle pulses, so this rehearsal tests neither.  Measured 199 s on 2026-12-12
#                     (load average about 2)
# and prints OK, or FAILED with the steps that failed.
#
# Run time (round 2): the six-line exports make step 5 about three times as long as below (about 3 to 4 minutes per
# folder, measured 196 s each with the three run side by side on 2026-12-12) and step 6 about 8 s per folder; steps 12 to
# 14 take under a second.  Round 1's measurements, as written then:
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
# read: HOME points at a temporary folder for the whole run, every QISKIT_IBM_* and every GIT_* variable is removed
# (GIT_NO_REPLACE_OBJECTS=1 is then set for the script's own git calls), and every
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
# git as the runner calls it (run_su3._git_env; judgement X1 of check round 2): no GIT_* variable of the caller reaches
# a git call of this script (GIT_DIR, GIT_INDEX_FILE, GIT_CONFIG_* and the like could show git another repository,
# index or setting), and replace refs are not honoured (with one, git shows another object under the name of a blob
# or of commit 2300201, and the comparisons of steps 12 to 14 would read the replacement)
for v in "${!GIT_@}"; do unset "$v"; done
export GIT_NO_REPLACE_OBJECTS=1

if [ ! -x "$PY" ]; then
    echo "FAILED: the interpreter $PY is not there (set SU3_PY to the pinned Python)"
    exit 2
fi

ALL_STEPS="tests evidence pins independent predict export export-independent passrates summaries thrown-away"
ALL_STEPS="$ALL_STEPS z3-margins stage0-lines round1-record frozen studies"
ALL_STEPS="$ALL_STEPS check-study fault-path"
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

# judgement X2 of check round 2: byte code beside the source.  Python reads a matching .pyc from a __pycache__ folder in
# place of the source file, also under -B (which only stops the writing), so a step that imports the code, the checks
# or the tests would run something else than the files that the steps evidence and pins compare.  As at the runner's
# own gate (run_su3.interpreter_problems), nothing runs while one lies there.  (Every Python call of this script and
# of the tests is started with -B, so the package's own commands leave none behind.)
BYTEDIRS=()
for v in code checks tests; do [ -e "$v" ] && BYTEDIRS+=("$v"); done        # a folder that is not there holds none
: > "$TMP/bytecode.list"
if [ ${#BYTEDIRS[@]} -ne 0 ] && ! find -H "${BYTEDIRS[@]}" -name __pycache__ -prune -print0 -o -name '*.pyc' -print0 \
        > "$TMP/bytecode.list" 2> "$TMP/bytecode.err"; then
    echo "FAILED: code/, checks/ and tests/ could not be searched for byte code ($(head -n 1 "$TMP/bytecode.err"));" \
         "no step was run"
    exit 2
fi
BYTECODE=()
while IFS= read -r -d '' v; do BYTECODE+=("$v"); done < <(LC_ALL=C sort -z "$TMP/bytecode.list")
if [ ${#BYTECODE[@]} -ne 0 ]; then
    list="$(printf '%s, ' "${BYTECODE[@]:0:10}")"
    list="${list%, }"
    [ ${#BYTECODE[@]} -gt 10 ] && list="$list and $((${#BYTECODE[@]} - 10)) more"
    echo "FAILED: a __pycache__ folder or a *.pyc file lies under code/, checks/ or tests/ ($list): remove it; byte" \
         "code there could run instead of the committed source. No step was run"
    exit 2
fi

step tests "tests/run_all.py" "$PY" -I -B tests/run_all.py

# 2. the evidence the pre-registration quotes: every pinned sha256 against the file now present (no git needed)
step evidence "evidence files against the parameter file's evidence_sha256" "$PY" -I -B -c '
import hashlib, json, os, sys
with open("preregistration/parameters_su3_round2.json") as f:
    ev = json.load(f).get("evidence_sha256")
if not isinstance(ev, dict) or not ev:
    print("preregistration/parameters_su3_round2.json holds no evidence_sha256: nothing to compare")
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
# judgement B6: the folders of the two stored studies of round 2 hold only the files the parameter file pins by name
for fo in ("rehearsal/checkstudy", "rehearsal/faultpath"):
    if os.path.isdir(fo):
        for name in sorted(os.listdir(fo)):
            if "%s/%s" % (fo, name) not in ev:
                bad += 1
                print("%s/%s: a file the study does not write (the parameter file pins no such file)" % (fo, name))
if bad:
    print("An evidence file the pre-registration quotes has changed: find out why (the other steps of verify.sh "
          "re-derive most of them) before writing the parameter file again.")
sys.exit(1 if bad else 0)
'

# 2b. the code, the predictions and the launcher the parameter file pins (judgement B6), computed here as the runner's
# code_hashes, prediction_hashes and launcher_sha256 define them (SPEC 12.1, 13.2), without importing the runner
step pins "code, predictions and launcher against the parameter file's code_sha256, predictions_sha256, launcher_sha256" \
    "$PY" -I -B -c '
import glob, hashlib, json, os, sys
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()
with open("preregistration/parameters_su3_round2.json") as f:
    doc = json.load(f)
code = {}
unreadable = []
for root, dirs, files in os.walk("code", onerror=lambda e: unreadable.append(e.filename)):
    dirs[:] = sorted(x for x in dirs if x != "__pycache__")
    for name in sorted(files) + [x for x in dirs if os.path.islink(os.path.join(root, x))]:
        p = os.path.join(root, name)
        key = os.path.relpath(p, "code").replace(os.sep, "/")
        if os.path.islink(p):
            code[key] = "symbolic link to %s" % os.readlink(p)
        elif os.path.isfile(p):
            code[key] = sha(p)
        else:
            code[key] = "not a regular file"
for u in unreadable:
    code[os.path.relpath(u, "code").replace(os.sep, "/") + "/"] = "unreadable folder"
preds = {os.path.basename(p): sha(p) for p in sorted(glob.glob("predictions/*.json"))}
launcher = sha("su3.sh") if os.path.isfile("su3.sh") else None
bad = 0
for key, prefix, now in (("code_sha256", "code/", code), ("predictions_sha256", "predictions/", preds)):
    pinned = doc.get(key)
    if not isinstance(pinned, dict) or not pinned:
        print("%s: the parameter file holds no %s" % (key, key))
        bad += 1
        continue
    diff = sorted(n for n in set(pinned) | set(now) if pinned.get(n) != now.get(n))
    for n in diff:
        print("%s%s: %s" % (prefix, n, "MISSING (the parameter file pins it)" if n not in now else
              "NOT PINNED by the parameter file" if n not in pinned else "DIFFERS from the sha256 the parameter file pins"))
    bad += len(diff)
    print("%s: %d files compared, %d differ" % (key, len(set(pinned) | set(now)), len(diff)))
if doc.get("launcher_sha256") != launcher or launcher is None:
    print("su3.sh: %s" % ("MISSING" if launcher is None else "DIFFERS from the launcher_sha256 the parameter file pins"))
    bad += 1
else:
    print("launcher_sha256: su3.sh same as pinned")
if bad:
    print("A file the parameter file pins has changed: find out why before writing the parameter file again.")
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

# 12-14 (round 2): git comparisons with round 1's commit
ROUND1_COMMIT=230020186ce0246d20d3e48d81fe5276757d3c25
# no attributes file outside the package is read (judgement B4); one inside the package fails the steps (below)
git_pkg() { git -C "$PKG" -c core.attributesFile=/dev/null "$@"; }
need_git() {
    if ! git_pkg rev-parse --verify --quiet "$ROUND1_COMMIT^{commit}" >/dev/null; then
        echo "the package's git history does not hold round 1's commit $ROUND1_COMMIT (this step needs the .git folder)"
        return 1
    fi
}
# judgement B4: the bytes themselves.  Arguments: mode (exact: the worktree folder holds exactly the files of the
# commit's folder; present: every file of the commit's folder is there unchanged, others may be added), then pairs
# OLD=NEW (a path at commit 2300201 and the worktree path that must hold its bytes; a folder: every file below it).
# Before comparing: refused when a .gitattributes file lies anywhere in the package, when .git/info/attributes
# exists, when git is set to read another attributes file, or when any file of the index carries the skip-worktree
# or assume-unchanged flag.
bytes_check() {
    "$PY" -I -B - "$ROUND1_COMMIT" "$@" <<'PYEOF'
import hashlib, os, subprocess, sys
commit, mode, pairs = sys.argv[1], sys.argv[2], sys.argv[3:]
def git(*a, inp=None):
    return subprocess.run(["git", "-c", "core.attributesFile=/dev/null"] + list(a), input=inp, capture_output=True)
bad = 0
# anything that could make git hide a change
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if not (root == "." and d == ".git")]
    if ".gitattributes" in files:
        print("%s: a .gitattributes file could hide a change from git; it is not part of the package" %
              os.path.join(root, ".gitattributes")[2:])
        bad += 1
info = git("rev-parse", "--git-path", "info/attributes").stdout.decode().strip()
if info and os.path.exists(info):
    print("%s exists: it could hide a change from git" % info)
    bad += 1
cfg = subprocess.run(["git", "config", "--get", "core.attributesFile"], capture_output=True).stdout.decode().strip()
if cfg:
    print("git is set to read the attributes file %s (core.attributesFile): it could hide a change from git" % cfg)
    bad += 1
flags = [ln for ln in git("ls-files", "-v", "-z").stdout.decode().split("\0") if ln]
hidden = [ln[2:] for ln in flags if ln[0] == "S" or ln[0].islower()]
for h in hidden[:10]:
    print("%s: carries git's skip-worktree or assume-unchanged flag, which hides a change from git" % h)
bad += len(hidden)
# judgement X1 of check round 2: a replace ref makes git show another object under the name of a blob, a tree or a
# commit.  This script's git calls do not honour them (GIT_NO_REPLACE_OBJECTS=1, set at its top); one that exists
# fails the step all the same, like the flags above
refs = git("for-each-ref", "--format=%(refname)", "refs/replace")
replaced = [ln for ln in refs.stdout.decode().splitlines() if ln.strip()]
for r in replaced[:10]:
    print("%s: a replace ref (git would show another object under that name); it could hide a change from git "
          "(it is not part of the package; git replace -d %s removes it)" % (r, r.rsplit("/", 1)[-1]))
bad += len(replaced)
if refs.returncode:
    print("git for-each-ref refs/replace failed: it cannot be said that git holds no replace ref")
    bad += 1
def sha(b):
    return hashlib.sha256(b).hexdigest()
n = 0
for pair in pairs:
    old, new = pair.split("=", 1)
    ls = git("ls-tree", "-r", "-z", "--full-tree", commit, "--", old)
    if ls.returncode:
        print("%s: git cannot list it at %s" % (old, commit[:7]))
        bad += 1
        continue
    entries = [e for e in ls.stdout.decode().split("\0") if e]
    if not entries:
        print("%s: not in commit %s" % (old, commit[:7]))
        bad += 1
        continue
    want = {}
    for e in entries:
        meta, path = e.split("\t", 1)
        want[path] = meta.split()[2]
    blobs = git("cat-file", "--batch", inp="".join("%s\n" % b for b in want.values()).encode()).stdout
    pos, content = 0, {}
    for path, oid in want.items():
        head_end = blobs.index(b"\n", pos)
        size = int(blobs[pos:head_end].split()[2])
        content[path] = blobs[head_end + 1:head_end + 1 + size]
        pos = head_end + 1 + size + 1
    seen = set()
    for path, data in content.items():
        wt = new + path[len(old):]
        seen.add(os.path.normpath(wt))
        n += 1
        if os.path.islink(wt) or not os.path.isfile(wt):
            print("%s: MISSING or not a regular file (2300201 holds %s)" % (wt, path))
            bad += 1
        else:
            with open(wt, "rb") as f:
                if sha(f.read()) != sha(data):
                    print("%s: its bytes DIFFER from %s at 2300201" % (wt, path))
                    bad += 1
    if mode == "exact" and os.path.isdir(new):
        for root, dirs, files in os.walk(new):
            for fn in files:
                p = os.path.normpath(os.path.join(root, fn))
                if p not in seen:
                    print("%s: a file that %s at 2300201 does not hold" % (p, old))
                    bad += 1
print("%d files compared byte for byte with commit 2300201 (sha256 of the worktree file against git's blob): %s" % (
    n, "all the same" if not bad else "%d problem(s)" % bad))
sys.exit(1 if bad else 0)
PYEOF
}

round1_record_check() {
    need_git || return 1
    local bad=0 old new a b
    for old in hardware_run isa/ibm_marrakesh preregistration/PREREGISTRATION_su3_round1.md \
               preregistration/parameters_su3_round1.json preregistration/parameter_block.txt; do
        new="round1_record/$old"
        a="$(git_pkg rev-parse --verify --quiet "$ROUND1_COMMIT:$old")"
        b="$(git_pkg rev-parse --verify --quiet "HEAD:$new")"
        if [ -n "$a" ] && [ "$a" = "$b" ]; then
            echo "$old (2300201) = $new (HEAD): ${a:0:12}"
        else
            echo "$old (2300201) ${a:-missing} DIFFERS from $new (HEAD) ${b:-missing}"
            bad=1
        fi
    done
    if git_pkg diff --quiet HEAD -- round1_record; then
        echo "round1_record/: no change against HEAD (worktree and index)"
    else
        echo "round1_record/ DIFFERS from HEAD:"; git_pkg diff --stat HEAD -- round1_record | tail -n 5
        bad=1
    fi
    local extra
    extra="$(git_pkg ls-files --others -- round1_record)"
    if [ -n "$extra" ]; then
        echo "untracked files under round1_record/:"; echo "$extra" | head -n 5
        bad=1
    else
        echo "round1_record/: no untracked file"
    fi
    bytes_check exact hardware_run=round1_record/hardware_run isa/ibm_marrakesh=round1_record/isa/ibm_marrakesh \
        preregistration/PREREGISTRATION_su3_round1.md=round1_record/preregistration/PREREGISTRATION_su3_round1.md \
        preregistration/parameters_su3_round1.json=round1_record/preregistration/parameters_su3_round1.json \
        preregistration/parameter_block.txt=round1_record/preregistration/parameter_block.txt || bad=1
    # nothing else under round1_record/ (the five moved paths only)
    local other
    other="$(find round1_record -mindepth 1 -maxdepth 1 ! -name hardware_run ! -name isa ! -name preregistration; \
             find round1_record/isa -mindepth 1 -maxdepth 1 ! -name ibm_marrakesh 2>/dev/null; \
             find round1_record/preregistration -mindepth 1 -maxdepth 1 ! -name PREREGISTRATION_su3_round1.md \
                 ! -name parameters_su3_round1.json ! -name parameter_block.txt 2>/dev/null)"
    if [ -n "$other" ]; then
        echo "round1_record/ holds something round 1's record did not:"; echo "$other" | head -n 5
        bad=1
    fi
    return $bad
}
step round1-record "round 1's record unchanged in round1_record/ (against commit 2300201)" round1_record_check

frozen_check() {
    need_git || return 1
    local bad=0 extra
    local files="predictions code/su3models.py code/su3circuits.py code/su3predict.py code/su3manifest.py code/su3quantities.py"
    # shellcheck disable=SC2086
    if git_pkg diff --quiet --no-renames "$ROUND1_COMMIT" -- $files; then
        echo "predictions/ and the five frozen code files: byte-identical to 2300201"
    else
        # shellcheck disable=SC2086
        echo "DIFFER from 2300201:"; git_pkg diff --no-renames --stat "$ROUND1_COMMIT" -- $files | tail -n 8
        bad=1
    fi
    extra="$(git_pkg ls-files --others -- predictions)"
    if [ -n "$extra" ]; then
        echo "untracked files under predictions/:"; echo "$extra" | head -n 5
        bad=1
    fi
    bytes_check exact predictions=predictions || bad=1
    bytes_check present code/su3models.py=code/su3models.py code/su3circuits.py=code/su3circuits.py \
        code/su3predict.py=code/su3predict.py code/su3manifest.py=code/su3manifest.py \
        code/su3quantities.py=code/su3quantities.py || bad=1
    return $bad
}
step frozen "predictions/ and the five frozen code files byte-identical to commit 2300201" frozen_check

studies_check() {
    need_git || return 1
    local bad=0
    # every file of rehearsal/ at 2300201: unchanged and present (lower-case a: additions are not listed)
    if git_pkg diff --quiet --no-renames --diff-filter=a "$ROUND1_COMMIT" -- rehearsal code/su3rehearse.py \
            code/su3passrates.py; then
        echo "rehearsal/ (every file 2300201 holds), code/su3rehearse.py and code/su3passrates.py: byte-identical to 2300201"
    else
        echo "DIFFER from 2300201:"
        git_pkg diff --no-renames --diff-filter=a --stat "$ROUND1_COMMIT" -- rehearsal code/su3rehearse.py \
            code/su3passrates.py | tail -n 8
        bad=1
    fi
    bytes_check present rehearsal=rehearsal code/su3rehearse.py=code/su3rehearse.py \
        code/su3passrates.py=code/su3passrates.py || bad=1
    return $bad
}
step studies "round 1's stored studies byte-identical to commit 2300201" studies_check

# 15. round 2's stored study of the check of a line (DESIGN_FINAL R18 (ii)): recomputed and compared byte for byte
step check-study "rehearsal/checkstudy/ re-derived (su3checkstudy verify)" "$PY" -I -B code/su3checkstudy.py verify

# 16. round 2's whole-path rehearsal with planted readout faults (DESIGN_FINAL R18 (i)): the Stage 0 part of every
# scenario and the refusal of Stage 1 after the FAIL re-derived and compared (the rehearsal folders go into $TMP)
step fault-path "rehearsal/faultpath/ Stage 0 part re-derived (su3faultpath verify)" "$PY" -I -B code/su3faultpath.py \
    verify --work "$TMP/faultpath"

echo
if [ ${#FAILED[@]} -ne 0 ]; then
    echo "FAILED: ${FAILED[*]}"
    exit 1
fi
if [ "$WANT" != "$ALL_STEPS" ]; then
    echo "OK (only the steps: $WANT)"
    exit 0
fi
echo "OK: tests, evidence hashes, the pinned code, predictions and launcher, independent predictions and their"
echo "    stored output, predict comparison, export"
echo "    verification and the independent export check on every stored export, stored pass rates of every device"
echo "    model, rehearsal summaries, thrown-away output, the stored Z3 margins, the Stage 0 agreement of the"
echo "    lines, round 1's record, the frozen files, round 1's stored studies, round 2's study of the check and the"
echo "    Stage 0 part of round 2's whole-path rehearsal with planted faults all pass"
exit 0
