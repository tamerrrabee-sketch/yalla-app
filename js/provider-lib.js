// Provider app (provider.html): texts in the app's 6 languages and Egypt-time helpers.
// Plain ES module, no build step; unit-tested in web/test/provider.test.ts.
export const LANGS = ['en', 'ar', 'fr', 'de', 'ru', 'zh'];
export const LANG_NAMES = { en: 'English', ar: 'العربية', fr: 'Français', de: 'Deutsch', ru: 'Русский', zh: '中文' };
export const LOCALES = { en: 'en-GB', ar: 'ar-EG', fr: 'fr-FR', de: 'de-DE', ru: 'ru-RU', zh: 'zh-CN' };
export const TZ = 'Africa/Cairo';

// [en, ar, fr, de, ru, zh]
export const TX = {
  ttl: ['Provider app', 'تطبيق مقدّمي الخدمة', 'Espace prestataires', 'Anbieter-App', 'Приложение для партнёров', '服务商应用'],
  out: ['Sign out', 'خروج', 'Se déconnecter', 'Abmelden', 'Выйти', '退出登录'],
  langL: ['Language', 'اللغة', 'Langue', 'Sprache', 'Язык', '语言'],
  signIn: ['Sign in', 'تسجيل الدخول', 'Se connecter', 'Anmelden', 'Войти', '登录'],
  signD: ['For guides, drivers and partners listed on Yalla. Use the email the Yalla team linked to your profile.',
    'للمرشدين والسواقين والشركاء المسجلين في يلا. استخدم الإيميل اللي فريق يلا ربطه بحسابك.',
    'Pour les guides, chauffeurs et partenaires présents sur Yalla. Utilisez l’e-mail que l’équipe Yalla a lié à votre profil.',
    'Für Guides, Fahrer und Partner auf Yalla. Verwenden Sie die E-Mail, die das Yalla-Team mit Ihrem Profil verknüpft hat.',
    'Для гидов, водителей и партнёров Yalla. Используйте e-mail, который команда Yalla привязала к вашему профилю.',
    '适用于在 Yalla 上架的导游、司机和合作伙伴。请使用 Yalla 团队与您资料关联的邮箱。'],
  email: ['Email', 'الإيميل', 'E-mail', 'E-Mail', 'E-mail', '邮箱'],
  pw: ['Password', 'كلمة السر', 'Mot de passe', 'Passwort', 'Пароль', '密码'],
  checking: ['Checking…', 'بنراجع…', 'Vérification…', 'Wird geprüft…', 'Проверяем…', '正在验证…'],
  forgot: ['Forgot password?', 'نسيت كلمة السر؟', 'Mot de passe oublié ?', 'Passwort vergessen?', 'Забыли пароль?', '忘记密码？'],
  resetSent: ['If this email has an account, a reset link is on its way.', 'لو الإيميل ده عليه حساب، هيوصلك لينك تغيير كلمة السر.',
    'Si cet e-mail a un compte, un lien de réinitialisation est en route.', 'Falls diese E-Mail ein Konto hat, ist ein Link zum Zurücksetzen unterwegs.',
    'Если у этого e-mail есть аккаунт, ссылка для сброса уже отправлена.', '如果该邮箱已有账户，重置链接已发出。'],
  newAcc: ['No account yet? Create one in the Yalla app (Settings → Account) with the same email, then come back.',
    'معندكش حساب؟ اعمل حساب من تطبيق يلا (الإعدادات ← الحساب) بنفس الإيميل وارجع هنا.',
    'Pas encore de compte ? Créez-en un dans l’app Yalla (Réglages → Compte) avec le même e-mail, puis revenez.',
    'Noch kein Konto? Legen Sie in der Yalla-App (Einstellungen → Konto) eines mit derselben E-Mail an und kommen Sie zurück.',
    'Нет аккаунта? Создайте его в приложении Yalla (Настройки → Аккаунт) с тем же e-mail и вернитесь сюда.',
    '还没有账户？请在 Yalla 应用（设置 → 账户）用同一邮箱创建，然后回到这里。'],
  notLinked: ['This email is not linked to a provider yet. Send it to the Yalla team.', 'الإيميل ده لسه مش مربوط بمقدّم خدمة. ابعته لفريق يلا.',
    'Cet e-mail n’est pas encore lié à un prestataire. Envoyez-le à l’équipe Yalla.', 'Diese E-Mail ist noch keinem Anbieter zugeordnet. Senden Sie sie an das Yalla-Team.',
    'Этот e-mail ещё не привязан к партнёру. Отправьте его команде Yalla.', '该邮箱尚未关联服务商。请发送给 Yalla 团队。'],
  // sections
  s_req: ['Requests', 'الطلبات', 'Demandes', 'Anfragen', 'Заявки', '预订请求'],
  s_svc: ['Services & prices', 'الخدمات والأسعار', 'Services et prix', 'Leistungen & Preise', 'Услуги и цены', '服务与价格'],
  s_slot: ['Free times', 'المواعيد المتاحة', 'Créneaux libres', 'Freie Zeiten', 'Свободное время', '可预约时间'],
  t_new: ['New requests', 'طلبات جديدة', 'Nouvelles demandes', 'Neue Anfragen', 'Новые заявки', '新请求'],
  t_up: ['Upcoming', 'جاية', 'À venir', 'Anstehend', 'Предстоящие', '即将进行'],
  t_now: ['In progress', 'شغالة دلوقتي', 'En cours', 'Läuft gerade', 'Идут сейчас', '进行中'],
  t_done: ['History', 'السجل', 'Historique', 'Verlauf', 'История', '历史'],
  accept: ['Accept', 'اقبل', 'Accepter', 'Annehmen', 'Принять', '接受'],
  decline: ['Decline', 'ارفض', 'Refuser', 'Ablehnen', 'Отклонить', '拒绝'],
  start: ['Start with code', 'ابدأ بالكود', 'Commencer avec le code', 'Mit Code starten', 'Начать по коду', '凭开始码开始'],
  complete: ['Mark as completed', 'خلصت', 'Marquer comme terminé', 'Als erledigt markieren', 'Отметить как выполнено', '标记为已完成'],
  note: ['Message to the visitor (optional)', 'رسالة للزائر (اختياري)', 'Message au visiteur (facultatif)', 'Nachricht an den Gast (optional)', 'Сообщение гостю (необязательно)', '给游客的留言（可选）'],
  notePh: ['e.g. I will wait at the main gate', 'مثال: هستناك عند البوابة الرئيسية', 'ex. : je vous attends à l’entrée principale', 'z. B. Ich warte am Haupttor', 'например: жду у главного входа', '例如：我在正门等您'],
  codeAsk: ['Ask the visitor for their 6-digit start code', 'اطلب من الزائر كود البداية (٦ أرقام)', 'Demandez au visiteur son code de départ à 6 chiffres', 'Fragen Sie den Gast nach seinem 6-stelligen Startcode', 'Попросите у гостя 6-значный код начала', '请向游客索取 6 位开始码'],
  wrongCode: ['Wrong code. Ask the visitor again. After 5 wrong tries the booking is locked for 1 hour.', 'الكود غلط. اسأل الزائر تاني. بعد ٥ محاولات غلط الحجز بيتقفل ساعة.',
    'Code erroné. Redemandez au visiteur. Après 5 erreurs, la réservation est bloquée 1 heure.', 'Falscher Code. Fragen Sie den Gast erneut. Nach 5 Fehlversuchen ist die Buchung 1 Stunde gesperrt.',
    'Неверный код. Спросите гостя ещё раз. После 5 ошибок бронирование блокируется на 1 час.', '开始码错误。请再问一次游客。错误 5 次后，该预订将锁定 1 小时。'],
  locked: ['Too many wrong codes. Locked for 1 hour. The visitor can get a new code in their app.', 'محاولات غلط كتير. الحجز مقفول ساعة. الزائر يقدر يطلب كود جديد من التطبيق.',
    'Trop de codes erronés. Bloqué 1 heure. Le visiteur peut obtenir un nouveau code dans son app.', 'Zu viele falsche Codes. 1 Stunde gesperrt. Der Gast kann in seiner App einen neuen Code holen.',
    'Слишком много неверных кодов. Блокировка на 1 час. Гость может получить новый код в приложении.', '错误次数过多，已锁定 1 小时。游客可在应用中获取新开始码。'],
  expired: ['This code has expired. Ask the visitor to get a new code in their app.', 'الكود انتهى. اطلب من الزائر يطلب كود جديد من التطبيق.',
    'Ce code a expiré. Demandez au visiteur d’en obtenir un nouveau dans son app.', 'Dieser Code ist abgelaufen. Bitten Sie den Gast, in seiner App einen neuen zu holen.',
    'Срок кода истёк. Попросите гостя получить новый код в приложении.', '该开始码已过期。请让游客在应用中获取新码。'],
  done: ['Saved.', 'اتحفظ.', 'Enregistré.', 'Gespeichert.', 'Сохранено.', '已保存。'],
  notAllowed: ['This booking can no longer be changed.', 'الحجز ده مينفعش يتغيّر دلوقتي.', 'Cette réservation ne peut plus être modifiée.', 'Diese Buchung kann nicht mehr geändert werden.', 'Это бронирование больше нельзя изменить.', '该预订已无法更改。'],
  visitor: ['Visitor', 'الزائر', 'Visiteur', 'Gast', 'Гость', '游客'],
  meet: ['Meeting point', 'مكان المقابلة', 'Point de rendez-vous', 'Treffpunkt', 'Место встречи', '集合地点'],
  when: ['When', 'الميعاد', 'Quand', 'Wann', 'Когда', '时间'],
  price: ['Price', 'السعر', 'Prix', 'Preis', 'Цена', '价格'],
  none: ['Nothing here yet.', 'مفيش حاجة هنا لسه.', 'Rien pour l’instant.', 'Noch nichts hier.', 'Пока ничего нет.', '暂无内容。'],
  kNew: ['New', 'جديدة', 'Nouvelles', 'Neu', 'Новые', '新'],
  kUp: ['Upcoming', 'جاية', 'À venir', 'Anstehend', 'Предстоящие', '即将进行'],
  kMonth: ['Earned this month', 'دخل الشهر ده', 'Gagné ce mois-ci', 'Diesen Monat verdient', 'Заработано в этом месяце', '本月收入'],
  listed: ['Listed in the app', 'ظاهر في التطبيق', 'Visible dans l’app', 'In der App sichtbar', 'Показан в приложении', '已在应用中展示'],
  hidden: ['Hidden from visitors', 'مش ظاهر للزوار', 'Masqué aux visiteurs', 'Für Gäste ausgeblendet', 'Скрыт от гостей', '对游客隐藏'],
  verified: ['Verified by Yalla', 'متراجع من يلا', 'Vérifié par Yalla', 'Von Yalla geprüft', 'Проверен Yalla', '已经 Yalla 审核'],
  alertsT: ['Booking alerts on your phone', 'تنبيهات الحجز على تليفونك', 'Alertes de réservation sur votre téléphone', 'Buchungshinweise auf Ihrem Handy', 'Уведомления о бронированиях на телефоне', '手机预订提醒'],
  alertsD: ['Free: install the ntfy app, then subscribe to your private topic. Alerts contain no visitor details.',
    'مجاني: نزّل تطبيق ntfy واشترك في الموضوع الخاص بيك. التنبيهات مفيهاش أي بيانات للزائر.',
    'Gratuit : installez l’app ntfy puis abonnez-vous à votre sujet privé. Les alertes ne contiennent aucune donnée du visiteur.',
    'Kostenlos: Installieren Sie die App ntfy und abonnieren Sie Ihr privates Thema. Hinweise enthalten keine Gastdaten.',
    'Бесплатно: установите приложение ntfy и подпишитесь на свою личную тему. В уведомлениях нет данных гостя.',
    '免费：安装 ntfy 应用并订阅您的私人主题。提醒中不含游客信息。'],
  alertsOn: ['Turn on alerts', 'شغّل التنبيهات', 'Activer les alertes', 'Hinweise einschalten', 'Включить уведомления', '开启提醒'],
  alertsOff: ['Turn off', 'اقفل', 'Désactiver', 'Ausschalten', 'Выключить', '关闭'],
  topic: ['Your topic', 'الموضوع بتاعك', 'Votre sujet', 'Ihr Thema', 'Ваша тема', '您的主题'],
  openNtfy: ['Open in ntfy', 'افتح في ntfy', 'Ouvrir dans ntfy', 'In ntfy öffnen', 'Открыть в ntfy', '在 ntfy 中打开'],
  st_confirmed: ['New request', 'طلب جديد', 'Nouvelle demande', 'Neue Anfrage', 'Новая заявка', '新请求'],
  st_accepted: ['Accepted', 'مقبول', 'Acceptée', 'Angenommen', 'Принята', '已接受'],
  st_started: ['In progress', 'شغال', 'En cours', 'Läuft', 'Идёт', '进行中'],
  st_completed: ['Completed', 'خلص', 'Terminée', 'Erledigt', 'Выполнена', '已完成'],
  st_declined: ['Declined', 'مرفوض', 'Refusée', 'Abgelehnt', 'Отклонена', '已拒绝'],
  st_cancelled: ['Cancelled by visitor', 'الزائر لغاه', 'Annulée par le visiteur', 'Vom Gast storniert', 'Отменена гостем', '游客已取消'],
  st_reported: ['Issue reported', 'فيه بلاغ', 'Problème signalé', 'Problem gemeldet', 'Сообщено о проблеме', '已报告问题'],
  rules: ['Accept or decline new requests quickly. Start only after the visitor gives you their code. Never ask for more than the price shown.',
    'رد على الطلبات الجديدة بسرعة. ابدأ بس بعد ما الزائر يديك الكود. متطلبش أكتر من السعر المكتوب.',
    'Acceptez ou refusez vite les nouvelles demandes. Ne commencez qu’après avoir reçu le code du visiteur. Ne demandez jamais plus que le prix affiché.',
    'Nehmen Sie neue Anfragen zügig an oder lehnen Sie sie ab. Starten Sie erst, wenn der Gast Ihnen seinen Code gibt. Verlangen Sie nie mehr als den angezeigten Preis.',
    'Быстро принимайте или отклоняйте новые заявки. Начинайте только после того, как гость назовёт код. Никогда не просите больше указанной цены.',
    '请尽快接受或拒绝新请求。游客给出开始码后才可开始。绝不收取高于所示价格的费用。'],
  // services & prices
  svcIntro: ['Visitors choose one of your shown services when they book. They see the price exactly as you set it here, in Egyptian pounds.',
    'الزائر بيختار خدمة من خدماتك الظاهرة وهو بيحجز. بيشوف السعر زي ما انت كاتبه هنا بالظبط، بالجنيه المصري.',
    'Les visiteurs choisissent un de vos services visibles en réservant. Ils voient le prix exactement tel que vous le fixez ici, en livres égyptiennes.',
    'Gäste wählen beim Buchen eine Ihrer sichtbaren Leistungen. Sie sehen den Preis genau so, wie Sie ihn hier festlegen, in ägyptischen Pfund.',
    'При бронировании гость выбирает одну из ваших показанных услуг. Он видит цену ровно такой, как вы её указали здесь, в египетских фунтах.',
    '游客预订时会从您展示的服务中选择一项，并看到您在此设定的价格（埃及镑），分毫不差。'],
  svcNone: ['No services yet. Add your first one below.', 'مفيش خدمات لسه. ضيف أول خدمة تحت.', 'Aucun service pour l’instant. Ajoutez le premier ci-dessous.', 'Noch keine Leistungen. Fügen Sie unten die erste hinzu.', 'Услуг пока нет. Добавьте первую ниже.', '暂无服务。请在下方添加第一项。'],
  svcAdd: ['Add a service', 'ضيف خدمة', 'Ajouter un service', 'Leistung hinzufügen', 'Добавить услугу', '添加服务'],
  svcEdit: ['Edit service', 'عدّل الخدمة', 'Modifier le service', 'Leistung bearbeiten', 'Изменить услугу', '编辑服务'],
  titleEn: ['Name in English', 'الاسم بالإنجليزي', 'Nom en anglais', 'Name auf Englisch', 'Название на английском', '英文名称'],
  titleAr: ['Name in Arabic (optional)', 'الاسم بالعربي (اختياري)', 'Nom en arabe (facultatif)', 'Name auf Arabisch (optional)', 'Название на арабском (необязательно)', '阿拉伯语名称（可选）'],
  titlePh: ['e.g. Pyramids half-day tour', 'مثال: جولة نص يوم في الأهرامات', 'ex. : visite des pyramides, demi-journée', 'z. B. Halbtagestour Pyramiden', 'например: полдня у пирамид', '例如：金字塔半日游'],
  duration: ['Duration (minutes)', 'المدة (بالدقايق)', 'Durée (minutes)', 'Dauer (Minuten)', 'Длительность (минуты)', '时长（分钟）'],
  priceEgp: ['Price (EGP)', 'السعر (جنيه)', 'Prix (EGP)', 'Preis (EGP)', 'Цена (EGP)', '价格（埃及镑）'],
  shown: ['Shown to visitors', 'ظاهرة للزوار', 'Visible par les visiteurs', 'Für Gäste sichtbar', 'Показывать гостям', '对游客展示'],
  notShown: ['Not shown', 'مش ظاهرة', 'Masqué', 'Ausgeblendet', 'Скрыта', '未展示'],
  edit: ['Edit', 'عدّل', 'Modifier', 'Bearbeiten', 'Изменить', '编辑'],
  save: ['Save', 'احفظ', 'Enregistrer', 'Speichern', 'Сохранить', '保存'],
  cancel: ['Cancel', 'إلغاء', 'Annuler', 'Abbrechen', 'Отмена', '取消'],
  min: ['min', 'دقيقة', 'min', 'Min.', 'мин', '分钟'],
  e_bad_title: ['Enter a name in English of 2 to 120 characters (Arabic name up to 120).', 'اكتب اسم بالإنجليزي من ٢ لـ ١٢٠ حرف (والعربي لحد ١٢٠).',
    'Saisissez un nom en anglais de 2 à 120 caractères (nom arabe jusqu’à 120).', 'Geben Sie einen englischen Namen mit 2 bis 120 Zeichen ein (arabisch bis 120).',
    'Введите название на английском от 2 до 120 символов (на арабском — до 120).', '请输入 2 至 120 个字符的英文名称（阿拉伯语名称最多 120 个）。'],
  e_bad_duration: ['Duration must be between 15 and 1440 minutes.', 'المدة لازم تكون من ١٥ لـ ١٤٤٠ دقيقة.', 'La durée doit être comprise entre 15 et 1440 minutes.', 'Die Dauer muss zwischen 15 und 1440 Minuten liegen.', 'Длительность должна быть от 15 до 1440 минут.', '时长须在 15 至 1440 分钟之间。'],
  e_bad_price: ['Price must be a whole number between 1 and 1,000,000 EGP.', 'السعر لازم يكون رقم صحيح من ١ لـ ١٬٠٠٠٬٠٠٠ جنيه.', 'Le prix doit être un nombre entier entre 1 et 1 000 000 EGP.', 'Der Preis muss eine ganze Zahl zwischen 1 und 1.000.000 EGP sein.', 'Цена должна быть целым числом от 1 до 1 000 000 EGP.', '价格须为 1 至 1,000,000 埃及镑之间的整数。'],
  e_too_many_svc: ['You can have up to 20 services.', 'تقدر تضيف لحد ٢٠ خدمة.', 'Vous pouvez avoir jusqu’à 20 services.', 'Sie können bis zu 20 Leistungen haben.', 'Можно добавить не более 20 услуг.', '最多可添加 20 项服务。'],
  e_not_found: ['Not found. Reload the page and try again.', 'مش موجود. حدّث الصفحة وجرب تاني.', 'Introuvable. Rechargez la page et réessayez.', 'Nicht gefunden. Laden Sie die Seite neu und versuchen Sie es erneut.', 'Не найдено. Обновите страницу и попробуйте снова.', '未找到。请刷新页面后重试。'],
  e_not_provider: ['This account is not linked to a provider.', 'الحساب ده مش مربوط بمقدّم خدمة.', 'Ce compte n’est pas lié à un prestataire.', 'Dieses Konto ist keinem Anbieter zugeordnet.', 'Этот аккаунт не привязан к партнёру.', '该账户未关联服务商。'],
  e_generic: ['Could not save. Check your connection and try again.', 'محصلش حفظ. اتأكد من النت وجرب تاني.', 'Enregistrement impossible. Vérifiez votre connexion et réessayez.', 'Speichern nicht möglich. Prüfen Sie Ihre Verbindung und versuchen Sie es erneut.', 'Не удалось сохранить. Проверьте соединение и попробуйте снова.', '保存失败。请检查网络后重试。'],
  // free times (availability slots)
  slotIntro: ['Visitors can book you only at the free times you add here. All times are Egypt time (Cairo).',
    'الزوار يقدروا يحجزوك بس في المواعيد المتاحة اللي بتضيفها هنا. كل المواعيد بتوقيت مصر (القاهرة).',
    'Les visiteurs ne peuvent vous réserver qu’aux créneaux libres que vous ajoutez ici. Toutes les heures sont à l’heure d’Égypte (Le Caire).',
    'Gäste können Sie nur zu den freien Zeiten buchen, die Sie hier eintragen. Alle Zeiten sind ägyptische Zeit (Kairo).',
    'Гости могут забронировать вас только на свободное время, которое вы добавите здесь. Всё время указано по Египту (Каир).',
    '游客只能在您于此添加的可预约时间预订。所有时间均为埃及时间（开罗）。'],
  slotNone: ['No free times yet. Visitors cannot book you until you add some.', 'مفيش مواعيد متاحة لسه. الزوار مش هيقدروا يحجزوك غير لما تضيف مواعيد.',
    'Aucun créneau libre pour l’instant. Les visiteurs ne peuvent pas vous réserver avant que vous en ajoutiez.', 'Noch keine freien Zeiten. Gäste können Sie erst buchen, wenn Sie welche eintragen.',
    'Свободного времени пока нет. Гости не смогут вас забронировать, пока вы его не добавите.', '暂无可预约时间。添加之前，游客无法预订您。'],
  slotAdd: ['Add free times', 'ضيف مواعيد متاحة', 'Ajouter des créneaux', 'Freie Zeiten hinzufügen', 'Добавить свободное время', '添加可预约时间'],
  slotEdit: ['Edit free time', 'عدّل الميعاد', 'Modifier le créneau', 'Freie Zeit bearbeiten', 'Изменить время', '编辑可预约时间'],
  date: ['Date', 'التاريخ', 'Date', 'Datum', 'Дата', '日期'],
  from: ['From', 'من', 'De', 'Von', 'С', '开始'],
  to: ['To', 'لحد', 'À', 'Bis', 'До', '结束'],
  places: ['Places (visitors at this time)', 'الأماكن (عدد الزوار في الميعاد ده)', 'Places (visiteurs sur ce créneau)', 'Plätze (Gäste zu dieser Zeit)', 'Мест (гостей в это время)', '名额（该时段游客人数）'],
  repeat: ['Repeat on the following days', 'كرّر في الأيام اللي بعدها', 'Répéter les jours suivants', 'An den folgenden Tagen wiederholen', 'Повторить в следующие дни', '在之后几天重复'],
  repeatN: ['Number of days (1 = only this date)', 'عدد الأيام (١ = التاريخ ده بس)', 'Nombre de jours (1 = cette date seulement)', 'Anzahl Tage (1 = nur dieses Datum)', 'Количество дней (1 = только эта дата)', '天数（1 = 仅此日期）'],
  open: ['Open', 'متاح', 'Ouvert', 'Offen', 'Открыто', '开放'],
  closed: ['Closed', 'مقفول', 'Fermé', 'Geschlossen', 'Закрыто', '已关闭'],
  close: ['Close', 'اقفل', 'Fermer', 'Schließen', 'Закрыть', '关闭'],
  reopen: ['Open again', 'افتح تاني', 'Rouvrir', 'Wieder öffnen', 'Открыть снова', '重新开放'],
  del: ['Delete', 'امسح', 'Supprimer', 'Löschen', 'Удалить', '删除'],
  booked: ['booked', 'محجوز', 'réservé(s)', 'gebucht', 'забронировано', '已预订'],
  keepBooked: ['Booked times keep their date and hour; you can close them to new visitors.', 'المواعيد المحجوزة بتفضل بنفس اليوم والساعة؛ تقدر تقفلها قدام زوار جداد.',
    'Les créneaux réservés gardent leur date et heure ; vous pouvez les fermer aux nouveaux visiteurs.', 'Gebuchte Zeiten behalten Datum und Uhrzeit; Sie können sie für neue Gäste schließen.',
    'У забронированного времени дата и час не меняются; его можно закрыть для новых гостей.', '已有预订的时段日期和时间不可更改；可对新游客关闭。'],
  e_bad_time: ['Choose a future date (up to 180 days ahead) and an end after the start, at most 24 hours later.', 'اختار تاريخ جاي (لحد ١٨٠ يوم) وميعاد نهاية بعد البداية، بحد أقصى ٢٤ ساعة.',
    'Choisissez une date future (jusqu’à 180 jours) et une fin après le début, 24 heures au plus.', 'Wählen Sie ein künftiges Datum (bis 180 Tage) und ein Ende nach dem Beginn, höchstens 24 Stunden später.',
    'Выберите будущую дату (до 180 дней вперёд) и окончание позже начала, не более чем через 24 часа.', '请选择未来日期（180 天内），结束时间须晚于开始时间且不超过 24 小时。'],
  e_bad_capacity: ['Places must be between 1 and 50.', 'الأماكن لازم تكون من ١ لـ ٥٠.', 'Le nombre de places doit être entre 1 et 50.', 'Plätze müssen zwischen 1 und 50 liegen.', 'Мест должно быть от 1 до 50.', '名额须在 1 至 50 之间。'],
  e_overlap: ['This time overlaps another of your times.', 'الميعاد ده متداخل مع ميعاد تاني عندك.', 'Ce créneau chevauche un autre de vos créneaux.', 'Diese Zeit überschneidet sich mit einer anderen Ihrer Zeiten.', 'Это время пересекается с другим вашим временем.', '该时段与您的其他时段重叠。'],
  e_has_bookings: ['Visitors have booked this time, so its hours cannot change and places cannot go below the booked number.', 'فيه زوار حاجزين الميعاد ده، فمينفعش تغيّر الساعات ولا تقلل الأماكن عن عدد الحجوزات.',
    'Des visiteurs ont réservé ce créneau : ses heures ne peuvent pas changer et les places ne peuvent pas descendre sous le nombre réservé.', 'Gäste haben diese Zeit gebucht: Uhrzeiten bleiben fest und die Plätze können nicht unter die Buchungszahl sinken.',
    'Это время уже забронировано: часы изменить нельзя, а мест не может быть меньше, чем броней.', '已有游客预订此时段，时间不可更改，名额也不能少于已预订人数。'],
  e_too_many_slot: ['You can have up to 500 future times.', 'تقدر يكون عندك لحد ٥٠٠ ميعاد جاي.', 'Vous pouvez avoir jusqu’à 500 créneaux à venir.', 'Sie können bis zu 500 künftige Zeiten haben.', 'Можно иметь не более 500 будущих периодов.', '未来时段最多 500 个。'],
  addedN: ['Added: {n}', 'اتضاف: {n}', 'Ajoutés : {n}', 'Hinzugefügt: {n}', 'Добавлено: {n}', '已添加：{n}'],
  skippedN: ['Not added: {n}', 'متضافش: {n}', 'Non ajoutés : {n}', 'Nicht hinzugefügt: {n}', 'Не добавлено: {n}', '未添加：{n}'],
};

