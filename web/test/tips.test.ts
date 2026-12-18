// Phase 6 step 5a: visitor tips on place pages and the "My tips" screen. window.YC stands in for js/cloud.js; the
// database rules (approved only in public, no author shown, limits, own rows) are proven by supabase/tests/phase6_tips_test.sql.
import { beforeEach, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';
import { tipProblem, tipCodeKey } from '../src/views/tipsplace.js';

const FULL = { id: 'u1', is_anonymous: false, email_confirmed_at: '2026-12-01T10:00:00Z' };
let a: App;
let approved: Array<Record<string, unknown>>;
let mine: Array<Record<string, unknown>>;
let sent: Array<[string, string, string]>;
let answer: { ok: boolean; code?: string; id?: number } | null;
let fail = false;
let asked: string[];

function fakeYC(user: unknown) {
  return {
    enabled: true, user,
    tipsFor: async (k: string) => { asked.push(k); return fail ? { ok: false } : { ok: true, rows: approved.filter(r => r.place_id === k) }; },
    tipSubmit: async (b: string, l: string, k: string) => { sent.push([b, l, k]); return answer; },
    myTips: async () => (fail ? { ok: false } : { ok: true, rows: mine }),
    tipDelete: async (id: number) => { if (fail) return { ok: false }; mine = mine.filter(r => r.id !== id); return { ok: true }; },
  };
}
async function place(user: unknown, lang = 'en', yc: unknown = fakeYC(user)) {
  a = await boot({ lang });
  (window as any).YC = yc;
  a.api.go('place', { id: 'pyramids' });
  await settle();
}
const q = (s: string) => document.querySelector(s) as HTMLElement | null;
const btn = (act: string) => q(`[data-act="${act}"]`) as HTMLButtonElement | null;
async function click(act: string) { btn(act)!.click(); await settle(); }

beforeEach(() => {
  (window as any).YC = undefined; fail = false; sent = []; asked = []; answer = { ok: true, id: 9 };
  approved = [
    { id: 1, place_id: 'pyramids', lang: 'en', body: 'Go at 8:00, the south side is quieter.', created_at: '2026-12-10T09:00:00Z' },
    { id: 2, place_id: 'pyramids', lang: 'ar', body: 'خد مية كتير <b>معاك</b>', created_at: '2026-12-11T09:00:00Z' },
    { id: 3, place_id: 'luxor', lang: 'en', body: 'Other place tip', created_at: '2026-12-11T09:00:00Z' },
  ];
  mine = [
    { id: 5, place_id: 'pyramids', lang: 'en', body: 'Waiting tip text', status: 'pending', review_note: null, created_at: '2026-12-12T09:00:00Z' },
    { id: 6, place_id: 'pyramids', lang: 'en', body: 'Rejected tip text', status: 'rejected', review_note: 'Not about this place', created_at: '2026-12-12T08:00:00Z' },
    { id: 7, place_id: null, lang: 'en', body: 'Approved tip text', status: 'approved', review_note: null, created_at: '2026-12-11T08:00:00Z' },
  ];
});

describe('tips on a place page', () => {
  test('no cloud here: nothing about tips is shown (offline app unchanged)', async () => {
    await place(null, 'en', null);
    expect(q('[data-tp]')).toBeNull();
    expect(a.html()).not.toContain(a.api.t('ctT'));
  });

  test('shows only approved tips for this place, escaped, with language and no author', async () => {
    await place({ id: 'g', is_anonymous: true });
    expect(asked).toEqual(['pyramids']);
    const items = [...document.querySelectorAll('.tip-list .tip p')];
    expect(items.map(p => p.textContent)).toEqual(['Go at 8:00, the south side is quieter.', 'خد مية كتير <b>معاك</b>']);
    expect(items[1].getAttribute('lang')).toBe('ar');
    expect(q('.tip-list b')).toBeNull();
    expect(a.html()).not.toContain('Other place tip');
    expect(a.html()).toContain(a.api.t('ctAbout'));
  });

  test('no tips yet, and a failed load with Try again', async () => {
    const all = approved; approved = [];
    await place({ id: 'g', is_anonymous: true });
    expect(a.html()).toContain(a.api.t('ctNone'));
    approved = all; fail = true;
    await place({ id: 'g', is_anonymous: true });
    expect(a.html()).toContain(a.api.t('ctLoadFail'));
    fail = false;
    await click('tipRetry');
    expect(document.querySelectorAll('.tip-list .tip').length).toBe(2);
  });

  test('guest: Share a tip asks to sign in, nothing can be sent', async () => {
    await place({ id: 'g', is_anonymous: true });
    await click('tipOpen');
    expect(a.html()).toContain(a.api.t('ctSign'));
    expect(q('#tip-body')).toBeNull();
    expect(q('[data-act="go"][data-v="settings"]')).not.toBeNull();
  });

  test('email not confirmed: asked to confirm first', async () => {
    await place({ id: 'u2', is_anonymous: false, email_confirmed_at: null });
    await click('tipOpen');
    expect(a.html()).toContain(a.api.t('ctConfirm'));
    expect(q('#tip-body')).toBeNull();
  });

  test('signed in: too short / links are refused before sending', async () => {
    await place(FULL);
    await click('tipOpen');
    const ta = q('#tip-body') as HTMLTextAreaElement;
    expect(ta.getAttribute('maxlength')).toBe('500');
    ta.value = 'short'; ta.dispatchEvent(new Event('input', { bubbles: true }));
    await click('tipSend');
    expect(q('#tip-st')!.textContent).toBe(a.api.t('ctShort'));
    (q('#tip-body') as HTMLTextAreaElement).value = 'See www.example.com for tickets';
    await click('tipSend');
    expect(q('#tip-st')!.textContent).toBe(a.api.t('ctLinks'));
    expect(sent).toHaveLength(0);
  });

  test('signed in: a good tip is sent with the app language and the place, then thanks', async () => {
    await place(FULL, 'de');
    await click('tipOpen');
    (q('#tip-body') as HTMLTextAreaElement).value = '  Früh kommen, am Südeingang ist weniger los.  ';
    await click('tipSend');
    expect(sent).toEqual([['Früh kommen, am Südeingang ist weniger los.', 'de', 'pyramids']]);
    expect(q('#tip-body')).toBeNull();
    expect(q('#tip-st')!.textContent).toBe(a.api.t('ctThanks'));
    expect(q('[data-act="go"][data-v="mytips"]')).not.toBeNull();
    // the tip is not shown in the public list (it waits for the team)
    expect(a.html()).not.toContain('Früh kommen');
  });

  test('server refusals are shown as text and the draft stays', async () => {
    answer = { ok: false, code: 'rate_limited' };
    await place(FULL);
    await click('tipOpen');
    (q('#tip-body') as HTMLTextAreaElement).value = 'A perfectly fine tip text';
    await click('tipSend');
    expect(q('#tip-st')!.textContent).toBe(a.api.t('ctRate'));
    expect((q('#tip-body') as HTMLTextAreaElement).value).toBe('A perfectly fine tip text');
    answer = null;
    await click('tipSend');
    expect(q('#tip-st')!.textContent).toBe(a.api.t('ctFail'));
  });
});

describe('My tips', () => {
  async function mytips(user: unknown, lang = 'en') {
    a = await boot({ lang });
    (window as any).YC = fakeYC(user);
    a.api.go('mytips');
    // the screen loads on first use: wait until it has rendered (slow CI machines need longer)
    for (let i = 0; i < 200 && (!document.querySelector('main') || document.querySelector('main[aria-busy="true"]')); i++) await new Promise(r => setTimeout(r, 10));
    await settle(20);
  }

  test('lists own tips with status and the team reason', async () => {
    await mytips(FULL);
    const h = a.html();
    expect(h).toContain(a.api.t('ctStPend'));
    expect(h).toContain(a.api.t('ctStNo'));
    expect(h).toContain(a.api.t('ctStOk'));
    expect(h).toContain('Not about this place');
    expect(h).toContain(a.api.t('ctNoPlace'));
  });

  test('delete needs a second tap', async () => {
    await mytips(FULL);
    q('[data-act="mtDel"][data-id="6"]')!.click(); await settle();
    expect(mine).toHaveLength(3);
    expect(q('[data-act="mtDel"][data-id="6"]')!.textContent).toBe(a.api.t('clrSure'));
    q('[data-act="mtDel"][data-id="6"]')!.click(); await settle();
    expect(mine.map(r => r.id)).toEqual([5, 7]);
    expect(q('[data-act="mtDel"][data-id="6"]')).toBeNull();
    expect(q('#mt-st')!.textContent).toBe(a.api.t('ctGone'));
  });

  test('guest and no-cloud states, none yet', async () => {
    await mytips({ id: 'g', is_anonymous: true });
    expect(a.html()).toContain(a.api.t('ctSign'));
    mine = [];
    await mytips(FULL);
    expect(a.html()).toContain(a.api.t('ctMineNone'));
  });

  test('Arabic texts are used', async () => {
    await mytips(FULL, 'ar');
    expect(a.html()).toContain('مستنية مراجعة الفريق');
  });
});

describe('helpers', () => {
  test('tipProblem mirrors submit_tip limits', () => {
    expect(tipProblem('123456789')).toBe('ctShort');
    expect(tipProblem('x'.repeat(501))).toBe('ctLong');
    expect(tipProblem('see https://a.b for more')).toBe('ctLinks');
    expect(tipProblem('visit tickets.eg today ok')).toBe('ctLinks');
    expect(tipProblem('Bring water and a hat.')).toBe('');
  });
  test('unknown codes are a generic failure', () => {
    expect(tipCodeKey('too_many_pending')).toBe('ctPend');
    expect(tipCodeKey('weird')).toBe('ctFail');
  });
});
