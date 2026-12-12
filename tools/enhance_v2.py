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

# ---------- 13. Dark mode, larger text, phrase audio, add to calendar, prayer times ----------
rep("hr.s{", "html.dark{--sand:#0F1A21;--ink:#E7EDEF;--muted:#9AA8B0;--line:#24343E;--teal:#1E8C8A;--teal-l:#123A3D;--teal-d:#9FDAD4;--gold-l:#3A2D14;--sos-l:#3B1B11;color-scheme:dark}"
    "html.dark body{background:#071016}html.dark #app{box-shadow:none}"
    "html.dark .card,html.dark .list-item,html.dark .qa,html.dark .opt,html.dark .check,html.dark input,html.dark select,html.dark textarea,html.dark .iconbtn,html.dark .pill,html.dark .btn.sec,html.dark .lang,html.dark .sheet .card{background:#16242D;color:var(--ink);border-color:var(--line)}"
    "html.dark .nav{background:rgba(15,26,33,.96);border-color:var(--line)}html.dark .top{background:rgba(15,26,33,.94)}"
    "html.dark .pill.on{background:var(--ink);color:#0F1A21}html.dark .seg{background:#1C2B34}html.dark .seg button.on{background:#2A3B45;color:var(--ink)}"
    "html.dark .warn{color:#FFB79C}html.dark .info{color:#A8E0DA}html.dark .tag.demo{background:#22323C;color:#9AA8B0}html.dark .tag.gold{color:#F1C77A}"
    "html.dark img[alt^='Yalla']{filter:brightness(1.9) saturate(.8)}html.dark .opt.on{background:#123A3D}html.dark .empty{color:var(--muted)}"
    "html.big #app{zoom:1.15}"
    ".say{border:none;background:var(--teal-l);color:var(--teal-d);width:34px;height:34px;border-radius:17px;display:inline-grid;place-items:center;flex:none;margin-inline-start:8px}"
    "hr.s{")
# apply theme + text size on every render
rep("app.innerHTML=html;bindInputs();initMap();",
    "app.innerHTML=html;bindInputs();initMap();{const dk=S.theme==='dark'||(S.theme==='auto'&&matchMedia('(prefers-color-scheme: dark)').matches);document.documentElement.classList.toggle('dark',dk);document.documentElement.classList.toggle('big',S.textSize==='big');const m=document.querySelector('meta[name=theme-color]');if(m)m.content=dk?'#0F1A21':'#0E6E6B'}")
rep("""<button class="btn sec" data-act="redoOb">${t('ob1')}</button>""",
    """<label class="f">${t('theme')}<select id="s-theme">${['light','dark','auto'].map(v=>`<option value="${v}" ${(S.theme||'light')===v?'selected':''}>${t('th_'+v)}</option>`).join('')}</select></label><label class="f">${t('textSize')}<select id="s-size"><option value="normal" ${S.textSize!=='big'?'selected':''}>${t('ts_normal')}</option><option value="big" ${S.textSize==='big'?'selected':''}>${t('ts_big')}</option></select></label><button class="btn sec" data-act="redoOb">${t('ob1')}</button>""")
rep("document.addEventListener('change',e=>{if(e.target&&e.target.id==='f-hotel'",
    "document.addEventListener('change',e=>{if(e.target&&e.target.id==='s-theme'){S.theme=e.target.value;save();render();return}if(e.target&&e.target.id==='s-size'){S.textSize=e.target.value;save();render();return}if(e.target&&e.target.id==='f-hotel'")

# phrasebook: tap to hear it in Arabic
rep("""<span style="text-align:end"><b lang="ar" dir="rtl" style="font-family:'IBM Plex Sans Arabic'">${p[1]}</b><br><span class="xs muted" dir="ltr">${p[2]}</span></span>""",
    """<span class="row" style="gap:0"><span style="text-align:end"><b lang="ar" dir="rtl" style="font-family:'IBM Plex Sans Arabic'">${p[1]}</b><br><span class="xs muted" dir="ltr">${p[2]}</span></span>${'speechSynthesis' in window?`<button class="say" data-act="say" data-txt="${esc(p[1])}" aria-label="${t('listen')}">${ic('sound','currentColor',16)}</button>`:''}</span>""")
rep("const ICONS={", "const ICONS={sound:'<path d=\"M11 5L6 9H2v6h4l5 4V5z\"/><path d=\"M15.5 8.5a5 5 0 010 7M19 5a10 10 0 010 14\"/>',cal:'<rect x=\"3\" y=\"4\" width=\"18\" height=\"18\" rx=\"2\"/><path d=\"M16 2v4M8 2v4M3 10h18\"/>',moon:'<path d=\"M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z\"/>',")

# bookings: add to calendar
rep("""${b.rated?`<span class="tag gold">${'★'.repeat(b.rated)}</span>`:''}""",
    """${b.rated?`<span class="tag gold">${'★'.repeat(b.rated)}</span>`:''}${b.when&&b.status!=='cancelled'?`<button class="pill" data-act="ics" data-id="${b.id}" aria-label="${t('addCal')}">${ic('cal','currentColor',14)} ${t('addCal')}</button>`:''}""")
