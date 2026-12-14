// Translations as the running app resolves them (base tables + later additions + downloaded language packs).
import { beforeAll, describe, expect, test } from 'vitest';
import { boot, LANGS, type App } from './boot';
import T from '../src/data/T.json';

const apps: Record<string, App> = {};
let keys: string[] = [];
beforeAll(async () => {
  for (const l of LANGS) {
    const a = await boot({ lang: l });
    expect(a.api.state().lang).toBe(l);
    apps[l] = a;
  }
  // Every key the English app knows: base table T + the merged T3 (T5…T24 added at start-up).
  keys = [...new Set([...Object.keys((T as any).en), ...Object.keys(apps.en.m.T3.en)])];
});

const placeholders = (s: string) => (String(s).match(/\{\w+\}/g) || []).sort().join(',');

describe('every text in 6 languages', () => {
  test('the key list is not empty', () => {
    expect(keys.length).toBeGreaterThan(500);
  });
  for (const l of LANGS) {
    test(`${l}: every key resolves to text (never the raw key or empty)`, () => {
      const missing = keys.filter(k => { const s = apps[l].api.t(k); return typeof s === 'string' && (s === '' || (s === k && apps.en.api.t(k) !== k)); });
      expect(missing).toEqual([]);
    });
    test(`${l}: placeholders match English`, () => {
      const bad = keys.filter(k => placeholders(apps[l].api.t(k)) !== placeholders(apps.en.api.t(k)));
      expect(bad).toEqual([]);
    });
  }
  test('non-English languages are actually translated (most texts differ from English)', () => {
    for (const l of LANGS.filter(x => x !== 'en')) {
      const same = keys.filter(k => apps[l].api.t(k) === apps.en.api.t(k)).length;
      expect(same / keys.length, l).toBeLessThan(0.2);
    }
  });
  test('interpolation fills values', () => {
    for (const l of LANGS) {
      const s = apps[l].api.t('offDone', { n: 7 });
      expect(s, l).toMatch(/7|٧/);
      expect(s, l).not.toContain('{n}');
    }
  });
  test('unknown key falls back to the key itself', () => {
    expect(apps.fr.api.t('no_such_key_xyz')).toBe('no_such_key_xyz');
  });
});

describe('honest promises (no 24/7 support or refunds until they exist)', () => {
  // Refund words per language (Arabic تعويض السوائل = fluid replacement and استرجاع = data restore are not refunds).
  const PROMISE = /24\s*\/\s*7|refund|rembours|erstatt|возврат|退款|استرداد/i;
  // The terms mention refunds only to say Yalla cannot promise them yet; that key is checked on its own below.
  const SAYS_NO_REFUND = new Set(['termsL']);
  for (const l of LANGS) {
    test(`${l}: no text promises 24/7 support or refunds`, () => {
      const bad = keys.filter(k => !SAYS_NO_REFUND.has(k) && PROMISE.test(String(apps[l].api.t(k)))).map(k => `${k}: ${apps[l].api.t(k)}`);
      expect(bad).toEqual([]);
    });
  }
  test('the terms say refunds cannot be promised yet and that online payment is not available', () => {
    const s = apps.en.api.t('termsL');
    expect(s).toContain('cannot promise refunds yet');
    expect(s).toContain('online payment is not available yet');
  });
});
