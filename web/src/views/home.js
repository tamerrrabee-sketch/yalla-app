/* A cinematic lead, practical shortcuts, one destination gallery and named details. */
import { L, LIVE, LOGO, LSHORT, PLACES, S, V, esc, homeExtras, homeExtras2, homeExtras3, homeV9, heroV9, ic, installCard, nowCard, t, thumbBg, tickerV12 } from '../legacy/app.js';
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
    <section class="home-shortcuts" aria-labelledby="home-shortcuts-title"><h2 class="sec-title" id="home-shortcuts-title">${copy('start')}</h2><div class="home-quick-grid">
    ${tripLinks.map(([v,i,label,description,act]) => `<button class="home-quick" data-act="${act}" data-v="${v}"><span class="home-quick-icon">${ic(i,'currentColor',21)}</span><span><b>${label}</b><small>${description}</small></span><span class="yalla-quick-arrow" aria-hidden="true">${ARR8}</span></button>`).join('')}</div></section>
    <section class="yalla-destinations" aria-label="${t('d8ExT')}">${destCards()}</section>
    ${askCard()}
    <details class="travel-disclosure yalla-services" data-home-more><summary><span><b>${copy('more')}</b><small>${copy('moreInfo')}</small></span></summary><div class="disclosure-content"><div class="grid3 yalla-services-grid">${services.map(([i,k,v]) => `<button class="qa" data-act="go" data-v="${v}">${ic(i,'#0E6E6B')}${t(k)}</button>`).join('')}</div>${themeTiles()}${discoverBand()}${trustBand()}${homeV9({ featureOnly: true })}${homeExtras3()}${homeExtras2()}${homeExtras()}<div class="card"><div class="b">${t('free6')}</div><p class="small muted">${t('free6d')}</p><button class="btn sm" data-act="addPlan">${t('addPlan')}</button></div>${installCard()}</div></details>
    <details class="travel-disclosure yalla-today" data-home-today><summary><span><b>${copy('today')}</b></span></summary><div class="disclosure-content">${tickerV12()}${nowCard()}
    <div class="row between"><div class="sec-title">${t('today')}</div><button class="pill" data-act="nav" data-v="trip">${t('seeTrip')}</button></div>
    ${today.length ? `<div class="rail todayr">${today.map(a=>{const pl=PLACES[a.id];return `<button class="tdc" data-act="place" data-id="${a.id}"><span class="tdi" style="${thumbBg(a.id,pl.color)}"></span><span class="pgrad"></span><span class="tdt ltr">${a.time}</span><span class="tdn">${esc(L(pl))}</span><span class="tda">${esc(L(pl.area))}</span></button>`;}).join('')}</div>` : `<div class="card empty">${t('nothingToday')}</div>`}
    ${LIVE.max == null ? '' : LIVE.max >= 35 ? `<div class="warn yalla-weather">${ic('sun','#8A2E0A',22)}<div><b>${t('heatT')} · ${t('wxToday')} <span class="ltr">${LIVE.max}°C</span></b><br>${t('heatTip')}${LIVE.temp != null ? ` <span class="muted">· ${t('liveTemp')} <span class="ltr">${LIVE.temp}°C</span></span>` : ''}</div></div>` : `<div class="info yalla-weather">${ic('sun','#0A4F4D',22)}<div><b>${t('wxGiza')}${LIVE.temp != null ? ` · ${t('wxNow')} <span class="ltr">${LIVE.temp}°C</span>` : ''}</b><br>${t('wxRange')} <span class="ltr">${LIVE.min}–${LIVE.max}°C</span> · ${t(LIVE.max >= 28 ? 'wxWarm' : LIVE.max >= 20 ? 'wxMild' : 'wxCool')}</div></div>`}</div></details></main>`;
  };
}
