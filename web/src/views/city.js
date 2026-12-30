/* Screen "city": destination page. Phase 8 premium design follows the approved "Destination Details — Luxor"
   reference: photo hero with tagline, section tabs, About with highlights, photo gallery, map card, plan panel,
   top attractions, things to do (information only), food, travel tips, visitor ratings note, more destinations.
   Real data only: places, hours and prices come from PLACES*.json; no invented ratings, prices or availability. */
import { CITY_IMG, CITY_KEYS, L, LSHORT, PHOTOS, PLACES, PLANS, S, V, cityOf, cityWx, esc, goldCard, ic, pCard, seasonCard, t, thumbBg, view } from '../legacy/app.js';
import D8 from '../data/DEST8.json';
import { ARR8, destCards } from './premium8.js';

const LL = o => (o && (o[S.lang] || o.en)) || '';
const SEC = [['over', 'cd8Over'], ['top', 'cd8Top'], ['do', 'cd8Do'], ['food', 'cd8Food'], ['tips', 'cd8Tips'], ['map', 'cd8Map']];

function gallery(c, ks) {
  const extra = c === 'luxor' ? ['luxorsunset', 'balloons', 'memnon'] : [];
  const pics = [...extra, ...ks.filter(k => PHOTOS[k])].slice(0, 10);
  if (!pics.length) return '';
  const alt = k => PLACES[k] ? L(PLACES[k]) : LL((D8.exp.find(x => x.img === k) || {}).n) || t('city_' + c);
  return `<section class="cd8g" aria-labelledby="cd8-gal"><h2 id="cd8-gal" class="sr-only">${t('cd8Gal')}</h2>
   <div class="cd8gs" tabindex="0" aria-label="${t('cd8Gal')}">${pics.map(k => `<figure><img src="photos/${k}.webp" alt="${esc(alt(k))}" loading="lazy" decoding="async" width="900" height="600"><figcaption>${ic('pin', 'currentColor', 14)} ${esc(alt(k))}</figcaption></figure>`).join('')}</div>
   <div class="cd8gc"><button class="cd8gb" data-act="cd8Gal" data-id="-1" aria-label="${t('cd8Prev')}">${ARR8}</button><span class="cd8gn ltr" aria-live="polite">1 / ${pics.length}</span><button class="cd8gb" data-act="cd8Gal" data-id="1" aria-label="${t('cd8Next')}">${ARR8}</button></div></section>`;
}

