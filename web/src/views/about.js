/* Screen "about" (Jan 2027): what Yalla is, its promise, that it is independent, how it is made and tested, where
   photos, maps and rides come from, and links to help, privacy, terms and the provider application. Static text in six
   languages; loaded on first use. No personal names, no figures that change. */
import { LOGO, V, ic, t, topbar } from '../legacy/app.js';
const ROWS = [['info', 'ab9What'], ['check', 'ab9Prom'], ['shield', 'ab9Ind'], ['ticket', 'ab9Live'], ['bulb', 'ab9Made'], ['image', 'ab9Src']];
export function install_about_1(){
V.about=()=>topbar(t('ab9T'))+`<main class="stack ab9">
 <section class="card" style="text-align:center;padding:22px 16px"><img src="${LOGO}" alt="Yalla" width="120" height="120" style="width:96px;height:auto;margin:0 auto"><h2 class="h-display" style="margin:10px 0 4px;font-size:24px">Yalla</h2><p class="small muted" style="margin:0">${t('ab9Tag')}</p></section>
 ${ROWS.map(([i,k])=>`<section class="card row" style="gap:12px;align-items:flex-start"><span class="thumb" style="background:var(--teal,#073F3D);flex:none" aria-hidden="true">${ic(i,'#fff',20)}</span><div style="flex:1;min-width:0"><h3 class="b small" style="margin:0 0 4px">${t(k+'H')}</h3><p class="small" style="margin:0;line-height:1.55">${t(k)}</p></div></section>`).join('')}
 <div class="stack" style="gap:8px"><button class="btn" data-act="go" data-v="help">${t('ab9Help')}</button><button class="btn sec" data-act="go" data-v="join">${t('joinT')}</button><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button><button class="btn sec" data-act="go" data-v="terms">${t('termsT')}</button></div>
 <p class="xs muted" style="text-align:center;margin:4px 0 0">${t('ab9Upd')}</p></main>`;
}
