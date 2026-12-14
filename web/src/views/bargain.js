/* Screen "bargain": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, t, topbar, view } from '../legacy/app.js';
export function install_bargain_1(){
V.bargain=()=>topbar(t('bgnT'))+`<main class="stack"><label class="f">${t('bgnAsk')}<input id="bg-ask" type="number" inputmode="numeric" min="0" dir="ltr" value="${view.p.ask||''}"></label><div class="card stack" style="gap:6px"><div class="row between"><span>${t('bgnOpen')}</span><b id="bg-open" class="ltr">—</b></div><div class="row between"><span>${t('bgnFair')}</span><b id="bg-fair" class="ltr">—</b></div></div><div class="xs muted">${t('bgnD')}</div></main>`;
}
