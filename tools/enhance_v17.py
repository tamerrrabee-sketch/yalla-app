# Iteration 14: guide profile, bookings empty state, before-you-go progress.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

# guide profile hero
_gs = s.index("V.guide=()=>{const g=GUIDES.find(x=>x.id===view.p.id);return topbar(S.lang==='ar'?g.ar:g.name)+`<main class=\"stack\"><div class=\"card row\">")
_ge = s.index("<div class=\"card\"><div class=\"b\">${t('about')}</div>", _gs)
s = s[:_gs] + """V.guide=()=>{const g=GUIDES.find(x=>x.id===view.p.id);const nm=S.lang==='ar'?g.ar:g.name;return topbar(nm)+`<main class="stack"><section class="ghero"><span class="spglow"></span><div class="gav">${nm[0]}<span class="gok">${ic('shield','#fff',14)}</span></div><div class="gnm">${nm}</div><div class="small" style="opacity:.92">${L(g.svc)}</div><div class="gstats"><div><b class="ltr">★ ${g.rating}</b><span>${g.n} · ${t('sampleRating')}</span></div><div><b class="ltr">${g.langs.length}</b><span>${t('langs')}</span></div><div><b class="ltr">${egp(g.price)}</b><span>${t('p2')}</span></div></div></section>
 """ + s[_ge:]
rep1("""<button class="btn" data-act="bookGuide" data-id="${g.id}">${t('book')} · ${egp(g.price)}</button></main>`};""",
     """<button class="btn gold gbook" data-act="bookGuide" data-id="${g.id}">${t('book')} · ${egp(g.price)}</button></main>`};""")
# bookings empty state
rep1(""":`<div class="card empty">${t('noBookings')}<div style="margin-top:12px"><button class="btn sm" data-act="go" data-v="guides">${t('findGuide')}</button></div></div>`}</main>`;""",
     """:`<div class="bkempty"><div class="tkt"><span>🎟</span><b>${t('noBookings')}</b></div><div class="sunt" style="font-size:16px">${t('bkHowT')}</div><ol class="bkhow">${['bkHow1','bkHow2','bkHow3'].map((k,i)=>`<li><span>${i+1}</span>${t(k)}</li>`).join('')}</ol><button class="btn gold" data-act="go" data-v="guides">${t('findGuide')} →</button></div>`}</main>`;""")
