# FROZEN (D-015, Phase 4): web/ is the source of the app now. Do not add patches here; edit web/src instead.
"""Builds index.html from the clickable prototype (prototype/src.html) and turns it into the real app:
installable PWA, Supabase cloud sync, live exchange rates and Giza temperature, OpenStreetMap map,
install prompts, and real (not demo) wording. Run: python3 tools/build_index.py"""
import re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
s = (ROOT / 'prototype' / 'src.html').read_text(encoding='utf-8')

def rep(old, new, count=1):
    global s
    assert s.count(old) >= 1, 'not found: ' + old[:80]
    s = s.replace(old, new, count)

# ---- head: PWA + iOS + Leaflet ----
rep('<meta name="viewport" content="width=device-width, initial-scale=1">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="theme-color" content="#0E6E6B">\n'
    '<meta name="description" content="Yalla: one trusted app for every visitor to Egypt. Verified guides and drivers, fixed prices, SOS and help in your language.">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="icons/icon-32.png">\n'
    '<link rel="apple-touch-icon" href="icons/icon-180.png">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="default">\n'
    '<meta name="apple-mobile-web-app-title" content="Yalla">\n'
    '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">\n'
    '<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin="" defer></script>\n'
    '<script src="config.js"></script>\n'
    '<script type="module" src="js/cloud.js"></script>')
rep('<title>', '<title>')  # sanity: title exists

# ---- images as files (cached by the service worker) ----
s = re.sub(r'const ICON = "data:image/png;base64,__MARK__";', 'const ICON = "icons/mark.png";', s)
s = re.sub(r'const LOGO = "data:image/png;base64,__LOGO__";', 'const LOGO = "icons/logo.png";', s)

# ---- wording: real app, not a demo ----
rep("p2d:'See the full price first and pay in the app. No haggling.'","p2d:'See the full, fixed price before you book. No haggling.'")
rep("p2d:'اعرف السعر كاملًا وادفع في التطبيق. بدون فصال.'","p2d:'اعرف السعر كامل وثابت قبل ما تحجز. بدون فصال.'")
rep("You pay in the app, so there is nothing to negotiate on the spot.","The price is fixed in the app, so there is nothing to negotiate on the spot.")
rep("تدفع في التطبيق فلا داعي للتفاوض.","السعر ثابت في التطبيق فلا داعي للتفاوض.")
rep("resetDemo:'Reset demo data'","resetDemo:'Clear data on this phone'")
rep("resetDemo:'إعادة ضبط البيانات التجريبية'","resetDemo:'مسح البيانات من التليفون'")
rep("demo:'Demo',demoNote:'Demo prototype · sample data · no real bookings or payments'",
    "demo:'Sample',demoNote:'Early version · sample providers and prices'")
rep("demo:'تجريبي',demoNote:'نموذج تجريبي · بيانات تجريبية · لا حجوزات أو مدفوعات حقيقية'",
    "demo:'مثال',demoNote:'نسخة أولى · مقدّمو خدمة وأسعار للتجربة'")
rep("pay:'Pay now'", "pay:'Confirm booking'")
rep("pay:'ادفع الآن'", "pay:'تأكيد الحجز'")
rep("payNote:'Demo only — no payment is taken.'", "payNote:'You pay the provider this fixed price when you meet. Online payment is coming soon.'")
rep("payNote:'تجريبي فقط — لن يتم خصم أي مبلغ.'", "payNote:'تدفع لمقدّم الخدمة هذا السعر الثابت عند اللقاء. الدفع أونلاين قريبًا.'")
rep("sosSentD:'In the real app, your location and booking would now be shared with the Yalla team and your emergency contacts.'",
    "sosSentD:'Your SOS and location have been sent to the Yalla team. If you are in danger, call the numbers below now.'")
