// NOT DEPLOYED YET (kept ready, docs/PAYMENTS_QR.md). Paymob's transaction callback: the only place that marks a
// payment captured or failed. The HMAC-SHA512 over Paymob's ordered fields is checked with a timing-safe compare;
// anything unsigned or mismatched is refused. A duplicate callback changes nothing. The amount must match.
// Secrets: PAYMOB_HMAC_SECRET, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY.
import { createClient } from 'npm:@supabase/supabase-js@2';

// Field order from Paymob's HMAC documentation for transaction callbacks.
const FIELDS = ['amount_cents', 'created_at', 'currency', 'error_occured', 'has_parent_transaction', 'id', 'integration_id',
  'is_3d_secure', 'is_auth', 'is_capture', 'is_refunded', 'is_standalone_payment', 'is_voided', 'order.id', 'owner', 'pending',
  'source_data.pan', 'source_data.sub_type', 'source_data.type', 'success'];
const pick = (o: any, path: string) => path.split('.').reduce((v, k) => (v == null ? v : v[k]), o);

async function hmacHex(key: string, msg: string) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(key), { name: 'HMAC', hash: 'SHA-512' }, false, ['sign']);
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(msg)));
  return Array.from(sig, b => b.toString(16).padStart(2, '0')).join('');
}
function same(a: string, b: string) {
  if (a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

Deno.serve(async req => {
  const key = Deno.env.get('PAYMOB_HMAC_SECRET');
  if (!key) return new Response('not configured', { status: 503 });
  const given = new URL(req.url).searchParams.get('hmac') || '';
  let body: any; try { body = await req.json(); } catch (_) { return new Response('bad', { status: 400 }); }
  const t = body && body.obj; if (!t) return new Response('bad', { status: 400 });
  const msg = FIELDS.map(f => String(pick(t, f) ?? '')).join('');
  if (!same(await hmacHex(key, msg), given.toLowerCase())) return new Response('forbidden', { status: 403 });

  const admin = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!);
  const ref = String(pick(t, 'order.merchant_order_id') || t.special_reference || '');
  const [bookingId, attempt] = ref.split(':');
  const { data: p } = await admin.from('payments').select('id, amount_egp, status').eq('booking_id', bookingId).eq('attempt', Number(attempt) || 1).maybeSingle();
  if (!p) return new Response('unknown', { status: 404 });
  if (p.status !== 'pending') return new Response('ok');                       // duplicate callback: nothing changes
  if (Number(t.amount_cents) !== p.amount_egp * 100) return new Response('amount mismatch', { status: 409 });
  const status = t.success === true && !t.pending ? 'captured' : 'failed';
  await admin.from('payments').update({ status, provider_ref: String(t.id), updated_at: new Date().toISOString() }).eq('id', p.id).eq('status', 'pending');
  await admin.from('audit_log').insert({ actor_kind: 'system', action: 'payment.' + status, entity: 'payments', entity_id: p.id, detail: { booking: bookingId } });
  return new Response('ok');
});
