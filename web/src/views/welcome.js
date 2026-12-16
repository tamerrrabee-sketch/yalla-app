/* Screen "welcome": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { LOGO, LSHORT, S, V, ic, t } from '../legacy/app.js';
export function install_welcome_1(){
V.welcome=()=>`<main class="wel">${['pyramids','karnak','abusimbel','philae'].map((k,i)=>`<div class="hxs" style="background-image:url(photos/${k}.webp);animation-delay:${i*6}s"></div>`).join('')}<span class="hxg"></span>
 <div class="row between"><span></span><button class="lang glass" data-act="lang">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}</button></div>
 <div class="welc"><img src="${LOGO}" alt="Yalla logo" class="wlogo"><div class="hxk" style="letter-spacing:.22em">${t('appTag')}</div><h1 class="h-display">${t('h8T')}</h1></div>
 <div class="wcards">${[['map','w8a'],['shield','w8b'],['guide','w8c']].map(([i,k])=>`<div class="wcard">${ic(i,'#fff',22)}<div><div class="b">${t(k)}</div><div class="xs" style="opacity:.9;margin-top:2px;line-height:1.4">${t(k+'d')}</div></div></div>`).join('')}</div>
 <div class="stack"><button class="btn gold" data-act="go" data-v="ob1">${t('getStarted')} ${S.lang==='ar'?'←':'→'}</button><button class="btn ghost" data-act="skipOb">${t('skip')}</button></div></main>`;
}
