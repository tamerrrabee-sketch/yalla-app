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
    expect(A.requiredDocs('guide')).toEqual(['identity', 'guide_licence']);
    expect(A.requiredDocs('driver')).toEqual(['identity', 'driving_licence']);
    expect(A.requiredDocs('camel')).toEqual(['identity']);
    expect(A.requiredDocs('clinic')).toEqual(['identity', 'medical_licence']);
    expect(A.requiredDocs('hotel')).toEqual(['identity']);
  });
  test('only ACCEPTED documents count; passport or national ID is identity', () => {
    expect(A.missingDocs([], 'guide')).toEqual(['identity', 'guide_licence']);
    expect(A.missingDocs([doc('passport'), doc('guide_licence', 'pending')], 'guide')).toEqual(['guide_licence']);
    expect(A.missingDocs([doc('national_id'), doc('guide_licence')], 'guide')).toEqual([]);
    expect(A.missingDocs([doc('passport', 'rejected'), doc('driving_licence')], 'driver')).toEqual(['identity']);
    expect(A.missingDocs([doc('passport', 'withdrawn')], 'felucca')).toEqual(['identity']);
    expect(A.missingDocs([doc('national_id')], 'felucca')).toEqual([]);
  });
  test('every database document kind has a label', () => {
    for (const k of ['national_id', 'passport', 'guide_licence', 'tourism_permit', 'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other', 'identity'])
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