rep("sosSentD:'في التطبيق الحقيقي سيتم مشاركة موقعك وحجزك مع فريق يلا وجهات الاتصال للطوارئ.'",
    "sosSentD:'تم إرسال الاستغاثة وموقعك لفريق يلا. لو أنت في خطر اتصل بالأرقام دي فورًا.'")
rep("heatT:'Heat alert (sample)'", "heatT:'Heat alert'")
rep("heatT:'تنبيه حرارة (مثال)'", "heatT:'تنبيه حرارة'")
s = s.replace('(demo rate)', '(live rate)')
for a, b in (('[122]', '122'), ('[123]', '123'), ('[126]', '126')):
    s = s.replace(a, b)

# ---- extra strings ----
EXTRA = """Object.assign(T.en,{acct:'Your account',acctOff:'Cloud sync is not set up yet. Everything is saved on this phone.',acctWhy:'Create a free account to keep your bookings and reports safe and use them on any phone.',password:'Password (6+ characters)',signIn:'Sign in',signUp:'Create account',signOut:'Sign out',signedAs:'Signed in as',synced:'Synced',offlineSync:'Saved on phone',guestSync:'Guest · synced',install:'Install Yalla',installD:'Add Yalla to your home screen. It opens full-screen and works offline.',installIos:'On iPhone: tap the Share button, then “Add to Home Screen”.',installBtn:'Install',liveTemp:'Giza now',complaints:'Tourist complaints (24/7)'});
Object.assign(T.ar,{acct:'حسابك',acctOff:'المزامنة السحابية غير مفعّلة بعد. كل حاجة محفوظة على تليفونك.',acctWhy:'اعمل حساب مجاني عشان حجوزاتك وبلاغاتك تفضل محفوظة وتستخدمها من أي تليفون.',password:'كلمة السر (٦ حروف أو أكثر)',signIn:'تسجيل الدخول',signUp:'إنشاء حساب',signOut:'تسجيل الخروج',signedAs:'مسجّل باسم',synced:'متزامن',offlineSync:'محفوظ على التليفون',guestSync:'زائر · متزامن',install:'ثبّت يلا',installD:'ضيف يلا للشاشة الرئيسية. بيفتح بملء الشاشة وبيشتغل من غير إنترنت.',installIos:'على الآيفون: اضغط زر المشاركة، وبعدين «إضافة إلى الشاشة الرئيسية».',installBtn:'تثبيت',liveTemp:'الجيزة الآن',complaints:'شكاوى السياح (٢٤ ساعة)'});
const LIVE={temp:null};
const COORDS={pyramids:[29.9792,31.1342],gem:[29.9947,31.1196],khan:[30.0477,31.2623],azhar:[30.0406,31.2645],coptic:[30.0059,31.2302],tahrir:[30.0478,31.2336],felucca:[30.0367,31.2283],citadel:[30.0287,31.2599],koshary:[30.0503,31.2394],pharmacy:[30.0626,31.2197],hospital:[30.0384,31.2109],atm:[29.9870,31.2118]};
const isStandalone=()=>window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true||!!window.Capacitor;
const isIOS=()=>/iphone|ipad|ipod/i.test(navigator.userAgent);
const installCard=()=>{if(isStandalone())return '';if(window.__bip)return `<div class="card row between" style="margin-top:14px"><div><div class="b">${t('install')}</div><div class="xs muted" style="margin-top:2px">${t('installD')}</div></div><button class="btn sm" data-act="install">${t('installBtn')}</button></div>`;if(isIOS())return `<div class="card" style="margin-top:14px"><div class="b">${t('install')}</div><div class="xs muted" style="margin-top:4px;line-height:1.5">${t('installIos')}</div></div>`;return ''};
const acctCard=()=>{const C=window.YC;if(!C||!C.enabled)return `<div class="card"><div class="b">${t('acct')}</div><div class="xs muted" style="margin-top:4px">${t('acctOff')}</div></div>`;const u=C.user;const signed=u&&!u.is_anonymous;
 return `<div class="card stack" style="gap:10px"><div class="row between"><div class="b">${t('acct')}</div><span class="tag">${!navigator.onLine?t('offlineSync'):signed?t('synced'):u?t('guestSync'):t('offlineSync')}</span></div>${signed?`<div class="small">${t('signedAs')} <b>${esc(u.email||'')}</b></div><button class="btn sec" data-act="acctOut">${t('signOut')}</button>`:`<div class="xs muted" style="line-height:1.5">${t('acctWhy')}</div><label class="f">Email<input id="a-email" type="email" autocomplete="email" inputmode="email"></label><label class="f">${t('password')}<input id="a-pw" type="password" autocomplete="current-password" minlength="6"></label><div class="row"><button class="btn" style="flex:1" data-act="acctIn">${t('signIn')}</button><button class="btn sec" style="flex:1" data-act="acctUp">${t('signUp')}</button></div>`}</div>`};
"""
rep('function t(', EXTRA + 'function t(')

