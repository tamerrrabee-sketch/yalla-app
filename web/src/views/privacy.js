/* Screen "privacy": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, t, topbar } from '../legacy/app.js';
export function install_privacy_1(){
V.privacy=()=>topbar(t('privT'))+`<main class="stack"><div class="card stack small" style="line-height:1.6;gap:10px">${[...t('privBody'),t('privJb'),t('privTip'),t('privPts'),t('privG9'),t('privQa9')].map(p=>`<p style="margin:0">${p}</p>`).join('')}</div><button class="btn sec" data-act="go" data-v="mydata">${t('ddT')}</button><div class="xs muted">${t('privUpd')}</div></main>`;
}
