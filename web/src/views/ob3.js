/* Screen "ob3": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, prog, t, topbar } from '../legacy/app.js';
export function install_ob3_1(){
V.ob3=()=>{const P=S.profile;return topbar(t('ob3'))+`<main class="stack">${prog(3)}
 <div class="sec-title" style="margin-top:4px">${t('budget')}</div><div class="seg">${['low','mid','high'].map(k=>`<button class="${P.budget===k?'on':''}" data-act="setP" data-k="budget" data-v="${k}">${t('budget_'+k)}</button>`).join('')}</div>
 <div class="sec-title">${t('interests')}</div><div class="row wrap">${['history','food','markets','nile','nature','shopping'].map(k=>`<button class="pill ${P.interests.includes(k)?'on':''}" data-act="toggleInt" data-v="${k}" aria-pressed="${P.interests.includes(k)}">${t('int_'+k)}</button>`).join('')}</div>
 <label class="check" style="margin-top:8px"><input type="checkbox" id="f-acc" ${P.access?'checked':''}>${t('stepfree')}</label>
 <button class="btn" data-act="obDone" style="margin-top:16px">${t('done')}</button></main>`};
}
