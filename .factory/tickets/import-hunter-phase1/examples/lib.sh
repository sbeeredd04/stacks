# Shared helpers. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
HUNTER="$(cd "$ROOT/../entries" && pwd)"
entries_count() { find entries -maxdepth 1 -name '*.yaml' | wc -l | tr -d ' '; }
