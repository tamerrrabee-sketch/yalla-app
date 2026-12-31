import { afterEach, describe, expect, test, vi } from 'vitest';
import { boot, settle, LANGS } from './boot';

const fields = ['cr-what', 'cr-when', 'cr-contact', 'cr-visa', 'cr-comp', 'cr-ok'];
const nonUrgent = {
  en: 'non-urgent request', ar: 'طلبًا غير عاجل', fr: 'demande non urgente',
  de: 'nicht dringende Anfrage', ru: 'несрочные запросы', zh: '非紧急请求',
};
const unavailable = {
  en: 'unavailable in this version', ar: 'غير متاحة في هذه النسخة', fr: 'pas disponibles dans cette version',
  de: 'in dieser Version nicht verfügbar', ru: 'недоступны в этой версии', zh: '此版本不提供',
};
const offline = {
  en: 'You are offline', ar: 'أنت غير متصل بالإنترنت', fr: 'Vous êtes hors ligne',
  de: 'Sie sind offline', ru: 'Вы не подключены к интернету', zh: '您处于离线状态',
};
function cloud(enabled = true, saveCare: unknown = vi.fn().mockResolvedValue({ ok: true })) {
  (window as any).YC = { enabled, saveCare };
}
function noCapture() {
  for (const id of fields) expect(document.getElementById(id), id).toBeNull();
  expect(document.querySelector('[data-act="careSend"]')).toBeNull();
}
afterEach(() => { delete (window as any).YC; vi.restoreAllMocks(); });

describe('Care request availability', () => {
  for (const lang of LANGS) {
    test(`${lang}: disabled cloud keeps information but removes request CTAs and personal-data capture`, async () => {
      cloud(false);
      vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(true);
      const a = await boot({ lang });
      for (const screen of ['care', 'careReq']) {
        a.api.go(screen, { i: 0 }); await settle();
        const main = document.querySelector('main')!;
        expect(main.textContent).toContain(nonUrgent[lang]);
        expect(main.textContent).toContain(unavailable[lang]);
        expect(main.textContent).not.toContain(a.api.t('quote24'));
        expect(main.textContent).not.toContain(a.api.t('careD'));
        expect(document.querySelector('[role="status"][data-care-availability="unavailable"]')).not.toBeNull();
        expect(document.querySelector('[data-act="quote"]')).toBeNull();
        expect(main.textContent).toContain(a.m.L(a.m.HOSP[0]));
        noCapture();
      }
      expect(document.querySelector('[data-act="go"][data-v="care"]')).not.toBeNull();
      expect(document.querySelector('[data-v="privacy"]')).not.toBeNull();
    });
    test(`${lang}: configured offline service shows translated reconnection fallback`, async () => {
      const save = vi.fn(); cloud(true, save);
      vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(false);
      const a = await boot({ lang });
      for (const screen of ['care', 'careReq']) {
        a.api.go(screen, { i: 0 }); await settle();
        expect(document.querySelector('main')!.textContent).toContain(nonUrgent[lang]);
        expect(document.querySelector('main')!.textContent).toContain(offline[lang]);
        expect(document.querySelector('[data-care-availability="offline"]')).not.toBeNull();
        expect(document.querySelector('[data-act="quote"]')).toBeNull();
        expect(a.html()).not.toContain(a.api.t('quote24'));
        noCapture();
      }
      expect(save).not.toHaveBeenCalled();
    });
  }

  test('missing cloud or missing submission function does not expose a form', async () => {
    const a = await boot();
    for (const config of [undefined, { enabled: true }, { enabled: true, saveCare: true }]) {
      (window as any).YC = config;
      a.api.go('careReq', { i: 0 }); await settle();
      noCapture();
      expect(document.querySelector('[data-care-availability="unavailable"]')).not.toBeNull();
    }
  });

  test('online/offline browser events update the lazy request view without errors or sending data', async () => {
    const save = vi.fn(); cloud(true, save);
    let online = true;
    vi.spyOn(navigator, 'onLine', 'get').mockImplementation(() => online);
    const errors: unknown[] = [];
    const error = (e: Event) => errors.push(e);
    window.addEventListener('error', error); window.addEventListener('unhandledrejection', error);
    try {
      const a = await boot();
      a.api.go('careReq', { i: 0 }); await settle();
      for (const id of fields) expect(document.getElementById(id), id).not.toBeNull();
      (document.getElementById('cr-contact') as HTMLInputElement).value = 'private@example.com';
      online = false; window.dispatchEvent(new Event('offline')); await settle();
      noCapture();
      expect(a.html()).not.toContain('private@example.com');
      expect(document.querySelector('[data-care-availability="offline"]')).not.toBeNull();
      online = true; window.dispatchEvent(new Event('online')); await settle();
      expect(document.querySelector('[data-act="careSend"]')).not.toBeNull();
      expect((document.getElementById('cr-contact') as HTMLInputElement).value).toBe('');
      expect(errors).toEqual([]);
      expect(save).not.toHaveBeenCalled();
    } finally {
      window.removeEventListener('error', error); window.removeEventListener('unhandledrejection', error);
    }
  });

  test('configured online CTA, exact form selectors and backend payload remain intact; receipt requires confirmation', async () => {
    const save = vi.fn().mockResolvedValueOnce({ ok: false }).mockResolvedValueOnce({ ok: true });
    cloud(true, save);
    vi.spyOn(navigator, 'onLine', 'get').mockReturnValue(true);
    const a = await boot();
    a.api.go('care', {}); await settle();
    expect(document.querySelector('main')!.textContent).toContain(nonUrgent.en);
    expect(a.html()).not.toContain(a.api.t('quote24'));
    (document.querySelector('[data-act="quote"][data-i="0"]') as HTMLButtonElement).click(); await settle();
    for (const id of fields) expect(document.getElementById(id), id).not.toBeNull();
    (document.getElementById('cr-what') as HTMLTextAreaElement).value = 'Non-urgent consultation';
    (document.getElementById('cr-when') as HTMLInputElement).value = 'Next month';
    (document.getElementById('cr-contact') as HTMLInputElement).value = 'test@example.com';
    (document.getElementById('cr-visa') as HTMLInputElement).checked = true;
    (document.getElementById('cr-comp') as HTMLInputElement).checked = true;
    (document.getElementById('cr-ok') as HTMLInputElement).checked = true;
    (document.querySelector('[data-act="careSend"]') as HTMLButtonElement).click(); await settle();
    expect(save).toHaveBeenCalledWith({
      hospital: a.m.HOSP[0].en,
      treatment: 'Non-urgent consultation [Needs medical visa invitation letter] [Companion needs help: hotel, transport, translator]',
      preferred_when: 'Next month', contact: 'test@example.com', language: 'en',
    });
    expect(a.api.state().care.hospital).toBeNull();
    expect(document.querySelector('.toast')?.textContent).toContain(a.api.t('crNotConfirmed'));
    expect(document.querySelector('[data-act="careSend"]')).not.toBeNull();
    (document.querySelector('[data-act="careSend"]') as HTMLButtonElement).click(); await settle();
    expect(save).toHaveBeenCalledTimes(2);
    expect(a.api.state().care.hospital).toBe(0);
    expect(a.api.state().care.step).toBe(1);
    expect(document.querySelector('.toast')?.textContent).toContain(a.api.t('crSent'));
    expect(a.api.t('crSent')).not.toMatch(/24/);
  });
});
