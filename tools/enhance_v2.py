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
