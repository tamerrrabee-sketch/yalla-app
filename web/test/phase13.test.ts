// Phase 13: private city-stamp passport.
import { describe, expect, test } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { boot, settle, LANGS } from './boot';
import CP from '../src/data/CITYPASS.json';

const ROOT = resolve(__dirname, '..', '..');
const T3 = JSON.parse(readFileSync(resolve(ROOT, 'web/src/data/T3.json'), 'utf8'));
const X = (l: string) => JSON.parse(readFileSync(resolve(ROOT, `lang/${l}-x.json`), 'utf8'));

describe('city data', () => {
  test('20 cities, every name in 6 languages, places map to listed cities', () => {
    expect(CP.cities.length).toBe(20);
    for (const c of CP.cities as any[]) for (const l of LANGS) expect(c.n[l], c.k + ' ' + l).toBeTruthy();
    const keys = new Set((CP.cities as any[]).map(c => c.k));
    for (const v of Object.values(CP.place)) expect(keys.has(v as string)).toBe(true);
  });
  test('every screen text exists in all languages', () => {
    const ks = Object.keys(T3.en).filter(k => k.startsWith('cp'));
    expect(ks.length).toBeGreaterThan(25);
    for (const k of ks) { expect(T3.ar[k], k).toBeTruthy(); for (const l of ['fr', 'de', 'ru', 'zh']) expect(X(l)[k], l + ' ' + k).toBeTruthy(); }
  });
});

describe('finding the city from a position', () => {
  test('centres match, Giza beats Cairo at the pyramids, open desert matches nothing', async () => {
    await boot({});
    const m = await import('../src/views/citypass.js');
    for (const c of CP.cities as any[]) expect(m.cityAt(c.la, c.lo), c.k).toBe(c.k);
    expect(m.cityAt(29.9792, 31.1342)).toBe('giza');
    expect(m.cityAt(30.0478, 31.2625)).toBe('cairo');
    expect(m.cityAt(25.70, 32.64)).toBe('luxor');
    expect(m.cityAt(26.5, 30.0)).toBeNull();
    expect(m.cityAt(48.85, 2.35)).toBeNull();
  });
});

describe('passport screen', () => {
  test('empty passport: privacy and keepsake notes, 20 empty slots, no position stored', async () => {
    const a = await boot({});
    a.api.go('citypass', {}); await settle(40);
    const h = a.html();
    expect(h).toContain(a.api.t('cpPrivate'));
    expect(h).toContain(a.api.t('cpKeep'));
    expect((h.match(/class="cp13ph"/g) || []).length).toBe(20);
    expect(JSON.stringify(a.api.state())).not.toMatch(/latitude|longitude|coords/);
  });
  test('stamps render with date; hand stamps are marked', async () => {
    const a = await boot({ cityStamps: { luxor: { d: Date.UTC(2026, 11, 17, 10), how: 'gps' }, siwa: { d: Date.UTC(2026, 11, 18, 10), how: 'hand' } } });
    a.api.go('citypass', {}); await settle(40);
    const h = a.html();
    expect(h).toContain('17.12.2026');
    expect((h.match(/class="cp13st on/g) || []).length).toBe(2);
    expect(h).toContain(a.api.t('cpByHand'));
    expect(h).toContain(a.api.t('cpCount', { n: 2, m: 20 }));
  });
  test('add by hand, then remove', async () => {
    const a = await boot({});
    a.api.go('citypass', {}); await settle(40);
    (document.querySelector('[data-act="cpSel"][data-id="aswan"]') as HTMLElement).click(); await settle();
    (document.querySelector('[data-act="cpHand"]') as HTMLElement).click(); await settle();
    expect(a.api.state().cityStamps.aswan.how).toBe('hand');
    (document.querySelector('[data-act="cpSel"][data-id="aswan"]') as HTMLElement).click(); await settle();
    (document.querySelector('[data-act="cpDel"]') as HTMLElement).click(); await settle();
    expect(a.api.state().cityStamps.aswan).toBeDefined(); // first tap only asks
    expect(a.html()).toContain(a.api.t('cpRemoveQ', { c: 'Aswan' }));
    (document.querySelector('[data-act="cpDel"]') as HTMLElement).click(); await settle();
    expect(a.api.state().cityStamps.aswan).toBeUndefined();
  });
  test('stamping a place stamps its city once', async () => {
    const a = await boot({});
    a.api.go('passport', {}); await settle(40);
    (document.querySelector('[data-act="xStamp"][data-id="karnak"]') as HTMLElement).click(); await settle();
    expect(a.api.state().cityStamps.luxor.how).toBe('place');
    expect(a.html()).toContain('class="cp13tz"');
  });
  test.each(LANGS)('renders in %s', async lang => {
    const a = await boot({ lang });
    a.api.go('citypass', {}); await settle(40);
    expect(a.html()).toContain(a.api.t('cpBook'));
  });
  test('one stop reads in the singular', async () => {
    const a = await boot({});
    expect(a.api.t('nStops', { n: 1 })).toBe('1 stop');
    expect(a.api.t('nStops', { n: 2 })).toBe('2 stops');
  });
});