export function makeT(lang) {
  const i = Math.max(0, LANGS.indexOf(lang));
  return (k, vars) => {
    const row = TX[k]; let s = row ? (row[i] || row[0]) : k;
    if (vars) for (const [a, b] of Object.entries(vars)) s = s.split('{' + a + '}').join(String(b));
    return s;
  };
}

// Minutes Cairo is ahead of UTC at a given instant (handles Egypt's summer time).
export function cairoOffsetMin(ms) {
  const p = new Intl.DateTimeFormat('en-US', { timeZone: TZ, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(new Date(ms));
  const g = k => +p.find(x => x.type === k).value;
  return Math.round((Date.UTC(g('year'), g('month') - 1, g('day'), g('hour'), g('minute'), g('second')) - Math.floor(ms / 1000) * 1000) / 60000);
}

// 'YYYY-MM-DD' + 'HH:MM' in Cairo time -> UTC ISO string (null if invalid).
export function cairoISO(date, time) {
  const d = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date || ''), t = /^(\d{2}):(\d{2})$/.exec(time || '');
  if (!d || !t) return null;
  const naive = Date.UTC(+d[1], +d[2] - 1, +d[3], +t[1], +t[2]);
  let ms = naive - cairoOffsetMin(naive) * 60000;
  ms = naive - cairoOffsetMin(ms) * 60000;
  return new Date(ms).toISOString();
}

// UTC instant -> { date: 'YYYY-MM-DD', time: 'HH:MM' } in Cairo time.
export function cairoParts(iso) {
  const p = new Intl.DateTimeFormat('en-CA', { timeZone: TZ, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }).formatToParts(new Date(iso));
  const g = k => p.find(x => x.type === k).value;
  return { date: `${g('year')}-${g('month')}-${g('day')}`, time: `${g('hour')}:${g('minute')}` };
}

// Next day of a 'YYYY-MM-DD' date.
export function addDays(date, n) {
  const [y, m, d] = date.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d + n)).toISOString().slice(0, 10);
}

// Slot start/end ISO from a date and two times; an end at or before the start means the next day (night tours).
export function slotRange(date, from, to) {
  const s = cairoISO(date, from); if (!s) return null;
  let e = cairoISO(date, to); if (!e) return null;
  if (e <= s) e = cairoISO(addDays(date, 1), to);
  return { starts_at: s, ends_at: e };
}

// Places taken on a slot, counted like the server (slot_taken): every booking except cancelled or declined.
export function takenBySlot(bookings) {
  const m = {};
  for (const b of bookings || []) if (b.slot_id && !['cancelled', 'declined'].includes(b.status)) m[b.slot_id] = (m[b.slot_id] || 0) + 1;
  return m;
}

// Server result codes -> text keys.
export function errKey(code, area) {
  const c = String(code || '');
  if (c === 'too_many') return area === 'slot' ? 'e_too_many_slot' : 'e_too_many_svc';
  if (['bad_title', 'bad_duration', 'bad_price', 'bad_time', 'bad_capacity', 'overlap', 'has_bookings', 'not_found', 'not_provider'].includes(c)) return 'e_' + c;
  return 'e_generic';
}
