# Yalla v6: visual refresh + 100 more free features. Run by tools/build_index.py after enhance_v5.
import json as _json6, re as _re6, importlib.util as _ilu6
_sp6 = _ilu6.spec_from_file_location('v6text', str(ROOT / 'tools' / 'enhance_v6_text.py'))
_m6 = _ilu6.module_from_spec(_sp6); _sp6.loader.exec_module(_m6)
_T6 = {l: {} for l in _LANGS}
for _k, _v in _m6.X.items():
    assert len(_v) == 6, 'need 6 languages: ' + _k
    assert _k not in _m.X and _k not in _m5.X, 'key already used: ' + _k
    assert not _re6.search(r"[{,]" + _k + r":'", s), 'key already used in the app: ' + _k
    _ph = sorted(_re6.findall(r'\{\w+\}', _v[0])); _n = _v[0].count('|')
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip(), _k + ' empty in ' + _l
        assert sorted(_re6.findall(r'\{\w+\}', _txt)) == _ph, 'placeholder mismatch: ' + _k + ' ' + _l
        assert _txt.count('|') == _n, 'list length mismatch: ' + _k + ' ' + _l
        _T6[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T6=" + _json6.dumps(_T6, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T6).forEach(l=>Object.assign(T3[l],T6[l]));\nfunction t(k,v){let s=(T3[")

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:70]
    rep(old, new)

# ---------- visual refresh ----------
CSS6 = (
 ".home-hero{position:relative;border-radius:22px;min-height:168px;padding:20px;color:#fff;display:flex;flex-direction:column;justify-content:flex-end;box-shadow:0 12px 30px rgba(19,32,43,.18);overflow:hidden}"
 ".home-hero h2{margin:0;font-size:26px;text-shadow:0 2px 12px rgba(0,0,0,.35)}.home-hero .chip{position:absolute;top:14px;inset-inline-end:14px;background:rgba(255,255,255,.92);color:#13202B;border-radius:999px;padding:6px 12px;font-weight:700;font-size:13px}"
 ".sec-title::before{content:'';display:inline-block;width:4px;height:14px;border-radius:2px;background:var(--gold);margin-inline-end:8px;vertical-align:-1px}"
 ".tgrid .qa svg{width:40px!important;height:40px!important;padding:8px;border-radius:12px;background:var(--teal-l)}"
 ".tgrid[data-c='1'] .qa svg{background:#FDE8E0;stroke:#C2410C}.tgrid[data-c='2'] .qa svg{background:#FBF1DC;stroke:#9A6412}.tgrid[data-c='3'] .qa svg{background:#E3ECFB;stroke:#1D4ED8}.tgrid[data-c='4'] .qa svg{background:#EDE7FB;stroke:#6D28D9}.tgrid[data-c='5'] .qa svg{background:#E2F3E8;stroke:#15803D}"
 ".card.empty::before{content:'';display:block;width:52px;height:52px;margin:0 auto 10px;border-radius:26px;background:var(--teal-l) url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23055C66' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='12' cy='12' r='9'/%3E%3Cpath d='M15.5 8.5l-2 5-5 2 2-5z'/%3E%3C/svg%3E\") center/26px no-repeat}"
 ".card.empty{text-align:center;padding:26px 16px}"
 "b[style*='#0E7A3A']::before{content:'✓ '}b[style*='#B91C1C']::before{content:'✕ '}"
 ".offbar{position:fixed;top:0;left:0;right:0;z-index:45;background:#13202B;color:#fff;text-align:center;font-size:12.5px;padding:6px 10px}"
 ".totop{position:fixed;bottom:96px;inset-inline-end:18px;z-index:9;width:44px;height:44px;border-radius:22px;border:1px solid var(--line);background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.12);display:none;place-items:center}.totop.on{display:grid}"
 ".updbar{position:fixed;bottom:90px;left:50%;transform:translateX(-50%);z-index:46;background:var(--teal);color:#fff;border-radius:14px;padding:10px 12px;display:flex;gap:10px;align-items:center;box-shadow:0 8px 24px rgba(0,0,0,.2);font-size:13px;max-width:92vw}"
 ".lockov{position:fixed;inset:0;z-index:90;background:var(--sand);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:24px}.lockov input{max-width:200px;text-align:center;font-size:28px;letter-spacing:.4em}"
 ".stars button{border:none;background:none;font-size:26px;color:#D8CFBF;padding:0 2px}.stars button.on{color:var(--gold)}"
 ".bars{display:flex;flex-direction:column;gap:6px}.bars .r{display:grid;grid-template-columns:110px 1fr 90px;gap:8px;align-items:center;font-size:13px}.bars .b2{height:12px;border-radius:6px;background:var(--teal)}"
 ".compass{width:220px;height:220px;border-radius:50%;border:2px solid var(--line);margin:10px auto;position:relative;background:#fff}.compass .ar{position:absolute;inset:0;display:grid;place-items:center;font-size:64px;color:var(--teal);transition:transform .2s}.compass .n{position:absolute;top:6px;left:50%;transform:translateX(-50%);font-weight:800;color:#B91C1C}"
 ".dmap{height:380px;border-radius:16px;overflow:hidden;border:1px solid var(--line)}"
 "html.y-sp body{letter-spacing:.04em;word-spacing:.12em}html.y-sp .small,html.y-sp .xs,html.y-sp li,html.y-sp p{line-height:1.8!important}"
 "@media(hover:hover){.card,.list-item,.qa{transition:transform .15s ease,box-shadow .15s ease}.list-item:hover,.qa:hover{transform:translateY(-2px)}}"
 "@media(min-width:1024px){"
 "body[data-view=welcome] #app{padding-inline-start:0!important;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}"
 "body[data-view=welcome] #app::before{content:'';background:linear-gradient(to top,rgba(19,32,43,.45),rgba(19,32,43,0) 50%),url(photos/pyramids.webp) center/cover;min-height:100vh;position:sticky;top:0}"
 "body[data-view=welcome] main{max-width:560px!important;padding:48px 56px!important;justify-content:center}"
 "body[data-view=place] main.stack{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);column-gap:32px;align-items:start}"
 "body[data-view=place] main.stack>*{grid-column:2}body[data-view=place] main.stack>.hero-photo{grid-column:1;grid-row:1/span 40;position:sticky;top:96px;height:calc(100vh - 140px);min-height:420px}"
 ".home-hero{min-height:260px;padding:32px}.home-hero h2{font-size:40px}.totop{bottom:28px}.updbar{bottom:24px}"
 "}"
)
s = s.replace("</style>", CSS6 + "</style>", 1)

# home hero with photo + live temperature chip
rep1("""<main><h2 class="h-display" style="margin:4px 0 2px;font-size:26px">${t('welcomeName')}${P.name?', '+esc(P.name):''}</h2><div class="muted small">${t('dayOf',{a:1,b:P.days})} · ${t('purpose_'+P.purpose)}</div>""",
     """<main><div class="home-hero" style="background:linear-gradient(to top,rgba(10,30,36,.85),rgba(10,30,36,.1) 70%),url(photos/pyramids.webp) center 62%/cover,#0E6E6B">${LIVE.temp!=null?`<span class="chip ltr">☀️ ${LIVE.temp}°C</span>`:''}<h2 class="h-display">${t('welcomeName')}${P.name?', '+esc(P.name):''}</h2><div class="small" style="opacity:.92;margin-top:4px">${t('dayOf',{a:1,b:P.days})} · ${t('purpose_'+P.purpose)}</div></div>""")
