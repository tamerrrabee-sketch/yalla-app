import { afterEach, beforeAll, beforeEach, describe, expect, test, vi } from 'vitest';
import { boot, settle, LANGS, type App } from './boot';

const base = { name: 'Lea', nationality: 'DE', who: 'couple', purpose: 'ancient', budget: 'mid', access: false, arrive: '2099-03-10', days: 4, interests: ['history'] };
const ids = ['s9-google', 's9-airbnb', 's9-booking'];
const input = (id: string) => document.getElementById(id) as HTMLInputElement;
const anchor = (id: string) => document.getElementById(id) as HTMLAnchorElement;
const status = () => document.getElementById('s9-status')!;
function edit(id: string, value: string, event = 'input') {
  input(id).value = value;
  input(id).dispatchEvent(new Event(event, { bubbles: true }));
}
function disabled() {
  expect(status().textContent).not.toBe('');
  for (const id of ids) {
    expect(anchor(id).hasAttribute('href'), id).toBe(false);
    expect(anchor(id).getAttribute('aria-disabled'), id).toBe('true');
    expect(anchor(id).tabIndex, id).toBe(-1);
    expect(anchor(id).getAttribute('role'), id).toBe('link');
    expect(anchor(id).getAttribute('aria-describedby'), id).toBe('s9-status');
  }
}
function exactLinks() {
  expect(status().textContent).toBe('');
  for (const id of ids) {
    const a = anchor(id), url = new URL(a.href);
    expect(url.searchParams.get('checkin')).toBe(input('s9-in').value);
    expect(url.searchParams.get('checkout')).toBe(input('s9-out').value);
    expect(url.searchParams.get(id === 's9-booking' ? 'group_adults' : 'adults')).toBe(input('s9-g').value);
    expect(a.getAttribute('aria-disabled')).toBe('false');
    expect(a.tabIndex).toBe(0);
    expect(a.target).toBe('_blank');
    expect(a.rel).toBe('noopener');
  }
}

let a: App;
beforeAll(async () => { a = await boot({ lang: 'en', profile: base }); });
beforeEach(async () => {
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(new Date(2027, 0, 20, 0, 30)); // local day, deliberately near midnight
  a.api.state().lang = 'en';
  a.api.state().profile = { ...base };
  a.api.go('stay', { id: 'aswan' });
  await settle();
});
afterEach(() => { vi.useRealTimers(); });

