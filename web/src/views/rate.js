/* Screen "rate": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, esc, t, topbar, view } from '../legacy/app.js';
export function install_rate_1(){
V.rate=()=>{const b=S.bookings.find(x=>x.id===view.p.id)||{};const n=view.p.stars||0;return topbar(t('rateT'))+`<main class="stack"><div class="card"><div class="b">${esc(b.title||'')}</div><div class="xs muted">${esc(b.sub||'')}</div></div>
 <div class="card" style="text-align:center"><div class="b">${t('rateQ')}</div><div class="row" style="justify-content:center;gap:4px;margin-top:10px" dir="ltr">${[1,2,3,4,5].map(i=>`<button data-act="star" data-n="${i}" aria-label="${i}" style="border:none;background:none;font-size:38px;line-height:1;color:${i<=n?'#C98A2E':'#D9D2C5'}">★</button>`).join('')}</div></div>
 <label class="f">${t('rateC')}<textarea id="rv-txt" placeholder="${t('rateCPh')}"></textarea></label><button class="btn" data-act="rateSend">${t('rateSend')}</button><div class="xs muted">${t('rateNote')}</div></main>`};
}
