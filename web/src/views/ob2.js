/* Screen "ob2": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, ic, prog, t, topbar } from '../legacy/app.js';
export function install_ob2_1(){
V.ob2=()=>{const P=S.profile;return topbar(t('ob2'))+`<main class="stack">${prog(2)}
 <div class="grid2">${['ancient','sea','medical','study','business','family'].map(k=>`<button class="opt pur ${P.purpose===k?'on':''}" data-act="setP" data-k="purpose" data-v="${k}" aria-pressed="${P.purpose===k}"><span class="pe pe8" aria-hidden="true">${ic({ancient:'temple',sea:'wave',medical:'cross',study:'cap',business:'case',family:'users'}[k],'currentColor',24)}</span><div class="b">${t('purpose_'+k)}</div></button>`).join('')}</div>
 <div class="sec-title">${t('who')}</div><div class="row wrap">${['solo','couple','family','group'].map(k=>`<button class="pill ${P.who===k?'on':''}" data-act="setP" data-k="who" data-v="${k}" aria-pressed="${P.who===k}">${t('who_'+k)}</button>`).join('')}</div>
 <button class="btn" data-act="go" data-v="ob3" style="margin-top:16px">${t('next')}</button></main>`};
}
