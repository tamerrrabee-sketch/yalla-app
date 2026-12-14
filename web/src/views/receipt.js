/* Screen "receipt": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { LOGO, S, V, egp, esc, fmtWhen, stLabel, t, topbar, view } from '../legacy/app.js';
export function install_receipt_1(){
V.receipt=()=>{const b=S.bookings.find(x=>x.id===view.p.id);if(!b)return topbar(t('rcT'))+`<main><div class="card empty">—</div></main>`;return topbar(t('rcT'))+`<main class="stack"><div class="card stack" style="gap:10px"><img src="${LOGO}" alt="Yalla" style="height:34px;width:auto;align-self:flex-start"><div class="b" style="font-size:18px">${esc(b.title)}</div><div class="small muted">${esc(b.sub||'')}</div><hr class="s">
 ${[[t('rcNo'),b.id],[t('startCode'),b.code],[t('rcWhen'),b.when?fmtWhen(b.when):'—'],[t('rcStatus'),stLabel(b)],[t('rcTotal'),egp(b.total)]].map(([a,v])=>`<div class="row between small"><span>${a}</span><b class="ltr">${esc(v)}</b></div>`).join('')}<hr class="s"><div class="xs muted">${t('rcNote')}</div></div><button class="btn noprint" data-act="xPrint">${t('rcPrint')}</button></main>`};
}
