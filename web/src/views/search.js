/* Screen "search": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, esc, searchResults, t, topbar, view } from '../legacy/app.js';
export function install_search_1(){
V.search=()=>topbar(t('srchT'))+`<main class="stack"><input id="srch-q" type="search" placeholder="${t('srchPh')}" value="${esc(view.p.q||'')}" autocomplete="off"><div id="srch-res">${searchResults(view.p.q)}</div></main>`;
}
