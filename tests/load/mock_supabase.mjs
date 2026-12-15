// Tiny stand-in for the Supabase endpoints the load test calls, so CI can check the k6 script itself
// (scenarios, thresholds, staging guard) without touching any real project. It is NOT a performance target.
// Usage: node tests/load/mock_supabase.mjs [port] [slotCapacity]
import http from 'node:http';

const port = Number(process.argv[2] || 54329);
const capacity = Number(process.argv[3] || 3);
const SLOT = '00000000-0000-4000-8000-000000000001';
const bookings = new Map(); // client_ref+user -> row
let taken = 0, guest = 0;

function send(res, status, body) { res.writeHead(status, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(body)); }

http.createServer((req, res) => {
  let raw = '';
  req.on('data', c => { raw += c; });
  req.on('end', () => {
    const path = req.url.split('?')[0];
    if (!req.headers.apikey) return send(res, 401, { message: 'no apikey' });
    const body = raw ? JSON.parse(raw) : {};
    const user = (req.headers.authorization || '').replace('Bearer ', '');
    if (path === '/auth/v1/signup') return send(res, 200, { access_token: 'guest-' + (++guest), user: { id: 'g' + guest } });
    if (path === '/rest/v1/providers') return send(res, 200, [{ id: 't_real', name: 'Test Guide', kind: 'guide', price_egp: 1200, rating: null }]);
    if (path === '/rest/v1/provider_services') return send(res, 200, []);
    if (path === '/rest/v1/rpc/list_tips') return send(res, 200, []);
    if (path === '/rest/v1/rpc/list_free_slots') {
      return send(res, 200, taken < capacity ? [{ slot_id: SLOT, starts_at: '2027-01-01T08:00:00Z', ends_at: '2027-01-01T12:00:00Z', places_left: capacity - taken }] : []);
    }
    if (path === '/rest/v1/rpc/create_booking') {
      if (!user.startsWith('guest-')) return send(res, 401, { message: 'sign_in_required' });
      const key = user + '|' + body.p_client_ref;
      if (bookings.has(key)) return send(res, 200, [{ ...bookings.get(key), start_code: null, created: false }]);
      if (body.p_slot_id !== SLOT) return send(res, 404, { code: 'P0002', message: 'slot_unavailable' });
      if (taken >= capacity) return send(res, 404, { code: 'P0002', message: 'slot_full' });
      taken++;
      const row = { booking_id: 'b' + taken, total_egp: 1200, status: 'confirmed' };
      bookings.set(key, row);
      return setTimeout(() => send(res, 200, [{ ...row, start_code: '123456', created: true }]), 20);
    }
    send(res, 404, { message: 'not found ' + path });
  });
}).listen(port, '127.0.0.1', () => console.log('mock supabase on ' + port + ', slot capacity ' + capacity));
