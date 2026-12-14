/* Screen "bigtext": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vBig, appendMain, esc, t, topbar } from '../legacy/app.js';
export function install_bigtext_1(){
V.bigtext=()=>topbar(t('bigT'))+`<main class="stack"><textarea id="big-in" rows="3" maxlength="200" dir="auto" placeholder="${t('bigPh')}">${esc(S.bigLast||'')}</textarea><button class="btn" data-act="xBigShow">${t('bigShow')}</button></main>`;
}
export function install_bigtext_2(){
V.bigtext=()=>appendMain(_vBig(),`<button class="btn sec" data-act="xTranslate">${t('trGoogle')}</button>`);
}
