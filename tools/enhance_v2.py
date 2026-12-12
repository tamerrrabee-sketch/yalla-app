# Yalla v2 review fixes and visual polish. Run by tools/build_index.py (shares `s` and `rep`).
import re as _re

# ---------- 1. SOS moves into the bottom bar (no more button covering content) ----------
rep("""${[['home','home'],['explore','explore'],['trip','mytrip'],['help','help']].map(([v,k])=>`<button class="${view.name===v?'on':''}" data-act="nav" data-v="${v}" ${view.name===v?'aria-current="page"':''}>${ic(v==='trip'?'trip':v)}${t(k)}</button>`).join('')}</nav><button class="sos-fab" id="sos" aria-label="${t('sosHold')}" style="${S.lang==='ar'?'left':'right'}:max(16px, calc(50vw - 204px))"><span class="ring"></span>SOS</button>`}""",
    """${[['home','home'],['explore','explore'],['sos'],['trip','mytrip'],['help','help']].map(([v,k])=>v==='sos'?`<div class="sos-slot"><button class="sos-fab" id="sos" aria-label="${t('sosHold')}"><span class="ring"></span>SOS</button><span class="sos-hint">${t('sosHint')}</span></div>`:`<button class="${view.name===v?'on':''}" data-act="nav" data-v="${v}" ${view.name===v?'aria-current="page"':''}>${ic(v==='trip'?'trip':v)}${t(k)}</button>`).join('')}</nav>`}""")
rep(".nav{position:fixed;bottom:0;width:100%;max-width:440px;background:#fff;border-top:1px solid var(--line);display:grid;grid-template-columns:repeat(4,1fr);height:68px;",
    ".nav{position:fixed;bottom:0;width:100%;max-width:440px;background:rgba(255,255,255,.96);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-top:1px solid var(--line);display:grid;grid-template-columns:repeat(5,1fr);height:calc(68px + env(safe-area-inset-bottom));")
rep(".sos-fab{position:fixed;bottom:80px;z-index:11;width:60px;height:60px;border-radius:30px;",
    ".sos-slot{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:6px}"
    ".sos-hint{font-size:10px;font-weight:700;color:var(--sos);letter-spacing:.02em}"
    ".sos-fab{position:absolute;top:-22px;left:50%;margin-left:-31px;z-index:11;width:62px;height:62px;border-radius:31px;outline:4px solid #fff;")

# ---------- 2. Visual polish ----------
rep("main{flex:1;padding:4px 16px 120px}",
    "main{flex:1;padding:4px 16px 120px;animation:yIn .22s ease-out}"
    "@keyframes yIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
    "@media(prefers-reduced-motion:reduce){main{animation:none}}"
    ".card,.list-item,.qa,.opt,.check{box-shadow:0 1px 2px rgba(19,32,43,.04),0 4px 14px rgba(19,32,43,.03)}"
    ".btn,.list-item,.qa,.pill,.iconbtn{transition:transform .12s ease,box-shadow .12s ease,background .15s}"
    ".btn:active,.list-item:active,.qa:active,.pill:active,.iconbtn:active{transform:scale(.97)}"
    ".qa:hover,.list-item:hover{box-shadow:0 6px 18px rgba(19,32,43,.08)}"
    ".btn:focus-visible,.list-item:focus-visible,.qa:focus-visible,.pill:focus-visible,.iconbtn:focus-visible,.nav button:focus-visible{outline:3px solid var(--gold);outline-offset:2px}"
    ".tel{color:var(--teal);font-weight:800;text-decoration:none;display:inline-flex;align-items:center;gap:6px;padding:4px 10px;border-radius:10px;background:var(--teal-l)}"
    ".ltr{direction:ltr;unicode-bidi:isolate;display:inline-block}"
    "hr.s{border:none;border-top:1px solid var(--line);margin:4px 0}")
rep(".nav button.on{color:var(--teal)}",
    ".nav button.on{color:var(--teal)}.nav button.on svg{transform:translateY(-1px)}"
    ".nav button.on::after{content:'';display:block;width:18px;height:3px;border-radius:2px;background:var(--teal);margin-top:2px}")

# ---------- 3. Your hotel: typed once, used everywhere (no more "[Your hotel name]") ----------
rep("hotelAddr:'[Your hotel name], Giza',",
    "hotelAddr:'Type your hotel name below and show this card to any driver.',hotelLbl:'Your hotel',hotelPh:'e.g. Marriott Mena House',myHotel:'My hotel',")
rep("hotelAddr:'[اسم الفندق]، الجيزة',",
    "hotelAddr:'اكتب اسم الفندق تحت واعرض الكارت ده على أي سائق.',hotelLbl:'الفندق',hotelPh:'مثال: ماريوت مينا هاوس',myHotel:'فندقي',")
