// Pure helpers for the team dashboard (js/admin-app.js). They mirror the database rules for display only;
// the database functions (supabase/migrations/20261214_06..09) decide.

// Same mapping as application_provider_kind() (migration 09): known kinds kept, anything else = guide.
const KINDS = ['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other'];
export const serverKind = k => { const v = String(k || '').trim().toLowerCase(); return KINDS.includes(v) ? v : 'guide'; };

// Kinds the visitor app cannot list yet (it shows every listed provider as a bookable guide); the database refuses
// listing them with kind_not_listable (migration 09, D-017).
export const listable = k => !['hotel', 'clinic', 'other'].includes(String(k || '').trim().toLowerCase());

// Same as required_document_kinds() plus 'identity' (national ID or passport) for everyone (D-014).
export const requiredDocs = k => ['identity', ...({ guide: ['guide_licence', 'syndicate_card', 'profile_photo'], driver: ['driving_licence'], clinic: ['medical_licence'] }[serverKind(k)] || [])];

// Required kinds not yet ACCEPTED among a person's documents (same as missing_documents()).
export function missingDocs(docs, kind) {
  const acc = new Set((docs || []).filter(d => d.status === 'accepted').map(d => d.kind));
  return requiredDocs(kind).filter(k => k === 'identity' ? !(acc.has('national_id') || acc.has('passport')) : !acc.has(k));
}

export const DOC_LABEL = {
  identity: 'ID or passport', national_id: 'National ID', passport: 'Passport', guide_licence: 'Guide licence (front and back)', syndicate_card: 'Syndicate card', profile_photo: 'Profile photo', tourism_permit: 'Tourism permit',
  driving_licence: 'Driving licence', vehicle_licence: 'Vehicle licence', medical_licence: 'Medical licence', insurance: 'Insurance', other: 'Other document',
};

// Suggested provider id: ascii slug of the name + 4 characters of the application id (the team can change it).
export function providerIdFor(a) {
  const base = String(a.name || '').toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30);
  return (base.length >= 2 ? base : 'provider') + '-' + String(a.id || '').replace(/[^a-z0-9]/gi, '').slice(0, 4).toLowerCase();
}

export function fileSize(n) {
  n = Number(n) || 0;
  return n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : n >= 1024 ? Math.round(n / 1024) + ' KB' : n + ' B';
}

// Checks before calling approve_provider_application() (same limits as the function). Returns a code or null.
export function checkApprove(v) {
  if (!/^[a-z0-9][a-z0-9_-]{1,39}$/.test(v.id || '')) return 'bad_id';
  if (!/^\d+$/.test(String(v.egp || '')) || +v.egp < 1 || +v.egp > 1000000) return 'bad_price';
  if ((v.en || '').length < 2 || v.en.length > 120 || (v.ar || '').length > 120) return 'bad_service';
  return null;
}

// Commission percent typed by the team: '' clears the rate; otherwise 0–50 with at most 2 decimals.
export function checkPct(raw) {
  const s = String(raw ?? '').trim();
  if (s === '') return null;
  if (!/^\d{1,2}(\.\d{1,2})?$/.test(s) || +s > 50) return 'bad_pct';
  return null;
}

const DOC_NAMES = { identity: 'ID or passport', guide_licence: 'guide licence', syndicate_card: 'syndicate card', profile_photo: 'profile photo', driving_licence: 'driving licence', medical_licence: 'medical licence' };
const CODES = {
  not_team: 'Your account is not on the team list.', not_found: 'Not found — it may have been changed. Refresh.', closed: 'This application is already decided.',
  no_account: 'The applicant has no sign-in account. Ask them to apply from provider.html.', account_unconfirmed: 'The applicant has not confirmed their email yet.',
  email_in_use: 'That email is already linked to another provider.', bad_id: 'Provider id: 2–40 characters, a–z, 0–9, - or _, starting with a letter or digit.',
  id_taken: 'That provider id is already used. Choose another.', bad_price: 'Price: a whole number of EGP from 1 to 1,000,000.',
  bad_service: 'Service name: 2–120 characters (Arabic up to 120).', note_required: 'Write a reason (at least 3 characters). The person will read it.',
  not_pending: 'This document was already reviewed or withdrawn. Refresh.', bad_decision: 'Unknown decision.', demo_provider: 'Sample providers cannot be verified or given a commission.',
  bad_pct: 'Commission: 0 to 50, at most 2 decimals. Empty = no rate.', application_closed: 'This application is already decided.',
  use_approval_flow: 'Use Approve… or Not approve… for this.', use_verification_flow: 'Use the Verified tick (it checks the documents).',
  kind_not_listable: 'Hotels, clinics and other kinds cannot be listed in the app yet: the app shows listed providers as bookable guides.',
};
export function codeText(code) {
  const c = String(code || '');
  if (c.startsWith('documents_incomplete:')) return 'Documents still needed (accepted): ' + c.slice(21).split(',').map(k => DOC_NAMES[k] || k).join(', ') + '.';
  if (c.startsWith('error:')) { const m = c.slice(6); const k = Object.keys(CODES).find(x => m.includes(x)); return k ? CODES[k] : 'Not saved: ' + m; }
  return CODES[c] || 'Not saved: ' + c;
}

