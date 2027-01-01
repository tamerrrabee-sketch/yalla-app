// Team dashboard helpers (js/admin-lib.js): document rules mirror the database (D-014), form checks mirror the
// limits of approve_provider_application() / admin_set_commission(), result codes become readable text.
import { describe, expect, test } from 'vitest';
// @ts-ignore plain JS module shared with admin.html
import * as AL from '../../js/admin-lib.js';
const A: any = AL;
const doc = (kind: string, status = 'accepted') => ({ kind, status });

describe('documents needed (same as required_document_kinds / missing_documents)', () => {
  test('kind mapping like the database', () => {
    expect(['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other', '', null].map(A.serverKind))
      .toEqual(['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other', 'guide', 'guide']);
    expect([' Clinic ', 'tour leader'].map(A.serverKind)).toEqual(['clinic', 'guide']);
  });
  test('hotel, clinic and other cannot be listed in the app yet (kind_not_listable)', () => {
    expect(['guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other'].map(A.listable))
      .toEqual([true, true, true, true, false, false, false]);
    expect(A.codeText('error:kind_not_listable')).toMatch(/cannot be listed/);
  });
  test('required per kind', () => {
    expect(A.requiredDocs('guide')).toEqual(['identity', 'guide_licence', 'syndicate_card', 'profile_photo']);
    expect(A.requiredDocs('driver')).toEqual(['identity', 'driving_licence']);
    expect(A.requiredDocs('camel')).toEqual(['identity']);
    expect(A.requiredDocs('clinic')).toEqual(['identity', 'medical_licence']);
    expect(A.requiredDocs('hotel')).toEqual(['identity']);
  });
  test('only ACCEPTED documents count; passport or national ID is identity', () => {
    expect(A.missingDocs([], 'guide')).toEqual(['identity', 'guide_licence', 'syndicate_card', 'profile_photo']);
    expect(A.missingDocs([doc('passport'), doc('guide_licence', 'pending'), doc('syndicate_card'), doc('profile_photo')], 'guide')).toEqual(['guide_licence']);
    expect(A.missingDocs([doc('national_id'), doc('guide_licence'), doc('syndicate_card'), doc('profile_photo')], 'guide')).toEqual([]);
    expect(A.missingDocs([doc('passport', 'rejected'), doc('driving_licence')], 'driver')).toEqual(['identity']);
    expect(A.missingDocs([doc('passport', 'withdrawn')], 'felucca')).toEqual(['identity']);
    expect(A.missingDocs([doc('national_id')], 'felucca')).toEqual([]);
  });
  test('every database document kind has a label', () => {
    for (const k of ['national_id', 'passport', 'guide_licence', 'syndicate_card', 'profile_photo', 'tourism_permit', 'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other', 'identity'])
      expect(A.DOC_LABEL[k]).toBeTruthy();
  });
});

describe('approve form', () => {
  test('suggested provider id matches the database pattern', () => {
    const re = /^[a-z0-9][a-z0-9_-]{1,39}$/;
    for (const a of [{ name: 'Sara Hassan', id: 'a1aa0000-x' }, { name: 'Zoë Müller', id: 'ffff' }, { name: 'سارة', id: 'ab12' }, { name: '', id: '' }, { name: 'x'.repeat(80), id: '1234' }])
      expect(A.providerIdFor(a)).toMatch(re);
    expect(A.providerIdFor({ name: 'Zoë Müller', id: 'AB12cd' })).toBe('zoe-muller-ab12');
  });
  test('checks before sending', () => {
    const ok = { id: 'sara-luxor', egp: '1400', en: 'Guide · Luxor', ar: '' };
    expect(A.checkApprove(ok)).toBeNull();
    expect(A.checkApprove({ ...ok, id: 'Sara!' })).toBe('bad_id');
    expect(A.checkApprove({ ...ok, id: '-x' })).toBe('bad_id');
    expect(A.checkApprove({ ...ok, egp: '' })).toBe('bad_price');
    expect(A.checkApprove({ ...ok, egp: '0' })).toBe('bad_price');
    expect(A.checkApprove({ ...ok, egp: '12.5' })).toBe('bad_price');
    expect(A.checkApprove({ ...ok, egp: '1000001' })).toBe('bad_price');
    expect(A.checkApprove({ ...ok, en: 'G' })).toBe('bad_service');
    expect(A.checkApprove({ ...ok, ar: 'س'.repeat(121) })).toBe('bad_service');
  });
});

describe('commission percent', () => {
  test('0–50, at most 2 decimals, empty clears', () => {
    for (const v of ['', '0', '10', '12.5', '12.25', '50']) expect(A.checkPct(v)).toBeNull();
    for (const v of ['50.01', '60', '-1', '12.345', 'abc', '1e1']) expect(A.checkPct(v)).toBe('bad_pct');
  });
});

