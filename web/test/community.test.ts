// Jan 2027: community questions and answers on a place page. window.YC stands in for js/cloud.js; the database rules
// (pending until the team approves, badge posts published at once, no author identity in public) are proven by
// supabase/tests/community_sos_test.sql.
import { beforeEach, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';
import { qaProblem, _qaReset } from '../src/views/qaplace.js';
import * as A from '../../js/admin-lib.js';

const FULL = { id: 'u1', is_anonymous: false, email_confirmed_at: '2026-12-01T10:00:00Z' };
let a: App;
let rows: Array<Record<string, unknown>>;
let sent: Array<[string, string, string, number | null]>;
let answer: { ok: boolean; pending?: boolean; code?: string };

function fakeYC(user: unknown) {
  return {
    enabled: true, user,
    tipsFor: async () => ({ ok: true, rows: [] }),
    qaFor: async () => ({ ok: true, rows }),
    qaMine: async () => ({ ok: true, rows: [{ id: 9, parent_id: null, place_id: 'pyramids', body: 'My waiting question text', status: 'pending', review_note: null }] }),
    qaSubmit: async (k: string, b: string, l: string, p: number | null) => { sent.push([k, b, l, p]); return answer; },
  };
}
async function place(user: unknown, yc: unknown = fakeYC(user)) {
  _qaReset();
  a = await boot({ lang: 'en' });
  (window as any).YC = yc;
  a.api.go('place', { id: 'pyramids' });
  await settle();
}
const q = (s: string) => document.querySelector(s) as HTMLElement | null;

beforeEach(() => {
  (window as any).YC = undefined; sent = []; answer = { ok: true, pending: true };
  rows = [
    { id: 1, parent_id: null, lang: 'en', body: 'Can I buy inside tickets at the gate?', created_at: '2026-12-10T09:00:00Z', badge: null, badge_label: null },
    { id: 2, parent_id: 1, lang: 'en', body: 'Yes, at the main ticket office <b>x</b>', created_at: '2026-12-10T10:00:00Z', badge: 'yalla_team', badge_label: 'Tamer · Yalla team' },
  ];
});

describe('community questions on a place page', () => {
  test('no cloud: nothing shown', async () => {
    await place(null, null);
    expect(q('[data-qa]')).toBeNull();
  });
  test('approved posts shown, escaped; answers carry the badge label; visitors shown as Visitor', async () => {
    await place({ id: 'g', is_anonymous: true });
    const sec = q('[data-qa]')!;
    expect(sec.textContent).toContain('Can I buy inside tickets at the gate?');
    expect(sec.querySelector('.qa9a p')!.textContent).toBe('Yes, at the main ticket office <b>x</b>');
    expect(sec.querySelector('.qa9a .qa9b.team')!.textContent).toBe('Tamer · Yalla team');
    expect(sec.querySelector('.qa9q > .qa9meta .qa9v')!.textContent).toBe(a.api.t('qa9Visitor'));
    expect(sec.textContent).toContain(a.api.t('qa9SignIn'));
  });
  test('signed-in visitor asks; too short is refused before sending; sent text says it waits for the team', async () => {
    await place(FULL);
    (q('[data-act="qaOpen"]') as HTMLButtonElement).click(); await settle();
    (q('#qa-body') as HTMLTextAreaElement).value = 'short';
    (q('[data-act="qaSend"]') as HTMLButtonElement).click(); await settle();
    expect(sent).toEqual([]);
    expect(q('[data-qa]')!.textContent).toContain(a.api.t('qa9Err_too_short'));
    (q('#qa-body') as HTMLTextAreaElement).value = 'Is the Great Pyramid open inside on Fridays?';
    (q('[data-act="qaSend"]') as HTMLButtonElement).click(); await settle();
    expect(sent).toEqual([['pyramids', 'Is the Great Pyramid open inside on Fridays?', 'en', null]]);
    expect(q('[data-qa]')!.textContent).toContain(a.api.t('qa9Sent'));
  });
  test('own waiting posts are listed for the author', async () => {
    await place(FULL);
    expect(q('.qa9mine')!.textContent).toContain('My waiting question text');
  });
  test('qaProblem mirrors the database rules', () => {
    expect(qaProblem('short')).toBe('qa9Err_too_short');
    expect(qaProblem('See www.example.com for tickets')).toBe('qa9Err_no_links');
    expect(qaProblem('A fine question about opening hours')).toBe('');
  });
});

describe('team dashboard helpers', () => {
  test('guide documents and texts', () => {
    expect(A.requiredDocs('guide')).toEqual(['identity', 'guide_licence', 'syndicate_card', 'profile_photo']);
    expect(A.GUIDE_REVIEWERS).toHaveLength(6);
    expect(A.GUIDE_REVIEWERS.join(' ')).not.toMatch(/\d/);   // names only, never phone numbers
    expect(A.team9Code('guide_check_missing')).toMatch(/guide checks/);
    expect(A.hourRange(0, 4)).toBe('00:00–04:00');
  });
});
