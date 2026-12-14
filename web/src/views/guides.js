/* Screen "guides": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { GUIDES, L, S, V, egp, ic, t, topbar, view } from '../legacy/app.js';
export function install_guides_1(){
V.guides=()=>{const fem=!!view.p.fem;const list=GUIDES.filter(g=>!fem||g.f);return topbar(t('guidesT'))+`<main class="stack"><div class="row wrap"><button class="pill ${fem?'on':''}" data-act="gf">${t('female')}</button><span class="tag demo">${t('sampleRating')}</span></div>
 ${list.map(g=>`<button class="list-item" data-act="go" data-v="guide" data-id="${g.id}"><div class="avatar">${(S.lang==='ar'?g.ar:g.name)[0]}</div><div style="flex:1"><div class="row b" style="gap:6px">${S.lang==='ar'?g.ar:g.name}${g.demo?'':ic('shield','#0E6E6B',16)}</div><div class="xs muted">${L(g.svc)}</div><div class="xs">${g.demo?`<span class="tag demo">${t('demoBadge')}</span> `:`★ ${g.rating} · `}${g.langs.join(', ')}${g.f?' · '+t('female'):''}</div></div><div class="small b">${egp(g.price)}</div></button>`).join('')}</main>`};
}
