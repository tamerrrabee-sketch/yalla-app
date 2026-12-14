/* Screen "hotelloc": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, esc, t, topbar } from '../legacy/app.js';
export function install_hotelloc_1(){
V.hotelloc=()=>{const h=S.hotelPos;return topbar(t('hlocT'))+`<main class="stack"><div class="small muted">${t('hlocD')}</div>${S.profile.hotel?`<div class="card b">${esc(S.profile.hotel)}</div>`:''}${h?`<a class="btn" style="display:grid;place-items:center;text-decoration:none" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${h[0]},${h[1]}">${t('hlocBack')}</a><a class="xs" target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat=${h[0]}&mlon=${h[1]}#map=17/${h[0]}/${h[1]}">${t('ebMap')}</a>`:`<div class="card empty">${t('hlocNone')}</div>`}<button class="btn ${h?'sec':''}" data-act="xHotelSave">${t('hlocSave')}</button></main>`};
}
