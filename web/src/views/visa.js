/* Screen "visa": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, NAT, S, V, ic, t, topbar } from '../legacy/app.js';
export function install_visa_1(){
V.visa=()=>{const P=S.profile;const n=P.nationality;const optK={DE:'voa',GB:'voa',US:'voa',IT:'voa',FR:'voa',CN:'ev',SA:'gcc',IN:'ev',NG:'emb'}[n]||'ev';const opt=t('vo_'+optK);
 return topbar(t('visaT'))+`<main class="stack"><label class="f">${t('nationality')}<select id="f-nat2">${Object.keys(NAT).map(k=>`<option value="${k}" ${n===k?'selected':''}>${L(NAT[k])}</option>`).join('')}</select></label>
 <div class="hero"><div class="xs b" style="letter-spacing:.06em;opacity:.85">${t('yourVisa').toUpperCase()}</div><div class="h-display" style="font-size:22px;font-weight:700;margin-top:6px">${opt}</div><div class="small" style="margin-top:6px;opacity:.9">${optK==='voa'||optK==='ev'?t('visaFee'):optK==='emb'?t('visaEmb'):t('visaGcc')}</div></div>
 <div class="info">${t('visaSample')}</div><div class="sec-title" style="margin:6px 0 0">${t('docs')}</div>
 ${['d1','d2','d3','d4'].map(k=>`<label class="check"><input type="checkbox" data-act="visaChk" data-k="${k}" ${S.visa[k]?'checked':''}>${t(k)}</label>`).join('')}
 <div class="warn">${t('visaWarn')}</div><a class="btn dark" style="display:flex;align-items:center;justify-content:center;text-decoration:none" href="https://visa2egypt.gov.eg" target="_blank" rel="noopener">${t('officialPortal')}</a>
 <button class="btn sec" data-act="visaRemind">${ic('cal','currentColor',18)} ${t('remind')}</button></main>`};
}
