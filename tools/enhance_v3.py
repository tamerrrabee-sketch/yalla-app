# Yalla v3: travel tools (free features from the 100-feature roadmap). Run by tools/build_index.py after enhance_v2.
import json as _json, re as _re3, importlib.util as _ilu
_spec = _ilu.spec_from_file_location('v3text', str(ROOT / 'tools' / 'enhance_v3_text.py'))
_m = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_m)
_LANGS = ['en', 'ar', 'fr', 'de', 'ru', 'zh']
_T3 = {l: {} for l in _LANGS}
for _k, _v in _m.X.items():
    assert len(_v) == 6, 'need 6 languages: ' + _k
    assert not _re3.search(r"[{,]" + _k + r":'", s), 'key already used in the app: ' + _k
    _ph = sorted(_re3.findall(r'\{\w+\}', _v[0])); _n = _v[0].count('|')
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip(), _k + ' empty in ' + _l
        assert sorted(_re3.findall(r'\{\w+\}', _txt)) == _ph, 'placeholder mismatch: ' + _k + ' ' + _l
        assert _txt.count('|') == _n, 'list length mismatch: ' + _k + ' ' + _l
        _T3[_l][_k] = _txt

# ---------- 20. i18n: v3 texts are looked up first ----------
rep("function t(k,v){let s=(T[S.lang]&&T[S.lang][k]!==undefined)?T[S.lang][k]:(T.en[k]!==undefined?T.en[k]:k);",
    "const T3=" + _json.dumps(_T3, ensure_ascii=False, separators=(',', ':')) + ";\n"
    "function t(k,v){let s=(T3[S.lang]&&T3[S.lang][k]!==undefined)?T3[S.lang][k]:(T[S.lang]&&T[S.lang][k]!==undefined)?T[S.lang][k]:(T.en[k]!==undefined?T.en[k]:k);")

# ---------- 21. styles ----------
rep("main{flex:1;padding:4px 16px 120px;",
    ".tgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}"
    ".blist{margin:0;padding-inline-start:18px;line-height:1.55}.blist li{margin:4px 0}"
    ".badge{display:inline-flex;align-items:center;gap:6px;padding:6px 10px;border-radius:999px;font-size:12px;font-weight:700;background:var(--teal-l);color:var(--teal-d)}.badge.off{background:#EEE9E0;color:#9A9286}"
    ".fcall{position:fixed;inset:0;z-index:60;background:linear-gradient(180deg,#1d2b36,#0b1218);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:80px 24px 60px;text-align:center}"
    ".fcall .av{width:110px;height:110px;border-radius:55px;background:#3b4b57;display:grid;place-items:center;font-size:44px;font-weight:700;margin:18px auto}"
    ".fcall .cb{width:72px;height:72px;border-radius:36px;border:none;color:#fff;font-weight:700;display:grid;place-items:center}"
    "@media print{.nav,.top .iconbtn,.noprint,.toast{display:none!important}body,.app{background:#fff!important}main{padding-bottom:0}}"
    "main{flex:1;padding:4px 16px 120px;")

