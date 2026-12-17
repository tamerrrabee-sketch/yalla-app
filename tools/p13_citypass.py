"""Phase 13: city stamps for the private Egypt passport.
Builds web/src/data/CITYPASS.json (cities, centres, radius, stamp style, which places belong to which city)
and merges the screen texts into T3.json (en/ar) and lang/<l>-x.json (fr/de/ru/zh).
Coordinates are approximate town centres (public map data); radius is how close (km) the phone must be to count."""
import json

L = ['en', 'ar', 'fr', 'de', 'ru', 'zh']
# key: names (6 languages), lat, lon, radius km, shape (c circle, r rectangle, o octagon, e oval), ink, motif
CITIES = [
    ('cairo', ['Cairo', 'القاهرة', 'Le Caire', 'Kairo', 'Каир', '开罗'], 30.0444, 31.2357, 28, 'c', '#9B1C1C', 'dome'),
    ('giza', ['Giza', 'الجيزة', 'Gizeh', 'Gizeh', 'Гиза', '吉萨'], 29.9870, 31.1700, 12, 'r', '#8A4B0F', 'pyramid'),
    ('alex', ['Alexandria', 'الإسكندرية', 'Alexandrie', 'Alexandria', 'Александрия', '亚历山大'], 31.2001, 29.9187, 30, 'o', '#1E3A8A', 'lighthouse'),
    ('rosetta', ['Rosetta', 'رشيد', 'Rosette', 'Rosette', 'Розетта', '罗塞塔'], 31.4044, 30.4164, 10, 'e', '#5B21B6', 'tablet'),
    ('fayoum', ['Fayoum', 'الفيوم', 'Fayoum', 'Fayyum', 'Файюм', '法尤姆'], 29.3084, 30.8428, 35, 'c', '#166534', 'wheel'),
    ('luxor', ['Luxor', 'الأقصر', 'Louxor', 'Luxor', 'Луксор', '卢克索'], 25.6872, 32.6396, 25, 'r', '#9B1C1C', 'columns'),
    ('edfu', ['Edfu', 'إدفو', 'Edfou', 'Edfu', 'Эдфу', '埃德富'], 24.9780, 32.8740, 12, 'o', '#8A4B0F', 'pylon'),
    ('kombo', ['Kom Ombo', 'كوم أمبو', 'Kôm Ombo', 'Kom Ombo', 'Ком-Омбо', '康翁波'], 24.4521, 32.9284, 12, 'e', '#0E6B6B', 'pylon'),
    ('aswan', ['Aswan', 'أسوان', 'Assouan', 'Assuan', 'Асуан', '阿斯旺'], 24.0889, 32.8998, 22, 'c', '#1E3A8A', 'sail'),
    ('abusimbel', ['Abu Simbel', 'أبو سمبل', 'Abou Simbel', 'Abu Simbel', 'Абу-Симбел', '阿布辛贝'], 22.3372, 31.6258, 20, 'r', '#8A4B0F', 'sun'),
    ('hurghada', ['Hurghada', 'الغردقة', 'Hurghada', 'Hurghada', 'Хургада', '赫尔格达'], 27.2579, 33.8116, 25, 'e', '#0E6B6B', 'fish'),
    ('elgouna', ['El Gouna', 'الجونة', 'El Gouna', 'El Gouna', 'Эль-Гуна', '古纳'], 27.3949, 33.6782, 8, 'o', '#1E3A8A', 'waves'),
    ('marsaalam', ['Marsa Alam', 'مرسى علم', 'Marsa Alam', 'Marsa Alam', 'Марса-Алам', '马萨阿拉姆'], 25.0676, 34.8790, 40, 'c', '#166534', 'waves'),
    ('sharm', ['Sharm El Sheikh', 'شرم الشيخ', 'Charm el-Cheikh', 'Scharm El-Scheich', 'Шарм-эш-Шейх', '沙姆沙伊赫'], 27.9158, 34.3299, 30, 'r', '#0E6B6B', 'fish'),
    ('dahab', ['Dahab', 'دهب', 'Dahab', 'Dahab', 'Дахаб', '达哈卜'], 28.5000, 34.5130, 15, 'c', '#5B21B6', 'waves'),
    ('stcatherine', ['Saint Catherine', 'سانت كاترين', 'Sainte-Catherine', 'Sankt Katharina', 'Санта-Катерина', '圣凯瑟琳'], 28.5559, 33.9760, 20, 'o', '#9B1C1C', 'mountain'),
    ('siwa', ['Siwa', 'سيوة', 'Siwa', 'Siwa', 'Сива', '锡瓦'], 29.2032, 25.5195, 40, 'e', '#166534', 'palm'),
    ('bahariya', ['Bahariya', 'الواحات البحرية', 'Bahariya', 'Bahariya', 'Бахария', '拜哈里耶'], 28.3500, 28.8600, 45, 'c', '#8A4B0F', 'dunes'),
    ('portsaid', ['Port Said', 'بورسعيد', 'Port-Saïd', 'Port Said', 'Порт-Саид', '塞得港'], 31.2653, 32.3019, 18, 'r', '#1E3A8A', 'anchor'),
    ('ismailia', ['Ismailia', 'الإسماعيلية', 'Ismaïlia', 'Ismailia', 'Исмаилия', '伊斯梅利亚'], 30.5965, 32.2715, 18, 'o', '#5B21B6', 'ship'),
]
# Places in the app and the city stamp they give when the visitor stamps them.
PLACE_CITY = {
    'pyramids': 'giza', 'gem': 'giza', 'saqqara': 'giza', 'atm': 'giza',
    'khan': 'cairo', 'azhar': 'cairo', 'coptic': 'cairo', 'tahrir': 'cairo', 'felucca': 'cairo', 'citadel': 'cairo',
    'koshary': 'cairo', 'pharmacy': 'cairo', 'hospital': 'cairo',
    'karnak': 'luxor', 'luxortemple': 'luxor', 'kings': 'luxor', 'hatshepsut': 'luxor',
    'philae': 'aswan', 'nubia': 'aswan', 'abusimbel': 'abusimbel', 'komombo': 'kombo',
    'bibalex': 'alex', 'qaitbay': 'alex', 'alexmuseum': 'alex',
    'rasmohammed': 'sharm', 'sharmmuseum': 'sharm', 'bluehole': 'dahab', 'stcatherine': 'stcatherine',
}

