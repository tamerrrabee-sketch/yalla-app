/* Screen "daymap": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { L, PLACES, S, V, t, topbar, view } from '../legacy/app.js';
export function install_daymap_1(){
V.daymap=()=>{const d=view.p.day||0;return topbar(t('dayMap')+' · '+t('day',{n:d+1}))+`<main class="stack"><div class="row wrap" style="gap:6px">${S.itin.map((_,i)=>`<button class="pill ${i===d?'on':''}" data-act="xMapDay" data-d="${i}">${t('day',{n:i+1})}</button>`).join('')}</div><div id="dmap" class="dmap"></div><div class="stack">${(S.itin[d]||[]).filter(x=>PLACES[x.id]).map((x,i)=>`<button class="list-item" data-act="place" data-id="${x.id}"><div class="thumb" style="background:var(--teal)">${i+1}</div><div style="flex:1"><div class="b">${L(PLACES[x.id])}</div><div class="xs muted ltr">${x.time}</div></div></button>`).join('')}</div></main>`};
}
