/* Screen "confirmed": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, codeOf, esc, ic, steps, t, topbar, view } from '../legacy/app.js';
export function install_confirmed_1(){
V.confirmed=()=>{const b=S.bookings.find(x=>x.id===view.p.id);return topbar(t('confirmed'),{noBack:true})+`<main class="stack" style="text-align:center">${steps(2)}<div style="margin:20px auto 0;width:84px;height:84px;border-radius:42px;background:var(--teal-l);display:grid;place-items:center">${ic('shield','#0E6E6B',44)}</div><h2 class="h-display" style="margin:8px 0 0">${t('confirmed')}</h2><div class="muted">${esc(b.title)}</div>
 <div class="card"><div class="xs b muted">${t('startCode').toUpperCase()}</div><div class="code" style="margin-top:6px">${codeOf(b)}</div><div class="xs muted" style="margin-top:6px">${t('startCodeD')}</div></div>
 ${b.kind==='ride'?`<button class="btn" data-act="go" data-v="ride" data-id="${b.id}">${t('rideT')}</button>`:''}<button class="btn sec" data-act="go" data-v="bookings">${t('viewBookings')}</button><button class="btn sec" data-act="nav" data-v="home">${t('home')}</button></main>`};
}