rep("case 'sendReport':{", """case 'say':{try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(d.txt);const vs=speechSynthesis.getVoices();u.voice=vs.find(v=>/^ar-EG/i.test(v.lang))||vs.find(v=>/^ar/i.test(v.lang))||null;u.lang=u.voice?u.voice.lang:'ar-EG';u.rate=.85;speechSynthesis.speak(u);if(!u.voice&&vs.length)toast(t('noArVoice'))}catch(_){toast(t('noArVoice'))}break}
 case 'ics':{const b=S.bookings.find(x=>x.id===d.id);if(!b||!b.when)break;const st=new Date(b.when),en=new Date(st.getTime()+(b.kind==='guide'?4:1)*3600000);const f=x=>x.toISOString().replace(/[-:]/g,'').replace(/\\.\\d{3}/,'');
 const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Yalla//EN','BEGIN:VEVENT','UID:'+b.id+'@yalla','DTSTAMP:'+f(new Date()),'DTSTART:'+f(st),'DTEND:'+f(en),'SUMMARY:Yalla · '+b.title.replace(/[,;]/g,' '),'DESCRIPTION:'+(b.sub||'').replace(/[,;]/g,' ')+' · '+t('startCode')+' '+b.code,'BEGIN:VALARM','TRIGGER:-PT2H','ACTION:DISPLAY','DESCRIPTION:Yalla','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\\r\\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'}));a.download='yalla-booking.ics';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1000);break}
 case 'sendReport':{""")

# help: prayer times today in Cairo (free, live)
_hs = s.find('V.help='); _he = s.find('<button class="list-item" data-act="go" data-v="join"', _hs)
s = s[:_he] + """<div class="card" style="margin-top:8px"><div class="row between"><div class="b row" style="gap:8px">${ic('moon','#055C66',18)}${t('prayerT')}</div><span class="xs muted">${t('cairo')}</span></div>${LIVE.prayer?`<div class="row between" style="margin-top:10px;text-align:center" dir="ltr">${['Fajr','Dhuhr','Asr','Maghrib','Isha'].map(k=>`<div style="flex:1"><div class="xs muted">${t('pr_'+k)}</div><div class="b small">${LIVE.prayer[k]}</div></div>`).join('')}</div>`:`<div class="xs muted" style="margin-top:8px">${t('prayerLoading')}</div>`}<div class="xs muted" style="margin-top:8px;line-height:1.5">${t('prayerTip')}</div></div>""" + s[_he:]
rep("setTemp(c,mx,mn){", "setPrayer(p){LIVE.prayer=p;if(view.name==='help')render()},setTemp(c,mx,mn){")
rep("if('serviceWorker' in navigator&&location.protocol==='https:'", "(function(){const ck='yalla-prayer',dt=new Date().toISOString().slice(0,10);try{const c=JSON.parse(localStorage.getItem(ck)||'null');if(c&&c.d===dt){YallaApp.setPrayer(c.p);return}}catch(_){}"
    "fetch('https://api.aladhan.com/v1/timingsByCity?city=Cairo&country=Egypt&method=5').then(r=>r.json()).then(j=>{const tm=j&&j.data&&j.data.timings;if(!tm)return;const p={};['Fajr','Dhuhr','Asr','Maghrib','Isha'].forEach(k=>p[k]=String(tm[k]).slice(0,5));YallaApp.setPrayer(p);try{localStorage.setItem(ck,JSON.stringify({d:dt,p}))}catch(_){}}).catch(()=>{})})();\n"
    "if('serviceWorker' in navigator&&location.protocol==='https:'")

_X_EN = ("theme:'Appearance',th_light:'Light',th_dark:'Dark',th_auto:'Same as my phone',textSize:'Text size',ts_normal:'Normal',ts_big:'Larger',listen:'Listen',noArVoice:'Your phone has no Arabic voice. Add one in your phone settings.',"
         "addCal:'Calendar',prayerT:'Prayer times today',cairo:'Cairo',prayerLoading:'Loading…',pr_Fajr:'Fajr',pr_Dhuhr:'Dhuhr',pr_Asr:'Asr',pr_Maghrib:'Maghrib',pr_Isha:'Isha',"
         "prayerTip:'Mosques may close to visitors for about 20 minutes at prayer time, and all day on Friday until after the noon prayer. Dress modestly; women cover their hair.',")
_X_AR = ("theme:'المظهر',th_light:'فاتح',th_dark:'داكن',th_auto:'زي التليفون',textSize:'حجم الخط',ts_normal:'عادي',ts_big:'أكبر',listen:'استمع',noArVoice:'تليفونك مفيهوش صوت عربي. ضيفه من إعدادات التليفون.',"
         "addCal:'التقويم',prayerT:'مواعيد الصلاة النهارده',cairo:'القاهرة',prayerLoading:'جاري التحميل…',pr_Fajr:'الفجر',pr_Dhuhr:'الظهر',pr_Asr:'العصر',pr_Maghrib:'المغرب',pr_Isha:'العشاء',"
         "prayerTip:'المساجد ممكن تقفل للزوار حوالي ٢٠ دقيقة وقت الصلاة، ويوم الجمعة لحد بعد صلاة الضهر. البس محتشم، والستات يغطّوا الشعر.',")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _X_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _X_AR)

# support text without placeholders; readable SOS box in dark mode
rep("contactD:'WhatsApp: [support number] · Email: [support email] (demo)'", "contactD:'Report a problem from My bookings and the Yalla team replies within 24 hours. In an emergency, hold SOS.'")
s = _re.sub(r"contactD:'[^']*\[[^']*'", "contactD:'بلّغ عن أي مشكلة من حجوزاتي وفريق يلا يرد خلال ٢٤ ساعة. في الطوارئ اضغط مطولًا على زر الطوارئ.'", s)
rep("html.big #app{zoom:1.15}", "html.big #app{zoom:1.15}html.dark [style*='#8A2E0A']{color:#FFB79C!important}html.dark [style*='#F5C8B2']{border-color:#6B2A14!important}")

