/* Screen "g": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { GAR, GG, V, bullets, esc, gGuide, ic, t, tl, topbar, view } from '../legacy/app.js';
export function install_g_1(){
V.g=()=>{const id=view.p.id;if(!gGuide(id))return topbar('')+'<main></main>';return topbar(t(gGuide(id)))+`<main class="stack"><div class="card">${bullets(tl(id+'L'))}</div>${id==='mn'?`<button class="btn sec" data-act="go" data-v="price">${t('shCheck')}</button>`:''}${id==='wm'?`<button class="btn sec" data-act="go" data-v="saferide">${t('srT')}</button>`:''}${id==='ag'?`<button class="btn sec" data-act="go" data-v="explore">${t('exploreT')}</button>`:''}${id==='lp'?`<button class="btn sec" data-act="go" data-v="embassy">${t('ebT')}</button>`:''}</main>`};
}
export function install_g_2(){
V.g=()=>{const id=view.p.id,k=GG[id];if(!k)return topbar('')+'<main></main>';const items=tl(id+'L');const ar=GAR[id];
 const body=ar?`<div class="stack">${ar.map((a,i)=>`<div class="list-item"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:20px;text-align:right">${a}</div><div class="xs muted">${esc(items[i])}</div></div><button class="iconbtn" data-act="say" data-txt="${a}" aria-label="${t('listen')}">${ic('sound','currentColor',16)}</button></div>`).join('')}</div>`:`<div class="card">${bullets(items)}</div>`;
 const link={mn:['price','shCheck'],wm:['saferide','srT'],ag:['explore','exploreT'],lp:['embassy','ebT'],nt:['saferide','srT'],mc:['care','qa_care'],bp:['bargain','bgnT'],tp:['split','splitT']}[id];
 return topbar(t(k))+`<main class="stack">${body}${link?`<button class="btn sec" data-act="go" data-v="${link[0]}">${t(link[1])}</button>`:''}<div class="row noprint" style="gap:8px"><button class="btn sec" style="flex:1" data-act="xPrint">${t('printG')}</button><button class="btn sec" style="flex:1" data-act="xShareGuide">${ic('share','currentColor',16)} ${t('sharePlace')}</button></div></main>`};
}
