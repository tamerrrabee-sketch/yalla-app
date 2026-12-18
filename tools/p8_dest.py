"""Phase 8 premium: destination page content (6 languages) -> web/src/data/DEST8.json + screen texts.
Facts are general and stable (what a place is, where it is). Opening hours and prices stay in PLACES*.json,
checked with official sources; nothing here states prices, ratings or availability."""
import json

L = ['en', 'ar', 'fr', 'de', 'ru', 'zh']
DEST = {
 'luxor': {
  'img': 'luxorsunset-hero', 'stay': '2-3',
  'kick': ['Ancient wonders', 'عجايب قديمة', 'Merveilles antiques', 'Antike Wunder', 'Древние чудеса', '古老奇迹'],
  'tag': ['Walk through history in the world’s greatest open-air museum', 'امشِ في التاريخ في أكبر متحف مفتوح في العالم', 'Marchez dans l’histoire, dans le plus grand musée à ciel ouvert du monde', 'Wandeln Sie durch die Geschichte im größten Freilichtmuseum der Welt', 'Прогулка по истории в крупнейшем музее под открытым небом', '漫步世界最大的露天博物馆，穿越历史'],
  'reg': ['Upper Egypt', 'صعيد مصر', 'Haute-Égypte', 'Oberägypten', 'Верхний Египет', '上埃及'],
  'about': ['Luxor, ancient Thebes, holds some of Egypt’s greatest temples. The East Bank has Karnak and Luxor Temple in the city; across the Nile, the West Bank has the Valley of the Kings, the Temple of Hatshepsut and the Colossi of Memnon.',
            'الأقصر، طيبة القديمة، فيها أعظم معابد مصر. على البر الشرقي الكرنك ومعبد الأقصر جوه المدينة، وعلى البر الغربي وادي الملوك ومعبد حتشبسوت وتمثالي ممنون.',
            'Louxor, l’ancienne Thèbes, abrite certains des plus grands temples d’Égypte. Sur la rive est, Karnak et le temple de Louxor ; sur la rive ouest, la Vallée des Rois, le temple d’Hatchepsout et les colosses de Memnon.',
            'Luxor, das antike Theben, hat einige der größten Tempel Ägyptens. Am Ostufer liegen Karnak und der Luxor-Tempel, am Westufer das Tal der Könige, der Hatschepsut-Tempel und die Memnonkolosse.',
            'Луксор, древние Фивы, хранит величайшие храмы Египта. На восточном берегу — Карнак и Луксорский храм, на западном — Долина царей, храм Хатшепсут и колоссы Мемнона.',
            '卢克索即古底比斯，拥有埃及最宏伟的神庙。东岸有卡纳克神庙和卢克索神庙；尼罗河西岸有帝王谷、哈特谢普苏特神庙和门农巨像。'],
 },
 'cairo': {
  'img': 'pyramids-hero', 'stay': '3-4',
  'kick': ['Pyramids and city life', 'أهرامات وحياة مدينة', 'Pyramides et vie urbaine', 'Pyramiden und Stadtleben', 'Пирамиды и городская жизнь', '金字塔与城市生活'],
  'tag': ['Five thousand years in one great city', 'خمس آلاف سنة في مدينة واحدة', 'Cinq mille ans dans une grande ville', 'Fünftausend Jahre in einer großen Stadt', 'Пять тысяч лет в одном городе', '一座大城，五千年历史'],
  'reg': ['Greater Cairo', 'القاهرة الكبرى', 'Grand Caire', 'Großraum Kairo', 'Большой Каир', '大开罗'],
  'about': ['Cairo and Giza bring together the Pyramids, the Grand Egyptian Museum, Islamic and Coptic Cairo and the Khan el-Khalili market. Plan the Pyramids for the morning and the old city for the evening.',
            'القاهرة والجيزة فيهم الأهرامات والمتحف المصري الكبير والقاهرة الإسلامية والقبطية وخان الخليلي. خلي الأهرامات الصبح والمدينة القديمة بالليل.',
            'Le Caire et Gizeh réunissent les pyramides, le Grand Musée égyptien, le Caire islamique et copte et le marché de Khan el-Khalili. Les pyramides le matin, la vieille ville le soir.',
            'Kairo und Gizeh vereinen die Pyramiden, das Große Ägyptische Museum, das islamische und koptische Kairo und den Basar Khan el-Khalili. Pyramiden am Morgen, Altstadt am Abend.',
            'Каир и Гиза — это пирамиды, Большой Египетский музей, исламский и коптский Каир и рынок Хан-эль-Халили. Пирамиды лучше утром, старый город — вечером.',
            '开罗和吉萨汇集了金字塔、大埃及博物馆、伊斯兰开罗与科普特开罗以及汗哈利利市场。上午去金字塔，傍晚逛老城。'],
 },
 'aswan': {
  'img': 'philae-hero', 'stay': '2-3',
  'kick': ['Nubian Nile', 'النيل النوبي', 'Le Nil nubien', 'Der nubische Nil', 'Нубийский Нил', '努比亚尼罗河'],
  'tag': ['Granite islands, feluccas and the gateway to Abu Simbel', 'جزر جرانيت وفلايك وبوابة أبو سمبل', 'Îles de granit, felouques et porte d’Abou Simbel', 'Granitinseln, Feluken und das Tor nach Abu Simbel', 'Гранитные острова, фелуки и путь к Абу-Симбелу', '花岗岩岛屿、三桅帆船和阿布辛贝的门户'],
  'reg': ['Upper Egypt', 'صعيد مصر', 'Haute-Égypte', 'Oberägypten', 'Верхний Египет', '上埃及'],
  'about': ['Aswan is the calmest stretch of the Nile: Philae Temple on its island, Nubian villages on the West Bank and Kom Ombo on the way north. Abu Simbel is a long day trip south.',
            'أسوان أهدى حتة في النيل: معبد فيلة على جزيرته، والقرى النوبية على البر الغربي، وكوم أمبو في الطريق للشمال. أبو سمبل رحلة يوم طويلة للجنوب.',
            'Assouan est le tronçon le plus paisible du Nil : le temple de Philae sur son île, les villages nubiens sur la rive ouest et Kôm Ombo vers le nord. Abou Simbel est une longue excursion vers le sud.',
            'Assuan ist der ruhigste Abschnitt des Nils: der Philae-Tempel auf seiner Insel, nubische Dörfer am Westufer und Kom Ombo Richtung Norden. Abu Simbel ist ein langer Tagesausflug nach Süden.',
            'Асуан — самый спокойный участок Нила: храм Филы на острове, нубийские деревни на западном берегу и Ком-Омбо по пути на север. Абу-Симбел — долгая поездка на юг.',
            '阿斯旺是尼罗河最宁静的一段：岛上的菲莱神庙、西岸的努比亚村庄，北上途中的康翁波。阿布辛贝是向南的一日长途游。'],
 },
 'alex': {
  'img': 'qaitbay-hero', 'stay': '1-2',
  'kick': ['Mediterranean Egypt', 'مصر المتوسطية', 'L’Égypte méditerranéenne', 'Mittelmeer-Ägypten', 'Средиземноморский Египет', '地中海的埃及'],
  'tag': ['The library, the fort and the sea', 'المكتبة والقلعة والبحر', 'La bibliothèque, le fort et la mer', 'Die Bibliothek, die Festung und das Meer', 'Библиотека, крепость и море', '图书馆、城堡与大海'],
  'reg': ['Mediterranean coast', 'ساحل المتوسط', 'Côte méditerranéenne', 'Mittelmeerküste', 'Средиземноморское побережье', '地中海沿岸'],
  'about': ['Alexandria faces the Mediterranean: the Bibliotheca Alexandrina, the Citadel of Qaitbay on the site of the ancient lighthouse, and a long seafront Corniche. Fish restaurants line the harbour.',
            'إسكندرية على البحر المتوسط: مكتبة الإسكندرية، وقلعة قايتباي مكان الفنار القديم، والكورنيش الطويل. ومطاعم السمك على المينا.',
            'Alexandrie regarde la Méditerranée : la Bibliotheca Alexandrina, la citadelle de Qaitbay sur le site de l’ancien phare et une longue corniche. Restaurants de poisson sur le port.',
            'Alexandria liegt am Mittelmeer: die Bibliotheca Alexandrina, die Zitadelle von Qaitbay am Ort des antiken Leuchtturms und eine lange Uferpromenade. Fischrestaurants am Hafen.',
            'Александрия смотрит на Средиземное море: Александрийская библиотека, крепость Кайт-бей на месте древнего маяка и длинная набережная. В гавани — рыбные рестораны.',
            '亚历山大面朝地中海：亚历山大图书馆、建在古灯塔遗址上的盖特贝城堡和长长的海滨大道。港口边有许多海鲜餐馆。'],
 },
 'sinai': {
  'img': 'hurghada-hero', 'stay': '3-5',
  'kick': ['Red Sea and mountains', 'البحر الأحمر والجبال', 'Mer Rouge et montagnes', 'Rotes Meer und Berge', 'Красное море и горы', '红海与群山'],
  'tag': ['Coral reefs by day, desert stars by night', 'شعاب مرجانية بالنهار ونجوم الصحرا بالليل', 'Récifs de corail le jour, étoiles du désert la nuit', 'Korallenriffe am Tag, Wüstensterne in der Nacht', 'Коралловые рифы днём, звёзды пустыни ночью', '白天看珊瑚礁，夜晚看沙漠星空'],
  'reg': ['Sinai & Red Sea', 'سيناء والبحر الأحمر', 'Sinaï et mer Rouge', 'Sinai & Rotes Meer', 'Синай и Красное море', '西奈与红海'],
  'about': ['South Sinai and the Red Sea coast are for the water and the mountains: Ras Mohammed National Park, the Blue Hole at Dahab and Saint Catherine’s Monastery below Mount Sinai.',
            'جنوب سينا وساحل البحر الأحمر للمية والجبال: محمية رأس محمد، والبلو هول في دهب، ودير سانت كاترين تحت جبل موسى.',
            'Le Sud-Sinaï et la côte de la mer Rouge, c’est l’eau et la montagne : le parc national de Ras Mohammed, le Blue Hole de Dahab et le monastère Sainte-Catherine au pied du mont Sinaï.',
            'Südsinai und die Küste am Roten Meer stehen für Wasser und Berge: der Nationalpark Ras Mohammed, das Blue Hole in Dahab und das Katharinenkloster am Fuß des Mosesbergs.',
            'Южный Синай и побережье Красного моря — это вода и горы: национальный парк Рас-Мохаммед, Голубая дыра в Дахабе и монастырь Святой Екатерины у горы Синай.',
            '南西奈和红海海岸以海洋和群山闻名：穆罕默德角国家公园、达哈卜的蓝洞，以及西奈山下的圣凯瑟琳修道院。'],
 },
}
# Luxor experiences: information only (no prices, no availability, no booking button).
EXP = [
 ('balloons', 'balloons', ['Hot-air balloon at sunrise', 'منطاد مع شروق الشمس', 'Montgolfière au lever du soleil', 'Heißluftballon bei Sonnenaufgang', 'Воздушный шар на рассвете', '日出热气球'],
  ['Flights rise from the West Bank over the temples. They depend on the wind; fly only with licensed operators.', 'الرحلات بتطلع من البر الغربي فوق المعابد. بتعتمد على الريح؛ اطلع مع شركات مرخصة بس.', 'Les vols partent de la rive ouest au-dessus des temples. Ils dépendent du vent ; volez uniquement avec des opérateurs agréés.', 'Die Fahrten starten am Westufer über den Tempeln. Sie hängen vom Wind ab; nur mit lizenzierten Anbietern fliegen.', 'Полёты стартуют с западного берега над храмами и зависят от ветра; летайте только с лицензированными операторами.', '热气球从西岸升起，飞越神庙。是否起飞取决于风况；只选择持证运营商。']),
 ('memnon', 'memnon', ['Colossi of Memnon', 'تمثالا ممنون', 'Colosses de Memnon', 'Memnonkolosse', 'Колоссы Мемнона', '门农巨像'],
  ['Two giant seated statues of Amenhotep III, about 3,400 years old, on the road to the West Bank temples.', 'تمثالين قاعدين ضخام لأمنحتب التالت، عمرهم حوالي 3400 سنة، على طريق معابد البر الغربي.', 'Deux statues assises géantes d’Amenhotep III, vieilles d’environ 3 400 ans, sur la route des temples de la rive ouest.', 'Zwei riesige Sitzstatuen Amenophis’ III., rund 3.400 Jahre alt, am Weg zu den Tempeln des Westufers.', 'Две гигантские сидящие статуи Аменхотепа III возрастом около 3400 лет на пути к храмам западного берега.', '阿蒙霍特普三世的两座巨型坐像，约 3400 年历史，位于前往西岸神庙的路上。']),
 ('luxortemple', 'luxortemple', ['Luxor Temple after dark', 'معبد الأقصر بالليل', 'Le temple de Louxor de nuit', 'Luxor-Tempel bei Nacht', 'Луксорский храм ночью', '夜色中的卢克索神庙'],
  ['The temple is lit after sunset and stays open into the evening. Check the hours on its page.', 'المعبد بيتنوّر بعد المغرب وبيفضل فاتح بالليل. شوف المواعيد في صفحته.', 'Le temple est illuminé après le coucher du soleil et reste ouvert en soirée. Voir les horaires sur sa page.', 'Der Tempel wird nach Sonnenuntergang beleuchtet und ist abends geöffnet. Zeiten auf seiner Seite.', 'После заката храм подсвечивают, он открыт вечером. Часы работы — на его странице.', '日落后神庙亮起灯光，晚间开放。开放时间见其页面。']),
 ('felucca', 'aswanfelucca', ['Felucca on the Nile', 'فلوكة في النيل', 'Felouque sur le Nil', 'Feluke auf dem Nil', 'Фелука на Ниле', '尼罗河三桅帆船'],
  ['A sailing boat at sunset between the two banks. Agree the price and time before you board.', 'مركب شراعي وقت الغروب بين البرّين. اتفق على السعر والوقت قبل ما تركب.', 'Un voilier au coucher du soleil entre les deux rives. Convenez du prix et de la durée avant d’embarquer.', 'Ein Segelboot bei Sonnenuntergang zwischen den Ufern. Preis und Dauer vor dem Einsteigen vereinbaren.', 'Парусная лодка на закате между берегами. Договоритесь о цене и времени до посадки.', '日落时分在两岸之间乘帆船。上船前先谈好价格和时长。']),
]
TIPS = [
 ['Start the West Bank early: the Valley of the Kings is coolest before 10:00.', 'ابدأ البر الغربي بدري: وادي الملوك أبرد قبل الساعة 10.', 'Commencez la rive ouest tôt : la Vallée des Rois est plus fraîche avant 10 h.', 'Starten Sie früh am Westufer: Im Tal der Könige ist es vor 10 Uhr am kühlsten.', 'Начинайте с западного берега рано: в Долине царей прохладнее до 10:00.', '尽早去西岸：帝王谷上午 10 点前最凉爽。'],
 ['Cross the Nile by the public ferry or a licensed boat; agree taxi prices before the ride.', 'اعبر النيل بالمعدية أو مركب مرخص؛ واتفق على سعر التاكسي قبل الركوب.', 'Traversez le Nil en bac public ou en bateau agréé ; fixez le prix du taxi avant de monter.', 'Über den Nil mit der Fähre oder einem lizenzierten Boot; Taxipreis vorher vereinbaren.', 'Переправляйтесь паромом или на лицензированной лодке; цену такси оговаривайте заранее.', '乘公共渡轮或持证船只过河；上出租车前先谈好价格。'],
 ['Carry water, a hat and cash in small notes for tips and toilets.', 'خد معاك مية وبرنيطة وفكة للبقشيش والحمامات.', 'Prenez de l’eau, un chapeau et des petites coupures pour les pourboires et les toilettes.', 'Wasser, Hut und kleine Scheine für Trinkgeld und Toiletten mitnehmen.', 'Возьмите воду, шляпу и мелкие купюры на чаевые и туалеты.', '带上水、帽子和小面额现金，用于小费和厕所。'],
]
UI = {
 'cd8Over': ['Overview', 'نظرة عامة', 'Aperçu', 'Überblick', 'Обзор', '概览'],
 'cd8Top': ['Top attractions', 'أهم المعالم', 'Incontournables', 'Highlights', 'Главные места', '热门景点'],
 'cd8Do': ['Things to do', 'تعمل إيه', 'À faire', 'Erleben', 'Чем заняться', '游玩体验'],
 'cd8Food': ['Food & dining', 'أكل ومطاعم', 'Gastronomie', 'Essen & Trinken', 'Еда', '美食'],
 'cd8Tips': ['Travel tips', 'نصايح السفر', 'Conseils', 'Reisetipps', 'Советы', '旅行贴士'],
 'cd8Map': ['Map', 'الخريطة', 'Carte', 'Karte', 'Карта', '地图'],
 'cd8About': ['About {c}', 'عن {c}', 'À propos de {c}', 'Über {c}', 'О городе {c}', '关于{c}'],
 'cd8Stay': ['Suggested stay: {d} days', 'المدة المقترحة: {d} أيام', 'Séjour conseillé : {d} jours', 'Empfohlener Aufenthalt: {d} Tage', 'Рекомендуем: {d} дн.', '建议停留：{d} 天'],
 'cd8Plan': ['Plan your visit', 'خطط لزيارتك', 'Préparer la visite', 'Besuch planen', 'Спланировать визит', '规划行程'],
 'cd8PlanD': ['Pick days and stops in My Trip, or start from a ready-made plan.', 'اختار الأيام والأماكن في رحلتي، أو ابدأ من خطة جاهزة.', 'Choisissez jours et étapes dans Mon voyage, ou partez d’un plan tout prêt.', 'Tage und Stopps in Meine Reise wählen oder mit einem fertigen Plan starten.', 'Выберите дни и места в «Моей поездке» или начните с готового плана.', '在“我的行程”中选择日期和景点，或从现成方案开始。'],
 'cd8Gal': ['Photo gallery', 'معرض الصور', 'Galerie photo', 'Fotogalerie', 'Фотогалерея', '相册'],
 'cd8Prev': ['Previous photo', 'الصورة اللي قبل', 'Photo précédente', 'Vorheriges Foto', 'Предыдущее фото', '上一张'],
 'cd8Next': ['Next photo', 'الصورة اللي بعد', 'Photo suivante', 'Nächstes Foto', 'Следующее фото', '下一张'],
 'cd8MapT': ['Explore on the map', 'استكشف على الخريطة', 'Explorer sur la carte', 'Auf der Karte erkunden', 'Смотреть на карте', '在地图上探索'],
 'cd8DoN': ['For information only. Yalla does not sell these yet; prices and times come from the operator.', 'للمعلومة بس. يلا لسه مش بيبيعها؛ الأسعار والمواعيد من الشركة.', 'À titre d’information. Yalla ne les vend pas encore ; prix et horaires auprès de l’opérateur.', 'Nur zur Information. Yalla verkauft das noch nicht; Preise und Zeiten beim Anbieter.', 'Только для информации. Yalla пока это не продаёт; цены и время — у оператора.', '仅供参考。Yalla 暂不销售；价格和时间以运营商为准。'],
 'cd8FoodD': ['Taste koshary, ful, ta’ameya and fresh juice: our guide to Egyptian dishes shows what to order.', 'دوق الكشري والفول والطعمية والعصير الفريش: دليل الأكل المصري بيقولك تطلب إيه.', 'Goûtez koshari, foul, ta’ameya et jus frais : notre guide des plats égyptiens vous dit quoi commander.', 'Probieren Sie Koschari, Ful, Ta’amiya und frischen Saft: Unser Guide zu ägyptischen Gerichten hilft beim Bestellen.', 'Попробуйте кошари, фуль, таамею и свежие соки: наш гид по египетской кухне подскажет, что заказать.', '尝尝库莎丽、蚕豆泥、炸豆饼和鲜榨果汁：我们的埃及美食指南告诉你点什么。'],
 'cd8Rev': ['Visitor ratings', 'تقييمات الزوار', 'Avis des visiteurs', 'Besucherbewertungen', 'Оценки посетителей', '游客评分'],
 'cd8RevD': ['Yalla shows ratings only from visitors who stamped the place. Open a place to see its ratings or add yours.', 'يلا بيعرض تقييمات الزوار اللي ختموا المكان بس. افتح أي مكان تشوف تقييماته أو تضيف تقييمك.', 'Yalla n’affiche que les avis de visiteurs ayant tamponné le lieu. Ouvrez un lieu pour voir ou ajouter un avis.', 'Yalla zeigt nur Bewertungen von Besuchern, die den Ort gestempelt haben. Öffnen Sie einen Ort, um sie zu sehen oder selbst zu bewerten.', 'Yalla показывает только оценки посетителей, отметивших место. Откройте место, чтобы увидеть оценки или добавить свою.', 'Yalla 只显示在该地点盖过章的游客评分。打开地点即可查看或添加评分。'],
 'cd8More': ['More destinations', 'وجهات تانية', 'Autres destinations', 'Weitere Reiseziele', 'Другие направления', '更多目的地'],
 'cd8Region': ['Region', 'المنطقة', 'Région', 'Region', 'Регион', '地区'],
}

if __name__ == '__main__':
    out = {'dest': {}, 'exp': [], 'tips': []}
    for k, d in DEST.items():
        out['dest'][k] = {'img': d['img'], 'stay': d['stay'], **{f: dict(zip(L, d[f])) for f in ('kick', 'tag', 'reg', 'about')}}
    out['exp'] = [{'k': k, 'img': img, 'n': dict(zip(L, n)), 'd': dict(zip(L, dd))} for k, img, n, dd in EXP]
    out['tips'] = [dict(zip(L, x)) for x in TIPS]
    json.dump(out, open('web/src/data/DEST8.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    t3 = json.load(open('web/src/data/T3.json'))
    for i, l in enumerate(L[:2]):
        for k, v in UI.items(): t3[l][k] = v[i]
    json.dump(t3, open('web/src/data/T3.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for i, l in enumerate(L[2:], 2):
        p = f'lang/{l}-x.json'; d = json.load(open(p))
        for k, v in UI.items(): d[k] = v[i]
        json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('ok', len(DEST), 'destinations,', len(EXP), 'experiences')