# ---------- 14. Six languages: English, Arabic + French, German, Russian, Chinese (loaded on demand from lang/*.json) ----------
rep("const conv=", "const LANGS={en:'English',ar:'العربية',fr:'Français',de:'Deutsch',ru:'Русский',zh:'中文'};const LSHORT={en:'EN',ar:'ع',fr:'FR',de:'DE',ru:'RU',zh:'中'};\n"
    "const DICT={},PHR={};const LOCALE={ar:'ar-EG',fr:'fr-FR',de:'de-DE',ru:'ru-RU',zh:'zh-CN'};\n"
    "function loadLang(l){if(l==='en'||l==='ar'||T[l])return Promise.resolve();return fetch('lang/'+l+'.json').then(r=>r.json()).then(j=>{T[l]=j.t;DICT[l]=j.d;PHR[l]=j.p})}\n"
    "function langSheet(){const o=document.createElement('div');o.className='overlay';o.innerHTML=`<div class=\"sheet stack\" role=\"dialog\" aria-label=\"${t('language')}\"><div class=\"b\" style=\"font-size:17px\">${t('language')}</div>${Object.keys(LANGS).map(k=>`<button class=\"opt ${S.lang===k?'on':''}\" data-act=\"pickLang\" data-l=\"${k}\" lang=\"${k}\"><b>${LANGS[k]}</b></button>`).join('')}</div>`;o.addEventListener('click',e=>{if(e.target===o)o.remove()});document.body.appendChild(o)}\n"
    "const conv=")
rep("const L=o=>o?(S.lang==='ar'&&o.ar?o.ar:o.en):'';",
    "const L=o=>o?(S.lang==='ar'&&o.ar?o.ar:(S.lang!=='en'&&DICT[S.lang]&&DICT[S.lang][o.en])||o.en):'';")
rep("function setLang(l){S.lang=l;save();render()}",
    "function setLang(l){if(!LANGS[l])l='en';loadLang(l).then(()=>{S.lang=l;save();render()}).catch(()=>toast(t('error')))}")
rep("case 'lang':setLang(S.lang==='en'?'ar':'en');break;", "case 'lang':langSheet();break;\n case 'pickLang':{const o=el.closest('.overlay');if(o)o.remove();setLang(d.l);break}")
s = s.replace("${S.lang==='en'?'عربي':'EN'}</button>", "${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}</button>")
rep("""<select id="s-lang"><option value="en" ${S.lang==='en'?'selected':''}>English</option><option value="ar" ${S.lang==='ar'?'selected':''}>العربية</option></select>""",
    """<select id="s-lang">${Object.keys(LANGS).map(k=>`<option value="${k}" ${S.lang===k?'selected':''}>${LANGS[k]}</option>`).join('')}</select>""")
rep(".lang{", ".lang{display:inline-flex;align-items:center;gap:5px;")
rep("""PHRASES.map(p=>`<div class="row between small"><span dir="ltr" lang="en">${p[0]}</span>""",
    """PHRASES.map((p,i)=>`<div class="row between small"><span>${(PHR[S.lang]&&PHR[S.lang][i])||p[0]}</span>""")
rep("return d.toLocaleString(S.lang==='ar'?'ar-EG':'en-GB',", "return d.toLocaleString(LOCALE[S.lang]||'en-GB',")
rep("[S.lang==='ar'?'رسوم الخدمة (مضمنة)':'Service fee (included)',0]", "[t('feeIncl'),0]")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',feeIncl:'Service fee (included)',")
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',feeIncl:'رسوم الخدمة (مضمنة)',")
# open in the saved language (or the phone's language the very first time)
rep("window.dispatchEvent(new Event('yalla-app-ready'));",
    "(function(){if(!S.langChosen){const nl=(navigator.language||'en').slice(0,2);if(LANGS[nl]&&nl!==S.lang&&!S.onboarded){S.lang=nl}S.langChosen=true;save()}if(!['en','ar'].includes(S.lang))loadLang(S.lang).then(render).catch(()=>{S.lang='en';render()})})();\n"
    "window.dispatchEvent(new Event('yalla-app-ready'));")

# ---------- 15. Real SOS buttons, share location, emergency contact, personal plan, link preview, weather cache ----------
# SOS sheet: real call button, share my location, call my emergency contact; no "(demo)"
rep("""<button class="btn" style="background:var(--sos)" data-close="1">${t('callTP')} (demo)</button>""",
    """<a class="btn" style="background:var(--sos);display:grid;place-items:center;text-decoration:none" href="tel:126">${t('callTP')} · 126</a><button class="btn dark" data-act="sosShare">${ic('share','#fff',18)} ${t('sosShare')}</button>${S.emergency&&S.emergency.phone?`<a class="btn sec" style="display:grid;place-items:center;text-decoration:none" href="tel:${esc(S.emergency.phone.replace(/[^\\d+]/g,''))}">${t('callEm')} · ${esc(S.emergency.name||S.emergency.phone)}</a>`:''}""")
rep("sosSent:'Help is on the way (demo)'", "sosSent:'Alert sent to the Yalla team'")
s = _re.sub(r"sosSent:'[^']*\(تجريبي\)'", "sosSent:'تم إرسال التنبيه لفريق يلا'", s)
rep("case 'sendReport':{", """case 'sosShare':{const send=pos=>{const loc=pos?`https://maps.google.com/?q=${pos.coords.latitude.toFixed(5)},${pos.coords.longitude.toFixed(5)}`:'';const msg=t('sosMsg')+(loc?' '+loc:'')+(S.profile.hotel?' · '+S.profile.hotel:'');const ph=S.emergency&&S.emergency.phone?S.emergency.phone.replace(/[^\\d]/g,''):'';
 if(navigator.share&&!ph)navigator.share({text:msg}).catch(()=>{});else location.href='https://wa.me/'+ph+'?text='+encodeURIComponent(msg)};
 if(navigator.geolocation)navigator.geolocation.getCurrentPosition(send,()=>send(null),{enableHighAccuracy:true,timeout:8000,maximumAge:60000});else send(null);break}
 case 'sendReport':{""")