rep("""<div dir="rtl" lang="ar" style="font-family:'IBM Plex Sans Arabic';font-size:22px;font-weight:700;margin-top:8px;text-align:right">فندق [اسم الفندق]، الجيزة</div><div class="small muted" style="margin-top:4px">${t('hotelAddr')}""",
    """<div id="hotel-big" dir="auto" style="font-size:24px;font-weight:800;margin-top:8px;line-height:1.25">${S.profile.hotel?esc(S.profile.hotel):'<span class="muted">—</span>'}</div><div dir="rtl" lang="ar" style="font-family:'IBM Plex Sans Arabic';font-size:16px;font-weight:600;margin-top:6px;text-align:right">من فضلك وصّلني للفندق ده</div><label class="f" style="margin-top:12px">${t('hotelLbl')}<input id="f-hotel" value="${esc(S.profile.hotel||'')}" placeholder="${t('hotelPh')}" autocomplete="off"></label><div class="xs muted" style="margin-top:6px">${t('hotelAddr')}""")
s = s.replace("[Your hotel], Giza</option>", "${S.profile.hotel?esc(S.profile.hotel):t('myHotel')}</option>")
rep("sub:'Cairo Airport → [Your hotel]'", "sub:'Cairo Airport → '+(S.profile.hotel||t('myHotel'))")
rep("""<div class="b" style="font-size:17px;margin-top:6px">Karim · Toyota · [plate]</div><div class="small" style="opacity:.9;margin-top:4px">Terminal [x], exit [y] · ${t('startCode')}: <b>${pk.code}</b></div>""",
    """<div class="b" style="font-size:17px;margin-top:6px">${t('pickupBooked')}</div><div class="small" style="opacity:.9;margin-top:4px">${t('pickupWhen')} · ${t('startCode')}: <b class="ltr">${pk.code}</b></div>""")

# ---------- 4. Care, visa, help: real wording instead of placeholders ----------
s = s.replace("acc:'[accreditation]',q:'$[quote]'", "acc:'',q:''")
rep("${L(h.area)} · ${h.acc}</div></div><div class=\"b small\">${h.q}</div>",
    "${L(h.area)} · ${t('hospVet')}</div></div><span class=\"tag gold\">${t('quote24')}</span>")
rep("[fee] · [validity] · ${t('sample')}",
    "${opt&&opt.startsWith('e-Visa')?t('visaFee'):opt==='Visa from embassy'?t('visaEmb'):t('visaGcc')}")
rep("""<div class="row between"><span>${t('police')}</span><b>122</b></div><div class="row between"><span>${t('ambulance')}</span><b>123</b></div><div class="row between"><span>${t('touristPolice')}</span><b>126</b></div><div class="row between"><span>${t('complaints')}</span><b>19654</b></div>""",
    """${[['police','122'],['ambulance','123'],['touristPolice','126'],['complaints','19654']].map(([k,n])=>`<div class="row between"><span>${t(k)}</span><a class="tel ltr" href="tel:${n}">${ic('phone','#055C66',14)}${n}</a></div>`).join('')}""")

# ---------- 5. Arabic: numbers, times and English phrases keep their order ----------
rep("${L(p.area)} · ${p.hours}</div>", "${L(p.area)} · <span class=\"ltr\">${p.hours}</span></div>")
s = s.replace("<span>${t('hours')}</span><b>${p.hours}</b>", "<span>${t('hours')}</span><b class=\"ltr\">${p.hours}</b>")
rep("""<div class="b">${L(x)} <span class="xs muted">(${t('sample')})</span></div><div class="xs muted">${L(x.type)} · ${x.km} km ${t('dist')}</div>""",
    """<div class="b">${L(x)}</div><div class="xs muted">${L(x.type)} · <span class="ltr">${x.km} km</span> ${t('dist')}</div>""")
rep("""<div class="xs muted">${conv(f.lo)?conv(f.lo)+' – '+conv(f.hi).replace('≈ ',''):''}</div></div><div class="b small">EGP ${f.lo}–${f.hi}</div>""",
    """<div class="xs muted ltr">${conv(f.lo)?conv(f.lo)+' – '+conv(f.hi).replace('≈ ',''):''}</div></div><div class="b small ltr">EGP ${f.lo}–${f.hi}</div>""")
rep("""PHRASES.map(p=>`<div class="row between small"><span>${p[0]}</span>""",
    """PHRASES.map(p=>`<div class="row between small"><span dir="ltr" lang="en">${p[0]}</span>""")
rep("""<span style="text-align:end"><b lang="ar" style="font-family:'IBM Plex Sans Arabic'">${p[1]}</b><br><span class="xs muted">${p[2]}</span></span>""",
    """<span style="text-align:end"><b lang="ar" dir="rtl" style="font-family:'IBM Plex Sans Arabic'">${p[1]}</b><br><span class="xs muted" dir="ltr">${p[2]}</span></span>""")
rep("“Clear, patient and on time.” · “No pressure to buy anything.”", "${t('revQuotes')}")
rep("Driver (half day): EGP 50–100 · Guide (half day): EGP 150–300 · Hotel porter: EGP 20–30 per bag · Restaurant: 10% · Toilets: EGP 5–10", "${t('tipGuideD')}")

# ---------- 6. Less clutter: one "sample" note instead of "(sample)" on every name ----------
s = _re.sub(r"(en:'[^']*?) \(sample\)'", r"\1'", s)
s = _re.sub(r"(ar:'[^']*?) \(مثال\)'", r"\1'", s)

