# Yalla v9: visual redesign (photo hero, destinations, photo cards, plan covers, city pages, golden hour).
import json as _json9, importlib.util as _ilu9
_sp9 = _ilu9.spec_from_file_location('v9text', str(ROOT / 'tools' / 'enhance_v9_text.py'))
_x9 = _ilu9.module_from_spec(_sp9); _sp9.loader.exec_module(_x9)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T9 = {l: {} for l in _LANGS}
for _src, _new in ((_x9.X, True), (_x9.OVERRIDE, False)):
    for _k, _v in _src.items():
        if _new:
            assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
        _ph = sorted(_re7.findall(r'\{\w+\}', _v[0]))
        for _l, _txt in zip(_LANGS, _v):
            assert _txt.strip() and sorted(_re7.findall(r'\{\w+\}', _txt)) == _ph, _k + ' ' + _l
            _T9[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T9=" + _json9.dumps(_T9, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T9).forEach(l=>Object.assign(T3[l],T9[l]));\nfunction t(k,v){let s=(T3[")

# ---------- home: new hero, trust strip, destinations, top sights, golden hour ----------
_hs = s.index('<div class="home-hero" style=')
_bs = s.index('<div class="banner" style="margin-top:14px">', _hs)
_ws = s.index('\n ${LIVE.max==null?', _bs)
s = s[:_hs] + '${heroV9()}${trustV9()}' + s[_ws:]
rep1("""${qa.map(([i,k,v])=>`<button class="qa" data-act="go" data-v="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>
 ${homeExtras3()}""", """${qa.map(([i,k,v])=>`<button class="qa" data-act="go" data-v="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>
 ${homeV9()}${homeExtras3()}""")
rep1("""${installCard()}<div class="xs muted" style="text-align:center;margin-top:18px">${t('demoNote')}</div></main>`};""", """${installCard()}</main>`};""")

# ---------- explore: photo cards ----------
_es = s.index("""${!view.p.loading?`<div class="stack" style="margin-top:12px">${keys.length?keys.map(k=>{const p=PLACES[k];return `<button class="list-item\"""")
_end = """}).join(''):`<div class="card empty">—</div>`}</div>`:''}</main>`};"""
_ee = s.index(_end, _es) + len(_end)
s = s[:_es] + """${!view.p.loading?`<div class="pgrid" style="margin-top:14px">${keys.length?keys.map(k=>pCard(k,{d:1})).join(''):`<div class="card empty">—</div>`}</div>`:''}</main>`};""" + s[_ee:]

# ---------- ready-made plans: cover photos and a timeline ----------
_ps = s.index("V.plans=()=>topbar(t('plT'))")
_pe = s.index("</main>`;", _ps) + len("</main>`;")
s = s[:_ps] + "V.plans=()=>plansV9();" + s[_pe:]

