// Yalla load test — STAGING ONLY (Phase 7 step 4).
//
// What it does
//   1. "browse": up to VUS visitors (default 50, the launch-checklist target) at the same time read what the
//      visitor app reads: active providers, a provider's services, its free times, and community tips.
//   2. "book" (only when SLOT_ID is given): signed-in guests try to book the SAME free time at once through
//      create_booking. The server must create at most SLOT_CAPACITY bookings and refuse every other attempt
//      with slot_full / slot_unavailable (never double-book, never fail in another way).
//
// It refuses to run against anything but the staging project (xolejfzrlpvqruxwtojc). The only other target
// allowed is a local mock (ALLOW_LOCAL=1 with a localhost URL), used by CI to check the script itself.
// Nothing secret is needed or committed: the anon/publishable key is a public key; pass it in the environment.
//
// Run (see tests/load/README.md):
//   k6 run -e STAGING_URL=https://xolejfzrlpvqruxwtojc.supabase.co -e STAGING_ANON_KEY=<publishable key> \
//          -e SLOT_ID=<uuid from supabase/tests/load_fixture.sql> -e SLOT_CAPACITY=5 tests/load/k6_staging.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import exec from 'k6/execution';
import { Counter, Trend } from 'k6/metrics';

const STAGING_HOST = 'xolejfzrlpvqruxwtojc.supabase.co';
const PRODUCTION_REF = 'mvpwzobxuijvntcgvdru';

const URL = (__ENV.STAGING_URL || '').replace(/\/+$/, '');
const KEY = __ENV.STAGING_ANON_KEY || '';
const PROVIDER = __ENV.PROVIDER_ID || 't_real';
const SLOT_ID = __ENV.SLOT_ID || '';
const SERVICE_ID = __ENV.SERVICE_ID || '';
const SLOT_CAPACITY = int(__ENV.SLOT_CAPACITY, 1);
const VUS = int(__ENV.VUS, 50);
const RAMP = __ENV.RAMP || '1m';
const HOLD = __ENV.HOLD || '2m';
const GUESTS = int(__ENV.GUESTS, 5);
// create_booking allows 10 bookings per account per hour; stay below it so every refusal means "slot taken".
const BOOK_ATTEMPTS = Math.min(int(__ENV.BOOK_ATTEMPTS, GUESTS * 4), GUESTS * 9);

function int(v, d) { const n = parseInt(v, 10); return Number.isFinite(n) && n > 0 ? n : d; }

// Decide the target before anything is sent (also evaluated in every VU, which is harmless).
export function targetProblem(url, allowLocal) {
  if (!url) return 'STAGING_URL is missing';
  if (url.includes(PRODUCTION_REF)) return 'this is the PRODUCTION project — load tests run on staging only';
  const m = /^(https?):\/\/([^/:]+)(:\d+)?$/.exec(url);
  if (!m) return 'STAGING_URL must be just the project address, e.g. https://' + STAGING_HOST;
  const local = m[2] === 'localhost' || m[2] === '127.0.0.1';
  if (local) return allowLocal ? '' : 'a localhost target needs ALLOW_LOCAL=1 (mock check only)';
  if (m[1] !== 'https' || m[2] !== STAGING_HOST) return 'only the staging project ' + STAGING_HOST + ' is allowed';
  return '';
}
const PROBLEM = targetProblem(URL, __ENV.ALLOW_LOCAL === '1');

const bookingsCreated = new Counter('bookings_created');
const bookingsRefusedTaken = new Counter('bookings_refused_slot_taken');
const bookingsUnexpected = new Counter('bookings_unexpected');
const readFailures = new Counter('read_failures');
const bookTime = new Trend('book_duration', true);

const scenarios = {
  browse: {
    executor: 'ramping-vus', exec: 'browse', startVUs: 0,
    stages: [{ duration: RAMP, target: VUS }, { duration: HOLD, target: VUS }, { duration: '20s', target: 0 }],
    gracefulRampDown: '10s',
  },
};
if (SLOT_ID) {
  scenarios.book = { executor: 'shared-iterations', exec: 'book', vus: Math.min(10, BOOK_ATTEMPTS),
    iterations: BOOK_ATTEMPTS, startTime: '15s', maxDuration: '2m' };
}

