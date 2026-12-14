/* Screen "planqr": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, planLink, t, topbar } from '../legacy/app.js';
export function install_planqr_1(){
V.planqr=()=>topbar(t('qrT'))+`<main class="stack" style="text-align:center"><img alt="QR" width="260" height="260" style="margin:10px auto;border-radius:12px;background:#fff;padding:10px" src="https://api.qrserver.com/v1/create-qr-code/?size=260x260&margin=0&data=${encodeURIComponent(planLink())}"><div class="small muted">${t('qrD')}</div><button class="btn sec" data-act="xShareLink">${t('shareLink')}</button></main>`;
}