MOD9 = r"""
// ---------------- v9: visual redesign ----------------
ICONS.search='<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>';
const CITY_C={cairo:[30.044,31.236],luxor:[25.687,32.639],aswan:[24.089,32.899],alex:[31.2,29.918],sinai:[27.915,34.33]};
const CITY_IMG={cairo:'pyramids',luxor:'karnak',aswan:'philae',alex:'qaitbay',sinai:'rasmohammed'};
const TOP_SIGHTS=['pyramids','gem','karnak','abusimbel','kings','philae','khan','qaitbay','hatshepsut','rasmohammed','citadel','saqqara'];
const cityOf=k=>(PLACES[k]&&PLACES[k].city)||'cairo';
const homeCity=()=>{const a=(S.itin[0]||[]).find(x=>PLACES[x.id]);return a?cityOf(a.id):'cairo'};
const fmtCairo=d=>new Intl.DateTimeFormat('en-GB',{timeZone:'Africa/Cairo',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(d);
function sunTimes(lat,lng,d=new Date()){const r=Math.PI/180,J=d.getTime()/86400000+2440587.5,n=Math.ceil(J-2451545+0.0008),Js=n-lng/360,M=(357.5291+0.98560028*Js)%360,C=1.9148*Math.sin(M*r)+0.02*Math.sin(2*M*r)+0.0003*Math.sin(3*M*r),lam=(M+C+180+102.9372)%360,Jt=2451545+Js+0.0053*Math.sin(M*r)-0.0069*Math.sin(2*lam*r),dec=Math.asin(Math.sin(lam*r)*Math.sin(23.4397*r)),cw=(Math.sin(-0.833*r)-Math.sin(lat*r)*Math.sin(dec))/(Math.cos(lat*r)*Math.cos(dec));if(Math.abs(cw)>1)return null;const w=Math.acos(cw)/r,toD=x=>new Date((x-2440587.5)*86400000);return {r:toD(Jt-w/360),s:toD(Jt+w/360)}}
function goldCard(c){const [la,lo]=CITY_C[c]||CITY_C.cairo,st=sunTimes(la,lo);if(!st)return '';const now=Date.now(),p=Math.max(0,Math.min(1,(now-st.r)/(st.s-st.r))),up=now>st.r&&now<st.s,x=(100-82*Math.cos(Math.PI*p)).toFixed(1),y=(74-58*Math.sin(Math.PI*p)).toFixed(1);
 return `<div class="sunc"><div class="sunh"><div><div class="xs up">${t('city_'+c)}</div><div class="sunt">${t('sunT')}</div></div><svg viewBox="0 0 200 84" width="150" height="63" aria-hidden="true"><path d="M18 74 A82 58 0 0 1 182 74" fill="none" stroke="rgba(255,255,255,.45)" stroke-width="2" stroke-dasharray="4 5"/><line x1="8" y1="74" x2="192" y2="74" stroke="rgba(255,255,255,.5)"/>${up?`<circle cx="${x}" cy="${y}" r="9" fill="#FFE08A"/><circle cx="${x}" cy="${y}" r="15" fill="#FFE08A" opacity=".25"/>`:''}</svg></div>
 <div class="sunr"><div><span class="xs">${ic('sun','currentColor',14)} ${t('sunUp')}</span><b class="ltr">${fmtCairo(st.r)}</b><span class="xs ltr">✨ ${fmtCairo(st.r)}–${fmtCairo(new Date(+st.r+3600e3))}</span></div><div><span class="xs">${ic('moon','currentColor',14)} ${t('sunDown')}</span><b class="ltr">${fmtCairo(st.s)}</b><span class="xs ltr">✨ ${fmtCairo(new Date(+st.s-3600e3))}–${fmtCairo(st.s)}</span></div></div><div class="xs" style="opacity:.9;line-height:1.5">${t('sunTip')}</div></div>`}
LIVE.cwx={};
function cityWx(c){if(LIVE.cwx[c])return LIVE.cwx[c];LIVE.cwx[c]={};const [la,lo]=CITY_C[c];fetch(`https://api.open-meteo.com/v1/forecast?latitude=${la}&longitude=${lo}&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&forecast_days=1&timezone=Africa%2FCairo`).then(r=>r.json()).then(j=>{LIVE.cwx[c]={t:Math.round(j.current.temperature_2m),mx:Math.round(j.daily.temperature_2m_max[0]),mn:Math.round(j.daily.temperature_2m_min[0])};if(view.name==='city'&&view.p.id===c)render()}).catch(()=>{});return LIVE.cwx[c]}
function pCard(k,o={}){const p=PLACES[k];if(!p)return '';const ph=PHOTOS[k],ob=isOpen(k),dk=o.d&&LIVE.pos?distKm(k):null;
 return `<button class="pcard${o.w?' w':''}${o.s?' sm':''}" data-act="place" data-id="${k}"><div class="pimg" style="background:linear-gradient(135deg,${p.color||'#055C66'},#13202B)">${ph?`<img src="photos/${k}.webp" loading="lazy" alt="">`:`<span class="pic">${ic(p.cat==='food'?'food':p.cat==='useful'?'heart':'map','#fff',38)}</span>`}<span class="pgrad"></span>${S.favs.includes(k)?`<span class="pfav">${ic('heart','#fff',14)}</span>`:''}${ob!=null?`<span class="popen${ob?' on':''}">${t(ob?'openNow':'closedNow')}</span>`:''}<div class="pover"><div class="pn">${esc(L(p))}</div><div class="pa">${esc(L(p.area))}</div></div></div>${o.s?'':`<div class="pmeta"><span class="pm">${p.hours?`<span class="ltr">${p.hours}</span>`:t('hoursCheck')}${dk!=null?` · <b class="ltr">${dk<10?dk.toFixed(1):Math.round(dk)} km</b>`:''}</span>${p.entry?`<span class="ptag g ltr">${egp(p.entry)}</span>`:''}${p.access?`<span class="ptag" title="${t('accessible')}">♿</span>`:''}</div>`}</button>`}
function heroV9(){const P=S.profile,h=cairoNow().h,g=t(h>=5&&h<12?'gMorning':h>=12&&h<18?'gAfternoon':'gEvening'),n=Object.keys(PLACES).length;
 return `<section class="hx">${['pyramids','karnak','abusimbel','philae'].map((k,i)=>`<div class="hxs" style="background-image:url(photos/${k}.webp);animation-delay:${i*6}s"></div>`).join('')}<span class="hxg"></span>
 <div class="hxtop"><span class="hxchip">${g}${P.name?', '+esc(P.name):''} 👋</span>${LIVE.temp!=null?`<span class="hxchip ltr">☀️ ${LIVE.temp}°C</span>`:''}</div>
 <div class="hxbody"><div class="hxk">${t('dayOf',{a:1,b:P.days||3})}${P.purpose?' · '+t('purpose_'+P.purpose):''}</div><h2 class="h-display">${t('heroT')}</h2>
 <form class="hxq" data-hq role="search">${ic('search','#5A6670',20)}<input id="hq" type="search" placeholder="${t('heroSearch')}" aria-label="${t('heroSearch')}" autocomplete="off"><button type="submit" aria-label="${t('heroSearch')}">${ic('explore','#fff',20)}</button></form>
 <div class="hxstats"><span><b>${n}</b> ${t('wPlaces')}</span><span><b>${CITY_KEYS.length}</b> ${t('wCities')}</span><span><b>6</b> ${t('wLangs')}</span></div></div></section>`}
function trustV9(){return `<div class="trust">${[['shield','p1'],['tag','p2'],['chat','p3']].map(([i,k])=>`<div class="tr">${ic(i,'currentColor',18)}<span>${t(k)}</span></div>`).join('')}</div>`}
function homeV9(){const cnt=c=>Object.keys(PLACES).filter(k=>cityOf(k)===c).length;
 let h=`<div class="sech"><div class="sec-title">${t('destT')}</div></div><div class="rail">${CITY_KEYS.map(c=>`<button class="dcard" data-act="xCity" data-id="${c}"><img src="photos/${CITY_IMG[c]}.webp" loading="lazy" alt=""><span class="pgrad"></span><span class="dn">${t('city_'+c)}</span><span class="dc">${t('nPlaces',{n:cnt(c)})}</span></button>`).join('')}</div>`;
 h+=`<div class="sech"><div class="sec-title">${t('topSights')}</div><button class="pill" data-act="nav" data-v="explore">${t('seeAll')} →</button></div><div class="rail">${TOP_SIGHTS.filter(k=>PLACES[k]).map(k=>pCard(k,{w:1})).join('')}</div>`;
 h+=goldCard(homeCity());
 const R=(S.recent||[]).filter(k=>PLACES[k]).slice(0,8);if(R.length>1)h+=`<div class="sech"><div class="sec-title">${t('recentT')}</div></div><div class="rail">${R.map(k=>pCard(k,{w:1,s:1})).join('')}</div>`;
 return h+'<div style="height:6px"></div>'}
function plansV9(){return topbar(t('plT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('plD')}</div><div class="plgrid">${Object.keys(PLANS).map(k=>{const D=PLANS[k],ids=[...new Set(D.flat().map(x=>x[0]))].filter(i=>PLACES[i]),ph=ids.filter(i=>PHOTOS[i]).slice(0,3),c=ids.length?cityOf(ids[0]):'cairo',n=D.flat().length;
 return `<div class="plc"><div class="plimg n${ph.length}">${ph.map(i=>`<img src="photos/${i}.webp" loading="lazy" alt="">`).join('')}<span class="pgrad"></span><div class="pover"><span class="hxchip sm">${t('city_'+c)}</span><div class="pn">${t(k)}</div><div class="pa">${t('nStops',{n})}</div></div></div><div class="plbody">${D.map((d,i)=>`<div class="pld"><div class="xs b up">${t('day',{n:i+1})}</div><ol class="tl">${d.map(([id,tm])=>`<li><span class="ltr tm">${tm}</span><span>${esc(L(PLACES[id]))}</span></li>`).join('')}</ol></div>`).join('')}<button class="btn sm ${view.p.sure===k?'':'sec'}" data-act="xPlan" data-k="${k}">${view.p.sure===k?t('plSure'):t('plLoad')}</button></div></div>`}).join('')}</div></main>`}
V.city=()=>{const c=CITY_KEYS.includes(view.p.id)?view.p.id:'cairo',ks=Object.keys(PLACES).filter(k=>cityOf(k)===c).sort((a,b)=>(PHOTOS[b]?1:0)-(PHOTOS[a]?1:0)),w=cityWx(c),pl=Object.keys(PLANS).filter(k=>{const f=PLANS[k][0]&&PLANS[k][0][0];return f&&PLACES[f[0]]&&cityOf(f[0])===c});
 return `<main class="stack"><section class="chero" style="background-image:url(photos/${CITY_IMG[c]}.webp)"><span class="hxg"></span><div class="chtop"><button class="iconbtn glass" data-act="back" aria-label="${t('back')}">${ic('back')}</button><button class="lang glass" data-act="lang">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}</button></div><div class="hxbody"><div class="hxk">${t('destT')}</div><h1 class="h-display">${t('city_'+c)}</h1><div class="hxstats"><span><b>${ks.length}</b> ${t('wPlaces')}</span>${w.t!=null?`<span>${t('cityNow',{c:t('city_'+c)})} · <b class="ltr">☀️ ${w.t}°C</b> <span class="ltr">(${w.mn}–${w.mx}°C)</span></span>`:''}</div></div></section>
 <div class="row" style="gap:8px"><button class="btn" data-act="xCityExp" data-id="${c}">${t('exploreCity',{c:t('city_'+c)})}</button><button class="btn sec" style="width:auto;padding:0 16px;flex:none" data-act="xCityMap" data-id="${c}" aria-label="${t('cityMap')}">${ic('map','currentColor',20)}</button></div>
 ${goldCard(c)}<div class="pgrid">${ks.map(k=>pCard(k)).join('')}</div>
 ${pl.length?`<div class="sec-title">${t('plT')}</div><div class="stack">${pl.map(k=>`<button class="list-item" data-act="go" data-v="plans"><div class="thumb" style="${thumbBg(PLANS[k][0][0][0],'#055C66',1)}">${ic('cal','#fff')}</div><div style="flex:1"><div class="b">${t(k)}</div><div class="xs muted">${t('nStops',{n:PLANS[k].flat().length})}</div></div></button>`).join('')}</div>`:''}</main>`};
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;
 if(a==='xCity')go('city',{id:d.id});else if(a==='xCityExp')go('explore',{city:d.id});else if(a==='xCityMap')go('explore',{city:d.id,mode:'map'})});
document.addEventListener('submit',e=>{if(e.target.matches&&e.target.matches('form[data-hq]')){e.preventDefault();const q=((document.getElementById('hq')||{}).value||'').trim().slice(0,60);go('explore',q?{q}:{})}});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD9 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS9 = r"""
/* ---------- v9 visual system ---------- */
:root{--r:18px;--sh1:0 1px 2px rgba(19,32,43,.05),0 8px 24px rgba(19,32,43,.06);--sh2:0 2px 4px rgba(19,32,43,.06),0 18px 40px rgba(19,32,43,.14);--grad:linear-gradient(135deg,#0A7F8A 0%,#055C66 55%,#043E46 100%);--gold-g:linear-gradient(135deg,#E9B65C,#C98A2E)}
body{background-color:var(--sand);background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'%3E%3Cpath d='M32 6l7 19 19 7-19 7-7 19-7-19-19-7 19-7z' fill='none' stroke='%23C98A2E' stroke-opacity='.07' stroke-width='1.2'/%3E%3C/svg%3E")}
#app{background:transparent}
.card,.list-item,.qa,.check,.opt{border-radius:var(--r);box-shadow:var(--sh1);border-color:rgba(230,223,210,.8)}
.btn{background:var(--grad);box-shadow:0 6px 18px rgba(5,92,102,.28);letter-spacing:.01em}
.btn.sec{background:#fff;box-shadow:var(--sh1)}.btn.dark{background:var(--ink)}
.pill{border-color:rgba(217,210,197,.9);box-shadow:0 1px 2px rgba(19,32,43,.04)}
.pill.on{background:var(--grad);border-color:transparent;color:#fff;box-shadow:0 4px 12px rgba(5,92,102,.25)}
.sec-title{font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif;font-size:19px;letter-spacing:-.01em}
.sec-title::before{width:10px;height:10px;border-radius:2px;transform:rotate(45deg);background:var(--gold-g);vertical-align:1px;margin-inline-end:10px}
.top{background:rgba(247,243,236,.82);backdrop-filter:saturate(1.4) blur(12px);-webkit-backdrop-filter:saturate(1.4) blur(12px)}
.nav{background:rgba(255,255,255,.88);backdrop-filter:saturate(1.6) blur(14px);-webkit-backdrop-filter:saturate(1.6) blur(14px);box-shadow:0 -8px 30px rgba(19,32,43,.06)}
.seg{border-radius:14px}.seg button.on{box-shadow:var(--sh1)}
input,select,textarea{border-radius:14px}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--teal);box-shadow:0 0 0 4px rgba(5,92,102,.12)}
.banner{background:var(--grad);box-shadow:0 10px 26px rgba(5,92,102,.25)}
.info{background:linear-gradient(135deg,#E6F2F1,#F1F7F6)}
/* hero */
.hx{position:relative;border-radius:28px;overflow:hidden;min-height:420px;color:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:18px;background:#0B3B41 url(photos/pyramids.webp) center/cover;box-shadow:var(--sh2);isolation:isolate}
.hxs{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;animation:hxf 24s infinite;z-index:-2}
.hxs:first-child{opacity:1}
@keyframes hxf{0%{opacity:0;transform:scale(1.08)}4%{opacity:1}25%{opacity:1}30%{opacity:0;transform:scale(1)}100%{opacity:0}}
.hxg{position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(4,30,36,.55) 0%,rgba(4,30,36,.05) 32%,rgba(4,30,36,.25) 55%,rgba(4,30,36,.88) 100%)}
.hxtop{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.hxchip{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.3);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-radius:999px;padding:7px 13px;font-weight:700;font-size:13px;color:#fff}
.hxchip.sm{padding:4px 10px;font-size:11.5px}
.hxbody{display:flex;flex-direction:column;gap:10px}
.hxk{font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;opacity:.9}
.hx h2,.chero h1{margin:0;font-size:40px;line-height:1.02;letter-spacing:-.02em;text-shadow:0 4px 24px rgba(0,0,0,.35)}
.hxq{display:flex;align-items:center;gap:10px;background:#fff;border-radius:18px;padding:6px 6px 6px 14px;box-shadow:0 12px 30px rgba(0,0,0,.25)}
[dir=rtl] .hxq{padding:6px 14px 6px 6px}
.hxq input{border:none!important;box-shadow:none!important;padding:0;height:44px;background:transparent;color:#13202B;font-size:15px;flex:1;min-width:0}
.hxq button{width:44px;height:44px;border-radius:14px;border:none;background:var(--gold-g);display:grid;place-items:center;flex:none}
.hxstats{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;opacity:.95}.hxstats b{font-size:15px}
@media(prefers-reduced-motion:reduce){.hxs{animation:none}}
/* trust strip */
.trust{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:12px}
.trust .tr{display:flex;align-items:center;gap:8px;background:#fff;border:1px solid rgba(230,223,210,.8);border-radius:14px;padding:10px;font-size:12px;font-weight:700;line-height:1.25;box-shadow:var(--sh1);color:var(--ink)}
.trust .tr svg{flex:none;width:30px;height:30px;padding:6px;border-radius:10px;background:var(--teal-l);color:var(--teal)}
.trust .tr:nth-child(2) svg{background:#FBF1DC;color:#9A6412}.trust .tr:nth-child(3) svg{background:#FDE8E0;color:#C2410C}
/* colourful quick actions */
body[data-view=home] .grid3 .qa{gap:8px;font-size:12.5px}
body[data-view=home] .grid3 .qa svg{width:44px;height:44px;padding:10px;border-radius:14px;stroke:#fff;background:var(--grad);box-shadow:0 6px 14px rgba(5,92,102,.25)}
body[data-view=home] .grid3 .qa:nth-child(2) svg{background:linear-gradient(135deg,#F59E0B,#C2410C);box-shadow:0 6px 14px rgba(194,65,12,.25)}
body[data-view=home] .grid3 .qa:nth-child(3) svg{background:linear-gradient(135deg,#8B5CF6,#5B21B6);box-shadow:0 6px 14px rgba(91,33,182,.25)}
body[data-view=home] .grid3 .qa:nth-child(4) svg{background:var(--gold-g);box-shadow:0 6px 14px rgba(201,138,46,.3)}
body[data-view=home] .grid3 .qa:nth-child(5) svg{background:linear-gradient(135deg,#3B82F6,#1D4ED8);box-shadow:0 6px 14px rgba(29,78,216,.25)}
body[data-view=home] .grid3 .qa:nth-child(6) svg{background:linear-gradient(135deg,#F97316,#B91C1C);box-shadow:0 6px 14px rgba(185,28,28,.25)}
body[data-view=home] .grid3 .qa:nth-child(7) svg{background:linear-gradient(135deg,#14B8A6,#0F766E);box-shadow:0 6px 14px rgba(15,118,110,.25)}
body[data-view=home] .grid3 .qa:nth-child(8) svg{background:linear-gradient(135deg,#F43F5E,#BE123C);box-shadow:0 6px 14px rgba(190,18,60,.25)}
body[data-view=home] .grid3 .qa:nth-child(9) svg{background:linear-gradient(135deg,#22C55E,#15803D);box-shadow:0 6px 14px rgba(21,128,61,.25)}
body[data-view=home] .grid3 .qa{height:96px}
/* sections & rails */
.sech{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:6px}
.rail{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 12px;margin:0 -16px;padding-inline:16px;scrollbar-width:none}
.rail::-webkit-scrollbar{display:none}.rail>*{scroll-snap-align:start;flex:none}
.dcard{position:relative;width:150px;height:210px;border-radius:22px;overflow:hidden;border:none;padding:0;color:#fff;text-align:start;box-shadow:var(--sh1);background:#0B3B41}
.dcard img,.pimg img,.plimg img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
.dcard:hover img,.pcard:hover .pimg img{transform:scale(1.06)}
.pgrad{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,30,36,0) 40%,rgba(4,30,36,.85) 100%)}
.dcard .dn{position:absolute;inset-inline:14px;bottom:34px;font-weight:800;font-size:17px;line-height:1.15;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}
.dcard .dc{position:absolute;inset-inline:14px;bottom:14px;font-size:12px;opacity:.9}
/* photo place cards */
.pgrid{display:grid;grid-template-columns:1fr;gap:14px}
.pcard{display:flex;flex-direction:column;border:1px solid rgba(230,223,210,.8);border-radius:22px;overflow:hidden;background:#fff;padding:0;text-align:start;box-shadow:var(--sh1);width:100%;transition:transform .15s ease,box-shadow .15s ease}
.pcard:hover{transform:translateY(-3px);box-shadow:var(--sh2)}.pcard:active{transform:scale(.98)}
.pimg{position:relative;height:180px;overflow:hidden;color:#fff}
.pcard.w{width:240px}.pcard.w .pimg{height:150px}.pcard.sm{width:160px}.pcard.sm .pimg{height:120px}
.pic{position:absolute;inset:0;display:grid;place-items:center;opacity:.9}
.pover{position:absolute;inset-inline:14px;bottom:12px}
.pn{font-weight:800;font-size:17px;line-height:1.2;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif;text-shadow:0 2px 10px rgba(0,0,0,.35)}
.pcard.sm .pn{font-size:14px}.pa{font-size:12px;opacity:.92;margin-top:2px}
.popen{position:absolute;top:10px;inset-inline-start:10px;font-size:11px;font-weight:800;padding:4px 9px;border-radius:999px;background:rgba(185,28,28,.88);color:#fff}
.popen.on{background:rgba(14,122,58,.9)}
.pfav{position:absolute;top:10px;inset-inline-end:10px;width:28px;height:28px;border-radius:14px;display:grid;place-items:center;background:rgba(244,63,94,.92)}
.pmeta{display:flex;align-items:center;gap:6px;padding:0 14px;min-height:44px;font-size:12.5px;color:var(--muted)}
.pmeta .pm{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ptag{flex:none;font-size:11.5px;font-weight:800;padding:4px 8px;border-radius:9px;background:var(--teal-l);color:var(--teal-d)}
.ptag.g{background:var(--gold-l);color:#7A4E10}
/* golden hour */
.sunc{margin-top:16px;border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#F59E0B 0%,#EA580C 45%,#9D174D 100%);box-shadow:0 14px 34px rgba(234,88,12,.28);display:flex;flex-direction:column;gap:12px;position:relative;overflow:hidden}
.sunc::after{content:'';position:absolute;width:220px;height:220px;border-radius:50%;inset-inline-end:-60px;top:-90px;background:radial-gradient(circle,rgba(255,224,138,.45),rgba(255,224,138,0) 70%)}
.sunh{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}.sunt{font-weight:800;font-size:19px;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}
.up{text-transform:uppercase;letter-spacing:.06em;opacity:.9}
.sunr{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.sunr>div{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.25);border-radius:16px;padding:10px 12px;display:flex;flex-direction:column;gap:2px}
.sunr b{font-size:24px;font-family:'Space Grotesk',sans-serif}.sunr svg{vertical-align:-2px}
/* plans */
.plgrid{display:grid;grid-template-columns:1fr;gap:16px;align-items:start}
.plc{background:#fff;border:1px solid rgba(230,223,210,.8);border-radius:24px;overflow:hidden;box-shadow:var(--sh1)}
.plimg{position:relative;height:190px;display:grid;gap:3px;color:#fff;background:#0B3B41;overflow:hidden;grid-template-rows:minmax(0,1fr)}
.plimg img{position:static;min-height:0}
.plimg.n2{grid-template-columns:1fr 1fr}.plimg.n3{grid-template-columns:2fr 1fr;grid-template-rows:minmax(0,1fr) minmax(0,1fr)}.plimg.n3 img:first-child{grid-row:1/3}
.plimg .pover{display:flex;flex-direction:column;gap:4px;align-items:flex-start}.plimg .pn{font-size:21px}
.plbody{padding:14px 16px 16px;display:flex;flex-direction:column;gap:10px}
.pld .up{color:var(--gold);opacity:1}
.tl{list-style:none;margin:6px 0 0;padding:0;position:relative}
.tl li{display:flex;gap:10px;align-items:baseline;padding:4px 0 4px 18px;position:relative;font-size:13.5px}
[dir=rtl] .tl li{padding:4px 18px 4px 0}
.tl li::before{content:'';position:absolute;inset-inline-start:3px;top:11px;width:8px;height:8px;border-radius:4px;background:var(--teal);box-shadow:0 0 0 3px var(--teal-l)}
.tl li+li::after{content:'';position:absolute;inset-inline-start:6.5px;top:-8px;height:16px;width:1.5px;background:var(--line)}
.tl .tm{font-weight:800;color:var(--teal);min-width:44px;font-size:12.5px}
/* city page */
.chero{position:relative;border-radius:28px;overflow:hidden;min-height:340px;color:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:16px 18px 20px;background-size:cover;background-position:center;box-shadow:var(--sh2);isolation:isolate}
.chero .hxg{z-index:-1}.chtop{display:flex;justify-content:space-between}
.glass{background:rgba(255,255,255,.2)!important;border:1px solid rgba(255,255,255,.35)!important;color:#fff!important;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.glass svg{stroke:#fff}
body[data-view=city] main{padding-top:12px}
/* place page */
body[data-view=place] .hero-photo{border-radius:26px;min-height:300px;box-shadow:var(--sh2)}
body[data-view=place] .hero-photo h2,body[data-view=place] .hero-photo .h-display{font-size:30px}
/* sidebar & nav polish */
.nav button.on{color:var(--teal)}
@media(min-width:600px){.pgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.plgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.dcard{width:190px;height:250px}.pcard.w{width:280px}.hx{min-height:460px}}
@media(min-width:1024px){
 .hx{min-height:520px;padding:28px 34px}.hx h2,.chero h1{font-size:64px}.hxq{max-width:560px}.hxbody{gap:14px}
 .chero{min-height:440px;padding:24px 32px 32px}
 .rail{margin:0;padding-inline:2px}
 .pgrid{grid-template-columns:repeat(3,minmax(0,1fr))}.pimg{height:200px}
 .trust{gap:12px}.trust .tr{padding:14px;font-size:13.5px}
 body[data-view=home] .grid3 .qa{height:118px}
 .nav{background:linear-gradient(180deg,#fff 0%,#FBF8F2 100%);box-shadow:none}
 .nav button.on{background:var(--grad);color:#fff}.nav button.on svg{stroke:#fff}
 .sunc{flex-direction:row;align-items:center;gap:24px;padding:22px 28px}.sunc>.xs{max-width:260px}.sunr{flex:1}
}
@media(min-width:1440px){.pgrid{grid-template-columns:repeat(4,minmax(0,1fr))}.plgrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
html.dark body{background-image:none}
html.dark .trust .tr,html.dark .pcard,html.dark .plc{background:#16242D;border-color:var(--line);color:var(--ink)}
html.dark .top{background:rgba(15,26,33,.82)}html.dark .btn.sec{background:#16242D}
html.dark .info{background:#123A3D}
@media(min-width:1024px){html.dark .nav{background:#0F1A21}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS9 + s[_si:]