# body knows the current view (for per-screen layouts)
rep1("function render(){\n document.documentElement.lang=S.lang;", "function render(){\n document.body.dataset.view=view.name;document.documentElement.lang=S.lang;")
# map: you-are-here dot + saved places marked
rep1("mk.bindTooltip(L(p))", "mk.bindTooltip((S.favs&&S.favs.includes(k)?'♥ ':'')+L(p))")
rep1("if(pts.length>1)m.fitBounds", "if(LIVE.pos){LF.circleMarker(LIVE.pos,{radius:8,color:'#fff',weight:3,fillColor:'#1E6FE8',fillOpacity:1}).addTo(m).bindTooltip(t('meOnMap'));pts.push(LIVE.pos)}if(pts.length>1)m.fitBounds")
# explore: open now, free entry, A–Z
rep1("(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&", "(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&(!view.p.open||isOpen(k))&&(!view.p.free||!PLACES[k].entry)&&")
rep1("if(view.p.near&&LIVE.pos)keys.sort((a,b)=>(distKm(a)??1e9)-(distKm(b)??1e9));", "if(view.p.near&&LIVE.pos)keys.sort((a,b)=>(distKm(a)??1e9)-(distKm(b)??1e9));if(view.p.az)keys.sort((a,b)=>L(PLACES[a]).localeCompare(L(PLACES[b])));")
rep1("""data-act="exp" data-k="acc" data-v="${acc?'':'1'}">${t('accessible')}</button>""", """data-act="exp" data-k="acc" data-v="${acc?'':'1'}">${t('accessible')}</button>${[['open','openNow'],['free','fFree'],['az','sortAZ']].map(([k,l])=>`<button class="pill ${view.p[k]?'on':''}" data-act="xExp" data-k="${k}">${t(l)}</button>`).join('')}""")
# my trip: day tools, per-item closed warning + move to next day
rep1("${(()=>{const dt=tripDate(d);if(!dt)return", "${tripExtras(d)}${(()=>{const dt=tripDate(d);if(!dt)return")
rep1("""<div class="xs muted">${L(pl.area)}</div></button>""", """<div class="xs muted">${L(pl.area)}${tripClosed(d,a)}</div></button>""")
rep1("""<button class="iconbtn" style="width:36px;height:36px" data-act="rm" data-i="${i}\"""", """<button class="iconbtn" style="width:36px;height:36px" data-act="xMoveNext" data-d="${d}" data-i="${i}" aria-label="${t('moveNext')}" title="${t('moveNext')}">⇥</button><button class="iconbtn" style="width:36px;height:36px" data-act="rm" data-i="${i}\"""")
# trip calendar export: 30-minute alarm before each stop
rep1(r"""COORDS[x.id].join('\\,'):''),'END:VEVENT']""", r"""COORDS[x.id].join('\\,'):''),'BEGIN:VALARM','TRIGGER:-PT30M','ACTION:DISPLAY','DESCRIPTION:Yalla','END:VALARM','END:VEVENT']""")
# spending categories
rep1("""<input id="sp-note" placeholder="${t('spendNote')}" style="flex:1">""", """<select id="sp-cat" aria-label="${t('spCat')}" style="width:112px">${tl('catL').map((c,i)=>`<option value="${i}">${c}</option>`).join('')}</select><input id="sp-note" placeholder="${t('spendNote')}" style="flex:1 1 100%;order:3;min-width:0">""")
rep1("""<div class="row" style="gap:8px"><input id="sp-amt"""", """<div class="row wrap" style="gap:8px"><input id="sp-amt"""")
rep1("S.spend.push({a:Math.round(a),n,d:view.p.day||0,at:Date.now()})", "S.spend.push({a:Math.round(a),n,d:view.p.day||0,at:Date.now(),c:+((document.getElementById('sp-cat')||{}).value||5)})")
# passport: visited date
rep1("<span>${L(PLACES[k])}</span></label>", "<span>${L(PLACES[k])}${S.visitedAt&&S.visitedAt[k]?`<br><span class=\"xs muted\">${t('visitedOn',{d:dshort(new Date(S.visitedAt[k]))})}</span>`:''}</span></label>")
# place page: more
rep1("""${p.cat==='sight'?`<button class="btn sec" data-act="go" data-v="guides">${t('bookGuide')}</button>`:''}</main>`};""", """${p.cat==='sight'?`<button class="btn sec" data-act="go" data-v="guides">${t('bookGuide')}</button>`:''}${placeMore(k)}</main>`};""")
# help: call / message my contact
rep1("""<button class="list-item" data-act="go" data-v="tools" style="margin-top:8px">""", """${emc()?`<div class="row" style="gap:8px;margin-top:8px"><a class="btn sec" style="display:grid;place-items:center;text-decoration:none;flex:1" href="tel:+${emc()}">${ic('phone','currentColor',16)} ${t('callContact',{n:esc((S.emergency||{}).name||'')})}</a><button class="btn sec" style="flex:1" data-act="xSafe">${t('imSafe')}</button></div>`:''}<button class="list-item" data-act="go" data-v="tools" style="margin-top:8px">""")
# tools hub: recently used + new groups
rep1("${todayCard2()}${sunCard()}", "${todayCard2()}${recentToolsRow()}${sunCard()}")
rep1("${toolsMore()}</main>", "${toolsMore()}${toolsV6()}</main>")
# home: shared plan, first-run tips, pinned shortcuts, tip of the day
rep1("${homeExtras2()}${homeExtras()}", "${homeExtras3()}${homeExtras2()}${homeExtras()}")

MOD6 = r"""
// ---------------- v6: 100 more features ----------------
['trips','packCustom','todoCustom','pins','phFav','recentTools'].forEach(k=>{if(!Array.isArray(S[k]))S[k]=[]});['visitedAt','prate','dayNames'].forEach(k=>{if(!S[k]||typeof S[k]!=='object')S[k]={}});
const appendMain=(h,x)=>{const i=h.lastIndexOf('</main>');return i<0?h+x:h.slice(0,i)+x+h.slice(i)};
const ARSPEAK=(txt,rate)=>{try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(txt);const vs=speechSynthesis.getVoices();u.voice=vs.find(v=>/^ar-EG/i.test(v.lang))||vs.find(v=>/^ar/i.test(v.lang))||null;u.lang=u.voice?u.voice.lang:'ar-EG';u.rate=rate||.85;speechSynthesis.speak(u)}catch(_){toast(t('noArVoice'))}};
const fileSize=n=>n<1024?n+' B':n<1048576?(n/1024).toFixed(1)+' KB':(n/1048576).toFixed(1)+' MB';
const GG={sc:'scT',lp:'lpT',hl:'hlT',mn:'mnT',cs:'csT',fd:'fdT',wm:'wmT',ag:'agT',nt:'ntT',dh:'dhT',nl:'nlT',pg:'pgT',kf:'kfT',su:'suT',mc:'mcT',mq:'mqT',tp:'tpT',qf:'qfT',bp:'bpT',tx:'txT'};
const GAR={bp:['بكام ده؟','غالي قوي','آخر كلام كام؟','هاخد اتنين، تعمل كام؟','لا شكرًا، مش عايز','تمام، اتفقنا'],tx:['يمين','شمال','على طول','هنا كويس','استنى هنا لو سمحت','بالراحة لو سمحت']};
const SIGNS=['دخول','خروج','دورة مياه','رجال','سيدات','مفتوح','مغلق','ادفع','اسحب','ممنوع الدخول'];

// render hook: colours, offline bar, auto dark, accent, back to top
const ACCENTS=[null,['#1D4ED8','#173EA8','#E0E8FB'],['#6D28D9','#561FB0','#EDE7FB'],['#BE185D','#97124A','#FBE5EF']];
function applyLook(){const h=document.documentElement;const a=ACCENTS[S.accent||0];['--teal','--teal-d','--teal-l'].forEach((v,i)=>a?h.style.setProperty(v,a[i]):h.style.removeProperty(v));h.classList.toggle('y-sp',!!S.sp);
 if(S.autoDark&&LIVE.sun){const c=cairoHM();h.classList.toggle('dark',c>=LIVE.sun.set||c<LIVE.sun.rise)}}
