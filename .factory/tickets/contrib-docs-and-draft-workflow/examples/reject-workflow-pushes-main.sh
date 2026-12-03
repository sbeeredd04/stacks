#!/usr/bin/env bash
# The draft must not contain any way to write to main.
. "$(dirname "$0")/lib.sh"; exists "$WF"
if grep -nE 'push[^#]*\b(main|master)\b|--force|-f origin|HEAD:main|merge --admin|gh pr merge' "$WF"; then echo "workflow can write to main or merge"; exit 1; fi
grep -q 'refresh/' "$WF" || { echo "no refresh/ branch used"; exit 1; }
grep -q 'gh pr create' "$WF" || { echo "does not open a PR"; exit 1; }