export const options = {
  scenarios,
  thresholds: {
    // reads: 50 visitors at once must stay fast and almost never fail
    'http_req_failed{kind:read}': ['rate<0.01'],
    'http_req_duration{kind:read}': ['p(95)<800', 'p(99)<2000'],
    read_failures: ['count<' + Math.max(1, Math.ceil(VUS / 10))], // under 1 failed screen per 10 visitors
    // booking: never more bookings than places, and no refusal other than "that time is taken"
    bookings_created: SLOT_ID ? ['count<=' + SLOT_CAPACITY] : [],
    bookings_unexpected: ['count==0'],
    book_duration: SLOT_ID ? ['p(95)<2000'] : [],
  },
  summaryTrendStats: ['avg', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'],
};

function headers(token, kind) {
  return { headers: { apikey: KEY, Authorization: 'Bearer ' + (token || KEY), 'Content-Type': 'application/json' },
    tags: { kind }, timeout: '20s' };
}

export function setup() {
  if (PROBLEM) exec.test.abort('Refusing to run: ' + PROBLEM);
  if (!KEY) exec.test.abort('Refusing to run: STAGING_ANON_KEY is missing');
  // record zero so every threshold has a value even when nothing goes wrong
  bookingsUnexpected.add(0); readFailures.add(0); bookingsCreated.add(0);
  const tokens = [];
  if (SLOT_ID) {
    // Guest (anonymous) accounts, as the visitor app uses. Staging must allow guest sign-ins.
    for (let i = 0; i < GUESTS; i++) {
      const r = http.post(URL + '/auth/v1/signup', JSON.stringify({ data: { load_test: true } }), headers(null, 'auth'));
      const tok = r.status === 200 ? r.json('access_token') : null;
      if (!tok) exec.test.abort('Guest sign-in failed (' + r.status + '): ' + String(r.body).slice(0, 200) +
        ' — check that guest sign-ins are on and no captcha is required on staging');
      tokens.push(tok);
    }
  }
  return { tokens, run: Date.now().toString(36) };
}

export function browse() {
  const reads = http.batch([
    ['GET', URL + '/rest/v1/providers?select=id,name,kind,price_egp,rating&active=eq.true&order=rating.desc', null, headers(null, 'read')],
    ['GET', URL + '/rest/v1/provider_services?select=id,title_en,title_ar,duration_min,price_egp,sort&provider_id=eq.' +
      encodeURIComponent(PROVIDER) + '&active=eq.true&order=sort', null, headers(null, 'read')],
    ['POST', URL + '/rest/v1/rpc/list_free_slots', JSON.stringify({ p_provider_id: PROVIDER, p_days: 60 }), headers(null, 'read')],
    ['POST', URL + '/rest/v1/rpc/list_tips', JSON.stringify({ p_place: null, p_lang: null, p_limit: 20 }), headers(null, 'read')],
  ]);
  const ok = check(reads, {
    'providers 200': rs => rs[0].status === 200,
    'services 200': rs => rs[1].status === 200,
    'free times 200': rs => rs[2].status === 200,
    'tips 200': rs => rs[3].status === 200,
  });
  if (!ok) readFailures.add(1);
  sleep(1 + Math.random() * 2); // a visitor reads the screen before the next tap
}

const TAKEN = ['slot_full', 'slot_unavailable'];
export function book(data) {
  const i = exec.scenario.iterationInTest;
  const token = data.tokens[i % data.tokens.length];
  const body = { p_client_ref: 'k6-' + data.run + '-' + i, p_provider_id: PROVIDER, p_slot_id: SLOT_ID,
    p_service_id: SERVICE_ID || null, p_visitor_name: 'Load test', p_meeting_point: null };
  const r = http.post(URL + '/rest/v1/rpc/create_booking', JSON.stringify(body), headers(token, 'book'));
  bookTime.add(r.timings.duration);
  const text = String(r.body || '');
  if (r.status === 200) {
    let row = null; try { const j = r.json(); row = Array.isArray(j) ? j[0] : j; } catch (e) { row = null; }
    if (row && row.created === true) bookingsCreated.add(1); else bookingsUnexpected.add(1, { reason: 'no_row' });
  } else if (TAKEN.some(k => text.includes(k))) {
    bookingsRefusedTaken.add(1);
  } else {
    bookingsUnexpected.add(1, { reason: 'http_' + r.status });
    console.warn('unexpected booking answer ' + r.status + ': ' + text.slice(0, 200));
  }
}

export function teardown(data) {
  if (!SLOT_ID || PROBLEM) return;
  // After the rush the test slot must show no free place (if attempts >= places) and never a negative count.
  const r = http.post(URL + '/rest/v1/rpc/list_free_slots', JSON.stringify({ p_provider_id: PROVIDER, p_days: 60 }), headers(null, 'check'));
  const rows = r.status === 200 ? r.json() : [];
  const mine = (rows || []).find(x => x.slot_id === SLOT_ID);
  const expectFree = BOOK_ATTEMPTS < SLOT_CAPACITY;
  const good = r.status === 200 && (expectFree ? !!mine : !mine) && (!mine || mine.places_left >= 0);
  check(good, { 'test slot is full after the rush (or had more places than attempts)': g => g });
  if (!good) bookingsUnexpected.add(1, { reason: 'slot_after_rush' });
}
