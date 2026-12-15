# Privacy page and terms reviewed against the app (Phase 7 step 1, 15 Dec 2026)

Scope: the visitor app as built on `phase-7-launch` (= `main` + Phase 4 and Phase 6 branches, not yet on
staging/production). Every statement on the Privacy and Terms screens was checked against the code that does it.
This is an engineering check of *truthfulness*, not legal advice: the owner still needs a lawyer for the items at
the end (controller identity, legal basis, retention, contact).

## What the app really collects and sends

| Data | Where it goes | Code |
|---|---|---|
| Trip plan, journal, packing/to-do, medical card (blood group, allergies, conditions), medicine reminders, emergency contacts, settings | This phone only (`localStorage`). Medical card and reminders are never sent | `web/src/legacy/app.js` (`S.med`, `medIcs`), `js/cloud.js` has no medical field (unit test) |
| Automatic account | Supabase anonymous sign-in when the phone is online, with a Cloudflare Turnstile token | `js/cloud.js` `signInAnonymously` |
| Trip preferences: name (if typed), nationality, purpose, travel party, budget, step-free, language | `profiles` | `YC.saveProfile` |
| Email (only if the visitor creates an email + password account) | Supabase Auth | `YC.signUp` |
| Bookings, problem reports, reviews | `bookings` (`create_booking`), `reports`, `submit_review` | `js/cloud.js` |
| SOS: position, accuracy, latest booking (local id), language | `sos_events` → team alert | `insertSOS` |
| Treatment request: hospital, treatment text, preferred time, contact, language; visitor ticks consent first | `care_requests`, read by the team | `careSend`, `crOk` |
| Error reports: message, source, screen, app version, user agent — no user id, location or booking | `client_errors`, deleted after 30 days by pg_cron job `yalla-trim-errors` (migration 02) | `YC.logError` (unit test) |
| Journal backup (signed in, on request), community tips, loyalty points | Phase 6 tables | already described by `privJb`, `privTip`, `privPts` |
| Provider applications and uploaded documents | `provider_applications`, private bucket `provider-docs`, opened by the team through 60-second signed links | `js/provider-app.js`, `js/admin-app.js` |

Outside services contacted **without a tap** (they see the visitor's IP address): GitHub Pages (hosting), Google
Fonts, unpkg and esm.sh (libraries), Cloudflare Turnstile, Open-Meteo (weather, fixed city coordinates), Nager.Date
(holidays), AlAdhan (Hijri dates), open.er-api.com (exchange rates), OpenStreetMap tiles (maps) and Overpass
(embassies; **“Nearby essentials” sends the visitor's approximate position**), QR Server (**the plan QR sends the
plan link, which encodes the plan**). Opened only on tap: Google Maps/Apple Maps/OpenStreetMap links, Google
Translate, WhatsApp, government visa pages.

## Findings and what changed

| # | Text before | What the code does | Change |
|---|---|---|---|
| L1 | Privacy: “trip, bookings and settings … are also saved to our secure database” | The trip plan and settings are **not** sent; only trip preferences and bookings | Rewritten: what stays on the phone vs. what is saved |
| L2 | Privacy did not mention error reports | `client_errors` gets message, screen, version, user agent | New paragraph |
| L3 | Privacy did not mention treatment requests (health-related text) | Sent to the team, may be shared with the hospital, consent box | New paragraph |
| L4 | Privacy did not mention the automatic account or the email of an email account | Anonymous sign-in; email stored for email accounts | Added |
| L5 | Privacy named only Cloudflare Turnstile as an outside service | 11 services contacted automatically; Nearby sends position to Overpass; plan QR sends the plan link to QR Server | Full list, with the two position/plan cases called out |
| L6 | Privacy: provider documents not mentioned | Private bucket, team only, 60-second links | Added to the provider paragraph |
| L7 | Privacy: “ask the Yalla team to remove your cloud copy” | There is no contact channel and no deletion function | Says honestly that deleting the database copy in the app is not available yet and that, apart from error reports (30 days), nothing is deleted automatically. Fix: database function `delete_my_data()` (step 2a, migration 14, D-023) and the in-app screen Settings → *Delete my data in the database* with the privacy paragraph updated in 6 languages (step 2b, branch). **Closed in code; live only once migration 14 is applied (OWNER_TODO 10).** The sign-in account itself still needs the team on request (owner item: privacy contact) |
| L8 | Terms: “cancel free of charge any time before the service starts” | The app offers Cancel only **more than 24 hours before** the booked time (`canCancel`; the server would allow later) | Terms now state the 24-hour rule and what to do after it (report in My bookings). Owner decision D-022 below |
| L9 | Terms: “price … set by Yalla when you book” | Phase 4: the guide sets service prices; `create_booking` fixes the server price at booking | “the guide's own price for that service, shown before you book and fixed by Yalla when you book” |
| L10 | Terms did not say bookings are only on opened times | Phase 4 checkout offers only free slots; `create_booking` refuses others | New bullet |
| — | Kept as true: free for visitors; licence + ID checked (`required_document_kinds`, identity for all); example profiles not bookable; pay the guide in person, no online payment; 6-digit start code, new code in My bookings; no refund promise; not an emergency service (122/123/126); no ads, data not sold | | |

New texts: `privBody` (9 paragraphs) and `termsL` (9 bullets) in `web/src/data/T29.json` (en, ar) and
`lang/{fr,de,ru,zh}-x.json`. New unit test `web/test/legal.test.ts` ties the texts to the code: every `https://`
host in the visitor app must be classified and every automatically contacted one named on the privacy page in all
6 languages; error reports carry no user id/location/booking; the medical card and trip plan are never in
`js/cloud.js`; terms state the 24-hour rule (and `canCancel` enforces it) and the 6-digit code.

## D-022 (proposed, owner may change): cancellation window

The terms now describe the app (cancel in the app up to 24 h before). The database function `cancel_booking` allows
cancelling any time before the service starts. If the owner prefers “any time before start”, change `canCancel`,
the terms in 6 languages and `legal.test.ts` together; nothing else depends on it while there is no online payment.

## Still needed before launch (owner / lawyer) — added to OWNER_TODO.md

1. **Who is responsible for the data** (legal entity or person, country) and a **privacy contact email** to print on
   the Privacy page. Until then the app cannot honestly say how to ask for deletion.
2. **How long data is kept** (bookings, SOS events, provider documents after rejection; error reports already 30 days). Nothing else is
   deleted automatically today.
3. **Legal check** against Egypt's Personal Data Protection Law (Law 151/2020) and GDPR for EU visitors (legal basis,
   transfers outside Egypt/EU — Supabase region, US services), and whether treatment requests need explicit health
   data consent wording.
4. Store forms (Play data-safety, Apple privacy labels) can be filled from the table above.

Next engineering step (Phase 7 step 2, no account needed): an in-app “Delete my data in the database” function
(`delete_my_data()` RPC, own rows only, audit-logged, bookings kept anonymised for the provider), so L7 can be
closed in code rather than in text.

Step 2a (15 Dec 2026): the database part exists on the branch — `my_data_summary()` and `delete_my_data('DELETE')`, migration 14, 41 local SQL test passes. What it deletes, anonymises and refuses: DECISIONS D-023. The privacy text keeps saying "not available yet" until the app button (step 2b) ships and the migration is live.