const _render6=render;render=function(){_render6();document.querySelectorAll('.tgrid').forEach((g,i)=>g.dataset.c=i%6);applyLook();
 let ob=document.querySelector('.offbar');if(!navigator.onLine){if(!ob){ob=document.createElement('div');ob.className='offbar';ob.setAttribute('role','status');document.body.appendChild(ob)}ob.textContent=t('offlineBar')}else if(ob)ob.remove();
 if(S.autoDark)loadSun();
 if(view.name==='daymap')setTimeout(drawDayMap,60);
 if(['home','explore','trip','help','tools'].includes(view.name)||V[view.name]&&!view.p.id){S.lastView=view.name;try{localStorage.setItem(KEY,JSON.stringify(S))}catch(_){}}};
window.addEventListener('online',()=>render());window.addEventListener('offline',()=>render());
const tt=document.createElement('button');tt.className='totop';tt.setAttribute('aria-label','↑');tt.innerHTML=ic('up');tt.onclick=()=>window.scrollTo({top:0,behavior:'smooth'});document.body.appendChild(tt);window.addEventListener('scroll',()=>tt.classList.toggle('on',scrollY>900),{passive:true});
const _go6=go;go=function(n,p,push){if(SEARCH_TOOLS.some(x=>x[0]===n)||n==='g'){const key=n==='g'?'g:'+((p||{}).id||''):n;S.recentTools=[key,...S.recentTools.filter(x=>x!==key)].slice(0,6)}return _go6(n,p,push)};

// my trip extras
const fullTripFees=()=>S.itin.flat().reduce((a,x)=>a+((PLACES[x.id]||{}).entry||0),0);
function dayKmOf(items){let k=0;for(let i=1;i<items.length;i++){const v=kmBetween(items[i-1].id,items[i].id);if(v<1e8)k+=v}return k}
function tripClosed(d,a){if(!PLACES[a.id]||!/^\d\d:\d\d$/.test(a.time||''))return '';const m=String(PLACES[a.id].hours||'').match(/(\d\d):(\d\d)\D+(\d\d):(\d\d)/);if(!m)return '';const c=+a.time.slice(0,2)*60+ +a.time.slice(3),o=+m[1]*60+ +m[2],e=+m[3]*60+ +m[4];const open=e>o?(c>=o&&c<e):(c>=o||c<e);return open?'':` · <b style="color:#B91C1C">${t('closedAt')}</b>`}
function freeGaps(items){const out=[];const s=items.filter(x=>/^\d\d:\d\d$/.test(x.time)).slice().sort((a,b)=>a.time.localeCompare(b.time));for(let i=1;i<s.length;i++){const a=+s[i-1].time.slice(0,2)*60+ +s[i-1].time.slice(3)+120,b=+s[i].time.slice(0,2)*60+ +s[i].time.slice(3);if(b-a>=180){const from=s[i-1].id,used=new Set(S.itin.flat().map(x=>x.id));const near=SIGHTS().filter(k=>!used.has(k)).sort((x,y)=>kmBetween(from,x)-kmBetween(from,y))[0];out.push({a:String(Math.floor(a/60)).padStart(2,'0')+':'+String(a%60).padStart(2,'0'),b:s[i].time,near})}}return out}
function tripExtras(d){const items=S.itin[d]||[],fees=items.reduce((a,x)=>a+((PLACES[x.id]||{}).entry||0),0),km=dayKmOf(items),dt=tripDate(d),f=dt&&LIVE.fc&&LIVE.fc[dt];
 return `<div class="row wrap" style="gap:6px;margin-top:10px">${LIVE.undo?`<button class="pill" data-act="xUndo">↶ ${t('undo')}</button>`:''}<button class="pill" data-act="go" data-v="daymap">${ic('map','currentColor',14)} ${t('dayMap')}</button><button class="pill" data-act="xShareLink">${ic('share','currentColor',14)} ${t('shareLink')}</button><button class="pill" data-act="go" data-v="planqr">QR</button><button class="pill" data-act="go" data-v="trips">${t('tripsT')}</button></div>
 <input id="day-name" data-d="${d}" maxlength="40" placeholder="${t('dayName')}" value="${esc(S.dayNames[d]||'')}" style="margin-top:10px;height:40px">
 <div class="row wrap small muted" style="gap:14px;margin-top:8px"><span>${t('tripStops',{n:items.length})}</span>${fees?`<span>${t('dayFees')}: <b class="ltr">${egp(fees)}</b></span>`:''}${km?`<span>${t('dayKm')}: <b class="ltr">${km.toFixed(1)} km</b></span>`:''}<span>${t('tripTotals')}: <b class="ltr">${egp(fullTripFees())}</b></span></div>
 ${f&&f[0]>=35?`<div class="warn" style="margin-top:8px">${t('hotDay')}</div>`:''}${freeGaps(items).map(g=>`<div class="info" style="margin-top:8px">${t('freeTime',{a:'<span class="ltr">'+g.a+'</span>',b:'<span class="ltr">'+g.b+'</span>'})}${g.near?` · <a href="#" data-act="place" data-id="${g.near}">${t('freeTry',{p:L(PLACES[g.near])})}</a>`:''}</div>`).join('')}`}
V.daymap=()=>{const d=view.p.day||0;return topbar(t('dayMap')+' · '+t('day',{n:d+1}))+`<main class="stack"><div class="row wrap" style="gap:6px">${S.itin.map((_,i)=>`<button class="pill ${i===d?'on':''}" data-act="xMapDay" data-d="${i}">${t('day',{n:i+1})}</button>`).join('')}</div><div id="dmap" class="dmap"></div><div class="stack">${(S.itin[d]||[]).filter(x=>PLACES[x.id]).map((x,i)=>`<button class="list-item" data-act="place" data-id="${x.id}"><div class="thumb" style="background:var(--teal)">${i+1}</div><div style="flex:1"><div class="b">${L(PLACES[x.id])}</div><div class="xs muted ltr">${x.time}</div></div></button>`).join('')}</div></main>`};
function drawDayMap(){const el=document.getElementById('dmap'),LF=window.L;if(!el||!LF||el._done)return;el._done=1;const m=LF.map(el,{scrollWheelZoom:false}).setView([30.04,31.24],11);LF.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(m);
 const pts=(S.itin[view.p.day||0]||[]).filter(x=>COORDS[x.id]).map(x=>COORDS[x.id]);pts.forEach((p,i)=>LF.marker(p,{icon:LF.divIcon({className:'',html:`<div style="width:28px;height:28px;border-radius:14px;background:#055C66;color:#fff;display:grid;place-items:center;font-weight:800;border:2px solid #fff">${i+1}</div>`,iconSize:[28,28]})}).addTo(m));if(pts.length>1){LF.polyline(pts,{color:'#C98A2E',weight:4,dashArray:'6 8'}).addTo(m);m.fitBounds(pts,{padding:[30,30]})}else if(pts.length)m.setView(pts[0],14);setTimeout(()=>m.invalidateSize(),80)}
