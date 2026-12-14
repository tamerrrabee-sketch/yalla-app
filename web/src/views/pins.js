/* Screen "pins": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, SEARCH_TOOLS, V, t, topbar } from '../legacy/app.js';
export function install_pins_1(){
V.pins=()=>topbar(t('pinsT'))+`<main class="stack"><div class="small muted">${t('pinsD')}</div>${SEARCH_TOOLS.map(([v,k])=>`<label class="check"><input type="checkbox" data-xpin="${v}" ${S.pins.includes(v)?'checked':''}> <span>${t(k)}</span></label>`).join('')}</main>`;
}