# settings: emergency contact
rep("""<label class="f">${t('theme')}""", """<div class="card stack" style="gap:8px"><div class="b small">${t('emT')}</div><div class="xs muted">${t('emD')}</div><input id="em-name" placeholder="${t('emName')}" value="${esc((S.emergency||{}).name||'')}" autocomplete="off"><input id="em-phone" type="tel" dir="ltr" placeholder="+49 151 2345678" value="${esc((S.emergency||{}).phone||'')}" autocomplete="off"></div><label class="f">${t('theme')}""")
rep("document.addEventListener('change',e=>{if(e.target&&e.target.id==='s-theme')",
    "document.addEventListener('change',e=>{if(e.target&&(e.target.id==='em-name'||e.target.id==='em-phone')){S.emergency={name:(document.getElementById('em-name')||{}).value||'',phone:(document.getElementById('em-phone')||{}).value||''};save();toast('✓');return}if(e.target&&e.target.id==='s-theme')")

# onboarding builds a personal plan from interests, trip length and access needs
rep("case 'obDone':S.profile.access=document.getElementById('f-acc').checked;S.onboarded=true;save();",
    "case 'obDone':S.profile.access=document.getElementById('f-acc').checked;S.onboarded=true;S.itin=buildPlan(S.profile);save();toast(t('planReady'));")
rep("const conv=", """function buildPlan(P){const I=P.interests||[];const M={markets:['khan'],shopping:['khan'],nile:['felucca'],food:['koshary'],nature:['azhar'],history:['tahrir','citadel','coptic']};
 const order=['pyramids','gem'];const add=k=>{if(!order.includes(k))order.push(k)};I.forEach(i=>(M[i]||[]).forEach(add));if(P.purpose==='ancient')M.history.forEach(add);
 ['khan','tahrir','felucca','azhar','citadel','coptic'].forEach(add);const ks=order.filter(k=>PLACES[k]&&(!P.access||PLACES[k].access));
 const days=Math.max(1,Math.min(7,+P.days||3)),per=Math.min(3,Math.max(1,Math.ceil(ks.length/days))),eve=['khan','felucca','azhar','koshary'],slots={1:['10:00'],2:['09:00','17:30'],3:['08:30','12:30','18:30']};const plan=[];
 for(let d=0;d<days;d++){const day=ks.splice(0,per);day.sort((a,b)=>eve.includes(a)-eve.includes(b));plan.push(day.map((id,i)=>({id,time:slots[day.length][i]})))}
 return plan.some(d=>d.length)?plan:[[{id:'gem',time:'10:00'}]]}
const conv=""")

_S_EN = "sosShare:'Send my location to a friend',sosMsg:'I need help. My location (via Yalla):',callEm:'Call',emT:'Emergency contact',emD:'Someone at home we can help you reach from the SOS screen.',emName:'Name',planReady:'Your personal plan is ready in My Trip.',"
_S_AR = "sosShare:'ابعت مكاني لحد أعرفه',sosMsg:'محتاج مساعدة. ده مكاني (من يلا):',callEm:'اتصل بـ',emT:'جهة اتصال للطوارئ',emD:'حد من أهلك نقدر نوصّلك بيه من شاشة الطوارئ.',emName:'الاسم',planReady:'خطتك الشخصية جاهزة في رحلتي.',"
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _S_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _S_AR)

# weather: cache 30 minutes per phone (fewer requests, works with many users)
rep("fetch('https://api.open-meteo.com/v1/forecast?latitude=29.98&longitude=31.13&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&forecast_days=1&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{",
    "(()=>{const wk='yalla-wx';try{const c=JSON.parse(localStorage.getItem(wk)||'null');if(c&&Date.now()-c.at<30*60000)return Promise.resolve(c.j)}catch(_){}return fetch('https://api.open-meteo.com/v1/forecast?latitude=29.98&longitude=31.13&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&forecast_days=1&timezone=Africa%2FCairo').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{try{localStorage.setItem(wk,JSON.stringify({at:Date.now(),j}))}catch(_){}return j})})().then(j=>{")

# link preview for WhatsApp, iMessage, LinkedIn…
rep('<meta name="theme-color" content="#0E6E6B">', '<meta name="theme-color" content="#0E6E6B">\n'
    '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Yalla">\n'
    '<meta property="og:title" content="Yalla – Let’s go, Egypt">\n'
    '<meta property="og:description" content="One trusted app for every visitor to Egypt: verified guides and drivers, fixed prices, SOS and help in 6 languages.">\n'
    '<meta property="og:image" content="https://tamerrrabee-sketch.github.io/yalla-app/icons/og.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
    '<meta property="og:url" content="https://tamerrrabee-sketch.github.io/yalla-app/">\n<meta name="twitter:card" content="summary_large_image">')
# one message at a time
rep("function toast(msg){const d=document.createElement('div');", "function toast(msg){document.querySelectorAll('.toast').forEach(x=>x.remove());const d=document.createElement('div');")

