// Jan 2027: the live service shows no invented content. Sample guide profiles are hidden (only database guides are listed),
// the ride screen shows no invented fares, and price, tip and visa texts are dated and sourced, not "sample".
import { describe, expect, test } from 'vitest';
import { boot, settle } from './boot';

describe('live content, no samples', () => {
  test('guides: no sample profiles; how to hire a licensed guide and apply to join', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('guides', {}); await settle();
    const h = a.html();
    expect(h).not.toContain('data-v="guide"');
    expect(h).toContain('Hire a licensed guide');
    expect(h).toContain('EGP 1,800');
    expect(h).toContain('data-v="join"');
    expect(h).not.toMatch(/Sample|Example profile/);
  });
  test('guides: a verified database guide is listed and the licensed-guide help stays', async () => {
    const a = await boot({ lang: 'en' });
    a.api.setGuides([{ id: 'g1', name: 'Amal', ar: 'أمل', f: true, langs: ['EN'], rating: 0, n: 0, price: 900, demo: false, verified: true, svc: { en: 'Giza', ar: 'الجيزة' }, bio: { en: '', ar: '' } }]);
    a.api.go('guides', {}); await settle();
    const h = a.html();
    expect(h).toContain('data-id="g1"');
    expect(h).not.toContain('★ 0');
    expect(h).toContain('Hire a licensed guide');
  });
  test('getting around: real ride apps, no invented fares', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('move', {}); await settle();
    const h = a.html();
    expect(h).toContain('id="r9-uber"');
    expect(h).not.toContain('data-act="pickRide"');
    expect(h).not.toContain('data-act="searchRides"');
  });
  test('prices, tips and visa are dated, not sample', async () => {
    for (const lang of ['en', 'ar', 'fr', 'de', 'ru', 'zh']) {
      const a = await boot({ lang });
      a.api.go('price', {}); await settle();
      expect(a.html(), lang).not.toContain('class="tag demo"');
      a.api.go('visa', {}); await settle();
      expect(a.html(), lang).toMatch(/2027|٢٠٢٧/);
    }
  });
});

describe('about screen', () => {
  test('About Yalla opens from Settings and Help in six languages, with its links', async () => {
    for (const lang of ['en', 'ar', 'fr', 'de', 'ru', 'zh']) {
      const a = await boot({ lang });
      a.api.go('settings', {}); await settle();
      expect(a.html(), lang).toContain('data-v="about"');
      a.api.go('help', {}); await settle();
      expect(a.html(), lang).toContain('data-v="about"');
      a.api.go('about', {}); await settle();
      const h = a.html();
      expect(h, lang).toContain(a.api.t('ab9T'));
      expect(h, lang).toContain(a.api.t('ab9Prom'));
      for (const v of ['help', 'join', 'privacy', 'terms']) expect(h, lang + ' ' + v).toContain(`data-v="${v}"`);
      expect(h, lang).not.toMatch(/ab9[A-Z]\w*/);
    }
  });
});
