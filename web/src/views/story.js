/* Phase 12: guide screens built around the owner's photos (screen "story": reef, siwa, cruise, dishes; D-042).
   Full-bleed photo header with the title, a dark band of key facts, then the guide on the warm page.
   Every photo shows its credit; illustrations are labelled as illustrations, never as photos of a real scene.
   Facts that change (prices, permits) are not given as numbers; approximate figures say "about". */
import { LSHORT, PLACES, S, V, esc, ic, pCard, t, view } from '../legacy/app.js';
import STORIES from '../data/STORIES.json';

const P = o => (o && (o[S.lang] || o.en)) || '';
const credit = ill => ill ? t('st12Ill') : t('st12Photo');

function hero(st) {
  return `<section class="st12h">
   <img class="st12img" src="photos/${st.photo}.webp" alt="${esc(P(st.photoCap) || P(st.title))}" width="900" height="900" decoding="async">
   <span class="st12g" aria-hidden="true"></span>
   <div class="chtop"><button class="iconbtn glass" data-act="back" aria-label="${t('back')}">${ic('back')}</button><button class="lang glass" data-act="lang">${ic('globe', 'currentColor', 16)} ${LSHORT[S.lang] || 'EN'}</button></div>
   <div class="st12hb"><span class="st12k">${esc(P(st.kicker))}</span><h1 class="st12t">${esc(P(st.title))}</h1>
    <p class="st12cr">${st.photoCap ? esc(P(st.photoCap)) + ' · ' : ''}${credit(st.ill)}</p></div></section>`;
}
function facts(st) {
  if (!st.facts || !st.facts.length) return '';
  return `<dl class="st12f">${st.facts.map(([i, k, v]) => `<div class="st12fi"><dt>${ic(i, 'currentColor', 18)}<span>${esc(P(k))}</span></dt><dd>${esc(P(v))}</dd></div>`).join('')}</dl>`;
}
function sections(st) {
  return (st.sections || []).map(([h, items]) => `<section class="card st12s"><h2 class="st12sh">${esc(P(h))}</h2>
   <ul class="st12l">${items.map(x => `<li>${esc(P(x))}</li>`).join('')}</ul></section>`).join('');
}
function dishes(st) {
  if (!st.dishes) return '';
  return `<section class="st12d" aria-labelledby="st12-dh"><h2 class="st12sh" id="st12-dh">${t('st12Dishes')}</h2>
   <ul class="st12dl">${st.dishes.map(([ar, veg, name, desc]) => `<li class="card st12di">
    <div class="st12dn"><b>${esc(P(name))}</b>${veg === true ? `<span class="tag st12v">${t('st12Veg')}</span>` : ''}</div>
    ${S.lang === 'ar' ? '' : `<div class="st12ar" lang="ar" dir="rtl">${esc(ar)}</div>`}
    <p class="small">${esc(P(desc))}</p></li>`).join('')}</ul>
   ${st.phrases ? `<section class="card st12s"><h2 class="st12sh">${t('st12Say')}</h2>${st.phrases.map(([ar, tr]) => `<div class="st12ph">${S.lang === 'ar' ? '' : `<div class="small">${esc(P(tr))}</div>`}<div class="st12ar" lang="ar" dir="rtl">${esc(ar)}</div></div>`).join('')}</section>` : ''}
   <button class="btn sec" data-act="go" data-v="eat">${ic('food', 'currentColor', 18)} ${t('st12Eat')}</button></section>`;
}
function gallery(st) {
  if (!st.gallery || !st.gallery.length) return '';
  return `<div class="st12gal" role="list" tabindex="0" aria-label="${esc(P(st.title))}">${st.gallery.map(([k, cap]) => `<figure role="listitem" class="st12fig"><img src="photos/${k}.webp" alt="${esc(P(cap))}" loading="lazy" decoding="async" width="900" height="600"><figcaption>${esc(P(cap))} · ${t('st12Photo')}</figcaption></figure>`).join('')}</div>`;
}
function places(st) {
  const ks = (st.places || []).filter(k => PLACES[k]);
  return ks.length ? `<h2 class="st12sh">${t('st12Places')}</h2><div class="pgrid">${ks.map(k => pCard(k)).join('')}</div>` : '';
}

export function install_story_1() {
  V.story = () => {
    const id = STORIES[view.p.id] ? view.p.id : 'reef', st = STORIES[id];
    return `<main class="stack st12">${hero(st)}${facts(st)}
     <p class="st12in">${esc(P(st.intro))}</p>${gallery(st)}${dishes(st)}${sections(st)}${places(st)}</main>`;
  };
}
export const _story = { STORIES, P };
