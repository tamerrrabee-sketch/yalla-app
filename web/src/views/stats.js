/* Screen "stats": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, egp, ic, t, topbar } from '../legacy/app.js';
export function install_stats_1(){
V.stats=()=>{const planned=new Set(S.itin.flat().map(a=>a.id)).size,words=Object.values(S.journal||{}).join(' ').split(/\s+/).filter(Boolean).length,spent=(S.spend||[]).reduce((a,x)=>a+x.a,0);return topbar(t('stT'))+`<main class="stack"><div class="stat">${[[t('stDays'),S.itin.length],[t('stPlanned'),planned],[t('stVisited'),S.visited.length],[t('stBookings'),S.bookings.length],[t('stSpent'),egp(spent)],[t('stWords'),words]].map(([a,b])=>`<div class="card"><div class="n ltr">${b}</div><div class="xs muted">${a}</div></div>`).join('')}</div><button class="btn sec" data-act="xCard">${ic('share','currentColor',16)} ${t('shareCard')}</button></main>`};
}
