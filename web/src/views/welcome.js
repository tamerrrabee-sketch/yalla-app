/* The first visit: one credited photo and a short introduction, with onboarding still optional. */
import { L, LOGO, LSHORT, PHOTOS, PLACES, S, V, esc, ic, t } from '../legacy/app.js';
export function install_welcome_1(){
V.welcome=()=>{const cr=PHOTOS.pyramids;return `<main class="wel yalla-wel"><img class="yalla-wel-photo" src="photos/pyramids-hero-s.webp" srcset="photos/pyramids-hero-s.webp 820w, photos/pyramids-hero.webp 1440w" sizes="100vw" width="1440" height="960" alt="" fetchpriority="high"><span class="hxg" aria-hidden="true"></span>
 <div class="row between"><img src="${LOGO}" alt="Yalla" class="wlogo"><button class="lang glass" data-act="lang" aria-label="${t('language')}: ${LSHORT[S.lang]||'EN'}">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}</button></div>
 <div class="welc"><p class="hxk">${t('appTag')}</p><h1 class="h-display">${t('h8T')}</h1><p class="yalla-wel-sub">${t('h8Sub')}</p></div>
 <div class="wcards">${[['map','w8a'],['shield','w8b'],['guide','w8c']].map(([i,k])=>`<div class="wcard">${ic(i,'#fff',22)}<div><div class="b">${t(k)}</div><div class="xs" style="opacity:.9;margin-top:2px;line-height:1.4">${t(k+'d')}</div></div></div>`).join('')}</div>
 <div class="stack"><button class="btn gold" data-act="go" data-v="ob1">${t('getStarted')} ${S.lang==='ar'?'←':'→'}</button><button class="btn ghost" data-act="skipOb">${t('skip')}</button></div><p class="yalla-wel-credit"><a href="${esc(cr.src)}" target="_blank" rel="noopener">${esc(t('h14Photo',{p:L(PLACES.pyramids),b:cr.by,l:cr.lic}))}</a></p></main>`;};
}