describe('result codes as text', () => {
  test('known codes, missing documents, raw errors', () => {
    expect(A.codeText('id_taken')).toMatch(/already used/);
    expect(A.codeText('documents_incomplete:identity,driving_licence')).toBe('Documents still needed (accepted): ID or passport, driving licence.');
    expect(A.codeText('error:P0001 use_verification_flow')).toMatch(/Verified tick/);
    expect(A.codeText('weird')).toBe('Not saved: weird');
  });
  test('no promise of payment or refunds in the dashboard texts', () => {
    const all = Object.values(A.DOC_LABEL).join(' ') + ['not_team', 'bad_pct', 'demo_provider'].map(A.codeText).join(' ');
    expect(all).not.toMatch(/refund|24\/7|paid out/i);
  });
});

describe('visitor tips moderation (Phase 6 step 5b)', () => {
  const T = [
    { id: 3, status: 'pending', created_at: '2026-12-14T10:00:00Z' }, { id: 1, status: 'pending', created_at: '2026-12-12T10:00:00Z' },
    { id: 2, status: 'approved', created_at: '2026-12-11T10:00:00Z' }, { id: 5, status: 'approved', created_at: '2026-12-13T10:00:00Z' },
    { id: 4, status: 'rejected', created_at: '2026-12-10T10:00:00Z' }, { id: 6, status: 'hidden', created_at: '2026-12-13T11:00:00Z' },
  ];
  test('pending oldest first, approved and closed newest first, nothing lost', () => {
    const q = A.tipQueues(T);
    expect(q.pending.map((t: any) => t.id)).toEqual([1, 3]);
    expect(q.approved.map((t: any) => t.id)).toEqual([5, 2]);
    expect(q.closed.map((t: any) => t.id)).toEqual([6, 4]);
    expect(A.tipQueues(null)).toEqual({ pending: [], approved: [], closed: [] });
  });
  test('review_tip codes as text; others fall back to the shared texts', () => {
    expect(A.tipCode('not_pending')).toMatch(/already reviewed or deleted/);
    expect(A.tipCode('not_approved')).toMatch(/Only a tip shown/);
    expect(A.tipCode('note_required')).toMatch(/at least 3 characters/);
    expect(A.tipCode('not_team')).toMatch(/team list/);
    expect(A.tipCode('weird')).toBe('Not saved: weird');
  });
  test('six app languages named', () => {
    expect(Object.keys(A.LANG_NAME).sort()).toEqual(['ar', 'de', 'en', 'fr', 'ru', 'zh']);
  });
});

describe('loyalty points corrections (Phase 6 step 6b; same checks as admin_adjust_loyalty)', () => {
  test('look-up text', () => {
    expect(A.checkLookup('')).toBe('empty_query');
    expect(A.checkLookup('   ')).toBe('empty_query');
    expect(A.checkLookup(null)).toBe('empty_query');
    expect(A.checkLookup('a'.repeat(321))).toBe('bad_query');
    expect(A.checkLookup(' anna@example.com ')).toBeNull();
  });
  test('points, reason and balance in the database order', () => {
    expect(A.checkAdjust('', 'ok reason', 10)).toBe('bad_points');
    expect(A.checkAdjust('0', 'ok reason', 10)).toBe('bad_points');
    expect(A.checkAdjust('1.5', 'ok reason', 10)).toBe('bad_points');
    expect(A.checkAdjust('100001', 'ok reason', 10)).toBe('bad_points');
    expect(A.checkAdjust('12', ' ab ', 10)).toBe('note_required');
    expect(A.checkAdjust('-11', 'too much', 10)).toBe('below_zero');
    expect(A.checkAdjust('-10', 'all of it', 10)).toBeNull();
    expect(A.checkAdjust(' +100000 ', 'max gift', 0)).toBeNull();
    expect(A.checkAdjust('-100000', 'max removal', 100000)).toBeNull();
  });
  test('signed points and why', () => {
    expect([A.signedPoints(1200), A.signedPoints(-20), A.signedPoints(0)]).toEqual(['+1,200', '-20', '0']);
    expect(A.ledgerWhy({ reason: 'booking_completed', booking_id: 'b7c3d2e1-0000' })).toBe('Completed booking b7c3d2e1');
    expect(A.ledgerWhy({ reason: 'team_adjust', note: 'late guide' })).toBe('Team correction: late guide');
  });
  test('codes as text', () => {
    expect(A.pointsCode('below_zero')).toMatch(/below 0/);
    expect(A.pointsCode('bad_points')).toMatch(/whole number/);
    expect(A.pointsCode('not_team')).toMatch(/team list/);
    expect(A.pointsCode('error:boom')).toBe('Not saved: boom');
  });
});