# ---- home: live temperature + install card ----
rep("<b>${t('heatT')}</b>", "<b>${t('heatT')}${LIVE.temp!=null?' · '+t('liveTemp')+' '+LIVE.temp+'°C':''}</b>")
rep("<div class=\"xs muted\" style=\"text-align:center;margin-top:18px\">${t('demoNote')}</div></main>`};\nV.visa",
    "${installCard()}<div class=\"xs muted\" style=\"text-align:center;margin-top:18px\">${t('demoNote')}</div></main>`};\nV.visa")

# ---- help: tourist complaints hotline ----
rep("<div class=\"row between\"><span>${t('touristPolice')}</span><b>126</b></div></div>",
    "<div class=\"row between\"><span>${t('touristPolice')}</span><b>126</b></div><div class=\"row between\"><span>${t('complaints')}</span><b>19654</b></div></div>")

# ---- settings: account card first ----
rep("V.settings=()=>topbar(t('settings'))+`<main class=\"stack\">", "V.settings=()=>topbar(t('settings'))+`<main class=\"stack\">${acctCard()}")

# ---- explore: real map (OpenStreetMap via Leaflet) ----
rep("mode==='map'?`<div class=\"map\" style=\"margin-top:12px\"", "mode==='map'?`<div class=\"map\" id=\"lmap\" style=\"margin-top:12px\"")
rep(" app.innerHTML=html;bindInputs();",
    " app.innerHTML=html;bindInputs();initMap();")
MAP = """function initMap(){const el=document.getElementById('lmap');if(!el||!window.L)return;const cat=view.p.cat||'all',acc=!!view.p.acc;const keys=Object.keys(PLACES).filter(k=>COORDS[k]&&(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access));
 const LF=window.L;el.innerHTML='';el.removeAttribute('role');el.style.height='420px';const m=LF.map(el,{zoomControl:true}).setView([30.02,31.2],11);
 LF.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(m);
 const pts=[];keys.forEach(k=>{const p=PLACES[k];const mk=LF.circleMarker(COORDS[k],{radius:9,color:'#fff',weight:2,fillColor:p.color,fillOpacity:1}).addTo(m);mk.bindTooltip(L(p));mk.on('click',()=>go('place',{id:k}));pts.push(COORDS[k])});
 if(pts.length>1)m.fitBounds(pts,{padding:[30,30]});setTimeout(()=>m.invalidateSize(),50)}
"""
rep('function scheduleRide(', MAP + 'function scheduleRide(')

# ---- cloud hooks ----
rep("function addBooking(b){b.id='b'+Date.now();b.code=newCode();b.status='confirmed';S.bookings.push(b);save();return b}",
    "function addBooking(b){b.id='b'+Date.now();b.code=newCode();b.status='confirmed';S.bookings.push(b);save();if(window.YC)YC.saveBooking(b);return b}")
