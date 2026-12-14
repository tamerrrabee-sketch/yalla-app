/* Screen "excards": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { ECAR, V, esc, t, tl, topbar } from '../legacy/app.js';
export function install_excards_1(){
V.excards=()=>topbar(t('ecT'))+`<main class="stack"><div class="small muted">${t('ecD')}</div><div class="stack">${ECAR.map((a,i)=>`<button class="list-item" data-act="xBig" data-i="${i}"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:20px;text-align:right">${a}</div><div class="xs muted">${esc(tl('ecL')[i])}</div></div></button>`).join('')}</div></main>`;
}
