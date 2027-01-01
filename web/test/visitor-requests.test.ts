// Dec 2026 visitor requests: restaurants by city / meal / cuisine with dated EGP prices, real ride links (Uber, Careem),
// hotel price comparison links (Google Hotels, Airbnb, Booking.com), official money exchange places, screens that follow
// the visit purpose (medical, study), the "Change my trip" name and a profile photo kept on the phone only.
import { describe, expect, test } from 'vitest';
import { boot, settle, LANGS } from './boot';

const base = { name: 'Lea', nationality: 'DE', who: 'couple', budget: 'mid', access: false, arrive: '2099-03-10', days: 4, interests: ['history'] };
const hrefOf = (id: string) => (document.getElementById(id) as HTMLAnchorElement | null)?.getAttribute('href') || '';

describe('restaurants', () => {
  test('city, meal and cuisine fill the Google Maps search; prices change with the meal', async () => {
    const a = await boot({ lang: 'en', profile: { ...base, purpose: 'ancient' } });
    a.api.go('eat', { id: 'luxor', m: 'bf', k: 'asi' });
    await settle();
    const u = decodeURIComponent(hrefOf('e9-find'));
    expect(u).toContain('https://www.google.com/maps/search/?api=1&query=');
    expect(u).toContain('Asian restaurant breakfast in Luxor, Egypt');
    expect(a.html()).toContain(a.api.t('e9i_ful'));
    expect(a.html()).not.toContain(a.api.t('e9i_din'));
    a.api.go('eat', { id: 'cairo', m: 'di' });
    await settle();
    expect(a.html()).toContain('300–1,250 EGP');
    expect(a.html()).toContain(a.api.t('e9MenuD'));
  });
  test('well-known places are real, per city and meal, with a map link and no invented ratings or prices', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('eat', { id: 'cairo', m: 'bf' });
    await settle();
    let h = a.html();
    expect(h).toContain('Felfela');
    expect(h).toContain('Mahrous Ful');
    expect(h).not.toContain('Abou El Sid');            // dinner only
    expect(h).not.toContain('★');
    expect(h).not.toContain(a.api.t('demo'));
    expect(h).toContain('https://www.google.com/maps/search/?api=1&amp;query=Felfela');
    expect(h).toContain(a.api.t('kp9Chk'));
    a.api.go('eat', { id: 'sinai', m: 'bf' });
    await settle();
    expect(a.html()).toContain('No well-known places listed for this meal in Sinai &amp; Red Sea');
  });
  test('Stay lists famous real hotels for the chosen city only', async () => {
    const a = await boot({ lang: 'ar' });
    a.api.go('stay', { id: 'luxor' });
    await settle();
    expect(a.html()).toContain('سوفيتيل وينتر بالاس الأقصر');
    expect(a.html()).not.toContain('ماريوت مينا هاوس');
    expect(a.html()).not.toContain('★');
  });
});

describe('rides and hotels', () => {
  test('Uber opens with the chosen destination; Careem and maps links are present', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('move', { to: 'gem' });
    await settle();
    const u = hrefOf('r9-uber');
    expect(u.startsWith('https://m.uber.com/ul/?action=setPickup&pickup=my_location')).toBe(true);
    expect(u).toContain('dropoff%5Blatitude%5D=29.9947');
    expect(hrefOf('r9-careem')).toBe('https://www.careem.com/');
    expect(hrefOf('r9-maps')).toContain('destination=29.9947,31.1196');
  });
  test('hotel links carry the city, the trip dates and the number of guests', async () => {
    const a = await boot({ lang: 'en', profile: { ...base, purpose: 'ancient' } });
    a.api.go('stay', { id: 'aswan' });
    await settle();
    expect(hrefOf('s9-google')).toContain('checkin=2099-03-10&checkout=2099-03-14&adults=2');
    expect(hrefOf('s9-airbnb')).toContain('https://www.airbnb.com/s/Aswan--Egypt/homes?checkin=2099-03-10');
    expect(hrefOf('s9-booking')).toContain('ss=Aswan%2C%20Egypt');
    expect(a.html()).toContain(a.api.t('s9N'));
  });
});

describe('money exchange', () => {
  test('the currency screen lists official places and a map search', async () => {
    const a = await boot({ lang: 'en' });
    a.api.go('rates', {});
    await settle();
    for (const k of ['x9T', 'x9Bank', 'x9Co', 'x9Apt']) expect(a.html()).toContain(a.api.t(k));
    expect(hrefOf('x9-near')).toContain('https://www.google.com/maps/');
  });
});

describe('visit purpose', () => {
  test('a medical visitor sees specialties, hospitals and no medical advice', async () => {
    const a = await boot({ lang: 'en', profile: { ...base, purpose: 'medical' } });
    a.api.go('visit', {});
    await settle();
    const h = a.html();
    expect(h).toContain(a.api.t('sp9_card'));
    expect(h).toContain('Dar Al Fouad Hospital');
    expect(h).toContain(a.api.t('vs9MedD'));
    expect(h).toContain(a.api.t('vs9Chk'));
  });
  test('a study visitor sees the official portal and universities', async () => {
    const a = await boot({ lang: 'ar', profile: { ...base, purpose: 'study' } });
    a.api.go('visit', {});
    await settle();
    expect(a.html()).toContain('https://study-in-egypt.gov.eg');
    expect(a.html()).toContain('جامعة القاهرة');
  });
  test('finishing the start questions as a medical visitor opens the visit screen; Back goes Home', async () => {
    const a = await boot({ lang: 'en', onboarded: false, profile: { ...base, purpose: 'medical' } });
    a.api.go('ob3', {});
    await settle();
    (document.querySelector('[data-act="obDone"]') as HTMLButtonElement).click();
    await settle();
    expect(a.html()).toContain(a.api.t('vs9MedD'));
    (document.querySelector('[data-act="back"]') as HTMLButtonElement).click();
    await settle();
    expect(a.html()).toContain('data-v="visit"');
  });
  test('Home highlights medical and study visits and puts Visit in Trip services for other visitors', async () => {
    for (const [p, on] of [['medical', true], ['study', true], ['ancient', false]] as const) {
      const a = await boot({ lang: 'en', profile: { ...base, purpose: p } });
      a.api.go('home', {});
      await settle();
      expect(!!document.querySelector('.vs9bar[data-v="visit"]'), p).toBe(on);
      expect(!!document.querySelector('[data-home-more] [data-v="visit"]'), p).toBe(!on);
    }
  });
});

describe('settings', () => {
  test('the trip button is called "Change my trip" in every language', async () => {
    for (const l of LANGS) {
      const a = await boot({ lang: l });
      a.api.go('settings', {});
      await settle();
      expect(a.html(), l).toContain(`data-act="redoOb">${a.api.t('chTrip')}</button>`);
    }
  });
  test('a saved photo shows in the profile header; anything that is not a JPEG data URL is ignored', async () => {
    const ok = 'data:image/jpeg;base64,/9j/4AAQSkZJRg==';
    let a = await boot({ lang: 'en', profile: { ...base, purpose: 'ancient', photo: ok } });
    a.api.go('settings', {});
    await settle();
    expect(a.html()).toContain(`<img class="pav pav9" src="${ok}"`);
    expect(a.html()).toContain(`data-act="ph9Del"`);
    a = await boot({ lang: 'en', profile: { ...base, purpose: 'ancient', photo: 'javascript:alert(1)" onerror="x' } });
    a.api.go('settings', {});
    await settle();
    expect(a.html()).not.toContain('pav9');
    expect(a.html()).not.toContain('onerror');
  });
});
