/* Screen "terms": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_terms_1(){
V.terms=()=>topbar(t('termsT'))+`<main class="stack"><div class="card">${bullets(tl('termsL'))}</div><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button></main>`;
}