MODULE = r"""
// ---------------- v3: travel tools ----------------
const tl=k=>String(t(k)).split('|');
const SIGHTS=()=>Object.keys(PLACES).filter(k=>PLACES[k].cat==='sight');
['visited'].forEach(k=>{if(!Array.isArray(S[k]))S[k]=[]});['journal','pack','todo'].forEach(k=>{if(!S[k]||typeof S[k]!=='object')S[k]={}});if(!Array.isArray(S.meds))S.meds=[];
const hm=d=>d.toLocaleTimeString(LOCALE[S.lang]||'en-GB',{hour:'2-digit',minute:'2-digit'});
const dshort=d=>d.toLocaleDateString(LOCALE[S.lang]||'en-GB',{day:'numeric',month:'short'});
const emc=()=>{const e=S.emergency||{};const p=String(e.phone||'').replace(/[^\d]/g,'');return p.length>=7?p:''};
const kmBetween=(a,b)=>{const A=COORDS[a],B=COORDS[b];if(!A||!B)return 1e9;const R=6371,r=x=>x*Math.PI/180,dLa=r(B[0]-A[0]),dLo=r(B[1]-A[1]);const h=Math.sin(dLa/2)**2+Math.cos(r(A[0]))*Math.cos(r(B[0]))*Math.sin(dLo/2)**2;return 2*R*Math.asin(Math.sqrt(h))};
const cacheGet=(k,ms)=>{try{const c=JSON.parse(localStorage.getItem(k)||'null');if(c&&Date.now()-c.at<ms)return c.v}catch(_){}return null};
const cacheSet=(k,v)=>{try{localStorage.setItem(k,JSON.stringify({at:Date.now(),v}))}catch(_){}};
const bullets=a=>`<ul class="blist small">${a.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`;
const dlFile=(name,type,data)=>{const l=document.createElement('a');l.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type}));l.download=name;document.body.appendChild(l);l.click();setTimeout(()=>{URL.revokeObjectURL(l.href);l.remove()},1500)};
function openOut(url){const w=window.open('','_blank');if(w){try{w.opener=null}catch(_){}w.location=url}else location.href=url}
function withPos(cb){if(!navigator.geolocation){cb(null);return}navigator.geolocation.getCurrentPosition(p=>{LIVE.pos=[p.coords.latitude,p.coords.longitude];cb(LIVE.pos)},()=>cb(LIVE.pos||null),{enableHighAccuracy:true,timeout:8000,maximumAge:60000})}

// sunrise / sunset (Open-Meteo, free)
function loadSun(){if(LIVE.sun!==undefined)return;LIVE.sun=null;const c=cacheGet('yalla-sun',6*3600000);if(c&&c.day===new Date().toISOString().slice(0,10)){LIVE.sun=c;return}
 fetch('https://api.open-meteo.com/v1/forecast?latitude=30.04&longitude=31.24&daily=sunrise,sunset&forecast_days=1&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{const d=j&&j.daily;if(!d||!d.sunrise)return;LIVE.sun={day:new Date().toISOString().slice(0,10),rise:String(d.sunrise[0]).slice(11,16),set:String(d.sunset[0]).slice(11,16)};cacheSet('yalla-sun',LIVE.sun);if(view.name==='tools')render()}).catch(()=>{})}
const minus60=s=>{const [h,m]=s.split(':').map(Number);const x=h*60+m-60;return String(Math.floor(x/60)).padStart(2,'0')+':'+String(x%60).padStart(2,'0')};
const sunCard=()=>LIVE.sun?`<div class="card"><div class="b small">${t('todayCairo')}</div><div class="row between small" style="margin-top:8px" dir="ltr"><span>☀️ ${t('sunrise')} <b>${LIVE.sun.rise}</b></span><span>🌇 ${t('sunset')} <b>${LIVE.sun.set}</b></span></div><div class="xs muted" style="margin-top:6px">${t('golden',{t:'<span class="ltr">'+minus60(LIVE.sun.set)+'</span>'})}</div></div>`:'';

// Hijri date (Aladhan, free): Ramadan and Eid
function loadHijri(){if(LIVE.hijri!==undefined)return;LIVE.hijri=null;const n=new Date(),key=`${String(n.getDate()).padStart(2,'0')}-${String(n.getMonth()+1).padStart(2,'0')}-${n.getFullYear()}`;const c=cacheGet('yalla-hijri',12*3600000);if(c&&c.key===key){LIVE.hijri=c;return}
 fetch('https://api.aladhan.com/v1/gToH/'+key).then(r=>r.json()).then(j=>{const h=j&&j.data&&j.data.hijri;if(!h)return;LIVE.hijri={key,m:+h.month.number,d:+h.day};cacheSet('yalla-hijri',LIVE.hijri);if(view.name==='home')render()}).catch(()=>{})}
const isEid=h=>h&&((h.m===10&&h.d<=3)||(h.m===12&&h.d>=10&&h.d<=13));
LIVE.hcal={};
function loadHijriCal(ym){if(LIVE.hcal[ym]!==undefined)return;LIVE.hcal[ym]=null;const c=cacheGet('yalla-hcal-'+ym,30*86400000);if(c){LIVE.hcal[ym]=c;return}const [y,m]=ym.split('-');
 fetch(`https://api.aladhan.com/v1/gToHCalendar/${+m}/${y}`).then(r=>r.json()).then(j=>{if(!j||!Array.isArray(j.data))return;const v=j.data.map(x=>{const g=x.gregorian.date.split('-');return {g:`${g[2]}-${g[1]}-${g[0]}`,m:+x.hijri.month.number,d:+x.hijri.day}});LIVE.hcal[ym]=v;cacheSet('yalla-hcal-'+ym,v);if(view.name==='before')render()}).catch(()=>{})}
function tripHijri(){const P=S.profile;if(!P.arrive)return null;const days=[];for(let i=0;i<Math.max(1,P.days||1);i++){const d=new Date(P.arrive+'T12:00');d.setDate(d.getDate()+i);days.push(d.toISOString().slice(0,10))}
 const yms=[...new Set(days.map(d=>d.slice(0,7)))];yms.forEach(loadHijriCal);if(yms.some(y=>!LIVE.hcal[y]))return null;const all={};yms.forEach(y=>LIVE.hcal[y].forEach(x=>all[x.g]=x));
 const ram=days.filter(d=>all[d]&&all[d].m===9),eid=days.filter(d=>isEid(all[d]));return {ram,eid}}

// home extras: active ride, Ramadan/Eid, tools
function homeExtras(){loadHijri();let h='';const r=S.ride;
 if(r)h+=`<div class="card row between" style="margin-top:14px;border-color:var(--teal)"><div><div class="b small">${t('srOn',{t:hm(new Date(r.until))})}</div>${r.note?`<div class="xs muted">${esc(r.note)}</div>`:''}</div><button class="btn sm" data-act="xArrived">${t('srArrived')}</button></div>`;
 const H=LIVE.hijri;if(H&&H.m===9)h+=`<button class="list-item" style="margin-top:14px" data-act="go" data-v="ramadan"><div class="thumb" style="background:var(--gold)">${ic('moon','#fff')}</div><div style="flex:1"><div class="b">${t('rmNow')}</div><div class="xs muted">${LIVE.prayer?t('rmIftar',{t:'<span class="ltr">'+LIVE.prayer.Maghrib+'</span>'}):t('rmT')}</div></div></button>`;
 else if(isEid(H))h+=`<div class="card" style="margin-top:14px"><div class="b">${t('eidNow')}</div><div class="xs muted" style="margin-top:4px">${t('eidD')}</div></div>`;
 h+=`<button class="list-item" style="margin-top:14px;margin-bottom:14px" data-act="go" data-v="tools"><div class="thumb" style="background:var(--teal)">${ic('bulb','#fff')}</div><div style="flex:1"><div class="b">${t('toolsT')}</div><div class="xs muted">${t('toolsD')}</div></div></button>`;return h}

// tools hub
V.tools=()=>{loadSun();const g=(title,items)=>`<div class="sec-title" style="margin:8px 0 0">${title}</div><div class="tgrid">${items.map(([v,i,k])=>`<button class="qa" data-act="go" data-v="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>`;
 return topbar(t('toolsT'))+`<main class="stack">${sunCard()}${g(t('grpSafe'),[['saferide','shield','srT'],['fakecall','phone','fcT'],['embassy','flag','ebT']])}${g(t('grpPlan'),[['plans','list','plT'],['before','cal','bgT'],['packing','doc','pkT'],['ramadan','moon','rmT']])}${g(t('grpGo'),[['metro','map','mtT'],['transit','plane','gaT'],['shopping','tag','shT']])}${g(t('grpMine'),[['passport','flag','ppT'],['journal','chat','jnT'],['meds','heart','mdT']])}</main>`};

// safe ride check-in
V.saferide=()=>{const r=S.ride;if(r)return topbar(t('srT'))+`<main class="stack"><div class="card" style="border-color:var(--teal)"><div class="b">${t('srOn',{t:hm(new Date(r.until))})}</div>${r.note?`<div class="small muted" style="margin-top:4px">${esc(r.note)}</div>`:''}</div><button class="btn" data-act="xArrived">${t('srArrived')}</button><button class="btn sec" data-act="xShareLoc">${t('srShareAgain')}</button><button class="btn sec" data-act="xExtend">${t('srExtend')}</button><button class="btn" style="background:var(--sos)" data-act="xRideHelp">${t('srHelp')}</button></main>`;
 const m=view.p.m||30;return topbar(t('srT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('srD')}</div><div class="b small">${t('srHow')}</div><div class="row wrap" style="gap:8px">${[15,30,45,60,90].map(x=>`<button class="pill ${m===x?'on':''}" data-act="xRideMin" data-m="${x}">${t('srMin',{m:x})}</button>`).join('')}</div>
 <input id="sr-note" maxlength="80" placeholder="${t('srNote')}" value="${esc(view.p.note||'')}" autocomplete="off">${emc()?'':`<div class="warn">${t('srNeedContact')} <a href="#" data-act="go" data-v="settings">${t('settings')}</a></div>`}<button class="btn" data-act="xRideStart">${t('srStart')}</button></main>`};
function sendLoc(msg){const p=emc();if(!p){toast(t('srNeedContact'));return}const w=window.open('','_blank');withPos(pos=>{const url='https://wa.me/'+p+'?text='+encodeURIComponent(msg+(pos?' https://maps.google.com/?q='+pos[0].toFixed(5)+','+pos[1].toFixed(5):''));if(w)w.location=url;else location.href=url})}
function rideAsk(){if(document.getElementById('ride-ask'))return;try{navigator.vibrate&&navigator.vibrate([400,200,400])}catch(_){}const o=document.createElement('div');o.className='overlay';o.id='ride-ask';o.innerHTML=`<div class="sheet stack" role="alertdialog" aria-label="${t('srAsk')}" style="text-align:center"><div class="b" style="font-size:20px">${t('srAsk')}</div><div class="small muted">${t('srAskD')}</div><button class="btn" data-act="xArrived">${t('srArrived')}</button><button class="btn sec" data-act="xExtend">${t('srExtend')}</button><button class="btn" style="background:var(--sos)" data-act="xRideHelp">${t('srHelp')}</button></div>`;document.body.appendChild(o)}
function rideCheck(){const r=S.ride;if(!r)return;const now=Date.now();if(now>=r.until&&!r.asked){r.asked=now;save()}if(r.asked&&!r.sos){if(now-r.asked>10*60000){r.sos=1;save();const o=document.getElementById('ride-ask');if(o)o.remove();openSOS()}else rideAsk()}}
setInterval(rideCheck,15000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)rideCheck()});setTimeout(rideCheck,1500);

// fake call
const FC={};
function ringStart(){try{const A=window.AudioContext||window.webkitAudioContext;if(A){const c=new A(),g=c.createGain();g.gain.value=0;g.connect(c.destination);[440,480].forEach(f=>{const o=c.createOscillator();o.frequency.value=f;o.connect(g);o.start()});FC.ctx=c;let on=false;const tick=()=>{on=!on;g.gain.setTargetAtTime(on?.18:0,c.currentTime,.02)};tick();FC.iv=setInterval(()=>{tick();setTimeout(tick,2000)},4000);setTimeout(tick,2000)}}catch(_){}try{FC.vb=setInterval(()=>navigator.vibrate&&navigator.vibrate([700,300,700]),2500);navigator.vibrate&&navigator.vibrate([700,300,700])}catch(_){}}
function ringStop(){clearInterval(FC.iv);clearInterval(FC.vb);clearInterval(FC.tm);try{FC.ctx&&FC.ctx.close()}catch(_){}try{navigator.vibrate&&navigator.vibrate(0)}catch(_){}FC.ctx=null}
function fakeCall(){const n=S.fcName||t('fcDefault');const o=document.createElement('div');o.className='fcall';o.id='fcall';o.setAttribute('role','dialog');o.innerHTML=`<div><div class="small" style="opacity:.75">${t('fcIncoming')}</div><div class="av">${esc(n[0]||'?')}</div><div style="font-size:30px;font-weight:600">${esc(n)}</div><div id="fc-tm" class="small" style="opacity:.75;margin-top:8px;min-height:18px"></div></div><div class="row" id="fc-btns" style="gap:70px;justify-content:center"><div><button class="cb" style="background:#E53935" data-act="xFcEnd" aria-label="${t('fcDecline')}">${ic('x','#fff',30)}</button><div class="xs" style="margin-top:8px">${t('fcDecline')}</div></div><div><button class="cb" style="background:#2E7D32" data-act="xFcAccept" aria-label="${t('fcAccept')}">${ic('phone','#fff',30)}</button><div class="xs" style="margin-top:8px">${t('fcAccept')}</div></div></div>`;document.body.appendChild(o);ringStart()}
V.fakecall=()=>topbar(t('fcT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('fcD')}</div><label class="f">${t('fcCaller')}<input id="fc-name" maxlength="24" value="${esc(S.fcName||t('fcDefault'))}" autocomplete="off"></label><button class="btn" data-act="xFcNow">${t('fcNow')}</button><button class="btn sec" data-act="xFcLater">${t('fcLater')}</button></main>`;

// embassy finder (OpenStreetMap / Overpass, free)
function loadEmb(force){if(LIVE.emb&&!force)return;const c=force?null:cacheGet('yalla-emb',7*86400000);if(c){LIVE.emb=c;return}LIVE.emb='loading';
 const q='[out:json][timeout:25];(nwr["diplomatic"="embassy"](29.85,31.0,30.25,31.6);nwr["amenity"="embassy"](29.85,31.0,30.25,31.6););out center tags;';
 fetch('https://overpass-api.de/api/interpreter',{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded'}}).then(r=>r.json()).then(j=>{const seen={};const v=(j.elements||[]).map(e=>{const g=e.tags||{};return {c:String(g.country||'').toUpperCase(),n:g.name||'',ne:g['name:en']||'',na:g['name:ar']||'',ph:g.phone||g['contact:phone']||'',w:g.website||g['contact:website']||'',lat:e.lat||(e.center&&e.center.lat),lon:e.lon||(e.center&&e.center.lon)}}).filter(x=>(x.n||x.ne)&&x.lat&&!seen[x.ne+x.n]&&(seen[x.ne+x.n]=1));v.sort((a,b)=>(a.ne||a.n).localeCompare(b.ne||b.n));LIVE.emb=v;cacheSet('yalla-emb',v);if(view.name==='embassy')render()}).catch(()=>{LIVE.emb='err';if(view.name==='embassy')render()})}
const embRow=e=>`<div class="card"><div class="b small">${esc((S.lang==='ar'&&e.na)||e.ne||e.n)}</div><div class="row wrap" style="gap:8px;margin-top:8px">${e.ph?`<a class="tel ltr" href="tel:${esc(e.ph.split(/[;,]/)[0].replace(/[^\d+]/g,''))}">${ic('phone','#055C66',14)}${esc(e.ph.split(/[;,]/)[0])}</a>`:''}<a class="pill" href="https://www.openstreetmap.org/?mlat=${e.lat}&mlon=${e.lon}#map=17/${e.lat}/${e.lon}" target="_blank" rel="noopener">${t('ebMap')}</a>${/^https?:\/\//.test(e.w)?`<a class="pill" href="${esc(e.w)}" target="_blank" rel="noopener">${t('ebWeb')}</a>`:''}</div></div>`;
V.embassy=()=>{loadEmb();const E=LIVE.emb,nat=S.profile.nationality,cn=NAT[nat]?L(NAT[nat]):nat;let body;
 if(E==='loading'||!E)body=`<div class="card empty">${t('ebLoading')}</div>`;else if(E==='err')body=`<div class="warn">${t('ebErr')}</div><button class="btn sec" data-act="xEmbRetry">${t('xRetry')}</button>`;
 else{const mine=E.filter(e=>e.c===nat);body=`<div class="sec-title" style="margin:4px 0 0">${t('ebYours',{c:esc(cn)})}</div>${mine.length?mine.map(embRow).join(''):`<div class="card empty">${t('ebNone')}</div>`}<details><summary class="b small" style="padding:8px 0;cursor:pointer">${t('ebAll')} (${E.length})</summary><div class="stack">${E.map(embRow).join('')}</div></details>`}
 return topbar(t('ebT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('ebD')}</div>${body}<div class="xs muted">© OpenStreetMap contributors</div></main>`};

// ready-made plans
const PLANS={pl1:[[['pyramids','08:00'],['gem','12:30'],['felucca','17:30']]],pl2:[[['pyramids','08:00'],['gem','12:30'],['koshary','19:00']],[['citadel','09:00'],['azhar','11:30'],['khan','13:30'],['felucca','17:30']]],pl3:[[['pyramids','08:00'],['gem','12:30']],[['coptic','09:00'],['tahrir','12:00'],['felucca','17:30']],[['citadel','09:00'],['azhar','11:30'],['khan','13:30'],['koshary','19:00']]],pl4:[[['coptic','09:00'],['citadel','12:00'],['azhar','14:30'],['khan','16:30']]]};
V.plans=()=>topbar(t('plT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('plD')}</div>${Object.keys(PLANS).map(k=>`<div class="card stack" style="gap:8px"><div class="b">${t(k)}</div>${PLANS[k].map((d,i)=>`<div class="xs"><b>${t('day',{n:i+1})}:</b> ${d.map(([id,tm])=>`<span class="ltr">${tm}</span> ${L(PLACES[id])}`).join(' → ')}</div>`).join('')}<button class="btn sm ${view.p.sure===k?'':'sec'}" data-act="xPlan" data-k="${k}">${view.p.sure===k?t('plSure'):t('plLoad')}</button></div>`).join('')}</main>`;

// before you go
V.before=()=>{const P=S.profile;let top;if(!P.arrive)top=`<div class="card"><div class="small">${t('bgNoDate')}</div><button class="btn sm" style="margin-top:10px" data-act="go" data-v="ob1">${t('arrive')}</button></div>`;
 else{const n=Math.ceil((new Date(P.arrive+'T00:00')-new Date(new Date().toDateString()))/86400000);top=`<div class="card" style="text-align:center"><div class="h-display b" style="font-size:30px">${n>0?t('bgDays',{n}):t('bgToday')}</div><div class="xs muted">${dshort(new Date(P.arrive+'T12:00'))}</div></div>`;
  const h=tripHijri();if(h){const f=a=>a.length?dshort(new Date(a[0]+'T12:00'))+(a.length>1?' – '+dshort(new Date(a[a.length-1]+'T12:00')):''):'';if(h.ram.length)top+=`<div class="warn">${t('bgRam',{d:f(h.ram)})} <a href="#" data-act="go" data-v="ramadan">${t('rmT')}</a></div>`;if(h.eid.length)top+=`<div class="warn">${t('bgEid',{d:f(h.eid)})}</div>`}}
 return topbar(t('bgT'))+`<main class="stack">${top}<div class="stack" style="gap:8px">${tl('bgList').map((x,i)=>`<label class="check"><input type="checkbox" data-xchk="todo" data-i="${i}" ${S.todo[i]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}</div><button class="btn sec" data-act="go" data-v="visa">${t('qa_visa')}</button></main>`};

// packing list
V.packing=()=>{const P=S.profile,m=P.arrive?+P.arrive.slice(5,7):(new Date().getMonth()+1);const items=[...tl('pkBase').map((x,i)=>['b'+i,x])];if([11,12,1,2].includes(m))items.push(['w',t('pkWinter')]);if(m>=5&&m<=9)items.push(['s',t('pkSummer')]);if(P.purpose==='medical')items.push(['c',t('pkCare')]);if(P.access)items.push(['a',t('pkAccess')]);
 const done=items.filter(([k])=>S.pack[k]).length;return topbar(t('pkT'))+`<main class="stack"><div class="small muted">${t('pkD')} · <b class="ltr">${done}/${items.length}</b></div><div class="stack" style="gap:8px">${items.map(([k,x])=>`<label class="check"><input type="checkbox" data-xchk="pack" data-i="${k}" ${S.pack[k]?'checked':''}> <span>${esc(x)}</span></label>`).join('')}</div></main>`};

// static guides
V.ramadan=()=>{loadHijri();const H=LIVE.hijri;return topbar(t('rmT'))+`<main class="stack">${H&&H.m===9?`<div class="card"><div class="b">${t('rmNow')}</div>${LIVE.prayer?`<div class="small" style="margin-top:4px">${t('rmIftar',{t:'<b class="ltr">'+LIVE.prayer.Maghrib+'</b>'})}</div>`:''}</div>`:''}<div class="card">${bullets(tl('rmTips'))}</div><div class="xs muted">${t('rmDates')}</div></main>`};
V.metro=()=>topbar(t('mtT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('mtD')}</div>${[['mtL1','#D32F2F'],['mtL2','#F9A825'],['mtL3','#2E7D32']].map(([k,c])=>`<div class="card" style="border-inline-start:6px solid ${c}"><div class="b small">${t(k)}</div>${bullets(tl(k+'s'))}</div>`).join('')}<div class="card"><div class="b small">${t('mtTipsT')}</div>${bullets(tl('mtTips'))}</div><div class="xs muted">${t('gaVerify')}</div></main>`;
V.transit=()=>topbar(t('gaT'))+`<main class="stack"><div class="card"><div class="b small">${t('gaAir')}</div>${bullets(tl('gaAirL'))}</div><button class="btn sec" data-act="go" data-v="arrival">${t('qa_arrival')}</button><div class="card"><div class="b small">${t('gaCity')}</div>${bullets(tl('gaCityL'))}</div><div class="xs muted">${t('gaVerify')}</div></main>`;
V.shopping=()=>topbar(t('shT'))+`<main class="stack"><div class="card">${bullets(tl('shL'))}</div><button class="btn sec" data-act="go" data-v="price">${t('shCheck')}</button></main>`;

// my Egypt passport + share card
function badges(n,m){return [[1,'bd1'],[3,'bd3'],[6,'bd6'],[m,'bdAll']].map(([x,k])=>`<span class="badge ${n>=x?'':'off'}">${n>=x?'★':'☆'} ${t(k)}</span>`).join('')}
V.passport=()=>{const L2=SIGHTS(),n=L2.filter(k=>S.visited.includes(k)).length;return topbar(t('ppT'))+`<main class="stack"><div class="small muted">${t('ppD')}</div><div class="card"><div class="b">${t('ppCount',{n,m:L2.length})}</div><div class="row wrap" style="gap:6px;margin-top:10px">${badges(n,L2.length)}</div></div><div class="stack" style="gap:8px">${L2.map(k=>`<label class="check"><input type="checkbox" data-xchk="visit" data-i="${k}" ${S.visited.includes(k)?'checked':''}> <span>${L(PLACES[k])}</span></label>`).join('')}</div><button class="btn" data-act="xCard">${ic('share','#fff',16)} ${t('shareCard')}</button></main>`};
function tripCard(){const W=1080,H=1350,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');const gr=x.createLinearGradient(0,0,0,H);gr.addColorStop(0,'#0E6E6B');gr.addColorStop(1,'#13202B');x.fillStyle=gr;x.fillRect(0,0,W,H);
 const rtl=S.lang==='ar';x.direction=rtl?'rtl':'ltr';x.textAlign=rtl?'right':'left';const X=rtl?W-90:90;const font=(w,s)=>`${w} ${s}px "Plus Jakarta Sans","IBM Plex Sans Arabic","Noto Sans SC",system-ui,sans-serif`;
 x.fillStyle='#C98A2E';x.fillRect(rtl?W-90-120:90,120,120,10);x.fillStyle='#fff';x.font=font(800,120);x.fillText('Yalla',X,280);x.font=font(700,64);x.fillText(t('cardTitle'),X,390);
 x.fillStyle='rgba(255,255,255,.75)';x.font=font(500,40);x.fillText(t('cardDays',{n:S.itin.length||S.profile.days||1})+'  ·  '+t('ppCount',{n:S.visited.length,m:SIGHTS().length}),X,460);
 let names=S.visited.length?S.visited:[...new Set(S.itin.flat().map(a=>a.id))];names=names.filter(k=>PLACES[k]).slice(0,7);x.fillStyle='#fff';x.font=font(600,48);names.forEach((k,i)=>x.fillText((S.visited.includes(k)?'✓  ':'•  ')+L(PLACES[k]),X,600+i*82));
 x.fillStyle='#C98A2E';x.font=font(700,36);x.fillText('tamerrrabee-sketch.github.io/yalla-app',X,H-110);return c}
function shareCard(){const c=tripCard();c.toBlob(b=>{if(!b)return;const f=new File([b],'yalla-trip.png',{type:'image/png'});if(navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f],title:'Yalla',text:t('cardTitle')}).catch(()=>{});else{dlFile('yalla-trip.png','image/png',b);toast(t('cardSaved'))}},'image/png')}

// travel journal
V.journal=()=>topbar(t('jnT'))+`<main class="stack"><div class="small muted">${t('jnD')}</div>${S.itin.map((_,i)=>{const dt=tripDate(i);return `<label class="f">${t('day',{n:i+1})}${dt?' · '+dshort(new Date(dt+'T12:00')):''}<textarea id="jn-${i}" data-xjn="${i}" rows="4" maxlength="2000" placeholder="${t('jnPh')}">${esc(S.journal[i]||'')}</textarea></label>`}).join('')}<button class="btn sec" data-act="xJnShare">${ic('share','currentColor',16)} ${t('jnShare')}</button></main>`;

// medicine reminders (phone only)
V.meds=()=>topbar(t('mdT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('mdD')}</div><div class="row" style="gap:8px"><input id="md-n" maxlength="40" placeholder="${t('mdName')}" autocomplete="off" style="flex:1"><input id="md-t" type="time" value="08:00" dir="ltr" style="width:110px"></div><button class="btn sm" data-act="xMedAdd">${t('mdAdd')}</button>
 ${S.meds.length?S.meds.map((m,i)=>`<div class="card row between"><div><div class="b small">${esc(m.n)}</div><div class="xs muted ltr">${m.t}</div></div><button class="pill" data-act="xMedDel" data-i="${i}">${t('xDel')}</button></div>`).join('')+`<button class="btn sec" data-act="xMedCal">${ic('cal','currentColor',16)} ${t('mdCal')}</button>`:`<div class="card empty">${t('mdNone')}</div>`}</main>`;
function medIcs(){const now=new Date(),f=x=>x.toISOString().replace(/[-:]/g,'').replace(/\.\d{3}/,''),d0=now.toISOString().slice(0,10).replace(/-/g,'');const ev=S.meds.map((m,i)=>{const hhmm=m.t.replace(':','');return ['BEGIN:VEVENT','UID:med-'+i+'-'+d0+'@yalla','DTSTAMP:'+f(now),'DTSTART:'+d0+'T'+hhmm+'00','DURATION:PT10M','RRULE:FREQ=DAILY','SUMMARY:'+t('mdTake',{n:m.n}).replace(/[,;\\]/g,' '),'BEGIN:VALARM','TRIGGER:PT0M','ACTION:DISPLAY','DESCRIPTION:Yalla','END:VALARM','END:VEVENT'].join('\r\n')});
 dlFile('yalla-medicines.ics','text/calendar',['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Yalla//EN',...ev,'END:VCALENDAR'].join('\r\n'))}

// receipt
V.receipt=()=>{const b=S.bookings.find(x=>x.id===view.p.id);if(!b)return topbar(t('rcT'))+`<main><div class="card empty">—</div></main>`;return topbar(t('rcT'))+`<main class="stack"><div class="card stack" style="gap:10px"><img src="${LOGO}" alt="Yalla" style="height:34px;width:auto;align-self:flex-start"><div class="b" style="font-size:18px">${esc(b.title)}</div><div class="small muted">${esc(b.sub||'')}</div><hr class="s">
 ${[[t('rcNo'),b.id],[t('startCode'),b.code],[t('rcWhen'),b.when?fmtWhen(b.when):'—'],[t('rcStatus'),t('status_'+b.status)],[t('rcTotal'),egp(b.total)]].map(([a,v])=>`<div class="row between small"><span>${a}</span><b class="ltr">${esc(v)}</b></div>`).join('')}<hr class="s"><div class="xs muted">${t('rcNote')}</div></div><button class="btn noprint" data-act="xPrint">${t('rcPrint')}</button></main>`};

// actions for the v3 tools
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;if(a[0]!=='x')return;
 switch(a){
 case 'xRideMin':view.p.m=+d.m;render();break;
 case 'xRideStart':{if(!emc()){toast(t('srNeedContact'));go('settings');break}const m=view.p.m||30,note=((document.getElementById('sr-note')||{}).value||'').trim().slice(0,80);S.ride={until:Date.now()+m*60000,note,asked:0};save();sendLoc(t('srMsg',{t:hm(new Date(S.ride.until))})+(note?' ('+note+')':''));render();break}
 case 'xShareLoc':sendLoc(t('srMsgNow'));break;
 case 'xExtend':{const r=S.ride;if(!r)break;r.until=Math.max(Date.now(),r.until)+15*60000;r.asked=0;r.sos=0;save();const o=document.getElementById('ride-ask');if(o)o.remove();render();break}
 case 'xArrived':{const o=document.getElementById('ride-ask');if(o)o.remove();const had=!!S.ride;S.ride=null;save();render();if(had&&emc())openOut('https://wa.me/'+emc()+'?text='+encodeURIComponent(t('srMsgSafe')));break}
 case 'xRideHelp':{const o=document.getElementById('ride-ask');if(o)o.remove();if(S.ride){S.ride.sos=1;save()}openSOS();break}
 case 'xFcNow':S.fcName=((document.getElementById('fc-name')||{}).value||'').trim().slice(0,24);save();fakeCall();break;
 case 'xFcLater':S.fcName=((document.getElementById('fc-name')||{}).value||'').trim().slice(0,24);save();toast(t('fcSet'));setTimeout(fakeCall,30000);break;
 case 'xFcAccept':{ringStop();const b=document.getElementById('fc-btns');if(b)b.innerHTML=`<div><button class="cb" style="background:#E53935" data-act="xFcEnd" aria-label="${t('fcEnd')}">${ic('x','#fff',30)}</button><div class="xs" style="margin-top:8px">${t('fcEnd')}</div></div>`;const st=Date.now();FC.tm=setInterval(()=>{const s=Math.floor((Date.now()-st)/1000),o=document.getElementById('fc-tm');if(o)o.textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')},1000);break}
 case 'xFcEnd':{ringStop();const o=document.getElementById('fcall');if(o)o.remove();break}
 case 'xEmbRetry':loadEmb(true);render();break;
 case 'xPlan':{if(view.p.sure!==d.k&&S.itin.some(x=>x.length)){view.p.sure=d.k;render();break}S.itin=PLANS[d.k].map(day=>day.map(([id,time])=>({id,time})));save();toast(t('plDone'));stack=[];view={name:'trip',p:{}};render();window.scrollTo(0,0);break}
 case 'xSort':{const i=+d.d,items=S.itin[i]||[];if(items.length<3){toast(t('sorted'));break}const times=items.map(x=>x.time).sort(),left=items.slice(1),out=[items[0]];while(left.length){const last=out[out.length-1].id;let bi=0;left.forEach((x,j)=>{if(kmBetween(last,x.id)<kmBetween(last,left[bi].id))bi=j});out.push(left.splice(bi,1)[0])}out.forEach((x,j)=>x.time=times[j]);S.itin[i]=out;save();toast(t('sorted'));render();break}
 case 'xVisit':{const k=d.id,i=S.visited.indexOf(k);i<0?S.visited.push(k):S.visited.splice(i,1);save();render();break}
 case 'xCard':shareCard();break;
 case 'xJnShare':{const txt=t('jnT')+'\n\n'+S.itin.map((_,i)=>S.journal[i]?t('day',{n:i+1})+':\n'+S.journal[i]:'').filter(Boolean).join('\n\n');if(navigator.share)navigator.share({title:'Yalla',text:txt}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>toast(t('copied')));break}
 case 'xMedAdd':{const n=((document.getElementById('md-n')||{}).value||'').trim().slice(0,40),tm=(document.getElementById('md-t')||{}).value||'08:00';if(!n){toast(t('mdName'));break}S.meds.push({n,t:tm});S.meds.sort((a,b)=>a.t.localeCompare(b.t));save();render();break}
 case 'xMedDel':S.meds.splice(+d.i,1);save();render();break;
 case 'xMedCal':medIcs();break;
 case 'xPrint':window.print();break;
 }});
document.addEventListener('change',e=>{const el=e.target;if(!el||!el.dataset)return;const k=el.dataset.xchk;if(k){const i=el.dataset.i;if(k==='visit'){const j=S.visited.indexOf(i);el.checked?(j<0&&S.visited.push(i)):(j>=0&&S.visited.splice(j,1));save();render();return}S[k][i]=el.checked;save();if(k==='pack')render();return}
 if(el.dataset.xjn!==undefined){S.journal[el.dataset.xjn]=el.value.slice(0,2000);save();toast('✓')}});
document.addEventListener('input',e=>{const el=e.target;if(el&&el.id==='sr-note')view.p.note=el.value;if(el&&el.dataset&&el.dataset.xjn!==undefined){S.journal[el.dataset.xjn]=el.value.slice(0,2000);clearTimeout(FC.js);FC.js=setTimeout(save,600)}});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MODULE + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

# ---------- 22. hooks into existing screens ----------
# home: active ride, Ramadan/Eid, travel tools
rep("""<div class="row between"><div class="sec-title">${t('today')}</div>""",
    """${homeExtras()}<div class="row between"><div class="sec-title">${t('today')}</div>""")
# help: travel tools
rep("""<button class="list-item" data-act="go" data-v="join" style="margin-top:8px">""",
    """<button class="list-item" data-act="go" data-v="tools" style="margin-top:8px"><div class="thumb" style="background:var(--teal)">${ic('bulb','#fff')}</div><div style="flex:1"><div class="b">${t('toolsT')}</div><div class="xs muted">${t('toolsD')}</div></div></button><button class="list-item" data-act="go" data-v="join" style="margin-top:8px">""")
# my trip: shortest route
rep("""<button class="pill" data-act="shareTrip">""",
    """<button class="pill" data-act="xSort" data-d="${d}">${ic('map','currentColor',14)} ${t('smartSort')}</button><button class="pill" data-act="shareTrip">""")
# place page: best time, directions, visited
rep("""<button class="btn" data-act="addToTrip" data-id="${k}">${t('addToTrip')}</button>""",
    """${T3.en['bt_'+k]?`<div class="info"><b>${t('bestTime')}:</b> ${t('bt_'+k)}</div>`:''}${COORDS[k]?`<div class="row" style="gap:8px"><a class="btn sec" style="display:grid;place-items:center;text-decoration:none;flex:1" href="https://www.google.com/maps/dir/?api=1&destination=${COORDS[k][0]},${COORDS[k][1]}&travelmode=walking" target="_blank" rel="noopener">${t('walkDir')}</a><a class="btn sec" style="display:grid;place-items:center;text-decoration:none;flex:1" href="https://www.google.com/maps/dir/?api=1&destination=${COORDS[k][0]},${COORDS[k][1]}&travelmode=driving" target="_blank" rel="noopener">${t('driveDir')}</a></div>`:''}${p.cat==='sight'?`<button class="pill ${S.visited.includes(k)?'on':''}" style="align-self:flex-start" data-act="xVisit" data-id="${k}">${S.visited.includes(k)?'✓ '+t('visited'):t('markVisited')}</button>`:''}<button class="btn" data-act="addToTrip" data-id="${k}">${t('addToTrip')}</button>""")
# bookings: receipt
rep("""<div class="row wrap" style="gap:6px;justify-content:flex-end">${canCancel(b)?""",
    """<div class="row wrap" style="gap:6px;justify-content:flex-end"><button class="pill" data-act="go" data-v="receipt" data-id="${b.id}">${t('rcT')}</button>${canCancel(b)?""")
# care request: medical visa letter + companion help
rep("""<label class="check"><input type="checkbox" id="cr-ok">""",
    """<label class="check"><input type="checkbox" id="cr-visa"> <span>${t('crVisa')}</span></label><label class="check"><input type="checkbox" id="cr-comp"> <span>${t('crComp')}</span></label><label class="check"><input type="checkbox" id="cr-ok">""")
rep("treatment:g('cr-what'),",
    "treatment:g('cr-what')+((document.getElementById('cr-visa')||{}).checked?' [Needs medical visa invitation letter]':'')+((document.getElementById('cr-comp')||{}).checked?' [Companion needs help: hotel, transport, translator]':''),")