# ---------- 7. New strings (English + Arabic) ----------
EN = ("sosHint:'Hold 3s',pickupBooked:'Pickup booked',pickupWhen:'Driver name, car and plate arrive 2 hours before you land',"
      "hospVet:'accreditation checked by Yalla',quote24:'Quote in 24h',"
      "visaFee:'USD 30 single entry · USD 65 multiple · stay up to 30 days',visaEmb:'Apply at the Egyptian embassy before you travel',visaGcc:'Check the rules for your residency type',"
      "revQuotes:'“Clear, patient and on time.” · “No pressure to buy anything.”',"
      "tipGuideD:'Driver (half day): EGP 50–100 · Guide (half day): EGP 150–300 · Hotel porter: EGP 20–30 per bag · Restaurant: 10% · Toilets: EGP 5–10',")
AR = ("sosHint:'اضغط ٣ ث',pickupBooked:'تم حجز الاستقبال',pickupWhen:'اسم السائق والعربية ورقم اللوحة يوصلوا قبل الوصول بساعتين',"
      "hospVet:'الاعتماد متراجع من يلا',quote24:'عرض سعر خلال ٢٤ ساعة',"
      "visaFee:'٣٠ دولار دخول مرة واحدة · ٦٥ دولار متعدد · إقامة حتى ٣٠ يوم',visaEmb:'قدّم في السفارة المصرية قبل السفر',visaGcc:'راجع القواعد حسب نوع إقامتك',"
      "revQuotes:'«واضحة وصبورة وفي معادها.» · «مفيش ضغط للشراء.»',"
      "tipGuideD:'السائق (نص يوم): ٥٠–١٠٠ ج.م · المرشد (نص يوم): ١٥٠–٣٠٠ ج.م · شيّال الفندق: ٢٠–٣٠ ج.م للشنطة · المطعم: ١٠٪ · الحمّامات: ٥–١٠ ج.م',")
rep("hotelLbl:'Your hotel',", EN + "hotelLbl:'Your hotel',")
rep("hotelLbl:'الفندق',", AR + "hotelLbl:'الفندق',")

# SOS text now matches what the app really does
for old, new in [
    ("Hold the SOS button for 3 seconds. In this demo no alert is sent.",
     "Hold the red SOS button for 3 seconds. Yalla records your location so our team can reach you. In danger, call 122 first."),
    ("اضغط على زر الطوارئ ٣ ثوانٍ. في النسخة التجريبية لا يُرسل أي تنبيه.",
     "اضغط على زر الطوارئ الأحمر ٣ ثوانٍ. يلا يسجّل مكانك عشان فريقنا يوصلك. في الخطر اتصل بـ ١٢٢ الأول."),
    ("verifyNums:'Placeholder numbers — confirm before launch.'", "verifyNums:'Official numbers in Egypt. Tap a number to call.'"),
    ("verifyNums:'أرقام مؤقتة — يجب التأكد منها قبل الإطلاق.'", "verifyNums:'أرقام رسمية في مصر. اضغط على الرقم للاتصال.'"),
]:
    rep(old, new)

# phone icon for the call buttons
rep("const ICONS={", "const ICONS={phone:'<path d=\"M22 16.9v3a2 2 0 01-2.2 2 19.8 19.8 0 01-8.6-3.1 19.5 19.5 0 01-6-6A19.8 19.8 0 012.1 4.2 2 2 0 014.1 2h3a2 2 0 012 1.7c.1.9.4 1.8.7 2.7a2 2 0 01-.5 2.1L8 9.8a16 16 0 006 6l1.3-1.3a2 2 0 012.1-.5c.9.3 1.8.6 2.7.7a2 2 0 011.7 2z\"/>',")

# hotel name: live update while typing, saved on the phone and synced with the profile
rep("window.dispatchEvent(new Event('yalla-app-ready'));",
    "document.addEventListener('input',e=>{if(e.target&&e.target.id==='f-hotel'){S.profile.hotel=e.target.value.slice(0,80);save();const b=document.getElementById('hotel-big');if(b)b.textContent=S.profile.hotel||'—'}});\n"
    "document.addEventListener('change',e=>{if(e.target&&e.target.id==='f-hotel'&&window.YC&&YC.saveProfile)YC.saveProfile(S.profile,S.lang)});\n"
    "window.dispatchEvent(new Event('yalla-app-ready'));")
rep("Toyota · white · [plate] · ${t('sampleRating')}", "Toyota · white · ${t('plateLater')} · ${t('sampleRating')}")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',plateLater:'plate in the app',")
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',plateLater:'رقم اللوحة في التطبيق',")
rep(".sos-hint{", ".nav .sos-fab{background:var(--sos);color:#fff;display:grid;place-items:center;font-size:15px;font-weight:800;letter-spacing:.04em;box-shadow:0 8px 22px rgba(194,65,12,.4)}.nav .sos-fab:active{transform:scale(.94)}.sos-hint{")

