// Phase 3 step 6: screens split into chunks load on first use and replace the Loading shell.
import { beforeAll, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';

let a: App;
beforeAll(async () => { a = await boot({ lang: 'de' }); });

for (const name of ['terms', 'privacy', 'bookings', 'guides', 'settings', 'visa']) {
  test(`${name} opens after its chunk loads`, async () => {
    a.api.go(name);
    await settle();
    const h = a.html();
    expect(h).not.toContain('aria-busy="true"');
    expect(document.querySelector('#app main')).not.toBeNull();
    expect(h.length).toBeGreaterThan(500);
    expect(h).not.toMatch(/\bundefined\b|\bNaN\b/);
  });
}
