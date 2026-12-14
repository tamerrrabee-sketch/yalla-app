/* Screen "journal": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, dshort, esc, ic, t, topbar, tripDate } from '../legacy/app.js';
export function install_journal_1(){
V.journal=()=>topbar(t('jnT'))+`<main class="stack"><div class="small muted">${t('jnD')}</div>${S.itin.map((_,i)=>{const dt=tripDate(i);return `<label class="f">${t('day',{n:i+1})}${dt?' · '+dshort(new Date(dt+'T12:00')):''}<textarea id="jn-${i}" data-xjn="${i}" rows="4" maxlength="2000" placeholder="${t('jnPh')}">${esc(S.journal[i]||'')}</textarea></label>`}).join('')}<button class="btn sec" data-act="xJnShare">${ic('share','currentColor',16)} ${t('jnShare')}</button></main>`;
}