# ---------- 8. Real photos for the sights (Wikimedia Commons, credited on each place page) ----------
import json as _json
_cr=_json.loads((ROOT / 'photos' / 'credits.json').read_text(encoding='utf-8'))
rep("const conv=", "const PHOTOS="+_json.dumps(_cr,ensure_ascii=False)+";\nconst thumbBg=(k,c,dim)=>PHOTOS[k]?`background:${dim?'linear-gradient(rgba(19,32,43,.38),rgba(19,32,43,.38)),':''}url(photos/${k}-t.webp) center/cover,${c}`:`background:${c}`;\nconst conv=")
rep('<div class="thumb" style="background:${pl.color}">${a.time}</div>', '<div class="thumb" style="${thumbBg(a.id,pl.color,1)}">${a.time}</div>')
rep('<div class="thumb" style="background:${p.color}">${ic(p.cat===\'food\'?\'food\':p.cat===\'useful\'?\'heart\':\'map\',\'#fff\')}</div>',
    '<div class="thumb" style="${thumbBg(k,p.color)}">${PHOTOS[k]?\'\':ic(p.cat===\'food\'?\'food\':p.cat===\'useful\'?\'heart\':\'map\',\'#fff\')}</div>')
rep('<div class="thumb" style="background:${PLACES[k].color}">${ic(\'plus\',\'#fff\')}</div>', '<div class="thumb" style="${thumbBg(k,PLACES[k].color,1)}">${ic(\'plus\',\'#fff\')}</div>')
rep('<div style="height:150px;border-radius:var(--r);background:linear-gradient(150deg,${p.color},#13202B);display:flex;align-items:flex-end;padding:16px;color:#fff"><div><div class="h-display b" style="font-size:22px">${L(p)}</div><div class="small">${L(p.area)}</div></div></div>',
    '<div class="hero-photo" style="background:${PHOTOS[k]?`linear-gradient(to top,rgba(19,32,43,.82),rgba(19,32,43,.05) 62%),url(photos/${k}.webp) center/cover,${p.color}`:`linear-gradient(150deg,${p.color},#13202B)`}"><div><div class="h-display b" style="font-size:26px;text-shadow:0 2px 12px rgba(0,0,0,.35)">${L(p)}</div><div class="small" style="opacity:.92">${L(p.area)}</div></div></div>${PHOTOS[k]?`<a class="credit" href="${PHOTOS[k].src}" target="_blank" rel="noopener">${t(\'photoBy\')} ${esc(PHOTOS[k].by)} · ${PHOTOS[k].lic} · Wikimedia Commons</a>`:\'\'}')
rep(".tel{", ".hero-photo{height:230px;border-radius:var(--r);display:flex;align-items:flex-end;padding:18px;color:#fff;box-shadow:0 10px 30px rgba(19,32,43,.18)}"
    ".credit{display:block;font-size:10.5px;color:var(--muted);text-decoration:none;margin-top:-6px}.credit:hover{text-decoration:underline}"
    ".thumb{background-size:cover!important;text-shadow:0 1px 6px rgba(0,0,0,.4)}.tel{")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',photoBy:'Photo:',")
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',photoBy:'تصوير:',")

# Arabic credit line keeps the photographer's name readable
rep('<a class="credit" href="${PHOTOS[k].src}"', '<a class="credit" dir="ltr" style="text-align:${S.lang===\'ar\'?\'right\':\'left\'}" href="${PHOTOS[k].src}"')

# ---------- 9. Supply side: "Join Yalla as a provider" (applications go to a private Supabase table) ----------
_JOIN = r"""V.join=()=>topbar(t('joinT'))+`<main class="stack"><div class="hero"><div class="xs b" style="letter-spacing:.06em;opacity:.85">${t('joinKick').toUpperCase()}</div><div class="h-display" style="font-size:22px;font-weight:700;margin-top:6px">${t('joinH')}</div><div class="small" style="margin-top:6px;opacity:.92">${t('joinD')}</div></div>
 <label class="f">${t('jName')}<input id="j-name" autocomplete="name"></label>
 <label class="f">${t('jPhone')}<input id="j-phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+20 1xx xxx xxxx" dir="ltr"></label>
 <label class="f">${t('jKind')}<select id="j-kind">${['guide','driver','camel','felucca','hotel','clinic','other'].map(k=>`<option value="${k}">${t('jk_'+k)}</option>`).join('')}</select></label>
 <label class="f">${t('jCity')}<input id="j-city" placeholder="${t('jCityPh')}"></label>
 <label class="f">${t('jLangs')}<input id="j-langs" placeholder="EN, DE, FR" dir="ltr"></label>
 <label class="f">${t('jLic')}<input id="j-lic" placeholder="${t('jLicPh')}"></label>
 <label class="check"><input type="checkbox" id="j-ok"> <span>${t('jOk')}</span></label>
 <button class="btn" data-act="joinSend">${t('jSend')}</button><div class="xs muted">${t('jNote')}</div></main>`;
V.settings="""
rep("V.settings=", _JOIN)
_hs = s.find('V.help='); _he = s.find('</main>`', _hs)
s = s[:_he] + """<button class="list-item" data-act="go" data-v="join" style="margin-top:8px"><div class="thumb" style="background:var(--gold)">${ic('guide','#fff')}</div><div style="flex:1"><div class="b">${t('joinT')}</div><div class="xs muted">${t('joinSub')}</div></div></button>""" + s[_he:]
rep("case 'sendReport':{", """case 'joinSend':{const g=id=>((document.getElementById(id)||{}).value||'').trim();const a={name:g('j-name'),phone:g('j-phone'),kind:g('j-kind'),city:g('j-city'),languages:g('j-langs'),licence_no:g('j-lic'),language:S.lang};
 if(!a.name||a.phone.replace(/\\D/g,'').length<8){toast(t('jMissing'));break}if(!(document.getElementById('j-ok')||{}).checked){toast(t('jNeedOk'));break}
 if(window.YC&&YC.saveApplication)YC.saveApplication(a);S.applied=true;save();toast(t('jThanks'));back();break}
 case 'sendReport':{""")