describe('Stay selected-value validation', () => {
  test('preserves the future profile dates and official external URL semantics', () => {
    expect(input('s9-in').value).toBe('2099-03-10');
    expect(input('s9-out').value).toBe('2099-03-14');
    expect(input('s9-g').value).toBe('2');
    exactLinks();
    expect(anchor('s9-google').href).toContain('https://www.google.com/travel/search?q=hotels%20in%20Aswan%2C%20Egypt');
    expect(anchor('s9-airbnb').href).toContain('https://www.airbnb.com/s/Aswan--Egypt/homes?');
    expect(anchor('s9-booking').href).toContain('https://www.booking.com/searchresults.html?ss=Aswan%2C%20Egypt');
    expect(new URL(anchor('s9-booking').href).searchParams.get('no_rooms')).toBe('1');
    expect(a.html()).toContain('Sofitel Legend Old Cataract');
    expect(a.html()).toContain(a.api.t('s9N'));
  });

  test('does not replace a reversed or same-day checkout; correction restores exact links', () => {
    const focused = input('s9-out');
    focused.focus();
    for (const date of ['2099-03-09', '2099-03-10']) {
      edit('s9-out', date);
      expect(input('s9-out')).toBe(focused);
      expect(document.activeElement).toBe(focused);
      expect(focused.value).toBe(date);
      expect(focused.getAttribute('aria-invalid')).toBe('true');
      disabled();
    }
    edit('s9-out', '2099-03-12', 'change');
    expect(focused.getAttribute('aria-invalid')).toBe('false');
    expect(focused.validationMessage).toBe('');
    exactLinks();
  });

  test('moving arrival beyond departure keeps both displayed dates instead of shifting checkout', () => {
    edit('s9-in', '2099-03-20');
    expect(input('s9-out').value).toBe('2099-03-14');
    expect(input('s9-out').min).toBe('2099-03-21');
    disabled();
    edit('s9-out', '2099-03-21');
    exactLinks();
  });

  test.each(['s9-in', 's9-out'])('clearing %s disables links without filling defaults', id => {
    edit(id, '');
    expect(input(id).value).toBe('');
    expect(input(id).getAttribute('aria-invalid')).toBe('true');
    disabled();
    a.api.render();
    expect(input(id).value).toBe('');
    disabled();
  });

  test.each(['', '0', '-1', '17', '2.5', 'NaN', 'Infinity'])('rejects invalid guests %j without clamping', value => {
    edit('s9-g', value);
    expect(input('s9-g').value).toBe(['NaN', 'Infinity'].includes(value) ? '' : value);
    expect(input('s9-g').getAttribute('aria-invalid')).toBe('true');
    disabled();
    edit('s9-g', '16');
    exactLinks();
    edit('s9-g', '1');
    exactLinks();
  });

  test.each(['0', '17', '2.5', '0x10', ' 2 '])('does not substitute invalid initial guests %j', async g => {
    a.api.go('stay', { cin: '2099-03-10', cout: '2099-03-14', g });
    await settle();
    disabled();
  });

  test.each(['2.0', '1e+1'])('valid integer numeric value %s stays exact in the query', g => {
    edit('s9-g', g);
    expect(input('s9-g').value).toBe(g);
    exactLinks();
  });

  test.each(['2100-02-29', '2099-02-30', '2099-04-31', '2099-13-01', '2099-00-10', '0000-01-01', '2099-2-01', 'not-a-date'])('rejects non-calendar ISO date %s at initial render', async date => {
    a.api.go('stay', { cin: date, cout: '2101-01-01', g: 2 });
    await settle();
    expect(input('s9-in').value).toBe('');
    disabled();
  });

  test('accepts a real leap day and crosses month/year boundaries by calendar days', async () => {
    a.api.go('stay', { cin: '2096-02-29', cout: '2096-03-01', g: 4 });
    await settle();
    exactLinks();
    a.api.state().profile.arrive = '2099-12-30';
    a.api.go('stay', {});
    await settle();
    expect(input('s9-out').value).toBe('2100-01-03');
    exactLinks();
  });

  test('uses local today for arrival policy and date minima, not a UTC slice', async () => {
    a.api.state().profile.arrive = '2027-01-20';
    a.api.go('stay', {});
    await settle();
    expect(input('s9-in').value).toBe('2027-01-20');
    expect(input('s9-in').min).toBe('2027-01-20');
    expect(input('s9-out').min).toBe('2027-01-21');
    exactLinks();
    edit('s9-in', '2027-01-19');
    expect(input('s9-in').value).toBe('2027-01-19');
    disabled();
    edit('s9-in', '2027-01-20');
    exactLinks();
    vi.setSystemTime(new Date(2027, 0, 20, 23, 30));
    edit('s9-in', '2027-01-20');
    exactLinks();
  });

  test('past or missing profile arrival gets an initial local +7-day default only', async () => {
    for (const arrive of ['', '2027-01-19', '2027-02-30']) {
      a.api.state().profile.arrive = arrive;
      a.api.go('stay', {});
      await settle();
      expect(input('s9-in').value).toBe('2027-01-27');
      expect(input('s9-out').value).toBe('2027-01-31');
      exactLinks();
    }
  });

  test('city chips retain valid and invalid edits and pressed state', async () => {
    edit('s9-g', '3');
    edit('s9-out', '2099-03-12');
    (document.querySelector('[data-act="e9c"][data-v="luxor"]') as HTMLButtonElement).click();
    await settle();
    expect(document.querySelector('[data-v="luxor"][data-act="e9c"]')!.getAttribute('aria-pressed')).toBe('true');
    expect(input('s9-g').value).toBe('3');
    expect(input('s9-out').value).toBe('2099-03-12');
    exactLinks();
    expect(anchor('s9-airbnb').href).toContain('/Luxor--Egypt/');
    edit('s9-out', '2099-03-09');
    (document.querySelector('[data-act="e9c"][data-v="cairo"]') as HTMLButtonElement).click();
    await settle();
    expect(input('s9-out').value).toBe('2099-03-09');
    expect(input('s9-g').value).toBe('3');
    disabled();
  });

  test('blocks click, middle-click and keyboard activation; rechecks uncommitted edits', () => {
    input('s9-g').value = '17'; // no input/change event yet
    const link = anchor('s9-google');
    const click = new MouseEvent('click', { bubbles: true, cancelable: true });
    expect(link.dispatchEvent(click)).toBe(false);
    disabled();
    for (const event of [new MouseEvent('auxclick', { bubbles: true, cancelable: true, button: 1 }), new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }), new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true })]) {
      expect(link.dispatchEvent(event)).toBe(false);
    }
    edit('s9-g', '2');
    expect(link.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))).toBe(true);
    exactLinks();
  });

  test('rechecks the past-arrival policy when an open page crosses midnight', async () => {
    a.api.go('stay', { cin: '2027-01-20', cout: '2027-01-22', g: 2 });
    await settle();
    exactLinks();
    vi.setSystemTime(new Date(2027, 0, 21, 0, 1));
    expect(anchor('s9-google').dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))).toBe(false);
    expect(input('s9-in').value).toBe('2027-01-20');
    expect(input('s9-in').min).toBe('2027-01-21');
    disabled();
  });
});

describe('Stay local status in all six supported languages', () => {
  test.each(LANGS)('%s announces all validation reasons locally', async lang => {
    const localized = await boot({ lang, profile: base });
    localized.api.go('stay', {});
    await settle();
    expect(status().getAttribute('role')).toBe('status');
    expect(status().getAttribute('aria-live')).toBe('polite');
    const messages: string[] = [];
    edit('s9-in', ''); messages.push(status().textContent!); disabled();
    edit('s9-in', '2027-01-19'); messages.push(status().textContent!); disabled();
    edit('s9-in', '2099-03-10');
    edit('s9-out', '2099-03-09'); messages.push(status().textContent!); disabled();
    edit('s9-out', '2099-03-14');
    edit('s9-g', '2.5'); messages.push(status().textContent!); disabled();
    const markers = { en: ['Choose valid', 'Arrival must', 'Departure must', 'whole number'], ar: ['اختر', 'الوصول', 'المغادرة', 'عددًا صحيحًا'], fr: ['Choisissez', 'L’arrivée', 'Le départ', 'nombre entier'], de: ['Wählen', 'Anreise', 'Abreise', 'ganze Gästezahl'], ru: ['Выберите', 'заезда', 'выезда', 'целое число'], zh: ['有效', '今天', '晚于', '整数'] };
    messages.forEach((message, i) => expect(message).toContain(markers[lang][i]));
    if (lang !== 'en') expect(messages.join(' ')).not.toContain('Choose valid');
    edit('s9-g', '2');
    exactLinks();
  });
});
