#!/usr/bin/env bash
# run: bash .factory/tickets/readme-generator/examples/accept-order.sh
. "$(dirname "$0")/lib.sh"
make_entry popular E0 0 none
make_entry b-one E1 0 none
make_entry a-one E1 0 none
make_entry top E2 1 none
make_entry top2 E2 3 none
echo "{\"schema\": 1, \"entries\": {$(health_record popular 999999 2026-12-01), $(health_record b-one 5 2026-12-01), $(health_record a-one 7 2026-12-01), $(health_record top 1 2026-12-01), $(health_record top2 2 2026-12-01)}}" > "$TMP/health.json"
render || exit 1
got="$(table_names | tr '\n' ' ')"
want="top2 top a-one b-one popular "
[ "$got" = "$want" ] || { echo "order was: $got"; echo "wanted:    $want"; exit 1; }
