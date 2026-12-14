/* Screen "fakecall": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, esc, t, topbar } from '../legacy/app.js';
export function install_fakecall_1(){
V.fakecall=()=>topbar(t('fcT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('fcD')}</div><label class="f">${t('fcCaller')}<input id="fc-name" maxlength="24" value="${esc(S.fcName||t('fcDefault'))}" autocomplete="off"></label><button class="btn" data-act="xFcNow">${t('fcNow')}</button><button class="btn sec" data-act="xFcLater">${t('fcLater')}</button></main>`;
}
