import { S } from '../legacy/app.js';

// Navigation and editorial copy kept together so new entry points work in every app language.
const COPY = {
  en: ['Tools', 'Trip', 'Start here', 'Today in Egypt', 'Arriving in Egypt', 'From the airport to your first stop', 'Food, stays & more', 'Restaurants, hotels and more trip details', 'Getting around', 'Find your way by road, rail or metro', 'Bookmarked tools', 'Search or browse by category', 'Filter places'],
  ar: ['الأدوات', 'رحلتي', 'ابدأ من هنا', 'مصر اليوم', 'الوصول إلى مصر', 'من المطار إلى محطتك الأولى', 'الأكل والإقامة والمزيد', 'مطاعم وفنادق وتفاصيل رحلتك', 'التنقّل', 'اعرف طريقك بالسيارة أو القطار أو المترو', 'أدواتك المحفوظة', 'ابحث أو تصفّح حسب الفئة', 'تصفية الأماكن'],
  fr: ['Outils', 'Voyage', 'Pour commencer', 'Aujourd’hui en Égypte', 'Arriver en Égypte', 'De l’aéroport à votre première étape', 'Repas, séjours et plus', 'Restaurants, hôtels et autres infos de voyage', 'Se déplacer', 'En voiture, en train ou en métro', 'Outils enregistrés', 'Recherchez ou parcourez les catégories', 'Filtrer les lieux'],
  de: ['Tools', 'Reise', 'Hier geht’s los', 'Heute in Ägypten', 'Ankunft in Ägypten', 'Vom Flughafen zum ersten Stopp', 'Essen, Hotels und mehr', 'Restaurants, Hotels und Reisetipps', 'Unterwegs', 'Mit Auto, Zug oder Metro ans Ziel', 'Gespeicherte Tools', 'Suchen oder Kategorien durchsuchen', 'Orte filtern'],
  ru: ['Сервисы', 'Поездка', 'С чего начать', 'Сегодня в Египте', 'Прибытие в Египет', 'Из аэропорта до первой остановки', 'Еда, жильё и не только', 'Рестораны, отели и детали поездки', 'Транспорт', 'Маршруты на авто, поезде и метро', 'Сохранённые сервисы', 'Поиск или просмотр по категориям', 'Фильтры мест'],
  zh: ['工具', '行程', '从这里开始', '埃及今日', '抵达埃及', '从机场前往第一站', '餐饮、住宿及更多', '餐厅、酒店和其他行程信息', '交通出行', '了解公路、铁路和地铁出行方式', '已保存的工具', '搜索或按类别浏览', '筛选地点'],
};
const KEYS = ['tools', 'trip', 'start', 'today', 'arrival', 'arrivalInfo', 'more', 'moreInfo', 'move', 'moveInfo', 'bookmarks', 'toolsSub', 'filter'];
export const visitorCopy = key => (COPY[S.lang] || COPY.en)[KEYS.indexOf(key)];
