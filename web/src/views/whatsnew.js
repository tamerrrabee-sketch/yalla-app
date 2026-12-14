/* Screen "whatsnew": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_whatsnew_1(){
V.whatsnew=()=>topbar(t('wnT'))+`<main class="stack"><div class="card">${bullets(tl('wnL'))}</div><button class="btn" data-act="go" data-v="tools">${t('toolsT')}</button></main>`;
}
