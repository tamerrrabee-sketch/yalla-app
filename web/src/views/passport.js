/* Screen "passport": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { CITYPASS, L, PHOTOS, PLACES, S, SIGHTS, V, badges, dshort, esc, ic, t, topbar } from '../legacy/app.js';
import { install_memories_1, memCard } from './memories.js'; // Phase 11: stamps & saved places backup
export function install_passport_1(){install_memories_1();
V.passport=()=>{const L2=SIGHTS(),n=L2.filter(k=>S.visited.includes(k)).length;return topbar(t('ppT'))+`<main class="stack"><div class="small muted">${t('ppD')}</div><div class="card"><div class="b">${t('ppCount',{n,m:L2.length})}</div><div class="row wrap" style="gap:6px;margin-top:10px">${badges(n,L2.length)}</div></div><div class="stack" style="gap:8px">${L2.map(k=>`<label class="check"><input type="checkbox" data-xchk="visit" data-i="${k}" ${S.visited.includes(k)?'checked':''}> <span>${L(PLACES[k])}${S.visitedAt&&S.visitedAt[k]?`<br><span class="xs muted">${t('visitedOn',{d:dshort(new Date(S.visitedAt[k]))})}</span>`:''}</span></label>`).join('')}</div><button class="btn" data-act="xCard">${ic('share','#fff',16)} ${t('shareCard')}</button></main>`};
}
export function install_passport_2(){
V.passport=()=>{const L2=SIGHTS(),n=L2.filter(k=>S.visited.includes(k)).length,ink=['#B91C1C','#1D4ED8','#047857','#9A6412','#6D28D9','#BE123C'];
 return topbar(t('ppT'))+`<main class="stack"><div class="pphero"><div><div class="hxk">${t('ppT')}</div><div class="trt ltr">${n} / ${L2.length}</div><div class="xs" style="opacity:.9">${t('stampTap')}</div></div><div class="row wrap" style="gap:6px">${badges(n,L2.length)}</div></div>
 ${cpTeaser()}
 <div class="stamps">${L2.map((k,i)=>{const on=S.visited.includes(k);return `<button class="stamp${on?' on':''}" data-act="xStamp" data-id="${k}" style="--sk:${ink[i%6]};--rot:${(i*37%21)-10}deg" aria-pressed="${on}"><span class="sti" style="${PHOTOS[k]?`background-image:url(photos/${k}-t.webp)`:`background:${PLACES[k].color}`}"></span><span class="stn">${esc(L(PLACES[k]))}</span>${on?'<span class="stk">✓</span>':''}</button>`}).join('')}</div>${memCard()}</main>`};
}

// Phase 13: the city-stamp passport, opened from here
function cpTeaser(){const st=S.cityStamps||{},n=CITYPASS.cities.filter(c=>st[c.k]).length;
 return `<button class="cp13tz" data-act="go" data-v="citypass"><span class="cp13tzb" aria-hidden="true"><svg viewBox="0 0 48 48" width="30" height="30" fill="none" stroke="currentColor" stroke-width="2"><circle cx="24" cy="24" r="20"/><path d="M14 30H34M17 30L24 15L31 30"/></svg></span><span class="cp13tzt"><b>${t('cpT')}</b><span>${t('cpCount',{n,m:CITYPASS.cities.length})}</span></span><span class="cp13tzo">${t('cpOpen')}</span></button>`}
