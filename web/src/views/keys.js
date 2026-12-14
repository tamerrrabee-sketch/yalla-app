/* Screen "keys": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_keys_1(){
V.keys=()=>topbar(t('kbT'))+`<main class="stack"><div class="card">${bullets(tl('kbL'))}</div></main>`;
}