describe('app health from client_errors (Phase 7 step 3)', () => {
  const NOW = Date.parse('2026-12-14T08:00:00Z');
  const at = (minsAgo: number) => new Date(NOW - minsAgo * 60000).toISOString();
  const e = (minsAgo: number, msg: string, extra: any = {}) => ({ msg, src: 'index-AbCd1234.js:1:20', version: 'v54', view: 'home', ua: '', created_at: at(minsAgo), ...extra });
  test('same problem grouped: numbers, quoted text, links, ids and the build hash ignored', () => {
    expect(A.errorKey("Cannot read properties of undefined (reading 'a1')")).toBe(A.errorKey('Cannot read properties of undefined (reading "zz")'));
    expect(A.errorKey('timeout after 3000 ms at https://x.supabase.co/rest/v1/a?id=1')).toBe('timeout after N ms at <link>');
    expect(A.errorKey('row 7c9e6679-7425-40de-944b-e07fc1f90ae7 missing')).toBe('row <id> missing');
    expect(A.errorKey('')).toBe('(no message)');
    expect(['index-6EGtmIsJ.js:1:233', 'guide-B_x9Kq2a.js:12', 'promise', '', 'app.js:3'].map(A.errorFile)).toEqual(['index.js', 'guide.js', 'promise', '—', 'app.js']);
  });
  test('browser in words, no raw user agent needed', () => {
    expect(A.browserOf('Mozilla/5.0 (Linux; Android 13; SM-S911B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/23.0 Chrome/115.0 Mobile Safari/537.36')).toBe('Samsung Internet · Android');
    expect(A.browserOf('Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1')).toBe('Safari · iOS');
    expect(A.browserOf('Mozilla/5.0 (Linux; Android 14; Pixel 8; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0 Mobile Safari/537.36')).toBe('Android app · Android');
    expect(A.browserOf('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36 Edg/120.0')).toBe('Edge · Windows');
    expect(A.browserOf('Mozilla/5.0 (Macintosh; Intel Mac OS X 14.4; rv:125.0) Gecko/20100101 Firefox/125.0')).toBe('Firefox · macOS');
    expect(A.browserOf('')).toBe('Unknown');
  });
  test('counts per hour, day, week, 14 days and per Cairo day; future and broken rows ignored', () => {
    const rows = [e(5, 'a'), e(70, 'a'), e(60 * 30, 'b'), e(60 * 24 * 6, 'c'), e(60 * 24 * 10, 'c'), e(-5, 'future'), { msg: 'x', created_at: 'nonsense' }];
    const s = A.errorStats(rows, NOW, 2000);
    expect(s.counts).toEqual({ hour: 1, day: 2, week: 4, fortnight: 5 });
    expect(s.days).toHaveLength(14);
    expect(s.days[13]).toEqual({ k: '2026-12-14', n: 2 });   // 10:00 Cairo; 08:55 and 09:50 Cairo
    expect(s.days.reduce((t: number, d: any) => t + d.n, 0)).toBe(5);
    expect(s.truncated).toBe(false);
    expect(s.state).toBe('normal');
  });
  test('Cairo day boundary: 23:30 UTC is the next day in Cairo', () => {
    expect(A.cairoDay(Date.parse('2026-12-13T23:30:00Z'))).toBe('2026-12-14');
  });
  test('spike only when ≥5 in the last hour and >3× the usual hourly rate; quiet when nothing in 24 h', () => {
    const burst = [1, 2, 3, 4, 5].map(m => e(m, 'boom ' + m));
    expect(A.errorStats(burst, NOW, 2000).state).toBe('spike');
    expect(A.errorStats(burst.slice(0, 4), NOW, 2000).state).toBe('normal');
    const busyWeek = [...Array(7 * 24)].map((_, h) => [e(60 * h + 61, 'x'), e(60 * h + 62, 'x')]).flat();   // 2 an hour all week
    expect(A.errorStats([...busyWeek, ...burst], NOW, 2000).state).toBe('normal');   // 5 is not > 3 × 2
    expect(A.errorStats([e(60 * 30, 'old')], NOW, 2000).state).toBe('quiet');
  });
  test('groups sorted by last 24 h, then 14 days; latest wording kept; new-in-newest-version flagged', () => {
    const rows = [
      e(60 * 24 * 3, 'Failed to fetch', { src: 'promise', version: 'v53', view: 'trip' }), e(60 * 24 * 3 + 1, 'Failed to fetch', { src: 'promise', version: 'v53' }),
      e(60 * 24 * 2, 'Failed to fetch', { src: 'promise', version: 'v53' }),
      e(10, "reading 'b'", { view: 'guide' }), e(30, "reading 'a'", { view: 'home' }),
    ];
    const s = A.errorStats(rows, NOW, 2000);
    expect(s.latest).toBe('v54');
    expect(s.top.map((g: any) => [g.msg, g.file, g.day, g.n, g.onlyLatest])).toEqual([
      ["reading 'b'", 'index.js', 2, 2, true], ['Failed to fetch', 'promise', 0, 3, false]]);
    expect(s.top[0].screens).toEqual(['guide', 'home']);
    expect(s.versions.map((v: any) => [v.k, v.n, v.day])).toEqual([['v53', 3, 0], ['v54', 2, 2]]);
    expect(s.screens[0].k).toBe('home');
    // a single version never counts as "only in newest version"
    expect(A.errorStats([e(1, 'x')], NOW, 2000).top[0].onlyLatest).toBe(false);
  });
  test('says when not every row of the period was read', () => {
    const rows = [...Array(5)].map((_, i) => e(i, 'x'));
    expect(A.errorStats(rows, NOW, 5).truncated).toBe(true);
    expect(A.errorStats(rows, NOW, 6).truncated).toBe(false);
  });
});