rep("S.reports.push({id:cn,type:view.p.sel||'r_over',text:(document.getElementById('r-txt')||{}).value||'',booking:view.p.id||null,at:Date.now()});save();",
    "S.reports.push({id:cn,type:view.p.sel||'r_over',text:(document.getElementById('r-txt')||{}).value||'',booking:view.p.id||null,at:Date.now()});save();if(window.YC)YC.saveReport(S.reports[S.reports.length-1],b);")
rep("function openSOS(){", "function openSOS(){if(window.YC)YC.sendSOS(S.bookings.length?S.bookings[S.bookings.length-1]:null);")
rep("case 'obDone':S.profile.access=document.getElementById('f-acc').checked;S.onboarded=true;save();",
    "case 'obDone':S.profile.access=document.getElementById('f-acc').checked;S.onboarded=true;save();if(window.YC)YC.saveProfile(S.profile,S.lang);")
ACTS = """ case 'install':if(window.__bip){window.__bip.prompt();window.__bip.userChoice.finally(()=>{window.__bip=null;render()})}break;
 case 'acctIn':case 'acctUp':{const em=(document.getElementById('a-email')||{}).value||'',pw=(document.getElementById('a-pw')||{}).value||'';if(!window.YC)break;el.disabled=true;(a==='acctIn'?YC.signIn(em,pw):YC.signUp(em,pw)).then(r=>{toast(r.msg);render()});break}
 case 'acctOut':if(window.YC)YC.signOut().then(()=>render());break;
"""
rep(" case 'resetAll':", ACTS + " case 'resetAll':")

# ---- app API for the cloud module + live data ----
API = """window.YallaApp={render:()=>render(),save:()=>save(),state:()=>S,toast,go:(n,p)=>go(n,p||{}),
 setGuides(list){if(Array.isArray(list)&&list.length){GUIDES.splice(0,GUIDES.length,...list);if(['guides','home'].includes(view.name))render()}},
 setTemp(c){LIVE.temp=c;if(view.name==='home')render()},
 setRates(r){Object.keys(RATES).forEach(k=>{if(k!=='EGP'&&r[k])RATES[k]=r[k]})}};
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();window.__bip=e;if(view.name==='home')render()});
window.addEventListener('yalla-cloud',()=>{if(['settings','guides','home','bookings'].includes(view.name))render()});
(function live(){const ck='yalla-rates';try{const c=JSON.parse(localStorage.getItem(ck)||'null');if(c&&c.r)YallaApp.setRates(c.r)}catch(_){}
 fetch('https://open.er-api.com/v6/latest/EGP').then(r=>r.json()).then(j=>{if(j&&j.rates){YallaApp.setRates(j.rates);try{localStorage.setItem(ck,JSON.stringify({r:j.rates,at:Date.now()}))}catch(_){}}}).catch(()=>{});
 fetch('https://api.open-meteo.com/v1/forecast?latitude=29.98&longitude=31.13&current=temperature_2m&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{const v=j&&j.current&&j.current.temperature_2m;if(typeof v==='number')YallaApp.setTemp(Math.round(v))}).catch(()=>{})})();
if('serviceWorker' in navigator&&location.protocol==='https:'&&!window.Capacitor)navigator.serviceWorker.register('sw.js').catch(()=>{});
window.dispatchEvent(new Event('yalla-app-ready'));
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    "window.addEventListener('offline',()=>toast(t('offline')));\nrender();\n" + API)

exec((ROOT / 'tools' / 'enhance_v2.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v3.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v4.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v5.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v6.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v7.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v8.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v9.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v10.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v11.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v12.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v13.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v14.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v15.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v16.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v17.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v18.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v20.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v21.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v22.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v23.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v24.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v25.py').read_text(encoding='utf-8'))
exec((ROOT / 'tools' / 'enhance_v19.py').read_text(encoding='utf-8'))

assert '__MARK__' not in s and '__LOGO__' not in s
(ROOT / 'index.html').write_text(s, encoding='utf-8')
print('index.html written', len(s))
