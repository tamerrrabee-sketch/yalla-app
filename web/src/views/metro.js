/* Screen "metro": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, bullets, t, tl, topbar } from '../legacy/app.js';
export function install_metro_1(){
V.metro=()=>topbar(t('mtT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('mtD')}</div>${[['mtL1','#D32F2F'],['mtL2','#F9A825'],['mtL3','#2E7D32']].map(([k,c])=>`<div class="card" style="border-inline-start:6px solid ${c}"><div class="b small">${t(k)}</div>${bullets(tl(k+'s'))}</div>`).join('')}<div class="card"><div class="b small">${t('mtTipsT')}</div>${bullets(tl('mtTips'))}</div><div class="xs muted">${t('gaVerify')}</div></main>`;
}
