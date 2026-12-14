/* Screen "packing": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vPack, appendMain, esc, t, tl, topbar } from '../legacy/app.js';
export function install_packing_1(){
V.packing=()=>{const P=S.profile,m=P.arrive?+P.arrive.slice(5,7):(new Date().getMonth()+1);const items=[...tl('pkBase').map((x,i)=>['b'+i,x])];if([11,12,1,2].includes(m))items.push(['w',t('pkWinter')]);if(m>=5&&m<=9)items.push(['s',t('pkSummer')]);if(P.purpose==='medical')items.push(['c',t('pkCare')]);if(P.access)items.push(['a',t('pkAccess')]);
 const done=items.filter(([k])=>S.pack[k]).length;return topbar(t('pkT'))+`<main class="stack"><div class="small muted">${t('pkD')} · <b class="ltr">${done}/${items.length}</b></div><div class="stack" style="gap:8px">${items.map(([k,x])=>`<label class="check"><input type="checkbox" data-xchk="pack" data-i="${k}" ${S.pack[k]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}</div></main>`};
}
export function install_packing_2(){
V.packing=()=>appendMain(_vPack(),`${S.packCustom.map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="pack" data-i="u${i}" ${S.pack['u'+i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}<div class="row" style="gap:8px"><input id="pk-add" maxlength="60" placeholder="${t('addItem')}" style="flex:1"><button class="btn sm" data-act="xPackAdd">${t('mdAdd')}</button></div>`);
}
