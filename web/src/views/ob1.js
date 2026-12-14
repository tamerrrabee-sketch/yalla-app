/* Screen "ob1": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { L, NAT, RATES, S, V, esc, prog, t, topbar } from '../legacy/app.js';
export function install_ob1_1(){
V.ob1=()=>{const P=S.profile;return topbar(t('ob1'))+`<main class="stack">${prog(1)}
 <label class="f">${t('name')}<input id="f-name" value="${esc(P.name)}" autocomplete="given-name"></label>
 <label class="f">${t('nationality')}<select id="f-nat">${Object.keys(NAT).map(k=>`<option value="${k}" ${P.nationality===k?'selected':''}>${L(NAT[k])}</option>`).join('')}</select></label>
 <div class="grid2"><label class="f">${t('arrive')}<input type="date" id="f-arr" value="${esc(P.arrive)}"></label><label class="f">${t('days')}<input type="number" min="1" max="30" id="f-days" value="${P.days}"></label></div>
 <label class="f">${t('currency')}<select id="f-cur">${Object.keys(RATES).map(c=>`<option ${S.currency===c?'selected':''}>${c}</option>`).join('')}</select></label>
 <button class="btn" data-act="ob1next" style="margin-top:8px">${t('next')}</button><button class="btn sec" data-act="skipOb">${t('skip')}</button></main>`};
}
