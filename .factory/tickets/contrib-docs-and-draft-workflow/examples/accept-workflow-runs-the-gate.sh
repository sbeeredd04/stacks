#!/usr/bin/env bash
. "$(dirname "$0")/lib.sh"; exists "$WF"
for needle in "scripts/refresh.py" "scripts/build_readme.py" "scripts/check.sh" "GITHUB_TOKEN"; do
  grep -q "$needle" "$WF" || { echo "workflow lacks $needle"; exit 1; }
done
! grep -qE 'secrets\.[A-Z_]+' "$WF" || [ "$(grep -oE 'secrets\.[A-Z_]+' "$WF" | sort -u)" = "secrets.GITHUB_TOKEN" ] || { echo "uses a secret other than GITHUB_TOKEN"; exit 1; }
