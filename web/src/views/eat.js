/* Screen "eat": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { FOOD, L, V, demoTag, ic, t, topbar, view } from '../legacy/app.js';
export function install_eat_1(){
V.eat=()=>{const f=view.p.f||'';const list=FOOD.filter(x=>!f||(f==='halal'&&x.halal)||(f==='veg'&&x.veg)||(f==='budget'&&x.price==='$'));return topbar(t('eatT'))+`<main class="stack"><div class="row wrap">${[['budget','filterBudget'],['halal','halal'],['veg','veg']].map(([k,l])=>`<button class="pill ${f===k?'on':''}" data-act="ef" data-v="${f===k?'':k}">${t(l)}</button>`).join('')}${demoTag()}</div>
 ${list.map(x=>`<div class="list-item"><div class="thumb" style="background:${x.c}">${ic('food','#fff')}</div><div style="flex:1"><div class="b">${L(x)}</div><div class="xs muted">${L(x.type)} · <span class="ltr">${x.km} km</span> ${t('dist')}</div><div class="xs">★ ${x.r} · ${x.price}${x.halal?' · '+t('halal'):''}${x.veg?' · '+t('veg'):''}</div></div></div>`).join('')||`<div class="card empty">—</div>`}</main>`};
}
