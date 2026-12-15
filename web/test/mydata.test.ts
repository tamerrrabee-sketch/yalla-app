// Phase 7 step 2b: "Delete my data in the database" screen (mydata). window.YC stands in for js/cloud.js; what the
// server deletes, anonymises and refuses is proven by supabase/tests/phase7_delete_test.sql (migration 14, D-023).
import { beforeEach, describe, expect, test } from 'vitest';
import { boot, settle, LANGS, type App } from './boot';
import T30 from '../src/data/T30.json';

const USER = { id: 'u1', is_anonymous: false, email_confirmed_at: '2026-12-01T10:00:00Z' };
let a: App;
let sum: Record<string, unknown>;
let delRes: unknown;
let words: string[];
let sumCalls = 0;
let sumFail = false;

function fakeYC(user: unknown = USER) {
  return {
    enabled: true, user,
    myDataSummary: async () => { sumCalls++; return sumFail ? { ok: false } : { ok: true, sum: { ...sum } }; },
    deleteMyData: async (w: string) => { words.push(w); return delRes; },
  };
}
async function open(lang = 'en', yc: unknown = fakeYC()) {
  a = await boot({ lang });
  (window as any).YC = yc;
  a.api.go('mydata');
  // the screen is a lazily loaded chunk: on a slow machine the first import takes longer than a few ticks
  for (let i = 0; i < 100 && !document.querySelector('[data-dd]'); i++) await new Promise(r => setTimeout(r, 20));
  await settle();
}
const q = (s: string) => document.querySelector(s) as HTMLElement | null;
async function type(v: string) {
  const i = q('#dd-word') as HTMLInputElement; i.value = v; i.dispatchEvent(new Event('input', { bubbles: true }));
}
const btn = () => q('.dd-btn') as HTMLButtonElement;

beforeEach(() => {
  (window as any).YC = undefined; words = []; sumCalls = 0; sumFail = false;
  sum = { result: 'ok', profile: 1, journal: 3, tips: 0, reviews: 1, care_requests: 0, sos: 0, points_rows: 2, bookings: 2, reports: 1, blockers: [] };
  delRes = { ok: true, done: { result: 'ok', profile: 1, journal: 3, tips: 0, reviews: 1, care_requests: 0, sos: 0, points_rows: 2, bookings_anonymised: 2, reports_anonymised: 1 } };
});

