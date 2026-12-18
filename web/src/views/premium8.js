/* Phase 8 premium design (approved references: Homepage, Explore Egypt, Destination Luxor).
   Shared pieces: travel-theme tiles, large destination cards, the honest trust band and the Ask Yalla card with
   the original Yalla mascot (a friendly lantern, "fanous"). Every number shown is real app data; nothing here
   claims reviews, prices, visitor counts or support hours that Yalla does not have. */
import { L, PLACES, S, esc, go, ic, t } from '../legacy/app.js';

/** Travel themes and the real places that belong to each (guide = matching Discover Egypt guide). */
export const THEMES = [
  { k: 'history', i: 'th_history', places: ['pyramids', 'saqqara', 'citadel', 'coptic', 'karnak', 'luxortemple', 'kings', 'hatshepsut', 'philae', 'abusimbel', 'komombo', 'qaitbay'] },
  { k: 'beach', i: 'th_beach', places: ['rasmohammed', 'bluehole'], guide: 'reef' },
  { k: 'cruise', i: 'th_cruise', places: ['felucca', 'nubia', 'philae'], guide: 'cruise' },
  { k: 'adventure', i: 'th_adventure', places: ['stcatherine', 'bluehole', 'rasmohammed'], guide: 'siwa' },
  { k: 'culture', i: 'th_culture', places: ['gem', 'tahrir', 'alexmuseum', 'bibalex', 'azhar', 'coptic', 'nubia', 'sharmmuseum'] },
  { k: 'food', i: 'th_food', places: ['koshary'], guide: 'dishes' },
  { k: 'shopping', i: 'th_shopping', places: ['khan'] },
  { k: 'more', i: 'th_more', places: [] },
];
export const themeOf = k => THEMES.find(x => x.k === k);

/* Line icons for the themes (24 px grid, 2 px stroke), same family as the app icons. */
const TI = {
  th_history: '<path d="M2 20h20M4 20l7-13 7 13M11 7l2 13M15 20l3-6 3 6"/>',
  th_beach: '<path d="M12 21v-9M12 12C9 7 5 7 3 9M12 12c3-5 7-5 9-3M12 12c-1-4-4-7-7-7M12 12c1-4 4-7 7-7M2 21h20"/>',
  th_cruise: '<path d="M3 15h18l-2 4H5zM6 15v-4h12v4M9 11V8h4v3M2 21c2-1 4-1 5 0s3 1 5 0 4-1 5 0 3 1 5 0"/>',
  th_adventure: '<path d="M2 20 9 7l4 7 3-4 6 10zM9 7l2 4-3 1"/>',
  th_culture: '<path d="M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2 10h20M12 3 2 8h20z"/>',
  th_food: '<path d="M7 3v8M5 3v4a2 2 0 0 0 4 0V3M7 11v10M17 3c-2 0-3 3-3 6s1 4 3 4v8"/>',
  th_shopping: '<path d="M5 8h14l-1 13H6zM9 8V6a3 3 0 0 1 6 0v2"/>',
  th_more: '<path d="m12 3 2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/>',
};
export const ARR8 = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
const tico = k => `<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${TI[k]}</svg>`;

/** Row of the 8 travel-theme tiles. `on` = active theme on Explore. */
export function themeTiles(on = '') {
  return `<nav class="th8" aria-label="${t('th8T')}">${THEMES.map(x => `<button class="th8t${on === x.k ? ' on' : ''}" data-act="x8Theme" data-id="${x.k}" ${on === x.k ? 'aria-current="true"' : ''}>${tico(x.i)}<span>${t(x.i)}</span></button>`).join('')}</nav>`;
}

/* Large destination cards (photo, place line, title, one-line mood). Targets are real screens. */
const DEST = [
  { id: 'cairo', act: 'xCity', img: 'pyramids-hero-s', pin: 'city_cairo', title: 'd8_giza', sub: 'd8_gizaS' },
  { id: 'luxor', act: 'xCity', img: 'karnak-hero-s', pin: 'city_luxor', title: 'd8_luxor', sub: 'd8_luxorS' },
  { id: 'sinai', act: 'xCity', img: 'hurghada-hero-s', pin: 'city_sinai', title: 'd8_sea', sub: 'd8_seaS' },
  { id: 'abusimbel', act: 'place', img: 'abusimbel', pin: 'city_aswan', title: 'd8_simbel', sub: 'd8_simbelS' },
  { id: 'aswan', act: 'xCity', img: 'philae-hero-s', pin: 'city_aswan', title: 'd8_aswan', sub: 'd8_aswanS' },
  { id: 'alex', act: 'xCity', img: 'qaitbay-hero-s', pin: 'city_alex', title: 'd8_alex', sub: 'd8_alexS' },
];
export function destCards(n = 6, title = true, skip = '') {
  return `${title ? `<div class="sech d8h"><h2 class="sec-title">${t('d8ExT')}</h2><button class="pill" data-act="nav" data-v="explore">${t('d8All')} →</button></div>` : ''}
  <div class="dc8">${DEST.filter(d => d.id !== skip).slice(0, n).map(d => `<button class="dc8c" data-act="${d.act}" data-id="${d.id}"><img src="photos/${d.img}.webp" alt="" loading="lazy" decoding="async" width="820" height="547"><span class="dc8g" aria-hidden="true"></span>
    <span class="dc8b"><span class="dc8p">${ic('pin', 'currentColor', 14)} ${t(d.pin)}</span><b>${t(d.title)}</b><span class="dc8s">${t(d.sub)}</span></span><span class="dc8a" aria-hidden="true">${ARR8}</span></button>`).join('')}</div>`;
}