UI = {
    'cpT': ['City stamps', 'أختام المدن', 'Tampons des villes', 'Stadtstempel', 'Штампы городов', '城市印章'],
    'cpBook': ['My Egypt passport', 'جواز سفري في مصر', "Mon passeport d'Égypte", 'Mein Ägypten-Pass', 'Мой паспорт Египта', '我的埃及护照'],
    'cpCount': ['{n} of {m} cities', '{n} من {m} مدينة', '{n} sur {m} villes', '{n} von {m} Städten', '{n} из {m} городов', '{m} 个城市中的 {n} 个'],
    'cpHolder': ['Holder', 'صاحب الجواز', 'Titulaire', 'Inhaber', 'Владелец', '持有人'],
    'cpPrivate': ['Private: your stamps stay on this phone. Yalla never sees where you were.',
                  'خاص: أختامك بتفضل على موبايلك بس. يلا عمره ما بيعرف إنت كنت فين.',
                  'Privé : vos tampons restent sur ce téléphone. Yalla ne voit jamais où vous étiez.',
                  'Privat: Ihre Stempel bleiben auf diesem Handy. Yalla sieht nie, wo Sie waren.',
                  'Личное: штампы хранятся только на этом телефоне. Yalla не видит, где вы были.',
                  '私密：印章只保存在这部手机上。Yalla 不会知道您去过哪里。'],
    'cpKeep': ['A keepsake, not an official travel document.', 'تذكار، مش مستند سفر رسمي.',
               'Un souvenir, pas un document de voyage officiel.', 'Ein Andenken, kein amtliches Reisedokument.',
               'Сувенир, а не официальный документ.', '这是纪念品，不是官方旅行证件。'],
    'cpHere': ["Stamp the city I'm in", 'اختم المدينة اللي أنا فيها', 'Tamponner la ville où je suis', 'Stadt stempeln, in der ich bin',
               'Поставить штамп города, где я сейчас', '为我所在的城市盖章'],
    'cpHereD': ['Uses your location once. Only the city and the date are kept.', 'بيستخدم مكانك مرة واحدة. بيتحفظ اسم المدينة والتاريخ بس.',
                'Utilise votre position une fois. Seuls la ville et la date sont gardées.',
                'Nutzt Ihren Standort einmal. Gespeichert werden nur Stadt und Datum.',
                'Местоположение используется один раз. Сохраняются только город и дата.', '只使用一次您的位置。只保存城市和日期。'],
    'cpLocating': ['Finding your city…', 'بندوّر على مدينتك…', 'Recherche de votre ville…', 'Ihre Stadt wird gesucht…', 'Ищем ваш город…', '正在查找您所在的城市…'],
    'cpGot': ['Stamped: {c}', 'اتختمت: {c}', 'Tamponné : {c}', 'Gestempelt: {c}', 'Штамп поставлен: {c}', '已盖章：{c}'],
    'cpAlso': ['City stamp added: {c}', 'اتضاف ختم مدينة: {c}', 'Tampon de ville ajouté : {c}', 'Stadtstempel hinzugefügt: {c}',
               'Добавлен штамп города: {c}', '已添加城市印章：{c}'],
    'cpAlready': ['{c} is already in your passport', '{c} موجودة في جوازك من قبل', '{c} est déjà dans votre passeport',
                  '{c} ist schon in Ihrem Pass', '{c} уже есть в вашем паспорте', '{c} 已在您的护照中'],
    'cpNone': ["You're not near any city on the list. Try again when you arrive.", 'إنت مش قريب من أي مدينة في القايمة. جرّب تاني لما توصل.',
               "Vous n'êtes près d'aucune ville de la liste. Réessayez à votre arrivée.",
               'Sie sind in keiner Stadt der Liste. Versuchen Sie es bei der Ankunft erneut.',
               'Рядом нет городов из списка. Попробуйте снова по прибытии.', '您不在列表中任何城市附近。到达后再试一次。'],
    'cpNoLoc': ['Location is off. Turn it on for Yalla, or add the city by hand.', 'الموقع مقفول. افتحه ليلا، أو ضيف المدينة بإيدك.',
                'La localisation est désactivée. Activez-la pour Yalla ou ajoutez la ville à la main.',
                'Standort ist aus. Schalten Sie ihn für Yalla ein oder fügen Sie die Stadt von Hand hinzu.',
                'Геолокация выключена. Включите её для Yalla или добавьте город вручную.', '定位已关闭。请为 Yalla 开启定位，或手动添加城市。'],
    'cpNot': ['Not yet', 'لسه', 'Pas encore', 'Noch nicht', 'Ещё нет', '尚未'],
    'cpHand': ['Add by hand', 'ضيفها بإيدك', 'Ajouter à la main', 'Von Hand hinzufügen', 'Добавить вручную', '手动添加'],
    'cpHandD': ['For a city you visited with location off. The stamp shows it was added by hand.',
                'لمدينة زرتها والموقع كان مقفول. الختم هيبيّن إنه اتضاف بالإيد.',
                'Pour une ville visitée sans localisation. Le tampon indique un ajout à la main.',
                'Für eine Stadt, die Sie ohne Standort besucht haben. Der Stempel zeigt, dass er von Hand kam.',
                'Для города, где вы были без геолокации. На штампе будет видно, что он добавлен вручную.',
                '用于未开定位时去过的城市。印章会显示为手动添加。'],
    'cpRemove': ['Remove stamp', 'شيل الختم', 'Retirer le tampon', 'Stempel entfernen', 'Удалить штамп', '删除印章'],
    'cpRemoved': ['Stamp removed', 'الختم اتشال', 'Tampon retiré', 'Stempel entfernt', 'Штамп удалён', '印章已删除'],
    'cpClose': ['Close', 'اقفل', 'Fermer', 'Schließen', 'Закрыть', '关闭'],
    'cpOn': ['Stamped {d}', 'اتختمت {d}', 'Tamponné le {d}', 'Gestempelt am {d}', 'Штамп от {d}', '{d} 盖章'],
    'cpHow_gps': ['by location', 'بالموقع', 'par localisation', 'per Standort', 'по геолокации', '通过定位'],
    'cpHow_place': ['from a place you stamped', 'من مكان ختمته', 'via un lieu tamponné', 'über einen gestempelten Ort', 'по отмеченному месту', '来自已盖章的地点'],
    'cpHow_hand': ['added by hand', 'اتضافت بالإيد', 'ajouté à la main', 'von Hand hinzugefügt', 'добавлен вручную', '手动添加'],
    'cpByHand': ['BY HAND', 'باليد', 'À LA MAIN', 'VON HAND', 'ВРУЧНУЮ', '手动'],
    'cpSave': ['Save passport image', 'احفظ صورة الجواز', "Enregistrer l'image du passeport", 'Pass als Bild speichern',
               'Сохранить изображение паспорта', '保存护照图片'],
    'cpEmpty': ['Your first stamp is waiting. Tap the button when you reach a city, or add one by hand.',
                'أول ختم مستنيك. دوس على الزرار لما توصل مدينة، أو ضيفها بإيدك.',
                'Votre premier tampon vous attend. Touchez le bouton en arrivant dans une ville, ou ajoutez-la à la main.',
                'Ihr erster Stempel wartet. Tippen Sie bei Ankunft in einer Stadt auf den Knopf oder fügen Sie ihn von Hand hinzu.',
                'Ваш первый штамп ждёт. Нажмите кнопку, когда приедете в город, или добавьте его вручную.',
                '您的第一个印章在等着您。到达城市时点按按钮，或手动添加。'],
    'cpPlaces': ['Place stamps', 'أختام الأماكن', 'Tampons des lieux', 'Ortsstempel', 'Штампы мест', '地点印章'],
    'cpOpen': ['Open my passport', 'افتح جوازي', 'Ouvrir mon passeport', 'Meinen Pass öffnen', 'Открыть мой паспорт', '打开我的护照'],
    'cpEgypt': ['EGYPT', 'مصر', 'ÉGYPTE', 'ÄGYPTEN', 'ЕГИПЕТ', '埃及'],
}

if __name__ == '__main__':
    data = {'cities': [{'k': k, 'n': dict(zip(L, n)), 'la': la, 'lo': lo, 'r': r, 's': s, 'ink': ink, 'm': m}
                       for k, n, la, lo, r, s, ink, m in CITIES], 'place': PLACE_CITY}
    assert len({c[0] for c in CITIES}) == len(CITIES)
    assert all(v in {c[0] for c in CITIES} for v in PLACE_CITY.values())
    json.dump(data, open('web/src/data/CITYPASS.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    t3 = json.load(open('web/src/data/T3.json'))
    for i, l in enumerate(L[:2]):
        for k, v in UI.items(): t3[l][k] = v[i]
    json.dump(t3, open('web/src/data/T3.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    for i, l in enumerate(L[2:], 2):
        p = f'lang/{l}-x.json'; d = json.load(open(p))
        for k, v in UI.items(): d[k] = v[i]
        json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('ok', len(CITIES), 'cities,', len(UI), 'texts')
