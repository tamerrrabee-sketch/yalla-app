// Provider app helpers (js/provider-lib.js): 6-language texts, Egypt time, slot places, error codes.
import { describe, expect, test } from 'vitest';
// @ts-ignore plain JS module shared with provider.html
import * as PL from '../../js/provider-lib.js';
const P: any = PL;

const ph = (s: string) => (String(s).match(/\{\w+\}/g) || []).sort().join(',');

describe('provider texts', () => {
  const keys = Object.keys(P.TX);
  test('6 languages, same order as the app', () => {
    expect(P.LANGS).toEqual(['en', 'ar', 'fr', 'de', 'ru', 'zh']);
  });
  test('every key has 6 non-empty texts with the same placeholders as English', () => {
    const bad = keys.filter(k => P.TX[k].length !== 6 || P.TX[k].some((s: string) => !s || !s.trim() || ph(s) !== ph(P.TX[k][0])));
    expect(bad).toEqual([]);
  });
  test('non-English texts are translated (not copied from English), except short shared words', () => {
    const same = ['email', 'min', 'priceEgp', 'date', 'open', 'svcAdd', 's_docs'];
    for (let i = 1; i < 6; i++) {
      const copied = keys.filter(k => P.TX[k][i] === P.TX[k][0] && !same.includes(k) && P.TX[k][0].length > 8);
      expect(copied, P.LANGS[i]).toEqual([]);
    }
  });
  test('Arabic and Chinese texts use their own scripts', () => {
    for (const k of ['ttl', 's_svc', 's_slot', 'slotNone', 's_docs', 'appT', 'docsPrivate', 'rq_identity']) {
      expect(P.TX[k][1]).toMatch(/[؀-ۿ]/);
      expect(P.TX[k][5]).toMatch(/[一-鿿]/);
    }
  });
  test('makeT picks the language, fills placeholders and falls back to English', () => {
    expect(P.makeT('de')('save')).toBe('Speichern');
    expect(P.makeT('zh')('addedN', { n: 3 })).toBe('已添加：3');
    expect(P.makeT('xx')('save')).toBe('Save');
    expect(P.makeT('fr')('no_such_key')).toBe('no_such_key');
  });
  test('honest promises: no 24/7, refunds, online payment or invented availability in provider texts', () => {
    const all = keys.map(k => P.TX[k][0]).join(' ');
    expect(all).not.toMatch(/24\/7|refund|pay online|guaranteed/i);
    expect(P.TX.slotNone[0]).toMatch(/cannot book you until you add/);
  });
});

describe('Egypt time (Africa/Cairo)', () => {
  test('winter: Cairo is UTC+2', () => {
    expect(P.cairoISO('2027-01-10', '09:00')).toBe('2027-01-10T07:00:00.000Z');
  });
  test('summer time: Cairo is UTC+3', () => {
    expect(P.cairoISO('2027-07-10', '09:00')).toBe('2027-07-10T06:00:00.000Z');
  });
  test('round trip ISO -> Cairo date and time', () => {
    for (const [d, h] of [['2027-01-10', '09:00'], ['2027-07-10', '23:30'], ['2027-12-31', '00:05']]) {
      expect(P.cairoParts(P.cairoISO(d, h))).toEqual({ date: d, time: h });
    }
  });
  test('rejects malformed input', () => {
    expect(P.cairoISO('2027-1-1', '09:00')).toBeNull();
    expect(P.cairoISO('2027-01-01', '9am')).toBeNull();
  });
  test('addDays crosses months and years', () => {
    expect(P.addDays('2027-01-31', 1)).toBe('2027-02-01');
    expect(P.addDays('2026-12-31', 1)).toBe('2027-01-01');
  });
  test('slotRange: an end at or before the start is the next day (night tours)', () => {
    expect(P.slotRange('2027-01-10', '09:00', '13:00')).toEqual({ starts_at: '2027-01-10T07:00:00.000Z', ends_at: '2027-01-10T11:00:00.000Z' });
    expect(P.slotRange('2027-01-10', '22:00', '02:00')).toEqual({ starts_at: '2027-01-10T20:00:00.000Z', ends_at: '2027-01-11T00:00:00.000Z' });
    expect(P.slotRange('', '09:00', '10:00')).toBeNull();
  });
});

