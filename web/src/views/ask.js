/* Screen "ask" (Phase 9): "Ask Yalla", a question box that answers only from the information already in this app.
   It is not an AI model and not a person; the screen says so. Nothing typed here leaves the phone. */
import { L, LIVE, PLACES, RATES, S, V, cityOf, egp, esc, ic, isOpen, ratesInfo, src8, fmtWhen8, t, topbar, view } from '../legacy/app.js';

// Topic words in the six app languages (lower case). The first match wins, so the emergency topic comes first.
const TOPICS = [
  ['sos', ['emergency', 'police', 'ambulance', 'sos', 'danger', 'urgent', 'help me', 'stolen', 'attacked', 'شرطة', 'اسعاف', 'إسعاف', 'طوارئ', 'نجدة', 'خطر', 'urgence', 'polizei', 'notfall', 'krankenwagen', 'полиция', 'скорая', 'экстрен', '报警', '警察', '救护', '紧急']],
  ['care', ['hospital', 'doctor', 'pharmacy', 'clinic', 'medicine', 'sick', 'مستشفى', 'دكتور', 'صيدلية', 'دواء', 'hôpital', 'médecin', 'pharmacie', 'krankenhaus', 'arzt', 'apotheke', 'больниц', 'врач', 'аптек', '医院', '医生', '药']],
  ['visa', ['visa', 'passport', 'تأشيرة', 'فيزا', 'جواز', 'pass', 'виза', 'паспорт', '签证', '护照']],
  ['price', ['taxi', 'uber', 'careem', 'fare', 'how much', 'price', 'bargain', 'haggle', 'tip', 'تاكسي', 'أوبر', 'سعر', 'بكام', 'فصال', 'بقشيش', 'prix', 'pourboire', 'preis', 'trinkgeld', 'такси', 'цена', 'чаевые', '出租', '价格', '小费']],
  ['rates', ['exchange', 'currency', 'dollar', 'euro', 'rate', 'money', 'egp', 'pound', 'صرف', 'دولار', 'يورو', 'عملة', 'فلوس', 'جنيه', 'change', 'devise', 'wechsel', 'währung', 'курс', 'валют', 'доллар', '汇率', '美元', '换钱']],
  ['weather', ['weather', 'hot', 'cold', 'temperature', 'rain', 'طقس', 'حر', 'برد', 'جو', 'météo', 'wetter', 'погода', '天气']],
  ['guide', ['guide', 'tour', 'driver', 'book', 'مرشد', 'جايد', 'سواق', 'حجز', 'réserv', 'führer', 'buchen', 'гид', 'водител', 'брон', '导游', '司机', '预订']],
  ['phrases', ['say', 'arabic', 'phrase', 'translate', 'word', 'أقول', 'عبارة', 'ترجم', 'dire', 'phrase', 'sagen', 'сказать', 'фраз', '怎么说', '阿拉伯语']],
  ['plan', ['plan', 'itinerary', 'day trip', 'what to do', 'خطة', 'برنامج', 'أعمل إيه', 'itinéraire', 'reiseplan', 'маршрут', 'план', '行程', '计划']],
  ['metro', ['metro', 'subway', 'train', 'مترو', 'قطر', 'métro', 'u-bahn', 'метро', '地铁']],
];
const norm = s => String(s || '').toLowerCase().normalize('NFKC').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/(^|\s)ال(?=\S{3})/g, '$1');

function findPlaces(q) {
  const n = norm(q), words = n.split(/[^\p{L}\p{N}]+/u).filter(w => w.length > 3);
  const score = k => {
    const p = PLACES[k], names = [p.en, p.ar, L(p)].map(norm);
    if (names.some(x => x && n.includes(x))) return 100;
    return words.filter(w => names.some(x => x.includes(w))).length;
  };
  return Object.keys(PLACES).map(k => [k, score(k)]).filter(([, s]) => s > 0).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k]) => k);
}
const gmaps = k => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(PLACES[k].en + ', Egypt');

function placeAnswer(k) {
  const p = PLACES[k], o = isOpen(k);
  return `<div class="ask8c"><div class="b">${esc(L(p))}</div><div class="xs muted">${esc(L(p.area))} · ${t('city_' + cityOf(k))}</div>
   <ul class="ask8f">${o != null ? `<li>${ic('clock', 'currentColor', 14)}<span>${t(o ? 'openNow' : 'closedNow')}${p.hours ? ` · <span class="ltr">${esc(p.hours)}</span>` : ''}</span></li>` : (p.hours ? `<li>${ic('clock', 'currentColor', 14)}<span class="ltr">${esc(p.hours)}</span></li>` : '')}
   ${p.entry ? `<li>${ic('ticket', 'currentColor', 14)}<span class="ltr">${egp(p.entry)}</span></li>` : ''}</ul>
   ${src8('guide', esc(t('src8Hours')))}
   <div class="ask8a"><button class="pill" data-act="place" data-id="${k}">${t('ask8Open')}</button><button class="pill" data-act="addAct" data-id="${k}">${ic('plus', 'currentColor', 14)} ${t('ask8Add')}</button><a class="pill" href="${gmaps(k)}" target="_blank" rel="noopener">${ic('star', 'currentColor', 14)} ${t('gmShort')}</a></div></div>`;
}
const goBtn = (v, label) => `<button class="pill" data-act="go" data-v="${v}">${label}</button>`;

