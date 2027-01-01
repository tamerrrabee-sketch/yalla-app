/* Screen "eat": restaurants by city, meal (breakfast / lunch / dinner) and cuisine.
   Real places come from Google Maps (opened in a new tab with the city, meal and cuisine filled in): Yalla keeps no
   restaurant list of its own, so nothing here pretends to be live. The price table gives dated ranges per person from
   public price guides (December 2026, sources in docs/VISITOR_REQUESTS_2026-12.md). Below it, real well-known places for
   the chosen city (named by Fodor's / Lonely Planet, list checked January 2027) with a map link each; no ratings, prices
   or distances are invented. */
import { CITY_KEYS, L, V, esc, ic, t, topbar, view } from '../legacy/app.js';
import KNOWN from '../data/KNOWN_PLACES.json';
const CITY_EN = { cairo: 'Cairo', luxor: 'Luxor', aswan: 'Aswan', alex: 'Alexandria', sinai: 'Sharm El Sheikh' };
const CUI = { egy: 'Egyptian', lev: 'Syrian Lebanese', sea: 'seafood', asi: 'Asian', ita: 'Italian pizza', int: 'international', veg: 'vegetarian' };
const MEAL = { bf: 'breakfast', lu: 'lunch', di: 'dinner' };
const MEAL_KEY = { bf: 'e9Bf', lu: 'e9Lu', di: 'e9Di' };
// [label key, low EGP, high EGP, usual EGP or 0]
const PRICES = {
  bf: [['e9i_ful', 20, 50, 0]],
  lu: [['e9i_kosh', 30, 80, 0], ['e9i_lunch', 0, 0, 250], ['e9i_fast', 0, 0, 250]],
  di: [['e9i_din', 300, 1250, 500], ['e9i_hot', 0, 0, 380]],
};
const mapsSearch = q => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
const fmt = n => n.toLocaleString('en-US');
export function install_eat_1(){
V.eat=()=>{const p=view.p,c=CITY_KEYS.includes(p.id)?p.id:'cairo',m=MEAL[p.m]?p.m:'lu',k=CUI[p.k]?p.k:'egy';
 const known=KNOWN.eat.filter(x=>x.c===c&&x.m.includes(m));
 const q=`${CUI[k]} restaurant ${MEAL[m]} in ${CITY_EN[c]}, Egypt`;
 const pill=(act,v,on,label)=>`<button class="pill ${on?'on':''}" data-act="${act}" data-v="${v}" aria-pressed="${on}">${label}</button>`;
 return topbar(t('eatT'))+`<main class="stack eat9">
 <section class="card stack" aria-labelledby="e9h"><h2 id="e9h" class="sec-title" style="margin:0">${t('e9Here',{c:t('city_'+c)})}</h2>
  <div class="xs muted">${t('e9City')}</div><div class="row wrap">${CITY_KEYS.map(x=>pill('e9c',x,x===c,t('city_'+x))).join('')}</div>
  <div class="xs muted">${t('e9Meal')}</div><div class="seg" role="group" aria-label="${t('e9Meal')}">${Object.keys(MEAL).map(x=>`<button class="${x===m?'on':''}" data-act="e9m" data-v="${x}" aria-pressed="${x===m}">${t(MEAL_KEY[x])}</button>`).join('')}</div>
  <div class="xs muted">${t('e9Cui')}</div><div class="row wrap">${Object.keys(CUI).map(x=>pill('e9k',x,x===k,t('e9c_'+x))).join('')}</div>
  <a class="btn" id="e9-find" href="${esc(mapsSearch(q))}" target="_blank" rel="noopener">${ic('pin','currentColor',18)} ${t('e9Find',{k:t('e9c_'+k),c:t('city_'+c)})}</a>
  <div class="xs muted">${t('e9FindD')}</div></section>
 <section class="card stack" aria-labelledby="e9p"><h2 id="e9p" class="sec-title" style="margin:0">${t('e9Menu')}: ${t(MEAL_KEY[m])}</h2>
  <ul class="e9menu">${PRICES[m].map(([lk,lo,hi,us])=>`<li><span>${t(lk)}</span><b class="ltr">${lo?`${fmt(lo)}–${fmt(hi)}`:fmt(us)} EGP</b>${lo&&us?`<small>${t('e9Typ',{n:fmt(us)})}</small>`:''}</li>`).join('')}</ul>
  <div class="xs muted">${t('e9MenuD')}</div><div class="xs muted">${t('e9Hotel')}</div></section>
 <section class="stack" aria-labelledby="kp9e"><h2 id="kp9e" class="sec-title" style="margin:4px 0 0">${t('kp9Eat',{c:t('city_'+c)})}</h2>
  <p class="xs muted" style="margin:0">${t('kp9EatD')}</p>
  ${known.length?known.map(x=>`<article class="list-item kp9"><div class="thumb">${ic('food','#fff')}</div><div style="flex:1;min-width:0"><div class="b">${esc(L(x))}</div><div class="xs muted">${esc(L(x.area))} · ${t('e9c_'+x.k)}</div><div class="xs">${x.m.map(mm=>t(MEAL_KEY[mm])).join(' · ')}</div></div><a class="pill" href="${esc(mapsSearch(x.q))}" target="_blank" rel="noopener">${ic('pin','currentColor',16)} ${t('kp9Map')}</a></article>`).join(''):`<div class="card small">${t('kp9None',{c:t('city_'+c)})}</div>`}
  <div class="xs muted">${t('kp9Chk')}</div></section></main>`};
}
