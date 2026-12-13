# Yalla v10: stories, 7-day weather, exchange rates, trip summary, new welcome, help, tools and guides visuals, reveal animation.
import json as _json10, importlib.util as _ilu10
_sp10 = _ilu10.spec_from_file_location('v10text', str(ROOT / 'tools' / 'enhance_v10_text.py'))
_x10 = _ilu10.module_from_spec(_sp10); _sp10.loader.exec_module(_x10)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T10 = {l: {} for l in _LANGS}
for _src, _new in ((_x10.X, True), (_x10.OVERRIDE, False)):
    for _k, _v in _src.items():
        if _new:
            assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
        for _l, _txt in zip(_LANGS, _v):
            assert _txt.strip(), _k + ' ' + _l
            _T10[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T10=" + _json10.dumps(_T10, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T10).forEach(l=>Object.assign(T3[l],T10[l]));\nfunction t(k,v){let s=(T3[")

# home: stories under the hero, weather week + exchange rates after golden hour
rep1("${heroV9()}${trustV9()}", "${heroV9()}${storiesV10()}${trustV9()}")
rep1("h+=goldCard(homeCity());", "h+=goldCard(homeCity())+wk7()+fxV10();")

# my trip: summary card with photo and progress ring
rep1("""return topbar(t('tripT'),{noBack:true})+`<main><div class="scroll-x">${S.itin.map(""",
     """return topbar(t('tripT'),{noBack:true})+`<main>${tripHeroV10(d)}<div class="scroll-x">${S.itin.map(""")

# help: bold SOS card and coloured emergency tiles
_hs = s.index("""<main class="stack"><div class="card" style="background:var(--sos-l);border-color:#F5C8B2">""")
_he = s.index("""<div class="row"><button class="btn sec" style="flex:1" data-act="go" data-v="bookings">""", _hs)
s = s[:_hs] + """<main class="stack"><div class="sosc"><div class="sosi"><span></span><span></span>SOS</div><div><div class="b" style="font-size:18px">${t('sosHold')}</div><div class="small" style="opacity:.94;line-height:1.45;margin-top:4px">${t('sosHoldD')}</div></div></div>
 <div class="sec-title" style="margin:6px 0 0">${t('emergency')}</div><div class="emg">${[['police','122','#1D4ED8','#3B82F6'],['ambulance','123','#B91C1C','#F43F5E'],['touristPolice','126','#055C66','#14B8A6'],['complaints','19654','#9A6412','#E9B65C']].map(([k,n,a,b])=>`<a class="emt" href="tel:${n}" style="background:linear-gradient(135deg,${b},${a})">${ic('phone','#fff',18)}<b class="ltr">${n}</b><span>${t(k)}</span></a>`).join('')}</div><div class="xs muted">${t('verifyNums')}</div>
 """ + s[_he:]

# welcome: full-screen photos
_ws = s.index("V.welcome=()=>`")
_we = s.index("const prog=n=>", _ws)
s = s[:_ws] + """V.welcome=()=>`<main class="wel">${['pyramids','karnak','abusimbel','philae'].map((k,i)=>`<div class="hxs" style="background-image:url(photos/${k}.webp);animation-delay:${i*6}s"></div>`).join('')}<span class="hxg"></span>
 <div class="row between"><span></span><button class="lang glass" data-act="lang">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}</button></div>
 <div class="welc"><img src="${LOGO}" alt="Yalla logo" class="wlogo"><div class="hxk" style="letter-spacing:.22em">${t('appTag')}</div><h1 class="h-display">${t('heroT')}</h1></div>
 <div class="wcards">${[['shield','p1'],['tag','p2'],['chat','p3']].map(([i,k])=>`<div class="wcard">${ic(i,'#fff',22)}<div><div class="b">${t(k)}</div><div class="xs" style="opacity:.9;margin-top:2px;line-height:1.4">${t(k+'d')}</div></div></div>`).join('')}</div>
 <div class="stack"><button class="btn gold" data-act="go" data-v="ob1">${t('getStarted')} →</button><button class="btn ghost" data-act="skipOb">${t('skip')}</button></div></main>`;
""" + s[_we:]