function answer(q) {
  const n = norm(q);
  const topic = (TOPICS.find(([, ws]) => ws.some(w => n.includes(norm(w)))) || [])[0];
  if (topic === 'sos') return `<p>${t('ask8Sos')}</p><div class="ask8a"><a class="pill sos8" href="tel:122">${ic('phone', 'currentColor', 14)} 122</a><a class="pill sos8" href="tel:123">${ic('phone', 'currentColor', 14)} 123</a><a class="pill sos8" href="tel:126">${ic('phone', 'currentColor', 14)} 126</a>${goBtn('help', t('helpT'))}</div>`;
  const places = findPlaces(q);
  if (places.length && topic !== 'rates' && topic !== 'visa') return `<p>${t(places.length > 1 ? 'ask8Places' : 'ask8Place')}</p>` + places.map(placeAnswer).join('');
  switch (topic) {
    case 'care': return `<p>${t('ask8Care')}</p><div class="ask8a">${goBtn('care', t('qa_care'))}${goBtn('nearby', t('ask8Near'))}${goBtn('team', t('tc8T'))}</div>`;
    case 'visa': return `<p>${t('ask8Visa')}</p><div class="ask8a">${goBtn('visa', t('qa_visa'))}</div>`;
    case 'price': return `<p>${t('ask8Price')}</p><div class="ask8a">${goBtn('price', t('qa_price'))}${goBtn('bargain', t('ask8Bargain'))}</div>`;
    case 'rates': {
      const ri = ratesInfo(), u = RATES.USD ? (1 / RATES.USD).toFixed(2) : null, e = RATES.EUR ? (1 / RATES.EUR).toFixed(2) : null;
      return `<p>${u ? `<b class="ltr">1 USD = ${u} EGP</b>${e ? ` · <b class="ltr">1 EUR = ${e} EGP</b>` : ''}` : ''}</p>${ri.kind === 'off' ? src8('off', esc(t('src8FxOff'))) : src8(ri.kind, esc(t(ri.kind === 'stale' ? 'src8FxStale' : 'src8Fx', { t: fmtWhen8(ri.pub) })))}<div class="ask8a">${goBtn('rates', t('ask8Rates'))}</div>`;
    }
    case 'weather': return LIVE.temp != null ? `<p>${t('ask8Wx', { c: LIVE.temp, a: LIVE.min ?? '–', b: LIVE.max ?? '–' })}</p>${src8('live', 'Open-Meteo')}` : `<p>${t('src8WxOff')}</p>`;
    case 'guide': return `<p>${t('g8Note')}</p><div class="ask8a">${goBtn('guides', t('findGuide'))}</div>`;
    case 'phrases': return `<p>${t('ask8Phr')}</p><div class="ask8a">${goBtn('phrases', t('ask8PhrBtn'))}</div>`;
    case 'plan': return `<p>${t('ask8Plan')}</p><div class="ask8a">${goBtn('planner', t('h8Plan'))}${goBtn('plans', t('ask8Ready'))}</div>`;
    case 'metro': return `<p>${t('ask8Metro')}</p><div class="ask8a">${goBtn('metro', t('ask8MetroBtn'))}</div>`;
  }
  return `<p>${t('ask8None')}</p><div class="ask8a"><button class="pill" data-act="x8Find" data-q="${esc(q)}">${ic('search', 'currentColor', 14)} ${t('ask8Search')}</button>${goBtn('team', t('tc8T'))}</div>`;
}

export function install_ask_1() {
  V.ask = () => {
    const msgs = view.p.msgs || (view.p.msgs = []);
    const chips = ['ask8Q1', 'ask8Q2', 'ask8Q3', 'ask8Q4', 'ask8Q5'];
    return topbar(t('ask8T')) + `<main class="stack ask8">
     <p class="note8" role="note">${ic('chat', 'currentColor', 20)}<span>${t('ask8D')}</span></p>
     <div class="ask8log" role="log" aria-live="polite" aria-label="${t('ask8T')}">${msgs.length ? msgs.map(m => `<div class="ask8m ${m.me ? 'me' : 'bot'}">${m.me ? esc(m.q) : m.html}</div>`).join('') : `<div class="ask8empty"><div class="b">${t('ask8Try')}</div><div class="ask8a">${chips.map(k => `<button class="pill" data-act="x8Ask" data-q="${esc(t(k))}">${t(k)}</button>`).join('')}</div></div>`}</div>
     <form class="ask8f8" id="ask8-form" role="search"><label class="sr8" for="ask8-q">${t('ask8T')}</label><input id="ask8-q" type="text" autocomplete="off" maxlength="160" placeholder="${t('ask8Ph')}"><button type="submit" class="btn" aria-label="${t('ask8Send')}">${ic('up', 'currentColor', 20)}</button></form></main>`;
  };
  const ask = q => {
    q = String(q || '').trim().slice(0, 160); if (!q) return;
    const msgs = view.p.msgs || (view.p.msgs = []);
    msgs.push({ me: 1, q }, { html: answer(q) }); if (msgs.length > 40) msgs.splice(0, msgs.length - 40);
    window.YallaApp.render ? window.YallaApp.render() : null;
    requestAnimationFrame(() => { const l = document.querySelector('.ask8log'); if (l && l.lastElementChild) l.lastElementChild.scrollIntoView({ block: 'nearest' }); const i = document.getElementById('ask8-q'); if (i) i.focus(); });
  };
  document.addEventListener('submit', e => { if (e.target && e.target.id === 'ask8-form') { e.preventDefault(); const i = document.getElementById('ask8-q'); const q = i ? i.value : ''; if (i) i.value = ''; ask(q); } });
  document.addEventListener('click', e => {
    const el = e.target.closest('[data-act]'); if (!el) return;
    if (el.dataset.act === 'x8Ask') ask(el.dataset.q);
    else if (el.dataset.act === 'x8Find') window.YallaApp.go('explore', { q: el.dataset.q });
  });
}
export const _askAnswer = answer; // for unit tests