const planCode=()=>S.itin.map(day=>day.filter(x=>PLACES[x.id]).map(x=>x.id+'@'+String(x.time||'').replace(':','')).join(',')).join(';');
const planLink=()=>location.origin+location.pathname+'#plan='+encodeURIComponent(planCode());
function parsePlan(c){try{const days=decodeURIComponent(c).split(';').slice(0,30).map(d=>d?d.split(',').map(x=>{const [id,tm]=x.split('@');return PLACES[id]&&/^\d{4}$/.test(tm)?{id,time:tm.slice(0,2)+':'+tm.slice(2)}:null}).filter(Boolean):[]);return days.some(d=>d.length)?days:null}catch(_){return null}}
if(location.hash.startsWith('#plan=')){LIVE.shared=parsePlan(location.hash.slice(6));history.replaceState(null,'',location.pathname+location.search)}
V.planqr=()=>topbar(t('qrT'))+`<main class="stack" style="text-align:center"><img alt="QR" width="260" height="260" style="margin:10px auto;border-radius:12px;background:#fff;padding:10px" src="https://api.qrserver.com/v1/create-qr-code/?size=260x260&margin=0&data=${encodeURIComponent(planLink())}"><div class="small muted">${t('qrD')}</div><button class="btn sec" data-act="xShareLink">${t('shareLink')}</button></main>`;
V.trips=()=>topbar(t('tripsT'))+`<main class="stack"><div class="small muted">${t('tripsD')}</div><div class="row" style="gap:8px"><input id="trip-name" maxlength="40" placeholder="${t('tripName')}" style="flex:1"><button class="btn sm" data-act="xTripSave">${t('tripSave')}</button></div>${S.trips.length?S.trips.map((x,i)=>`<div class="card row between"><div><div class="b">${esc(x.name)}</div><div class="xs muted">${t('cardDays',{n:x.itin.length})} · ${dshort(new Date(x.at))}</div></div><div class="row" style="gap:6px"><button class="pill" data-act="xTripOpen" data-i="${i}">${t('tripOpen')}</button><button class="pill" data-act="xTripDel" data-i="${i}">${t('xDel')}</button></div></div>`).join(''):`<div class="card empty">${t('tripsD')}</div>`}</main>`;

// places
function placeMore(k){const p=PLACES[k],c=COORDS[k],r=S.prate[k]||0;let h=`<div class="card stack" style="gap:8px"><div class="row between"><span class="b small">${t('myRating')}</span><span class="stars">${[1,2,3,4,5].map(n=>`<button class="${n<=r?'on':''}" data-act="xRate" data-id="${k}" data-n="${n}" aria-label="${n}">★</button>`).join('')}</span></div>${p.entry&&conv(p.entry)?`<div class="row between small"><span>${t('entry')}</span><b class="ltr">${conv(p.entry)}</b></div>`:''}${p.access?`<span class="tag">♿ ${t('sfBadge')}</span>`:''}</div>`;
 if(c)h+=`<div class="row wrap" style="gap:8px"><a class="pill" target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat=${c[0]}&mlon=${c[1]}#map=17/${c[0]}/${c[1]}">OpenStreetMap</a><a class="pill" target="_blank" rel="noopener" href="https://maps.apple.com/?ll=${c[0]},${c[1]}&q=${encodeURIComponent(p.en)}">Apple Maps</a><button class="pill" data-act="xCopyC" data-id="${k}">${t('copyCoords')}</button></div>`;
 const near=Object.keys(COORDS).filter(x=>x!==k&&PLACES[x]&&kmBetween(k,x)<=2).sort((a,b)=>kmBetween(k,a)-kmBetween(k,b)).slice(0,4),same=Object.keys(PLACES).filter(x=>x!==k&&PLACES[x].cat===p.cat&&!near.includes(x)).slice(0,4);
 if(near.length)h+=`<div class="sec-title">${t('nearHere')}</div><div class="stack">${near.map(plRow).join('')}</div>`;if(same.length)h+=`<div class="sec-title">${t('sameKind')}</div><div class="stack">${same.map(plRow).join('')}</div>`;return h}
V.areas=()=>{const g={};Object.keys(PLACES).forEach(k=>{const a=L(PLACES[k].area);(g[a]=g[a]||[]).push(k)});return topbar(t('areasT'))+`<main class="stack"><div class="small muted">${t('areasD')}</div>${Object.keys(g).sort().map(a=>`<div class="sec-title">${esc(a)} <span class="muted xs">(${g[a].length})</span></div><div class="stack">${g[a].map(plRow).join('')}</div>`).join('')}</main>`};
V.compare=()=>{const ks=Object.keys(PLACES),a=view.p.a||'pyramids',b=view.p.b||'gem';const opt=(id,v)=>`<select id="${id}">${ks.map(k=>`<option value="${k}" ${k===v?'selected':''}>${L(PLACES[k])}</option>`).join('')}</select>`;const col=k=>{const p=PLACES[k],o=isOpen(k);return `<div class="card stack" style="gap:6px"><div class="b">${L(p)}</div><div class="xs muted">${L(p.area)}</div><div class="small">${t('entry')}: <b class="ltr">${p.entry?egp(p.entry):'—'}</b></div><div class="small">${t('hours')}: <b class="ltr">${p.hours||'—'}</b></div>${o==null?'':`<div class="small"><b style="color:${o?'#0E7A3A':'#B91C1C'}">${t(o?'openNow':'closedNow')}</b></div>`}${p.access?`<div class="small">♿ ${t('sfBadge')}</div>`:''}${T3.en['bt_'+k]?`<div class="xs">${t('bestTime')}: ${t('bt_'+k)}</div>`:''}</div>`};
 return topbar(t('cmpT'))+`<main class="stack"><div class="grid2">${opt('cmp-a',a)}${opt('cmp-b',b)}</div><div class="grid2">${col(a)}${col(b)}</div>${COORDS[a]&&COORDS[b]?`<div class="small">${t('dsKm')}: <b class="ltr">${kmBetween(a,b).toFixed(1)} km</b></div>`:''}</main>`};

// money
const _vBudget=V.budget;V.budget=()=>{const sp=S.spend||[];if(!sp.length)return _vBudget();const cats=tl('catL'),bc=cats.map((c,i)=>sp.filter(x=>(x.c??5)===i).reduce((a,x)=>a+x.a,0)),mx=Math.max(1,...bc);const bd=S.itin.map((_,i)=>sp.filter(x=>x.d===i).reduce((a,x)=>a+x.a,0)),mx2=Math.max(1,...bd);
 const bars=(labels,vals,m)=>`<div class="bars">${vals.map((v,i)=>v?`<div class="r"><span>${esc(labels[i])}</span><div class="b2" style="width:${Math.max(4,Math.round(100*v/m))}%"></div><b class="ltr">${egp(v)}</b></div>`:'').join('')}</div>`;
 return appendMain(_vBudget(),`<div class="sec-title">${t('byCat')}</div><div class="card">${bars(cats,bc,mx)}</div><div class="sec-title">${t('byDay')}</div><div class="card">${bars(S.itin.map((_,i)=>t('day',{n:i+1})),bd,mx2)}</div><button class="btn sec" data-act="xShareSpend">${ic('share','currentColor',16)} ${t('shareSpend')}</button>`)};
const NOTES=[200,100,50,20,10,5,1];
V.cash=()=>{const c=S.cashCount||{};const tot=NOTES.reduce((a,n)=>a+n*(+c[n]||0),0);return topbar(t('cntT'))+`<main class="stack"><div class="small muted">${t('cntD')}</div><div class="card stack" style="gap:8px">${NOTES.map(n=>`<div class="row between"><b class="ltr">EGP ${n}</b><div class="row" style="gap:6px"><button class="iconbtn" data-act="xCash" data-n="${n}" data-d="-1" aria-label="−">−</button><b class="ltr" style="min-width:30px;text-align:center">${+c[n]||0}</b><button class="iconbtn" data-act="xCash" data-n="${n}" data-d="1" aria-label="+">+</button></div></div>`).join('')}</div><div class="card row between"><b>${t('cashTotal')}</b><span style="text-align:end"><b class="ltr">${egp(tot)}</b>${conv(tot)?`<br><span class="xs muted ltr">${conv(tot)}</span>`:''}</span></div></main>`};
V.rates=()=>{let at=null;try{at=(JSON.parse(localStorage.getItem('yalla-rates')||'null')||{}).at}catch(_){}return topbar(t('ratesT'))+`<main class="stack"><div class="small muted">${t('ratesD')}${at?' '+t('ratesUpd',{t:new Date(at).toLocaleString(LOCALE[S.lang]||'en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}):''}</div><div class="card stack" style="gap:6px">${Object.keys(RATES).filter(k=>k!=='EGP').map(k=>`<div class="row between ${k===S.currency?'b':''}"><span>${k}</span><span class="ltr">${SYM[k]||''}${(100*RATES[k]).toFixed(RATES[k]*100<10?2:1)}</span></div>`).join('')}</div></main>`};

