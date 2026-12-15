// Pure helpers for the team dashboard (js/admin-app.js). They mirror the database rules for display only;
// the database functions (supabase/migrations/20261214_06..09) decide.

// Same mapping as application_provider_kind() (migration 09): known kinds kept, anything else = guide.
const KINDS = ['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other'];
export const serverKind = k => { const v = String(k || '').trim().toLowerCase(); return KINDS.includes(v) ? v : 'guide'; };

// Kinds the visitor app cannot list yet (it shows every listed provider as a bookable guide); the database refuses
// listing them with kind_not_listable (migration 09, D-017).
export const listable = k => !['hotel', 'clinic', 'other'].includes(String(k || '').trim().toLowerCase());

// Same as required_document_kinds() plus 'identity' (national ID or passport) for everyone (D-014).
export const requiredDocs = k => ['identity', ...({ guide: ['guide_licence'], driver: ['driving_licence'], clinic: ['medical_licence'] }[serverKind(k)] || [])];

// Required kinds not yet ACCEPTED among a person's documents (same as missing_documents()).
export function missingDocs(docs, kind) {
  const acc = new Set((docs || []).filter(d => d.status === 'accepted').map(d => d.kind));
  return requiredDocs(kind).filter(k => k === 'identity' ? !(acc.has('national_id') || acc.has('passport')) : !acc.has(k));
}

export const DOC_LABEL = {
  identity: 'ID or passport', national_id: 'National ID', passport: 'Passport', guide_licence: 'Guide licence', tourism_permit: 'Tourism permit',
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

const DOC_NAMES = { identity: 'ID or passport', guide_licence: 'guide licence', driving_licence: 'driving licence', medical_licence: 'medical licence' };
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
