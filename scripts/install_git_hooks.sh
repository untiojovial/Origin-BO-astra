#!/usr/bin/env bash
# Point git at the versioned hooks in .githooks/ (pre-commit quality gate).
set -e
cd "$(dirname "$0")/.."
git config core.hooksPath .githooks
echo "core.hooksPath set to .githooks"
