/* Screen "stay": find the best hotel price for the visitor's city and dates.
   Google Hotels (lists one hotel from many booking sites, so the cheapest shows), Airbnb and Booking.com open in a new
   tab with the city, dates and guests filled in. Yalla takes no fee and sees no booking; an automatic price finder inside
   Yalla would need a price-data partner and is not claimed. The bundled hotel list stays labelled as sample data. */
import { CITY_KEYS, L, S, V, esc, ic, t, topbar, view } from '../legacy/app.js';
import KNOWN from '../data/KNOWN_PLACES.json';
const mapsQ = q => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
const CITY_EN = { cairo: 'Cairo', luxor: 'Luxor', aswan: 'Aswan', alex: 'Alexandria', sinai: 'Sharm El Sheikh' };
const AIRBNB = { cairo: 'Cairo--Egypt', luxor: 'Luxor--Egypt', aswan: 'Aswan--Egypt', alex: 'Alexandria--Egypt', sinai: 'Sharm-El-Sheikh--Egypt' };
const GUESTS = { solo: 1, couple: 2, family: 4, group: 6 };
// Stay-only messages: leave the shared language packs unchanged.
const STATUS = {
  en: ['Choose valid arrival and departure dates.', 'Arrival must be today or later.', 'Departure must be after arrival.', 'Enter a whole number of guests from 1 to 16.'],
  ar: ['اختر تاريخَي وصول ومغادرة صالحين.', 'يجب أن يكون الوصول اليوم أو بعده.', 'يجب أن تكون المغادرة بعد الوصول.', 'أدخل عددًا صحيحًا للضيوف من 1 إلى 16.'],
  fr: ['Choisissez des dates d’arrivée et de départ valides.', 'L’arrivée doit être aujourd’hui ou plus tard.', 'Le départ doit être après l’arrivée.', 'Saisissez un nombre entier de voyageurs de 1 à 16.'],
  de: ['Wählen Sie gültige Anreise- und Abreisedaten.', 'Die Anreise muss heute oder später sein.', 'Die Abreise muss nach der Anreise liegen.', 'Geben Sie eine ganze Gästezahl von 1 bis 16 ein.'],
  ru: ['Выберите корректные даты заезда и выезда.', 'Дата заезда должна быть сегодня или позже.', 'Дата выезда должна быть позже даты заезда.', 'Введите целое число гостей от 1 до 16.'],
  zh: ['请选择有效的入住和退房日期。', '入住日期必须是今天或之后。', '退房日期必须晚于入住日期。', '请输入 1 至 16 之间的整数人数。'],
};
const iso = d => `${String(d.getFullYear()).padStart(4, '0')}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
function okDate(s) {
  if (typeof s !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const [y, m, d] = s.split('-').map(Number);
  const leap = y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
  return y > 0 && m >= 1 && m <= 12 && d >= 1 && d <= [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];
}
function plusDays(s, days) {
  const [y, m, d] = s.split('-').map(Number), date = new Date();
  date.setHours(12, 0, 0, 0);
  date.setFullYear(y, m - 1, d + days);
  const result = iso(date);
  return okDate(result) ? result : '';
}
function plan() {
  const p = view.p, P = S.profile, today = iso(new Date());
  // Defaults only initialise untouched fields; explicit invalid/empty edits are never replaced.
  if (!Object.hasOwn(p, 'cin')) p.cin = okDate(P.arrive) && P.arrive >= today ? P.arrive : plusDays(today, 7);
  if (!Object.hasOwn(p, 'cout')) p.cout = okDate(p.cin) ? plusDays(p.cin, Math.trunc(Math.max(1, Math.min(30, +P.days || 3)))) : '';
  if (!Object.hasOwn(p, 'g')) p.g = GUESTS[P.who] || 2;
  return { c: CITY_KEYS.includes(p.id) && CITY_EN[p.id] ? p.id : 'cairo', cin: okDate(p.cin) ? p.cin : '', cout: okDate(p.cout) ? p.cout : '', g: String(p.g), today };
}
function validation(pl) {
  const errors = {}, messages = STATUS[S.lang] || STATUS.en;
  if (!okDate(pl.cin)) errors.cin = messages[0];
  else if (pl.cin < pl.today) errors.cin = messages[1];
  if (!okDate(pl.cout)) errors.cout = messages[0];
  else if (okDate(pl.cin) && pl.cout <= pl.cin) errors.cout = messages[2];
  if (!/^-?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?$/.test(pl.g) || !Number.isInteger(Number(pl.g)) || Number(pl.g) < 1 || Number(pl.g) > 16) errors.g = messages[3];
  return { errors, message: [...new Set(Object.values(errors))].join(' ') };
}
function links({ c, cin, cout, g }) {
  const city = CITY_EN[c] + ', Egypt';
  g = encodeURIComponent(g);
  return {
    google: 'https://www.google.com/travel/search?q=' + encodeURIComponent('hotels in ' + city) + '&checkin=' + cin + '&checkout=' + cout + '&adults=' + g,
    airbnb: 'https://www.airbnb.com/s/' + AIRBNB[c] + '/homes?checkin=' + cin + '&checkout=' + cout + '&adults=' + g,
    booking: 'https://www.booking.com/searchresults.html?ss=' + encodeURIComponent(city) + '&checkin=' + cin + '&checkout=' + cout + '&group_adults=' + g + '&no_rooms=1',
  };
}
const FIELDS = { 's9-in': 'cin', 's9-out': 'cout', 's9-g': 'g' };
const LINK_IDS = ['s9-google', 's9-airbnb', 's9-booking'];
const checkoutMin = pl => plusDays(okDate(pl.cin) && pl.cin >= pl.today ? pl.cin : pl.today, 1);
function update() {
  // Read displayed values, including edits that have not yet emitted change. Do not rerender/focus away.
  for (const [id, key] of Object.entries(FIELDS)) {
    const input = document.getElementById(id);
    if (input) view.p[key] = input.value;
  }
  const pl = plan(), { errors, message } = validation(pl), l = message ? null : links(pl);
  for (const [id, key] of Object.entries(FIELDS)) {
    const input = document.getElementById(id);
    if (!input) continue;
    input.setAttribute('aria-invalid', String(!!errors[key]));
    input.setCustomValidity(errors[key] || '');
    if (key === 'cin') input.min = pl.today;
    if (key === 'cout') input.min = checkoutMin(pl);
  }
  const status = document.getElementById('s9-status');
  if (status) status.textContent = message;
  for (const id of LINK_IDS) {
    const a = document.getElementById(id);
    if (!a) continue;
    if (l) a.setAttribute('href', l[id.slice(3)]); else a.removeAttribute('href');
    a.setAttribute('aria-disabled', String(!l));
    a.tabIndex = l ? 0 : -1;
  }
  return !!l;
}
let wired = false;
export function install_stay_1(){
if (!wired) {
  wired = true;
  for (const event of ['input', 'change']) document.addEventListener(event, e => {
    if (view.name === 'stay' && Object.hasOwn(FIELDS, e.target && e.target.id)) update();
  });
  // No href prevents middle-click/context-menu navigation too. Recheck validity/local day on activation.
  for (const event of ['click', 'auxclick', 'keydown']) document.addEventListener(event, e => {
    if (view.name !== 'stay' || (event === 'keydown' && !['Enter', ' '].includes(e.key))) return;
    const a = e.target.closest && e.target.closest('a');
    if (a && LINK_IDS.includes(a.id) && !update()) e.preventDefault();
  }, true);
}
V.stay=()=>{const pl=plan(),{errors,message}=validation(pl),l=message?null:links(pl);
 const attrs = k => `role="link" ${l?`href="${esc(l[k])}"`:''} aria-disabled="${!l}" tabindex="${l?0:-1}" aria-describedby="s9-status" target="_blank" rel="noopener"`;
 const fieldAttrs = k => `required aria-invalid="${!!errors[k]}" aria-describedby="s9-status"`;
 return topbar(t('stayT'))+`<main class="stack stay9"><section class="card stack" aria-labelledby="s9h"><h2 id="s9h" class="sec-title" style="margin:0">${t('s9T')}</h2>
 <p class="small" style="margin:0;line-height:1.5">${t('s9D')}</p>
 <div class="xs muted">${t('e9City')}</div><div class="row wrap">${CITY_KEYS.map(x=>`<button class="pill ${x===pl.c?'on':''}" data-act="e9c" data-v="${x}" aria-pressed="${x===pl.c}">${t('city_'+x)}</button>`).join('')}</div>
 <div class="grid2"><label class="f">${t('s9In')}<input type="date" id="s9-in" min="${pl.today}" value="${esc(pl.cin)}" ${fieldAttrs('cin')}></label><label class="f">${t('s9Out')}<input type="date" id="s9-out" min="${checkoutMin(pl)}" value="${esc(pl.cout)}" ${fieldAttrs('cout')}></label></div>
 <label class="f">${t('s9Guests')}<input type="number" id="s9-g" min="1" max="16" step="1" inputmode="numeric" value="${esc(pl.g)}" ${fieldAttrs('g')}></label>
 <div id="s9-status" class="small" role="status" aria-live="polite" aria-atomic="true">${esc(message)}</div>
 <a class="btn" id="s9-google" ${attrs('google')}>${t('s9G')}</a>
 <div class="r9btns"><a class="btn sec" id="s9-airbnb" ${attrs('airbnb')}>${t('s9A')}</a><a class="btn sec" id="s9-booking" ${attrs('booking')}>${t('s9B')}</a></div>
 <div class="xs muted">${t('s9N')}</div></section>
 <section class="stack" aria-labelledby="kp9s"><h2 id="kp9s" class="sec-title" style="margin:4px 0 0">${t('kp9Stay',{c:t('city_'+pl.c)})}</h2><p class="xs muted" style="margin:0">${t('kp9StayD')}</p>
 ${(()=>{const h=KNOWN.stay.filter(x=>x.c===pl.c);return h.length?h.map(x=>`<article class="list-item kp9"><div class="thumb">${ic('bed','#fff')}</div><div style="flex:1;min-width:0"><div class="b">${esc(L(x))}</div><div class="xs muted">${esc(L(x.area))}</div></div><a class="pill" href="${esc(mapsQ(x.q))}" target="_blank" rel="noopener">${ic('pin','currentColor',16)} ${t('kp9Map')}</a></article>`).join(''):`<div class="card small">${t('kp9StayNone',{c:t('city_'+pl.c)})}</div>`})()}
 <div class="xs muted">${t('kp9Chk')}</div></section></main>`};
}
