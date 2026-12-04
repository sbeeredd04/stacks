#!/usr/bin/env bash
# sync_entries.sh must never delete or overwrite skills/, and must refuse a dest under skills/.
# Uses a temp dest so this example does not mutate live entries/.
. "$(dirname "$0")/lib.sh"
need skills/retro/LICENSE
need scripts/sync_entries.sh
before="$(sha256sum skills/retro/LICENSE skills/retro/SKILL.md skills/retro/README.md)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -a entries "$TMP/src"
cp -a entries "$TMP/dst"
AS_OF=2026-12-03 bash scripts/sync_entries.sh --source "$TMP/src" --dest "$TMP/dst" --no-commit --no-refresh --skip-gate
after="$(sha256sum skills/retro/LICENSE skills/retro/SKILL.md skills/retro/README.md)"
[ "$before" = "$after" ] || { echo "sync_entries.sh changed skills/retro:"; echo "before: $before"; echo "after: $after"; exit 1; }
# Refusing a dest under skills/: do not write YAML into the skill folder.
if AS_OF=2026-12-03 bash scripts/sync_entries.sh --source "$TMP/src" --dest skills/retro --no-commit --no-refresh --skip-gate --dry-run; then
  echo "expected dest under skills/ to be refused"
  exit 1
fi
after2="$(sha256sum skills/retro/LICENSE skills/retro/SKILL.md skills/retro/README.md)"
[ "$before" = "$after2" ] || { echo "refused dest still changed skills/retro"; exit 1; }
ls skills/retro/*.yaml >/dev/null 2>&1 && { echo "yaml files appeared under skills/retro"; exit 1; }
echo "ok: sync leaves skills/ alone and refuses dest under skills/"
exit 0
