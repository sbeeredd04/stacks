# Shared helpers. Not an example itself.
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
WF=.github/workflow-drafts/refresh.yml
exists() { [ -f "$1" ] || { echo "$1 does not exist yet"; exit 1; }; }
