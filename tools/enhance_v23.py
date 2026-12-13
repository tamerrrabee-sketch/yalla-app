# Phase 1 (security + honest wording).
# - Start code comes from the server (6 digits, stored only as a hash); the phone shows it, or offers a new one.
# - Sample guides are clearly labelled examples and cannot be booked.
# - SOS says "sent" only after the server has it; otherwise "not sent yet".
# - Removed promises with nothing behind them: 24/7 support, refund within 48 hours, "every driver is ID-checked".
import json as _json23
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T23 = {
 'en': {
  'guidesT': "Guides", 'reviewsN': "reviews",
  'guaranteeD': 'The price is fixed when you book, so there are no extra charges on the day. If something goes wrong, report it in My bookings and our team will review it.',
  'cancelPolicy': 'You can cancel free of charge any time before the tour starts. You’ll get a 6-digit start code to give your guide when you meet.',
  'p1d': 'Our team checks each guide’s licence and ID before they can take bookings.',
  'p3d': 'SOS button, emergency numbers and phrases in your language.',
  'sosSending': 'Sending your SOS…', 'sosSendingD': 'If you are in danger, call the numbers below now. Don’t wait for the app.',
  'sosSent': 'SOS received by Yalla', 'sosSentD': 'Your SOS and location reached the Yalla team. Someone will contact you as soon as they can. If you are in danger, call the numbers below now: they respond faster.',
  'sosQueued': 'SOS not sent yet', 'sosQueuedD': 'There is no connection right now. Your SOS will send by itself when you are back online. If you are in danger, call the numbers below now.',
  'codeWait': 'Your code appears once the booking reaches Yalla.', 'codeNew': 'Get a new code', 'codeRenewed': 'New start code ready. The old one no longer works.',
  'demoBadge': 'Example profile', 'demoNoBook': 'This is an example profile and can’t be booked. Real, checked guides will appear here as they join.',
  'bookFail': 'This booking couldn’t be confirmed. Please choose another guide.'},
 'ar': {
  'guidesT': "المرشدين", 'reviewsN': "تقييم",
  'guaranteeD': 'السعر ثابت وقت الحجز، فمفيش أي رسوم زيادة يوم الخدمة. لو حصلت مشكلة بلّغ عنها من حجوزاتي وفريقنا هيراجعها.',
  'cancelPolicy': 'تقدر تلغي مجانًا في أي وقت قبل بداية الجولة. هتاخد كود بدء من ٦ أرقام تديه للمرشد لما تقابله.',
  'p1d': 'فريقنا بيراجع رخصة وبطاقة كل مرشد قبل ما يقدر ياخد حجوزات.',
  'p3d': 'زر طوارئ وأرقام الطوارئ وجُمل مفيدة بلغتك.',
  'sosSending': 'جاري إرسال الاستغاثة…', 'sosSendingD': 'لو أنت في خطر اتصل بالأرقام دي فورًا. متستناش التطبيق.',
  'sosSent': 'الاستغاثة وصلت ليلا', 'sosSentD': 'استغاثتك وموقعك وصلوا لفريق يلا. حد هيتواصل معاك في أقرب وقت. لو أنت في خطر اتصل بالأرقام دي فورًا: هم أسرع.',
  'sosQueued': 'الاستغاثة لسه ما اتبعتتش', 'sosQueuedD': 'مفيش اتصال دلوقتي. الاستغاثة هتتبعت لوحدها أول ما النت يرجع. لو أنت في خطر اتصل بالأرقام دي فورًا.',
  'codeWait': 'الكود هيظهر أول ما الحجز يوصل ليلا.', 'codeNew': 'اطلب كود جديد', 'codeRenewed': 'الكود الجديد جاهز. القديم مبقاش شغال.',
  'demoBadge': 'ملف تجريبي', 'demoNoBook': 'ده ملف تجريبي ومينفعش يتحجز. المرشدين الحقيقيين اللي اتراجعوا هيظهروا هنا أول ما ينضموا.',
  'bookFail': 'الحجز ده متأكدش. من فضلك اختار مرشد تاني.'},
 'fr': {
  'guidesT': "Guides", 'reviewsN': "avis",
  'guaranteeD': 'Le prix est fixé à la réservation : aucun supplément le jour même. En cas de problème, signalez-le dans Mes réservations et notre équipe l’examinera.',
  'cancelPolicy': 'Annulation gratuite à tout moment avant le début de la visite. Vous recevrez un code de départ à 6 chiffres à donner à votre guide.',
  'p1d': 'Notre équipe vérifie la licence et l’identité de chaque guide avant qu’il puisse recevoir des réservations.',
  'p3d': 'Bouton SOS, numéros d’urgence et phrases dans votre langue.',
  'sosSending': 'Envoi de votre SOS…', 'sosSendingD': 'Si vous êtes en danger, appelez les numéros ci-dessous maintenant. N’attendez pas l’application.',
  'sosSent': 'SOS reçu par Yalla', 'sosSentD': 'Votre SOS et votre position sont parvenus à l’équipe Yalla. Quelqu’un vous contactera dès que possible. En danger, appelez les numéros ci-dessous : ils répondent plus vite.',
  'sosQueued': 'SOS pas encore envoyé', 'sosQueuedD': 'Pas de connexion pour le moment. Votre SOS partira tout seul dès le retour du réseau. En danger, appelez les numéros ci-dessous maintenant.',
  'codeWait': 'Votre code s’affichera quand la réservation sera reçue par Yalla.', 'codeNew': 'Obtenir un nouveau code', 'codeRenewed': 'Nouveau code prêt. L’ancien ne fonctionne plus.',
  'demoBadge': 'Profil d’exemple', 'demoNoBook': 'Ceci est un profil d’exemple, il ne peut pas être réservé. De vrais guides vérifiés apparaîtront ici dès leur arrivée.',
  'bookFail': 'Cette réservation n’a pas pu être confirmée. Choisissez un autre guide.'},
 'de': {
  'guidesT': "Guides", 'reviewsN': "Bewertungen",
  'guaranteeD': 'Der Preis steht bei der Buchung fest, am Tag selbst gibt es keine Zusatzkosten. Wenn etwas schiefgeht, melde es unter Meine Buchungen und unser Team prüft es.',
  'cancelPolicy': 'Kostenlos stornierbar jederzeit vor Beginn der Tour. Du bekommst einen 6-stelligen Startcode für deinen Guide beim Treffen.',
  'p1d': 'Unser Team prüft Lizenz und Ausweis jedes Guides, bevor er Buchungen annehmen kann.',
  'p3d': 'SOS-Taste, Notrufnummern und Sätze in deiner Sprache.',
  'sosSending': 'SOS wird gesendet…', 'sosSendingD': 'Wenn du in Gefahr bist, ruf jetzt die Nummern unten an. Warte nicht auf die App.',
  'sosSent': 'SOS bei Yalla angekommen', 'sosSentD': 'Dein SOS und Standort haben das Yalla-Team erreicht. Jemand meldet sich so bald wie möglich. In Gefahr ruf die Nummern unten an: Sie sind schneller.',
  'sosQueued': 'SOS noch nicht gesendet', 'sosQueuedD': 'Gerade keine Verbindung. Dein SOS wird automatisch gesendet, sobald du wieder online bist. In Gefahr ruf jetzt die Nummern unten an.',
  'codeWait': 'Dein Code erscheint, sobald die Buchung bei Yalla angekommen ist.', 'codeNew': 'Neuen Code holen', 'codeRenewed': 'Neuer Startcode bereit. Der alte gilt nicht mehr.',
  'demoBadge': 'Beispielprofil', 'demoNoBook': 'Das ist ein Beispielprofil und kann nicht gebucht werden. Echte, geprüfte Guides erscheinen hier, sobald sie dabei sind.',
  'bookFail': 'Diese Buchung konnte nicht bestätigt werden. Bitte wähle einen anderen Guide.'},
 'ru': {
  'guidesT': "Гиды", 'reviewsN': "отзывов",
  'guaranteeD': 'Цена фиксируется при бронировании, в день услуги доплат нет. Если что-то пошло не так, сообщите в разделе «Мои брони», и наша команда разберётся.',
  'cancelPolicy': 'Бесплатная отмена в любой момент до начала экскурсии. Вы получите 6-значный стартовый код для гида при встрече.',
  'p1d': 'Наша команда проверяет лицензию и документы каждого гида, прежде чем он сможет принимать брони.',
  'p3d': 'Кнопка SOS, экстренные номера и фразы на вашем языке.',
  'sosSending': 'Отправляем SOS…', 'sosSendingD': 'Если вы в опасности, звоните по номерам ниже прямо сейчас. Не ждите приложение.',
  'sosSent': 'Yalla получила SOS', 'sosSentD': 'Ваш SOS и местоположение дошли до команды Yalla. С вами свяжутся как можно скорее. В опасности звоните по номерам ниже: они ответят быстрее.',
  'sosQueued': 'SOS ещё не отправлен', 'sosQueuedD': 'Сейчас нет связи. SOS отправится сам, когда появится интернет. В опасности звоните по номерам ниже прямо сейчас.',
  'codeWait': 'Код появится, когда бронь дойдёт до Yalla.', 'codeNew': 'Получить новый код', 'codeRenewed': 'Новый код готов. Старый больше не действует.',
  'demoBadge': 'Пример профиля', 'demoNoBook': 'Это пример профиля, его нельзя забронировать. Настоящие проверенные гиды появятся здесь по мере подключения.',
  'bookFail': 'Не удалось подтвердить бронь. Выберите другого гида.'},
 'zh': {
  'guidesT': "导游", 'reviewsN': "条评价",
  'guaranteeD': '价格在预订时即已固定，当天不会额外收费。如遇问题，请在“我的预订”中反馈，我们的团队会处理。',
  'cancelPolicy': '行程开始前可随时免费取消。您会收到一个6位数开始码，见面时交给导游。',
  'p1d': '每位导游在接受预订前，我们的团队都会核查其执照和身份证件。',
  'p3d': 'SOS按钮、紧急电话和您语言的常用语。',
  'sosSending': '正在发送SOS…', 'sosSendingD': '如果您处于危险中，请立即拨打下方电话，不要等待应用。',
  'sosSent': 'Yalla已收到SOS', 'sosSentD': '您的SOS和位置已送达Yalla团队，我们会尽快联系您。如有危险，请立即拨打下方电话，他们响应更快。',
  'sosQueued': 'SOS尚未发送', 'sosQueuedD': '当前没有网络。恢复联网后SOS会自动发送。如有危险，请立即拨打下方电话。',
  'codeWait': '预订送达Yalla后将显示您的开始码。', 'codeNew': '获取新开始码', 'codeRenewed': '新的开始码已就绪，旧码已失效。',
  'demoBadge': '示例资料', 'demoNoBook': '这是示例资料，无法预订。经过核查的真实导游加入后会显示在这里。',
  'bookFail': '此预订未能确认，请选择其他导游。'},
}
rep1("\nfunction t(k,v){let s=(T3[", ";const T23=" + _json23.dumps(_T23, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T23).forEach(l=>Object.assign(T3[l],T23[l]));\nfunction t(k,v){let s=(T3[")

# start code: from the server for guide bookings; local code only for features that never reach a provider
rep1("function addBooking(b){b.id='b'+Date.now();b.code=newCode();",
     "function codeOf(b){return b.code?esc(b.code):(b.cloudId&&['confirmed','accepted'].includes(b.status)?`<button class=\"pill\" data-act=\"renewCode\" data-id=\"${b.id}\">${t('codeNew')}</button>`:`<span class=\"xs muted\" style=\"letter-spacing:0;font-weight:400\">${t('codeWait')}</span>`)}\n"
     "function addBooking(b){b.id='b'+Date.now();b.code=(window.YC&&YC.enabled&&b.pid)?'':newCode();")
assert s.count('${b.code}') == 3, s.count('${b.code}')
s = s.replace('${b.code}', '${codeOf(b)}')
rep1("case 'gf':view.p.fem=!view.p.fem;render();break;",
     "case 'gf':view.p.fem=!view.p.fem;render();break;\n"
     "  case 'renewCode':{const b=S.bookings.find(x=>x.id===d.id);if(!b||!window.YC||!YC.renewCode)break;YC.renewCode(b).then(c=>{if(c){b.code=c;save();render();toast(t('codeRenewed'))}else toast(t('offline'))});break}")

# example guides: labelled, no rating shown, not bookable
for _g in ('mona', 'salma', 'ahmed', 'hassan', 'youssef'):
    rep1("{id:'%s',name:" % _g, "{id:'%s',demo:true,name:" % _g)
rep1("case 'bookGuide':{const g=GUIDES.find(x=>x.id===d.id);",
     "case 'bookGuide':{const g=GUIDES.find(x=>x.id===d.id);if(!g||g.demo){toast(t('demoNoBook'));break}")
rep1("<div class=\"xs\">★ ${g.rating} · ${g.langs.join(', ')}",
     "<div class=\"xs\">${g.demo?`<span class=\"tag demo\">${t('demoBadge')}</span> `:`★ ${g.rating} · `}${g.langs.join(', ')}")

# SOS: honest delivery state
rep1("function openSOS(){if(window.YC)YC.sendSOS(S.bookings.length?S.bookings[S.bookings.length-1]:null);",
     "function openSOS(){const sp=(window.YC&&YC.enabled)?YC.sendSOS(S.bookings.length?S.bookings[S.bookings.length-1]:null):Promise.resolve(false);")
rep1("""<h2 class="h-display" style="margin:4px 0 0">${t('sosSent')}</h2><div class="small muted" style="line-height:1.5">${t('sosSentD')}</div>""",
     """<h2 class="h-display" style="margin:4px 0 0" id="sos-h" aria-live="assertive">${t('sosSending')}</h2><div class="small muted" style="line-height:1.5" id="sos-d">${t('sosSendingD')}</div>""")
_i = s.index('id="sos-h"'); _j = s.index('`;', _i)
s = s[:_j + 2] + "sp.then(ok=>{const h=o.querySelector('#sos-h'),dd=o.querySelector('#sos-d');if(h)h.textContent=t(ok?'sosSent':'sosQueued');if(dd)dd.textContent=t(ok?'sosSentD':'sosQueuedD')});" + s[_j + 2:]
rep1("window.YallaApp={render:()=>render(),save:()=>save(),state:()=>S,toast,", "window.YallaApp={render:()=>render(),save:()=>save(),state:()=>S,toast,t:(k,v)=>t(k,v),")
# example guides: no "verified" shield, no ratings, no sample reviews, no booking button
rep1("${S.lang==='ar'?g.ar:g.name}${ic('shield','#0E6E6B',16)}", "${S.lang==='ar'?g.ar:g.name}${g.demo?'':ic('shield','#0E6E6B',16)}")
rep1("""<div class="gav">${nm[0]}<span class="gok">${ic('shield','#fff',14)}</span></div>""", """<div class="gav">${nm[0]}${g.demo?'':`<span class="gok">${ic('shield','#fff',14)}</span>`}</div>""")
rep1("""<div><b class="ltr">★ ${g.rating}</b><span>${g.n} · ${t('sampleRating')}</span></div>""",
     """${g.demo?`<div><b>—</b><span>${t('demoBadge')}</span></div>`:`<div><b class="ltr">★ ${g.n?g.rating:'—'}</b><span>${g.n} ${t('reviewsN')}</span></div>`}""")
rep1("""<div class="card"><div class="b">${t('reviewsSample')}</div><div class="small muted" style="margin-top:6px;line-height:1.5">${t('revQuotes')} <span class="tag demo">${t('demo')}</span></div></div>""",
     """${g.demo?`<div class="card small muted" style="line-height:1.5">${t('demoNoBook')}</div>`:''}""")
rep1("""<button class="btn gold gbook" data-act="bookGuide" data-id="${g.id}">${t('book')} · ${egp(g.price)}</button>""",
     """${g.demo?'':`<button class="btn gold gbook" data-act="bookGuide" data-id="${g.id}">${t('book')} · ${egp(g.price)}</button>`}""")
# SOS: never stay on "Sending…" — after 12 s without the server, say it is not sent yet
rep1("YC.sendSOS(S.bookings.length?S.bookings[S.bookings.length-1]:null):Promise.resolve(false);",
     "Promise.race([YC.sendSOS(S.bookings.length?S.bookings[S.bookings.length-1]:null),new Promise(r=>setTimeout(()=>r(false),12000))]):Promise.resolve(false);")
