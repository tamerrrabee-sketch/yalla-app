// Phase 6 step 6a: loyalty points screen ("points") and the link on My bookings. window.YC stands in for js/cloud.js;
// the earn rule, own-rows-only and team corrections are proven by supabase/tests/phase6_loyalty_test.sql.
import { beforeEach, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';

const FULL = { id: 'u1', is_anonymous: false, email_confirmed_at: '2026-12-01T10:00:00Z' };
const GUEST = { id: 'g1', is_anonymous: true };
let a: App;
let rows: Array<Record<string, unknown>>;
let sum: { balance: number; earned: number };
let fail = false;
let calls = 0;

function fakeYC(user: unknown) {
  return {
    enabled: true, user,
    myPoints: async () => { calls++; return fail ? { ok: false } : { ok: true, sum, rows }; },
  };
}
async function open(user: unknown, lang = 'en', yc: unknown = fakeYC(user), state: Record<string, unknown> = {}) {
  a = await boot({ lang, ...state });
  (window as any).YC = yc;
  a.api.go('points');
  await settle();
}
const q = (s: string) => document.querySelector(s) as HTMLElement | null;

beforeEach(() => {
  (window as any).YC = undefined; fail = false; calls = 0;
  sum = { balance: 35, earned: 45 };
  rows = [
    { id: 3, points: -10, reason: 'team_adjust', note: 'Booking <b>cancelled</b> after completion', booking_id: null, created_at: '2026-12-13T09:00:00Z' },
    { id: 2, points: 30, reason: 'booking_completed', note: null, booking_id: 'b-cloud-1', created_at: '2026-12-12T09:00:00Z' },
    { id: 1, points: 15, reason: 'booking_completed', note: null, booking_id: 'b-other', created_at: '2026-12-11T09:00:00Z' },
  ];
});

describe('points screen', () => {
  test('no cloud here: explains that points need the service, shows the rules, no balance', async () => {
    await open(null, 'en', null);
    expect(a.html()).toContain(a.api.t('lylOff'));
    expect(a.html()).toContain(a.api.t('lylNoValue'));
    expect(q('.lp-bal')).toBeNull();
  });

  test('signed in: balance, earned, history with booking title and team reason escaped', async () => {
    await open(FULL, 'en', fakeYC(FULL), { bookings: [{ id: 'l1', cloudId: 'b-cloud-1', title: 'Giza guide', sub: '', status: 'completed' }] });
    expect(calls).toBe(1);
    expect(q('.lp-big')!.textContent).toBe('35');
    expect(q('.lp-bal')!.textContent).toContain(a.api.t('lylFromBk', { n: '45' }));
    const items = [...document.querySelectorAll('.lp-list .lp-row')];
    expect(items.length).toBe(3);
    expect(items.map(li => li.querySelector('.lp-pts')!.textContent)).toEqual(['−10', '+30', '+15']);
    expect(items[0].textContent).toContain(a.api.t('lylAdj'));
    expect(items[0].textContent).toContain('Booking <b>cancelled</b> after completion'); // shown as text, not HTML
    expect(items[0].querySelector('b b')).toBeNull();
    expect(items[1].textContent).toContain('Giza guide');
    expect(items[2].textContent).toContain(a.api.t('lylBk'));
  });

  test('promises nothing: says points cannot be exchanged yet; no cash value or redemption text', async () => {
    await open(FULL);
    const txt = q('main')!.textContent!;
    expect(txt).toContain(a.api.t('lylNoValue'));
    // every lyl* key in all 6 languages is checked by i18n.test.ts (downloaded packs included)
    expect(a.html().toLowerCase()).not.toMatch(/redeem|discount|cashback|free tour/);
  });

  test('no points yet', async () => {
    rows = []; sum = { balance: 0, earned: 0 };
    await open(FULL);
    expect(q('.lp-big')!.textContent).toBe('0');
    expect(a.html()).toContain(a.api.t('lylNone'));
  });

  test('could not load: message + Try again reads again', async () => {
    fail = true;
    await open(FULL);
    expect(a.html()).toContain(a.api.t('lylLoadFail'));
    fail = false;
    (q('[data-act="lpRetry"]') as HTMLButtonElement).click();
    await settle();
    expect(calls).toBe(2);
    expect(q('.lp-big')!.textContent).toBe('35');
  });

  test('guest account: points shown with the note about creating an account, and a Sign in button', async () => {
    await open(GUEST);
    expect(q('.lp-big')!.textContent).toBe('35');
    expect(a.html()).toContain(a.api.t('lylGuest'));
    expect(q('[data-act="go"][data-v="settings"]')).not.toBeNull();
  });

  test('not connected yet: loading, nothing asked', async () => {
    await open(null, 'en', fakeYC(null));
    expect(calls).toBe(0);
    expect(a.html()).toContain(a.api.t('lylLoad'));
  });

  test('a different account signs in: points are read again for it', async () => {
    const yc = fakeYC(GUEST) as any;
    await open(GUEST, 'en', yc);
    expect(calls).toBe(1);
    yc.user = FULL;
    window.dispatchEvent(new Event('yalla-cloud'));
    await settle();
    expect(calls).toBe(2);
  });

  test('Arabic: right-to-left page, Arabic texts, numbers kept left-to-right', async () => {
    await open(FULL, 'ar');
    expect(document.documentElement.dir).toBe('rtl');
    expect(a.html()).toContain('نقاطك');
    expect(q('.lp-pts')!.getAttribute('dir')).toBe('ltr');
  });
});

describe('link on My bookings', () => {
  test('shown only when the Yalla service is connected', async () => {
    a = await boot({});
    a.api.go('bookings'); await settle();
    expect(q('[data-v="points"]')).toBeNull();
    (window as any).YC = fakeYC(FULL);
    a.api.render(); await settle();
    const b = q('[data-v="points"]') as HTMLButtonElement;
    expect(b.textContent).toBe(a.api.t('lylT'));
    b.click(); await settle();
    expect(q('.lp-big')!.textContent).toBe('35');
  });
});