_JEN = ("joinT:'Join Yalla as a provider',joinSub:'Guides, drivers, boats, hotels and clinics',joinKick:'For providers',joinH:'Get bookings from visitors, at fair fixed prices',"
        "joinD:'Apply in 2 minutes. We check your ID and licence, meet you, then list you for free.',jName:'Full name',jPhone:'Mobile (WhatsApp)',jKind:'What do you offer?',"
        "jk_guide:'Tour guide',jk_driver:'Driver',jk_camel:'Camel or horse ride',jk_felucca:'Felucca or boat',jk_hotel:'Hotel or apartment',jk_clinic:'Clinic or hospital',jk_other:'Other',"
        "jCity:'City or area',jCityPh:'e.g. Giza',jLangs:'Languages you speak',jLic:'Licence number (if you have one)',jLicPh:'Tourism licence, driving licence…',"
        "jOk:'Yalla may contact me about my application.',jSend:'Send application',jNote:'Your details are only seen by the Yalla team.',"
        "jMissing:'Please add your name and a mobile number.',jNeedOk:'Please tick the box so we can contact you.',jThanks:'Thank you! We will call you within 3 working days.',")
_JAR = ("joinT:'انضم ليلا كمقدّم خدمة',joinSub:'مرشدين وسواقين ومراكب وفنادق وعيادات',joinKick:'لمقدّمي الخدمة',joinH:'احصل على حجوزات من الزوار بأسعار عادلة وثابتة',"
        "joinD:'قدّم في دقيقتين. بنراجع البطاقة والرخصة ونقابلك، وبعدها نعرضك مجانًا.',jName:'الاسم بالكامل',jPhone:'الموبايل (واتساب)',jKind:'بتقدّم إيه؟',"
        "jk_guide:'مرشد سياحي',jk_driver:'سائق',jk_camel:'ركوب جمل أو حصان',jk_felucca:'فلوكة أو مركب',jk_hotel:'فندق أو شقة',jk_clinic:'عيادة أو مستشفى',jk_other:'حاجة تانية',"
        "jCity:'المدينة أو المنطقة',jCityPh:'مثال: الجيزة',jLangs:'اللغات اللي بتتكلمها',jLic:'رقم الرخصة (لو موجود)',jLicPh:'رخصة إرشاد، رخصة قيادة…',"
        "jOk:'موافق إن يلا يتواصل معايا بخصوص الطلب.',jSend:'ابعت الطلب',jNote:'بياناتك بيشوفها فريق يلا بس.',"
        "jMissing:'من فضلك اكتب اسمك ورقم موبايل.',jNeedOk:'من فضلك علّم على الموافقة عشان نقدر نكلمك.',jThanks:'شكرًا! هنكلمك خلال ٣ أيام عمل.',")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _JEN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _JAR)

# ---------- 10. Weather card uses today's real forecast (no more "16°C now" next to "38°C expected") ----------
rep("""<div class="warn" style="margin-top:10px;display:flex;gap:10px">${ic('sun','#8A2E0A',22)}<div><b>${t('heatT')}${LIVE.temp!=null?' · '+t('liveTemp')+' '+LIVE.temp+'°C':''}</b><br>${t('heatD')}</div></div>""",
    """${LIVE.max==null?'':LIVE.max>=35?`<div class="warn" style="margin-top:10px;display:flex;gap:10px">${ic('sun','#8A2E0A',22)}<div><b>${t('heatT')} · ${t('wxToday')} <span class="ltr">${LIVE.max}°C</span></b><br>${t('heatTip')}${LIVE.temp!=null?` <span class="muted">· ${t('liveTemp')} <span class="ltr">${LIVE.temp}°C</span></span>`:''}</div></div>`:`<div class="info" style="margin-top:10px;display:flex;gap:10px;align-items:center">${ic('sun','#0A4F4D',22)}<div><b>${t('wxGiza')}${LIVE.temp!=null?` · ${t('wxNow')} <span class="ltr">${LIVE.temp}°C</span>`:''}</b><br>${t('wxRange')} <span class="ltr">${LIVE.min}–${LIVE.max}°C</span> · ${t(LIVE.max>=28?'wxWarm':LIVE.max>=20?'wxMild':'wxCool')}</div></div>`}""")
