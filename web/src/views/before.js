/* Screen "before": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vBefore, appendMain, dshort, esc, t, tl, topbar, tripHijri } from '../legacy/app.js';
export function install_before_1(){
V.before=()=>{const P=S.profile;let top;if(!P.arrive)top=`<div class="card"><div class="small">${t('bgNoDate')}</div><button class="btn sm" style="margin-top:10px" data-act="go" data-v="ob1">${t('arrive')}</button></div>`;
 else{const n=Math.ceil((new Date(P.arrive+'T00:00')-new Date(new Date().toDateString()))/86400000);top=`<div class="card" style="text-align:center"><div class="h-display b" style="font-size:30px">${n>0?t('bgDays',{n}):t('bgToday')}</div><div class="xs muted">${dshort(new Date(P.arrive+'T12:00'))}</div></div>`;
  const h=tripHijri();if(h){const f=a=>a.length?dshort(new Date(a[0]+'T12:00'))+(a.length>1?' – '+dshort(new Date(a[a.length-1]+'T12:00')):''):'';if(h.ram.length)top+=`<div class="warn">${t('bgRam',{d:f(h.ram)})} <a href="#" data-act="go" data-v="ramadan">${t('rmT')}</a></div>`;if(h.eid.length)top+=`<div class="warn">${t('bgEid',{d:f(h.eid)})}</div>`}}
 return topbar(t('bgT'))+`<main class="stack">${top}<div class="stack" style="gap:8px">${tl('bgList').map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="todo" data-i="${i}" ${S.todo[i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}</div><button class="btn sec" data-act="go" data-v="visa">${t('qa_visa')}</button></main>`};
}
export function install_before_2(){
V.before=()=>appendMain(_vBefore(),`${S.todoCustom.map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="todo" data-i="u${i}" ${S.todo['u'+i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}<div class="row" style="gap:8px"><input id="td-add" maxlength="80" placeholder="${t('addItem')}" style="flex:1"><button class="btn sm" data-act="xTodoAdd">${t('mdAdd')}</button></div>`);
}