export function install_city_1() {
  V.city = () => {
    const c = CITY_KEYS.includes(view.p.id) ? view.p.id : 'cairo';
    const ks = Object.keys(PLACES).filter(k => cityOf(k) === c).sort((a, b) => (PHOTOS[b] ? 1 : 0) - (PHOTOS[a] ? 1 : 0));
    const sights = ks.filter(k => PLACES[k].cat === 'sight');
    const w = cityWx(c), d = D8.dest[c] || {}, name = t('city_' + c);
    const pl = Object.keys(PLANS).filter(k => { const f = PLANS[k][0] && PLANS[k][0][0]; return f && PLACES[f[0]] && cityOf(f[0]) === c; });
    const img = d.img || CITY_IMG[c];
    const exp = c === 'luxor' ? D8.exp : [];
    return `<main class="stack cd8">
 <section class="cd8h"><img src="photos/${img}-s.webp" srcset="photos/${img}-s.webp 820w, photos/${img}.webp 1440w" sizes="(min-width:1000px) 75vw, 100vw" alt="" fetchpriority="high" width="1440" height="960"><span class="cd8hs" aria-hidden="true"></span>
  <div class="cd8ht"><button class="iconbtn glass" data-act="back" aria-label="${t('back')}">${ic('back')}</button><button class="lang glass" data-act="lang">${ic('globe', 'currentColor', 16)} ${LSHORT[S.lang] || 'EN'}</button></div>
  <div class="cd8hb">${d.kick ? `<p class="cd8k">${esc(LL(d.kick))}</p>` : ''}<h1 class="cd8t">${name}</h1>${d.tag ? `<p class="cd8tag">${esc(LL(d.tag))}</p>` : ''}
   <ul class="cd8meta"><li>${ic('pin', 'currentColor', 16)} ${esc(LL(d.reg) || name)}</li><li><b>${sights.length}</b>&nbsp;${t('wPlaces')}</li>${d.stay ? `<li>${ic('cal', 'currentColor', 16)} <span class="ltr-n">${t('cd8Stay', { d: d.stay })}</span></li>` : ''}${w.t != null ? `<li>${ic('sun', 'currentColor', 16)} <span class="ltr">${w.t}°C</span></li>` : ''}</ul>
   <div class="cd8act"><button class="btn gold" data-act="go" data-v="planner">${ic('cal', 'currentColor', 18)} ${t('cd8Plan')}</button><button class="btn cd8ghost" data-act="xCityMap" data-id="${c}">${ic('map', 'currentColor', 18)} ${t('cd8MapT')}</button></div></div></section>
 <nav class="cd8tabs" aria-label="${esc(name)}">${SEC.filter(([k]) => k !== 'do' || exp.length).map(([k, lab], i) => `<button class="${i === 0 ? 'on' : ''}" data-act="cd8Tab" data-id="${k}">${t(lab)}</button>`).join('')}</nav>
 <div class="cd8grid">
  <section id="cd8-over" class="cd8about"><h2>${t('cd8About', { c: name })}</h2>${d.about ? `<p>${esc(LL(d.about))}</p>` : ''}
   <div class="cd8hl">${sights.slice(0, 6).map(k => `<button data-act="place" data-id="${k}"><span class="cd8hi" style="${thumbBg(k, PLACES[k].color, 1)}"></span><span>${esc(L(PLACES[k]))}</span></button>`).join('')}</div></section>
  ${gallery(c, ks)}
  <aside class="cd8side">
   <button id="cd8-map" class="cd8map" data-act="xCityMap" data-id="${c}"><span><b>${t('cd8MapT')}</b><small>${t('nPlaces', { n: ks.length })}</small></span>${ARR8}</button>
   <section class="cd8plan"><h2>${t('cd8Plan')}</h2><p>${t('cd8PlanD')}</p><button class="btn gold" data-act="nav" data-v="trip">${ic('cal', 'currentColor', 18)} ${t('mytrip')}</button>${pl.length ? `<button class="btn cd8ghost" data-act="go" data-v="plans">${t('plT')}</button>` : ''}</section>
  </aside></div>
 ${seasonCard(c)}${goldCard(c)}
 <section id="cd8-top"><div class="sech"><h2 class="sec-title">${t('cd8Top')}</h2><button class="pill" data-act="xCityExp" data-id="${c}">${t('exploreCity', { c: name })} →</button></div><div class="pgrid">${ks.map(k => pCard(k)).join('')}</div></section>
 ${exp.length ? `<section id="cd8-do"><h2 class="sec-title">${t('cd8Do')}</h2><p class="small muted">${t('cd8DoN')}</p><div class="cd8exp">${exp.map(x => `<article class="cd8x"><img src="photos/${x.img}.webp" alt="" loading="lazy" decoding="async" width="900" height="600"><div><h3>${esc(LL(x.n))}</h3><p>${esc(LL(x.d))}</p>${PLACES[x.k] ? `<button class="pill" data-act="place" data-id="${x.k}">${t('cd8Open')} →</button>` : ''}</div></article>`).join('')}</div></section>` : ''}
 <section id="cd8-food" class="cd8food"><div><h2 class="sec-title">${t('cd8Food')}</h2><p>${t('cd8FoodD')}</p><button class="btn sm" data-act="go" data-v="story" data-id="dishes">${t('ex8Guide')} ${ARR8}</button><button class="btn sm sec" data-act="go" data-v="eat" data-id="${c}">${t('e9Here', { c: name })} ${ARR8}</button></div><img src="photos/own-dishes.webp" alt="" loading="lazy" decoding="async"></section>
 ${c === 'luxor' ? `<section id="cd8-tips" class="cd8tips"><h2 class="sec-title">${t('cd8Tips')}</h2><ul>${D8.tips.map(x => `<li>${ic('bulb', '#8C6620', 20)}<span>${esc(LL(x))}</span></li>`).join('')}</ul></section>` : `<span id="cd8-tips"></span>`}
 <section class="cd8rev"><h2 class="sec-title">${t('cd8Rev')}</h2><p class="small">${t('cd8RevD')}</p></section>
 ${pl.length ? `<div class="sec-title">${t('plT')}</div><div class="stack">${pl.map(k => `<button class="list-item" data-act="go" data-v="plans"><div class="thumb" style="${thumbBg(PLANS[k][0][0][0], '#055C66', 1)}">${ic('cal', '#fff')}</div><div style="flex:1"><div class="b">${t(k)}</div><div class="xs muted">${t('nStops', { n: PLANS[k].flat().length })}</div></div></button>`).join('')}</div>` : ''}
 <section class="cd8more"><h2 class="sec-title">${t('cd8More')}</h2>${destCards(6, false, c)}</section>
</main>`;
  };
  if (install_city_1.w) return; install_city_1.w = 1;
  document.addEventListener('click', e => {
    const el = e.target && /** @type {any} */ (e.target).closest && /** @type {any} */ (e.target).closest('[data-act^="cd8"]');
    if (!el || view.name !== 'city') return;
    if (el.dataset.act === 'cd8Tab') {
      const k = el.dataset.id, tg = document.getElementById(k === 'map' ? 'cd8-map' : 'cd8-' + k);
      document.querySelectorAll('.cd8tabs button').forEach(b => b.classList.toggle('on', b === el));
      if (tg) tg.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    } else if (el.dataset.act === 'cd8Gal') {
      const s = document.querySelector('.cd8gs'); if (!s) return;
      const dir = (+el.dataset.id) * (document.documentElement.dir === 'rtl' ? -1 : 1);
      s.scrollBy({ left: dir * s.clientWidth, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    }
  });
  document.addEventListener('scroll', e => {
    const s = /** @type {any} */ (e.target);
    if (!s || !s.classList || !s.classList.contains('cd8gs')) return;
    const n = s.children.length, i = Math.min(n, Math.round(Math.abs(s.scrollLeft) / Math.max(1, s.clientWidth)) + 1), lab = document.querySelector('.cd8gn');
    if (lab) lab.textContent = `${i} / ${n}`;
  }, true);
}
