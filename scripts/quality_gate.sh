#!/usr/bin/env bash
# Quality gate for ORIGIN. Exit status 0 only if every check passes.
#   1. The delivered prototype, control tables and PDF are byte-identical.
#   2. src/verify.py passes with assertions enabled.
#   3. The unit and property tests in tests/ pass (fast suite).
#   4. Every JSON file under results/ and experiments/ parses.
# Usage: scripts/quality_gate.sh [--quick]   (--quick skips step 2)
set -u
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
fail=0
step() { printf '[gate] %s\n' "$1" >&2; }

step 'reference hashes'
if ! sha256sum --quiet -c experiments/reference_sha256.txt >&2; then
  step 'FAIL: a protected prototype file changed'; fail=1
fi

if [ "${1:-}" != "--quick" ]; then
  step 'src/verify.py'
  if ! "$PY" -B src/verify.py >/dev/null 2>"${TMPDIR:-/tmp}/origin_gate_verify.err"; then
    cat "${TMPDIR:-/tmp}/origin_gate_verify.err" >&2
    step 'FAIL: src/verify.py'; fail=1
  fi
fi

if [ -d tests ]; then
  step 'tests (ORIGIN_FAST=1)'
  if ! ORIGIN_FAST=1 "$PY" -B -m unittest discover -s tests -t . -q >/dev/null 2>"${TMPDIR:-/tmp}/origin_gate_tests.err"; then
    tail -40 "${TMPDIR:-/tmp}/origin_gate_tests.err" >&2
    step 'FAIL: tests'; fail=1
  fi
fi

step 'JSON syntax'
if ! "$PY" - >&2 <<'PYEOF'
import json, pathlib, sys
bad = []
for root in ('results', 'experiments'):
    for p in pathlib.Path(root).rglob('*.json'):
        try:
            json.loads(p.read_text())
        except Exception as e:
            bad.append(f'{p}: {e}')
if bad: print('\n'.join(bad), file=sys.stderr)
sys.exit(1 if bad else 0)
PYEOF
then step 'FAIL: invalid JSON'; fail=1; fi

[ $fail -eq 0 ] && step 'all checks passed'
exit $fail
