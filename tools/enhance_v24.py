# Phase 2 (iteration 40): calm design layer.
# One set of tokens (colour, type, space, radius, elevation); gradients only as photo scrims;
# no endless decorative animation (SOS pulse, spinners and loading shimmer stay); blur only on the top bar,
# bottom bar and toasts; flat brand surfaces; a 3-step indicator in the booking journey.
import json as _json24
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T24 = {
 'en': {'faqs': [["Is the price really final?", "Yes. The price is set by Yalla when you book and the guide may not ask for more. If they do, don't pay extra and report it in My bookings; our team will follow up with the guide."], ["What if my guide doesn't come?", "Report it in My bookings. You haven't paid anything yet, because you pay the guide only when you meet."], ["Can I choose a female guide?", "Yes. Use the “Female guide” filter."]], 'termsL': "Yalla is free for visitors. It connects you with independent guides; our team checks each guide's licence and ID before they can take bookings. Profiles marked “Example profile” are samples and cannot be booked.|The price you see is fixed and set by Yalla when you book. You pay the guide only that amount when you meet; online payment is not available yet.|You can cancel free of charge any time before the service starts.|Start a service only by giving your guide your 6-digit start code. If you lose it, get a new one in My bookings.|Report any problem in My bookings and our team will review it. Because you pay the guide directly, Yalla cannot promise refunds yet.|Yalla is not an emergency service. In an emergency call 122 (police), 123 (ambulance) or 126 (tourist police).|Use SOS only for real emergencies.|How we handle your data is explained on the Privacy page.", 'bkHow1': "Pick a guide our team has checked", 'bkHow3': "Give your 6-digit start code only when the service starts", 'stepDetails': 'Details', 'stepConfirm': 'Confirm', 'stepCode': 'Start code', 'stepsLabel': 'Booking steps'},
 'ar': {'faqs': [["هل السعر نهائي فعلًا؟", "أيوه. يلا بتحدد السعر وقت الحجز والمرشد مينفعش يطلب أكتر. لو طلب، متدفعش زيادة وبلّغ من حجوزاتي وفريقنا هيتابع مع المرشد."], ["لو المرشد ماجاش؟", "بلّغ من حجوزاتي. إنت لسه مدفعتش حاجة، لأنك بتدفع للمرشد لما تقابله بس."], ["أقدر أختار مرشدة؟", "أيوه. استخدم فلتر «مرشدة»."]], 'termsL': "يلا مجاني للزوار. بيوصّلك بمرشدين مستقلين، وفريقنا بيراجع رخصة وبطاقة كل مرشد قبل ما ياخد حجوزات. الملفات المكتوب عليها «ملف تجريبي» أمثلة ومينفعش تتحجز.|السعر اللي بتشوفه ثابت ويلا هي اللي بتحدده وقت الحجز. بتدفع للمرشد المبلغ ده بس لما تقابله؛ الدفع أونلاين لسه مش متاح.|تقدر تلغي مجانًا في أي وقت قبل ما الخدمة تبدأ.|ابدأ الخدمة بس لما تدّي المرشد كود البدء (٦ أرقام). لو ضاع منك اطلب كود جديد من حجوزاتي.|بلّغ عن أي مشكلة من حجوزاتي وفريقنا هيراجعها. علشان بتدفع للمرشد مباشرة، يلا مش بتقدر تضمن استرداد فلوس دلوقتي.|يلا مش خدمة طوارئ. في الطوارئ اتصل بـ ١٢٢ (الشرطة) أو ١٢٣ (الإسعاف) أو ١٢٦ (شرطة السياحة).|استخدم زر الطوارئ للطوارئ الحقيقية بس.|طريقة تعاملنا مع بياناتك موجودة في صفحة الخصوصية.", 'bkHow1': "اختار مرشد فريقنا راجع بياناته", 'bkHow3': "ادّي كود البدء (٦ أرقام) بس لما الخدمة تبدأ", 'stepDetails': 'التفاصيل', 'stepConfirm': 'التأكيد', 'stepCode': 'كود البدء', 'stepsLabel': 'خطوات الحجز'},
 'fr': {'faqs': [["Le prix est-il vraiment définitif ?", "Oui. Le prix est fixé par Yalla à la réservation et le guide ne peut pas demander plus. S'il le fait, ne payez pas de supplément et signalez-le dans Mes réservations ; notre équipe fera le suivi avec le guide."], ["Et si mon guide ne vient pas ?", "Signalez-le dans Mes réservations. Vous n'avez encore rien payé, car vous payez le guide seulement lors de la rencontre."], ["Puis-je choisir une guide femme ?", "Oui. Utilisez le filtre « Guide femme »."]], 'termsL': "Yalla est gratuit pour les visiteurs. L'application vous met en relation avec des guides indépendants ; notre équipe vérifie la licence et l'identité de chaque guide avant qu'il puisse recevoir des réservations. Les profils marqués « Profil d'exemple » ne peuvent pas être réservés.|Le prix affiché est fixe et défini par Yalla au moment de la réservation. Vous payez au guide uniquement ce montant lors de la rencontre ; le paiement en ligne n'est pas encore disponible.|Vous pouvez annuler gratuitement à tout moment avant le début du service.|Ne commencez le service qu'en donnant votre code de départ à 6 chiffres au guide. Si vous le perdez, obtenez-en un nouveau dans Mes réservations.|Signalez tout problème dans Mes réservations, notre équipe l'examinera. Comme vous payez le guide directement, Yalla ne peut pas encore garantir de remboursement.|Yalla n'est pas un service d'urgence. En cas d'urgence, appelez le 122 (police), le 123 (ambulance) ou le 126 (police touristique).|Utilisez le SOS uniquement pour de vraies urgences.|Le traitement de vos données est expliqué sur la page Confidentialité.", 'bkHow1': "Choisissez un guide vérifié par notre équipe", 'bkHow3': "Donnez votre code de départ à 6 chiffres seulement au début du service", 'stepDetails': 'Détails', 'stepConfirm': 'Confirmation', 'stepCode': 'Code de départ', 'stepsLabel': 'Étapes de réservation'},
 'de': {'faqs': [["Ist der Preis wirklich endgültig?", "Ja. Den Preis legt Yalla bei der Buchung fest, und der Guide darf nicht mehr verlangen. Falls doch, zahle nichts extra und melde es unter Meine Buchungen; unser Team klärt es mit dem Guide."], ["Was, wenn mein Guide nicht kommt?", "Melde es unter Meine Buchungen. Du hast noch nichts bezahlt, da du den Guide erst beim Treffen bezahlst."], ["Kann ich eine Frau als Guide wählen?", "Ja. Nutze den Filter „Weibliche Guide“."]], 'termsL': "Yalla ist für Besucher kostenlos. Die App verbindet dich mit unabhängigen Guides; unser Team prüft Lizenz und Ausweis jedes Guides, bevor er Buchungen annehmen kann. Profile mit „Beispielprofil“ sind Beispiele und nicht buchbar.|Der angezeigte Preis ist fest und wird bei der Buchung von Yalla festgelegt. Du zahlst dem Guide beim Treffen nur diesen Betrag; Online-Zahlung gibt es noch nicht.|Du kannst jederzeit vor Beginn der Leistung kostenlos stornieren.|Starte eine Leistung nur, indem du dem Guide deinen 6-stelligen Startcode gibst. Wenn du ihn verlierst, hol dir unter Meine Buchungen einen neuen.|Melde jedes Problem unter Meine Buchungen, unser Team prüft es. Da du den Guide direkt bezahlst, kann Yalla noch keine Erstattung zusagen.|Yalla ist kein Notdienst. Im Notfall 122 (Polizei), 123 (Rettung) oder 126 (Touristenpolizei) anrufen.|SOS nur bei echten Notfällen benutzen.|Wie wir mit deinen Daten umgehen, steht auf der Seite Datenschutz.", 'bkHow1': "Wähle einen von unserem Team geprüften Guide", 'bkHow3': "Gib deinen 6-stelligen Startcode erst bei Leistungsbeginn", 'stepDetails': 'Details', 'stepConfirm': 'Bestätigen', 'stepCode': 'Startcode', 'stepsLabel': 'Buchungsschritte'},
 'ru': {'faqs': [["Цена действительно окончательная?", "Да. Цену устанавливает Yalla при бронировании, и гид не может просить больше. Если он это делает, не доплачивайте и сообщите в разделе «Мои брони»; наша команда разберётся с гидом."], ["А если гид не пришёл?", "Сообщите об этом в разделе «Мои брони». Вы ещё ничего не заплатили: вы платите гиду только при встрече."], ["Можно выбрать женщину-гида?", "Да. Используйте фильтр «Гид-женщина»."]], 'termsL': "Yalla бесплатна для путешественников. Приложение связывает вас с независимыми гидами; наша команда проверяет лицензию и документы каждого гида, прежде чем он сможет принимать брони. Профили с пометкой «Пример профиля» забронировать нельзя.|Цена фиксированная, её устанавливает Yalla при бронировании. Вы платите гиду только эту сумму при встрече; онлайн-оплата пока недоступна.|Отменить бесплатно можно в любой момент до начала услуги.|Начинайте услугу, только сообщив гиду 6-значный стартовый код. Если вы его потеряли, получите новый в разделе «Мои брони».|Сообщайте о любой проблеме в разделе «Мои брони», наша команда её рассмотрит. Поскольку вы платите гиду напрямую, Yalla пока не может гарантировать возврат денег.|Yalla — не экстренная служба. В экстренной ситуации звоните 122 (полиция), 123 (скорая) или 126 (туристическая полиция).|Используйте SOS только в настоящих экстренных случаях.|Как мы обращаемся с вашими данными, описано на странице «Конфиденциальность».", 'bkHow1': "Выберите гида, проверенного нашей командой", 'bkHow3': "Сообщайте 6-значный стартовый код только в начале услуги", 'stepDetails': 'Детали', 'stepConfirm': 'Подтверждение', 'stepCode': 'Стартовый код', 'stepsLabel': 'Шаги бронирования'},
 'zh': {'faqs': [["价格真的是最终价吗？", "是的。价格在预订时由 Yalla 确定，导游不得多收。如果对方要求加价，请不要多付，并在“我的预订”中反馈，我们的团队会与导游跟进。"], ["如果导游没来怎么办？", "请在“我的预订”中反馈。您还没有付款，因为只在见面时才向导游付款。"], ["可以选择女导游吗？", "可以。请使用“女导游”筛选。"]], 'termsL': "Yalla 对游客免费，为您连接独立导游；每位导游在接受预订前，我们的团队都会核查其执照和身份证件。标有“示例资料”的资料仅为示例，无法预订。|您看到的价格是固定的，由 Yalla 在预订时确定。见面时只需向导游支付该金额；目前尚不支持在线支付。|服务开始前可随时免费取消。|只有在把6位数开始码交给导游后才开始服务。如果丢失，可在“我的预订”中获取新码。|如有任何问题，请在“我的预订”中反馈，我们的团队会处理。由于您直接向导游付款，Yalla 目前无法承诺退款。|Yalla 不是紧急服务。紧急情况请拨打122（警察）、123（救护车）或126（旅游警察）。|请仅在真正紧急时使用 SOS。|我们如何处理您的数据，请见“隐私”页面。", 'bkHow1': "选择经我们团队核查的导游", 'bkHow3': "服务开始时再提供6位开始码", 'stepDetails': '详情', 'stepConfirm': '确认', 'stepCode': '开始码', 'stepsLabel': '预订步骤'},
}
rep1("\nfunction t(k,v){let s=(T3[", ";const T24=" + _json24.dumps(_T24, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T24).forEach(l=>Object.assign(T3[l],T24[l]));\nfunction t(k,v){let s=(T3[")

# booking journey: step indicator (1 details, 2 confirm, 3 start code)
rep1("function codeOf(b){", "function steps(n){return `<ol class=\"bsteps\" aria-label=\"${t('stepsLabel')}\">${['stepDetails','stepConfirm','stepCode'].map((k,i)=>`<li class=\"${i<n?'done':''}${i===n?' now':''}\"${i===n?' aria-current=\"step\"':''}><span>${i<n?'✓':i+1}</span>${t(k)}</li>`).join('')}</ol>`}\nfunction codeOf(b){")
rep1("return topbar(t('checkoutT'))+`<main class=\"stack\">", "return topbar(t('checkoutT'))+`<main class=\"stack\">${steps(1)}")
rep1("return topbar(t('confirmed'),{noBack:true})+`<main class=\"stack\" style=\"text-align:center\">", "return topbar(t('confirmed'),{noBack:true})+`<main class=\"stack\" style=\"text-align:center\">${steps(2)}")

CSS40 = r"""
/* ================= Phase 2 · iteration 40 · calm design layer ================= */
:root{
  --teal:#0B4F4A;--teal-d:#073833;--teal-l:#E4EFEC;--ink:#0E1A2B;--muted:#55606B;--sand:#F6F1E8;--line:#E4DCCD;
  --gold:#86660F;--gold-l:#F7EED7;
  --fs-display:clamp(28px,6vw,40px);--fs-h1:clamp(22px,4.6vw,30px);--fs-h2:19px;--fs-body:16px;--fs-small:14px;--fs-cap:12px;
  --sp1:4px;--sp2:8px;--sp3:12px;--sp4:16px;--sp5:24px;--sp6:32px;--sp7:48px;
  --rad-s:10px;--rad-m:16px;--rad-l:22px;--r:16px;
  --sh1:0 1px 2px rgba(14,26,43,.06);--sh2:0 4px 16px rgba(14,26,43,.08);--sh3:0 12px 32px rgba(14,26,43,.14);
  --grad:var(--teal);--gold-g:var(--gold);
  --surf:#0B4F4A;
  --scrim:linear-gradient(180deg,rgba(7,20,28,0) 35%,rgba(7,20,28,.72) 100%);
}
body{font-size:var(--fs-body);line-height:1.5}
.small{font-size:var(--fs-small)!important}.xs{font-size:var(--fs-cap)!important}
.h-display{font-size:var(--fs-h1);letter-spacing:-.01em;line-height:1.2}
.sec-title{font-size:var(--fs-h2)!important;letter-spacing:0}

/* motion: entrance animations play once; nothing loops except SOS, spinners and loading shimmer */
*,*::before,*::after{animation-iteration-count:1!important}
.spinner,.skel,.sosi span,#sos::before,#sos::after,.hxmic.on{animation-iteration-count:infinite!important}
.hx .stars,.hx .dust,.orbit,.spglow,.splash::before{display:none!important}
.confetti,.cfx{display:none!important}

/* blur only on the top bar, bottom bar and toasts */
.hxchip,.glass,.btn.ghost,.wcard,.spi,.pcov{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.hxchip,.glass,.spi,.pcov{background:rgba(7,20,28,.55)!important}
.wcard{background:rgba(7,20,28,.58)!important;border:1px solid rgba(255,255,255,.18)!important}

/* surfaces: flat brand colour instead of gradients; photos keep one readability scrim */
.hxg,.sky-night .hxg,.sky-dusk .hxg,.sky-dawn .hxg,.wel .hxg,.trh .hxg{background:var(--scrim)!important}
.sunc,.wk,.fx,.nowc,.profh,.spcta,.sphero,.sphero.done,.pphero,.ghero,.cvh,.tsearch,.info,.sosc,.emap,.prb,.bgprog,
body[data-view=quiz] main>.card,body[data-view=bookings] main>.card,.bkempty .tkt{background-image:none!important}
.sunc,.wk,.fx,.spcta,.sphero,.pphero,.ghero,.profh,.cvh,body[data-view=quiz] main>.card{background-color:var(--surf)!important}
.nowc,.info,.prb,.emap{background-color:#fff!important}
.tsearch,.bgprog{background-color:var(--surf)!important}
.bkempty .tkt{background-color:var(--gold)!important}
.sosc{background-color:var(--sos)!important;box-shadow:var(--sh2)!important}
.sunc::after,.emap::before,.pgrad{background:none!important}
/* (photo banners on setup and tool screens are kept: they are photos, not decoration) */
html.dark .nowc,html.dark .info,html.dark .prb,html.dark .emap{background-color:#16242D!important}
/* quick actions: one calm style instead of a different gradient per icon */
body[data-view=home] .grid3 .qa svg,.tgrid .qa svg,body[data-view=guides] .list-item .avatar{background:var(--teal-l)!important;color:var(--teal)!important}
body[data-view=guides] .list-item .avatar{color:var(--teal-d)!important}
html.dark body[data-view=home] .grid3 .qa svg,html.dark .tgrid .qa svg,html.dark body[data-view=guides] .list-item .avatar{background:#1E3A3A!important;color:#CDEBE5!important}

/* components */
.card,.list-item,.pcard,.dcard{border-radius:var(--rad-m)!important;box-shadow:var(--sh1)!important;border:1px solid var(--line)}
.card:hover,.list-item:hover,.pcard:hover,.dcard:hover{box-shadow:var(--sh2)!important}
.btn{border-radius:14px!important;box-shadow:none!important;font-weight:650;letter-spacing:0}
.btn:not(.sec):not(.ghost):not(.bad):not(.gold):not(.dark){background:var(--surf)!important;color:#fff!important}
.btn.gold,.gbook,.pcbtn{color:#fff!important}
html.dark{--surf:#0F5A53}
.btn.gold,.gbook{background:var(--gold)!important;color:#fff!important}
.btn.sec{background:#fff!important;color:var(--teal)!important;border:1.5px solid var(--teal)!important}
html.dark .btn.sec{background:transparent!important;color:#CDEBE5!important;border-color:#5FA79E!important}
.pill{border-radius:999px!important}
.btn.dark{background:#0E1A2B!important;color:#fff!important}
html.dark body[data-view=ecard] .row.between b{color:#FF8A5B!important}
html.dark .btn.dark{background:#03080C!important;color:#fff!important;border:1px solid #2A3B45!important}
input,select,textarea{border-radius:var(--rad-s)!important}
.overlay .sheet{border-radius:var(--rad-l) var(--rad-l) 0 0!important}
.tag{border-radius:999px}

/* booking steps */
.bsteps{list-style:none;margin:0 0 var(--sp1);padding:0;display:flex;gap:var(--sp2);justify-content:space-between;counter-reset:none}
.bsteps li{flex:1;display:flex;align-items:center;gap:var(--sp2);font-size:var(--fs-cap);font-weight:600;color:var(--muted);padding-top:var(--sp2);border-top:3px solid var(--line)}
.bsteps li span{width:22px;height:22px;flex:none;border-radius:50%;display:grid;place-items:center;font-size:12px;background:var(--line);color:var(--ink)}
.bsteps li.done{border-top-color:var(--teal);color:var(--teal)}.bsteps li.done span{background:var(--teal);color:#fff}
.bsteps li.now{border-top-color:var(--gold);color:var(--ink)}.bsteps li.now span{background:var(--gold);color:#fff}
html.dark .bsteps li{color:#AFC0C8;border-top-color:#2A3B45}html.dark .bsteps li span{background:#2A3B45;color:#E6EEF1}
html.dark .bsteps li.done{color:#9FD8CE;border-top-color:#5FA79E}html.dark .bsteps li.now{color:#fff}
body[data-view=confirmed] .bsteps{text-align:start}

/* desktop: wider reading column, calmer spacing */
@media(min-width:1024px){main.stack{gap:var(--sp5)}.h-display{font-size:var(--fs-display)}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS40 + s[_si:]
# checkout fields get accessible names (were unlabelled)
rep1('<input type="datetime-local" id="c-when" min="${minWhen()}"', '<input type="datetime-local" id="c-when" aria-label="${t(\'when\')}" min="${minWhen()}"')
rep1('<select id="c-ppl" style="width:90px;height:40px">', '<select id="c-ppl" aria-label="${t(\'people\')}" style="width:90px;height:40px">')
# welcome logo: the real full-colour logo on a white card (was forced to flat white, which hid the gold wave and pyramids)
_si = s.rindex('</style>')
s = s[:_si] + """
.wlogo,html.dark .wlogo{filter:none!important;width:200px;max-width:62%;background:#fff;padding:14px 20px 12px;border-radius:22px;box-shadow:0 10px 30px rgba(7,20,28,.28);box-sizing:border-box}
.welc .hxk{margin-top:14px}
""" + s[_si:]
# arrow follows reading direction (Arabic: ←)
rep1("""data-v="ob1">${t('getStarted')} →</button>""", """data-v="ob1">${t('getStarted')} ${S.lang==='ar'?'←':'→'}</button>""")