// ---------- visitor tips (Phase 6 step 5b; review_tip() in migration 12 decides) ----------
export const LANG_NAME = { en: 'English', ar: 'Arabic', fr: 'French', de: 'German', ru: 'Russian', zh: 'Chinese' };

// Pending oldest first (fair queue); approved and closed newest first.
export function tipQueues(tips) {
  const by = (a, b) => String(a.created_at).localeCompare(String(b.created_at));
  const all = (tips || []).slice();
  return {
    pending: all.filter(t => t.status === 'pending').sort(by),
    approved: all.filter(t => t.status === 'approved').sort((a, b) => by(b, a)),
    closed: all.filter(t => t.status === 'rejected' || t.status === 'hidden').sort((a, b) => by(b, a)),
  };
}

const TIP_CODES = {
  not_pending: 'This tip was already reviewed or deleted by its author. Refresh.', not_approved: 'Only a tip shown to visitors can be hidden. Refresh.',
  not_found: 'This tip no longer exists (the author may have deleted it). Refresh.',
};
export const tipCode = code => TIP_CODES[String(code || '')] || codeText(code);

// ---------- loyalty points (Phase 6 step 6b; admin_find_loyalty / admin_loyalty_history / admin_adjust_loyalty decide) ----------
// Look-up text: exact account email or id, as admin_find_loyalty() (migration 13) accepts it.
export function checkLookup(q) {
  const s = String(q ?? '').trim();
  if (!s) return 'empty_query';
  if (s.length > 320) return 'bad_query';
  return null;
}
// Correction typed by the team, same order of checks as admin_adjust_loyalty() (migration 10). Returns a code or null.
export function checkAdjust(raw, note, balance) {
  const s = String(raw ?? '').trim();
  if (!/^[-+]?\d{1,6}$/.test(s) || +s === 0 || Math.abs(+s) > 100000) return 'bad_points';
  if (String(note ?? '').trim().length < 3) return 'note_required';
  if ((Number(balance) || 0) + Number(s) < 0) return 'below_zero';
  return null;
}
export const signedPoints = n => (Number(n) > 0 ? '+' : '') + Number(n || 0).toLocaleString('en-GB');
// Why a ledger row exists, in words (plain text; the page escapes it).
export function ledgerWhy(r) {
  if (r.reason === 'booking_completed') return 'Completed booking' + (r.booking_id ? ' ' + String(r.booking_id).slice(0, 8) : '');
  if (r.reason === 'team_adjust') return 'Team correction: ' + (r.note || '');
  return String(r.reason || '');
}
const POINT_CODES = {
  bad_points: 'Points: a whole number from -100,000 to 100,000, not 0. Use a minus sign to remove points.',
  below_zero: 'That would take the balance below 0. You can remove at most the current balance.',
  not_found: 'This account no longer exists. Look it up again.',
  empty_query: 'Type the visitor’s account email or account id.', bad_query: 'That is too long for an email or account id.',
  note_required: 'Write a reason (at least 3 characters). The visitor reads it in their points history.',
};
export const pointsCode = code => POINT_CODES[String(code || '')] || codeText(code);

