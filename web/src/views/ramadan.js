/* Screen "ramadan": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { LIVE, V, _vRam, appendMain, bullets, daysToRamadan, loadHijri, t, tl, topbar } from '../legacy/app.js';
export function install_ramadan_1(){
V.ramadan=()=>{loadHijri();const H=LIVE.hijri;return topbar(t('rmT'))+`<main class="stack">${H&&H.m===9?`<div class="card"><div class="b">${t('rmNow')}</div>${LIVE.prayer?`<div class="small" style="margin-top:4px">${t('rmIftar',{t:'<b class="ltr">'+LIVE.prayer.Maghrib+'</b>'})}</div>`:''}</div>`:''}<div class="card">${bullets(tl('rmTips'))}</div><div class="xs muted">${t('rmDates')}</div></main>`};
}
export function install_ramadan_2(){
V.ramadan=()=>{const n=daysToRamadan();return appendMain(_vRam(),n>0?`<div class="info">${t('ramIn',{n})}</div>`:'')};
}