# ---------- 16. Real care quote requests + real visa reminder ----------
rep("case 'quote':S.care.hospital=+d.i;if(S.care.step<1)S.care.step=1;save();toast(t('quoteReq'));render();break;",
    "case 'quote':go('careReq',{i:+d.i});break;\n"
    " case 'careSend':{const h=HOSP[view.p.i]||{};const g=id=>((document.getElementById(id)||{}).value||'').trim();const r={hospital:h.en||'',treatment:g('cr-what'),preferred_when:g('cr-when'),contact:g('cr-contact'),language:S.lang};"
    "if(r.treatment.length<2||r.contact.length<5){toast(t('crMissing'));break}if(!(document.getElementById('cr-ok')||{}).checked){toast(t('jNeedOk'));break}"
    "S.care.hospital=view.p.i;if(S.care.step<1)S.care.step=1;save();if(window.YC&&YC.saveCare)YC.saveCare(r);toast(t('crSent'));back();break}\n"
    " case 'visaRemind':{const a=S.profile.arrive;if(!a){toast(t('remindNeed'));go('ob1');break}const d=new Date(a+'T10:00');d.setDate(d.getDate()-14);if(d<new Date()){toast(t('remindLate'));break}"
    "const f=x=>x.toISOString().replace(/[-:]/g,'').replace(/\\.\\d{3}/,'');const en=new Date(d.getTime()+30*60000);"
    "const ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Yalla//EN','BEGIN:VEVENT','UID:visa-'+a+'@yalla','DTSTAMP:'+f(new Date()),'DTSTART:'+f(d),'DTEND:'+f(en),'SUMMARY:Yalla · '+t('remindTitle'),'DESCRIPTION:https://visa2egypt.gov.eg','BEGIN:VALARM','TRIGGER:-PT1H','ACTION:DISPLAY','DESCRIPTION:Yalla','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\\r\\n');"
    "const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([ics],{type:'text/calendar'}));l.download='yalla-visa-reminder.ics';document.body.appendChild(l);l.click();setTimeout(()=>{URL.revokeObjectURL(l.href);l.remove()},1000);toast(t('remindSaved'));break}")
rep("""<button class="btn sec" data-act="toast" data-msg="${esc(t('remind'))} ✓">${t('remind')}</button>""",
    """<button class="btn sec" data-act="visaRemind">${ic('cal','currentColor',18)} ${t('remind')}</button>""")
rep("V.settings=", """V.careReq=()=>{const h=HOSP[view.p.i]||{};return topbar(t('crT'))+`<main class="stack"><div class="card"><div class="b">${L(h)}</div><div class="xs muted">${L(h.area||{})} · ${t('hospVet')}</div></div>
 <label class="f">${t('crWhat')}<textarea id="cr-what" placeholder="${t('crWhatPh')}"></textarea></label>
 <label class="f">${t('crWhen')}<input id="cr-when" placeholder="${t('crWhenPh')}"></label>
 <label class="f">${t('crContact')}<input id="cr-contact" dir="ltr" placeholder="+49 151 2345678 · name@email.com" autocomplete="email"></label>
 <label class="check"><input type="checkbox" id="cr-ok"> <span>${t('crOk')}</span></label>
 <button class="btn" data-act="careSend">${t('crSend')}</button><div class="xs muted">${t('noAdvice')} <a href="#" data-act="go" data-v="privacy">${t('privT')}</a></div></main>`};
V.settings=""")
rep("quoteReq:'Quote requested (demo)'", "quoteReq:'Quote requested'")
s = _re.sub(r"quoteReq:'[^']*\(تجريبي\)'", "quoteReq:'تم طلب عرض السعر'", s)
_C_EN = ("crT:'Request a quote',crWhat:'What treatment do you need?',crWhatPh:'e.g. knee replacement, dental implants, IVF consultation',crWhen:'When would you like to come?',crWhenPh:'e.g. March 2027',"
         "crContact:'WhatsApp or email',crSend:'Send request',crOk:'Yalla may share my request with this hospital and contact me about it.',crSent:'Request sent. A Yalla care coordinator will contact you within 24 hours.',crMissing:'Please describe the treatment and add a WhatsApp number or email.',"
         "remindNeed:'Add your arrival date first, then tap the reminder again.',remindLate:'Your arrival is less than 2 weeks away. Apply for the visa now.',remindTitle:'Check your Egypt visa',remindSaved:'Reminder saved. Open the file to add it to your calendar.',")
_C_AR = ("crT:'اطلب عرض سعر',crWhat:'محتاج علاج إيه؟',crWhatPh:'مثال: تغيير مفصل الركبة، زراعة أسنان، استشارة حقن مجهري',crWhen:'عايز تيجي إمتى؟',crWhenPh:'مثال: مارس ٢٠٢٧',"
         "crContact:'واتساب أو إيميل',crSend:'ابعت الطلب',crOk:'موافق إن يلا يبعت طلبي للمستشفى دي ويتواصل معايا بخصوصه.',crSent:'اتبعت الطلب. منسّق علاج من يلا هيكلمك خلال ٢٤ ساعة.',crMissing:'من فضلك اكتب العلاج المطلوب ورقم واتساب أو إيميل.',"
         "remindNeed:'ضيف تاريخ وصولك الأول، وبعدين اضغط على التذكير تاني.',remindLate:'وصولك بعد أقل من أسبوعين. قدّم على التأشيرة دلوقتي.',remindTitle:'راجع تأشيرة مصر',remindSaved:'التذكير اتحفظ. افتح الملف عشان تضيفه للتقويم.',")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _C_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _C_AR)

# ---------- 17. Last untranslated bits: visa type and "Any time" ----------
rep("const opt={DE:'e-Visa / visa on arrival',GB:'e-Visa / visa on arrival',US:'e-Visa / visa on arrival',IT:'e-Visa / visa on arrival',FR:'e-Visa / visa on arrival',CN:'e-Visa',SA:'Entry rules for GCC residents',IN:'e-Visa',NG:'Visa from embassy'}[n];",
    "const optK={DE:'voa',GB:'voa',US:'voa',IT:'voa',FR:'voa',CN:'ev',SA:'gcc',IN:'ev',NG:'emb'}[n]||'ev';const opt=t('vo_'+optK);")
