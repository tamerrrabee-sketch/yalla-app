/* Screen "planner": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { CITY_IMG, CITY_KEYS, L, PHOTOS, PLACES, S, V, cityOf, esc, ic, t, topbar, view } from '../legacy/app.js';
export function install_planner_1(){
V.planner=()=>{const p=view.p;if(!p.days)p.days=Math.min(10,Math.max(1,+S.profile.days||4));if(!p.cities)p.cities=['cairo','luxor','aswan'];if(!p.pace)p.pace='bal';
 const head=`<section class="sphero"><span class="spglow"></span><div class="spi">${ic('spark','#fff',30)}</div><h2 class="h-display">${t('spT')}</h2><div class="small" style="opacity:.92;line-height:1.5">${t('spD')}</div></section>`;
 if(p.st==='busy')return topbar(t('spT'))+`<main class="stack">${head}<div class="orbit"><span></span><span></span><span></span><b>${t('spBuilding')}</b></div></main>`;
 if(p.st==='done'){const R=p.res||[],n=R.flat().length;let prev='';
  return topbar(t('spT'))+`<main class="stack"><section class="sphero done"><span class="spglow"></span><div class="spi">✓</div><h2 class="h-display">${t('spReady')}</h2><div class="hxstats"><span><b>${t('spDaysN',{n:R.length})}</b></span><span>${t('nStops',{n})}</span></div></section>
  ${R.map((d,i)=>{const c=d[0]?cityOf(d[0].id):prev,mv=i>0&&c!==prev;prev=c;return `<div class="spday"><div class="spdh" style="background-image:url(photos/${(d.find(x=>PHOTOS[x.id])||{id:CITY_IMG[c]||'pyramids'}).id}.webp)"><span class="pgrad"></span><div class="pover"><span class="hxchip sm">${t('city_'+c)}</span><div class="pn">${t('day',{n:i+1})}</div>${mv?`<div class="pa">✈ ${t('spTravel',{c:t('city_'+c)})}</div>`:''}</div></div><ol class="tl" style="padding:10px 14px 12px">${d.map(a=>`<li><span class="ltr tm">${a.time}</span><span>${esc(L(PLACES[a.id]))}</span></li>`).join('')}</ol></div>`}).join('')}
  <button class="btn gold" data-act="xSpLoad">${p.sure?t('plSure'):t('plLoad')}</button><button class="btn sec" data-act="xSpEdit">${t('spAgain')}</button></main>`}
 return topbar(t('spT'))+`<main class="stack">${head}
 <div class="spq"><div class="b">${t('spDays')}</div><div class="spdays"><b id="sp-dn" class="ltr">${p.days}</b><input id="sp-days" type="range" min="1" max="10" value="${p.days}" aria-label="${t('spDays')}"></div></div>
 <div class="spq"><div class="b">${t('spCities')}</div><div class="spcities">${CITY_KEYS.map(c=>`<button class="spc${p.cities.includes(c)?' on':''}" data-act="xSpCity" data-id="${c}" aria-pressed="${p.cities.includes(c)}"><img src="photos/${CITY_IMG[c]}-t.webp" alt=""><span class="pgrad"></span><span class="spcn">${t('city_'+c)}</span><span class="spck">✓</span></button>`).join('')}</div></div>
 <div class="spq"><div class="b">${t('spPace')}</div><div class="sppace">${[['relax','🐢','pcRelax'],['bal','⚖️','pcBal'],['full','⚡','pcFull']].map(([k,e,l])=>`<button class="${p.pace===k?'on':''}" data-act="xSpPace" data-k="${k}"><span style="font-size:22px">${e}</span>${t(l)}</button>`).join('')}</div></div>
 <button class="btn gold" data-act="xSpBuild">${ic('spark','#1E1406',18)} ${t('spBuild')}</button></main>`};
}
