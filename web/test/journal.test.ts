// Phase 6 step 3: journal cloud backup in the journal screen. window.YC stands in for js/cloud.js; the database rules
// (own rows only, confirmed non-guest accounts, no team access) are proven by supabase/tests/phase6_journal_test.sql.
import { beforeEach, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';
import { mergeRestore } from '../src/views/journal.js';

const ITIN = [[], [], []];
const FULL = { id: 'u1', is_anonymous: false, email_confirmed_at: '2026-12-01T10:00:00Z' };
let a: App;
let cloud: Map<number, string>;
let pushed: Array<Array<{ day: number; body: string }>>;
let fail = false;

function fakeYC(user: unknown) {
  return {
    enabled: true, user,
    journalPush: async (e: Array<{ day: number; body: string }>) => { if (fail) return { ok: false }; pushed.push(e); e.forEach(x => cloud.set(x.day, x.body)); return { ok: true, n: e.length }; },
    journalPull: async () => (fail ? { ok: false } : { ok: true, rows: [...cloud].map(([day, body]) => ({ day, body })) }),
    journalDelete: async () => { if (fail) return { ok: false }; cloud.clear(); return { ok: true }; },
  };
}
async function open(user: unknown, journal: Record<string, string> = {}, lang = 'en', yc: unknown = fakeYC(user)) {
  a = await boot({ lang, itin: ITIN, journal });
  (window as any).YC = yc;
  a.api.go('journal');
  await settle();
}
const btn = (act: string) => document.querySelector(`[data-act="${act}"]`) as HTMLButtonElement | null;
const status = () => document.getElementById('jb-st')!.textContent;
async function click(act: string) { btn(act)!.click(); await settle(); }

describe('journal backup', () => {
  beforeEach(() => { (window as any).YC = undefined; cloud = new Map(); pushed = []; fail = false; });

  test('no cloud here: says the journal stays on the phone, no backup buttons', async () => {
    await open(null, {}, 'en', null);
    expect(a.html()).toContain(a.api.t('jbOff'));
    expect(btn('jbUp')).toBeNull();
    expect(document.querySelectorAll('textarea[data-xjn]').length).toBe(3);
  });

  test('guest account: asked to sign in (goes to settings), no backup buttons', async () => {
    await open({ id: 'g', is_anonymous: true });
    expect(a.html()).toContain(a.api.t('jbSign'));
    expect(document.querySelector('[data-act="go"][data-v="settings"]')).not.toBeNull();
    expect(btn('jbUp')).toBeNull();
  });

  test('email not confirmed: asked to confirm first, no backup buttons', async () => {
    await open({ id: 'u2', is_anonymous: false, email_confirmed_at: null });
    expect(a.html()).toContain(a.api.t('jbConfirm'));
    expect(btn('jbUp')).toBeNull();
  });

  test('back up sends only non-empty notes, trimmed to 2000 characters', async () => {
    await open(FULL, { 0: 'Pyramids!', 1: '   ', 2: 'x'.repeat(2500) });
    await click('jbUp');
    expect(pushed).toHaveLength(1);
    expect(pushed[0].map(e => e.day)).toEqual([0, 2]);
    expect(pushed[0][1].body.length).toBe(2000);
    expect(status()).toBe(a.api.t('jbDone', { n: 2 }));
  });

  test('nothing written yet: nothing is sent', async () => {
    await open(FULL);
    await click('jbUp');
    expect(pushed).toHaveLength(0);
    expect(status()).toBe(a.api.t('jbEmpty'));
  });

  test('restore fills empty days and never overwrites a different note on this phone', async () => {
    cloud.set(0, 'from cloud 0'); cloud.set(1, 'from cloud 1'); cloud.set(2, 'same');
    await open(FULL, { 1: 'my phone text', 2: 'same' });
    await click('jbDown');
    const S = a.api.state();
    expect(S.journal[0]).toBe('from cloud 0');
    expect(S.journal[1]).toBe('my phone text');
    expect(status()).toBe(a.api.t('jbRest', { n: 1 }) + ' ' + a.api.t('jbKept', { n: 1 }));
    expect((document.getElementById('jn-0') as HTMLTextAreaElement).value).toBe('from cloud 0');
    expect(JSON.parse(localStorage.getItem('yalla-demo-v1')!).journal['0']).toBe('from cloud 0');
  });

  test('restore with no backup says so', async () => {
    await open(FULL, { 0: 'a' });
    await click('jbDown');
    expect(status()).toBe(a.api.t('jbNone'));
  });

  test('delete asks to tap again, then deletes only the cloud copy', async () => {
    cloud.set(0, 'c');
    await open(FULL, { 0: 'phone' });
    await click('jbDel');
    expect(cloud.size).toBe(1);
    expect(btn('jbDel')!.textContent).toBe(a.api.t('clrSure'));
    await click('jbDel');
    expect(cloud.size).toBe(0);
    expect(a.api.state().journal[0]).toBe('phone');
    expect(status()).toBe(a.api.t('jbGone'));
  });

  test('a failure is reported, nothing on the phone changes', async () => {
    cloud.set(0, 'c');
    await open(FULL, { 1: 'phone' });
    fail = true;
    await click('jbDown');
    expect(status()).toBe(a.api.t('jbFail'));
    expect(a.api.state().journal[0]).toBeUndefined();
    await click('jbUp');
    expect(status()).toBe(a.api.t('jbFail'));
  });

  test('Arabic texts are used', async () => {
    await open(FULL, {}, 'ar');
    expect(btn('jbUp')!.textContent).toBe('اعمل نسخة دلوقتي');
  });
});

describe('mergeRestore', () => {
  test('ignores bad rows and out-of-range days', () => {
    const j: Record<number, string> = {};
    const r = mergeRestore(j, [{ day: -1, body: 'a' }, { day: 200, body: 'b' }, { day: 1.5, body: 'c' }, { day: 3, body: '' }, null as any, { day: 4, body: 'ok' }]);
    expect(r).toEqual({ n: 1, kept: 0 });
    expect(j).toEqual({ 4: 'ok' });
  });
});