rep("${opt&&opt.startsWith('e-Visa')?t('visaFee'):opt==='Visa from embassy'?t('visaEmb'):t('visaGcc')}",
    "${optK==='voa'||optK==='ev'?t('visaFee'):optK==='emb'?t('visaEmb'):t('visaGcc')}")
rep("hours:'Any time'", "hours:'24/7'")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s',vo_voa:'e-Visa or visa on arrival',vo_ev:'e-Visa',vo_gcc:'Entry rules for GCC residents',vo_emb:'Visa from the embassy',")
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث',vo_voa:'تأشيرة إلكترونية أو تأشيرة عند الوصول',vo_ev:'تأشيرة إلكترونية',vo_gcc:'قواعد الدخول لمقيمي الخليج',vo_emb:'تأشيرة من السفارة',")

# ---------- 18. Near me, spending tracker, daily forecast and public holidays on My Trip ----------
rep("const conv=", """const distKm=k=>{const c=COORDS[k],p=LIVE.pos;if(!c||!p)return null;const R=6371,toR=x=>x*Math.PI/180,dLa=toR(c[0]-p[0]),dLo=toR(c[1]-p[1]);const a=Math.sin(dLa/2)**2+Math.cos(toR(p[0]))*Math.cos(toR(c[0]))*Math.sin(dLo/2)**2;return 2*R*Math.asin(Math.sqrt(a))};
const tripDate=i=>{if(!S.profile.arrive)return null;const d=new Date(S.profile.arrive+'T12:00');d.setDate(d.getDate()+i);return d.toISOString().slice(0,10)};
const wxIcon=c=>c===0?'☀️':c<=3?'⛅':c<=48?'🌫️':c<=67?'🌧️':c<=82?'🌦️':c>=95?'⛈️':'☁️';
function loadTripData(){if(!S.profile.arrive)return;const ck='yalla-fc',now=Date.now();let c=null;try{c=JSON.parse(localStorage.getItem(ck)||'null')}catch(_){}
 if(c&&now-c.at<3*3600000){LIVE.fc=c.fc}else fetch('https://api.open-meteo.com/v1/forecast?latitude=30.04&longitude=31.24&daily=temperature_2m_max,temperature_2m_min,weather_code&forecast_days=16&timezone=Africa%2FCairo').then(r=>r.json()).then(j=>{const fc={};j.daily.time.forEach((d,i)=>fc[d]=[Math.round(j.daily.temperature_2m_max[i]),Math.round(j.daily.temperature_2m_min[i]),j.daily.weather_code[i]]);LIVE.fc=fc;try{localStorage.setItem(ck,JSON.stringify({at:now,fc}))}catch(_){}if(view.name==='trip')render()}).catch(()=>{});
 const yrs=[...new Set([0,(+S.profile.days||3)-1].map(i=>(tripDate(i)||'').slice(0,4)).filter(Boolean))];LIVE.hol=LIVE.hol||{};
 yrs.forEach(y=>{const hk='yalla-hol-'+y;let h=null;try{h=JSON.parse(localStorage.getItem(hk)||'null')}catch(_){}
  const use=list=>{list.forEach(x=>LIVE.hol[x.date]={en:x.name,ar:x.localName});if(view.name==='trip')render()};
  if(h)use(h);else fetch('https://date.nager.at/api/v3/PublicHolidays/'+y+'/EG').then(r=>r.json()).then(list=>{try{localStorage.setItem(hk,JSON.stringify(list))}catch(_){}use(list)}).catch(()=>{})})}
const conv=""")
# Explore: near me
rep("""<div class="scroll-x" style="margin-top:10px">${['all','sight','food','useful']""",
    """<div class="scroll-x" style="margin-top:10px"><button class="pill ${view.p.near&&LIVE.pos?'on':''}" data-act="nearMe">📍 ${t('nearMe')}</button>${['all','sight','food','useful']""")
rep("(!q||(PLACES[k].en+' '+PLACES[k].ar+' '+L(PLACES[k].area)).toLowerCase().includes(q)));\n return topbar(t('exploreT')",
    "(!q||(PLACES[k].en+' '+PLACES[k].ar+' '+L(PLACES[k].area)).toLowerCase().includes(q)));if(view.p.near&&LIVE.pos)keys.sort((a,b)=>(distKm(a)??1e9)-(distKm(b)??1e9));\n return topbar(t('exploreT')")
rep("""${L(p.area)} · <span class="ltr">${p.hours}</span></div>""",
    """${L(p.area)} · <span class="ltr">${p.hours}</span>${LIVE.pos&&distKm(k)!=null?` · <b class="ltr">${distKm(k)<10?distKm(k).toFixed(1):Math.round(distKm(k))} km</b>${distKm(k)<3?' · '+t('walkMin',{m:Math.max(1,Math.round(distKm(k)*13))}):''}`:''}</div>""")
rep("case 'sendReport':{", """case 'nearMe':{if(view.p.near){view.p.near=0;render();break}if(!navigator.geolocation){toast(t('locDenied'));break}toast(t('loading'));
 navigator.geolocation.getCurrentPosition(p=>{document.querySelectorAll('.toast').forEach(x=>x.remove());LIVE.pos=[p.coords.latitude,p.coords.longitude];view.p.near=1;render()},()=>toast(t('locDenied')),{enableHighAccuracy:false,timeout:10000,maximumAge:300000});break}
 case 'spendAdd':{const a=+((document.getElementById('sp-amt')||{}).value||0);const n=((document.getElementById('sp-note')||{}).value||'').trim().slice(0,60);if(!(a>0)){toast(t('spendAmt'));break}
 S.spend=S.spend||[];S.spend.push({a:Math.round(a),n,d:view.p.day||0,at:Date.now()});save();render();break}
 case 'spendRm':{S.spend=(S.spend||[]).filter(x=>String(x.at)!==d.id);save();render();break}
 case 'sendReport':{""")
