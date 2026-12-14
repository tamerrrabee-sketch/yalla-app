/* Screen "transit": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_transit_1(){
V.transit=()=>topbar(t('gaT'))+`<main class="stack"><div class="card"><div class="b small">${t('gaAir')}</div>${bullets(tl('gaAirL'))}</div><button class="btn sec" data-act="go" data-v="arrival">${t('qa_arrival')}</button><div class="card"><div class="b small">${t('gaCity')}</div>${bullets(tl('gaCityL'))}</div><div class="xs muted">${t('gaVerify')}</div></main>`;
}
