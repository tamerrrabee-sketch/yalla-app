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