// ---------- Phase 7 step 3: app health from client_errors ----------
// The visitor app sends at most 5 errors per visit (web/src/legacy/app.js), the database keeps at most 60 a minute for
// everyone (migration 02) and deletes rows older than 30 days. Rows carry no account or name: message, file:line,
// app version, screen and browser string only.
const HOUR = 3600000, DAY = 86400000;
// Calendar day in Cairo (YYYY-MM-DD), the team's working time zone.
export const cairoDay = t => new Date(t).toLocaleDateString('en-CA', { timeZone: 'Africa/Cairo' });

// Same problem, different details: numbers, quoted text, links and long ids are replaced so repeats group together.
export function errorKey(msg) {
  return String(msg || '').slice(0, 500)
    .replace(/https?:\/\/\S+/g, '<link>')
    .replace(/(["'`])(?:(?!\1).){0,200}\1/g, '"…"')
    .replace(/\b[0-9a-f]{8}-[0-9a-f-]{27,}\b/gi, '<id>')
    .replace(/\b\d+(\.\d+)?\b/g, 'N')
    .replace(/\s+/g, ' ').trim() || '(no message)';
}
// File without line number and without the build hash (index-6EGtmIsJ.js:1 -> index.js), so a new build is the same place.
export function errorFile(src) {
  const s = String(src || '').trim(); if (!s) return '—';
  if (s === 'promise') return 'promise';
  return s.replace(/:\d+(:\d+)?$/, '').replace(/-[A-Za-z0-9_-]{8}(\.js)$/, '$1') || '—';
}
export function browserOf(ua) {
  const u = String(ua || '');
  const os = /iPhone|iPad|iPod/.test(u) ? 'iOS' : /Android/.test(u) ? 'Android' : /Windows/.test(u) ? 'Windows' : /Mac OS X|Macintosh/.test(u) ? 'macOS' : /Linux|CrOS/.test(u) ? 'Linux' : '';
  const br = /SamsungBrowser\//.test(u) ? 'Samsung Internet' : /Edg[A-Z]*\//.test(u) ? 'Edge' : /OPR\//.test(u) ? 'Opera'
    : /; wv\)/.test(u) ? 'Android app' : /CriOS\//.test(u) ? 'Chrome' : /FxiOS\/|Firefox\//.test(u) ? 'Firefox'
    : /Chrome\//.test(u) ? 'Chrome' : /Version\/[\d.]+.*Safari\//.test(u) ? 'Safari' : '';
  return br || os ? [br || 'Other browser', os].filter(Boolean).join(' · ') : 'Unknown';
}

// Everything the App health tab shows, from the rows read (newest first or any order). `limit` = how many rows were
// asked for: when that many came back, older rows of the period were not read and the page says so.
export function errorStats(rows, now, limit) {
  rows = (rows || []).filter(r => r && r.created_at && !isNaN(new Date(r.created_at)));
  const age = r => now - new Date(r.created_at).getTime();
  const within = ms => rows.filter(r => age(r) >= 0 && age(r) < ms).length;
  const counts = { hour: within(HOUR), day: within(DAY), week: within(7 * DAY), fortnight: within(14 * DAY) };
  const days = [...Array(14)].map((_, i) => ({ k: cairoDay(now - (13 - i) * DAY), n: 0 }));
  const byDay = Object.fromEntries(days.map(d => [d.k, d]));
  const groups = new Map(), versions = new Map(), screens = new Map(), browsers = new Map();
  const bump = (m, k, r) => { const x = m.get(k) || { k, n: 0, day: 0, last: '' }; x.n++; if (age(r) < DAY) x.day++; if (r.created_at > x.last) x.last = r.created_at; m.set(k, x); };
  for (const r of rows) {
    const d = byDay[cairoDay(new Date(r.created_at))]; if (d && age(r) >= 0 && age(r) < 14 * DAY) d.n++;
    const key = errorKey(r.msg) + '\u0000' + errorFile(r.src);
    const g = groups.get(key) || { msg: String(r.msg || '(no message)'), file: errorFile(r.src), n: 0, day: 0, first: r.created_at, last: r.created_at, versions: new Set(), screens: new Set() };
    g.n++; if (age(r) < DAY) g.day++;
    if (r.created_at < g.first) g.first = r.created_at;
    if (r.created_at > g.last) { g.last = r.created_at; g.msg = String(r.msg || '(no message)'); }
    if (r.version) g.versions.add(r.version); if (r.view) g.screens.add(r.view);
    groups.set(key, g);
    bump(versions, r.version || '(unknown)', r); bump(screens, r.view || '(unknown)', r); bump(browsers, browserOf(r.ua), r);
  }
  // Newest app version = the one whose first error is latest (versions are free text, so not sorted by name).
  const vFirst = new Map(); for (const r of rows) if (r.version && (!vFirst.has(r.version) || r.created_at < vFirst.get(r.version))) vFirst.set(r.version, r.created_at);
  const newest = [...vFirst.entries()].sort((a, b) => (a[1] < b[1] ? 1 : -1))[0];
  const latest = newest ? newest[0] : null;
  const top = [...groups.values()].map(g => ({ ...g, versions: [...g.versions].sort(), screens: [...g.screens].sort(), onlyLatest: !!latest && vFirst.size > 1 && g.versions.size === 1 && g.versions.has(latest) }))
    .sort((a, b) => b.day - a.day || b.n - a.n || (a.last < b.last ? 1 : -1));
  const list = m => [...m.values()].sort((a, b) => b.n - a.n || (a.k < b.k ? -1 : 1));
  // "More than usual": at least 5 in the last hour and more than 3 times the hourly average of the 7 days before it.
  const before = rows.filter(r => age(r) >= HOUR && age(r) < 7 * DAY + HOUR).length / (7 * 24);
  const state = counts.hour >= 5 && counts.hour > 3 * before ? 'spike' : counts.day === 0 ? 'quiet' : 'normal';
  return { counts, days, top, versions: list(versions), screens: list(screens), browsers: list(browsers), latest, state, hourlyAvg: before, truncated: !!limit && rows.length >= limit, read: rows.length };
}

// One CSV cell for the dashboard export: quoted, quotes doubled, line breaks flattened, and text that a spreadsheet
// would run as a formula (starts with = + - @, tab or carriage return; OWASP "CSV injection") gets a leading '
// so names, notes and error text typed by visitors or applicants stay plain text when the team opens the file.
export function csvCell(v) {
  let s = String(v ?? '').replace(/\r?\n/g, ' ');
  if (/^[=+\-@\t\r]/.test(s) && !/^[+-]?\d[\d.,]*%?$/.test(s)) s = "'" + s;   // plain numbers such as -50 stay numbers
  return '"' + s.replace(/"/g, '""') + '"';
}

// ---------- Jan 2027: guide checks, SOS responders, community (migrations 20270102_01..03) ----------
// The people who review guide applications and do the video calls (names only; no numbers here).
export const GUIDE_REVIEWERS = ['Tamer Rabee Mohamed Mousa', 'Ahmed Abd El Daem Moussa', 'Mohamed Ismail Awad Mohamed', 'Asmaa Hamdy Abdo El Sayed', 'Fatma El Zahraa Hamdy Mohamed', 'Mohamed Mahmoud Abd El Moti Ahmed'];
const TEAM9_CODES = {
  guide_check_missing: 'Record the guide checks first (licence number, video call, face matches the ID).', bad_licence_no: 'Enter the licence number (3–40 characters).',
  bad_reviewer: 'Choose who did the video call.', face_not_matched: 'Approve only if the face on the video call matches the ID.', not_a_guide: 'Checks are only for guide applications.',
  bad_phone: 'Phone must be in international form, for example +966 50 123 4567.', bad_shift: 'Shift hours must be 0–24 and end after they start.', bad_name: 'Name must be 2–40 characters.',
  bad_badge: 'Unknown badge.', bad_label: 'Badge label must be 2–60 characters.', no_account: 'No confirmed account with this email. The person must sign up and confirm their email first.',
  note_required: 'Write a reason of at least 3 characters.', bad_decision: 'Unknown decision.', not_found: 'Not found (already reviewed or deleted). Refresh.', not_allowed: 'Your sign-in cannot do this. Sign in with the two-factor code.',
};
export const team9Code = code => TEAM9_CODES[String(code || '')] || codeText(code);
export const hourRange = (a, b) => String(a).padStart(2, '0') + ':00–' + String(b).padStart(2, '0') + ':00';
