/* Screen "explore": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { CITY_KEYS, L, LIVE, PLACES, V, distKm, esc, ic, isOpen, pCard, t, topbar, view } from '../legacy/app.js';
import { visitorCopy as copy } from './visitor-ui.js';
import { ARR8, destCards, themeOf, themeTiles } from './premium8.js'; // Phase 8 premium design
const normalizePlace = value => String(value || '').toLowerCase().normalize('NFKD').replace(/\p{M}/gu, '').replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي');
const desktopFilters = () => matchMedia('(min-width: 1024px)').matches;

// Jan 2027: no invented pharmacy/hospital/ATM cards; a photo banner opens the Nearby tool (live OpenStreetMap results).
const helpNear=()=>`<section class="hn9" aria-labelledby="hn9h"><img src="photos/nileview.webp" alt="" loading="lazy" width="900" height="600"><span class="hn9s" aria-hidden="true"></span><div class="hn9b"><h2 id="hn9h">${t('hn9T')}</h2><p>${t('hn9D')}</p><button class="btn gold sm" data-act="go" data-v="nearby">${ic('pin','currentColor',16)} ${t('hn9Btn')}</button></div><span class="hn9c">${t('hn9Cr')}</span></section>`;
export function install_explore_1(){
 const mq = matchMedia('(min-width: 1024px)');
 mq.addEventListener?.('change', e => {
  const panel=document.querySelector('[data-explore-filters]');
  if(panel && view.name==='explore') panel.open=e.matches || !!view.p.filtersOpen;
 });
 document.addEventListener('toggle', e => {
  if(view.name==='explore' && !desktopFilters() && e.target.matches?.('[data-explore-filters]') && e.target.isConnected) view.p.filtersOpen=e.target.open;
 },true);
V.explore=()=>{const mode=view.p.mode||'list',cat=view.p.cat||'all',acc=!!view.p.acc;const q=normalizePlace(view.p.q).trim().split(/\s+/).filter(Boolean);const TH=view.p.theme?themeOf(view.p.theme):null;const keys=Object.keys(PLACES).filter(k=>(!TH||TH.places.includes(k))&&(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&(!view.p.city||(PLACES[k].city||'cairo')===view.p.city)&&(!view.p.open||isOpen(k))&&(!view.p.free||!PLACES[k].entry)&&q.every(word=>normalizePlace([PLACES[k].en,PLACES[k].ar,L(PLACES[k]),L(PLACES[k].area),t('city_'+(PLACES[k].city||'cairo'))].join(' ')).includes(word)));if(view.p.near&&LIVE.pos)keys.sort((a,b)=>(distKm(a)??1e9)-(distKm(b)??1e9));if(view.p.az)keys.sort((a,b)=>L(PLACES[a]).localeCompare(L(PLACES[b])));
 const anyF=!!(TH||view.p.city||view.p.q||view.p.open||view.p.free||view.p.acc||(view.p.cat&&view.p.cat!=='all')||mode==='map');
 return topbar(t('exploreT'),{noBack:true})+`<main class="ex8">
 <section class="ex8h"><img src="photos/pyramids-hero-s.webp" srcset="photos/pyramids-hero-s.webp 820w, photos/pyramids-hero.webp 1440w" sizes="(min-width:1000px) 70vw, 100vw" alt="" fetchpriority="high" width="1440" height="960"><span class="ex8hs" aria-hidden="true"></span>
  <div class="ex8hb"><p class="ex8k">${t('ex8K')}</p><h2 class="ex8t">${t('d8ExT')}</h2><p class="ex8s">${t('ex8S')}</p>
  <div class="ex8sb">${ic('search','#56636A',20)}<input id="xq" type="search" placeholder="${t('searchPlace')}" value="${esc(view.p.q||'')}" aria-label="${t('searchPlace')}" class="ex8q"></div></div></section>
 ${themeTiles(view.p.theme||'')}
 ${TH?`<div class="ex8th"><div><h2>${t(TH.i)}</h2><p>${t('ex8ThN',{n:keys.length})}</p></div><div class="row" style="gap:8px">${TH.guide?`<button class="btn sm" data-act="go" data-v="story" data-id="${TH.guide}">${t('ex8Guide')} ${ARR8}</button>`:''}<button class="pill" data-act="exp" data-k="theme" data-v="">✕ ${t('exClear')}</button></div></div>`:''}
 <div class="ex8l"><aside class="ex8f" aria-label="${t('ex8F')}"><h2 class="ex8fh">${ic('list','currentColor',18)} ${t('ex8F')}</h2><details data-explore-filters${desktopFilters() || view.p.filtersOpen ? ' open' : ''}><summary>${copy('filter')}</summary>
  <div class="ex8g"><h3>${t('ex8Reg')}</h3><div class="scroll-x" style="margin-top:12px"><button class="pill ${!view.p.city?'on':''}" data-act="exp" data-k="city" data-v="">${t('allCities')}</button>${CITY_KEYS.map(c=>`<button class="pill ${view.p.city===c?'on':''}" data-act="exp" data-k="city" data-v="${c}">${t('city_'+c)}</button>`).join('')}</div></div>
  <div class="ex8g"><h3>${t('ex8Type')}</h3><div class="scroll-x" style="margin-top:10px"><button class="pill ${view.p.near&&LIVE.pos?'on':''}" data-act="nearMe">${ic('pin','currentColor',15)} ${t('nearMe')}</button>${['all','sight','food','useful'].map(c=>`<button class="pill ${cat===c?'on':''}" data-act="exp" data-k="cat" data-v="${c}">${c==='all'?t('all'):t('cat_'+c)}</button>`).join('')}<button class="pill ${acc?'on':''}" data-act="exp" data-k="acc" data-v="${acc?'':'1'}">${t('accessible')}</button>${[['open','openNow'],['free','fFree'],['az','sortAZ']].map(([k,l])=>`<button class="pill ${view.p[k]?'on':''}" data-act="xExp" data-k="${k}">${t(l)}</button>`).join('')}</div></div>
  <button class="ex8map" data-act="exp" data-k="mode" data-v="map"><span><b>${t('ex8MapT')}</b><small>${t('ex8MapS')}</small></span>${ARR8}</button></details></aside>
 <div class="ex8r"><div class="seg"><button class="${mode==='list'?'on':''}" data-act="exp" data-k="mode" data-v="list">${t('list')}</button><button class="${mode==='map'?'on':''}" data-act="exp" data-k="mode" data-v="map">${t('mapV')}</button></div>
 ${anyF?'':`<div class="ex8top">${destCards(4,false).replace('class="dc8"','class="dc8 dc8x"')}</div><h2 class="sec-title ex8all">${t('ex8AllP')}</h2>`}
 ${view.p.loading?`<div class="stack" style="margin-top:12px"><div class="skel"></div><div class="skel"></div><div class="skel"></div></div>`:
 mode==='map'?`<div class="map" id="lmap" style="margin-top:12px" role="img" aria-label="${t('mapNote')}"><svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M48 0 C52 20 46 35 52 50 C58 65 50 80 54 100" stroke="#8EC9D6" stroke-width="5" fill="none"/><path d="M0 70 L100 30 M10 0 L40 100 M60 0 L90 100" stroke="#fff" stroke-width="1.2" fill="none"/></svg>${keys.filter(k=>PLACES[k].x!=null).map(k=>`<button class="pin" style="left:${PLACES[k].x}%;top:${PLACES[k].y}%" data-act="place" data-id="${k}" aria-label="${esc(L(PLACES[k]))}"><span style="background:${PLACES[k].color}"></span></button>`).join('')}<div class="xs" style="position:absolute;bottom:8px;left:8px;background:#fff;padding:4px 8px;border-radius:8px">${t('mapNote')}</div></div>`:''}
 ${!view.p.loading?(keys.length?`<div class="excount"><span>${t('exShow',{n:keys.length})}</span>${(view.p.city||view.p.q||view.p.open||view.p.free||view.p.acc||(view.p.cat&&view.p.cat!=='all'))?`<button class="pill" data-act="xExpClear">✕ ${t('exClear')}</button>`:''}</div><div class="pgrid">${keys.map(k=>pCard(k,{d:1})).join('')}</div>${cat==='all'&&!view.p.q?helpNear():''}`:cat==='useful'?helpNear():`<div class="exempty"><div class="exei">${ic('explore','#fff',34)}</div><div class="b">${t('exNone')}</div><button class="btn sm" data-act="xExpClear">${t('exClear')}</button></div>`):''}</div></div></main>`};
}
