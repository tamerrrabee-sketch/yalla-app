# Pay by QR (kept ready, not switched on)

How it will work: the provider opens a booking in the provider page and taps **Show payment QR**. The visitor scans it with the phone camera; Paymob's page opens and they pay with Apple Pay, a card or a wallet. The price comes from the booking on the server; only Paymob's signed callback marks a payment as paid.

Built and waiting: `supabase/functions/create_payment`, `supabase/functions/paymob_webhook`, `supabase/pending/payments.sql`, the button in `js/provider-app.js` (hidden until `payments: 'paymob'` is in config.js).

To switch on (owner):
1. Registered business (commercial register + tax card) and an Egyptian business bank account.
2. Paymob merchant account with Apple Pay and cards enabled; ask for the integration IDs.
3. Put `PAYMOB_SECRET_KEY`, `PAYMOB_PUBLIC_KEY`, `PAYMOB_HMAC_SECRET`, `PAYMOB_INTEGRATION_IDS` into Supabase → Edge Functions → Secrets yourself (never in chat).
4. Set the Paymob transaction callback URL to `https://mvpwzobxuijvntcgvdru.supabase.co/functions/v1/paymob_webhook`.
5. Tell Claude: the table is applied, the functions deployed, tested with Paymob test cards on staging, then the button is switched on.
