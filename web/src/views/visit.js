/* Screen "visit": the next steps for the purpose chosen at the start (Settings → Change my trip).
   Medical visit: specialties (each opens Google Maps for that specialty in the visitor's city) and hospitals that treat
   international patients, with their accreditation as published (checked December 2026). No medical advice.
   Study visit: the government's official Study in Egypt portal, subjects (each searches that portal) and universities.
   Any other purpose: a pointer to where it is set. Sources: docs/VISITOR_REQUESTS_2026-12.md */
import { CITY_KEYS, S, V, esc, ic, t, topbar, view } from '../legacy/app.js';
const CITY_EN = { cairo: 'Cairo', luxor: 'Luxor', aswan: 'Aswan', alex: 'Alexandria', sinai: 'Sharm El Sheikh' };
const SPEC = { card: 'cardiology', orth: 'orthopedic', ivf: 'IVF fertility', dent: 'dental', eye: 'eye LASIK', cos: 'cosmetic surgery', onc: 'oncology', tx: 'transplant' };
const HOSP9 = [
  { n: { en: 'Dar Al Fouad Hospital', ar: 'مستشفى دار الفؤاد' }, a: { en: '6th of October City, Giza', ar: 'مدينة 6 أكتوبر، الجيزة' }, d: 'hs9_daf', web: 'https://daralfouad.org', q: 'Dar Al Fouad Hospital 6th of October' },
  { n: { en: 'As-Salam International Hospital', ar: 'مستشفى السلام الدولي' }, a: { en: 'Maadi, Cairo', ar: 'المعادي، القاهرة' }, d: 'hs9_asi', q: 'As-Salam International Hospital Maadi Cairo' },
  { n: { en: 'Cleopatra Hospital', ar: 'مستشفى كليوباترا' }, a: { en: 'Heliopolis, Cairo', ar: 'مصر الجديدة، القاهرة' }, d: 'hs9_cle', q: 'Cleopatra Hospital Heliopolis Cairo' },
];
const FIELD = { med: 'medicine', den: 'dentistry', pha: 'pharmacy', eng: 'engineering', cs: 'computer science', bus: 'business', ara: 'Arabic Islamic studies' };
const UNI = [
  { n: { en: 'Cairo University', ar: 'جامعة القاهرة' }, a: { en: 'Giza', ar: 'الجيزة' }, k: 'un9_pub', web: 'https://cu.edu.eg' },
  { n: { en: 'Ain Shams University', ar: 'جامعة عين شمس' }, a: { en: 'Abbassia, Cairo', ar: 'العباسية، القاهرة' }, k: 'un9_pub', web: 'https://www.asu.edu.eg' },
  { n: { en: 'Alexandria University', ar: 'جامعة الإسكندرية' }, a: { en: 'Alexandria', ar: 'الإسكندرية' }, k: 'un9_pub', web: 'https://alexu.edu.eg' },
  { n: { en: 'Al-Azhar University', ar: 'جامعة الأزهر' }, a: { en: 'Cairo', ar: 'القاهرة' }, k: 'un9_azh', web: 'https://www.azhar.edu.eg' },
  { n: { en: 'The American University in Cairo', ar: 'الجامعة الأمريكية بالقاهرة' }, a: { en: 'New Cairo', ar: 'القاهرة الجديدة' }, k: 'un9_pri', web: 'https://www.aucegypt.edu' },
  { n: { en: 'German University in Cairo', ar: 'الجامعة الألمانية بالقاهرة' }, a: { en: 'New Cairo', ar: 'القاهرة الجديدة' }, k: 'un9_pri', web: 'https://www.guc.edu.eg' },
  { n: { en: 'The British University in Egypt', ar: 'الجامعة البريطانية في مصر' }, a: { en: 'El Shorouk City', ar: 'مدينة الشروق' }, k: 'un9_pri', web: 'https://www.bue.edu.eg' },
];
const PORTAL = 'https://study-in-egypt.gov.eg';
const maps = q => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
const web = q => 'https://www.google.com/search?q=' + encodeURIComponent(q);
const NL = o => (S.lang === 'ar' && o.ar) || o.en;   // proper names: Arabic when the app is in Arabic, else the English name
const ext = (href, label, cls = 'pill') => `<a class="${cls}" href="${esc(href)}" target="_blank" rel="noopener">${label}</a>`;
const cityNow = () => (CITY_KEYS.includes(view.p.id) && CITY_EN[view.p.id] ? view.p.id : 'cairo');
function medical() {
  const c = cityNow();
  return `<section class="card stack" aria-labelledby="vs9m"><h2 id="vs9m" class="sec-title" style="margin:0">${ic('cross', 'currentColor', 18)} ${t('purpose_medical')}</h2>
  <p class="small" style="margin:0;line-height:1.5">${t('vs9MedD')}</p>
  <div class="xs muted">${t('e9City')}</div><div class="row wrap">${CITY_KEYS.map(x => `<button class="pill ${x === c ? 'on' : ''}" data-act="e9c" data-v="${x}" aria-pressed="${x === c}">${t('city_' + x)}</button>`).join('')}</div>
  <h3 class="b small" style="margin:4px 0 0">${t('vs9Spec')}</h3><div class="row wrap vs9chips">${Object.keys(SPEC).map(k => ext(maps(`${SPEC[k]} hospital ${CITY_EN[c]} Egypt`), t('sp9_' + k))).join('')}</div>
  <div class="xs muted">${t('vs9SpecN', { c: t('city_' + c) })}</div></section>
 <section class="stack" aria-labelledby="vs9h"><h2 id="vs9h" class="sec-title" style="margin:0">${t('vs9Hosp')}</h2>
  ${HOSP9.map(h => `<article class="card vs9row"><div class="b">${esc(NL(h.n))}</div><div class="xs muted">${esc(NL(h.a))}</div><div class="small">${t(h.d)}</div><div class="row wrap">${ext(maps(h.q), `${ic('pin', 'currentColor', 16)} ${t('vs9Map')}`)}${h.web ? ext(h.web, t('vs9Web')) : ''}</div></article>`).join('')}
  <div class="xs muted">${t('vs9Chk')}</div></section>
 <div class="row wrap"><button class="btn sec" data-act="go" data-v="medplan">${t('md8T')}</button><button class="btn sec" data-act="go" data-v="care">${t('careT')}</button></div>`;
}
function study() {
  return `<section class="card stack" aria-labelledby="vs9s"><h2 id="vs9s" class="sec-title" style="margin:0">${ic('cap', 'currentColor', 18)} ${t('purpose_study')}</h2>
  <p class="small" style="margin:0;line-height:1.5">${t('vs9StuD')}</p>
  ${ext(PORTAL, t('vs9Portal'), 'btn')}
  <h3 class="b small" style="margin:4px 0 0">${t('vs9Fields')}</h3><div class="row wrap vs9chips">${Object.keys(FIELD).map(k => ext(web(`site:study-in-egypt.gov.eg ${FIELD[k]}`), t('fd9_' + k))).join('')}</div>
  <div class="xs muted">${t('vs9FieldN')}</div></section>
 <section class="stack" aria-labelledby="vs9u"><h2 id="vs9u" class="sec-title" style="margin:0">${t('vs9Uni')}</h2>
  ${UNI.map(u => `<article class="card vs9row"><div class="b">${esc(NL(u.n))}</div><div class="xs muted">${esc(NL(u.a))}</div><div class="small">${t(u.k)}</div><div class="row wrap">${ext(u.web, t('vs9Web'))}${ext(maps(u.n.en + ' Egypt'), `${ic('pin', 'currentColor', 16)} ${t('vs9Map')}`)}</div></article>`).join('')}
  <div class="xs muted">${t('x9Src')}</div></section>`;
}
export function install_visit_1() {
  // Jan 2027: photo cards to pick the visit purpose right here, instead of a pointer to Settings.
  const card = (img, alt, title, desc, attrs, on) => `<button class="vs9pick${on ? ' on' : ''}" ${attrs} aria-pressed="${on ? 'true' : 'false'}">${img ? `<img src="photos/${img}.webp" alt="${esc(alt)}" loading="lazy" width="900" height="600">` : `<span class="vs9ph" aria-hidden="true">${ic('cross', '#fff', 40)}</span>`}<span class="vs9g" aria-hidden="true"></span><span class="vs9pt"><b>${title}</b><small>${desc}</small></span></button>`;
  const chooser = p => `<section class="stack" aria-labelledby="vs9q"><h2 id="vs9q" class="sec-title" style="margin:0">${t('vs9Pick')}</h2><p class="small muted" style="margin:0">${t('vs9PickD')}</p>
   ${card('pyramids', 'Pyramids of Giza', t('vs9Tour'), t('vs9TourD'), 'data-act="setP" data-k="purpose" data-v="ancient"', ['ancient', 'sea', 'family', 'business'].includes(p))}
   ${card('', '', t('purpose_medical'), t('vs9MedShort'), 'data-act="setP" data-k="purpose" data-v="medical"', false)}
   ${card('bibalex', 'Bibliotheca Alexandrina', t('purpose_study'), t('vs9StuShort'), 'data-act="setP" data-k="purpose" data-v="study"', false)}
   ${['ancient', 'sea', 'family', 'business'].includes(p) ? `<button class="btn" data-act="nav" data-v="explore">${t('exploreT')}</button>` : ''}</section>`;
  V.visit = () => {
    const p = S.profile.purpose;
    const body = p === 'medical' ? medical() : p === 'study' ? study() : chooser(p);
    return topbar(t('vs9T')) + `<main class="stack vs9">${body}<button class="btn sec" data-act="redoOb">${t('chTrip')}</button></main>`;
  };
}
