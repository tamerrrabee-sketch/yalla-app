/* Screen "report": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, esc, ic, t, topbar, view } from '../legacy/app.js';
export function install_report_1(){
V.report=()=>{const b=S.bookings.find(x=>x.id===view.p.id);const sel=view.p.sel||'r_over';if(view.p.sent){return topbar(t('reportSent'),{noBack:true})+`<main class="stack" style="text-align:center"><div style="margin:20px auto 0;width:84px;height:84px;border-radius:42px;background:var(--teal-l);display:grid;place-items:center">${ic('shield','#0E6E6B',44)}</div><h2 class="h-display" style="margin:8px 0 0">${t('reportSent')}</h2><div class="card"><div class="xs b muted">${t('caseNo').toUpperCase()}</div><div class="code" style="font-size:26px;margin-top:6px">${view.p.sent}</div></div><div class="info">${t('reportSLA')}</div><button class="btn" data-act="nav" data-v="home">${t('home')}</button></main>`}
 return topbar(t('reportT'))+`<main class="stack">${b?`<div class="small muted">${esc(b.title)}</div>`:''}<div class="sec-title" style="margin:4px 0 0">${t('whatHappened')}</div>
 ${['r_over','r_noshow','r_unsafe','r_notdesc','r_other'].map(k=>`<button class="opt ${sel===k?'on':''}" data-act="rsel" data-v="${k}" aria-pressed="${sel===k}"><span class="b small">${t(k)}</span></button>`).join('')}
 <label class="f">${t('moreDetails')}<textarea id="r-txt"></textarea></label><label class="f">Photos<input type="file" accept="image/*" multiple style="padding:10px;height:auto"></label>
 <div class="info">${t('reportSLA')}</div><button class="btn" data-act="sendReport">${t('sendReport')}</button></main>`};
}
