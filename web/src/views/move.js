/* Screen "move": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5); loaded on first use.
   The "Book a real ride" card opens Uber (universal link with the destination filled in), Careem (its start page: Careem
   publishes no public link that sets a destination) and Google Maps directions. Prices and payment happen in those apps;
   the option list below stays labelled as estimates and sample data. */
import { COORDS, L, PLACES, RIDES, S, V, egp, esc, ic, t, topbar, view } from '../legacy/app.js';
const DESTS=['pyramids','gem','khan','tahrir','coptic','azhar'];
const LINK_COPY={
 en:'Uber uses your current pickup and the selected destination. Set your pickup and destination in Careem. The options below are estimates, not bookable rides.',
 ar:'يستخدم أوبر موقعك الحالي للانطلاق والوجهة المحددة. حدّد نقطة الانطلاق والوجهة في كريم. الخيارات أدناه تقديرات وليست رحلات قابلة للحجز.',
 fr:'Uber utilise votre position actuelle et la destination choisie. Indiquez le départ et l’arrivée dans Careem. Les options ci-dessous sont des estimations, pas des courses à réserver.',
 de:'Uber nutzt Ihren aktuellen Standort und das gewählte Ziel. Geben Sie Start und Ziel in Careem ein. Die Optionen unten sind Schätzungen und nicht buchbar.',
 ru:'Uber подставляет ваше текущее местоположение и выбранный пункт назначения. В Careem укажите обе точки вручную. Ниже приведены оценки, а не доступные поездки.',
 zh:'优步使用当前位置为上车点，并带入所选目的地。请在 Careem 中填写上车点和目的地。下方选项仅供估算，不可预订。'
};
const rideLinks=(k,from)=>{const c=COORDS[k]||COORDS.tahrir,n=(PLACES[k]&&PLACES[k].en)||'';return {
 uber:'https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff%5Blatitude%5D='+c[0]+'&dropoff%5Blongitude%5D='+c[1]+'&dropoff%5Bnickname%5D='+encodeURIComponent(n),
 careem:'https://www.careem.com/',
 maps:'https://www.google.com/maps/dir/?api=1&destination='+c[0]+','+c[1]+'&travelmode=driving'+(DESTS.includes(from)?'&origin='+COORDS[from].join(','):'')}};
const setRideLinks=(k,from)=>{const l=rideLinks(k,from);for(const x of ['uber','careem','maps']){const a=document.getElementById('r9-'+x);if(a)a.href=l[x]}};
let wired=false;
export function install_move_1(){
if(!wired){wired=true;document.addEventListener('change',e=>{const id=e.target&&e.target.id;if(view.name==='move'&&(id==='r-from'||id==='r-to')){view.p[id==='r-from'?'from':'to']=e.target.value;setRideLinks(view.p.to||DESTS[1],view.p.from)}})}   // P2: the chosen pair survives redraws
V.move=()=>{const st=view.p.st||'form';const dests=DESTS;const rl=rideLinks(view.p.to||dests[1],view.p.from);
 return topbar(t('moveT'))+`<main class="stack"><div class="card stack"><label class="f">${t('from')}<select id="r-from"><option value="hotel" ${(view.p.from||'hotel')==='hotel'?'selected':''}>${S.profile.hotel?esc(S.profile.hotel):t('myHotel')}</option><option value="airport" ${view.p.from==='airport'?'selected':''}>${t('mv9Apt')}</option>${dests.map(k=>`<option value="${k}" ${view.p.from===k?'selected':''}>${L(PLACES[k])}</option>`).join('')}</select></label>
 <label class="f">${t('to')}<select id="r-to">${dests.map((k,i)=>`<option value="${k}" ${(view.p.to||dests[1])===k?'selected':''}>${L(PLACES[k])}</option>`).join('')}</select></label>${st==='form'?`<button class="btn" data-act="searchRides">${t('seeOptions')}</button>`:''}</div>
 <section class="card stack r9" aria-labelledby="r9h"><h2 id="r9h" class="sec-title" style="margin:0">${t('r9T')}</h2><p class="small" style="margin:0;line-height:1.5">${LINK_COPY[S.lang]||LINK_COPY.en}</p>
 <div class="r9btns"><a class="btn" id="r9-uber" href="${esc(rl.uber)}" target="_blank" rel="noopener">${t('r9Uber')}</a><a class="btn sec" id="r9-careem" href="${esc(rl.careem)}" target="_blank" rel="noopener">${t('r9Careem')}</a></div>
 <div class="xs muted">${t('r9CareemN')}</div><a class="pill" id="r9-maps" href="${esc(rl.maps)}" target="_blank" rel="noopener">${ic('pin','currentColor',16)} ${t('r9Maps')}</a></section>
 ${st==='loading'?`<div class="card" style="text-align:center"><div class="spinner"></div><div class="small muted" style="margin-top:10px">${t('searching')}</div></div>`:''}
 ${st==='error'?`<div class="card" style="text-align:center"><div class="small">${t('error')}</div><button class="btn sm" style="margin-top:10px" data-act="searchRides">${t('retry')}</button></div>`:''}
 ${st==='list'?`<div class="sec-title" style="margin:6px 0 0">${t('options')}</div>${RIDES.filter(r=>r.id!=='airport').map(r=>`<button class="opt" data-act="pickRide" data-r="${r.id}"><div class="row between"><div><div class="b">${t('t_'+r.id)}</div></div><div style="text-align:end"><div class="b">${egp(r.p)}</div><div class="xs muted">${t('estimate')} · ${t('demo')}</div></div></div></button>`).join('')}`:''}</main>`};
}
