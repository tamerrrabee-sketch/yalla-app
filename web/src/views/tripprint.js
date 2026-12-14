/* Screen "tripprint": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, PLACES, S, V, dshort, esc, t, topbar, tripDate } from '../legacy/app.js';
export function install_tripprint_1(){
V.tripprint=()=>topbar(t('tripPrintT'))+`<main class="stack">${S.itin.map((day,i)=>{const dt=tripDate(i);return `<div class="card"><div class="b">${t('day',{n:i+1})}${dt?' · '+dshort(new Date(dt+'T12:00')):''}</div>${day.length?day.map(a=>`<div class="row between small" style="margin-top:6px"><span>${L(PLACES[a.id])}${S.pnotes[a.id]?`<br><span class="xs muted">${esc(S.pnotes[a.id])}</span>`:''}</span><b class="ltr">${a.time}</b></div>`).join(''):`<div class="xs muted">—</div>`}</div>`}).join('')}<button class="btn noprint" data-act="xPrint">${t('rcPrint')}</button></main>`;
}
