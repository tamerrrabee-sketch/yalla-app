// Ask Yalla answers only from app data: emergencies first, places with hours/fees, honest "no answer" otherwise.
import { beforeAll, describe, expect, test, vi } from 'vitest';
import { boot, settle, type App } from './boot';

let a: App, answer: (q: string) => string, topic: (q: string) => string | undefined;
beforeAll(async () => {
  a = await boot({ lang: 'en' });
  a.api.go('ask', {}); await settle();
  const m = await import('../src/views/ask.js'); answer = m._askAnswer; topic = m._askTopic as unknown as (q: string) => string | undefined;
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

  // retest H8A
  const setLang = async (l: string) => { a.api.state().lang = l; await settle(); };
  test('greetings get a friendly, useful start in all six languages, with next actions and the staff note', async () => {
    const G: Record<string, string[]> = {
      en: ['hi', 'Hi!', 'HELLO', 'hey there', 'Good morning', 'hello Yalla', 'hi.'],
      ar: ['مرحبا', 'أهلاً', 'السلام عليكم', 'صباح الخير', 'اهلا وسهلا'],
      fr: ['bonjour', 'Salut !', 'Bonsoir'],
      de: ['Hallo', 'guten Tag', 'Moin!'],
      ru: ['Привет', 'здравствуйте!', 'Добрый день'],
      zh: ['你好', '您好！', '嗨', '大家好'],
    };
    for (const [l, qs] of Object.entries(G)) {
      await setLang(l);
      for (const q of qs) {
        const h = answer(q);
        expect(h, `${l} ${q}`).toContain(a.api.t('ask9Hi'));
        expect(h, `${l} ${q}`).not.toContain(a.api.t('ask8None'));
        for (const v of ['explore', 'transit', 'planner']) expect(h, `${l} ${q}`).toContain(`data-v="${v}"`);
        expect(h, `${l} ${q}`).toContain(a.api.t('ask9Who'));
        expect(h, `${l} ${q}`).toContain(a.api.t('ask9Staff'));
        expect(h, `${l} ${q}`).not.toContain('tel:');
      }
    }
    await setLang('en');
  });
  test('a greeting before a question answers the question; thanks get a reply', () => {
    expect(answer('hi, is Karnak open now?')).toContain('data-id="karnak"');
    expect(answer('hello police!')).toContain('href="tel:122"');
    expect(answer('你好，地铁')).toContain('data-v="metro"');
    expect(answer('thanks!')).toContain(a.api.t('ask9Thx'));
  });
  test('train is not rain: train questions get rail guidance, never weather, a fare or a booking', async () => {
    for (const [l, q] of [['en', 'Can I book a train ticket?'], ['en', 'How much is the train to Luxor?'], ['en', 'TRAIN fare???'], ['ar', 'ممكن أحجز تذكرة قطار؟'], ['ar', 'بالقطار لأسوان'], ['fr', 'Puis-je réserver un billet de train ?'], ['de', 'Kann ich ein Zugticket buchen? Zug nach Luxor'], ['ru', 'Можно купить билет на поезд?'], ['zh', '可以订火车票吗']] as const) {
      await setLang(l);
      const h = answer(q);
      expect(topic(q), `${l} ${q}`).toBe('rail');
      expect(h, `${l} ${q}`).toContain(a.api.t('ask9Train'));
      expect(h, `${l} ${q}`).not.toContain(a.api.t('src8WxOff'));
      expect(h, `${l} ${q}`).not.toContain('data-act="checkout"');
      expect(h.replace(/<[^>]+>/g, ''), `${l} ${q}`).not.toMatch(/EGP|ج\.م|£|\d+\s?(EGP|LE)/);
    }
    await setLang('en');
  });
  test('whole-word matching: hotel is not hot, tipsy words and plan names do not misfire', () => {
    expect(topic('Is it going to rain tomorrow?')).toBe('weather');
    expect(topic('Is it hot in Aswan?')).toBe('weather');
    expect(topic('Where is my hotel?')).toBe('stay');
    expect(topic('Strain my back')).toBeUndefined();
    expect(topic('Is the metro open?')).toBe('metro');
    expect(topic('天气怎么样')).toBe('weather');
    expect(topic('Погода в Луксоре')).toBe('weather');
  });
  test('mixed travel and safety: emergency comes first and the call stays a link the person taps', () => {
    for (const q of ['My passport was stolen on the train', 'train ambulance', 'في القطار اتسرقت', '火车上被偷了，报警']) {
      const h = answer(q);
      expect(h, q).toContain('href="tel:122"');
      expect(h, q).not.toContain(a.api.t('ask9Train'));
    }
    expect(answer('police')).not.toMatch(/location\.href|window\.open|autoplay/);
  });
  test('Chinese and Arabic without spaces or with attached words still match places and topics', async () => {
    expect(topic('请问汇率是多少')).toBe('rates');
    expect(topic('وبالمترو')).toBe('metro');
    await setLang('fr'); expect(topic('Quel temps fait-il ? météo')).toBe('weather'); await setLang('en');
  });
  test('unsupported questions keep the honest fallback with search and the team (not a promise)', () => {
    const h = answer('What is the meaning of life?');
    expect(h).toContain(a.api.t('ask8None'));
    expect(h).toContain('data-act="x8Find"');
    expect(h).toContain('data-v="team"');
  });

  const localized = [
    { lang: 'en', greeting: 'Hello', eat: ['Where can I eat?', 'Find restaurants near Karnak', 'How much is dinner?'], stay: ['Where to stay?', 'Can I book a hotel near the pyramids?', 'Hotel prices'], urgent: 'urgent', eatCopy: 'Well-known places are listed for each city.', stayCopy: 'Yalla does not book hotels' },
    { lang: 'ar', greeting: 'أهلاً', eat: ['فين مطاعم كويسة؟', 'عايز آكل', 'بكام الغداء؟', 'بالمطعم'], stay: ['عايز فندق', 'ممكن أحجز إقامة؟', 'أسعار الفنادق', 'بالفندق'], urgent: 'طوارئ', eatCopy: 'ستجد أماكن معروفة لكل مدينة.', stayCopy: 'يلا لا تحجز الفنادق' },
    { lang: 'fr', greeting: 'Bonjour', eat: ['Où manger ?', 'Des restaurants à Louxor', 'Combien coûte le dîner ?'], stay: ['Où dormir ?', 'Réserver un hôtel', 'Prix des hébergements'], urgent: 'urgence', eatCopy: 'Des adresses connues sont listées pour chaque ville.', stayCopy: 'Yalla ne réserve pas d’hôtels' },
    { lang: 'de', greeting: 'Hallo', eat: ['Wo kann ich essen?', 'Restaurants in Kairo', 'Wie viel kostet das Frühstück?'], stay: ['Eine Unterkunft finden', 'Ein Hotel buchen', 'Hotelpreise'], urgent: 'Notfall', eatCopy: 'Für jede Stadt sind bekannte Lokale aufgeführt.', stayCopy: 'Yalla bucht keine Hotels' },
    { lang: 'ru', greeting: 'Привет', eat: ['Где поесть?', 'Найти рестораны', 'Сколько стоит ужин?'], stay: ['Где остановиться?', 'Можно забронировать отель?', 'Цены гостиниц'], urgent: 'помогите', eatCopy: 'Для каждого города указаны известные места.', stayCopy: 'Yalla не бронирует отели' },
    { lang: 'zh', greeting: '你好', eat: ['哪里可以吃饭', '找餐厅', '晚餐多少钱'], stay: ['住哪里', '可以预订酒店吗', '住宿价格'], urgent: '紧急', eatCopy: '每个城市都列出了知名餐厅。', stayCopy: 'Yalla 不预订酒店' },
  ];
  test.each(localized)('$lang: dining and lodging replies are localized, honest internal links', async row => {
    await setLang(row.lang);
    try {
      for (const [route, qs, copy] of [['eat', row.eat, row.eatCopy], ['stay', row.stay, row.stayCopy]] as const) {
        for (const q of qs) {
          expect(topic(q), q).toBe(route);
          const h = answer(q);
          expect(h, q).toContain(`data-act="go" data-v="${route}"`);
          expect(h, q).toContain(a.api.t(route === 'eat' ? 'eatT' : 'stayT'));
          expect(h, q).toContain(copy);
          expect(h, q).toContain(a.api.t('ask9Who'));
          expect(h, q).not.toContain(a.api.t('ask8None'));
          expect(h, q).not.toMatch(/href=|data-act="checkout"|data-v="guides"|data-v="price"/);
        }
      }
    } finally { await setLang('en'); }
  });
  test.each(localized)('$lang: greetings do not hide dining/lodging questions or urgent calls', async row => {
    await setLang(row.lang);
    try {
      expect(answer(row.greeting)).toContain(a.api.t('ask9Hi'));
      for (const [route, q] of [['eat', row.eat[0]], ['stay', row.stay[0]]] as const) {
        expect(answer(`${row.greeting}, ${q}`)).toContain(`data-v="${route}"`);
        const urgentQ = `${row.greeting}, ${q} ${row.urgent}`;
        expect(topic(urgentQ)).toBe('sos');
        const h = answer(urgentQ);
        expect(h).toContain('href="tel:122"');
        expect(h).toContain('href="tel:123"');
        expect(h).not.toContain(`data-v="${route}"`);
      }
      // Emergency recognition remains independent of the app's selected language.
      await setLang('en');
      expect(answer(`${row.stay[0]} ${row.urgent}`)).toContain('href="tel:122"');
    } finally { await setLang('en'); }
  });
  test('new words respect boundaries and leave other topics unchanged', () => {
    expect(topic('Restaurants')).toBe('eat');
    expect(topic('Stay')).toBe('stay');
    for (const q of ['defeat', 'cheating', 'foodie', 'nonhotel', 'ghostel', 'staycation']) {
      expect(topic(q), q).toBeUndefined();
    }
    for (const [q, expected] of [
      ['weather at my hotel', 'weather'], ['exchange currency at a hotel', 'rates'],
      ['hospital near a restaurant', 'care'], ['visa for a hotel stay', 'visa'],
      ['train to a hotel', 'rail'], ['metro near a restaurant', 'metro'],
      ['translate restaurant into Arabic', 'phrases'], ['plan a day trip with lunch', 'plan'],
      ['taxi fare', 'price'], ['book a guide', 'guide'],
    ]) expect(topic(q), q).toBe(expected);
  });
  test.each(['eat', 'stay'])('%s: the reply action opens the existing destination screen', async route => {
    a.api.go('ask', {}); await settle();
    const log = document.querySelector('.ask8log')!;
    log.insertAdjacentHTML('beforeend', answer(route === 'eat' ? 'Find restaurants' : 'Find hotels'));
    (log.querySelector(`[data-act="go"][data-v="${route}"]`) as HTMLButtonElement).click();
    await settle();
    expect(document.querySelector(`main.${route}9`)).not.toBeNull();
    expect(document.getElementById(route === 'eat' ? 'e9-find' : 's9-google')).not.toBeNull();
    a.api.go('ask', {}); await settle();
  });
  test('answering and submitting new topics sends no request and keeps input on the phone', async () => {
    a.api.go('ask', {}); await settle();
    const calls = vi.mocked(fetch).mock.calls.length;
    for (const q of ['restaurant prices', 'book a hotel']) {
      answer(q);
      const input = document.getElementById('ask8-q') as HTMLInputElement;
      input.value = q;
      document.getElementById('ask8-form')!.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
      await settle();
      expect(input.value).toBe('');
      expect(document.querySelector('.ask8log')!.textContent).toContain(q);
    }
    expect(vi.mocked(fetch).mock.calls.length).toBe(calls);
    expect(document.querySelectorAll('.ask8log .ask8m')).toHaveLength(4);
  });
});
