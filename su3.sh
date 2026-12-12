#!/usr/bin/env bash
# su3.sh -- start the runner of the SU(3) one-plaquette device test with the pinned Python.
#
#   bash su3.sh <command> [options]        e.g.  bash su3.sh list --stage 1
#
# It does nothing else: it changes to this folder and runs code/run_su3.py with the interpreter of the
# SU(2) round's environment (read-only; always that one: no variable names another), isolated (-I) and without
# byte code (-B).  That environment is found relative to this folder (the SU(2) round's folder su2hq_round1 lies
# beside this package's folder on the same drive), so a drive mounted under another name runs as before.
# Started through a symbolic link, it finds the package folder from the file the link points to.
# The commands, and which of them contact IBM, are listed in README_RUN.md and by:
#   bash su3.sh --help
set -euo pipefail
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"     # a symbolic link to su3.sh is followed
PY="$HERE/../su2hq_round1/.venv/bin/python"
[ -x "$PY" ] || { echo "su3.sh: the pinned Python is not at $PY; nothing was run. The SU(2) round's folder su2hq_round1, with its .venv, must lie beside this package's folder on the same drive; put it back there, then run bash su3.sh <command> again" >&2; exit 2; }
cd "$HERE"
exec "$PY" -I -B code/run_su3.py "$@"
