#!/usr/bin/env bash
# Phase 4 step 2: two visitors race for the last place of a slot in two real sessions at the same time.
# Visitor A books and holds the transaction open for 3 s; visitor B books the same slot 1 s later.
# B must wait for A's lock and then get slot_full: never two bookings on a 1-place slot.
# Usage (after phase4_slots_test.sql): supabase/tests/phase4_slots_race.sh <database>
set -eo pipefail
DB=${1:?database}
P="psql -X -q -At -v ON_ERROR_STOP=1 -U postgres -d $DB"
SLOT=$($P -c "delete from public.bookings where client_ref like 'race-%';
  delete from public.availability_slots where provider_id = 't_slot2' and starts_at = date_trunc('hour', now()) + interval '9 days';
  insert into public.availability_slots (provider_id, starts_at, ends_at, capacity)
  values ('t_slot2', date_trunc('hour', now()) + interval '9 days', date_trunc('hour', now()) + interval '9 days 2 hours', 1) returning id")
SLOT=$(echo "$SLOT" | grep -E '^[0-9a-f-]{36}$')
claims() { echo "{\"sub\":\"$1\",\"role\":\"authenticated\",\"aal\":\"aal2\",\"email\":\"$2\"}"; }
book() {  # uid email ref hold_seconds
  $P 2>&1 <<SQL
begin;
set local role authenticated;
select set_config('request.jwt.claims', '$(claims "$1" "$2")', true);
select 'booked:' || (public.create_booking('$3', 't_slot2', p_slot_id => '$SLOT')).created;
select pg_sleep($4);
commit;
SQL
}
OUT=$(mktemp -d)
book 00000000-0000-0000-0000-000000000421 slot-visitor@test.local race-a-001 3 > "$OUT/a" & PA=$!
sleep 1
T0=$(date +%s)
book 00000000-0000-0000-0000-000000000425 slot-visitor2@test.local race-b-001 0 > "$OUT/b" & PB=$!
wait $PA || true; wait $PB || true
T1=$(date +%s)
echo "visitor A: $(tr '\n' ' ' < "$OUT/a")"
echo "visitor B: $(tr '\n' ' ' < "$OUT/b")"
LIVE=$($P -c "select count(*) from public.bookings where slot_id = '$SLOT' and status not in ('cancelled','declined')")
echo "live bookings on the 1-place slot: $LIVE; B finished after $((T1 - T0)) s"
grep -q 'booked:true' "$OUT/a" || { echo "RACE FAILED: A did not book"; exit 1; }
grep -q 'slot_full' "$OUT/b" || { echo "RACE FAILED: B was not refused with slot_full"; exit 1; }
[ "$LIVE" = 1 ] || { echo "RACE FAILED: $LIVE bookings on a 1-place slot"; exit 1; }
[ $((T1 - T0)) -ge 1 ] || { echo "RACE FAILED: B did not wait for A's lock"; exit 1; }
rm -rf "$OUT"
echo "SLOT RACE TESTS PASSED"
