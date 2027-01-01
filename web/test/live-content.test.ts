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

describe('explore: real places and photos only', () => {
  test('no invented pharmacy, hospital or ATM cards; a photo banner opens the live nearby map; koshary is a real place with a labelled picture', async () => {
    for (const lang of ['en', 'ar']) {
      const a = await boot({ lang });
      a.api.go('explore', {}); await settle();
      const h = a.html();
      for (const id of ['pharmacy', 'hospital', 'atm']) expect(h, lang + id).not.toContain(`data-id="${id}"`);
      expect(h, lang).toContain('class="hn9"');
      expect(h, lang).toContain('data-v="nearby"');
      expect(h, lang).toContain('photos/koshary.webp');
      expect(h, lang).toContain('class="pill8ill"');
      expect(h, lang).not.toContain('class="pic"'); // every place card has a picture
      expect(h, lang).toContain('photos/komombo.webp');
      a.api.go('explore', { cat: 'useful' }); await settle();
      expect(a.html(), lang).toContain('class="hn9"');
    }
    const a = await boot({ lang: 'en' });
    a.api.go('place', { id: 'koshary' }); await settle();
    expect(a.html()).toContain('Koshary Abou Tarek');
    expect(a.html()).toContain('Illustration, not a photo of a real scene');
    a.api.go('place', { id: 'karnak' }); await settle();
    expect(a.html()).toContain('Wikimedia Commons');
  });
});

describe('visual audit fixes', () => {
  test('Your visit offers photo cards to pick the purpose; no sample wording; accessible icon instead of emoji', async () => {
    const a = await boot({ lang: 'en', profile: { name: '', nationality: 'DE', purpose: '', who: 'solo', budget: 'mid', access: false, arrive: '', days: 3, interests: ['history'] } });
    a.api.go('visit', {}); await settle();
    let h = a.html();
    expect(h).toContain('class="vs9pick');
    expect(h).toContain('data-v="medical"');
    expect(h).toContain('photos/bibalex.webp');
    expect(h).not.toContain(a.api.t('vs9Other'));
    a.api.go('trip', {}); await settle();
    expect(a.html()).not.toMatch(/sample plan/i);
    a.api.go('bookings', {}); await settle();
    expect(a.html()).not.toMatch(/example guides/i);
    a.api.go('explore', {}); await settle();
    h = a.html();
    expect(h).not.toContain('♿');
    expect(h).toContain('data-i="access"');
  });
});