/** Trust band: only facts Yalla can stand behind. */
export function trustBand() {
  const items = [['shield', 'tb8a', 'tb8aS'], ['offline', 'tb8b', 'tb8bS'], ['phone', 'tb8c', 'tb8cS'], ['tag', 'tb8d', 'tb8dS']];
  return `<section class="tb8" aria-label="${t('tb8T')}"><ul>${items.map(([i, k, s]) => `<li>${ic(i, '#C99A43', 30)}<span><b>${t(k)}</b><small>${t(s)}</small></span></li>`).join('')}</ul>
  <div class="tb8cta"><img src="photos/own-felucca.webp" alt="" loading="lazy" decoding="async"><button class="btn gold" data-act="go" data-v="planner">${t('h8Plan')} ${ARR8}</button></div></section>`;
}

/* The Yalla mascot: an original friendly lantern (fanous) with a screen face. Drawn in SVG, no image file. */
export const MASCOT = `<svg class="ym8" viewBox="0 0 120 150" role="img" aria-label="${'Yalla'}">
  <defs><linearGradient id="ymG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D58E"/><stop offset="1" stop-color="#B9862F"/></linearGradient>
  <linearGradient id="ymS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C8C84"/><stop offset="1" stop-color="#073F3D"/></linearGradient>
  <radialGradient id="ymL" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#FFE8A8" stop-opacity=".9"/><stop offset="1" stop-color="#FFE8A8" stop-opacity="0"/></radialGradient></defs>
  <circle cx="60" cy="78" r="56" fill="url(#ymL)"/>
  <path d="M60 4a6 6 0 1 1 0 12 6 6 0 0 1 0-12z" fill="none" stroke="url(#ymG)" stroke-width="3"/>
  <path d="M40 34c0-12 9-18 20-18s20 6 20 18z" fill="url(#ymG)"/><path d="M36 34h48v6H36z" fill="#A87A2A"/>
  <path d="M34 40h52l6 14v40l-6 14H34l-6-14V54z" fill="url(#ymG)"/>
  <path d="M38 50h44l4 8v32l-4 8H38l-4-8V58z" fill="url(#ymS)"/>
  <path d="M38 50h44l2 4H36z" fill="#fff" opacity=".18"/>
  <g class="ym8e" fill="#FFE3A3"><rect x="46" y="64" width="9" height="12" rx="4.5"/><rect x="65" y="64" width="9" height="12" rx="4.5"/></g>
  <path d="M50 84q10 8 20 0" fill="none" stroke="#FFE3A3" stroke-width="3" stroke-linecap="round"/>
  <circle cx="44" cy="82" r="3" fill="#F29C7A" opacity=".55"/><circle cx="76" cy="82" r="3" fill="#F29C7A" opacity=".55"/>
  <path d="M40 108h40l-4 10H44z" fill="url(#ymG)"/><path d="M48 118h24v5H48z" fill="#A87A2A"/>
  <g class="ym8w"><path d="M92 70q14-6 16-20" fill="none" stroke="url(#ymG)" stroke-width="5" stroke-linecap="round"/><circle cx="108" cy="48" r="5" fill="url(#ymG)"/></g>
  <path d="M28 70q-10 8-10 20" fill="none" stroke="url(#ymG)" stroke-width="5" stroke-linecap="round"/>
</svg>`;

export function askCard() {
  return `<section class="ask8c" aria-labelledby="ask8c-h"><div class="ask8m">${MASCOT}</div><div class="ask8b">
    <h2 id="ask8c-h">${t('am8T')}</h2><p>${t('am8D')}</p>
    <button class="btn" data-act="go" data-v="ask">${ic('chat', 'currentColor', 18)} ${t('am8Go')}</button></div></section>`;
}

let wired = false;
export function wire8() {
  if (wired || typeof document === 'undefined') return; wired = true;
  document.addEventListener('click', e => {
    const el = e.target && /** @type {any} */ (e.target).closest && /** @type {any} */ (e.target).closest('[data-act="x8Theme"]');
    if (!el) return;
    const k = el.dataset.id;
    if (k === 'more') go('tools', {}); else go('explore', { theme: k });
  });
}
wire8();
export { L, PLACES, S, esc };
