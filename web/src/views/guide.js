/* Screen "guide": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { GUIDES, L, S, V, egp, ic, t, topbar, view } from '../legacy/app.js';
export function install_guide_1(){
V.guide=()=>{const g=GUIDES.find(x=>x.id===view.p.id);const nm=S.lang==='ar'?g.ar:g.name;return topbar(nm)+`<main class="stack"><section class="ghero"><span class="spglow"></span><div class="gav">${nm[0]}${!g.verified?'':`<span class="gok" title="${t('verified')}">${ic('shield','#fff',14)}<span class="sr8">${t('verified')}</span></span>`}</div><div class="gnm">${nm}</div><div class="small" style="opacity:.92">${L(g.svc)}</div><div class="gstats">${g.demo?`<div><b>—</b><span>${t('demoBadge')}</span></div>`:`<div><b class="ltr">★ ${g.n?g.rating:'—'}</b><span>${g.n} ${t('reviewsN')}</span></div>`}<div><b class="ltr">${g.langs.length}</b><span>${t('langs')}</span></div><div><b class="ltr">${egp(g.price)}</b><span>${t('p2')}</span></div></div></section>
 <div class="card"><div class="b">${t('about')}</div><div class="small muted" style="margin-top:6px;line-height:1.5">${L(g.bio)}</div><div class="small" style="margin-top:8px">${t('langs')}: <b>${g.langs.join(', ')}</b></div></div>
 ${g.demo?`<div class="card small muted" style="line-height:1.5">${t('demoNoBook')}</div>`:''}
 ${g.demo?'':`<button class="btn gold gbook" data-act="bookGuide" data-id="${g.id}">${t('book')} · ${egp(g.price)}</button>`}</main>`};
}
