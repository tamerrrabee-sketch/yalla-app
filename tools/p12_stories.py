# Phase 12 guides built around the owner's photos. Languages: en, ar, fr, de, ru, zh.
# tools/p12_build.py turns this into web/src/data/STORIES.json and the screen texts.
L = ['en', 'ar', 'fr', 'de', 'ru', 'zh']
def T(*v):
    assert len(v) == 6 and all(v), v
    return dict(zip(L, v))

STORIES = {
 'reef': {
  'photo': 'own-reef', 'ill': False, 'gallery': [['own-reef2', T('Coral garden, Red Sea', 'حديقة مرجان، البحر الأحمر', 'Jardin de corail, mer Rouge', 'Korallengarten, Rotes Meer', 'Коралловый сад, Красное море', '红海珊瑚园')]],
  'kicker': T('Red Sea', 'البحر الأحمر', 'Mer Rouge', 'Rotes Meer', 'Красное море', '红海'),
  'title': T('Coral reefs', 'الشعاب المرجانية', 'Récifs coralliens', 'Korallenriffe', 'Коралловые рифы', '珊瑚礁'),
  'intro': T('Some of the richest coral reefs in the world are a short boat ride from Sharm El-Sheikh, Dahab, Hurghada and Marsa Alam. Enjoy them safely and leave them as you found them.',
             'من أغنى الشعاب المرجانية في العالم على بعد رحلة مركب قصيرة من شرم الشيخ ودهب والغردقة ومرسى علم. استمتع بيها بأمان وسيبها زي ما لقيتها.',
             'Certains des récifs les plus riches du monde sont à quelques minutes de bateau de Charm el-Cheikh, Dahab, Hurghada et Marsa Alam. Profitez-en en sécurité et laissez-les intacts.',
             'Einige der reichsten Korallenriffe der Welt liegen eine kurze Bootsfahrt von Sharm El-Sheikh, Dahab, Hurghada und Marsa Alam entfernt. Genieße sie sicher und hinterlasse sie unverändert.',
             'Одни из богатейших рифов мира — в нескольких минутах на лодке от Шарм-эш-Шейха, Дахаба, Хургады и Марса-Алама. Наслаждайтесь ими безопасно и оставляйте их нетронутыми.',
             '世界上最丰富的珊瑚礁之一，从沙姆沙伊赫、达哈卜、赫尔格达和马萨阿拉姆乘船很快就能到达。安全地欣赏，并保持它们原样。'),
  'facts': [
   ['sun', T('Best time', 'أحسن وقت', 'Meilleure période', 'Beste Zeit', 'Лучшее время', '最佳时间'), T('All year; spring and autumn are calmest', 'طول السنة؛ الربيع والخريف أهدى', "Toute l'année ; printemps et automne plus calmes", 'Ganzjährig; Frühling und Herbst am ruhigsten', 'Круглый год; весной и осенью спокойнее', '全年；春秋季最平静')],
   ['thermo', T('Water', 'المية', 'Eau', 'Wasser', 'Вода', '水温'), T('About 21–28 °C', 'حوالي ٢١–٢٨ درجة', 'Environ 21–28 °C', 'Etwa 21–28 °C', 'Около 21–28 °C', '约 21–28 °C')],
   ['map', T('Where', 'فين', 'Où', 'Wo', 'Где', '地点'), T('Sharm, Dahab, Hurghada, Marsa Alam', 'شرم، دهب، الغردقة، مرسى علم', 'Charm, Dahab, Hurghada, Marsa Alam', 'Sharm, Dahab, Hurghada, Marsa Alam', 'Шарм, Дахаб, Хургада, Марса-Алам', '沙姆、达哈卜、赫尔格达、马萨阿拉姆')]],
  'sections': [
   [T('Before you go', 'قبل ما تروح', 'Avant de partir', 'Bevor du losgehst', 'Перед поездкой', '出发前'), [
     T('Book snorkel and dive trips only with licensed centres, and ask to see the licence.', 'احجز رحلات السنوركل والغطس مع مراكز مرخّصة بس، واطلب تشوف الرخصة.', 'Réservez plongée et snorkeling uniquement auprès de centres agréés et demandez la licence.', 'Buche Schnorchel- und Tauchtouren nur bei lizenzierten Zentren und lass dir die Lizenz zeigen.', 'Бронируйте снорклинг и дайвинг только в лицензированных центрах и просите показать лицензию.', '只在有执照的中心预订浮潜和潜水，并要求查看执照。'),
     T('Divers: bring your certification card and logbook.', 'الغطاسين: خدوا كارنيه الشهادة واللوج بوك.', 'Plongeurs : apportez votre carte de niveau et votre carnet.', 'Taucher: Brevet und Logbuch mitbringen.', 'Дайверам: возьмите сертификат и логбук.', '潜水者：携带潜水证和潜水日志。'),
     T('Check that the boat has life jackets and a first-aid kit.', 'اتأكد إن المركب فيها سترات نجاة وشنطة إسعافات أولية.', 'Vérifiez que le bateau a des gilets de sauvetage et une trousse de secours.', 'Prüfe, ob das Boot Schwimmwesten und einen Erste-Hilfe-Kasten hat.', 'Убедитесь, что на лодке есть спасжилеты и аптечка.', '确认船上有救生衣和急救包。'),
     T('Marine park fees are paid at the park or through the boat operator; ask what the price includes.', 'رسوم المحميات بتتدفع عند المحمية أو عن طريق صاحب المركب؛ اسأل السعر شامل إيه.', "Les droits d'entrée des parcs marins se paient sur place ou via l'opérateur ; demandez ce qui est inclus.", 'Meeresparkgebühren zahlst du vor Ort oder über den Bootsanbieter; frag, was im Preis enthalten ist.', 'Сбор за морской парк платится на месте или через оператора лодки; уточните, что входит в цену.', '海洋公园费用在现场或通过船方支付；问清价格包含什么。')]],
   [T('In the water', 'في المية', "Dans l'eau", 'Im Wasser', 'В воде', '在水中'), [
     T('Never touch, stand on or kick the coral: it is alive and grows very slowly.', 'متلمسش المرجان ومتقفش عليه ومتخبطوش برجلك: ده كائن حي وبيكبر ببطء شديد.', 'Ne touchez pas le corail, ne marchez pas dessus : il est vivant et pousse très lentement.', 'Korallen nie berühren, nicht darauf stehen oder treten: Sie leben und wachsen sehr langsam.', 'Не трогайте коралл и не вставайте на него: он живой и растёт очень медленно.', '不要触摸、踩踏或踢珊瑚：它是活的，生长非常缓慢。'),
     T("Don't feed the fish or chase turtles and dolphins.", 'متأكلش السمك ومتجريش ورا السلاحف أو الدلافين.', 'Ne nourrissez pas les poissons et ne poursuivez ni tortues ni dauphins.', 'Fische nicht füttern, Schildkröten und Delfinen nicht nachjagen.', 'Не кормите рыб и не преследуйте черепах и дельфинов.', '不要喂鱼，也不要追逐海龟和海豚。'),
     T('A rash vest protects you from the sun better than lots of sunscreen, which harms coral.', 'التيشيرت الخاص بالمية بيحميك من الشمس أحسن من كتير من واقي الشمس اللي بيأذي المرجان.', 'Un lycra protège mieux du soleil que beaucoup de crème solaire, qui abîme le corail.', 'Ein Lycra-Shirt schützt besser vor Sonne als viel Sonnencreme, die Korallen schadet.', 'Гидромайка защищает от солнца лучше, чем много крема, который вредит кораллам.', '防晒泳衣比大量防晒霜更能防晒，而防晒霜会伤害珊瑚。'),
     T('Snorkel with a buddy and stay inside the area your guide shows you.', 'اعمل سنوركل مع حد، وخليك في المنطقة اللي المرشد بيحددها.', 'Nagez à deux et restez dans la zone indiquée par le guide.', 'Schnorchle nie allein und bleib im Bereich, den dein Guide zeigt.', 'Плавайте с напарником и оставайтесь в зоне, которую показал гид.', '结伴浮潜，并留在向导指定的区域内。'),
     T('Wear water shoes near the shore: sea urchins hide on the shallow reef.', 'البس شوز مية جنب الشط: قنفد البحر بيستخبى في المية الضحلة.', "Portez des chaussons près du bord : les oursins se cachent dans les eaux peu profondes.", 'Trage Wasserschuhe am Ufer: Seeigel verstecken sich im flachen Riff.', 'У берега надевайте аквашузы: на мелководье прячутся морские ежи.', '靠近岸边时穿涉水鞋：海胆藏在浅礁上。')]],
   [T('Take home memories only', 'خد معاك ذكريات بس', 'Ne rapportez que des souvenirs', 'Nimm nur Erinnerungen mit', 'Увозите только воспоминания', '只带走回忆'), [
     T('Collecting coral, shells or sea life is not allowed in protected areas, and coral can be confiscated at the airport.', 'ممنوع تاخد مرجان أو صدف أو كائنات بحرية من المحميات، والمرجان ممكن يتصادر في المطار.', "Ramasser corail, coquillages ou animaux marins est interdit dans les zones protégées, et le corail peut être confisqué à l'aéroport.", 'Korallen, Muscheln oder Meerestiere zu sammeln ist in Schutzgebieten verboten; Korallen können am Flughafen beschlagnahmt werden.', 'В заповедниках запрещено собирать кораллы, ракушки и морских животных; кораллы могут изъять в аэропорту.', '在保护区内禁止采集珊瑚、贝壳或海洋生物，珊瑚可能在机场被没收。')]],
   [T('Safety', 'الأمان', 'Sécurité', 'Sicherheit', 'Безопасность', '安全'), [
     T('Currents can be strong at the reef edge; follow your guide’s signals.', 'التيار ممكن يكون قوي عند حافة الشعاب؛ امشي ورا إشارات المرشد.', 'Les courants peuvent être forts au bord du récif ; suivez les signaux du guide.', 'Am Riffrand kann starke Strömung herrschen; folge den Zeichen deines Guides.', 'У края рифа бывают сильные течения; следуйте сигналам гида.', '礁石边缘水流可能很强；听从向导的信号。'),
     T('The Blue Hole in Dahab is for trained divers only. Never dive deeper than your training.', 'البلو هول في دهب للغطاسين المدرّبين بس. متغطسش أعمق من مستوى تدريبك.', 'Le Blue Hole de Dahab est réservé aux plongeurs formés. Ne dépassez jamais votre niveau.', 'Das Blue Hole in Dahab ist nur für ausgebildete Taucher. Tauche nie tiefer als deine Ausbildung erlaubt.', 'Голубая дыра в Дахабе — только для обученных дайверов. Не ныряйте глубже своего уровня.', '达哈卜的蓝洞只适合受过训练的潜水员。下潜深度不要超过你的培训等级。'),
     T('In an emergency call 123 (ambulance).', 'في الطوارئ اتصل بـ ١٢٣ (الإسعاف).', 'En cas d’urgence, appelez le 123 (ambulance).', 'Im Notfall 123 anrufen (Rettungsdienst).', 'В экстренной ситуации звоните 123 (скорая).', '紧急情况请拨打 123（救护车）。')]]],
  'places': ['rasmohammed', 'bluehole'],
 },
 'siwa': {
  'photo': 'own-siwa', 'ill': False, 'gallery': [['own-desertlake', T('Desert lake at sunset', 'بحيرة في الصحرا وقت الغروب', 'Lac du désert au coucher du soleil', 'Wüstensee bei Sonnenuntergang', 'Озеро в пустыне на закате', '日落时的沙漠湖')]],
  'photoCap': T('Salt lake, Siwa', 'بحيرة الملح، سيوة', 'Lac salé, Siwa', 'Salzsee, Siwa', 'Солёное озеро, Сива', '锡瓦盐湖'),
  'kicker': T('Western Desert', 'الصحرا الغربية', 'Désert occidental', 'Westliche Wüste', 'Западная пустыня', '西部沙漠'),
  'title': T('Siwa Oasis', 'واحة سيوة', 'Oasis de Siwa', 'Oase Siwa', 'Оазис Сива', '锡瓦绿洲'),
  'intro': T('A green oasis of palm trees, springs and salt lakes near the Libyan border, with its own Siwi (Amazigh) language and an old town of mud-brick.',
             'واحة خضرا فيها نخل وعيون مية وبحيرات ملح جنب حدود ليبيا، ليها لغتها السيوية (الأمازيغية) وبلد قديمة مبنية بالطين.',
             'Une oasis verte de palmiers, de sources et de lacs salés près de la frontière libyenne, avec sa propre langue siwi (amazighe) et une vieille ville en terre crue.',
             'Eine grüne Oase mit Palmen, Quellen und Salzseen nahe der libyschen Grenze, mit eigener Sprache, Siwi (Amazigh), und einer Altstadt aus Lehmziegeln.',
             'Зелёный оазис с пальмами, источниками и солёными озёрами у границы с Ливией, со своим языком сиви (амазигским) и старым городом из глиняного кирпича.',
             '靠近利比亚边境的绿色绿洲，有棕榈树、泉水和盐湖，有自己的锡瓦语（柏柏尔语）和泥砖老城。'),
  'facts': [
   ['car', T('From Cairo', 'من القاهرة', 'Depuis Le Caire', 'Ab Kairo', 'Из Каира', '从开罗出发'), T('About 9–10 hours by road, via Marsa Matruh', 'حوالي ٩–١٠ ساعات بالعربية، عن طريق مرسى مطروح', 'Environ 9–10 h de route, via Marsa Matruh', 'Etwa 9–10 Stunden auf der Straße, über Marsa Matruh', 'Около 9–10 часов по дороге через Марса-Матрух', '公路约 9–10 小时，经马特鲁港')],
   ['sun', T('Best time', 'أحسن وقت', 'Meilleure période', 'Beste Zeit', 'Лучшее время', '最佳时间'), T('October to April', 'من أكتوبر لأبريل', "D'octobre à avril", 'Oktober bis April', 'С октября по апрель', '10 月至次年 4 月')],
   ['moon', T('Nights', 'بالليل', 'Nuits', 'Nächte', 'Ночи', '夜晚'), T('Cold in winter: bring a warm layer', 'برد في الشتا: خد حاجة تقيلة', 'Froides en hiver : prévoyez une couche chaude', 'Im Winter kalt: warme Schicht mitnehmen', 'Зимой холодно: возьмите тёплую одежду', '冬季寒冷：带件保暖衣')]],
  'sections': [
   [T('What to see', 'تشوف إيه', 'À voir', 'Sehenswert', 'Что посмотреть', '看点'), [
     T('Shali, the old mud-brick town in the centre.', 'شالي، البلد القديمة المبنية بالطين في النص.', 'Shali, la vieille ville en terre crue au centre.', 'Shali, die alte Lehmziegelstadt im Zentrum.', 'Шали — старый город из глиняного кирпича в центре.', '沙利：市中心的泥砖老城。'),
     T('The Temple of the Oracle in Aghurmi, which Alexander the Great visited.', 'معبد الوحي في أغورمي، اللي زاره الإسكندر الأكبر.', "Le temple de l'Oracle à Aghurmi, visité par Alexandre le Grand.", 'Der Orakeltempel in Aghurmi, den Alexander der Große besuchte.', 'Храм Оракула в Агурми, который посетил Александр Македонский.', '阿古尔米的神谕神庙，亚历山大大帝曾到访。'),
     T("Cleopatra's Spring, a natural pool for a swim.", 'عين كليوباترا، حمام سباحة طبيعي.', 'La source de Cléopâtre, un bassin naturel pour se baigner.', 'Kleopatras Quelle, ein natürliches Becken zum Baden.', 'Источник Клеопатры — природный бассейн для купания.', '克娄巴特拉泉，可游泳的天然水池。'),
     T('Salt lakes where you float easily, beside white salt hills.', 'بحيرات ملح بتطفو فيها بسهولة، جنب تلال ملح بيضا.', 'Des lacs salés où l’on flotte facilement, près de collines de sel blanc.', 'Salzseen, in denen man leicht schwimmt, neben weißen Salzhügeln.', 'Солёные озёра, где легко держаться на воде, рядом с белыми соляными холмами.', '盐湖里很容易漂浮，旁边是白色盐丘。'),
     T('Sunset over the desert from Dakrour mountain.', 'الغروب على الصحرا من جبل الدكرور.', 'Le coucher du soleil sur le désert depuis le mont Dakrour.', 'Sonnenuntergang über der Wüste vom Berg Dakrour.', 'Закат над пустыней с горы Дакрур.', '在达克鲁尔山看沙漠日落。')]],
   [T('Respect the oasis', 'احترم الواحة', "Respecter l'oasis", 'Die Oase respektieren', 'Уважайте оазис', '尊重绿洲'), [
     T('Siwa is conservative: cover shoulders and knees.', 'سيوة محافظة: غطي الكتاف والركب.', 'Siwa est conservatrice : couvrez épaules et genoux.', 'Siwa ist konservativ: Schultern und Knie bedecken.', 'Сива — консервативное место: закрывайте плечи и колени.', '锡瓦较保守：请遮住肩膀和膝盖。'),
     T('Ask before you photograph people, especially women.', 'استأذن قبل ما تصوّر الناس، خصوصًا الستات.', 'Demandez avant de photographier quelqu’un, surtout les femmes.', 'Frag, bevor du Menschen fotografierst, besonders Frauen.', 'Спрашивайте разрешения, прежде чем фотографировать людей, особенно женщин.', '拍人之前先征得同意，尤其是女性。'),
     T('Please don’t drink alcohol in public.', 'من فضلك متشربش كحول في الأماكن العامة.', 'Ne buvez pas d’alcool en public.', 'Bitte trink keinen Alkohol in der Öffentlichkeit.', 'Пожалуйста, не употребляйте алкоголь в общественных местах.', '请勿在公共场所饮酒。')]],
   [T('Into the desert', 'جوه الصحرا', 'Dans le désert', 'In die Wüste', 'В пустыню', '深入沙漠'), [
     T('Trips into the Great Sand Sea need a licensed operator, who arranges the permits.', 'الرحلات لبحر الرمال الأعظم محتاجة شركة مرخّصة بتطلع التصاريح.', 'Les excursions dans la Grande Mer de Sable demandent un opérateur agréé, qui obtient les permis.', 'Touren ins Große Sandmeer brauchen einen lizenzierten Anbieter, der die Genehmigungen besorgt.', 'Поездки в Великое песчаное море — только с лицензированным оператором, который оформляет разрешения.', '前往大沙海需通过有执照的运营商，由其办理许可证。'),
     T('Carry plenty of water and sun protection.', 'خد مية كتير وحماية من الشمس.', "Emportez beaucoup d'eau et une protection solaire.", 'Viel Wasser und Sonnenschutz mitnehmen.', 'Возьмите много воды и защиту от солнца.', '带足饮用水和防晒用品。')]]],
  'places': [],
 },
 'cruise': {
  'photo': 'own-cruise', 'ill': True, 'gallery': [['own-felucca', T('Feluccas in Aswan', 'فلايك في أسوان', 'Felouques à Assouan', 'Feluken in Assuan', 'Фелуки в Асуане', '阿斯旺的三角帆船')], ['own-felucca2', T('Felucca near the rocks of Aswan', 'فلوكة جنب صخور أسوان', 'Felouque près des rochers d’Assouan', 'Feluke an den Felsen von Assuan', 'Фелука у скал Асуана', '阿斯旺岩石旁的三角帆船')]],
  'kicker': T('On the Nile', 'على النيل', 'Sur le Nil', 'Auf dem Nil', 'По Нилу', '尼罗河上'),
  'title': T('Nile cruises', 'رحلات النيل', 'Croisières sur le Nil', 'Nilkreuzfahrten', 'Круизы по Нилу', '尼罗河游船'),
  'intro': T('The classic way to see Upper Egypt: a floating hotel between Luxor and Aswan that stops at temples along the river.',
             'الطريقة الكلاسيكية لزيارة الصعيد: فندق عايم بين الأقصر وأسوان بيقف عند المعابد على طول النيل.',
             "La façon classique de découvrir la Haute-Égypte : un hôtel flottant entre Louxor et Assouan, avec des escales aux temples.",
             'Der klassische Weg durch Oberägypten: ein schwimmendes Hotel zwischen Luxor und Assuan, das an Tempeln am Fluss hält.',
             'Классический способ увидеть Верхний Египет: плавучий отель между Луксором и Асуаном с остановками у храмов.',
             '游览上埃及的经典方式：往返卢克索与阿斯旺的水上酒店，沿途停靠神庙。'),
  'facts': [
   ['map', T('Route', 'الخط', 'Trajet', 'Route', 'Маршрут', '路线'), T('Luxor ⇄ Aswan', 'الأقصر ⇄ أسوان', 'Louxor ⇄ Assouan', 'Luxor ⇄ Assuan', 'Луксор ⇄ Асуан', '卢克索 ⇄ 阿斯旺')],
   ['moon', T('Length', 'المدة', 'Durée', 'Dauer', 'Длительность', '时长'), T('Usually 3–4 nights', 'غالبًا ٣–٤ ليالي', 'En général 3–4 nuits', 'Meist 3–4 Nächte', 'Обычно 3–4 ночи', '通常 3–4 晚')],
   ['sun', T('Best time', 'أحسن وقت', 'Meilleure période', 'Beste Zeit', 'Лучшее время', '最佳时间'), T('October to April', 'من أكتوبر لأبريل', "D'octobre à avril", 'Oktober bis April', 'С октября по апрель', '10 月至次年 4 月')]],
  'sections': [
   [T('Choose your boat', 'اختار المركب', 'Choisir son bateau', 'Das passende Boot', 'Выбор судна', '选择船型'), [
     T('Cruise ship: the most common, with a pool and fixed visiting times.', 'الباخرة: الأكتر انتشارًا، فيها حمام سباحة ومواعيد زيارات ثابتة.', 'Bateau de croisière : le plus courant, avec piscine et horaires de visite fixes.', 'Kreuzfahrtschiff: am häufigsten, mit Pool und festen Besichtigungszeiten.', 'Круизный теплоход: самый распространённый, с бассейном и фиксированным расписанием экскурсий.', '游轮：最常见，有泳池，参观时间固定。'),
     T('Dahabiya: a small sailing boat with a few cabins, slower and quieter.', 'الدهبية: مركب شراعي صغير فيه كابينات قليلة، أبطأ وأهدى.', 'Dahabiya : petit voilier de quelques cabines, plus lent et plus calme.', 'Dahabiya: kleines Segelschiff mit wenigen Kabinen, langsamer und ruhiger.', 'Дахабия: небольшое парусное судно на несколько кают, медленнее и тише.', '达哈比亚帆船：只有几间船舱的小帆船，更慢更安静。'),
     T('Felucca: a simple sailboat, perfect for an hour at sunset in Aswan.', 'الفلوكة: مركب شراعي بسيط، تحفة لساعة وقت الغروب في أسوان.', "Felouque : simple voilier, parfait pour une heure au coucher du soleil à Assouan.", 'Feluke: einfaches Segelboot, ideal für eine Stunde bei Sonnenuntergang in Assuan.', 'Фелука: простая парусная лодка — идеально на час на закате в Асуане.', '三角帆船：简单的帆船，适合在阿斯旺日落时坐一小时。')]],
   [T('Stops on the way', 'الوقفات في السكة', 'Escales', 'Stopps unterwegs', 'Остановки в пути', '沿途停靠'), [
     T('Esna lock', 'هويس إسنا', "L'écluse d'Esna", 'Die Schleuse von Esna', 'Шлюз в Эсне', '伊斯纳船闸'),
     T('Edfu: the Temple of Horus', 'إدفو: معبد حورس', "Edfou : le temple d'Horus", 'Edfu: der Horus-Tempel', 'Эдфу: храм Гора', '埃德富：荷鲁斯神庙'),
     T('Kom Ombo: a double temple and the Crocodile Museum', 'كوم أمبو: معبد مزدوج ومتحف التماسيح', 'Kom Ombo : un temple double et le musée du Crocodile', 'Kom Ombo: Doppeltempel und Krokodilmuseum', 'Ком-Омбо: двойной храм и Музей крокодилов', '康翁波：双神庙和鳄鱼博物馆'),
     T('Aswan: Philae and the Nubian villages', 'أسوان: فيلة وقرى النوبة', 'Assouan : Philae et les villages nubiens', 'Assuan: Philae und die nubischen Dörfer', 'Асуан: Филы и нубийские деревни', '阿斯旺：菲莱神庙和努比亚村庄')]],
   [T('Before you book', 'قبل ما تحجز', 'Avant de réserver', 'Vor der Buchung', 'Перед бронированием', '预订之前'), [
     T('Ask what is included: entry tickets and the guide are often extra.', 'اسأل السعر شامل إيه: تذاكر الدخول والمرشد غالبًا بيتحسبوا لوحدهم.', "Demandez ce qui est inclus : billets d'entrée et guide sont souvent en plus.", 'Frag, was enthalten ist: Eintritt und Guide kosten oft extra.', 'Уточните, что входит: билеты и гид часто оплачиваются отдельно.', '问清包含什么：门票和导游常常另付。'),
     T('Book with licensed companies only and get the price in writing.', 'احجز مع شركات مرخّصة بس وخد السعر مكتوب.', 'Réservez uniquement auprès de sociétés agréées et obtenez le prix par écrit.', 'Buche nur bei lizenzierten Firmen und lass dir den Preis schriftlich geben.', 'Бронируйте только у лицензированных компаний и получайте цену письменно.', '只向有执照的公司预订，并取得书面报价。'),
     T('Tipping the crew at the end of the trip is customary.', 'البقشيش للطاقم في آخر الرحلة عادة متعارف عليها.', "Il est d'usage de laisser un pourboire à l'équipage en fin de voyage.", 'Trinkgeld für die Crew am Ende der Reise ist üblich.', 'В конце поездки принято оставлять чаевые экипажу.', '行程结束时给船员小费是惯例。'),
     T('Yalla does not sell cruises yet. Compare offers carefully.', 'يلا لسه مش بيبيع رحلات نيلية. قارن العروض كويس.', 'Yalla ne vend pas encore de croisières. Comparez bien les offres.', 'Yalla verkauft noch keine Kreuzfahrten. Vergleiche Angebote sorgfältig.', 'Yalla пока не продаёт круизы. Внимательно сравнивайте предложения.', 'Yalla 目前还不销售游船行程。请仔细比较报价。')]]],
  'places': ['komombo', 'philae', 'karnak'],
 },
 'dishes': {
  'photo': 'own-dishes', 'ill': True, 'gallery': [],
  'kicker': T('Eat like a local', 'كُل زي أهل البلد', 'Manger comme un local', 'Essen wie Einheimische', 'Еда как у местных', '像当地人一样吃'),
  'title': T('Egyptian dishes', 'أكلات مصرية', 'Plats égyptiens', 'Ägyptische Gerichte', 'Египетские блюда', '埃及菜'),
  'intro': T('Egyptian food is generous, good value and often vegetarian. These are the dishes to try first.',
             'الأكل المصري كريم وسعره معقول وكتير منه نباتي. دي الأكلات اللي تجربها الأول.',
             'La cuisine égyptienne est généreuse, abordable et souvent végétarienne. Voici les plats à goûter en premier.',
             'Die ägyptische Küche ist großzügig, günstig und oft vegetarisch. Diese Gerichte solltest du zuerst probieren.',
             'Египетская еда щедрая, недорогая и часто вегетарианская. Вот блюда, которые стоит попробовать первыми.',
             '埃及菜分量足、价格实惠，素食也很多。先尝尝这些菜。'),
  'facts': [],
  'dishes': [
   ['كشري', True, T('Koshary', 'كشري', 'Koshari', 'Koshari', 'Кошари', '库沙里'), T('Rice, lentils, pasta and chickpeas with tomato sauce and crispy onions.', 'رز وعدس ومكرونة وحمص بالصلصة والبصل المحمّر.', 'Riz, lentilles, pâtes et pois chiches, sauce tomate et oignons frits.', 'Reis, Linsen, Nudeln und Kichererbsen mit Tomatensoße und Röstzwiebeln.', 'Рис, чечевица, макароны и нут с томатным соусом и жареным луком.', '米饭、扁豆、意面和鹰嘴豆，配番茄酱和炸洋葱。')],
   ['فول مدمس', True, T('Ful medames', 'فول مدمس', 'Foul medames', 'Ful Medames', 'Фуль медамес', '炖蚕豆'), T('Slow-cooked fava beans with oil, cumin and lemon: the classic breakfast.', 'فول مطبوخ على نار هادية بالزيت والكمون والليمون: الفطار الكلاسيكي.', "Fèves mijotées à l'huile, cumin et citron : le petit-déjeuner classique.", 'Langsam gegarte Saubohnen mit Öl, Kreuzkümmel und Zitrone: das klassische Frühstück.', 'Томлёные бобы с маслом, кумином и лимоном — классический завтрак.', '慢炖蚕豆配油、孜然和柠檬：经典早餐。')],
   ['طعمية', True, T("Ta'ameya", 'طعمية', "Ta'ameya", "Ta'ameya", 'Таамея', '埃及炸豆丸'), T('Egyptian falafel made with fava beans, green inside from fresh herbs.', 'فلافل مصرية من الفول، خضرا من جوه من الخضرة.', 'Falafel égyptien aux fèves, vert à l’intérieur grâce aux herbes.', 'Ägyptische Falafel aus Saubohnen, innen grün von frischen Kräutern.', 'Египетский фалафель из бобов, зелёный внутри от свежей зелени.', '用蚕豆做的埃及炸豆丸，里面因香草呈绿色。')],
   ['ملوخية', False, T('Molokhia', 'ملوخية', 'Molokheya', 'Molokhia', 'Молохия', '黄麻叶汤'), T('A silky green soup of jute leaves, often with rice and chicken or rabbit.', 'شوربة خضرا ناعمة من ورق الملوخية، غالبًا بالرز والفراخ أو الأرانب.', 'Soupe verte onctueuse de feuilles de corète, souvent avec riz et poulet ou lapin.', 'Samtige grüne Suppe aus Jute-Blättern, oft mit Reis und Huhn oder Kaninchen.', 'Нежный зелёный суп из листьев джута, часто с рисом и курицей или кроликом.', '黄麻叶做的顺滑绿汤，常配米饭和鸡肉或兔肉。')],
   ['محشي', None, T('Mahshi', 'محشي', 'Mahshi', 'Mahshi', 'Махши', '酿蔬菜'), T('Vegetables and vine leaves stuffed with herbed rice. Often vegetarian; ask.', 'خضار وورق عنب محشي رز بالخضرة. غالبًا نباتي؛ اسأل.', 'Légumes et feuilles de vigne farcis de riz aux herbes. Souvent végétarien ; demandez.', 'Gemüse und Weinblätter gefüllt mit Kräuterreis. Oft vegetarisch; frag nach.', 'Овощи и виноградные листья с рисом и зеленью. Часто вегетарианское — уточните.', '用香草米饭填充的蔬菜和葡萄叶。常为素食，请询问。')],
   ['حواوشي', False, T('Hawawshi', 'حواوشي', 'Hawawshi', 'Hawawshi', 'Хававши', '埃及肉馅饼'), T('Bread stuffed with spiced minced meat and baked until crisp.', 'عيش محشي لحمة مفرومة متبّلة ومخبوز لحد ما يقرمش.', 'Pain farci de viande hachée épicée, cuit jusqu’à être croustillant.', 'Brot gefüllt mit gewürztem Hackfleisch, knusprig gebacken.', 'Лепёшка с пряным фаршем, запечённая до хруста.', '夹有香料肉末的面饼，烤至酥脆。')],
   ['فطير مشلتت', True, T('Feteer meshaltet', 'فطير مشلتت', 'Feteer meshaltet', 'Feteer Meshaltet', 'Фетир мешальтет', '埃及千层酥饼'), T('Flaky layered pastry, eaten with honey, cheese or molasses.', 'فطير طبقات بيتاكل بالعسل أو الجبنة أو العسل الأسود.', 'Pâte feuilletée en couches, servie avec miel, fromage ou mélasse.', 'Blättriger Schichtteig, mit Honig, Käse oder Melasse.', 'Слоёная выпечка с мёдом, сыром или патокой.', '层层酥脆的饼，配蜂蜜、奶酪或糖蜜。')],
   ['أم علي', True, T('Om Ali', 'أم علي', 'Om Ali', 'Om Ali', 'Ом Али', '阿里妈妈甜点'), T('A warm pudding of pastry, milk and nuts.', 'حلو سخن من العجين واللبن والمكسرات.', 'Un pudding chaud de pâte, lait et fruits secs.', 'Warmer Pudding aus Teig, Milch und Nüssen.', 'Тёплый пудинг из теста, молока и орехов.', '用酥皮、牛奶和坚果做的热布丁。')],
   ['كركديه', True, T('Karkadeh', 'كركديه', 'Karkadé', 'Karkadeh', 'Каркаде', '洛神花茶'), T('Hibiscus tea, served cold in summer or hot in winter.', 'شاي الكركديه، ساقع في الصيف وسخن في الشتا.', "Infusion d'hibiscus, froide en été ou chaude en hiver.", 'Hibiskustee, im Sommer kalt, im Winter heiß.', 'Чай из гибискуса: летом холодный, зимой горячий.', '洛神花茶，夏天冷饮，冬天热饮。')]],
  'phrases': [
   ['من غير شطة، لو سمحت', T('No hot sauce, please', 'من غير شطة، لو سمحت', 'Sans sauce piquante, s’il vous plaît', 'Ohne scharfe Soße, bitte', 'Без острого соуса, пожалуйста', '请不要辣酱')],
   ['من غير لحمة، لو سمحت', T('No meat, please', 'من غير لحمة، لو سمحت', 'Sans viande, s’il vous plaît', 'Ohne Fleisch, bitte', 'Без мяса, пожалуйста', '请不要放肉')],
   ['ده حرّاق؟', T('Is it spicy?', 'ده حرّاق؟', 'C’est piquant ?', 'Ist das scharf?', 'Это острое?', '这个辣吗？')]],
  'sections': [
   [T('Eat well, stay well', 'كُل كويس وخليك بخير', 'Bien manger, rester en forme', 'Gut essen, gesund bleiben', 'Ешьте с удовольствием и без проблем', '吃得好，保持健康'), [
     T('Choose busy places where food is cooked fresh.', 'اختار الأماكن الزحمة اللي الأكل فيها بيتعمل طازة.', 'Choisissez des lieux fréquentés où la cuisine est faite minute.', 'Wähle belebte Lokale, in denen frisch gekocht wird.', 'Выбирайте людные места, где готовят свежее.', '选择人多、现做现卖的地方。'),
     T('Drink bottled water.', 'اشرب مية معدنية.', 'Buvez de l’eau en bouteille.', 'Trink Wasser aus Flaschen.', 'Пейте бутилированную воду.', '喝瓶装水。')]]],
  'places': [],
 },
}
# Home "Discover Egypt" cards: stories first, then cities with the owner's photos.
DISCOVER = [['story', 'reef'], ['story', 'siwa'], ['story', 'cruise'], ['story', 'dishes'],
            ['city', 'alex', 'own-alex'], ['city', 'aswan', 'own-felucca'], ['city', 'luxor', 'own-luxor'], ['city', 'cairo', 'own-giza']]

