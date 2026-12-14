// In-browser stand-in for @supabase/supabase-js used by tests/provider_check.py.
// It never touches the network. It mimics the result codes of the real database functions closely enough to drive the
// provider page; the real rules are proven by the SQL tests in supabase/tests/.
const W = window;
const db = W.__fakeDb || (W.__fakeDb = { signedIn: true, provider: null, services: [], slots: [], bookings: [] });
const calls = W.__calls || (W.__calls = []);
const uid = () => 'id-' + Math.random().toString(16).slice(2, 10);
const ok = data => Promise.resolve({ data, error: null });

function query(table) {
  let rows = (table === 'bookings' ? db.bookings : table === 'provider_services' ? db.services : table === 'availability_slots' ? db.slots : []).slice();
  const q = {
    select() { return q; },
    eq(c, v) { rows = rows.filter(r => r[c] === v || (c === 'provider_id' && r[c] === undefined)); return q; },
    gte(c, v) { rows = rows.filter(r => String(r[c]) >= String(v)); return q; },
    order(c, o) { const asc = !(o && o.ascending === false); rows.sort((a, b) => (a[c] > b[c] ? 1 : a[c] < b[c] ? -1 : 0) * (asc ? 1 : -1)); return q; },
    limit(n) { rows = rows.slice(0, n); return q; },
    then(res, rej) { calls.push(['from', table]); return Promise.resolve({ data: JSON.parse(JSON.stringify(rows)), error: null }).then(res, rej); },
  };
  return q;
}

function rpc(name, a) {
  calls.push(['rpc', name, a]);
  if (name === 'my_provider') return ok(db.provider ? [db.provider] : []);
  if (name === 'provider_save_service') {
    const en = (a.p_title_en || '').trim();
    if (en.length < 2 || en.length > 120) return ok('bad_title');
    if (!(a.p_duration_min >= 15 && a.p_duration_min <= 1440)) return ok('bad_duration');
    if (!(a.p_price_egp >= 1 && a.p_price_egp <= 1000000)) return ok('bad_price');
    if (a.p_id) {
      const s = db.services.find(x => x.id === a.p_id); if (!s) return ok('not_found');
      Object.assign(s, { title_en: en, title_ar: a.p_title_ar, duration_min: a.p_duration_min, price_egp: a.p_price_egp, active: a.p_active, sort: a.p_sort });
      return ok('ok:' + s.id);
    }
    if (db.services.length >= 20) return ok('too_many');
    const s = { id: uid(), title_en: en, title_ar: a.p_title_ar, duration_min: a.p_duration_min, price_egp: a.p_price_egp, active: a.p_active, sort: a.p_sort, created_at: new Date().toISOString() };
    db.services.push(s); return ok('ok:' + s.id);
  }
  if (name === 'provider_save_slot') {
    const s0 = new Date(a.p_starts_at), e0 = new Date(a.p_ends_at);
    if (!(e0 > s0) || e0 - s0 > 864e5 || s0 <= new Date()) return ok('bad_time');
    if (!(a.p_capacity >= 1 && a.p_capacity <= 50)) return ok('bad_capacity');
    const taken = id => db.bookings.filter(b => b.slot_id === id && !['cancelled', 'declined'].includes(b.status)).length;
    let s = null;
    if (a.p_id) {
      s = db.slots.find(x => x.id === a.p_id); if (!s) return ok('not_found');
      const n = taken(s.id);
      if (n && (a.p_starts_at !== s.starts_at || a.p_ends_at !== s.ends_at)) return ok('has_bookings');
      if (a.p_capacity < n) return ok('has_bookings');
    }
    if (db.slots.some(x => x.id !== a.p_id && new Date(x.starts_at) < e0 && new Date(x.ends_at) > s0)) return ok('overlap');
    if (s) Object.assign(s, { starts_at: a.p_starts_at, ends_at: a.p_ends_at, capacity: a.p_capacity, open: a.p_open });
    else { s = { id: uid(), starts_at: a.p_starts_at, ends_at: a.p_ends_at, capacity: a.p_capacity, open: a.p_open }; db.slots.push(s); }
    return ok('ok:' + s.id);
  }
  if (name === 'provider_delete_slot') {
    const i = db.slots.findIndex(x => x.id === a.p_id); if (i < 0) return ok('not_found');
    if (db.bookings.some(b => b.slot_id === a.p_id && !['cancelled', 'declined'].includes(b.status))) return ok('has_bookings');
    db.slots.splice(i, 1); return ok('ok');
  }
  if (name === 'provider_set_topic' || name === 'provider_set_status') return ok('ok');
  return Promise.resolve({ data: null, error: { message: 'unknown rpc ' + name } });
}

export function createClient() {
  const user = { id: 'u1', email: 'guide@example.com', is_anonymous: false };
  return {
    auth: {
      getSession: () => ok({ session: db.signedIn ? { user } : null }),
      signInWithPassword: () => { db.signedIn = true; return Promise.resolve({ error: null }); },
      signOut: () => { db.signedIn = false; return Promise.resolve({ error: null }); },
      resetPasswordForEmail: () => Promise.resolve({ error: null }),
    },
    from: query,
    rpc,
    channel() { const c = { on: () => c, subscribe: () => c }; return c; },
    removeChannel() {},
  };
}
