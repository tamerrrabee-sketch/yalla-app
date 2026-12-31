// Phase 12: Discover band and guide screens built on the owner's photos.
import { describe, expect, test } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { boot, settle, LANGS } from './boot';
import STORIES from '../src/data/STORIES.json';
import CARDS from '../src/data/DISCOVER.json';

const ROOT = resolve(__dirname, '..', '..');
const CREDITS = JSON.parse(readFileSync(resolve(ROOT, 'photos/credits.json'), 'utf8'));
const texts = (o: any, out: any[] = []): any[] => {
  if (o && typeof o === 'object' && !Array.isArray(o) && 'en' in o) { out.push(o); return out; }
  if (o && typeof o === 'object') for (const v of Object.values(o)) texts(v, out);
  return out;
};

describe('guide data', () => {
  test('every text exists in all 6 languages', () => {
    const all = texts(STORIES);
    expect(all.length).toBeGreaterThan(80);
    for (const t of all) for (const l of LANGS) expect(typeof t[l] === 'string' && t[l].length > 0, `${l}: ${t.en}`).toBe(true);
  });
  test('every photo exists, is credited, and illustrations are flagged', () => {
    const keys = new Set<string>();
    for (const st of Object.values(STORIES) as any[]) { keys.add(st.photo); for (const [k] of st.gallery) keys.add(k); }
    for (const c of CARDS as any[]) keys.add(c.photo);
    for (const k of keys) {
      expect(existsSync(resolve(ROOT, `photos/${k}.webp`)), k).toBe(true);
      expect(existsSync(resolve(ROOT, `photos/${k}-t.webp`)), k + ' thumb').toBe(true);
      expect(CREDITS[k] && CREDITS[k].by, k + ' credit').toBeTruthy();
    }
    for (const st of Object.values(STORIES) as any[]) expect(st.ill).toBe(!!CREDITS[st.photo].ill);
  });
});

describe('Discover band and guide screens', () => {
  test('Home shows the band with every card; illustration cards say so', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('home', {}); await settle();
    const h = a.html();
    expect(h).toContain('class="dsc12"');
    expect((h.match(/class="dsc12c"/g) || []).length).toBe(CARDS.length);
    expect((h.match(/class="dsc12i"/g) || []).length).toBe((CARDS as any[]).filter(c => c.ill).length);
  });
  test.each(Object.keys(STORIES))('guide %s renders in all languages with credit', async id => {
    for (const lang of LANGS) {
      const a = await boot({ lang });
      a.api.go('story', { id }); await settle(40);
      // the guide screen loads on first use: under a busy test runner the chunk can take longer than 40 ticks
      for (let i = 0; i < 400 && a.html().includes('aria-busy="true"'); i++) await settle(5);
      const h = a.html();
      const st: any = (STORIES as any)[id];
      expect(h).toContain(st.title[lang]);
      expect(h).toContain(st.ill ? a.api.t('st12Ill') : a.api.t('st12Photo'));
      expect(h).toContain(`photos/${st.photo}.webp`);
    }
  });
});
