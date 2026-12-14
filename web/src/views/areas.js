/* Screen "areas": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, PLACES, V, esc, plRow, t, topbar } from '../legacy/app.js';
export function install_areas_1(){
V.areas=()=>{const g={};Object.keys(PLACES).forEach(k=>{const a=L(PLACES[k].area);(g[a]=g[a]||[]).push(k)});return topbar(t('areasT'))+`<main class="stack"><div class="small muted">${t('areasD')}</div>${Object.keys(g).sort().map(a=>`<div class="sec-title">${esc(a)} <span class="muted xs">(${g[a].length})</span></div><div class="stack">${g[a].map(plRow).join('')}</div>`).join('')}</main>`};
}
