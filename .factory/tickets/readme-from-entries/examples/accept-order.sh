#!/usr/bin/env bash
# run: bash .factory/tickets/readme-from-entries/examples/accept-order.sh
. "$(dirname "$0")/lib.sh"
entry popular E0 0 999999 2026-12-01
entry b-one E1 0 5 2026-12-01
entry a-one E1 0 7 2026-12-01
entry top E2 1 1 2026-12-01
entry top2 E2 2 2 2026-12-01
check_valid
render || exit 1
got="$(names '^## Stacks' | tr '\n' ' ')"
want="top2 top a-one b-one popular "
[ "$got" = "$want" ] || { echo "order was: $got"; echo "wanted:    $want"; exit 1; }
