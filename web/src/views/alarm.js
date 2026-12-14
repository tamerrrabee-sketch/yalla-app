/* Screen "alarm": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, ic, t, topbar } from '../legacy/app.js';
export function install_alarm_1(){
V.alarm=()=>topbar(t('alT'))+`<main class="stack"><div class="small muted">${t('alD')}</div><button class="btn" style="background:var(--sos)" data-act="xSiren">${ic('sound','#fff',18)} ${t('alSiren')}</button><button class="btn dark" data-act="xStrobe">${t('alLight')}</button><div class="xs muted">${t('alWarn')}</div></main>`;
}
