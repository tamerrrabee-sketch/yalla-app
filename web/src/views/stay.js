/* Screen "stay": find the best hotel price for the visitor's city and dates.
   Google Hotels (lists one hotel from many booking sites, so the cheapest shows), Airbnb and Booking.com open in a new
   tab with the city, dates and guests filled in. Yalla takes no fee and sees no booking; an automatic price finder inside
   Yalla would need a price-data partner and is not claimed. The bundled hotel list stays labelled as sample data. */
import { CITY_KEYS, L, S, STAYS, V, demoTag, esc, ic, t, topbar, view } from '../legacy/app.js';
const CITY_EN = { cairo: 'Cairo', luxor: 'Luxor', aswan: 'Aswan', alex: 'Alexandria', sinai: 'Sharm El Sheikh' };
const AIRBNB = { cairo: 'Cairo--Egypt', luxor: 'Luxor--Egypt', aswan: 'Aswan--Egypt', alex: 'Alexandria--Egypt', sinai: 'Sharm-El-Sheikh--Egypt' };
const GUESTS = { solo: 1, couple: 2, family: 4, group: 6 };
const iso = d => d.toISOString().slice(0, 10);
const okDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '') && !isNaN(Date.parse(s));
function plan() {
  const p = view.p, P = S.profile, today = new Date();
  const c = CITY_KEYS.includes(p.id) && CITY_EN[p.id] ? p.id : 'cairo';
  let cin = okDate(p.cin) ? p.cin : okDate(P.arrive) && Date.parse(P.arrive) >= Date.parse(iso(today)) ? P.arrive : iso(new Date(today.getTime() + 7 * 864e5));
  let cout = okDate(p.cout) && Date.parse(p.cout) > Date.parse(cin) ? p.cout : iso(new Date(Date.parse(cin) + Math.max(1, Math.min(30, +P.days || 3)) * 864e5));
  const g = Math.max(1, Math.min(16, +p.g || GUESTS[P.who] || 2));
  return { c, cin, cout, g };
}
function links({ c, cin, cout, g }) {
  const city = CITY_EN[c] + ', Egypt';
  return {
    google: 'https://www.google.com/travel/search?q=' + encodeURIComponent('hotels in ' + city) + '&checkin=' + cin + '&checkout=' + cout + '&adults=' + g,
    airbnb: 'https://www.airbnb.com/s/' + AIRBNB[c] + '/homes?checkin=' + cin + '&checkout=' + cout + '&adults=' + g,
    booking: 'https://www.booking.com/searchresults.html?ss=' + encodeURIComponent(city) + '&checkin=' + cin + '&checkout=' + cout + '&group_adults=' + g + '&no_rooms=1',
  };
}
let wired = false;
export function install_stay_1(){
if (!wired) { wired = true; document.addEventListener('change', e => {
  const id = e.target && e.target.id; if (view.name !== 'stay' || !['s9-in', 's9-out', 's9-g'].includes(id)) return;
  view.p[{ 's9-in': 'cin', 's9-out': 'cout', 's9-g': 'g' }[id]] = e.target.value;
  const l = links(plan()); for (const k of ['google', 'airbnb', 'booking']) { const a = document.getElementById('s9-' + k); if (a) a.href = l[k]; }
}); }
V.stay=()=>{const pl=plan(),l=links(pl);
 return topbar(t('stayT'))+`<main class="stack stay9"><section class="card stack" aria-labelledby="s9h"><h2 id="s9h" class="sec-title" style="margin:0">${t('s9T')}</h2>
 <p class="small" style="margin:0;line-height:1.5">${t('s9D')}</p>
 <div class="xs muted">${t('e9City')}</div><div class="row wrap">${CITY_KEYS.map(x=>`<button class="pill ${x===pl.c?'on':''}" data-act="e9c" data-v="${x}" aria-pressed="${x===pl.c}">${t('city_'+x)}</button>`).join('')}</div>
 <div class="grid2"><label class="f">${t('s9In')}<input type="date" id="s9-in" value="${esc(pl.cin)}"></label><label class="f">${t('s9Out')}<input type="date" id="s9-out" value="${esc(pl.cout)}"></label></div>
 <label class="f">${t('s9Guests')}<input type="number" id="s9-g" min="1" max="16" inputmode="numeric" value="${pl.g}"></label>
 <a class="btn" id="s9-google" href="${esc(l.google)}" target="_blank" rel="noopener">${t('s9G')}</a>
 <div class="r9btns"><a class="btn sec" id="s9-airbnb" href="${esc(l.airbnb)}" target="_blank" rel="noopener">${t('s9A')}</a><a class="btn sec" id="s9-booking" href="${esc(l.booking)}" target="_blank" rel="noopener">${t('s9B')}</a></div>
 <div class="xs muted">${t('s9N')}</div></section>
 <div class="row">${demoTag()}<span class="xs muted">${t('sampleData')}</span></div>${STAYS.map(x=>`<div class="list-item"><div class="thumb" style="background:${x.c}">${ic('bed','#fff')}</div><div style="flex:1"><div class="b">${L(x)}</div><div class="xs muted">${L(x.area)} · ★ ${x.r} · ${x.price}</div></div>${x.access?`<span class="tag">${t('accessible')}</span>`:''}</div>`).join('')}</main>`};
}
