#!/usr/bin/env bash
# Checks the k6 load-test script against a local mock (CI and local). Does NOT measure staging.
# 1) the production project and unknown hosts are refused before any request;
# 2) a short run against the mock passes every threshold, books exactly the slot's places and refuses the rest.
set -u
cd "$(dirname "$0")/../.."
S=tests/load/k6_staging.js
fail=0

for target in https://mvpwzobxuijvntcgvdru.supabase.co https://example.com http://localhost:54329; do
  out=$(k6 run -q --no-summary -e STAGING_URL="$target" -e STAGING_ANON_KEY=x -e VUS=1 -e RAMP=1s -e HOLD=1s "$S" 2>&1); code=$?
  if [ $code -eq 0 ] || ! grep -q "Refusing to run" <<<"$out"; then echo "FAIL: $target was not refused (exit $code)"; fail=1
  else echo "OK: $target refused"; fi
done

node tests/load/mock_supabase.mjs 54329 3 & MOCK=$!
trap 'kill $MOCK 2>/dev/null' EXIT
sleep 1
k6 run -e ALLOW_LOCAL=1 -e STAGING_URL=http://127.0.0.1:54329 -e STAGING_ANON_KEY=public-test \
  -e VUS=10 -e RAMP=5s -e HOLD=10s -e SLOT_ID=00000000-0000-4000-8000-000000000001 -e SLOT_CAPACITY=3 -e GUESTS=3 \
  --summary-export tests/load/.dry_summary.json "$S" || { echo "FAIL: mock run did not pass its thresholds"; fail=1; }

python3 - <<'EOF' || fail=1
import json, sys
m = json.load(open('tests/load/.dry_summary.json'))['metrics']
created = m['bookings_created']['count']; refused = m['bookings_refused_slot_taken']['count']; bad = m['bookings_unexpected']['count']
print(f'bookings created {created}, refused as taken {refused}, unexpected {bad}')
ok = created == 3 and refused == 9 and bad == 0
print('OK: exactly the 3 places booked, 9 refused' if ok else 'FAIL: booking counts wrong'); sys.exit(0 if ok else 1)
EOF
rm -f tests/load/.dry_summary.json
[ $fail -eq 0 ] && echo "Load test script checks OK." || { echo "Load test script checks FAILED."; exit 1; }
