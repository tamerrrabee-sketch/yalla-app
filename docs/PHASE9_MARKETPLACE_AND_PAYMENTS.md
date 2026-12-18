# Phase 9 provider marketplace and payments review (18 Dec 2026)

## Provider journey: what works today

| # | Step | State | Where |
|---|---|---|---|
| 1 | Provider registration | **Works** (kinds: guide, driver, camel, felucca, hotel, clinic, other). Hotels, clinics and "other" are stored but cannot be listed yet (`kind_not_listable`): the visitor app shows every listing as a bookable guide | provider.html, `provider_applications`, migration 09 |
| 2 | Identity and business documents | **Works, but thin**: identity for everyone, plus guide licence (guides), driving licence (drivers), medical licence (clinics). No commercial register, tax card, vehicle licence, insurance or activity licence yet | migrations 06–07, private bucket `provider-docs` |
| 3 | Team review and approval | **Works** (review each document, approve/reject application, set verified) | admin.html, `approve_provider_application`, `review_provider_document`, `admin_set_provider_verified` |
| 4 | Service creation | **Works** | `provider_save_service`, migration 04 |
| 5 | Pricing | **Works** (fixed EGP price per service; the server takes the price, never the phone) | migration 04, `create_booking` |
| 6 | Availability | **Works** (free time slots, double-booking blocked) | migration 05, race test `phase4_slots_race.sh` |
| 7 | Booking request | **Works** (hashed start code) | `create_booking` |
| 8 | Booking confirmation | **Works** (provider accepts/declines; start code checked on the day) | `provider_set_status` |
| 9 | Cancellation | **Partly**: works, but the 24-hour rule is enforced only in the app (risk M-02) | `cancel_booking` |
| 10 | Refund | **Not built** (nothing is paid online yet) | — |
| 11 | Commission calculation | **Partly**: percentage per provider recorded per booking; not reversed on cancel; not charged | migration 08 |
| 12 | Provider settlement | **Not built** | — |

Everything 1–8 has passed tests with stand-in data only. **No real provider has used it.** The 5 listed guides are
labelled example profiles and cannot be booked; they stay labelled until real guides replace them (no fake providers
or verified badges are created).

## Onboarding plan for Egyptian providers

**Before recruiting (owner decisions):** commission rate (suggested 10–15% for guides, to be decided), cancellation and
no-show policy, provider agreement (lawyer), who reviews documents and in how many days.

| Kind | Documents to require (confirm with a lawyer) | Where to find the first ones | First target |
|---|---|---|---|
| Tour guides | National ID; Ministry of Tourism guide licence (guides' syndicate card); photo; languages; police clearance if the lawyer advises | Egyptian Tour Guides Syndicate, guides the owner or his network have used, Egyptology graduates | 5 guides in Cairo/Giza, 3 in Luxor |
| Drivers / transport | National ID; driving licence; vehicle licence; insurance; company tourism-transport licence if a company | Licensed tourist-transport companies; airport transfer firms | 3 drivers in Cairo |
| Hotels / stays | Commercial register; tax card; Ministry of Tourism classification or licence | Small hotels and guesthouses in Luxor/Aswan (listing only until payments exist) | 5 listings |
| Activity operators (felucca, balloon, diving) | Commercial register; activity licence (e.g. Civil Aviation for balloons, CDWS for Red Sea diving); insurance | Operators with the licence visible | 3 operators |

**Process (uses what is already built):** 1) provider applies in provider.html; 2) uploads the documents; 3) the team
checks each document against its issuing body and, for guides, meets them (video call is enough to start); 4) the team
approves and only then sets "verified"; 5) the provider adds services, prices and free times; 6) the first 3 bookings
are followed up by phone; 7) review documents yearly (expiry dates).

**Pilot:** Cairo/Giza, 8 providers, 4 weeks, pay-on-the-day (no online payment), aim for 20 completed bookings and
collect real reviews. Only after that: payments.

## Payments and revenue plan (Paymob)

Current state: no payment code. The app tells visitors they pay the provider in person.

### Commercial facts (checked 18 Dec 2026)
- Paymob's published standard rate is 2.75% + EGP 3 per transaction, with weekly settlement and no monthly fee
  (source: paymob.com/en/pricing). Kashier publishes the same rate. Stripe does not support Egyptian businesses.
- Egypt's central bank licensing rules for payment providers took effect with a 12-month transition that closed in June
  2026; check that the chosen gateway holds its licence.
- Egypt charges 14% VAT; e-invoicing / e-receipts may apply to Yalla's commission. Ask an accountant.
- Example: a EGP 1,400 guide booking costs about EGP 41.50 in card fees; at 12% commission Yalla earns EGP 168 before
  VAT and fees, so about EGP 126 after the fee if Yalla absorbs it.

### Technical plan (Supabase Edge Functions; secrets only in Supabase → Edge Functions → Secrets)
| Part | Design |
|---|---|
| Payment initiation | `create_payment(booking_id)`: price from the booking on the server; creates a Paymob intention; idempotency key = booking id + attempt number; row in `payments` (`pending`) |
| Webhook verification | `paymob_webhook`: HMAC-SHA512 over Paymob's ordered fields, constant-time comparison; reject anything else; the success page never marks anything paid |
| Idempotency | Unique index on Paymob transaction id; repeated webhooks are processed once |
| Payment status | `pending → paid → refunded / partially_refunded / failed / expired`; booking becomes `confirmed` only after `paid` |
| Refunds | Team-only function, amount ≤ captured, reason required; status changes only when Paymob's refund webhook arrives |
| Cancellation | Server-side policy (fixes M-02): full refund ≥ 24 h before, none after (owner to confirm) |
| Commission | Calculated on the captured amount; void on full refund; adjusted on partial refund |
| Settlement | Weekly statement per provider (completed bookings − commission − fees); manual bank transfer marked paid by the team with a reference |
| Reconciliation | Nightly job: payments stuck in `pending` > 30 min; `paid` bookings without a captured payment; totals vs Paymob's settlement report |
| Audit trail | Every state change in `audit_log` with actor, before/after, Paymob ids |
| Tests (staging, Paymob test mode) | Test cards; forged HMAC rejected; duplicate webhook once; amount mismatch rejected; refund flow; reconciliation report |

**Activation gate:** the owner provides a registered business, an Egyptian business bank account and a Paymob
merchant account, puts the keys into Supabase secrets himself, and approves the staging test results. Only then is the
switch turned on in production.

Estimated build time once the account exists: about 1–2 weeks of work, including staging tests.
