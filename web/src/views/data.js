/* Screen "data": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vData, appendMain, fileSize, t, topbar, view, ic } from '../legacy/app.js';
export function install_data_1(){
V.data=()=>topbar(t('dataT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('dataD')}</div><button class="btn" data-act="xExport">${t('dataExport')}</button><div class="card stack" style="gap:8px"><div class="b small">${t('dataImport')}</div><div class="xs muted">${t('dataWarn')}</div><input id="data-file" type="file" accept="application/json,.json"></div><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button></main>`;
}
export function install_data_2(){
V.data=()=>{let n=0;try{for(const k in localStorage)if(Object.prototype.hasOwnProperty.call(localStorage,k))n+=(localStorage.getItem(k)||'').length*2}catch(_){}
 return appendMain(_vData(),`<div class="xs muted">${t('storage',{n:fileSize(n)})}</div><div class="row wrap" style="gap:8px">${[['journal','clrJournal'],['pnotes','clrNotes'],['spend','clrSpend']].map(([k,l])=>`<button class="pill" data-act="xClr" data-k="${k}" style="${view.p.clr===k?'background:#B91C1C;color:#fff;border-color:#B91C1C':''}">${view.p.clr===k?t('clrSure'):t(l)}</button>`).join('')}</div>
 <div class="card stack" style="gap:8px"><div class="b small ic8">${ic('lock','currentColor',16)} ${t('pinT')}</div><div class="xs muted">${t('pinD')}</div>${S.pinHash?`<div class="small">${t('pinOn')}</div><button class="btn sm sec" data-act="xPinOff">${t('pinOff')}</button>`:`<input id="pin-new" type="password" inputmode="numeric" maxlength="4" pattern="\\d{4}" placeholder="${t('pinNew')}" autocomplete="new-password" style="max-width:200px"><button class="btn sm" data-act="xPinSet">${t('pinSet')}</button>`}</div>`)};
}
