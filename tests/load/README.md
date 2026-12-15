# Load test (staging only)

`k6_staging.js` simulates the launch-checklist target — **50 visitors at the same time** — on the
**staging** Supabase project (`xolejfzrlpvqruxwtojc`). It refuses any other address before sending a
request (the production project `mvpwzobxuijvntcgvdru` is named and refused explicitly).

## What it measures

| Scenario | What happens | Pass when |
|---|---|---|
| `browse` | ramps to `VUS` (50) visitors over 1 min, holds 2 min; each reads active providers, a provider's services, its free times (`list_free_slots`) and tips (`list_tips`), then pauses 1–3 s | failed reads < 1 %, p95 < 800 ms, p99 < 2 s, under 1 failed screen per 10 visitors |
| `book` (with `SLOT_ID`) | `GUESTS` guest accounts (default 5) make `BOOK_ATTEMPTS` (default 20, max 9 per guest — the server allows 10 per hour) booking attempts on **one** free time at the same moment | bookings created ≤ the time's places, every other attempt refused as `slot_full`/`slot_unavailable`, nothing else; p95 < 2 s; the time shows no free place afterwards |

## How to run it (needs the Phase 4–7 migrations on staging first — OWNER_TODO item 10)

1. In the **yalla-staging** SQL editor run part 1 of `supabase/tests/load_fixture.sql`; copy `slot_id`
   (and `service_id_if_needed` if t_real has services).
2. Staging must allow guest sign-ins without a captcha (Authentication → Attack Protection) for the
   test's 5 guest accounts; the default guest sign-in limit (about 30 per hour per address) is enough.
3. Install k6 (https://grafana.com/docs/k6/latest/set-up/install-k6/) and run, with the staging
   publishable key from Project Settings → API (a public key; do not commit it):

```
k6 run -e STAGING_URL=https://xolejfzrlpvqruxwtojc.supabase.co -e STAGING_ANON_KEY=<publishable key> \
       -e SLOT_ID=<slot_id> -e SLOT_CAPACITY=5 [-e SERVICE_ID=<id>] tests/load/k6_staging.js
```

4. Run part 2 of the fixture (commented) to check live bookings ≤ 5 and remove the test rows.
5. Record the k6 summary (p95, failure rate, bookings created/refused) in `docs/PHASE7_LOG.md` and tick
   the launch-checklist line only if every threshold passed.

Free-plan note: staging is a free Supabase project (shared CPU). A failure there says the free plan is too
small for 50 visitors at once, not necessarily that production (Pro recommended) would fail.

## Script check (no staging needed)

`tests/load/dry_run.sh` runs the script against `mock_supabase.mjs` (a local stand-in, not a performance
target): production and unknown hosts are refused; a short run books exactly the mock slot's 3 places and
refuses the other 9. CI runs it in the `load-script` job.
