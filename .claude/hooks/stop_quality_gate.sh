#!/usr/bin/env bash
# Stop hook: run the quality gate; block the stop once if it fails.
input="$(cat)"
root="$(cd "$(dirname "$0")/../.." && pwd)"
if out="$("$root/scripts/quality_gate.sh" 2>&1)"; then
  exit 0
fi
if printf '%s' "$input" | grep -q '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then
  # Already blocked once in this stop sequence: report, do not loop.
  printf '{"systemMessage": %s}\n' "$(printf 'ORIGIN quality gate still failing:\n%s' "$out" | tail -c 1500 | python3 -c 'import json,sys;print(json.dumps(sys.stdin.read()))')"
  exit 0
fi
printf 'ORIGIN quality gate failed. Fix before finishing:\n%s\n' "$(printf '%s' "$out" | tail -c 3000)" >&2
exit 2