UI = {
 'dsc12T': T('Discover Egypt', 'اكتشف مصر', "Découvrir l'Égypte", 'Ägypten entdecken', 'Откройте Египет', '探索埃及'),
 'dsc12D': T('Guides and photos from the Yalla team', 'أدلة وصور من فريق يلا', "Guides et photos de l'équipe Yalla", 'Guides und Fotos vom Yalla-Team', 'Гиды и фото от команды Yalla', 'Yalla 团队的指南和照片'),
 'dsc12Guide': T('Guide', 'دليل', 'Guide', 'Guide', 'Гид', '指南'),
 'dsc12City': T('Destination', 'وجهة', 'Destination', 'Reiseziel', 'Направление', '目的地'),
 'st12Photo': T('Photo: Yalla team', 'تصوير: فريق يلا', "Photo : équipe Yalla", 'Foto: Yalla-Team', 'Фото: команда Yalla', '照片：Yalla 团队'),
 'st12Ill': T('Illustration, not a photo of a real scene · Yalla team', 'رسم توضيحي، مش صورة لمكان حقيقي · فريق يلا', "Illustration, pas une photo réelle · équipe Yalla", 'Illustration, kein Foto einer echten Szene · Yalla-Team', 'Иллюстрация, а не фото реального места · команда Yalla', '插图，并非真实场景照片 · Yalla 团队'),
 'st12Places': T('In Yalla', 'في يلا', 'Dans Yalla', 'In Yalla', 'В Yalla', '在 Yalla 中'),
 'st12Dishes': T('Dishes to try', 'أكلات تجربها', 'Plats à goûter', 'Gerichte zum Probieren', 'Что попробовать', '值得一试的菜'),
 'st12Veg': T('Vegetarian', 'نباتي', 'Végétarien', 'Vegetarisch', 'Вегетарианское', '素食'),
 'st12Say': T('Say it in Arabic', 'قولها بالعربي', 'Dites-le en arabe', 'Auf Arabisch sagen', 'Скажите по-арабски', '用阿拉伯语说'),
 'st12Eat': T('Find places to eat', 'دوّر على أماكن أكل', 'Trouver où manger', 'Lokale finden', 'Где поесть', '查找餐馆'),
 'ill12Short': T('Illustration', 'رسم توضيحي', 'Illustration', 'Illustration', 'Иллюстрация', '插图'),
 'st12Read': T('Open guide', 'افتح الدليل', 'Ouvrir le guide', 'Guide öffnen', 'Открыть гид', '打开指南'),
}