// language
V.phrases=()=>{const q=(view.p.q||'').toLowerCase();const idx=PHRASES.map((p,i)=>i).sort((a,b)=>(S.phFav.includes(b)?1:0)-(S.phFav.includes(a)?1:0));const list=idx.filter(i=>!q||(PHRASES[i].join(' ')+' '+L({en:PHRASES[i][0]})).toLowerCase().includes(q)||String((PHR[S.lang]||[])[i]||'').toLowerCase().includes(q));
 return topbar(t('pbT'))+`<main class="stack"><input id="ph-q" type="search" placeholder="${t('pbSearch')}" value="${esc(view.p.q||'')}"><div class="stack" id="ph-list">${list.map(i=>{const p=PHRASES[i];const own=(PHR[S.lang]&&PHR[S.lang][i])||p[0];return `<div class="list-item"><button class="iconbtn" style="width:36px;height:36px;color:${S.phFav.includes(i)?'var(--gold)':'#C9C0B0'}" data-act="xPhFav" data-i="${i}" aria-label="★">★</button><div style="flex:1"><div class="small">${esc(S.lang==='ar'?p[0]:own)}</div><div class="b" lang="ar" dir="rtl" style="text-align:end">${p[1]}</div><div class="xs muted" style="text-align:end">${p[2]}</div></div><div class="stack" style="gap:4px"><button class="iconbtn" style="width:36px;height:36px" data-act="say" data-txt="${p[1]}" aria-label="🔊">${ic('sound','currentColor',16)}</button><button class="pill" style="font-size:11px;padding:4px 8px" data-act="xSlow" data-txt="${p[1]}">${t('slow')}</button></div></div>`}).join('')}</div></main>`};
V.quiz=()=>{const i=view.p.i??Math.floor(Math.random()*PHRASES.length),p=PHRASES[i];view.p.i=i;const own=(PHR[S.lang]&&PHR[S.lang][i])||p[0];return topbar(t('quizT'))+`<main class="stack" style="text-align:center"><div class="small muted">${t('quizQ')}</div><div class="card"><div class="h-display b" style="font-size:28px">${esc(S.lang==='ar'?p[0]:own)}</div>${view.p.show?`<div class="b" lang="ar" dir="rtl" style="font-size:30px;margin-top:14px">${p[1]}</div><div class="muted">${p[2]}</div><button class="btn sm sec" style="margin-top:10px" data-act="say" data-txt="${p[1]}">${ic('sound','currentColor',16)}</button>`:''}</div>${view.p.show?`<button class="btn" data-act="xQuizNext">${t('quizNext')}</button>`:`<button class="btn" data-act="xQuizShow">${t('quizShow')}</button>`}</main>`};
V.days=()=>{const loc=LOCALE[S.lang]||'en-GB',base=new Date(2024,0,7);const wd=[...Array(7)].map((_,i)=>new Date(base.getTime()+i*86400000)),mo=[...Array(12)].map((_,i)=>new Date(2024,i,15));const row=(own,ar)=>`<div class="row between"><span>${own}</span><span class="row" style="gap:8px"><b lang="ar" dir="rtl">${ar}</b><button class="iconbtn" style="width:34px;height:34px" data-act="say" data-txt="${ar}" aria-label="🔊">${ic('sound','currentColor',15)}</button></span></div>`;
 return topbar(t('daysT'))+`<main class="stack"><div class="small muted">${t('daysD')}</div><div class="card stack" style="gap:6px">${wd.map(d=>row(d.toLocaleDateString(loc,{weekday:'long'}),d.toLocaleDateString('ar-EG',{weekday:'long'}))).join('')}</div><div class="card stack" style="gap:6px">${mo.map(d=>row(d.toLocaleDateString(loc,{month:'long'}),d.toLocaleDateString('ar-EG',{month:'long'}))).join('')}</div></main>`};
V.signs=()=>topbar(t('signsT'))+`<main class="stack"><div class="stack">${SIGNS.map((a,i)=>`<div class="list-item"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:22px;text-align:right">${a}</div><div class="xs muted">${esc(tl('signsL')[i])}</div></div><button class="iconbtn" data-act="say" data-txt="${a}" aria-label="🔊">${ic('sound','currentColor',16)}</button></div>`).join('')}</div></main>`;
const _vBig=V.bigtext;V.bigtext=()=>appendMain(_vBig(),`<button class="btn sec" data-act="xTranslate">${t('trGoogle')}</button>`);

// culture & calendar
V.holidays=()=>{const y=new Date().getFullYear(),hk='yalla-hol-'+y;let h=null;try{h=JSON.parse(localStorage.getItem(hk)||'null')}catch(_){}if(!h&&!LIVE.holLoading){LIVE.holLoading=1;fetch('https://date.nager.at/api/v3/PublicHolidays/'+y+'/EG').then(r=>r.json()).then(l=>{try{localStorage.setItem(hk,JSON.stringify(l))}catch(_){}if(view.name==='holidays')render()}).catch(()=>{LIVE.holErr=1;if(view.name==='holidays')render()})}
 return topbar(t('holT2'))+`<main class="stack"><div class="small muted">${t('holD2')}</div>${h?`<div class="stack">${h.map(x=>`<div class="card row between small"><span>${esc(S.lang==='ar'?x.localName:x.name)}</span><b>${dshort(new Date(x.date+'T12:00'))}</b></div>`).join('')}</div>`:`<div class="card empty">${LIVE.holErr?t('ebErr'):t('nbLoading')}</div>`}<button class="btn sec" data-act="go" data-v="ramadan">${t('rmT')}</button></main>`};
const calDate=cal=>{try{return new Intl.DateTimeFormat((LOCALE[S.lang]||'en-GB')+'-u-ca-'+cal,{day:'numeric',month:'long',year:'numeric'}).format(new Date())}catch(_){return ''}};
const _tc2=todayCard2;todayCard2=function(){const h=_tc2();return h.replace(/<\/div>$/,`<div>📅 ${t('hijri')}: <b>${calDate('islamic-umalqura')}</b></div><div>✝️ ${t('copticD')}: <b>${calDate('coptic')}</b></div></div>`)};
function daysToRamadan(){try{const f=new Intl.DateTimeFormat('en-u-ca-islamic-umalqura',{month:'numeric',day:'numeric'});for(let i=0;i<400;i++){const d=new Date(Date.now()+i*86400000),p=f.formatToParts(d);const m=+p.find(x=>x.type==='month').value,dd=+p.find(x=>x.type==='day').value;if(m===9)return i===0||dd===1?(dd===1?i:0):0}}catch(_){}return null}
const _vRam=V.ramadan;V.ramadan=()=>{const n=daysToRamadan();return appendMain(_vRam(),n>0?`<div class="info">${t('ramIn',{n})}</div>`:'')};
function tipOfDay(){const all=[...tl('tipL'),...tl('csL'),...tl('mnL'),...tl('hlL'),...tl('ntL')];const day=Math.floor(Date.now()/86400000);return all[day%all.length]}

