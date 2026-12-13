# iteration 8 texts: "Right now" proactive suggestions. key -> (en, ar, fr, de, ru, zh)
X = {
'nowT': ("Right now", "دلوقتي", "En ce moment", "Gerade jetzt", "Прямо сейчас", "此刻"),
'nwClose': ("{p} closes at {t}. Go now or plan it for tomorrow.", "{p} بيقفل الساعة {t}. روح دلوقتي أو خليه لبكرة.", "{p} ferme à {t}. Allez-y maintenant ou prévoyez-le demain.", "{p} schließt um {t}. Jetzt hin oder für morgen planen.", "{p} закрывается в {t}. Успейте сейчас или запланируйте на завтра.", "{p} 将于 {t} 关闭，现在去或安排到明天。"),
'nwGold': ("Golden hour starts at {t}. The best light for photos.", "الساعة الذهبية بتبدأ {t}. أحلى إضاءة للصور.", "L’heure dorée commence à {t}. La plus belle lumière pour les photos.", "Die goldene Stunde beginnt um {t}. Bestes Fotolicht.", "Золотой час начнётся в {t}. Лучший свет для фото.", "黄金时刻将于 {t} 开始，拍照光线最佳。"),
'nwEve': ("Good for this evening: {p} is open until {t}.", "حلو للسهرة: {p} فاتح لحد {t}.", "Idéal ce soir : {p} est ouvert jusqu’à {t}.", "Gut für heute Abend: {p} hat bis {t} geöffnet.", "На вечер: {p} открыт до {t}.", "今晚推荐：{p} 营业至 {t}。"),
'nwEarly': ("Beat the crowds: {p} opens at {t}.", "اسبق الزحمة: {p} بيفتح الساعة {t}.", "Évitez la foule : {p} ouvre à {t}.", "Vor den Massen da sein: {p} öffnet um {t}.", "Опередите толпы: {p} открывается в {t}.", "避开人潮：{p} {t} 开门。"),
'nwPlan': ("No plan for today yet? Build one in 10 seconds.", "لسه معندكش خطة للنهارده؟ اعمل واحدة في ١٠ ثواني.", "Pas encore de programme aujourd’hui ? Créez-en un en 10 secondes.", "Noch kein Plan für heute? In 10 Sekunden erstellt.", "Ещё нет плана на сегодня? Составьте за 10 секунд.", "今天还没有计划？10 秒生成一个。"),
'nwHeat': ("Hot today ({t}). Visit outdoor sites before 11:00 and carry water.", "الجو حر النهارده ({t}). زور الأماكن المفتوحة قبل ١١ وخد معاك مية.", "Il fait chaud aujourd’hui ({t}). Visitez les sites en plein air avant 11 h et emportez de l’eau.", "Heute heiß ({t}). Freiluftstätten vor 11 Uhr besuchen und Wasser mitnehmen.", "Сегодня жарко ({t}). Посещайте открытые места до 11:00 и берите воду.", "今天炎热（{t}）。请在 11:00 前参观户外景点并带水。"),
'exNone': ("No places match these filters.", "مفيش أماكن مطابقة للفلاتر دي.", "Aucun lieu ne correspond à ces filtres.", "Keine Orte passen zu diesen Filtern.", "Нет мест по этим фильтрам.", "没有符合筛选条件的地点。"),
'exClear': ("Clear filters", "امسح الفلاتر", "Effacer les filtres", "Filter löschen", "Сбросить фильтры", "清除筛选"),
'exShow': ("Showing {n}", "بيعرض {n}", "{n} affichés", "{n} angezeigt", "Показано: {n}", "显示 {n} 个"),
'seaMed': ("Mediterranean", "البحر المتوسط", "Méditerranée", "Mittelmeer", "Средиземное море", "地中海"),
'seaRed': ("Red Sea", "البحر الأحمر", "Mer Rouge", "Rotes Meer", "Красное море", "红海"),
'bkHowT': ("How booking works", "الحجز بيمشي إزاي", "Comment réserver", "So funktioniert die Buchung", "Как работает бронирование", "预订流程"),
'bkHow1': ("Pick a verified guide or driver", "اختار مرشد أو سواق متراجع عليه", "Choisissez un guide ou chauffeur vérifié", "Wählen Sie einen geprüften Guide oder Fahrer", "Выберите проверенного гида или водителя", "选择经过审核的导游或司机"),
'bkHow2': ("See the fixed price before you book", "شوف السعر الثابت قبل ما تحجز", "Voyez le prix fixe avant de réserver", "Sehen Sie den Festpreis vor der Buchung", "Узнайте фиксированную цену до бронирования", "预订前即可看到固定价格"),
'bkHow3': ("Give your 4-digit code only when the service starts", "ادّي الكود بتاعك (٤ أرقام) بس لما الخدمة تبدأ", "Donnez votre code à 4 chiffres seulement au début du service", "Geben Sie Ihren 4-stelligen Code erst bei Leistungsbeginn", "Сообщайте 4-значный код только в начале услуги", "服务开始时再提供 4 位代码"),
'bgDone': ("{a} of {b} done", "{a} من {b} خلصوا", "{a} sur {b} faits", "{a} von {b} erledigt", "Готово {a} из {b}", "已完成 {a}/{b}"),
}
OVERRIDE = {}
