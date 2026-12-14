# Payments plan (Phase 4, waiting for the owner's merchant account)

Status: **plan only**. No payment code exists; the app says "You pay the provider this fixed price when you meet. Online payment is coming soon."

## Provider choice
| Option | Fit for Yalla | Notes |
|---|---|---|
| **Paymob** (recommended) | Egypt-based, also KSA, UAE, Oman; cards, Egyptian mobile wallets, installments, kiosk | Webhook signed with HMAC-SHA512 over ordered fields (`?hmac=`); backend callback is the source of truth for status. Published standard card rate reported at 2.75% + EGP 3 (confirm in your own contract). |
| Kashier | Egypt | Same reported card rate; smaller ecosystem. |
| Stripe | Not usable directly | Stripe does not support businesses registered in Egypt; only possible through a company in a supported country. |
| Fawry / Geidea / OPay | Egypt | Quote-based pricing. |

Note: since June 2026 every Egyptian gateway must hold a licence under the Central Bank of Egypt's 2025 rules; check that the one you sign with does.

## What the owner provides
1. A registered business (commercial register + tax card) and a business bank account in Egypt.
2. A Paymob merchant account (test mode first). Give Claude **nothing secret in chat**: put `PAYMOB_SECRET_KEY`, `PAYMOB_PUBLIC_KEY`, `PAYMOB_HMAC_SECRET` and the integration IDs into **Supabase → Edge Functions → Secrets** yourself.
3. Refund and cancellation policy you are willing to honour (amounts, time limits).

## Design (must follow the brief)
- **Server creates the payment**: Edge Function `create_payment(booking_id)` reads the price from `bookings.price_snapshot` (never from the phone), creates a Paymob intention with an **idempotency key** = booking id + attempt, stores `payments(id, booking_id, provider_ref, amount_egp, status, created_at)`.
- **Webhook only decides**: Edge Function `paymob_webhook` verifies HMAC-SHA512 with a timing-safe compare, rejects otherwise; dedupes on Paymob transaction id; updates `payments.status` and then `bookings.status`; writes `audit_log`. The frontend "success" screen never marks anything paid.
- **Reconciliation**: nightly pg_cron job lists payments stuck in `pending` > 30 min and bookings `paid` without a captured payment; report to the team dashboard.
- **Refunds**: team-only function, amount ≤ captured, reason required, audit-logged; status changes only on the refund webhook.
- **Commission and settlement**: `commission_pct` per provider (stored in Phase 4), settlement report per provider per week; payouts are manual bank transfers until volume justifies automation.
- **Tests**: Paymob test cards on staging; forged webhook (bad HMAC) rejected; duplicate webhook processed once; amount mismatch rejected.
