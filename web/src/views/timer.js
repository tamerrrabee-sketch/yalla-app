/* Screen "timer": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { TM, V, t, topbar } from '../legacy/app.js';
export function install_timer_1(){
V.timer=()=>topbar(t('tmT'))+`<main class="stack" style="text-align:center"><div id="tm-show" class="h-display b ltr" style="font-size:64px">${TM.end?'':'00:00'}</div><div class="row wrap" style="gap:8px;justify-content:center">${[5,10,15,30,60].map(m=>`<button class="pill" data-act="xTimer" data-m="${m}">${m} ${t('tmMin')}</button>`).join('')}</div><button class="btn sec" data-act="xTimerStop">${t('tmStop')}</button></main>`;
}
