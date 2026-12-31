/* Care request form: only capture personal data when submission is configured and online. */
import { HOSP, L, V, esc, t, topbar, view } from '../legacy/app.js';
import { careAvailability, careContext } from './care.js';
export function install_careReq_1(){
V.careReq=()=>{const h=HOSP[view.p.i]||{}, availability=careAvailability();return topbar(t('crT'))+`<main class="stack">${careContext(availability)}<div class="card"><div class="b">${L(h)}</div><div class="xs muted">${L(h.area||{})} · ${h.acc?`${esc(h.acc)} · <a href="${h.src}" target="_blank" rel="noopener">${t('accSrc')}</a>`:t('hospVet')}</div></div>
 ${availability==='available'?`
 <label class="f">${t('crWhat')}<textarea id="cr-what" placeholder="${t('crWhatPh')}"></textarea></label>
 <label class="f">${t('crWhen')}<input id="cr-when" placeholder="${t('crWhenPh')}"></label>
 <label class="f">${t('crContact')}<input id="cr-contact" dir="ltr" placeholder="+49 151 2345678 · name@email.com" autocomplete="email"></label>
 <label class="check"><input type="checkbox" id="cr-visa"> <span>${t('crVisa')}</span></label><label class="check"><input type="checkbox" id="cr-comp"> <span>${t('crComp')}</span></label><label class="check"><input type="checkbox" id="cr-ok"> <span>${t('crOk')}</span></label>
 <button class="btn" data-act="careSend">${t('crSend')}</button>`:`<button class="btn sec" data-act="go" data-v="care">${t('compare')}</button>`}<div class="xs muted">${t('noAdvice')} <a href="#" data-act="go" data-v="privacy">${t('privT')}</a></div></main>`};
}