MOD10 = r"""
// ---------------- v10: stories, week weather, rates, trip summary, reveal ----------------
function storiesV10(){return `<div class="stories" aria-label="${t('storiesT')}">${CITY_KEYS.map(c=>`<button class="sbub" data-act="xStory" data-id="${c}"><span class="sring"><span style="background-image:url(photos/${CITY_IMG[c]}-t.webp)"></span></span><span class="sl">${t('city_'+c)}</span></button>`).join('')}</div>`}
function storyOpen(c){const ks=Object.keys(PLACES).filter(k=>cityOf(k)===c&&PHOTOS[k]);if(!ks.length)return;storyClose();const o=document.createElement('div');o.className='story';o.id='story';o.setAttribute('role','dialog');o.setAttribute('aria-modal','true');document.body.appendChild(o);LIVE.st={c,ks,i:0};storyShow()}
function storyShow(){const st=LIVE.st,o=document.getElementById('story');if(!st||!o)return;const k=st.ks[st.i],p=PLACES[k];
 o.innerHTML=`<div class="stimg" style="background-image:url(photos/${k}.webp)"></div><span class="hxg"></span><div class="stbars">${st.ks.map((_,j)=>`<span class="${j<st.i?'done':j===st.i?'on':''}"><i></i></span>`).join('')}</div><div class="sthead"><span class="stav" style="background-image:url(photos/${CITY_IMG[st.c]}-t.webp)"></span><b>${t('city_'+st.c)}</b><span style="flex:1"></span><button class="stx" data-act="xStClose" aria-label="${t('back')}">${ic('x','#fff',24)}</button></div><button class="stnav l" data-act="xStPrev" aria-label="‹"></button><button class="stnav r" data-act="xStNext" aria-label="›"></button><div class="stbody"><div class="pn" style="font-size:30px">${esc(L(p))}</div><div class="pa">${esc(L(p.area))}${p.hours?` · <span class="ltr">${p.hours}</span>`:''}${p.entry?` · <span class="ltr">${egp(p.entry)}</span>`:''}</div>${p.desc?`<div class="small" style="opacity:.94;line-height:1.5;margin-top:8px">${esc(L(p.desc))}</div>`:''}<button class="btn gold" style="margin-top:14px" data-act="xStOpen" data-id="${k}">${t('stOpen')} →</button></div>`;
 clearTimeout(LIVE.stT);LIVE.stT=setTimeout(()=>storyStep(1),6000)}
function storyStep(n){const st=LIVE.st;if(!st)return;st.i=Math.max(0,st.i+n);if(st.i>=st.ks.length){storyClose();return}storyShow()}
function storyClose(){clearTimeout(LIVE.stT);LIVE.st=null;const o=document.getElementById('story');if(o)o.remove()}
function wk7(){const c=homeCity(),ck='yalla-wk7-'+c;LIVE.wk7=LIVE.wk7||{};let d=LIVE.wk7[c];
 if(!d){try{const x=JSON.parse(localStorage.getItem(ck)||'null');if(x&&Date.now()-x.at<3*3600e3&&x.d[0][0]>=new Date().toISOString().slice(0,10))d=LIVE.wk7[c]=x.d}catch(_){}}
 if(!d){if(LIVE.wk7l!==c){LIVE.wk7l=c;const [la,lo]=CITY_C[c];fetch(`https://api.open-meteo.com/v1/forecast?latitude=${la}&longitude=${lo}&daily=temperature_2m_max,temperature_2m_min,weather_code&forecast_days=7&timezone=Africa%2FCairo`).then(r=>r.json()).then(j=>{const d=j.daily.time.map((x,i)=>[x,Math.round(j.daily.temperature_2m_max[i]),Math.round(j.daily.temperature_2m_min[i]),j.daily.weather_code[i]]);LIVE.wk7[c]=d;try{localStorage.setItem(ck,JSON.stringify({at:Date.now(),d}))}catch(_){}if(view.name==='home')render()}).catch(()=>{})}return ''}
 const hi=Math.max(...d.map(x=>x[1])),lo=Math.min(...d.map(x=>x[2]));
 return `<div class="wk"><div class="wkh"><div><div class="xs up">${t('city_'+c)}</div><div class="sunt">${t('wk7T')}</div></div><span class="wkbig ltr">${wxIcon(d[0][3])} ${d[0][1]}°</span></div><div class="wkrow">${d.map(([dt,mx,mn,cd],i)=>`<div class="wkd${i===0?' on':''}"><span class="xs">${i===0?t('today'):new Date(dt+'T12:00').toLocaleDateString(LOCALE[S.lang]||'en-GB',{weekday:'short'})}</span><span class="wki">${wxIcon(cd)}</span><b class="ltr">${mx}°</b><span class="wkbar"><i style="height:${Math.round(20+60*(mx-lo)/Math.max(1,hi-lo))}%"></i></span><span class="xs ltr" style="opacity:.75">${mn}°</span></div>`).join('')}</div></div>`}
function fxV10(){return `<button class="fx" data-act="go" data-v="rates"><div class="fxh"><span class="sunt">${t('fxT')}</span><span class="fxa">→</span></div><div class="fxr">${[['USD','🇺🇸'],['EUR','🇪🇺'],['SAR','🇸🇦'],['GBP','🇬🇧']].map(([c,f])=>RATES[c]?`<div><span class="xs">${f} 1 ${c}</span><b class="ltr">${(1/RATES[c]).toFixed(2)}</b><span class="xs">EGP</span></div>`:'').join('')}</div></button>`}
function tripHeroV10(d){const all=S.itin.flat().filter(a=>PLACES[a.id]),sights=[...new Set(all.map(a=>a.id))].filter(k=>PLACES[k].cat==='sight'),vis=sights.filter(k=>S.visited.includes(k)).length,first=(S.itin[d]||[]).find(a=>PHOTOS[a.id])||all.find(a=>PHOTOS[a.id]),pct=sights.length?vis/sights.length:0,C=2*Math.PI*30,fees=all.reduce((a,x)=>a+(PLACES[x.id].entry||0),0);
 return `<section class="trh" style="background-image:url(photos/${first?first.id:'pyramids'}.webp)"><span class="hxg"></span><div class="trb"><div style="flex:1;min-width:0"><div class="hxk">${t('dayOf',{a:d+1,b:S.itin.length})}</div><div class="trt">${t('tripT')}</div><div class="hxstats"><span>${t('nStops',{n:all.length})}</span>${fees?`<span class="ltr">${egp(fees)}</span>`:''}</div></div><div class="ring"><svg viewBox="0 0 72 72" width="76" height="76"><circle cx="36" cy="36" r="30" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="7"/><circle cx="36" cy="36" r="30" fill="none" stroke="#E9B65C" stroke-width="7" stroke-linecap="round" stroke-dasharray="${(C*pct).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 36 36)"/></svg><div><b class="ltr">${vis}/${sights.length}</b><span>${t('visited')}</span></div></div></div></section>`}
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;
 if(a==='xStory')storyOpen(d.id);else if(a==='xStClose')storyClose();else if(a==='xStNext')storyStep(1);else if(a==='xStPrev')storyStep(-1);else if(a==='xStOpen'){storyClose();go('place',{id:d.id})}});
document.addEventListener('keydown',e=>{if(!LIVE.st)return;if(e.key==='Escape')storyClose();else if(e.key==='ArrowRight')storyStep(document.documentElement.dir==='rtl'?-1:1);else if(e.key==='ArrowLeft')storyStep(document.documentElement.dir==='rtl'?1:-1)});
{const _r10=render;render=function(){const fresh=LIVE.rvLast!==view.name+JSON.stringify(view.p.id||'');LIVE.rvLast=view.name+JSON.stringify(view.p.id||'');_r10();
 if(!fresh||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches||document.documentElement.classList.contains('y-rm'))return;
 try{const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}}),{rootMargin:'0px 0px -20px 0px'});document.querySelectorAll('main .pcard,main .dcard,main .plc,main .sunc,main .wk,main .fx,main .card,main .list-item,main .emt').forEach(el=>{el.classList.add('rv');io.observe(el)})}catch(_){}}}
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD10 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS10 = r"""
/* ---------- v10 ---------- */
.rv{opacity:0;transform:translateY(16px)}.rv.in{opacity:1;transform:none;transition:opacity .55s ease,transform .55s cubic-bezier(.2,.7,.2,1)}
/* stories */
.stories{display:flex;gap:14px;overflow-x:auto;padding:14px 2px 4px;scrollbar-width:none}.stories::-webkit-scrollbar{display:none}
.sbub{flex:none;border:none;background:none;padding:0;display:flex;flex-direction:column;align-items:center;gap:6px;width:72px}
.sring{width:70px;height:70px;border-radius:50%;padding:3px;background:conic-gradient(from 210deg,#E9B65C,#EA580C,#BE123C,#6D28D9,#0A7F8A,#E9B65C);display:block;transition:transform .2s}
.sbub:hover .sring{transform:scale(1.06)}
.sring span{display:block;width:100%;height:100%;border-radius:50%;border:3px solid var(--sand);background-size:cover;background-position:center}
.sl{font-size:11.5px;font-weight:700;text-align:center;line-height:1.2;color:var(--ink)}
.story{position:fixed;inset:0;z-index:80;background:#000;color:#fff;display:flex;flex-direction:column;justify-content:flex-start;padding:12px 16px 28px;isolation:isolate;animation:stIn .25s ease-out}
@keyframes stIn{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}
.stimg{position:absolute;inset:0;z-index:-2;background-size:cover;background-position:center;animation:stK 6s linear forwards}
@keyframes stK{from{transform:scale(1.02)}to{transform:scale(1.12)}}
.story .hxg{z-index:-1}
.stbars{display:flex;gap:4px;position:relative;z-index:2}.stbars span{flex:1;height:3px;border-radius:2px;background:rgba(255,255,255,.35);overflow:hidden}
.stbars span i{display:block;height:100%;width:0;background:#fff}.stbars span.done i{width:100%}.stbars span.on i{animation:stP 6s linear forwards}
@keyframes stP{to{width:100%}}
.sthead{display:flex;align-items:center;gap:10px;margin-top:12px;position:relative;z-index:2}.stav{width:36px;height:36px;border-radius:50%;background-size:cover;border:2px solid #fff}
.stx{border:none;background:rgba(255,255,255,.18);width:42px;height:42px;border-radius:21px;display:grid;place-items:center}
.stnav{position:absolute;top:90px;bottom:220px;width:40%;border:none;background:transparent;z-index:1}.stnav.l{inset-inline-start:0}.stnav.r{inset-inline-end:0}
.stbody{position:relative;z-index:2;max-width:560px;margin-top:auto}
.btn.gold{background:var(--gold-g);color:#1E1406;box-shadow:0 10px 24px rgba(201,138,46,.4)}
.btn.ghost{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.4);box-shadow:none;backdrop-filter:blur(8px)}
@media(min-width:1024px){.story{padding:28px 15vw 48px}}
@media(prefers-reduced-motion:reduce){.stimg,.story{animation:none}}
/* week weather */
.wk{margin-top:16px;border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#0EA5E9 0%,#2563EB 55%,#1E3A8A 100%);box-shadow:0 14px 34px rgba(37,99,235,.28)}
.wkh{display:flex;justify-content:space-between;align-items:center}.wkbig{font-size:30px;font-weight:800;font-family:'Space Grotesk',sans-serif}
.wkrow{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin-top:12px}
.wkd{display:flex;flex-direction:column;align-items:center;gap:4px;padding:8px 2px;border-radius:14px}.wkd.on{background:rgba(255,255,255,.18)}
.wki{font-size:20px}.wkd b{font-size:14px}
.wkbar{width:6px;height:36px;border-radius:3px;background:rgba(255,255,255,.2);display:flex;align-items:flex-end;overflow:hidden}.wkbar i{display:block;width:100%;border-radius:3px;background:linear-gradient(#FDE68A,#F59E0B)}
/* exchange rates */
.fx{margin-top:16px;width:100%;text-align:start;border:none;border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#10B981 0%,#047857 60%,#064E3B 100%);box-shadow:0 14px 34px rgba(4,120,87,.28)}
.fxh{display:flex;justify-content:space-between;align-items:center}.fxa{font-size:20px}
.fxr{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}
.fxr>div{background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.22);border-radius:14px;padding:10px 6px;display:flex;flex-direction:column;align-items:center;gap:2px}
.fxr b{font-size:18px;font-family:'Space Grotesk',sans-serif}
/* trip summary */
.trh{position:relative;border-radius:26px;overflow:hidden;min-height:170px;color:#fff;background-size:cover;background-position:center;margin-bottom:14px;box-shadow:var(--sh2);isolation:isolate;display:flex;align-items:flex-end}
.trh .hxg{z-index:-1;background:linear-gradient(180deg,rgba(4,30,36,.15),rgba(4,30,36,.85))}
.trb{display:flex;align-items:flex-end;gap:14px;padding:18px;width:100%}.trt{font-size:28px;font-weight:800;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif;margin:2px 0 6px}
.ring{position:relative;flex:none;width:76px;height:76px}.ring>div{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.1}.ring b{font-size:16px}.ring span{font-size:10px;opacity:.9}
body[data-view=trip] main .card{border-radius:20px}
/* help */
.sosc{display:flex;gap:16px;align-items:center;border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#F97316 0%,#DC2626 55%,#991B1B 100%);box-shadow:0 14px 34px rgba(220,38,38,.3)}
.sosi{position:relative;flex:none;width:70px;height:70px;border-radius:35px;background:#fff;color:#C2410C;font-weight:900;display:grid;place-items:center;font-size:17px}
.sosi span{position:absolute;inset:0;border-radius:50%;border:2px solid rgba(255,255,255,.8);animation:sosP 2.2s ease-out infinite}.sosi span+span{animation-delay:1.1s}
@keyframes sosP{from{transform:scale(1);opacity:.9}to{transform:scale(1.7);opacity:0}}
.emg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.emt{display:flex;flex-direction:column;gap:2px;padding:14px;border-radius:20px;color:#fff;text-decoration:none;box-shadow:0 10px 24px rgba(19,32,43,.15);transition:transform .15s}.emt:active{transform:scale(.97)}
.emt b{font-size:28px;font-family:'Space Grotesk',sans-serif;margin-top:4px}.emt span{font-size:12.5px;font-weight:700;opacity:.95}
@media(min-width:1024px){.emg{grid-template-columns:repeat(4,minmax(0,1fr))}}
/* tools: bold colour icons */
.tgrid .qa svg{width:44px!important;height:44px!important;padding:10px!important;border-radius:14px!important;stroke:#fff!important;background:var(--grad)!important;box-shadow:0 6px 14px rgba(5,92,102,.22)}
.tgrid .qa:nth-child(6n+2) svg{background:linear-gradient(135deg,#F59E0B,#C2410C)!important}
.tgrid .qa:nth-child(6n+3) svg{background:linear-gradient(135deg,#8B5CF6,#5B21B6)!important}
.tgrid .qa:nth-child(6n+4) svg{background:linear-gradient(135deg,#3B82F6,#1D4ED8)!important}
.tgrid .qa:nth-child(6n+5) svg{background:linear-gradient(135deg,#F43F5E,#BE123C)!important}
.tgrid .qa:nth-child(6n) svg{background:linear-gradient(135deg,#22C55E,#15803D)!important}
.tgrid .qa{height:104px}
/* guides & care */
body[data-view=guides] .avatar,body[data-view=guide] .avatar{width:56px;height:56px;border-radius:18px;color:#fff;font-size:22px;background:var(--grad);box-shadow:0 6px 14px rgba(5,92,102,.25)}
body[data-view=guides] .list-item:nth-child(3n) .avatar{background:linear-gradient(135deg,#8B5CF6,#5B21B6)}body[data-view=guides] .list-item:nth-child(3n+1) .avatar{background:linear-gradient(135deg,#F59E0B,#C2410C)}
body[data-view=guides] .list-item .small.b{background:var(--gold-l);color:#7A4E10;padding:6px 10px;border-radius:10px;white-space:nowrap}
body[data-view=care] .card{border-inline-start:5px solid var(--gold)}
body[data-view=care] .list-item .avatar{background:var(--teal-l);color:var(--teal);font-weight:800}
/* welcome */
.wel{position:relative;min-height:100vh;min-height:100dvh;color:#fff;display:flex;flex-direction:column;gap:22px;padding:24px 20px 34px!important;isolation:isolate;overflow:hidden;background:#0B3B41 url(photos/pyramids.webp) center/cover}
.wel .hxs{z-index:-2}.wel .hxg{z-index:-1;background:linear-gradient(180deg,rgba(4,30,36,.55),rgba(4,30,36,.2) 35%,rgba(4,30,36,.9) 100%)}
.welc{text-align:center;margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:8px}.wlogo{width:220px;max-width:70%;filter:brightness(0) invert(1) drop-shadow(0 6px 20px rgba(0,0,0,.35))}
.welc h1{margin:4px 0 0;font-size:40px;line-height:1.05;text-shadow:0 4px 24px rgba(0,0,0,.35)}
.wcards{display:flex;flex-direction:column;gap:10px}
.wcard{display:flex;gap:12px;align-items:flex-start;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-radius:18px;padding:12px 14px}
.wcard svg{flex:none;padding:8px;width:38px;height:38px;border-radius:12px;background:rgba(255,255,255,.18)}
@media(min-width:1024px){body[data-view=welcome] #app{display:block!important;padding:0!important}body[data-view=welcome] #app::before{display:none!important}body[data-view=welcome] main.wel{max-width:none!important;padding:48px 10vw!important;justify-content:flex-end}.wcards{flex-direction:row}.wcards .wcard{flex:1}.welc h1{font-size:72px}.wel>.stack{flex-direction:row;max-width:520px;margin:0 auto;width:100%}}
@media(min-width:600px){.wk,.fx{margin-top:16px}}
@media(min-width:1024px){.homegrid2{display:grid}}
html.dark .sring span{border-color:#0F1A21}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS10 + s[_si:]
