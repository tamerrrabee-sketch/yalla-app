/* Screen "signs": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { SIGNS, V, esc, ic, t, tl, topbar } from '../legacy/app.js';
export function install_signs_1(){
V.signs=()=>topbar(t('signsT'))+`<main class="stack"><div class="stack">${SIGNS.map((a,i)=>`<div class="list-item"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:22px;text-align:right">${a}</div><div class="xs muted">${esc(tl('signsL')[i])}</div></div><button class="iconbtn" data-act="say" data-txt="${a}" aria-label="${t('listen')}">${ic('sound','currentColor',16)}</button></div>`).join('')}</div></main>`;
}
