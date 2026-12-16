#!/bin/sh
# Install the stacks skill (skills/stacks) for Claude Code and/or Codex. POSIX sh, no Python needed.
#   sh scripts/install-skill.sh --claude          # -> ${CLAUDE_SKILLS_DIR:-~/.claude/skills}/stacks
#   sh scripts/install-skill.sh --codex           # -> ${CODEX_SKILLS_DIR:-~/.agents/skills}/stacks
#   sh scripts/install-skill.sh --claude --codex  # both; add --link to symlink instead of copy
# An existing stacks install is replaced; any other folder at the target is left alone (exit 1).
set -eu
SRC=$(cd "$(dirname "$0")/../skills/stacks" && pwd)
usage() { sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; }
claude=0; codex=0; mode=copy
[ $# -gt 0 ] || { usage >&2; exit 2; }
for arg in "$@"; do
  case $arg in
    --claude) claude=1 ;;
    --codex) codex=1 ;;
    --link) mode=link ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $arg" >&2; usage >&2; exit 2 ;;
  esac
done
[ "$claude$codex" != 00 ] || { usage >&2; exit 2; }

install_to() {
  dest="$1/stacks"
  mkdir -p "$1"
  if [ -L "$dest" ] || [ -e "$dest" ]; then
    if [ -L "$dest" ] || grep -qx 'name: stacks' "$dest/SKILL.md" 2>/dev/null; then
      rm -rf "$dest"
    else
      echo "refusing: $dest exists and is not a stacks skill" >&2
      exit 1
    fi
  fi
  if [ "$mode" = link ]; then ln -s "$SRC" "$dest"; else cp -R "$SRC" "$dest"; fi
  echo "installed $dest ($mode)"
}

[ "$claude" = 1 ] && install_to "${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
[ "$codex" = 1 ] && install_to "${CODEX_SKILLS_DIR:-$HOME/.agents/skills}"
exit 0