describe('slot places and server codes', () => {
  test('places taken are counted like the server: all but cancelled or declined', () => {
    const m = P.takenBySlot([{ slot_id: 'a', status: 'confirmed' }, { slot_id: 'a', status: 'completed' }, { slot_id: 'a', status: 'cancelled' },
      { slot_id: 'b', status: 'declined' }, { slot_id: null, status: 'accepted' }, { slot_id: 'b', status: 'reported' }]);
    expect(m).toEqual({ a: 2, b: 1 });
  });
  test('every server result code has a text in all 6 languages', () => {
    const codes = ['bad_title', 'bad_duration', 'bad_price', 'bad_time', 'bad_capacity', 'overlap', 'has_bookings', 'not_found', 'not_provider', 'something_else', ''];
    for (const area of ['svc', 'slot']) for (const c of codes) expect(P.TX[P.errKey(c, area)], c).toBeTruthy();
    expect(P.errKey('too_many', 'svc')).toBe('e_too_many_svc');
    expect(P.errKey('too_many', 'slot')).toBe('e_too_many_slot');
  });
});

describe('documents and applications', () => {
  test('every document kind and application kind has a text; kinds match the database lists', () => {
    expect(P.DOC_KINDS).toEqual(['national_id', 'passport', 'guide_licence', 'syndicate_card', 'profile_photo', 'tourism_permit', 'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other']);
    expect(P.APP_KINDS).toEqual(['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other']);
    for (const k of P.DOC_KINDS) expect(P.TX['dk_' + k], k).toBeTruthy();
    for (const k of P.APP_KINDS) expect(P.TX['k_' + k], k).toBeTruthy();
    for (const s of ['new', 'called', 'vetting', 'approved', 'rejected']) expect(P.TX['ast_' + s], s).toBeTruthy();
    for (const s of ['pending', 'accepted', 'rejected', 'withdrawn']) expect(P.TX['ds_' + s], s).toBeTruthy();
  });
  test('checkDoc: same types and 10 MB limit as the private bucket', () => {
    expect(P.checkDoc(null)).toBe('e_doc_none');
    expect(P.checkDoc({ type: 'application/pdf', size: 1000 })).toBeNull();
    for (const type of ['image/jpeg', 'image/png', 'image/webp']) expect(P.checkDoc({ type, size: 10485760 })).toBeNull();
    expect(P.checkDoc({ type: 'image/gif', size: 1000 })).toBe('e_doc_type');
    expect(P.checkDoc({ type: 'image/svg+xml', size: 1000 })).toBe('e_doc_type');
    expect(P.checkDoc({ type: 'application/pdf', size: 10485761 })).toBe('e_doc_big');
    expect(P.checkDoc({ type: 'application/pdf', size: 0 })).toBe('e_doc_type');
  });
  test('docPath: one folder level named after the user, only characters the server accepts', () => {
    const uid = '8b0c5a1e-1111-4222-8333-944445555666';
    const p = P.docPath(uid, 'national_id', 'application/pdf', 'ab12cd');
    expect(p).toBe(uid + '/national_id-ab12cd.pdf');
    expect(p).toMatch(new RegExp('^' + uid + '/[A-Za-z0-9._-]{1,120}$'));
    expect(P.docPath(uid, '../x', 'image/png', '../../evil')).toBe(uid + '/x-evil.png');
    expect(P.docPath(uid, 'passport', 'image/webp', '')).toBe(uid + '/passport-x.webp');
  });
  test('checkApplication matches the table limits', () => {
    expect(P.checkApplication({ name: 'Mona', phone: '+20 100 123 4567' })).toBeNull();
    expect(P.checkApplication({ name: 'M', phone: '+20 100 123 4567' })).toBe('e_app_missing');
    expect(P.checkApplication({ name: 'Mona', phone: '12-34' })).toBe('e_app_missing');
    expect(P.checkApplication({ name: 'Mona', phone: '1'.repeat(31) })).toBe('e_app_missing');
    expect(P.checkApplication({ name: 'x'.repeat(121), phone: '+20 100 123 4567' })).toBe('e_app_missing');
  });
  test('register_provider_document result codes have texts', () => {
    for (const c of ['bad_type', 'too_big', 'duplicate', 'too_many', 'not_applicant', 'sign_in_required', 'bad_path', 'no_file', 'bad_kind', 'upload_failed', '']) {
      expect(P.TX[P.docErrKey(c)], c).toBeTruthy();
    }
    expect(P.docErrKey('not_applicant')).toBe('e_doc_closed');
    expect(P.docErrKey('duplicate')).toBe('e_doc_dup');
  });
  test('honest: document texts say files are private and never promise approval', () => {
    expect(P.TX.docsPrivate[0]).toMatch(/private/);
    const all = Object.keys(P.TX).filter(k => /^(app|doc|rq|req|ast_|ds_)/.test(k)).map(k => P.TX[k][0]).join(' ');
    expect(all).not.toMatch(/guarantee|within \d+ (hours|days)|24\/7/i);
  });
});
