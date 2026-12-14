/* Screen "meds": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { S, V, esc, ic, t, topbar } from '../legacy/app.js';
export function install_meds_1(){
V.meds=()=>topbar(t('mdT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('mdD')}</div><div class="row" style="gap:8px"><input id="md-n" maxlength="40" placeholder="${t('mdName')}" autocomplete="off" style="flex:1"><input id="md-t" type="time" value="08:00" dir="ltr" style="width:110px"></div><button class="btn sm" data-act="xMedAdd">${t('mdAdd')}</button>
 ${S.meds.length?S.meds.map((m,i)=>`<div class="card row between"><div><div class="b small">${esc(m.n)}</div><div class="xs muted ltr">${m.t}</div></div><button class="pill" data-act="xMedDel" data-i="${i}">${t('xDel')}</button></div>`).join('')+`<button class="btn sec" data-act="xMedCal">${ic('cal','currentColor',16)} ${t('mdCal')}</button>`:`<div class="card empty">${t('mdNone')}</div>`}</main>`;
}
