/* Screen "budget": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */
import { S, V, _vBudget, appendMain, egp, esc, ic, t, tl, topbar } from '../legacy/app.js';
export function install_budget_1(){
V.budget=()=>{const B=+S.budget||0,sp=S.spend||[],tot=sp.reduce((a,x)=>a+x.a,0);return topbar(t('bdT'))+`<main class="stack"><label class="f">${t('bdSet')}<input id="bd-in" type="number" inputmode="numeric" min="0" value="${B||''}" dir="ltr"></label>
 <div class="stack" style="gap:8px">${S.itin.map((_,i)=>{const s=sp.filter(x=>x.d===i).reduce((a,x)=>a+x.a,0);return `<div class="card row between small"><span>${t('bdToday',{n:i+1})}: <b class="ltr">${egp(s)}</b></span>${B?`<b style="color:${s>B?'#B91C1C':'#0E7A3A'}">${s>B?t('bdOver',{n:egp(s-B)}):t('bdLeft',{n:egp(B-s)})}</b>`:''}</div>`}).join('')}</div>
 <div class="card row between"><span class="b">${t('bdTrip')}</span><b class="ltr">${egp(tot)}${B?' / '+egp(B*S.itin.length):''}</b></div>${sp.length?`<button class="btn sec" data-act="xCsv">${t('bdCsv')}</button>`:`<div class="xs muted">${t('bdAdd')}</div>`}</main>`};
}
export function install_budget_2(){
V.budget=()=>{const sp=S.spend||[];if(!sp.length)return _vBudget();const cats=tl('catL'),bc=cats.map((c,i)=>sp.filter(x=>(x.c??5)===i).reduce((a,x)=>a+x.a,0)),mx=Math.max(1,...bc);const bd=S.itin.map((_,i)=>sp.filter(x=>x.d===i).reduce((a,x)=>a+x.a,0)),mx2=Math.max(1,...bd);
 const bars=(labels,vals,m)=>`<div class="bars">${vals.map((v,i)=>v?`<div class="r"><span>${esc(labels[i])}</span><div class="b2" style="width:${Math.max(4,Math.round(100*v/m))}%"></div><b class="ltr">${egp(v)}</b></div>`:'').join('')}</div>`;
 return appendMain(_vBudget(),`<div class="sec-title">${t('byCat')}</div><div class="card">${bars(cats,bc,mx)}</div><div class="sec-title">${t('byDay')}</div><div class="card">${bars(S.itin.map((_,i)=>t('day',{n:i+1})),bd,mx2)}</div><button class="btn sec" data-act="xShareSpend">${ic('share','currentColor',16)} ${t('shareSpend')}</button>`)};
}