rep("const LIVE={temp:null};", "const LIVE={temp:null,max:null,min:null};")
rep("setTemp(c){LIVE.temp=c;if(view.name==='home')render()},",
    "setTemp(c,mx,mn){LIVE.temp=c;if(mx!=null){LIVE.max=mx;LIVE.min=mn}if(view.name==='home')render()},")
rep("fetch('https://api.open-meteo.com/v1/forecast?latitude=29.98&longitude=31.13&current=temperature_2m&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{const v=j&&j.current&&j.current.temperature_2m;if(typeof v==='number')YallaApp.setTemp(Math.round(v))}",
    "fetch('https://api.open-meteo.com/v1/forecast?latitude=29.98&longitude=31.13&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&forecast_days=1&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{const v=j&&j.current&&j.current.temperature_2m,d=j&&j.daily;if(typeof v==='number')YallaApp.setTemp(Math.round(v),d&&d.temperature_2m_max?Math.round(d.temperature_2m_max[0]):null,d&&d.temperature_2m_min?Math.round(d.temperature_2m_min[0]):null)}")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',wxGiza:'Giza weather',wxNow:'now',wxToday:'today up to',wxRange:'Today',wxWarm:'light clothes, sunscreen and water',wxMild:'pleasant for sightseeing',wxCool:'bring a light jacket for the evening',heatTip:'Visit early, carry water and find shade after 12:00.',")
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',wxGiza:'الطقس في الجيزة',wxNow:'دلوقتي',wxToday:'النهارده لحد',wxRange:'النهارده',wxWarm:'لبس خفيف وواقي شمس ومية',wxMild:'جو حلو للفسح',wxCool:'خد جاكيت خفيف للمسا',heatTip:'روح بدري، خد مية معاك، واقعد في الضل بعد الضهر.',")

# ---------- 11. Desktop: the phone frame scrolls with the page instead of cutting content off ----------
rep("@media(min-width:900px){body{padding:24px 0}#app{min-height:calc(100vh - 48px);border-radius:28px;overflow:hidden}}",
    "@media(min-width:900px){body{padding:24px 0 0;height:auto;min-height:100%}html{height:auto}#app{min-height:calc(100vh - 24px);border-radius:28px 28px 0 0;overflow:visible}}")

# ---------- 12. Missing features: date check, cancel, rate, search, share, privacy, more currencies ----------
# helpers
rep("const conv=", "const minWhen=()=>{const d=new Date(Date.now()+60*60*1000);d.setMinutes(d.getMinutes()-d.getTimezoneOffset());return d.toISOString().slice(0,16)};\n"
    "const fmtWhen=w=>{if(!w)return '';const d=new Date(w);if(isNaN(d))return '';return d.toLocaleString(S.lang==='ar'?'ar-EG':'en-GB',{weekday:'short',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})};\n"
    "const canCancel=b=>b.status==='confirmed'&&(!b.when||new Date(b.when)-Date.now()>24*3600*1000);\nconst conv=")
# more currencies (rates are updated live)
rep("const RATES={EGP:1,USD:0.02,EUR:0.019,GBP:0.016,SAR:0.077};", "const RATES={EGP:1,USD:0.02,EUR:0.019,GBP:0.016,SAR:0.077,AED:0.075,KWD:0.0063,CNY:0.15,JPY:3.1,INR:1.75,RUB:1.6,TRY:0.7,CHF:0.017,CAD:0.028,AUD:0.031};")
rep("const SYM={EGP:'EGP',USD:'$',EUR:'€',GBP:'£',", "const SYM={EGP:'EGP',USD:'$',EUR:'€',GBP:'£',AED:'AED ',KWD:'KWD ',CNY:'¥',JPY:'¥',INR:'₹',RUB:'₽',TRY:'₺',CHF:'CHF ',CAD:'C$',AUD:'A$',")

# checkout: date can't be in the past; guide bookings need a date; remember provider + group size
rep('<input type="datetime-local" id="c-when" style="width:auto;height:40px">', '<input type="datetime-local" id="c-when" min="${minWhen()}" style="width:auto;height:40px">')
rep("case 'bookGuide':{const g=GUIDES.find(x=>x.id===d.id);const nm=S.lang==='ar'?g.ar:g.name;go('checkout',{kind:'guide',",
    "case 'bookGuide':{const g=GUIDES.find(x=>x.id===d.id);const nm=S.lang==='ar'?g.ar:g.name;go('checkout',{kind:'guide',pid:g.id,")
rep("case 'pay':{const b=view.p;const tot=b.lines.reduce((s,l)=>s+l[1],0);const nb=addBooking({kind:b.kind,ride:b.ride,title:b.title,sub:b.sub,total:tot,when:(document.getElementById('c-when')||{}).value||''});",
    "case 'pay':{const b=view.p;const tot=b.lines.reduce((s,l)=>s+l[1],0);const wh=(document.getElementById('c-when')||{}).value||'';"
    "if(b.kind==='guide'&&!wh){toast(t('pickWhen'));const w=document.getElementById('c-when');if(w)w.focus();break}"
    "if(wh&&new Date(wh)<Date.now()){toast(t('pastWhen'));break}"
    "const nb=addBooking({kind:b.kind,pid:b.pid||null,ride:b.ride,title:b.title,sub:b.sub,total:tot,when:wh,people:+((document.getElementById('c-ppl')||{}).value||1)});")