describe('mydata screen', () => {
  test('no cloud here: says nothing is stored there, no delete button, no server call', async () => {
    await open('en', null);
    expect(a.html()).toContain(a.api.t('ddOff'));
    expect(q('.dd-btn')).toBeNull();
  });

  test('summary lists only what is stored, with deleted / kept / not deleted explained', async () => {
    await open();
    expect(sumCalls).toBe(1);
    const items = [...document.querySelectorAll('.dd-list li')].map(li => li.textContent);
    expect(items).toEqual([`${a.api.t('ddC_profile')}1`, `${a.api.t('ddC_bookings')}2`, `${a.api.t('ddC_reviews')}1`,
      `${a.api.t('ddC_reports')}1`, `${a.api.t('ddC_journal')}3`, `${a.api.t('ddC_points')}2`]);
    for (const k of ['ddIntro', 'ddDel', 'ddAnon', 'ddKeep']) expect(a.html()).toContain(a.api.t(k));
  });

  test('button works only after DELETE is typed; the word sent is exactly DELETE', async () => {
    await open();
    expect(btn().disabled).toBe(true);
    await type('delete'); expect(btn().disabled).toBe(true);
    btn().click(); await settle(); expect(words).toEqual([]);           // a disabled button does nothing
    await type('  DELETE '); expect(btn().disabled).toBe(false);
    btn().click(); await settle();
    expect(words).toEqual(['DELETE']);
    expect(q('.dd-done')!.textContent).toContain(a.api.t('ddDone'));
    expect(q('.dd-done')!.textContent).toContain(a.api.t('ddDoneN', { n: '7', m: '3' }));
    expect(q('.dd-done')!.textContent).toContain(a.api.t('ddAgain'));
    expect(document.activeElement).toBe(q('.dd-done'));
    expect(q('.dd-btn')).toBeNull();
  });

  test('Enter in the field deletes only when the word is right', async () => {
    await open();
    await type('DELET');
    q('#dd-word')!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await settle();
    expect(words).toEqual([]);
    await type('DELETE');
    q('#dd-word')!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); await settle();
    expect(words).toEqual(['DELETE']);
  });

  test('blockers from the server: each explained, no form', async () => {
    sum.blockers = ['open_booking', 'open_report', 'open_sos', 'provider_data', 'team_account'];
    await open();
    const txt = q('.dd-block')!.textContent!;
    expect(txt).toContain(a.api.t('ddBlockT'));
    for (const b of ['open_booking', 'open_report', 'open_sos', 'provider_data', 'team_account']) expect(txt).toContain(a.api.t('ddB_' + b));
    expect(q('#dd-word')).toBeNull();
  });

  test('refused at delete time (e.g. a booking made meanwhile): blockers shown, nothing claimed deleted', async () => {
    delRes = { ok: false, code: 'refused', blockers: ['open_booking'] };
    await open();
    await type('DELETE'); btn().click(); await settle();
    expect(q('.dd-block')!.textContent).toContain(a.api.t('ddB_open_booking'));
    expect(q('.dd-done')).toBeNull();
    expect(a.html()).not.toContain(a.api.t('ddDone'));
  });

  test('items still waiting on the phone, or a failure: says so, nothing claimed, can try again', async () => {
    delRes = { ok: false, code: 'pending' };
    await open();
    await type('DELETE'); btn().click(); await settle();
    expect(a.html()).toContain(a.api.t('ddPending'));
    delRes = null;
    await type('DELETE'); btn().click(); await settle();
    expect(a.html()).toContain(a.api.t('ddDelFail'));
    expect(a.html()).not.toContain(a.api.t('ddDone'));
    delRes = { ok: true, done: { profile: 1 } };
    await type('DELETE'); btn().click(); await settle();
    expect(q('.dd-done')!.textContent).toContain(a.api.t('ddDoneN', { n: '1', m: '0' }));
    expect(words.length).toBe(3);
  });

  test('summary could not load: message + Try again asks again', async () => {
    sumFail = true;
    await open();
    expect(a.html()).toContain(a.api.t('ddFail'));
    sumFail = false;
    (q('[data-act="ddRetry"]') as HTMLElement).click(); await settle();
    expect(sumCalls).toBe(2);
    expect(q('.dd-list')).not.toBeNull();
  });

  test('nothing stored: says so, no form', async () => {
    sum = { result: 'ok', profile: 0, bookings: 0, blockers: [] };
    await open();
    expect(a.html()).toContain(a.api.t('ddNothing'));
    expect(q('#dd-word')).toBeNull();
  });

  test('reachable from Settings and from the privacy page', async () => {
    await open();
    a.api.go('settings'); await settle();
    expect(q('[data-act="go"][data-v="mydata"]')!.textContent).toBe(a.api.t('ddT'));
    a.api.go('privacy'); await settle();
    expect(q('[data-act="go"][data-v="mydata"]')!.textContent).toBe(a.api.t('ddT'));
  });

  for (const l of LANGS) {
    test(`${l}: every text of the screen is translated and the confirmation word stays DELETE`, async () => {
      await open(l);
      for (const k of ['ddT', 'ddIntro', 'ddDel', 'ddAnon', 'ddKeep', 'ddType', 'ddBtn', 'ddDone', 'ddB_open_booking', 'ddB_provider_data']) {
        const v = a.api.t(k);
        expect(v, `${l} ${k}`).toBeTruthy();
        if (l !== 'en') expect(v, `${l} ${k} not translated`).not.toBe((T30.en as Record<string, string>)[k]);
      }
      expect(a.api.t('ddType')).toContain('DELETE');
      expect(a.api.t('ddDoneN', { n: '1', m: '2' })).toMatch(/1[\s\S]*2/);
    });
  }
});
