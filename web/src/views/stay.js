/* Screen "stay": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, STAYS, V, demoTag, ic, t, topbar } from '../legacy/app.js';
export function install_stay_1(){
V.stay=()=>topbar(t('stayT'))+`<main class="stack"><div class="row">${demoTag()}<span class="xs muted">${t('sampleData')}</span></div>${STAYS.map(x=>`<div class="list-item"><div class="thumb" style="background:${x.c}">${ic('bed','#fff')}</div><div style="flex:1"><div class="b">${L(x)}</div><div class="xs muted">${L(x.area)} · ★ ${x.r} · ${x.price}</div></div>${x.access?`<span class="tag">${t('accessible')}</span>`:''}</div>`).join('')}</main>`;
}
