#!/usr/bin/env python3
"""PreToolUse guard: refuse file-tool edits to the delivered prototype.

The protected list is experiments/reference_sha256.txt (prototype code, the
six control tables plus source.json, and the brief PDF). New work goes to
src/originlab/, tests/, experiments/, results/new/ and paper/.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def protected():
    ref = ROOT / 'experiments' / 'reference_sha256.txt'
    if not ref.exists():
        return set()
    return {(ROOT / line.split(maxsplit=1)[1].strip()).resolve()
            for line in ref.read_text().splitlines() if line.strip()}

def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    data = event.get('tool_input') or {}
    raw = data.get('file_path') or data.get('notebook_path')
    if not raw:
        return 0
    path = Path(raw)
    if not path.is_absolute():
        path = Path(event.get('cwd') or ROOT) / path
    if path.resolve() in protected():
        reason = (f'{path.relative_to(ROOT)} is part of the delivered prototype and is '
                  'protected by experiments/reference_sha256.txt. Write new code in '
                  'src/originlab/ and new outputs in results/new/.')
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': 'PreToolUse',
            'permissionDecision': 'deny',
            'permissionDecisionReason': reason}}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
