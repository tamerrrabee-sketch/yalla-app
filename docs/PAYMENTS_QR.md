# Pay by QR (kept ready, not switched on)

How it will work: the provider opens a booking in the provider page and taps **Show payment QR**. The visitor scans it with the phone camera; Paymob's page opens and they pay with Apple Pay, a card or a wallet. The price comes from the booking on the server; only Paymob's signed callback marks a payment as paid.

Built and waiting: `supabase/functions/create_payment`, `supabase/functions/paymob_webhook`, `supabase/pending/payments.sql`, the button in `js/provider-app.js` (hidden until `payments: 'paymob'` is in config.js).

To switch on (owner):
1. Registered business (commercial register + tax card) and an Egyptian business bank account.
2. Paymob merchant account with Apple Pay and cards enabled; ask for the integration IDs.
3. Put `PAYMOB_SECRET_KEY`, `PAYMOB_PUBLIC_KEY`, `PAYMOB_HMAC_SECRET`, `PAYMOB_INTEGRATION_IDS` into Supabase → Edge Functions → Secrets yourself (never in chat).
4. Set the Paymob transaction callback URL to `https://mvpwzobxuijvntcgvdru.supabase.co/functions/v1/paymob_webhook`.
5. Tell Claude: the table is applied, the functions deployed, tested with Paymob test cards on staging, then the button is switched on.

## Test status (2 Jan 2027)
- Paymob account created (test mode). Card integration 6133466 ("Yalla cards test") reports to the **staging** webhook.
- Staging: payments table applied; create_payment and paymob_webhook deployed; the four PAYMOB_* secrets entered by the owner.
- Test page: `js/staging-pay.html` (+ `js/staging-config.js`) is a copy of the provider page wired to staging and Paymob test mode only. Remove both files when payment testing is finished.
- Production: nothing applied yet; the live button stays hidden until Paymob approves the business and the live keys are set.
