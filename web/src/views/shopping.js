/* Screen "shopping": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_shopping_1(){
V.shopping=()=>topbar(t('shT'))+`<main class="stack"><div class="card">${bullets(tl('shL'))}</div><button class="btn sec" data-act="go" data-v="price">${t('shCheck')}</button></main>`;
}