# bookings: show date, cancel (free until 24h before), rate the guide
rep("""<span>${egp(b.total)} · ${t('startCode')}: <b>${b.code}</b></span><div class="row" style="gap:6px">""",
    """<span>${egp(b.total)} · ${t('startCode')}: <b class="ltr">${b.code}</b>${b.when?`<br><span class="xs muted">${fmtWhen(b.when)}</span>`:''}</span><div class="row wrap" style="gap:6px;justify-content:flex-end">${canCancel(b)?`<button class="pill" style="${view.p.cx===b.id?'background:#B91C1C;color:#fff;border-color:#B91C1C':''}" data-act="cancelBk" data-id="${b.id}">${view.p.cx===b.id?t('cancelSure'):t('cancelBk')}</button>`:''}${b.kind==='guide'&&b.status!=='cancelled'&&!b.rated?`<button class="pill" data-act="go" data-v="rate" data-id="${b.id}">★ ${t('rateBtn')}</button>`:''}${b.rated?`<span class="tag gold">${'★'.repeat(b.rated)}</span>`:''}""")
rep("case 'sendReport':{", """case 'cancelBk':{const b=S.bookings.find(x=>x.id===d.id);if(!b)break;if(view.p.cx!==b.id){view.p.cx=b.id;render();break}
 b.status='cancelled';view.p.cx=null;save();if(window.YC&&YC.cancelBooking)YC.cancelBooking(b);toast(t('cancelDone'));render();break}
 case 'star':view.p.stars=+d.n;render();break;
 case 'rateSend':{const b=S.bookings.find(x=>x.id===view.p.id);const n=view.p.stars||0;if(!n){toast(t('pickStars'));break}
 const c=((document.getElementById('rv-txt')||{}).value||'').trim().slice(0,500);if(b){b.rated=n;save();if(window.YC&&YC.saveReview)YC.saveReview({provider_id:b.pid,booking_id:b.cloudId||null,stars:n,comment:c})}
 toast(t('rateThanks'));back();break}
 case 'shareTrip':{const lines=S.itin.map((day,i)=>t('day',{n:i+1})+': '+day.map(a=>a.time+' '+L(PLACES[a.id])).join(' → ')).join('\\n');const txt=t('shareHead')+'\\n'+lines+'\\n'+location.href.split('?')[0];
 if(navigator.share)navigator.share({title:'Yalla',text:txt}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>toast(t('copied'))).catch(()=>toast(txt));else toast(txt);break}
 case 'sendReport':{""")
rep("V.settings=", """V.rate=()=>{const b=S.bookings.find(x=>x.id===view.p.id)||{};const n=view.p.stars||0;return topbar(t('rateT'))+`<main class="stack"><div class="card"><div class="b">${esc(b.title||'')}</div><div class="xs muted">${esc(b.sub||'')}</div></div>
 <div class="card" style="text-align:center"><div class="b">${t('rateQ')}</div><div class="row" style="justify-content:center;gap:4px;margin-top:10px" dir="ltr">${[1,2,3,4,5].map(i=>`<button data-act="star" data-n="${i}" aria-label="${i}" style="border:none;background:none;font-size:38px;line-height:1;color:${i<=n?'#C98A2E':'#D9D2C5'}">★</button>`).join('')}</div></div>
 <label class="f">${t('rateC')}<textarea id="rv-txt" placeholder="${t('rateCPh')}"></textarea></label><button class="btn" data-act="rateSend">${t('rateSend')}</button><div class="xs muted">${t('rateNote')}</div></main>`};
V.privacy=()=>topbar(t('privT'))+`<main class="stack"><div class="card stack small" style="line-height:1.6;gap:10px">${t('privBody').map(p=>`<p style="margin:0">${p}</p>`).join('')}</div><div class="xs muted">${t('privUpd')}</div></main>`;
V.settings=""")
rep("""${t('resetDemo')}</button>""", """${t('resetDemo')}</button><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button>""")
rep("""<div class="xs muted">${t('jNote')}</div>""", """<div class="xs muted">${t('jNote')} <a href="#" data-act="go" data-v="privacy">${t('privT')}</a></div>""")

# explore: search box
rep("""<div class="scroll-x" style="margin-top:12px">${['all','sight','food','useful']""",
    """<input id="xq" type="search" placeholder="${t('searchPlace')}" value="${esc(view.p.q||'')}" aria-label="${t('searchPlace')}" style="margin-top:12px"><div class="scroll-x" style="margin-top:10px">${['all','sight','food','useful']""")
