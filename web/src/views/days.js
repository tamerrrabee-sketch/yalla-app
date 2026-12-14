/* Screen "days": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { LOCALE, S, V, ic, t, topbar } from '../legacy/app.js';
export function install_days_1(){
V.days=()=>{const loc=LOCALE[S.lang]||'en-GB',base=new Date(2024,0,7);const wd=[...Array(7)].map((_,i)=>new Date(base.getTime()+i*86400000)),mo=[...Array(12)].map((_,i)=>new Date(2024,i,15));const row=(own,ar)=>`<div class="row between"><span>${own}</span><span class="row" style="gap:8px"><b lang="ar" dir="rtl">${ar}</b><button class="iconbtn" style="width:34px;height:34px" data-act="say" data-txt="${ar}" aria-label="🔊">${ic('sound','currentColor',15)}</button></span></div>`;
 return topbar(t('daysT'))+`<main class="stack"><div class="small muted">${t('daysD')}</div><div class="card stack" style="gap:6px">${wd.map(d=>row(d.toLocaleDateString(loc,{weekday:'long'}),d.toLocaleDateString('ar-EG',{weekday:'long'}))).join('')}</div><div class="card stack" style="gap:6px">${mo.map(d=>row(d.toLocaleDateString(loc,{month:'long'}),d.toLocaleDateString('ar-EG',{month:'long'}))).join('')}</div></main>`};
}
