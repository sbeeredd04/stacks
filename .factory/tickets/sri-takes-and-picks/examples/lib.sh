ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
need() { [ -f "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }
first_h2() { grep -m1 -E '^## ' "$1" | sed 's/^## //'; }