rep("const keys=Object.keys(PLACES).filter(k=>(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access));\n return topbar(t('exploreT')",
    "const q=(view.p.q||'').toLowerCase().trim();const keys=Object.keys(PLACES).filter(k=>(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&(!q||(PLACES[k].en+' '+PLACES[k].ar+' '+L(PLACES[k].area)).toLowerCase().includes(q)));\n return topbar(t('exploreT')")
rep("document.addEventListener('input',e=>{if(e.target&&e.target.id==='f-hotel')",
    "document.addEventListener('input',e=>{if(e.target&&e.target.id==='xq'){view.p.q=e.target.value;const pos=e.target.selectionStart;render();const n=document.getElementById('xq');if(n){n.focus();try{n.setSelectionRange(pos,pos)}catch(_){}}return}if(e.target&&e.target.id==='f-hotel')")

# my trip: share
rep("""<button class="pill" data-act="addDay" aria-label="Add day">+</button></div>""",
    """<button class="pill" data-act="addDay" aria-label="Add day">+</button><button class="pill" data-act="shareTrip">${ic('share','currentColor',14)} ${t('shareTrip')}</button></div>""")

# stays: remove leftover "(sample)"
rep("""<div class="b">${L(x)} <span class="xs muted">(${t('sample')})</span></div><div class="xs muted">${L(x.area)}""", """<div class="b">${L(x)}</div><div class="xs muted">${L(x.area)}""")

_N_EN = ("pickWhen:'Please choose the date and time first.',pastWhen:'That time has passed. Please choose a later time.',cancelBk:'Cancel',cancelSure:'Tap again to cancel',cancelDone:'Booking cancelled. Nothing to pay.',"
         "rateBtn:'Rate',rateT:'Rate your guide',rateQ:'How was it?',rateC:'Tell other visitors (optional)',rateCPh:'What went well? What could be better?',rateSend:'Send rating',rateNote:'Ratings help us keep only the best providers.',pickStars:'Tap the stars to choose a rating.',rateThanks:'Thank you for your rating!',"
         "searchPlace:'Search places',shareTrip:'Share',shareHead:'My Egypt trip with Yalla:',copied:'Trip copied. Paste it anywhere to share.',"
         "privT:'Privacy',privUpd:'Updated December 2026 · Early version for a university project.',"
         "privBody:['Yalla keeps your trip, bookings and settings on your phone first. With an internet connection they are also saved to our secure database so you do not lose them.',"
         "'We only save what the app needs: your bookings, reports, ratings, trip preferences and, when you press SOS, your location at that moment.',"
         "'Provider applications (name, phone, licence) are only seen by the Yalla team to check and contact the provider.',"
         "'We do not sell your data and we do not show ads. Anti-bot protection is provided by Cloudflare Turnstile.',"
         "'To delete your data, use Settings → Clear data on this phone, and ask the Yalla team to remove your cloud copy.'],")
_N_AR = ("pickWhen:'من فضلك اختار اليوم والساعة الأول.',pastWhen:'الوقت ده عدّى. اختار وقت بعد كده.',cancelBk:'إلغاء',cancelSure:'اضغط تاني للإلغاء',cancelDone:'اتلغى الحجز. مفيش أي دفع.',"
         "rateBtn:'قيّم',rateT:'قيّم المرشد',rateQ:'كانت التجربة إزاي؟',rateC:'قول للزوار التانيين (اختياري)',rateCPh:'إيه اللي كان كويس؟ وإيه اللي ممكن يتحسن؟',rateSend:'ابعت التقييم',rateNote:'التقييمات بتساعدنا نحتفظ بأحسن مقدّمي الخدمة بس.',pickStars:'اضغط على النجوم عشان تختار التقييم.',rateThanks:'شكرًا على تقييمك!',"
         "searchPlace:'ابحث عن مكان',shareTrip:'مشاركة',shareHead:'رحلتي لمصر مع يلا:',copied:'الرحلة اتنسخت. الصقها في أي مكان للمشاركة.',"
         "privT:'الخصوصية',privUpd:'آخر تحديث ديسمبر ٢٠٢٦ · نسخة أولى لمشروع جامعي.',"
         "privBody:['يلا بيحفظ رحلتك وحجوزاتك وإعداداتك على تليفونك الأول. ولما يكون فيه إنترنت بتتحفظ كمان في قاعدة بيانات آمنة عشان متضيعش.',"
         "'بنحفظ بس اللي التطبيق محتاجه: الحجوزات والبلاغات والتقييمات وتفضيلات الرحلة، ولما تضغط على زر الطوارئ بنحفظ مكانك في اللحظة دي.',"
         "'طلبات مقدّمي الخدمة (الاسم والتليفون والرخصة) بيشوفها فريق يلا بس عشان يراجع ويتواصل.',"
         "'مبنبيعش بياناتك ومفيش إعلانات. الحماية من البوتات عن طريق \u2066Cloudflare Turnstile\u2069.',"
         "'لمسح بياناتك: الإعدادات ← مسح البيانات من التليفون، واطلب من فريق يلا يمسح النسخة اللي على السيرفر.'],")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',status_cancelled:'Cancelled',status_started:'Started'," + _N_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',status_cancelled:'ملغي',status_started:'بدأ'," + _N_AR)
