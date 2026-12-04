ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
need() { [ -e "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }
