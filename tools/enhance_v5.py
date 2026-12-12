# Yalla v5: 50 more free features. Run by tools/build_index.py after enhance_v4.
import json as _json5, re as _re5, importlib.util as _ilu5
_sp5 = _ilu5.spec_from_file_location('v5text', str(ROOT / 'tools' / 'enhance_v5_text.py'))
_m5 = _ilu5.module_from_spec(_sp5); _sp5.loader.exec_module(_m5)
_T5 = {l: {} for l in _LANGS}
for _k, _v in _m5.X.items():
    assert len(_v) == 6, 'need 6 languages: ' + _k
    assert _k not in _m.X, 'key already in v3: ' + _k
    assert not _re5.search(r"[{,]" + _k + r":'", s), 'key already used in the app: ' + _k
    _ph = sorted(_re5.findall(r'\{\w+\}', _v[0])); _n = _v[0].count('|')
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip(), _k + ' empty in ' + _l
        assert sorted(_re5.findall(r'\{\w+\}', _txt)) == _ph, 'placeholder mismatch: ' + _k + ' ' + _l
        assert _txt.count('|') == _n, 'list length mismatch: ' + _k + ' ' + _l
        _T5[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    "\nconst T5=" + _json5.dumps(_T5, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T5).forEach(l=>Object.assign(T3[l],T5[l]));\nfunction t(k,v){let s=(T3[")

CSS5 = (
 ".bigov{position:fixed;inset:0;z-index:70;background:#fff;color:#13202B;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:28px;text-align:center;gap:18px}"
 ".bigov .big{font-size:clamp(40px,11vw,96px);font-weight:800;line-height:1.25;font-family:'IBM Plex Sans Arabic',Inter,sans-serif;word-break:break-word}"
 ".strobe{position:fixed;inset:0;z-index:70;background:#fff;display:grid;place-items:end center;padding-bottom:40px;color:#13202B;font-weight:700}"
 ".stat{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}.stat .card{text-align:center}.stat .n{font-size:28px;font-weight:800;font-family:'Space Grotesk',sans-serif}"
 ".ntable{width:100%;border-collapse:collapse;font-size:15px}.ntable td{padding:8px 6px;border-bottom:1px solid var(--line)}.ntable .ea{font-size:22px;font-weight:700}"
 "html.y-hc{--muted:#2B3640;--line:#7A8590}html.y-hc .card,html.y-hc .list-item,html.y-hc .qa,html.y-hc .check,html.y-hc input,html.y-hc select,html.y-hc textarea{border-width:2px;border-color:#4A5560}html.y-hc a{text-decoration:underline}html.y-hc .muted{color:#2B3640}"
 "html.y-rm *,html.y-rm *::before,html.y-rm *::after{animation:none!important;transition:none!important}"
 "html.y-er .btn{height:60px;font-size:18px}html.y-er .small{font-size:15px}html.y-er .xs{font-size:13.5px}html.y-er .qa{height:100px;font-size:14px}html.y-er .pill{font-size:15px;padding:10px 16px}html.y-er body{font-size:17px}"
)
s = s.replace("</style>", CSS5 + "</style>", 1)

MOD5 = r"""
// ---------------- v5: 50 more features ----------------
['favs','recent'].forEach(k=>{if(!Array.isArray(S[k]))S[k]=[]});if(!S.pnotes||typeof S.pnotes!=='object')S.pnotes={};
const cairoNow=()=>{const p=new Intl.DateTimeFormat('en-GB',{timeZone:'Africa/Cairo',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date());const g=x=>+((p.find(y=>y.type===x)||{}).value||0);return {h:g('hour')%24,m:g('minute')}};
const cairoHM=()=>{const n=cairoNow();return String(n.h).padStart(2,'0')+':'+String(n.m).padStart(2,'0')};
function isOpen(k){const p=PLACES[k];if(!p||!p.hours)return null;const m=String(p.hours).match(/(\d\d):(\d\d)\D+(\d\d):(\d\d)/);if(!m)return /24/.test(p.hours)?true:null;const n=cairoNow(),c=n.h*60+n.m,a=+m[1]*60+ +m[2],b=+m[3]*60+ +m[4];return b>a?(c>=a&&c<b):(c>=a||c<b)}
const openBadge=k=>{const o=isOpen(k);return o==null?'':` · <b style="color:${o?'#0E7A3A':'#B91C1C'}">${t(o?'openNow':'closedNow')}</b>`};
const eaDigits=n=>String(n).replace(/\d/g,d=>'٠١٢٣٤٥٦٧٨٩'[d]);
const gGuide=id=>({sc:'scT',lp:'lpT',hl:'hlT',mn:'mnT',cs:'csT',fd:'fdT',wm:'wmT',ag:'agT'})[id];

// big text + alarms
const AL={};
function bigShow(txt,sub){const o=document.createElement('div');o.className='bigov';o.setAttribute('role','dialog');o.innerHTML=`<div class="big" dir="auto">${esc(txt)}</div>${sub?`<div class="small muted" dir="auto">${esc(sub)}</div>`:''}<div class="xs muted">${t('alStop')}</div>`;o.addEventListener('click',()=>o.remove());document.body.appendChild(o)}
function alarmStop(){clearInterval(AL.iv);try{AL.ctx&&AL.ctx.close()}catch(_){}AL.ctx=null;document.querySelectorAll('.strobe').forEach(x=>x.remove())}
function strobe(){alarmStop();const o=document.createElement('div');o.className='strobe';o.textContent=t('alStop');o.addEventListener('click',alarmStop);document.body.appendChild(o);let on=0;AL.iv=setInterval(()=>{on^=1;o.style.background=on?'#fff':'#C2410C'},180)}
function siren(){alarmStop();try{const A=window.AudioContext||window.webkitAudioContext;const c=new A(),o=c.createOscillator(),g=c.createGain();o.type='sawtooth';g.gain.value=.25;o.connect(g);g.connect(c.destination);o.start();AL.ctx=c;let up=1;const sw=()=>{o.frequency.setTargetAtTime(up?1300:650,c.currentTime,.25);up^=1};sw();AL.iv=setInterval(sw,600)}catch(_){}const ov=document.createElement('div');ov.className='strobe';ov.style.background='#C2410C';ov.style.color='#fff';ov.textContent=t('alStop');ov.addEventListener('click',alarmStop);document.body.appendChild(ov)}

// environment: UV + air quality (Open-Meteo, free)
function loadEnv(){if(LIVE.env!==undefined)return;LIVE.env=null;const c=cacheGet('yalla-env',3600000);if(c){LIVE.env=c;return}
 Promise.all([fetch('https://api.open-meteo.com/v1/forecast?latitude=30.04&longitude=31.24&daily=uv_index_max&forecast_days=1&timezone=Africa%2FCairo').then(r=>r.json()).catch(()=>null),fetch('https://air-quality-api.open-meteo.com/v1/air-quality?latitude=30.04&longitude=31.24&current=us_aqi').then(r=>r.json()).catch(()=>null)]).then(([a,b])=>{const uv=a&&a.daily&&a.daily.uv_index_max?a.daily.uv_index_max[0]:null,aq=b&&b.current?b.current.us_aqi:null;if(uv==null&&aq==null)return;LIVE.env={uv,aq};cacheSet('yalla-env',LIVE.env);if(view.name==='tools')render()})}
const uvCat=u=>tl('uvL')[u<3?0:u<6?1:u<8?2:u<11?3:4];
const aqCat=a=>tl('aqL')[a<=50?0:a<=100?1:a<=150?2:a<=200?3:a<=300?4:5];
function nextPrayer(){const P=LIVE.prayer;if(!P)return '';const cur=cairoHM();const k=['Fajr','Dhuhr','Asr','Maghrib','Isha'].find(x=>P[x]>cur)||'Fajr';return t('nextPr',{p:t('pr_'+k),t:'<span class="ltr">'+P[k]+'</span>'})}
function todayCard2(){loadEnv();const tz=Intl.DateTimeFormat().resolvedOptions().timeZone,E=LIVE.env;const home=tz&&tz!=='Africa/Cairo'?` · ${t('clockHome')} <b class="ltr">${new Date().toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'})}</b>`:'';
 return `<div class="card small stack" style="gap:6px"><div>🕒 ${t('clockCairo')} <b class="ltr">${cairoHM()}</b>${home}</div>${LIVE.prayer?`<div>🕌 ${nextPrayer()}</div>`:''}${E?`<div>${E.uv!=null?`☀️ ${t('uvT')} <b class="ltr">${Math.round(E.uv)}</b> · ${uvCat(E.uv)}`:''}${E.uv!=null&&E.aq!=null?' &nbsp; ':''}${E.aq!=null?`🌫️ ${t('aqT')} <b class="ltr">${Math.round(E.aq)}</b> · ${aqCat(E.aq)}`:''}</div>`:''}</div>`}

// home: countdown + next up
function homeExtras2(){const P=S.profile;let h='';if(P.arrive){const n=Math.ceil((new Date(P.arrive+'T00:00')-new Date(new Date().toDateString()))/86400000);if(n>0)h+=`<button class="list-item" style="margin-bottom:14px" data-act="go" data-v="before"><div class="thumb" style="background:var(--gold)">${ic('cal','#fff')}</div><div style="flex:1"><div class="b">${t('bgDays',{n})}</div><div class="xs muted">${t('bgT')}</div></div></button>`}
 const cur=cairoHM(),nx=(S.itin[0]||[]).filter(a=>a.time>cur&&PLACES[a.id]).sort((a,b)=>a.time.localeCompare(b.time))[0];
 if(nx)h+=`<div class="sec-title" style="margin-top:0">${t('nextUp')}</div><button class="list-item" style="margin-bottom:14px" data-act="place" data-id="${nx.id}"><div class="thumb" style="${thumbBg(nx.id,PLACES[nx.id].color,1)}">${nx.time}</div><div style="flex:1"><div class="b">${L(PLACES[nx.id])}</div><div class="xs muted">${L(PLACES[nx.id].area)}${openBadge(nx.id)}</div></div></button>`;return h}

// tools hub: more groups
function g2(title,items){return `<div class="sec-title" style="margin:8px 0 0">${title}</div><div class="tgrid">${items.map(([v,i,k,id])=>v[0]==='x'?`<button class="qa" data-act="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`:`<button class="qa" data-act="go" data-v="${v}"${id?` data-id="${id}"`:''}>${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>`}
function toolsMore(){return g2(t('grpSafe')+' +',[['excards','chat','ecT'],['alarm','sound','alT'],['ecard','doc','ecardT'],['g','shield','scT','sc'],['g','doc','lpT','lp'],['xSendPlan','share','sendPlan']])
 +g2(t('grpMoney'),[['split','list','splitT'],['budget','tag','bdT'],['bargain','tag','bgnT'],['g','bulb','mnT','mn']])
 +g2(t('grpGo')+' +',[['nearby','explore','nbT'],['distance','map','dsT'],['hotelloc','bed','hlocT'],['favs','heart','favT'],['units','list','unT']])
 +g2(t('grpLang'),[['numbers','list','numT'],['bigtext','chat','bigT']])
 +g2(t('grpHealth'),[['g','heart','hlT','hl'],['water','sun','waT'],['g','guide','agT','ag']])
 +g2(t('grpGuides'),[['g','bulb','csT','cs'],['g','food','fdT','fd'],['g','guide','wmT','wm'],['xSurprise','globe','surprise']])
 +g2(t('grpMe'),[['stats','list','stT'],['data','doc','dataT'],['display','gear','dispT'],['search','explore','srchT'],['keys','list','kbT']])}

// generic guide
V.g=()=>{const id=view.p.id;if(!gGuide(id))return topbar('')+'<main></main>';return topbar(t(gGuide(id)))+`<main class="stack"><div class="card">${bullets(tl(id+'L'))}</div>${id==='mn'?`<button class="btn sec" data-act="go" data-v="price">${t('shCheck')}</button>`:''}${id==='wm'?`<button class="btn sec" data-act="go" data-v="saferide">${t('srT')}</button>`:''}${id==='ag'?`<button class="btn sec" data-act="go" data-v="explore">${t('exploreT')}</button>`:''}${id==='lp'?`<button class="btn sec" data-act="go" data-v="embassy">${t('ebT')}</button>`:''}</main>`};

// safety
const ECAR=['محتاج دكتور','من فضلك اطلب الإسعاف','من فضلك اطلب الشرطة','أنا تايه. ممكن تساعدني؟','عندي حساسية من الأكل ده','من فضلك وصّلني لمستشفى'];
V.excards=()=>topbar(t('ecT'))+`<main class="stack"><div class="small muted">${t('ecD')}</div><div class="stack">${ECAR.map((a,i)=>`<button class="list-item" data-act="xBig" data-i="${i}"><div style="flex:1"><div class="b" lang="ar" dir="rtl" style="font-size:20px;text-align:right">${a}</div><div class="xs muted">${esc(tl('ecL')[i])}</div></div></button>`).join('')}</div></main>`;
V.alarm=()=>topbar(t('alT'))+`<main class="stack"><div class="small muted">${t('alD')}</div><button class="btn" style="background:var(--sos)" data-act="xSiren">${ic('sound','#fff',18)} ${t('alSiren')}</button><button class="btn dark" data-act="xStrobe">${t('alLight')}</button><div class="xs muted">${t('alWarn')}</div></main>`;
V.ecard=()=>{const P=S.profile,E=S.emergency||{},M=S.med||{};const r=(a,b)=>b?`<div class="row between small"><span>${a}</span><b>${esc(b)}</b></div>`:'';return topbar(t('ecardT'))+`<main class="stack"><div class="small muted noprint">${t('ecardD')}</div><div class="card stack" style="gap:8px;border:2px solid var(--sos)"><div class="row between"><img src="${LOGO}" alt="Yalla" style="height:28px"><b style="color:var(--sos)">SOS</b></div>${r(t('name'),P.name)}${r(t('ecHotel'),P.hotel)}${r(t('ecContact'),[E.name,E.phone].filter(Boolean).join(' · '))}${r(t('medBlood'),M.blood)}${r(t('medAllergy').replace(/\s*[(（].*$/,''),M.allergy)}${r(t('medCond'),M.cond)}<hr class="s"><div class="b small">${t('emergency')}</div>${[['police','122'],['ambulance','123'],['touristPolice','126']].map(([k,n])=>`<div class="row between small"><span>${t(k)}</span><b class="ltr">${n}</b></div>`).join('')}</div><button class="btn noprint" data-act="xPrint">${t('rcPrint')}</button></main>`};

// money
V.split=()=>topbar(t('splitT'))+`<main class="stack"><label class="f">${t('splitTotal')}<input id="sp-total" type="number" inputmode="decimal" min="0" value="${view.p.tot||''}" dir="ltr"></label><label class="f">${t('splitPeople')}<input id="sp-n" type="number" inputmode="numeric" min="1" value="${view.p.n||2}" dir="ltr"></label><label class="f">${t('splitTip')}<select id="sp-tip">${[0,10,12,15].map(x=>`<option value="${x}" ${(view.p.tip??10)==x?'selected':''}>${x}%</option>`).join('')}</select></label><div class="card" style="text-align:center"><div class="small muted">${t('splitEach')}</div><div id="sp-out" class="h-display b" style="font-size:32px">—</div></div></main>`;
function splitCalc(){const T=+(document.getElementById('sp-total')||{}).value||0,n=Math.max(1,+(document.getElementById('sp-n')||{}).value||1),tp=+(document.getElementById('sp-tip')||{}).value||0;view.p.tot=T||'';view.p.n=n;view.p.tip=tp;const o=document.getElementById('sp-out');if(o)o.textContent=T?egp(Math.ceil(T*(1+tp/100)/n)):'—'}
V.budget=()=>{const B=+S.budget||0,sp=S.spend||[],tot=sp.reduce((a,x)=>a+x.a,0);return topbar(t('bdT'))+`<main class="stack"><label class="f">${t('bdSet')}<input id="bd-in" type="number" inputmode="numeric" min="0" value="${B||''}" dir="ltr"></label>
 <div class="stack" style="gap:8px">${S.itin.map((_,i)=>{const s=sp.filter(x=>x.d===i).reduce((a,x)=>a+x.a,0);return `<div class="card row between small"><span>${t('bdToday',{n:i+1})}: <b class="ltr">${egp(s)}</b></span>${B?`<b style="color:${s>B?'#B91C1C':'#0E7A3A'}">${s>B?t('bdOver',{n:egp(s-B)}):t('bdLeft',{n:egp(B-s)})}</b>`:''}</div>`}).join('')}</div>
 <div class="card row between"><span class="b">${t('bdTrip')}</span><b class="ltr">${egp(tot)}${B?' / '+egp(B*S.itin.length):''}</b></div>${sp.length?`<button class="btn sec" data-act="xCsv">${t('bdCsv')}</button>`:`<div class="xs muted">${t('bdAdd')}</div>`}</main>`};
V.bargain=()=>topbar(t('bgnT'))+`<main class="stack"><label class="f">${t('bgnAsk')}<input id="bg-ask" type="number" inputmode="numeric" min="0" dir="ltr" value="${view.p.ask||''}"></label><div class="card stack" style="gap:6px"><div class="row between"><span>${t('bgnOpen')}</span><b id="bg-open" class="ltr">—</b></div><div class="row between"><span>${t('bgnFair')}</span><b id="bg-fair" class="ltr">—</b></div></div><div class="xs muted">${t('bgnD')}</div></main>`;
function bargainCalc(){const a=+(document.getElementById('bg-ask')||{}).value||0;view.p.ask=a||'';const o=document.getElementById('bg-open'),f=document.getElementById('bg-fair');if(!o)return;o.textContent=a?egp(Math.round(a*.5/5)*5):'—';f.textContent=a?egp(Math.round(a*.6/5)*5)+' – '+egp(Math.round(a*.75/5)*5):'—'}

// trip extras
V.tripprint=()=>topbar(t('tripPrintT'))+`<main class="stack">${S.itin.map((day,i)=>{const dt=tripDate(i);return `<div class="card"><div class="b">${t('day',{n:i+1})}${dt?' · '+dshort(new Date(dt+'T12:00')):''}</div>${day.length?day.map(a=>`<div class="row between small" style="margin-top:6px"><span>${L(PLACES[a.id])}${S.pnotes[a.id]?`<br><span class="xs muted">${esc(S.pnotes[a.id])}</span>`:''}</span><b class="ltr">${a.time}</b></div>`).join(''):`<div class="xs muted">—</div>`}</div>`}).join('')}<button class="btn noprint" data-act="xPrint">${t('rcPrint')}</button></main>`;
function tripIcs(){const a=S.profile.arrive;if(!a){toast(t('bgNoDate'));go('ob1');return}const f=x=>x.toISOString().replace(/[-:]/g,'').replace(/\.\d{3}/,'');const ev=[];S.itin.forEach((day,i)=>{const d=tripDate(i).replace(/-/g,'');day.forEach((x,j)=>{if(!PLACES[x.id])return;ev.push(['BEGIN:VEVENT','UID:trip-'+i+'-'+j+'-'+x.id+'@yalla','DTSTAMP:'+f(new Date()),'DTSTART;TZID=Africa/Cairo:'+d+'T'+x.time.replace(':','')+'00','DURATION:PT2H','SUMMARY:'+L(PLACES[x.id]).replace(/[,;\\]/g,' '),'LOCATION:'+(COORDS[x.id]?COORDS[x.id].join('\\,'):''),'END:VEVENT'].join('\r\n'))})});dlFile('yalla-trip.ics','text/calendar',['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Yalla//EN',...ev,'END:VCALENDAR'].join('\r\n'))}

// places: saved, recent, distance, hotel, nearby
const plRow=k=>`<button class="list-item" data-act="place" data-id="${k}"><div class="thumb" style="${thumbBg(k,PLACES[k].color,1)}"></div><div style="flex:1"><div class="b">${L(PLACES[k])}</div><div class="xs muted">${L(PLACES[k].area)}${openBadge(k)}</div></div></button>`;
V.favs=()=>{const F=S.favs.filter(k=>PLACES[k]),R=S.recent.filter(k=>PLACES[k]).slice(0,8);return topbar(t('favT'))+`<main class="stack">${F.length?`<div class="stack">${F.map(plRow).join('')}</div>`:`<div class="card empty">${t('favNone')}</div>`}${R.length?`<div class="sec-title">${t('recentT')}</div><div class="stack">${R.map(plRow).join('')}</div>`:''}</main>`};
const _vPlace=V.place;V.place=()=>{const k=view.p.id;if(PLACES[k]){const i=S.recent.indexOf(k);if(i)(i>0&&S.recent.splice(i,1),i!==0&&S.recent.unshift(k));S.recent=S.recent.slice(0,12);save()}return _vPlace()};
V.distance=()=>{const ks=Object.keys(COORDS).filter(k=>PLACES[k]);const a=view.p.a||ks[0],b=view.p.b||ks[1];const km=kmBetween(a,b),road=km*1.35;const opt=(id,v)=>`<select id="${id}">${ks.map(k=>`<option value="${k}" ${k===v?'selected':''}>${L(PLACES[k])}</option>`).join('')}</select>`;
 return topbar(t('dsT'))+`<main class="stack"><label class="f">${t('dsFrom')}${opt('ds-a',a)}</label><label class="f">${t('dsTo')}${opt('ds-b',b)}</label><div class="card stack" style="gap:8px"><div class="row between"><span>${t('dsKm')}</span><b class="ltr">${km.toFixed(1)} km</b></div><div class="row between"><span>${t('dsWalk')}</span><b>${t('dsMin',{n:Math.round(road/4.5*60)})}</b></div><div class="row between"><span>${t('dsDrive')}</span><b>${t('dsMin',{n:Math.max(5,Math.round(road/18*60))})}</b></div></div><a class="btn sec" style="display:grid;place-items:center;text-decoration:none" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&origin=${COORDS[a].join(',')}&destination=${COORDS[b].join(',')}">${t('driveDir')}</a><div class="xs muted">${t('dsNote')}</div></main>`};
V.hotelloc=()=>{const h=S.hotelPos;return topbar(t('hlocT'))+`<main class="stack"><div class="small muted">${t('hlocD')}</div>${S.profile.hotel?`<div class="card b">${esc(S.profile.hotel)}</div>`:''}${h?`<a class="btn" style="display:grid;place-items:center;text-decoration:none" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${h[0]},${h[1]}">${t('hlocBack')}</a><a class="xs" target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat=${h[0]}&mlon=${h[1]}#map=17/${h[0]}/${h[1]}">${t('ebMap')}</a>`:`<div class="card empty">${t('hlocNone')}</div>`}<button class="btn ${h?'sec':''}" data-act="xHotelSave">${t('hlocSave')}</button></main>`};
function loadNearby(){LIVE.nb={st:'loading'};withPos(pos=>{if(!pos){LIVE.nb={st:'noloc'};if(view.name==='nearby')render();return}const ck='yalla-nb-'+pos[0].toFixed(2)+','+pos[1].toFixed(2),c=cacheGet(ck,1800000);if(c){LIVE.nb={st:'ok',v:c,pos};if(view.name==='nearby')render();return}
 const q=`[out:json][timeout:25];(nwr["amenity"~"^(pharmacy|atm|hospital|clinic)$"](around:2000,${pos[0]},${pos[1]}););out center tags;`;
 fetch('https://overpass-api.de/api/interpreter',{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded'}}).then(r=>r.json()).then(j=>{const v=(j.elements||[]).map(e=>{const g=e.tags||{};return {a:g.amenity,n:(S.lang==='ar'&&g['name:ar'])||g['name:en']||g.name||'',lat:e.lat||(e.center&&e.center.lat),lon:e.lon||(e.center&&e.center.lon)}}).filter(x=>x.lat);cacheSet(ck,v);LIVE.nb={st:'ok',v,pos};if(view.name==='nearby')render()}).catch(()=>{LIVE.nb={st:'err'};if(view.name==='nearby')render()})})}
V.nearby=()=>{if(!LIVE.nb)loadNearby();const N=LIVE.nb;let body;if(N.st==='loading')body=`<div class="card empty">${t('nbLoading')}</div>`;else if(N.st==='noloc')body=`<div class="warn">${t('nbNeedLoc')}</div><button class="btn sec" data-act="xNbRetry">${t('xRetry')}</button>`;else if(N.st==='err')body=`<div class="warn">${t('ebErr')}</div><button class="btn sec" data-act="xNbRetry">${t('xRetry')}</button>`;
 else{const P=N.pos,dist=x=>{const R=6371000,r=y=>y*Math.PI/180,a=Math.sin(r(x.lat-P[0])/2)**2+Math.cos(r(P[0]))*Math.cos(r(x.lat))*Math.sin(r(x.lon-P[1])/2)**2;return Math.round(2*R*Math.asin(Math.sqrt(a)))};
  body=[['pharmacy',['pharmacy'],'nbPh'],['atm',['atm'],'nbAtm'],['hosp',['hospital','clinic'],'nbHosp']].map(([_,types,k])=>{const L3=N.v.filter(x=>types.includes(x.a)).map(x=>({...x,m:dist(x)})).sort((a,b)=>a.m-b.m).slice(0,5);return `<div class="sec-title" style="margin:6px 0 0">${t(k)}</div>${L3.length?`<div class="stack">${L3.map(x=>`<a class="list-item" style="text-decoration:none;color:inherit" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&destination=${x.lat},${x.lon}&travelmode=walking"><div style="flex:1"><div class="b small">${esc(x.n||t(k))}</div></div><b class="small ltr">${x.m<1000?x.m+' m':(x.m/1000).toFixed(1)+' km'}</b></a>`).join('')}</div>`:`<div class="card empty small">${t('nbNone')}</div>`}`}).join('')}
 return topbar(t('nbT'))+`<main class="stack"><div class="small muted">${t('nbD')}</div>${body}<div class="xs muted">© OpenStreetMap contributors</div></main>`};
V.units=()=>topbar(t('unT'))+`<main class="stack">${[['unTemp','c','°C','f','°F',20],['unDist','km','km','mi','mi',10],['unWeight','kg','kg','lb','lb',20],['unHeight','m','m','ft','ft',100]].map(([k,a,al,b,bl,v])=>`<div class="card stack" style="gap:8px"><div class="b small">${t(k)}</div><div class="row" style="gap:8px;align-items:center"><input type="number" inputmode="decimal" dir="ltr" data-u="${a}" value="${v}"><span class="b small">${al}</span><span class="muted">⇄</span><input type="number" inputmode="decimal" dir="ltr" data-u="${b}" value="${UCONV[a](v)}"><span class="b small">${bl}</span></div></div>`).join('')}</main>`;
const r2=x=>Math.round(x*100)/100;const UCONV={c:v=>r2(v*9/5+32),f:v=>r2((v-32)*5/9),km:v=>r2(v*.621371),mi:v=>r2(v/.621371),kg:v=>r2(v*2.20462),lb:v=>r2(v/2.20462),m:v=>r2(v*3.28084),ft:v=>r2(v/3.28084)};const UPAIR={c:'f',f:'c',km:'mi',mi:'km',kg:'lb',lb:'kg',m:'ft',ft:'m'};

// language
const NUMS=[[0,'صفر'],[1,'واحد'],[2,'اتنين'],[3,'تلاتة'],[4,'أربعة'],[5,'خمسة'],[6,'ستة'],[7,'سبعة'],[8,'تمانية'],[9,'تسعة'],[10,'عشرة'],[20,'عشرين'],[50,'خمسين'],[100,'مية'],[200,'ميتين'],[500,'خمسمية'],[1000,'ألف']];
V.numbers=()=>topbar(t('numT'))+`<main class="stack"><div class="small muted">${t('numD')}</div><div class="card row" style="gap:10px;align-items:center"><input id="num-in" type="number" inputmode="numeric" dir="ltr" placeholder="${t('numConv')}" style="flex:1"><b id="num-out" class="ltr" style="font-size:26px;min-width:90px;text-align:center">—</b><button class="iconbtn" data-act="xNumSay" aria-label="🔊">${ic('sound')}</button></div><div class="card"><table class="ntable">${NUMS.map(([n,w])=>`<tr><td class="ltr">${n}</td><td class="ea">${eaDigits(n)}</td><td lang="ar" dir="rtl">${w}</td><td style="width:44px"><button class="iconbtn" data-act="say" data-txt="${w}" aria-label="🔊">${ic('sound','currentColor',16)}</button></td></tr>`).join('')}</table></div></main>`;
V.bigtext=()=>topbar(t('bigT'))+`<main class="stack"><textarea id="big-in" rows="3" maxlength="200" dir="auto" placeholder="${t('bigPh')}">${esc(S.bigLast||'')}</textarea><button class="btn" data-act="xBigShow">${t('bigShow')}</button></main>`;

// health / comfort
V.water=()=>topbar(t('waT'))+`<main class="stack"><div class="small muted">${t('waD')}</div><div class="row wrap" style="gap:8px">${[0,45,60,90,120].map(m=>`<button class="pill ${(S.water||0)===m?'on':''}" data-act="xWater" data-m="${m}">${m?t('waEvery',{m}):t('waOff')}</button>`).join('')}</div></main>`;
LIVE.lastWater=Date.now();setInterval(()=>{if(S.water&&Date.now()-LIVE.lastWater>S.water*60000){LIVE.lastWater=Date.now();toast(t('waMsg'));try{navigator.vibrate&&navigator.vibrate(300)}catch(_){}}},30000);

// me & data
V.stats=()=>{const planned=new Set(S.itin.flat().map(a=>a.id)).size,words=Object.values(S.journal||{}).join(' ').split(/\s+/).filter(Boolean).length,spent=(S.spend||[]).reduce((a,x)=>a+x.a,0);return topbar(t('stT'))+`<main class="stack"><div class="stat">${[[t('stDays'),S.itin.length],[t('stPlanned'),planned],[t('stVisited'),S.visited.length],[t('stBookings'),S.bookings.length],[t('stSpent'),egp(spent)],[t('stWords'),words]].map(([a,b])=>`<div class="card"><div class="n ltr">${b}</div><div class="xs muted">${a}</div></div>`).join('')}</div><button class="btn sec" data-act="xCard">${ic('share','currentColor',16)} ${t('shareCard')}</button></main>`};
V.data=()=>topbar(t('dataT'))+`<main class="stack"><div class="small muted" style="line-height:1.5">${t('dataD')}</div><button class="btn" data-act="xExport">${t('dataExport')}</button><div class="card stack" style="gap:8px"><div class="b small">${t('dataImport')}</div><div class="xs muted">${t('dataWarn')}</div><input id="data-file" type="file" accept="application/json,.json"></div><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button></main>`;
function applyDisp(){const h=document.documentElement;h.classList.toggle('y-hc',!!S.hc);h.classList.toggle('y-rm',!!S.rm);h.classList.toggle('y-er',!!S.er)}applyDisp();
V.display=()=>topbar(t('dispT'))+`<main class="stack">${[['hc','dispHC'],['rm','dispRM'],['er','dispER']].map(([k,l])=>`<label class="check"><input type="checkbox" data-xdisp="${k}" ${S[k]?'checked':''}> <span>${t(l)}</span></label>`).join('')}<button class="btn sec" data-act="go" data-v="settings">${t('settings')}</button></main>`;
V.keys=()=>topbar(t('kbT'))+`<main class="stack"><div class="card">${bullets(tl('kbL'))}</div></main>`;
const SEARCH_TOOLS=[['saferide','srT'],['fakecall','fcT'],['embassy','ebT'],['plans','plT'],['before','bgT'],['packing','pkT'],['ramadan','rmT'],['metro','mtT'],['transit','gaT'],['shopping','shT'],['passport','ppT'],['journal','jnT'],['meds','mdT'],['excards','ecT'],['alarm','alT'],['ecard','ecardT'],['split','splitT'],['budget','bdT'],['bargain','bgnT'],['nearby','nbT'],['distance','dsT'],['hotelloc','hlocT'],['favs','favT'],['units','unT'],['numbers','numT'],['bigtext','bigT'],['water','waT'],['stats','stT'],['data','dataT'],['display','dispT'],['keys','kbT'],['guides','guidesT'],['visa','qa_visa'],['price','qa_price'],['care','qa_care'],['bookings','bookingsT'],['settings','settings']];
function searchResults(q){q=(q||'').toLowerCase().trim();if(!q)return '';const hit=s=>String(s).toLowerCase().includes(q);
 const pl=Object.keys(PLACES).filter(k=>hit(PLACES[k].en+' '+PLACES[k].ar+' '+L(PLACES[k])+' '+L(PLACES[k].area))).map(plRow);
 const tlz=SEARCH_TOOLS.filter(([v,k])=>hit(t(k))).map(([v,k])=>`<button class="list-item" data-act="go" data-v="${v}"><div style="flex:1" class="b">${t(k)}</div></button>`);
 const gd=Object.keys({sc:1,lp:1,hl:1,mn:1,cs:1,fd:1,wm:1,ag:1}).filter(id=>hit(t(gGuide(id))+' '+t(id+'L'))).map(id=>`<button class="list-item" data-act="go" data-v="g" data-id="${id}"><div style="flex:1" class="b">${t(gGuide(id))}</div></button>`);
 const all=[...pl,...tlz,...gd];return all.length?`<div class="stack">${all.join('')}</div>`:`<div class="card empty">${t('srchNone')}</div>`}
V.search=()=>topbar(t('srchT'))+`<main class="stack"><input id="srch-q" type="search" placeholder="${t('srchPh')}" value="${esc(view.p.q||'')}" autocomplete="off"><div id="srch-res">${searchResults(view.p.q)}</div></main>`;

// actions
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;if(a[0]!=='x')return;
 switch(a){
 case 'xBig':bigShow(ECAR[+d.i],tl('ecL')[+d.i]);break;
 case 'xBigShow':{const v=((document.getElementById('big-in')||{}).value||'').trim();if(!v)break;S.bigLast=v.slice(0,200);save();bigShow(v);break}
 case 'xStrobe':strobe();break;
 case 'xSiren':siren();break;
 case 'xSendPlan':{const txt=t('shareHead')+'\n'+S.itin.map((day,i)=>t('day',{n:i+1})+': '+day.map(x=>x.time+' '+L(PLACES[x.id])).join(' → ')).join('\n')+(S.profile.hotel?'\n'+t('ecHotel')+': '+S.profile.hotel:'');const p=emc();if(p)openOut('https://wa.me/'+p+'?text='+encodeURIComponent(txt));else if(navigator.share)navigator.share({title:'Yalla',text:txt}).catch(()=>{});else{toast(t('srNeedContact'));go('settings')}break}
 case 'xCsv':{const rows=[['day','amount_egp','note','time']].concat((S.spend||[]).map(x=>[x.d+1,x.a,'"'+String(x.n||'').replace(/"/g,'""')+'"',new Date(x.at||0).toISOString()]));dlFile('yalla-spending.csv','text/csv','\ufeff'+rows.map(r=>r.join(',')).join('\n'));break}
 case 'xTripIcs':tripIcs();break;
 case 'xDup':{const i=+d.d;if(S.itin.length>=30)break;S.itin.splice(i+1,0,JSON.parse(JSON.stringify(S.itin[i]||[])));save();view.p.day=i+1;render();break}
 case 'xClear':{const i=+d.d;if(view.p.clr!==i){view.p.clr=i;render();break}S.itin[i]=[];view.p.clr=null;save();render();break}
 case 'xFav':{const k=d.id,i=S.favs.indexOf(k);i<0?S.favs.push(k):S.favs.splice(i,1);save();render();break}
 case 'xSharePlace':{const p=PLACES[d.id];if(!p)break;const txt=L(p)+' – '+L(p.desc)+(COORDS[d.id]?'\nhttps://maps.google.com/?q='+COORDS[d.id].join(','):'');if(navigator.share)navigator.share({title:L(p),text:txt,url:location.href.split('?')[0]}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>toast(t('copied')));break}
 case 'xDriver':{const p=PLACES[d.id];if(p)bigShow(p.ar+(p.area&&p.area.ar?'، '+p.area.ar:''),'من فضلك وصّلني هنا');break}
 case 'xHotelSave':withPos(pos=>{if(!pos){toast(t('nbNeedLoc'));return}S.hotelPos=[+pos[0].toFixed(5),+pos[1].toFixed(5)];save();toast(t('hlocSaved'));render()});break;
 case 'xNbRetry':LIVE.nb=null;render();break;
 case 'xNumSay':{const v=(document.getElementById('num-in')||{}).value;if(!v)break;const b=document.createElement('button');b.dataset.act='say';b.dataset.txt=eaDigits(v);b.style.display='none';document.body.appendChild(b);b.click();b.remove();break}
 case 'xWater':S.water=+d.m;LIVE.lastWater=Date.now();save();render();break;
 case 'xSurprise':{const L4=SIGHTS();go('place',{id:L4[Math.floor(Math.random()*L4.length)]});break}
 case 'xExport':dlFile('yalla-backup-'+new Date().toISOString().slice(0,10)+'.json','application/json',JSON.stringify({yalla:1,at:new Date().toISOString(),S},null,1));break;
 }});
document.addEventListener('input',e=>{const el=e.target;if(!el)return;
 if(el.id&&el.id.startsWith('sp-'))splitCalc();
 if(el.id==='bg-ask')bargainCalc();
 if(el.id==='num-in'){const o=document.getElementById('num-out');if(o)o.textContent=el.value?eaDigits(el.value):'—'}
 if(el.id==='srch-q'){view.p.q=el.value;const r=document.getElementById('srch-res');if(r)r.innerHTML=searchResults(el.value)}
 if(el.dataset&&el.dataset.u){const v=parseFloat(el.value),o=document.querySelector(`[data-u="${UPAIR[el.dataset.u]}"]`);if(o)o.value=isNaN(v)?'':UCONV[el.dataset.u](v)}
 if(el.dataset&&el.dataset.xnote!==undefined){S.pnotes[el.dataset.xnote]=el.value.slice(0,500);clearTimeout(AL.nt);AL.nt=setTimeout(save,500)}});
document.addEventListener('change',e=>{const el=e.target;if(!el)return;
 if(el.id==='sp-tip')splitCalc();
 if(el.id==='bd-in'){S.budget=Math.max(0,Math.round(+el.value||0));save();render()}
 if(el.id==='ds-a'||el.id==='ds-b'){view.p[el.id==='ds-a'?'a':'b']=el.value;render()}
 if(el.dataset&&el.dataset.xdisp){S[el.dataset.xdisp]=el.checked;save();applyDisp()}
 if(el.id==='data-file'&&el.files&&el.files[0]){const fr=new FileReader();fr.onload=()=>{try{const o=JSON.parse(fr.result);if(!o||o.yalla!==1||!o.S||!o.S.profile||!Array.isArray(o.S.itin))throw 0;Object.keys(S).forEach(k=>delete S[k]);Object.assign(S,o.S);save();applyDisp();toast(t('dataDone'));stack=[];view={name:'home',p:{}};render()}catch(_){toast(t('dataBad'))}};fr.readAsText(el.files[0])}});
// keyboard shortcuts (computers)
document.addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const tg=e.target;if(tg&&/^(INPUT|TEXTAREA|SELECT)$/.test(tg.tagName)){if(e.key==='Escape')tg.blur();return}
 if(e.key==='Escape'){const o=document.querySelector('.bigov,.strobe,#fcall,.overlay');if(o){if(o.classList.contains('strobe'))alarmStop();else if(o.id==='fcall'){ringStop();o.remove()}else o.remove();return}if(stack.length)back();return}
 const nav={'1':'home','2':'explore','3':'trip','4':'help'}[e.key];if(nav){stack=[];view={name:nav,p:{}};render();window.scrollTo(0,0);return}
 if(e.key==='t'||e.key==='T')go('tools');else if(e.key==='s'||e.key==='S')go('settings');else if(e.key==='/'){e.preventDefault();go('search');setTimeout(()=>{const i=document.getElementById('srch-q');if(i)i.focus()},50)}});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD5 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

# hooks into screens
rep("${homeExtras()}", "${homeExtras2()}${homeExtras()}")
rep("""<main class="stack">${sunCard()}""", """<main class="stack"><button class="list-item" data-act="go" data-v="search"><div class="thumb" style="background:var(--teal)">${ic('explore','#fff')}</div><div style="flex:1" class="muted">${t('srchPh')}</div></button>${todayCard2()}${sunCard()}""")
rep("""['meds','heart','mdT']])}</main>`};""", """['meds','heart','mdT']])}${toolsMore()}</main>`};""")
# My Trip: copy day, clear day, calendar, print
rep("""<button class="pill" data-act="xSort" data-d="${d}">""",
    """<button class="pill" data-act="xDup" data-d="${d}">${t('dupDay')}</button><button class="pill" data-act="xClear" data-d="${d}" style="${view.p.clr===d?'background:#B91C1C;color:#fff;border-color:#B91C1C':''}">${view.p.clr===d?t('clearSure'):t('clearDay')}</button><button class="pill" data-act="xTripIcs">${ic('cal','currentColor',14)} ${t('calTrip')}</button><button class="pill" data-act="go" data-v="tripprint">${t('printTrip')}</button><button class="pill" data-act="xSort" data-d="${d}">""")
# place: open now, save, share, show to driver, personal note
rep("""<b class="ltr">${p.hours}</b>""", """<b><span class="ltr">${p.hours}</span>${openBadge(k)}</b>""")
rep("""${p.cat==='sight'?`<button class="pill ${S.visited.includes(k)?'on':''}" style="align-self:flex-start" data-act="xVisit\"""",
    """<div class="row wrap" style="gap:8px"><button class="pill ${S.favs.includes(k)?'on':''}" data-act="xFav" data-id="${k}">${ic('heart','currentColor',14)} ${S.favs.includes(k)?t('faved'):t('fav')}</button><button class="pill" data-act="xSharePlace" data-id="${k}">${ic('share','currentColor',14)} ${t('sharePlace')}</button><button class="pill" data-act="xDriver" data-id="${k}">${ic('car','currentColor',14)} ${t('drvShow')}</button></div><label class="f">${t('myNote')}<textarea rows="2" maxlength="500" data-xnote="${k}" placeholder="${t('myNotePh')}">${esc(S.pnotes[k]||'')}</textarea></label>${p.cat==='sight'?`<button class="pill ${S.visited.includes(k)?'on':''}" style="align-self:flex-start" data-act="xVisit\"""")
# explore list: open now
rep("""${L(p.area)} · <span class="ltr">${p.hours}</span>""", """${L(p.area)} · <span class="ltr">${p.hours}</span>${openBadge(k)}""")