// handy tools
function qiblaBearing(p){const r=x=>x*Math.PI/180,K=[21.4225,39.8262];const la=r(p[0]),lo=r(p[1]),kla=r(K[0]),klo=r(K[1]);const y=Math.sin(klo-lo),x=Math.cos(la)*Math.tan(kla)-Math.sin(la)*Math.cos(klo-lo);return (Math.atan2(y,x)*180/Math.PI+360)%360}
V.qibla=()=>{const b=Math.round(qiblaBearing(LIVE.pos||[30.0444,31.2357]));return topbar(t('qbT'))+`<main class="stack" style="text-align:center"><div class="small muted">${t('qbD')}</div><div class="compass"><span class="n">N</span><div class="ar" id="qb-ar" style="transform:rotate(${b}deg)">➤</div></div><div class="b">${t('qbDeg',{d:b})}</div><button class="btn sec" data-act="xQibla">${t('qbStart')}</button><div class="xs muted" id="qb-note"></div></main>`};
function startCompass(){const b=qiblaBearing(LIVE.pos||[30.0444,31.2357]);const on=e=>{const h=e.webkitCompassHeading!=null?e.webkitCompassHeading:(e.absolute&&e.alpha!=null?360-e.alpha:null);const el=document.getElementById('qb-ar');if(h==null||!el)return;el.style.transform=`rotate(${b-h-90}deg)`};
 const go2=()=>{window.addEventListener('deviceorientationabsolute',on);window.addEventListener('deviceorientation',on);setTimeout(()=>{const n=document.getElementById('qb-note');if(n&&!LIVE.qbSeen)n.textContent=t('qbNo')},3000)};
 window.addEventListener('deviceorientation',()=>LIVE.qbSeen=1,{once:true});withPos(()=>{});
 if(window.DeviceOrientationEvent&&typeof DeviceOrientationEvent.requestPermission==='function')DeviceOrientationEvent.requestPermission().then(s=>s==='granted'?go2():toast(t('qbNo'))).catch(()=>toast(t('qbNo')));else go2()}
const TM={};
V.timer=()=>topbar(t('tmT'))+`<main class="stack" style="text-align:center"><div id="tm-show" class="h-display b ltr" style="font-size:64px">${TM.end?'':'00:00'}</div><div class="row wrap" style="gap:8px;justify-content:center">${[5,10,15,30,60].map(m=>`<button class="pill" data-act="xTimer" data-m="${m}">${m} ${t('tmMin')}</button>`).join('')}</div><button class="btn sec" data-act="xTimerStop">${t('tmStop')}</button></main>`;
function tmTick(){const el=document.getElementById('tm-show');if(!TM.end)return;const left=Math.max(0,TM.end-Date.now());if(el)el.textContent=String(Math.floor(left/60000)).padStart(2,'0')+':'+String(Math.floor(left/1000)%60).padStart(2,'0');if(!left){TM.end=0;clearInterval(TM.iv);toast(t('tmDone'));try{navigator.vibrate&&navigator.vibrate([500,200,500,200,500])}catch(_){}try{const A=window.AudioContext||window.webkitAudioContext,c=new A(),o=c.createOscillator();o.frequency.value=880;o.connect(c.destination);o.start();setTimeout(()=>{o.stop();c.close()},900)}catch(_){}}}
const _vPack=V.packing;V.packing=()=>appendMain(_vPack(),`${S.packCustom.map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="pack" data-i="u${i}" ${S.pack['u'+i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}<div class="row" style="gap:8px"><input id="pk-add" maxlength="60" placeholder="${t('addItem')}" style="flex:1"><button class="btn sm" data-act="xPackAdd">${t('mdAdd')}</button></div>`);
const _vBefore=V.before;V.before=()=>appendMain(_vBefore(),`${S.todoCustom.map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="todo" data-i="u${i}" ${S.todo['u'+i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}<div class="row" style="gap:8px"><input id="td-add" maxlength="80" placeholder="${t('addItem')}" style="flex:1"><button class="btn sm" data-act="xTodoAdd">${t('mdAdd')}</button></div>`);
const TZS=['Europe/London','Europe/Berlin','Europe/Paris','Europe/Moscow','Asia/Riyadh','Asia/Dubai','Asia/Shanghai','Asia/Tokyo','Asia/Kolkata','America/New_York','America/Los_Angeles','Australia/Sydney'];
V.timeconv=()=>{const tz=S.tcZone||Intl.DateTimeFormat().resolvedOptions().timeZone||'Europe/London';const f=z=>new Date().toLocaleTimeString('en-GB',{timeZone:z,hour:'2-digit',minute:'2-digit',weekday:'short'});return topbar(t('tcT'))+`<main class="stack"><div class="small muted">${t('tcD')}</div><select id="tc-zone">${[...new Set([tz,...TZS])].map(z=>`<option value="${z}" ${z===tz?'selected':''}>${z.split('/').pop().replace(/_/g,' ')}</option>`).join('')}</select><div class="grid2"><div class="card" style="text-align:center"><div class="xs muted">${t('clockCairo')}</div><div class="h-display b ltr" style="font-size:28px">${f('Africa/Cairo')}</div></div><div class="card" style="text-align:center"><div class="xs muted">${esc(tz.split('/').pop().replace(/_/g,' '))}</div><div class="h-display b ltr" style="font-size:28px">${f(tz)}</div></div></div></main>`};
if(navigator.getBattery)navigator.getBattery().then(b=>{const chk=()=>{if(b.level<.2&&!b.charging&&!LIVE.batWarned){LIVE.batWarned=1;toast(t('batLow'))}};chk();b.addEventListener('levelchange',chk)}).catch(()=>{});

// personal
V.pins=()=>topbar(t('pinsT'))+`<main class="stack"><div class="small muted">${t('pinsD')}</div>${SEARCH_TOOLS.map(([v,k])=>`<label class="check"><input type="checkbox" data-xpin="${v}" ${S.pins.includes(v)?'checked':''}> <span>${t(k)}</span></label>`).join('')}</main>`;
V.whatsnew=()=>topbar(t('wnT'))+`<main class="stack"><div class="card">${bullets(tl('wnL'))}</div><button class="btn" data-act="go" data-v="tools">${t('toolsT')}</button></main>`;
function homeExtras3(){let h='';if(LIVE.shared)h+=`<div class="card stack" style="gap:8px;border-color:var(--gold);margin-bottom:14px"><div class="b">${t('sharedPlan')}</div><div class="xs muted">${LIVE.shared.map((d,i)=>t('day',{n:i+1})+': '+d.map(x=>L(PLACES[x.id])).join(', ')).join(' · ')}</div><div class="row" style="gap:8px"><button class="btn sm" data-act="xUseShared">${t('usePlan')}</button><button class="btn sm sec" data-act="xDropShared">${t('notNow')}</button></div></div>`;
 if(!S.tipsSeen)h+=`<div class="card stack" style="gap:6px;margin-bottom:14px;border-color:var(--teal)"><div class="b">💡 ${t('wnT')}</div>${bullets(tl('tipL'))}<div class="row" style="gap:8px"><button class="btn sm" data-act="xTipsSeen">${t('gotIt')}</button><button class="btn sm sec" data-act="go" data-v="whatsnew">${t('wnT')}</button></div></div>`;
 const pins=S.pins.map(v=>SEARCH_TOOLS.find(x=>x[0]===v)).filter(Boolean);if(pins.length)h+=`<div class="sec-title" style="margin-top:0">${t('pinned')}</div><div class="tgrid" style="margin-bottom:14px">${pins.map(([v,k])=>`<button class="qa" data-act="go" data-v="${v}">${ic('bulb','#0E6E6B')}${t(k)}</button>`).join('')}</div>`;
 h+=`<div class="info" style="margin-bottom:14px"><b>${t('tipDay')}:</b> ${esc(tipOfDay())}</div>`;return h}
