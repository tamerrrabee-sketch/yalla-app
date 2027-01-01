// NOT DEPLOYED YET (kept ready, docs/PAYMENTS_QR.md). Creates a Paymob payment for one booking and returns the
// checkout link the provider shows as a QR code; the visitor scans it and pays with Apple Pay, a card or a wallet.
// Rules: only the booking's own provider may ask; the amount is read from the booking on the server, never from the
// phone; one pending payment per booking and attempt (idempotent); no secret ever leaves this function.
// Secrets (Supabase → Edge Functions → Secrets): PAYMOB_SECRET_KEY, PAYMOB_PUBLIC_KEY, PAYMOB_INTEGRATION_IDS (comma list),
// SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY (set by Supabase).
import { createClient } from 'npm:@supabase/supabase-js@2';

const cors = { 'Access-Control-Allow-Origin': 'https://tamerrrabee-sketch.github.io', 'Access-Control-Allow-Headers': 'authorization, content-type, apikey, x-client-info, x-supabase-api-version', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } });

Deno.serve(async req => {
  if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
  if (req.method !== 'POST') return reply({ code: 'method' }, 405);
  const secret = Deno.env.get('PAYMOB_SECRET_KEY'), pub = Deno.env.get('PAYMOB_PUBLIC_KEY');
  const ids = (Deno.env.get('PAYMOB_INTEGRATION_IDS') || '').split(',').map(s => Number(s.trim())).filter(Boolean);
  if (!secret || !pub || !ids.length) return reply({ code: 'not_configured' });

  const url = Deno.env.get('SUPABASE_URL')!;
  const asCaller = createClient(url, Deno.env.get('SUPABASE_ANON_KEY')!, { global: { headers: { Authorization: req.headers.get('Authorization') || '' } } });
  const admin = createClient(url, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
  const { data: me } = await asCaller.rpc('my_provider_id');
  if (!me) return reply({ code: 'not_provider' }, 403);

  let bookingId = '';
  try { bookingId = String((await req.json()).booking_id || ''); } catch (_) { return reply({ code: 'bad_request' }, 400); }
  const { data: b } = await admin.from('bookings').select('id, provider_id, total_egp, status, title').eq('id', bookingId).maybeSingle();
  if (!b || b.provider_id !== me) return reply({ code: 'not_found' }, 404);
  if (!['confirmed', 'accepted', 'started', 'completed'].includes(b.status)) return reply({ code: 'not_payable' });
  if (!b.total_egp || b.total_egp < 1) return reply({ code: 'no_price' });

  const { data: paid } = await admin.from('payments').select('id').eq('booking_id', b.id).eq('status', 'captured').maybeSingle();
  if (paid) return reply({ code: 'already_paid' });
  const { count } = await admin.from('payments').select('id', { count: 'exact', head: true }).eq('booking_id', b.id);
  const attempt = (count || 0) + 1;

  const res = await fetch('https://accept.paymob.com/v1/intention/', {
    method: 'POST',
    headers: { Authorization: 'Token ' + secret, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      amount: b.total_egp * 100, currency: 'EGP', payment_methods: ids,
      items: [{ name: String(b.title || 'Yalla booking').slice(0, 50), amount: b.total_egp * 100, quantity: 1 }],
      billing_data: { first_name: 'Yalla', last_name: 'Visitor', email: 'na@yalla.invalid', phone_number: 'NA', country: 'EG' },
      special_reference: b.id + ':' + attempt,
      notification_url: url + '/functions/v1/paymob_webhook',
    }),
  });
  if (!res.ok) return reply({ code: 'provider_error' }, 502);
  const j = await res.json();
  if (!j.client_secret) return reply({ code: 'provider_error' }, 502);
  await admin.from('payments').insert({ booking_id: b.id, attempt, provider_ref: String(j.id || ''), amount_egp: b.total_egp, status: 'pending' });
  return reply({ code: 'ok', url: 'https://accept.paymob.com/unifiedcheckout/?publicKey=' + encodeURIComponent(pub) + '&clientSecret=' + encodeURIComponent(j.client_secret), amount_egp: b.total_egp });
});
