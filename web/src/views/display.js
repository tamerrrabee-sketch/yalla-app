/* Screen "display": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vDisp, appendMain, t, tl, topbar } from '../legacy/app.js';
export function install_display_1(){
V.display=()=>topbar(t('dispT'))+`<main class="stack">${[['hc','dispHC'],['rm','dispRM'],['er','dispER']].map(([k,l])=>`<label class="check"><input type="checkbox" data-xdisp="${k}" ${S[k]?'checked':''}> <span>${t(l)}</span></label>`).join('')}<button class="btn sec" data-act="go" data-v="settings">${t('settings')}</button></main>`;
}
export function install_display_2(){
V.display=()=>appendMain(_vDisp(),`<label class="check"><input type="checkbox" data-xdisp6="autoDark" ${S.autoDark?'checked':''}> <span>${t('autoDark')}</span></label><label class="check"><input type="checkbox" data-xdisp6="sp" ${S.sp?'checked':''}> <span>${t('spacing')}</span></label><label class="check"><input type="checkbox" data-xdisp6="haptic" ${S.haptic?'checked':''}> <span>${t('haptic')}</span></label><label class="f">${t('accent')}<select id="accent">${tl('accentL').map((a,i)=>`<option value="${i}" ${(S.accent||0)===i?'selected':''}>${a}</option>`).join('')}</select></label>`);
}