# My Trip: day info (date, forecast, holiday) + spending card
rep("""<button class="pill" data-act="shareTrip">${ic('share','currentColor',14)} ${t('shareTrip')}</button></div>""",
    """<button class="pill" data-act="shareTrip">${ic('share','currentColor',14)} ${t('shareTrip')}</button></div>${(()=>{const dt=tripDate(d);if(!dt)return `<div class="xs muted" style="margin-top:10px"><a href="#" data-act="go" data-v="ob1">${t('addDates')}</a></div>`;const f=LIVE.fc&&LIVE.fc[dt],h=LIVE.hol&&LIVE.hol[dt];
 return `<div class="row between small" style="margin-top:10px"><b>${new Date(dt+'T12:00').toLocaleDateString(LOCALE[S.lang]||'en-GB',{weekday:'long',day:'numeric',month:'long'})}</b>${f?`<span class="ltr">${wxIcon(f[2])} ${f[0]}° / ${f[1]}°</span>`:''}</div>${h?`<div class="warn" style="margin-top:8px"><b>${t('holT')}: ${S.lang==='ar'?h.ar:h.en}</b><br>${t('holD')}</div>`:''}`})()}""")
rep("""<button class="btn sec" style="margin-top:16px" data-act="resetItin">${t('reset')}</button></main>`};""",
    """<div class="sec-title">${t('spendT')}</div><div class="card stack" style="gap:10px">${(S.spend||[]).length?(S.spend||[]).slice().reverse().map(x=>`<div class="row between small"><span>${esc(x.n)||'—'} <span class="xs muted">· ${t('day',{n:x.d+1})}</span></span><span class="row" style="gap:6px"><b class="ltr">${egp(x.a)}</b><button class="iconbtn" style="width:30px;height:30px" data-act="spendRm" data-id="${x.at}" aria-label="${t('remove')}">${ic('x','#B91C1C',14)}</button></span></div>`).join('<hr class="s">')+`<hr class="s"><div class="row between"><b>${t('spendTotal')}</b><span style="text-align:end"><b class="ltr">${egp((S.spend||[]).reduce((s,x)=>s+x.a,0))}</b>${conv((S.spend||[]).reduce((s,x)=>s+x.a,0))?`<br><span class="xs muted ltr">${conv((S.spend||[]).reduce((s,x)=>s+x.a,0))}</span>`:''}</span></div>`:`<div class="xs muted">${t('spendNone')}</div>`}
 <div class="row" style="gap:8px"><input id="sp-amt" type="number" inputmode="decimal" min="1" placeholder="EGP" style="width:96px" dir="ltr"><input id="sp-note" placeholder="${t('spendNote')}" style="flex:1"><button class="btn sm" data-act="spendAdd">${t('spendAdd')}</button></div></div>
 <button class="btn sec" style="margin-top:16px" data-act="resetItin">${t('reset')}</button></main>`};""")
rep("window.dispatchEvent(new Event('yalla-app-ready'));", "loadTripData();\nwindow.dispatchEvent(new Event('yalla-app-ready'));")
rep("S.itin=buildPlan(S.profile);save();", "S.itin=buildPlan(S.profile);save();loadTripData();")
_T_EN = ("nearMe:'Near me',walkMin:'{m} min walk',locDenied:'Location is off. Allow location for Yalla in your phone settings.',spendT:'Spending',spendAmt:'Enter the amount in EGP.',spendNote:'What for? e.g. taxi, lunch',spendAdd:'Add',spendTotal:'Total so far',spendNone:'Keep track of what you pay. Everything stays on your phone.',"
         "holT:'Public holiday',holD:'Some sites, banks and offices may close or change hours. Eid dates follow the moon and are announced shortly before.',addDates:'Add your arrival date to see dates, weather and holidays.',")
_T_AR = ("nearMe:'قريب مني',walkMin:'{m} دقيقة مشي',locDenied:'الموقع مقفول. اسمح ليلا بالموقع من إعدادات التليفون.',spendT:'المصاريف',spendAmt:'اكتب المبلغ بالجنيه.',spendNote:'على إيه؟ مثال: تاكسي، غدا',spendAdd:'إضافة',spendTotal:'الإجمالي لحد دلوقتي',spendNone:'تابع اللي بتدفعه. كل حاجة بتفضل على تليفونك.',"
         "holT:'إجازة رسمية',holD:'بعض الأماكن والبنوك والمكاتب ممكن تقفل أو تغيّر مواعيدها. مواعيد الأعياد حسب الهلال وبتتعلن قبلها بفترة قصيرة.',addDates:'ضيف تاريخ وصولك عشان تشوف التواريخ والطقس والإجازات.',")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _T_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _T_AR)

