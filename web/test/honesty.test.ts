// Sample guides are labelled, non-bookable examples: no rating, no price button, booking refused.
import { beforeAll, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';

let a: App;
beforeAll(async () => { a = await boot({ lang: 'en' }); });

const demoGuides = () => (a.m.GUIDES as any[]).filter(g => g.demo);

describe('sample guides', () => {
  test('the bundled guides are all samples', () => {
    expect(a.m.GUIDES.length).toBeGreaterThan(0);
    expect(demoGuides().length).toBe(a.m.GUIDES.length);
  });
  test('a sample guide page shows no rating and no book button, and says it is an example', async () => {
    for (const g of demoGuides()) {
      a.api.go('guide', { id: g.id });
      await settle();
      const h = a.html();
      expect(h, g.id).not.toContain('data-act="bookGuide"');
      expect(h, g.id).not.toContain('★');
      expect(h, g.id).toContain(a.api.t('demoNoBook'));
    }
  });
  test('a bookGuide action for a sample guide is refused and does not open checkout', async () => {
    const g = demoGuides()[0];
    a.api.go('guide', { id: g.id });
    await settle();
    const before = a.html();
    const b = document.createElement('button');
    b.dataset.act = 'bookGuide'; b.dataset.id = g.id;
    document.getElementById('app')!.appendChild(b);
    b.click();
    await settle();
    expect(document.querySelector('.toast')?.textContent).toContain(a.api.t('demoNoBook'));
    expect(a.html()).toBe(before + b.outerHTML);
  });
  test('the gate is the demo flag: a real guide (from the cloud) gets the book button with its price', async () => {
    a.api.setGuides([{ id: 'real1', name: 'Test Guide', ar: 'مرشد', langs: ['EN'], price: 900, n: 0, rating: 0, svc: { en: 'Guide', ar: 'مرشد' }, bio: { en: 'x', ar: 'x' } }]);
    a.api.go('guide', { id: 'real1' });
    await settle();
    const h = a.html();
    expect(h).toContain('data-act="bookGuide"');
    expect(h).toContain('EGP 900');
    expect(h).not.toContain('★ 0'); // no reviews yet: no invented rating
  });
});