MOD18 = r"""
// ---------------- iteration 14: before-you-go progress ----------------
{const _vb=V.before;V.before=()=>{const h=_vb(),n=tl('bgList').length,dn=tl('bgList').filter((_,i)=>S.todo[i]).length,pc=n?dn/n:0,C=2*Math.PI*26;
 return h.replace('<main class="stack">',`<main class="stack"><div class="bgprog"><svg viewBox="0 0 64 64" width="64" height="64"><circle cx="32" cy="32" r="26" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="7"/><circle cx="32" cy="32" r="26" fill="none" stroke="#E9B65C" stroke-width="7" stroke-linecap="round" stroke-dasharray="${(C*pc).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 32 32)"/></svg><div><div class="sunt">${t('bgT')}</div><div class="small" style="opacity:.92">${t('bgDone',{a:dn,b:n})}</div></div><b class="bgpc ltr">${Math.round(pc*100)}%</b></div>`)}}
document.addEventListener('change',e=>{if(e.target.matches&&e.target.matches('[data-xchk="todo"]')&&view.name==='before')setTimeout(()=>render(),0)});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD18 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
CSS20 = r"""
/* ---------- iteration 14 ---------- */
.ghero{position:relative;overflow:hidden;border-radius:26px;padding:24px 18px 18px;color:#fff;text-align:center;display:flex;flex-direction:column;align-items:center;gap:6px;background:linear-gradient(135deg,#0A7F8A,#055C66 50%,#0B1437);box-shadow:var(--sh2)}
.gav{position:relative;width:92px;height:92px;border-radius:30px;display:grid;place-items:center;font-size:40px;font-weight:900;background:var(--gold-g);color:#1E1406;font-family:'Space Grotesk',sans-serif;box-shadow:0 12px 30px rgba(0,0,0,.3)}
.gok{position:absolute;bottom:-6px;inset-inline-end:-6px;width:30px;height:30px;border-radius:15px;background:#16A34A;display:grid;place-items:center;border:3px solid #055C66}
.gnm{font-size:26px;font-weight:800;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif;margin-top:6px}
.gstats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;width:100%;margin-top:10px}
.gstats>div{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);border-radius:16px;padding:10px 6px;display:flex;flex-direction:column;gap:2px}.gstats b{font-size:16px}.gstats span{font-size:11px;opacity:.88}
@media(max-width:1023px){.gbook{position:sticky;bottom:96px;z-index:5}}
.bkempty{display:flex;flex-direction:column;gap:14px;padding:20px;border-radius:24px;background:#fff;box-shadow:var(--sh1)}
.bkempty .tkt{display:flex;align-items:center;gap:14px;padding:18px;border-radius:18px;color:#fff;background:linear-gradient(135deg,#C98A2E,#9A6412);position:relative}
.bkempty .tkt span{font-size:34px}.bkempty .tkt::before,.bkempty .tkt::after{content:'';position:absolute;top:50%;width:18px;height:18px;margin-top:-9px;border-radius:50%;background:#fff}.bkempty .tkt::before{left:-9px}.bkempty .tkt::after{right:-9px}
.bkhow{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.bkhow li{display:flex;gap:12px;align-items:center;font-size:14px}.bkhow li span{width:30px;height:30px;border-radius:10px;display:grid;place-items:center;font-weight:800;background:var(--teal-l);color:var(--teal-d);flex:none}
.bgprog{display:flex;align-items:center;gap:14px;padding:16px 18px;border-radius:24px;color:#fff;background:linear-gradient(135deg,#7C3AED,#0A7F8A);box-shadow:var(--sh2)}
.bgprog>div{flex:1}.bgpc{font-size:28px;font-family:'Space Grotesk',sans-serif}
html.dark .bkempty{background:#16242D}html.dark .bkempty .tkt::before,html.dark .bkempty .tkt::after{background:#16242D}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS20 + s[_si:]

# ---------- iteration 15: load the map library only when a map is on screen ----------
rep1("""<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="" media="print" onload="this.media='all'">""", "")
rep1("""<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin="" defer></script>""", "")
MOD19 = r"""
// ---------------- iteration 15: lazy map library ----------------
let _lfLoad=null;
function ensureLeaflet(){if(window.L)return Promise.resolve();if(_lfLoad)return _lfLoad;_lfLoad=new Promise((ok,no)=>{const c=document.createElement('link');c.rel='stylesheet';c.href='https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';c.crossOrigin='';document.head.appendChild(c);const sc=document.createElement('script');sc.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';sc.crossOrigin='';sc.onload=ok;sc.onerror=()=>{_lfLoad=null;no()};document.head.appendChild(sc)});return _lfLoad}
{const _r15=render;render=function(){_r15();if(!window.L&&(document.getElementById('lmap')||document.getElementById('dmap')))ensureLeaflet().then(()=>{initMap();if(typeof drawDayMap==='function')drawDayMap()}).catch(()=>{})}}
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD19 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

# ---------- iteration 16: deep links for places and cities, keyboard focus on new components ----------
rep1("if(q&&V[q]&&S.onboarded){view={name:q,p:{}};", "if(q&&V[q]&&S.onboarded){const qi=new URLSearchParams(location.search).get('id');view={name:q,p:qi&&/^[a-z0-9_-]{1,30}$/.test(qi)&&(q!=='place'||PLACES[qi])?{id:qi}:{}};")
rep1("navigator.share({title:L(p),text:txt,url:location.href.split('?')[0]})", "navigator.share({title:L(p),text:txt,url:location.href.split(/[?#]/)[0]+'?go=place&id='+d.id})")
CSS21 = r"""
/* ---------- iteration 16 ---------- */
.pcard:focus-visible,.dcard:focus-visible,.sbub:focus-visible .sring,.sgi:focus-visible,.sgadd:focus-visible,.nowi:focus-visible,.spc:focus-visible,.stamp:focus-visible,.spcta:focus-visible,.fx:focus-visible,.emt:focus-visible,.hxq button:focus-visible,.pch:focus-visible{outline:3px solid #E9B65C;outline-offset:3px}
.mnode:focus-visible circle:nth-of-type(3){stroke:#fff;stroke-width:5}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS21 + s[_si:]
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    "{const qp=new URLSearchParams(location.search),q=qp.get('go'),qi=qp.get('id');if(q&&S.onboarded){const okId=qi&&/^[a-z0-9_-]{1,30}$/.test(qi)?qi:null;if((q==='place'&&!(okId&&PLACES[okId]))||(q==='city'&&!(okId&&CITY_KEYS.includes(okId)))||!V[q]){view={name:'home',p:{}};stack=[]}else{view={name:q,p:okId?{id:okId}:{}};stack=[{name:'home',p:{}}]}}}\n"
    "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
CSS22 = r"""
/* ---------- iteration 17: tablet ---------- */
@media(min-width:600px) and (max-width:1023px){
 .emap svg{max-height:440px;width:auto;max-width:100%;margin:0 auto}
 .hside{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:16px}.hside .sunc{grid-column:1/-1}.hside .sunc,.hside .wk,.hside .fx{margin-top:0}
 .hside .fx .fxr{grid-template-columns:repeat(2,minmax(0,1fr))}
 .hx h2{font-size:52px}
}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS22 + s[_si:]