function recentToolsRow(){const R=S.recentTools.map(k=>{if(k.startsWith('g:')){const id=k.slice(2);return GG[id]?['g',GG[id],id]:null}const x=SEARCH_TOOLS.find(y=>y[0]===k);return x?[x[0],x[1]]:null}).filter(Boolean).slice(0,4);return R.length?`<div class="row wrap" style="gap:6px"><span class="xs muted" style="align-self:center">${t('recentTools')}:</span>${R.map(([v,k,id])=>`<button class="pill" data-act="go" data-v="${v}"${id?` data-id="${id}"`:''}>${t(k)}</button>`).join('')}</div>`:''}
function toolsV6(){return g2(t('tripsT'),[['trips','list','tripsT'],['daymap','map','dayMap'],['planqr','share','qrT'],['areas','explore','areasT'],['compare','list','cmpT']])
 +g2(t('grpSafe')+' ++',[['xSafe','chat','imSafe'],['xLocNow','map','shareLocNow'],['g','moon','ntT','nt'],['g','sun','dhT','dh'],['g','globe','nlT','nl'],['xOffline','down','offT']])
 +g2(t('grpMoney')+' +',[['cash','tag','cntT'],['rates','globe','ratesT'],['g','tag','tpT','tp']])
 +g2(t('grpLang')+' +',[['phrases','chat','pbT'],['quiz','bulb','quizT'],['days','cal','daysT'],['signs','flag','signsT'],['g','tag','bpT','bp'],['g','car','txT','tx']])
 +g2(t('grpCulture'),[['holidays','cal','holT2'],['g','globe','qfT','qf'],['g','home','mqT','mq'],['g','share','pgT','pg']])
 +g2(t('grpUtil'),[['qibla','explore','qbT'],['timer','cal','tmT'],['timeconv','globe','tcT']])
 +g2(t('grpGuides')+' +',[['g','guide','kfT','kf'],['g','doc','suT','su'],['g','heart','mcT','mc']])
 +g2(t('grpMe')+' +',[['pins','home','pinsT'],['whatsnew','bulb','wnT'],['xRead','sound','readAloud']])}
SEARCH_TOOLS.push(['trips','tripsT'],['daymap','dayMap'],['areas','areasT'],['compare','cmpT'],['cash','cntT'],['rates','ratesT'],['phrases','pbT'],['quiz','quizT'],['days','daysT'],['signs','signsT'],['holidays','holT2'],['qibla','qbT'],['timer','tmT'],['timeconv','tcT'],['pins','pinsT'],['whatsnew','wnT']);
// guides: all of them, with Arabic lines for phrase guides, print and share
V.g=()=>{const id=view.p.id,k=GG[id];if(!k)return topbar('')+'<main></main>';const items=tl(id+'L');const ar=GAR[id];
 const body=ar?`<div class="stack">${ar.map((a,i)=>`<div class="list-item"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:20px;text-align:right">${a}</div><div class="xs muted">${esc(items[i])}</div></div><button class="iconbtn" data-act="say" data-txt="${a}" aria-label="🔊">${ic('sound','currentColor',16)}</button></div>`).join('')}</div>`:`<div class="card">${bullets(items)}</div>`;
 const link={mn:['price','shCheck'],wm:['saferide','srT'],ag:['explore','exploreT'],lp:['embassy','ebT'],nt:['saferide','srT'],mc:['care','qa_care'],bp:['bargain','bgnT'],tp:['split','splitT']}[id];
 return topbar(t(k))+`<main class="stack">${body}${link?`<button class="btn sec" data-act="go" data-v="${link[0]}">${t(link[1])}</button>`:''}<div class="row noprint" style="gap:8px"><button class="btn sec" style="flex:1" data-act="xPrint">${t('printG')}</button><button class="btn sec" style="flex:1" data-act="xShareGuide">${ic('share','currentColor',16)} ${t('sharePlace')}</button></div></main>`};

// data & privacy
const _vData=V.data;V.data=()=>{let n=0;try{for(const k in localStorage)if(Object.prototype.hasOwnProperty.call(localStorage,k))n+=(localStorage.getItem(k)||'').length*2}catch(_){}
 return appendMain(_vData(),`<div class="xs muted">${t('storage',{n:fileSize(n)})}</div><div class="row wrap" style="gap:8px">${[['journal','clrJournal'],['pnotes','clrNotes'],['spend','clrSpend']].map(([k,l])=>`<button class="pill" data-act="xClr" data-k="${k}" style="${view.p.clr===k?'background:#B91C1C;color:#fff;border-color:#B91C1C':''}">${view.p.clr===k?t('clrSure'):t(l)}</button>`).join('')}</div>
 <div class="card stack" style="gap:8px"><div class="b small">🔒 ${t('pinT')}</div><div class="xs muted">${t('pinD')}</div>${S.pinHash?`<div class="small">${t('pinOn')}</div><button class="btn sm sec" data-act="xPinOff">${t('pinOff')}</button>`:`<input id="pin-new" type="password" inputmode="numeric" maxlength="4" pattern="\\d{4}" placeholder="${t('pinNew')}" autocomplete="new-password" style="max-width:200px"><button class="btn sm" data-act="xPinSet">${t('pinSet')}</button>`}</div>`)};
async function sha(txt){const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode('yalla:'+txt));return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('')}
function lockScreen(){if(!S.pinHash||document.querySelector('.lockov'))return;const o=document.createElement('div');o.className='lockov';o.innerHTML=`<img src="${LOGO}" alt="Yalla" style="height:44px"><div class="b">${t('pinEnter')}</div><input id="pin-in" type="password" inputmode="numeric" maxlength="4" autocomplete="off" aria-label="${t('pinEnter')}"><div id="pin-msg" class="small" style="color:#B91C1C;min-height:18px"></div><button class="btn sm sec" data-act="xPinReset" id="pin-reset">${t('pinReset')}</button><a class="xs" href="tel:126">SOS · 126</a>`;document.body.appendChild(o);setTimeout(()=>{const i=document.getElementById('pin-in');if(i)i.focus()},50)}
lockScreen();
const _vDisp=V.display;V.display=()=>appendMain(_vDisp(),`<label class="check"><input type="checkbox" data-xdisp6="autoDark" ${S.autoDark?'checked':''}> <span>${t('autoDark')}</span></label><label class="check"><input type="checkbox" data-xdisp6="sp" ${S.sp?'checked':''}> <span>${t('spacing')}</span></label><label class="check"><input type="checkbox" data-xdisp6="haptic" ${S.haptic?'checked':''}> <span>${t('haptic')}</span></label><label class="f">${t('accent')}<select id="accent">${tl('accentL').map((a,i)=>`<option value="${i}" ${(S.accent||0)===i?'selected':''}>${a}</option>`).join('')}</select></label>`);

// app updates + deep links
if('serviceWorker' in navigator&&navigator.serviceWorker.controller){navigator.serviceWorker.addEventListener('controllerchange',()=>{if(document.querySelector('.updbar'))return;const b=document.createElement('div');b.className='updbar';b.innerHTML=`<span>${t('updAvail')}</span><button class="btn sm" style="background:#fff;color:var(--teal)" onclick="location.reload()">${t('updNow')}</button>`;document.body.appendChild(b)})}
(function(){const q=new URLSearchParams(location.search).get('go');if(q&&V[q]&&S.onboarded){view={name:q,p:{}};stack=[{name:'home',p:{}}]}else if(S.onboarded&&S.lastView&&V[S.lastView]&&['home','explore','trip','help','tools'].includes(S.lastView))view={name:S.lastView,p:{}}})();

