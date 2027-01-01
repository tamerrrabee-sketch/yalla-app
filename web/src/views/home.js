/* A cinematic lead, practical shortcuts, one destination gallery and named details. */
import { CITY_KEYS, L, LIVE, LOGO, LSHORT, PHOTOS, PHR, PHRASES, PLACES, S, V, egp, esc, homeCity, homeExtras, homeExtras2, homeExtras3, homeV9, heroV9, ic, installCard, nowCard, t, thumbBg, tickerV12 } from '../legacy/app.js';
import { discoverBand } from './discover.js';
import { ARR8, askCard, destCards, themeTiles, trustBand } from './premium8.js';
import { alertsHome, inboxBar, inboxCount } from './alerts.js';
import { visitorCopy as copy } from './visitor-ui.js';

export function install_home_1() {
  V.home = () => {
    const purpose = S.profile.purpose;
    const visit = purpose === 'medical' || purpose === 'study';
    const today = (S.itin[0] || []).filter(a => PLACES[a.id]);
    const services = [['food','qa_eat','eat'],['bed','qa_stay','stay'],['guide','qa_guides','guides'],['doc','qa_visa','visa'],['tag','qa_price','price'],['list','bookingsT','bookings'],['flag','cpT','citypass'],['heart','qa_care','care']];
    if (!visit) services.push(['cap','vs9T','visit']);
    const tripLinks = [['trip', 'trip', t('mytrip'), t('homeTripD'), 'nav'], ['arrival', 'plane', copy('arrival'), copy('arrivalInfo'), 'go'], ['move', 'car', copy('move'), copy('moveInfo'), 'go']];
    return `<div class="top yalla-home-top"><img src="${LOGO}" alt="Yalla"><div style="flex:1"></div><button class="iconbtn" data-act="go" data-v="settings" aria-label="${t('settings')}">${ic('gear')}</button><button class="lang" data-act="lang" aria-label="${t('language')}: ${LSHORT[S.lang] || 'EN'}">${ic('globe','currentColor',16)} ${LSHORT[S.lang] || 'EN'}</button></div>
    <main class="home-story yalla-home">${heroV9()}${alertsHome()}${inboxCount() ? inboxBar() : ''}
    ${visit ? `<button class="ask8bar vs9bar" data-act="go" data-v="visit">${ic(purpose === 'medical' ? 'cross' : 'cap','currentColor',20)}<span><b>${t('vs9T')}</b><span>${t(purpose === 'medical' ? 'vs9CardMed' : 'vs9CardStu')}</span></span></button>` : ''}
    <div class="hm9seg" role="group" aria-label="${t('vs9Pick')}">${[['ancient','temple','vs9Tour'],['medical','cross','purpose_medical'],['study','cap','purpose_study']].map(([v,i,k])=>{const on=v==='ancient'?!visit:purpose===v;return `<button data-act="setP" data-k="purpose" data-v="${v}" aria-pressed="${on}" class="${on?'on':''}">${ic(i,'currentColor',18)}<span>${t(k)}</span></button>`}).join('')}</div>
    <section class="hm9tiles" aria-labelledby="home-shortcuts-title"><h2 class="sr8" id="home-shortcuts-title">${copy('start')}</h2>
    ${[['nav','trip','own-luxor','trip',t('mytrip'),t('homeTripD')],['go','move','nileview','car',copy('move'),copy('moveInfo')],['go','price','khan','scale',t('priceT'),t('hm9FairD')]].map(([act,v,ph,i,label,d])=>`<button class="home-quick hm9t" data-act="${act}" data-v="${v}"><img src="photos/${ph}.webp" alt="" loading="lazy" decoding="async" width="900" height="600"><span class="hm9ts" aria-hidden="true"></span><span class="hm9ti" aria-hidden="true">${ic(i,'currentColor',19)}</span><span class="hm9tl"><b>${label}</b><small>${d}</small></span></button>`).join('')}
    <button class="hm9t hm9sos" data-act="nav" data-v="help"><span class="hm9ti" aria-hidden="true">${ic('phone','currentColor',19)}</span><span class="hm9tl"><b>SOS</b><small>${t('hm9SosD')}</small></span></button></section>
    ${startIn()}
    ${localCard()}
    <section class="yalla-destinations hm9dest" aria-label="${t('d8ExT')}"><div class="sech d8h"><h2 class="sec-title">${t('hm9Next')}</h2><button class="pill" data-act="nav" data-v="explore">${t('hm9AllCities')}</button></div>${destCards(6,false)}</section>
    ${askCard()}
    <details class="travel-disclosure yalla-services" data-home-more><summary><span><b>${copy('more')}</b><small>${copy('moreInfo')}</small></span></summary><div class="disclosure-content"><div class="grid3 yalla-services-grid">${services.map(([i,k,v]) => `<button class="qa" data-act="go" data-v="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>${themeTiles()}${discoverBand()}${trustBand()}${homeV9({ featureOnly: true })}${homeExtras3()}${homeExtras2()}${homeExtras()}<div class="card"><div class="b">${t('free6')}</div><p class="small muted">${t('free6d')}</p><button class="btn sm" data-act="addPlan">${t('addPlan')}</button></div>${installCard()}</div></details>
    <details class="travel-disclosure yalla-today" data-home-today><summary><span><b>${copy('today')}</b></span></summary><div class="disclosure-content">${tickerV12()}${nowCard()}
    <div class="row between"><div class="sec-title">${t('today')}</div><button class="pill" data-act="nav" data-v="trip">${t('seeTrip')}</button></div>
    ${today.length ? `<div class="rail todayr">${today.map(a=>{const pl=PLACES[a.id];return `<button class="tdc" data-act="place" data-id="${a.id}"><span class="tdi" style="${thumbBg(a.id,pl.color)}"></span><span class="pgrad"></span><span class="tdt ltr">${a.time}</span><span class="tdn">${esc(L(pl))}</span><span class="tda">${esc(L(pl.area))}</span></button>`;}).join('')}</div>` : `<div class="card empty">${t('nothingToday')}</div>`}
    ${LIVE.max == null ? '' : LIVE.max >= 35 ? `<div class="warn yalla-weather">${ic('sun','#8A2E0A',22)}<div><b>${t('heatT')} · ${t('wxToday')} <span class="ltr">${LIVE.max}°C</span></b><br>${t('heatTip')}${LIVE.temp != null ? ` <span class="muted">· ${t('liveTemp')} <span class="ltr">${LIVE.temp}°C</span></span>` : ''}</div></div>` : `<div class="info yalla-weather">${ic('sun','#0A4F4D',22)}<div><b>${t('wxGiza')}${LIVE.temp != null ? ` · ${t('wxNow')} <span class="ltr">${LIVE.temp}°C</span>` : ''}</b><br>${t('wxRange')} <span class="ltr">${LIVE.min}–${LIVE.max}°C</span> · ${t(LIVE.max >= 28 ? 'wxWarm' : LIVE.max >= 20 ? 'wxMild' : 'wxCool')}</div></div>`}</div></details></main>`;
  };
}

/* Jan 2027 redesign: arch-framed sights for the visitor's city and a one-phrase card. Real data only. */
export function startIn() {
  const c = homeCity();
  const keys = Object.keys(PLACES).filter(k => (PLACES[k].city || 'cairo') === c && PHOTOS[k] && !PHOTOS[k].ill && PLACES[k].cat === 'sight').slice(0, 6);
  if (!keys.length) return '';
  return `<section class="hm9start" aria-labelledby="hm9s-h"><div class="sech"><h2 class="sec-title" id="hm9s-h">${t('hm9Start', { c: t('city_' + c) })}</h2><button class="pill" data-act="nav" data-v="explore">${t('seeAll')}</button></div>
  <div class="hm9rail">${keys.map(k => { const p = PLACES[k]; return `<button class="hm9a" data-act="place" data-id="${k}"><span class="hm9ap"><img src="photos/${k}.webp" alt="" loading="lazy" decoding="async" width="900" height="600"><span class="hm9fee ltr">${p.entry ? egp(p.entry) : t('pl9Free')}</span></span><b>${esc(L(p))}</b>${S.lang !== 'ar' ? `<span class="hm9aar" lang="ar" dir="rtl">${esc(p.ar)}</span>` : ''}<span class="hm9am">${esc(L(p.area))}${p.hours ? ` <span class="ltr">${p.hours}</span>` : ''}</span></button>`; }).join('')}</div></section>`;
}
export function localCard() {
  if (S.lang === 'ar') return '';
  const p = PHRASES[3], mean = (PHR[S.lang] && PHR[S.lang][3]) || p[0];
  const chips = [1, 2, 14].map(i => PHRASES[i]).filter(Boolean);
  return `<section class="hm9local" aria-labelledby="hm9l-h"><h2 id="hm9l-h">${t('hm9Local')}</h2><div class="hm9lb"><span class="hm9lr" lang="ar-EG" dir="ltr">${p[2]}</span><span class="hm9la" lang="ar" dir="rtl">${p[1]}</span></div><p><b>“${esc(mean)}”</b> ${t('hm9LocalD')}</p><div class="hm9lc">${chips.map(x => `<span lang="ar-EG" dir="ltr">${x[2]}</span>`).join('')}</div><button class="btn sm hm9lbtn" data-act="go" data-v="phrases">${t('hm9AllPhr')}</button></section>`;
}
