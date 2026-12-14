/* Screen "embassy": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, LIVE, NAT, S, V, embRow, esc, loadEmb, t, topbar } from '../legacy/app.js';
export function install_embassy_1(){
V.embassy=()=>{loadEmb();const E=LIVE.emb,nat=S.profile.nationality,cn=NAT[nat]?L(NAT[nat]):nat;let body;
 if(E==='loading'||!E)body=`<div class="card empty">${t('ebLoading')}</div>`;else if(E==='err')body=`<div class="warn">${t('ebErr')}</div><button class="btn sec" data-act="xEmbRetry">${t('xRetry')}</button>`;
 else{const mine=E.filter(e=>e.c===nat);body=`<div class="sec-title" style="margin:4px 0 0">${t('ebYours',{c:esc(cn)})}</div>${mine.length?mine.map(embRow).join(''):`<div class="card empty">${t('ebNone')}</div>`}<details><summary class="b small" style="padding:8px 0;cursor:pointer">${t('ebAll')} (${E.length})</summary><div class="stack">${E.map(embRow).join('')}</div></details>`}
 return topbar(t('ebT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('ebD')}</div>${body}<div class="xs muted">© OpenStreetMap contributors</div></main>`};
}
