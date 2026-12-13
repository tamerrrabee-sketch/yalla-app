# Iteration 8: "Right now" – proactive suggestions from time, opening hours, sunset, weather and the trip plan.
import json as _json15, importlib.util as _ilu15
_sp15 = _ilu15.spec_from_file_location('v15text', str(ROOT / 'tools' / 'enhance_v15_text.py'))
_x15 = _ilu15.module_from_spec(_sp15); _sp15.loader.exec_module(_x15)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T15 = {l: {} for l in _LANGS}
for _k, _v in _x15.X.items():
    assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
    _ph = sorted(_re7.findall(r'\{\w+\}', _v[0]))
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip() and sorted(_re7.findall(r'\{\w+\}', _txt)) == _ph, _k + ' ' + _l
        _T15[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T15=" + _json15.dumps(_T15, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T15).forEach(l=>Object.assign(T3[l],T15[l]));\nfunction t(k,v){let s=(T3[")

rep1("${trustV9()}${tickerV12()}${spCta()}", "${trustV9()}${tickerV12()}${nowCard()}${spCta()}")

MOD15 = r"""
// ---------------- iteration 8: Right now ----------------
const hrsOf=k=>{const m=String((PLACES[k]||{}).hours||'').match(/(\d\d):(\d\d)\D+(\d\d):(\d\d)/);return m?{o:+m[1]*60+ +m[2],c:+m[3]*60+ +m[4],os:m[1]+':'+m[2],cs:m[3]+':'+m[4]}:null};
function nowTips(){const c=homeCity(),n=cairoNow(),now=n.h*60+n.m,out=[],inCity=Object.keys(PLACES).filter(k=>cityOf(k)===c),sights=inCity.filter(k=>PLACES[k].cat==='sight');
 const st=sunTimes(...(CITY_C[c]||CITY_C.cairo));if(st){const ss=fmtCairo(st.s).split(':'),sm=+ss[0]*60+ +ss[1],gs=sm-60;if(now>=gs-120&&now<sm)out.push({i:'sun',c:'#EA580C',txt:t('nwGold',{t:fmtCairo(new Date(+st.s-3600e3))}),act:'go',v:'explore'})}
 if(LIVE.max!=null&&LIVE.max>=35&&now<14*60)out.push({i:'sun',c:'#DC2626',txt:t('nwHeat',{t:LIVE.max+'°C'})});
 const closing=sights.map(k=>({k,h:hrsOf(k)})).filter(x=>x.h&&x.h.c>x.h.o&&now>=x.h.o&&x.h.c-now>0&&x.h.c-now<=90).sort((a,b)=>a.h.c-b.h.c)[0];
 if(closing)out.push({i:'cal',c:'#B91C1C',txt:t('nwClose',{p:L(PLACES[closing.k]),t:closing.h.cs}),act:'place',id:closing.k});
 if(now<10*60){const e=sights.map(k=>({k,h:hrsOf(k)})).filter(x=>x.h&&x.h.o>now).sort((a,b)=>(TOP_SIGHTS.indexOf(a.k)<0?99:TOP_SIGHTS.indexOf(a.k))-(TOP_SIGHTS.indexOf(b.k)<0?99:TOP_SIGHTS.indexOf(b.k)))[0];if(e)out.push({i:'flag',c:'#0A7F8A',txt:t('nwEarly',{p:L(PLACES[e.k]),t:e.h.os}),act:'place',id:e.k})}
 if(now>=17*60||now<2*60){const e=inCity.map(k=>({k,h:hrsOf(k)})).filter(x=>x.h&&isOpen(x.k)&&(x.h.c<x.h.o||x.h.c>=21*60)).sort((a,b)=>(PHOTOS[b.k]?1:0)-(PHOTOS[a.k]?1:0))[0];if(e)out.push({i:'moon',c:'#6D28D9',txt:t('nwEve',{p:L(PLACES[e.k]),t:e.h.cs}),act:'place',id:e.k})}
 if(!(S.itin[0]||[]).length)out.push({i:'spark',c:'#7C3AED',txt:t('nwPlan'),act:'go',v:'planner'});
 return out.slice(0,3)}
function nowCard(){const L1=nowTips();if(!L1.length)return '';return `<div class="nowc"><div class="nowh"><span class="nowdot"></span><b>${t('nowT')}</b><span class="xs ltr" style="opacity:.75;margin-inline-start:auto">${cairoHM()} · ${t('city_'+homeCity())}</span></div>${L1.map(x=>`<button class="nowi" ${x.act?`data-act="${x.act}"`:''} ${x.v?`data-v="${x.v}"`:''} ${x.id?`data-id="${x.id}"`:''}><span class="nowic" style="background:${x.c}">${ic(x.i,'#fff',18)}</span><span class="small" style="flex:1;line-height:1.4">${esc(x.txt)}</span>${x.act?'<span class="fxa" aria-hidden="true">›</span>':''}</button>`).join('')}</div>`}
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD15 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS16 = r"""
/* ---------- iteration 8 ---------- */
.nowc{margin-top:12px;border-radius:22px;padding:6px;background:linear-gradient(#fff,#fff) padding-box,linear-gradient(120deg,#7C3AED,#0A7F8A,#C98A2E) border-box;border:2px solid transparent;box-shadow:var(--sh1)}
.nowh{display:flex;align-items:center;gap:8px;padding:8px 10px 6px;font-size:14px}
.nowdot{width:10px;height:10px;border-radius:5px;background:#22C55E;box-shadow:0 0 0 0 rgba(34,197,94,.6);animation:nowp 1.8s infinite}
@keyframes nowp{70%{box-shadow:0 0 0 8px rgba(34,197,94,0)}100%{box-shadow:0 0 0 0 rgba(34,197,94,0)}}
.nowi{display:flex;align-items:center;gap:12px;width:100%;border:none;background:none;text-align:start;padding:10px;border-radius:16px;color:var(--ink)}
.nowi[data-act]:hover{background:var(--sand)}
.nowi+.nowi{border-top:1px solid var(--line)}
.nowic{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;flex:none;box-shadow:0 4px 10px rgba(0,0,0,.15)}
html.dark .nowc{background:linear-gradient(#16242D,#16242D) padding-box,linear-gradient(120deg,#7C3AED,#0A7F8A,#C98A2E) border-box}
html.dark .nowi[data-act]:hover{background:#1C2B34}
@media(prefers-reduced-motion:reduce){.nowdot{animation:none}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS16 + s[_si:]