# ---------- 19. Medical ID (phone only), share Yalla with QR, currency converter ----------
# Settings: medical ID + share card
rep("""<label class="f">${t('theme')}""", """<div class="card stack" style="gap:8px"><div class="b small">${t('medT')}</div><div class="xs muted">${t('medD')}</div>
 <select id="md-blood"><option value="">${t('medBlood')}</option>${['A+','A-','B+','B-','AB+','AB-','O+','O-'].map(b=>`<option ${(S.med||{}).blood===b?'selected':''}>${b}</option>`).join('')}</select>
 <input id="md-allergy" placeholder="${t('medAllergy')}" value="${esc((S.med||{}).allergy||'')}" autocomplete="off"><input id="md-cond" placeholder="${t('medCond')}" value="${esc((S.med||{}).cond||'')}" autocomplete="off"></div>
 <div class="card row" style="gap:14px"><img src="icons/qr.png" alt="QR code for Yalla" width="96" height="96" style="border-radius:10px;flex:none"><div class="stack" style="gap:6px;flex:1"><div class="b small">${t('shareApp')}</div><div class="xs muted">${t('shareAppD')}</div><button class="btn sm" data-act="shareApp">${ic('share','#fff',16)} ${t('shareTrip')}</button></div></div>
 <label class="f">${t('theme')}""")
rep("document.addEventListener('change',e=>{if(e.target&&(e.target.id==='em-name'||e.target.id==='em-phone'))",
    "document.addEventListener('change',e=>{if(e.target&&/^md-/.test(e.target.id)){S.med={blood:(document.getElementById('md-blood')||{}).value||'',allergy:((document.getElementById('md-allergy')||{}).value||'').slice(0,120),cond:((document.getElementById('md-cond')||{}).value||'').slice(0,160)};save();toast('✓');return}if(e.target&&(e.target.id==='em-name'||e.target.id==='em-phone'))")
# SOS sheet: show medical ID in Arabic for responders
rep("""<a class="btn" style="background:var(--sos);display:grid;place-items:center;text-decoration:none" href="tel:126">""",
    """${S.med&&(S.med.blood||S.med.allergy||S.med.cond)?`<div class="card small" style="text-align:start;border-color:#F5C8B2"><div class="b" style="color:var(--sos)">${t('medT')} · <span lang="ar" dir="rtl">معلومات طبية</span></div>${S.med.blood?`<div><span lang="ar">فصيلة الدم</span> / ${t('medBlood')}: <b class="ltr">${esc(S.med.blood)}</b></div>`:''}${S.med.allergy?`<div><span lang="ar">حساسية</span> / ${t('medAllergy').replace(/\s*[(（].*$/,'')}: <b>${esc(S.med.allergy)}</b></div>`:''}${S.med.cond?`<div><span lang="ar">أمراض أو أدوية</span> / ${t('medCond')}: <b>${esc(S.med.cond)}</b></div>`:''}</div>`:''}<a class="btn" style="background:var(--sos);display:grid;place-items:center;text-decoration:none" href="tel:126">""")
rep("case 'sendReport':{", """case 'shareApp':{const u='https://tamerrrabee-sketch.github.io/yalla-app/';if(navigator.share)navigator.share({title:'Yalla',text:t('shareAppMsg'),url:u}).catch(()=>{});else if(navigator.clipboard)navigator.clipboard.writeText(u).then(()=>toast(t('copiedLink')));break}
 case 'sendReport':{""")
# Fair price: currency converter
rep("""<main class="stack"><input id="pq" placeholder="${t('searchItem')}\"""", """<main class="stack">${S.currency!=='EGP'?`<div class="card stack" style="gap:8px"><div class="b small">${t('convT')}</div><div class="row" style="gap:8px;align-items:center"><input id="cv-egp" type="number" inputmode="decimal" min="0" value="100" dir="ltr" aria-label="EGP"><span class="b small">EGP</span><span class="muted">⇄</span><input id="cv-cur" type="number" inputmode="decimal" min="0" value="${(100*RATES[S.currency]).toFixed(2)}" dir="ltr" aria-label="${S.currency}"><span class="b small">${S.currency}</span></div><div class="xs muted">${t('convD')}</div></div>`:''}<input id="pq" placeholder="${t('searchItem')}\"""")
rep("document.addEventListener('input',e=>{if(e.target&&e.target.id==='xq')",
    "document.addEventListener('input',e=>{if(e.target&&(e.target.id==='cv-egp'||e.target.id==='cv-cur')){const r=RATES[S.currency]||1,v=+e.target.value||0;if(e.target.id==='cv-egp'){const o=document.getElementById('cv-cur');if(o)o.value=(v*r).toFixed(2)}else{const o=document.getElementById('cv-egp');if(o)o.value=Math.round(v/r)}return}if(e.target&&e.target.id==='xq')")
_M_EN = ("medT:'Medical ID',medD:'Shown on the SOS screen so paramedics can read it. Saved only on this phone, never sent.',medBlood:'Blood type',medAllergy:'Allergies (e.g. penicillin, nuts)',medCond:'Conditions or medicines',"
         "shareApp:'Share Yalla',shareAppD:'Let friends scan this code or send them the link.',shareAppMsg:'Yalla – one trusted app for visiting Egypt:',copiedLink:'Link copied.',convT:'Currency converter',convD:'Live rate. Change your currency in Settings.',")
_M_AR = ("medT:'البطاقة الطبية',medD:'بتظهر في شاشة الطوارئ عشان المسعفين يقروها. محفوظة على التليفون ده بس ومش بتتبعت.',medBlood:'فصيلة الدم',medAllergy:'الحساسية (مثال: بنسلين، مكسرات)',medCond:'أمراض أو أدوية',"
         "shareApp:'شارك يلا',shareAppD:'خلّي صحابك يصوّروا الكود ده أو ابعتلهم اللينك.',shareAppMsg:'يلا – تطبيق واحد موثوق لزيارة مصر:',copiedLink:'اتنسخ اللينك.',convT:'تحويل العملات',convD:'سعر مباشر. غيّر عملتك من الإعدادات.',")
rep("sosHint:'Hold 3s',", "sosHint:'Hold 3s'," + _M_EN)
rep("sosHint:'اضغط ٣ ث',", "sosHint:'اضغط ٣ ث'," + _M_AR)