// actions
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act;
 if(['rm','mv','addAct','addPlan','resetItin','addToTrip','xSort','xClear','xDup','xMoveNext','xPlan','xTripOpen','xUseShared','addDay'].includes(a))LIVE.undo=JSON.stringify(S.itin);
 if(S.haptic){try{navigator.vibrate&&navigator.vibrate(8)}catch(_){}}},true);
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;if(a[0]!=='x')return;
 switch(a){
 case 'xExp':view.p[d.k]=!view.p[d.k];render();break;
 case 'xUndo':if(LIVE.undo){S.itin=JSON.parse(LIVE.undo);LIVE.undo=null;save();toast(t('undone'));render()}break;
 case 'xMoveNext':{const di=+d.d,ii=+d.i,it=(S.itin[di]||[])[ii];if(!it)break;if(di+1>=S.itin.length)S.itin.push([]);S.itin[di].splice(ii,1);S.itin[di+1].push(it);save();toast(t('moved',{n:di+2}));render();break}
 case 'xMapDay':view.p.day=+d.d;render();break;
 case 'xShareLink':{const u=planLink();if(navigator.share)navigator.share({title:'Yalla',text:t('shareHead'),url:u}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(u).then(()=>toast(t('linkCopied')));break}
 case 'xUseShared':if(LIVE.shared){S.itin=LIVE.shared;LIVE.shared=null;save();stack=[];view={name:'trip',p:{}};render()}break;
 case 'xDropShared':LIVE.shared=null;render();break;
 case 'xTripSave':{const n=((document.getElementById('trip-name')||{}).value||'').trim().slice(0,40)||t('tripsT')+' '+(S.trips.length+1);S.trips.unshift({name:n,itin:JSON.parse(JSON.stringify(S.itin)),at:Date.now()});S.trips=S.trips.slice(0,10);save();toast(t('tripSaved'));render();break}
 case 'xTripOpen':{const x=S.trips[+d.i];if(x){S.itin=JSON.parse(JSON.stringify(x.itin));save();stack=[];view={name:'trip',p:{}};render()}break}
 case 'xTripDel':S.trips.splice(+d.i,1);save();render();break;
 case 'xRate':S.prate[d.id]=S.prate[d.id]===+d.n?0:+d.n;save();render();break;
 case 'xCopyC':{const c=COORDS[d.id];if(c&&navigator.clipboard)navigator.clipboard.writeText(c.join(', ')).then(()=>toast(t('copied')));break}
 case 'xVisit':if(S.visited.includes(d.id))S.visitedAt[d.id]=Date.now();else delete S.visitedAt[d.id];save();break;
 case 'xSafe':{const p=emc();if(p)openOut('https://wa.me/'+p+'?text='+encodeURIComponent(t('imSafeMsg')));else{toast(t('srNeedContact'));go('settings')}break}
 case 'xLocNow':sendLoc(t('srMsgNow'));break;
 case 'xOffline':{const files=[...Object.keys(PHOTOS).flatMap(k=>['photos/'+k+'.webp','photos/'+k+'-t.webp']),...['fr','de','ru','zh'].map(l=>'lang/'+l+'.json'),'icons/og.jpg','icons/qr.png','admin.html'];toast(t('nbLoading'));Promise.all(files.map(f=>fetch(f).then(r=>r.ok?1:0).catch(()=>0))).then(r=>toast(t('offDone',{n:r.reduce((a,b)=>a+b,0)})));break}
 case 'xShareSpend':{const sp=S.spend||[],cats=tl('catL');const txt=t('spendT')+': '+egp(sp.reduce((a,x)=>a+x.a,0))+'\n'+cats.map((c,i)=>{const v=sp.filter(x=>(x.c??5)===i).reduce((a,x)=>a+x.a,0);return v?c+': '+egp(v):''}).filter(Boolean).join('\n');if(navigator.share)navigator.share({title:'Yalla',text:txt}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>toast(t('copied')));break}
 case 'xCash':{S.cashCount=S.cashCount||{};S.cashCount[d.n]=Math.max(0,(+S.cashCount[d.n]||0)+(+d.d));save();render();break}
 case 'xPhFav':{const i=+d.i,j=S.phFav.indexOf(i);j<0?S.phFav.push(i):S.phFav.splice(j,1);save();render();break}
 case 'xSlow':ARSPEAK(d.txt,.55);break;
 case 'xQuizShow':view.p.show=1;render();break;
 case 'xQuizNext':{let n;do{n=Math.floor(Math.random()*PHRASES.length)}while(n===view.p.i&&PHRASES.length>1);view.p={i:n};render();break}
 case 'xTranslate':{const v=((document.getElementById('big-in')||{}).value||'').trim();openOut('https://translate.google.com/?sl=auto&tl=ar&op=translate&text='+encodeURIComponent(v));break}
 case 'xQibla':startCompass();break;
 case 'xTimer':TM.end=Date.now()+(+d.m)*60000;clearInterval(TM.iv);TM.iv=setInterval(tmTick,500);tmTick();break;
 case 'xTimerStop':TM.end=0;clearInterval(TM.iv);{const el2=document.getElementById('tm-show');if(el2)el2.textContent='00:00'}break;
 case 'xPackAdd':{const v=((document.getElementById('pk-add')||{}).value||'').trim().slice(0,60);if(v){S.packCustom.push(v);save();render()}break}
 case 'xTodoAdd':{const v=((document.getElementById('td-add')||{}).value||'').trim().slice(0,80);if(v){S.todoCustom.push(v);save();render()}break}
 case 'xTipsSeen':S.tipsSeen=1;save();render();break;
 case 'xRead':{try{speechSynthesis.cancel();const m=document.querySelector('main');const u=new SpeechSynthesisUtterance((m?m.innerText:'').slice(0,4000));u.lang=LOCALE[S.lang]||'en-GB';speechSynthesis.speak(u)}catch(_){}break}
 case 'xShareGuide':{const id=view.p.id,txt=t(GG[id])+'\n\n'+tl(id+'L').map((x,i)=>'• '+(GAR[id]?GAR[id][i]+' – ':'')+x).join('\n');if(navigator.share)navigator.share({title:t(GG[id]),text:txt}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>toast(t('copied')));break}
 case 'xClr':{const k=d.k;if(view.p.clr!==k){view.p.clr=k;render();break}S[k]=k==='spend'?[]:{};view.p.clr=null;save();toast(t('cleared'));render();break}
 case 'xPinSet':{const v=(document.getElementById('pin-new')||{}).value||'';if(!/^\d{4}$/.test(v)){toast(t('pinNew'));break}sha(v).then(h=>{S.pinHash=h;save();toast(t('pinOn'));render()});break}
 case 'xPinOff':delete S.pinHash;save();render();break;
 case 'xPinReset':{if(!LIVE.pinRs){LIVE.pinRs=1;el.textContent=t('clrSure');break}try{localStorage.removeItem(KEY)}catch(_){}location.reload();break}
 }});
document.addEventListener('input',e=>{const el=e.target;if(!el)return;
 if(el.id==='day-name'){S.dayNames[el.dataset.d]=el.value.slice(0,40);clearTimeout(TM.dn);TM.dn=setTimeout(save,500)}
 if(el.id==='ph-q'){view.p.q=el.value;const pos=el.selectionStart;render();const n=document.getElementById('ph-q');if(n){n.focus();try{n.setSelectionRange(pos,pos)}catch(_){}}}
 if(el.id==='pin-in'&&el.value.length===4){sha(el.value).then(h=>{if(h===S.pinHash){const o=document.querySelector('.lockov');if(o)o.remove()}else{el.value='';const m=document.getElementById('pin-msg');if(m)m.textContent=t('pinWrong')}})}});
document.addEventListener('change',e=>{const el=e.target;if(!el)return;
 if(el.id==='cmp-a'||el.id==='cmp-b'){view.p[el.id==='cmp-a'?'a':'b']=el.value;render()}
 if(el.id==='tc-zone'){S.tcZone=el.value;save();render()}
 if(el.id==='accent'){S.accent=+el.value;save();applyLook()}
 if(el.dataset&&el.dataset.xdisp6){S[el.dataset.xdisp6]=el.checked;save();if(el.dataset.xdisp6==='autoDark'&&!el.checked)render();applyLook()}
 if(el.dataset&&el.dataset.xpin){const v=el.dataset.xpin,i=S.pins.indexOf(v);el.checked?(i<0&&S.pins.push(v)):(i>=0&&S.pins.splice(i,1));save()}
 if(el.dataset&&el.dataset.xchk==='visit'){const k=el.dataset.i;if(el.checked)S.visitedAt[k]=Date.now();else delete S.visitedAt[k];save()}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target&&e.target.id==='pin-in')e.preventDefault()});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD6 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
