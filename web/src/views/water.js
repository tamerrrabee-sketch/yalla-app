/* Screen "water": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, t, topbar } from '../legacy/app.js';
export function install_water_1(){
V.water=()=>topbar(t('waT'))+`<main class="stack"><div class="small muted">${t('waD')}</div><div class="row wrap" style="gap:8px">${[0,45,60,90,120].map(m=>`<button class="pill ${(S.water||0)===m?'on':''}" data-act="xWater" data-m="${m}">${m?t('waEvery',{m}):t('waOff')}</button>`).join('')}</div></main>`;
}
