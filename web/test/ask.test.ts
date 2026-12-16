// Ask Yalla answers only from app data: emergencies first, places with hours/fees, honest "no answer" otherwise.
import { beforeAll, describe, expect, test } from 'vitest';
import { boot, settle, type App } from './boot';

let a: App, answer: (q: string) => string;
beforeAll(async () => {
  a = await boot({ lang: 'en' });
  a.api.go('ask', {}); await settle();
  answer = (await import('../src/views/ask.js'))._askAnswer;
});

describe('Ask Yalla', () => {
  test('the screen says it is not AI and offers example questions', () => {
    const h = a.html();
    expect(h).toContain(a.api.t('ask8D'));
    expect(h).toContain('data-act="x8Ask"');
  });
  test('emergency words give call links before anything else', () => {
    for (const q of ['police!', 'I need an ambulance', 'شرطة', 'Notfall']) {
      const h = answer(q);
      expect(h, q).toContain('href="tel:122"');
      expect(h, q).toContain('href="tel:123"');
    }
  });
  test('a place name returns hours, fee, add-to-trip and Google reviews, labelled as guide info', () => {
    const h = answer('Is Karnak open now?');
    expect(h).toContain('data-act="addAct" data-id="karnak"');
    expect(h).toContain('google.com/maps/search');
    expect(h).toContain('src8-guide');
  });
  test('Arabic place names match too', () => {
    expect(answer('الأهرامات مفتوحة؟')).toContain('data-id="pyramids"');
  });
  test('guide questions repeat that no guide takes bookings yet', () => {
    expect(answer('can I book a guide')).toContain(a.api.t('g8Note'));
  });
  test('unknown questions admit it and offer search', () => {
    const h = answer('qwerty zxcv');
    expect(h).toContain(a.api.t('ask8None'));
    expect(h).toContain('data-act="x8Find"');
  });
});
