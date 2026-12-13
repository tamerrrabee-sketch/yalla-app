# Yalla v11: smart trip planner, live Egypt map, voice search, time-of-day sky, 3D tilt, stamp book.
import json as _json11, importlib.util as _ilu11
_sp11 = _ilu11.spec_from_file_location('v11text', str(ROOT / 'tools' / 'enhance_v11_text.py'))
_x11 = _ilu11.module_from_spec(_sp11); _sp11.loader.exec_module(_x11)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T11 = {l: {} for l in _LANGS}
for _k, _v in _x11.X.items():
    assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
    _ph = sorted(_re7.findall(r'\{\w+\}', _v[0]))
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip() and sorted(_re7.findall(r'\{\w+\}', _txt)) == _ph, _k + ' ' + _l
        _T11[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T11=" + _json11.dumps(_T11, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T11).forEach(l=>Object.assign(T3[l],T11[l]));\nfunction t(k,v){let s=(T3[")

# hero: sky by time of day, stars, gold dust, voice search
rep1('return `<section class="hx">${', 'return `<section class="hx sky-${skyCls()}"><span class="stars"></span><span class="dust"></span>${')
rep1('<button type="submit" aria-label="${t(\'heroSearch\')}">', '${VOICE?`<button type="button" class="hxmic" data-act="xVoice" aria-label="${t(\'vSearch\')}">${ic(\'mic\',\'#055C66\',20)}</button>`:\'\'}<button type="submit" aria-label="${t(\'heroSearch\')}">')
# home: planner card after the trust strip, Egypt map after destinations
rep1("${heroV9()}${storiesV10()}${trustV9()}", "${heroV9()}${storiesV10()}${trustV9()}${spCta()}")
rep1("h+=`<div class=\"sech\"><div class=\"sec-title\">${t('topSights')}", "h+=egyptMap();h+=`<div class=\"sech\"><div class=\"sec-title\">${t('topSights')}")

MOD11 = r"""
// ---------------- v11: planner, map, voice, sky, tilt, stamps ----------------
ICONS.mic='<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>';
ICONS.spark='<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>';
const VOICE=!!(window.SpeechRecognition||window.webkitSpeechRecognition);
const skyCls=()=>{const h=cairoNow().h;return h>=19||h<5?'night':h<7?'dawn':h>=16?'dusk':'day'};
SEARCH_TOOLS.push(['planner','spT'],['passport','ppT']);
// --- Egypt map ---
const MP=(la,lo)=>[((lo-24.6)*30).toFixed(1),((31.9-la)*30).toFixed(1)];
const EG_OUT=[[31.6,25],[30.9,29],[31.2,29.9],[31.55,31],[31.3,32.3],[31.3,34.2],[29.5,34.9],[27.73,34.25],[28.2,33.6],[29.95,32.55],[29.6,32.4],[28.3,32.9],[27.2,33.8],[26.1,34.3],[25.1,34.9],[23.9,35.6],[22,36.9],[22,25]];
const NILE=[[22.34,31.61],[23.0,32.1],[24.09,32.9],[24.98,32.87],[25.69,32.64],[26.16,32.72],[26.6,31.9],[27.18,31.18],[28.1,30.74],[29.3,31.1],[30.04,31.23],[30.6,31.0],[31.42,30.42]];
function egyptMap(){const path=pts=>pts.map(([a,b],i)=>(i?'L':'M')+MP(a,b).join(' ')).join(' ');
 const nodes=CITY_KEYS.map(c=>{const [x,y]=MP(...CITY_C[c]);const rt=c==='alex'||c==='sinai';return `<g class="mnode" data-act="xCity" data-id="${c}" role="button" tabindex="0" aria-label="${esc(t('city_'+c))}"><circle cx="${x}" cy="${y}" r="20" class="mp1"/><circle cx="${x}" cy="${y}" r="20" class="mp1 d2"/><circle cx="${x}" cy="${y}" r="15" fill="url(#mi-${c})" stroke="#FDE68A" stroke-width="2.5"/><text x="${rt?+x-22:+x+22}" y="${+y+4}" text-anchor="${rt?'end':'start'}" class="mlab">${esc(t('city_'+c))}</text></g>`}).join('');
 const route=['alex','cairo','luxor','aswan'].map(c=>MP(...CITY_C[c]).join(' ')).join(' L ');
 return `<div class="sech"><div class="sec-title">${t('mapT')}</div></div><div class="emap"><svg viewBox="-10 -12 395 330" role="img" aria-label="${t('mapT')}"><defs>${CITY_KEYS.map(c=>`<pattern id="mi-${c}" patternUnits="objectBoundingBox" width="1" height="1"><image href="photos/${CITY_IMG[c]}-t.webp" width="30" height="30" preserveAspectRatio="xMidYMid slice"/></pattern>`).join('')}<linearGradient id="eland" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D9A4"/><stop offset="1" stop-color="#C98A2E"/></linearGradient><filter id="eglow"><feGaussianBlur stdDeviation="6"/></filter></defs>
 <path d="${path(EG_OUT)}Z" fill="#E9B65C" opacity=".35" filter="url(#eglow)"/><path d="${path(EG_OUT)}Z" fill="url(#eland)" stroke="#FDE68A" stroke-width="1.5" opacity=".92"/>
 <path d="${path(NILE)}" fill="none" stroke="#38BDF8" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/><path d="${path(NILE)}" fill="none" stroke="#E0F2FE" stroke-width="1.5" stroke-dasharray="3 9" class="mflow"/>
 <path d="M${route}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 6" class="mroute" opacity=".85"/><path d="M${MP(...CITY_C.cairo).join(' ')} Q ${MP(29.6,33.6).join(' ')} ${MP(...CITY_C.sinai).join(' ')}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 6" class="mroute" opacity=".6"/>
 <circle cx="${MP(22.34,31.61)[0]}" cy="${MP(22.34,31.61)[1]}" r="5" fill="#FDE68A"/><text x="${+MP(22.34,31.61)[0]+10}" y="${+MP(22.34,31.61)[1]+4}" class="mlab sm">${esc(L(PLACES.abusimbel)||'Abu Simbel')}</text>
 <text x="40" y="6" class="msea">Mediterranean</text><text x="330" y="190" class="msea" transform="rotate(62 330 190)">Red Sea</text>${nodes}</svg><div class="xs mhint">✨ ${t('mapD')}</div></div>`}
// --- smart planner ---
const CITY_ORDER=['alex','cairo','luxor','aswan','sinai'];
const kmLL=(a,b)=>{const r=Math.PI/180,x=(b[1]-a[1])*r*Math.cos((a[0]+b[0])/2*r),y=(b[0]-a[0])*r;return Math.sqrt(x*x+y*y)*6371};
function nnOrder(list,c){const ctr=CITY_C[c]||CITY_C.cairo,d0=k=>COORDS[k]?kmLL(ctr,COORDS[k]):999;const L1=list.slice().sort((a,b)=>d0(a)-d0(b));if(L1.length<3)return L1;const out=[L1.shift()];while(L1.length){const last=out[out.length-1];let bi=0,bd=1e9;L1.forEach((k,i)=>{const d=COORDS[last]&&COORDS[k]?kmBetween(last,k):500;if(d<bd){bd=d;bi=i}});out.push(L1.splice(bi,1)[0])}return out}
function planBuild(days,cities,pace){const per={relax:2,bal:3,full:4}[pace]||3,start={relax:570,bal:510,full:450}[pace]||510,step={relax:180,bal:150,full:120}[pace]||150,acc=S.profile.access;
 const pool=c=>Object.keys(PLACES).filter(k=>cityOf(k)===c&&PLACES[k].cat==='sight'&&(!acc||PLACES[k].access));
 let al=CITY_ORDER.filter(c=>cities.includes(c)).map(c=>({c,n:pool(c).length,d:1})).filter(a=>a.n);if(!al.length)return [];if(days<al.length)al=al.slice(0,days);
 for(let left=days-al.length;left>0;left--)al.slice().sort((x,y)=>y.n/y.d-x.n/x.d)[0].d++;
 const hm=m=>String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0');const out=[];
 al.forEach(a=>{const rest=nnOrder(pool(a.c),a.c),extra=Object.keys(PLACES).filter(k=>cityOf(k)===a.c&&PLACES[k].cat!=='sight');for(let i=0;i<a.d;i++){let take=rest.splice(0,per);if(!take.length)take=extra.splice(0,1);out.push(take.map((id,j)=>({id,time:hm(start+j*step)})))}});return out}
V.planner=()=>{const p=view.p;if(!p.days)p.days=Math.min(10,Math.max(1,+S.profile.days||4));if(!p.cities)p.cities=['cairo','luxor','aswan'];if(!p.pace)p.pace='bal';
 const head=`<section class="sphero"><span class="spglow"></span><div class="spi">${ic('spark','#fff',30)}</div><h2 class="h-display">${t('spT')}</h2><div class="small" style="opacity:.92;line-height:1.5">${t('spD')}</div></section>`;
 if(p.st==='busy')return topbar(t('spT'))+`<main class="stack">${head}<div class="orbit"><span></span><span></span><span></span><b>${t('spBuilding')}</b></div></main>`;
 if(p.st==='done'){const R=p.res||[],n=R.flat().length;let prev='';
  return topbar(t('spT'))+`<main class="stack"><section class="sphero done"><span class="spglow"></span><div class="spi">✓</div><h2 class="h-display">${t('spReady')}</h2><div class="hxstats"><span><b>${t('spDaysN',{n:R.length})}</b></span><span>${t('nStops',{n})}</span></div></section>
  ${R.map((d,i)=>{const c=d[0]?cityOf(d[0].id):prev,mv=i>0&&c!==prev;prev=c;return `<div class="spday"><div class="spdh" style="background-image:url(photos/${(d.find(x=>PHOTOS[x.id])||{id:CITY_IMG[c]||'pyramids'}).id}.webp)"><span class="pgrad"></span><div class="pover"><span class="hxchip sm">${t('city_'+c)}</span><div class="pn">${t('day',{n:i+1})}</div>${mv?`<div class="pa">✈ ${t('spTravel',{c:t('city_'+c)})}</div>`:''}</div></div><ol class="tl" style="padding:10px 14px 12px">${d.map(a=>`<li><span class="ltr tm">${a.time}</span><span>${esc(L(PLACES[a.id]))}</span></li>`).join('')}</ol></div>`}).join('')}
  <button class="btn gold" data-act="xSpLoad">${p.sure?t('plSure'):t('plLoad')}</button><button class="btn sec" data-act="xSpEdit">${t('spAgain')}</button></main>`}
 return topbar(t('spT'))+`<main class="stack">${head}
 <div class="spq"><div class="b">${t('spDays')}</div><div class="spdays"><b id="sp-dn" class="ltr">${p.days}</b><input id="sp-days" type="range" min="1" max="10" value="${p.days}" aria-label="${t('spDays')}"></div></div>
 <div class="spq"><div class="b">${t('spCities')}</div><div class="spcities">${CITY_KEYS.map(c=>`<button class="spc${p.cities.includes(c)?' on':''}" data-act="xSpCity" data-id="${c}" aria-pressed="${p.cities.includes(c)}"><img src="photos/${CITY_IMG[c]}-t.webp" alt=""><span class="pgrad"></span><span class="spcn">${t('city_'+c)}</span><span class="spck">✓</span></button>`).join('')}</div></div>
 <div class="spq"><div class="b">${t('spPace')}</div><div class="sppace">${[['relax','🐢','pcRelax'],['bal','⚖️','pcBal'],['full','⚡','pcFull']].map(([k,e,l])=>`<button class="${p.pace===k?'on':''}" data-act="xSpPace" data-k="${k}"><span style="font-size:22px">${e}</span>${t(l)}</button>`).join('')}</div></div>
 <button class="btn gold" data-act="xSpBuild">${ic('spark','#1E1406',18)} ${t('spBuild')}</button></main>`};
function spCta(){return `<button class="spcta" data-act="go" data-v="planner"><span class="spi sm">${ic('spark','#fff',22)}</span><span style="flex:1;min-width:0"><span class="b" style="display:block;font-size:16px">${t('spT')}</span><span class="xs" style="opacity:.85">${t('spCardD')}</span></span><span class="fxa">→</span></button>`}
// --- stamp book ---
V.passport=()=>{const L2=SIGHTS(),n=L2.filter(k=>S.visited.includes(k)).length,ink=['#B91C1C','#1D4ED8','#047857','#9A6412','#6D28D9','#BE123C'];
 return topbar(t('ppT'))+`<main class="stack"><div class="pphero"><div><div class="hxk">${t('ppT')}</div><div class="trt ltr">${n} / ${L2.length}</div><div class="xs" style="opacity:.9">${t('stampTap')}</div></div><div class="row wrap" style="gap:6px">${badges(n,L2.length)}</div></div>
 <div class="stamps">${L2.map((k,i)=>{const on=S.visited.includes(k);return `<button class="stamp${on?' on':''}" data-act="xStamp" data-id="${k}" style="--sk:${ink[i%6]};--rot:${(i*37%21)-10}deg" aria-pressed="${on}"><span class="sti" style="${PHOTOS[k]?`background-image:url(photos/${k}-t.webp)`:`background:${PLACES[k].color}`}"></span><span class="stn">${esc(L(PLACES[k]))}</span>${on?'<span class="stk">✓</span>':''}</button>`}).join('')}</div></main>`};
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset,p=view.p;
 if(a==='xSpCity'){p.cities=p.cities.includes(d.id)?p.cities.filter(x=>x!==d.id):[...p.cities,d.id];render()}
 else if(a==='xSpPace'){p.pace=d.k;render()}
 else if(a==='xSpBuild'){if(!p.cities.length){toast(t('spNeedCity'));return}p.st='busy';p.sure=0;render();window.scrollTo(0,0);setTimeout(()=>{if(view.name!=='planner')return;p.res=planBuild(p.days,p.cities,p.pace);p.st='done';render();window.scrollTo(0,0)},1500)}
 else if(a==='xSpEdit'){p.st=null;render()}
 else if(a==='xSpLoad'){if(!p.sure&&S.itin.some(x=>x.length)){p.sure=1;render();return}S.itin=(p.res||[]).map(d=>d.map(x=>({id:x.id,time:x.time})));if(!S.itin.length)S.itin=[[]];save();toast(t('plDone'));stack=[];view={name:'trip',p:{}};render();window.scrollTo(0,0)}
 else if(a==='xStamp'){const i=S.visited.indexOf(d.id);if(i<0){S.visited.push(d.id);try{navigator.vibrate&&navigator.vibrate([20,40,30])}catch(_){}}else S.visited.splice(i,1);save();render()}
 else if(a==='xVoice'){const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R)return;try{const r=new R();r.lang={en:'en-US',ar:'ar-EG',fr:'fr-FR',de:'de-DE',ru:'ru-RU',zh:'zh-CN'}[S.lang]||'en-US';r.interimResults=false;r.maxAlternatives=1;el.classList.add('on');toast(t('vListen'));r.onresult=ev=>{const q=(ev.results[0][0].transcript||'').trim().slice(0,60);if(q)go('explore',{q})};r.onend=()=>el.classList.remove('on');r.onerror=()=>el.classList.remove('on');r.start()}catch(_){}}});
document.addEventListener('keydown',e=>{const g=e.target.closest&&e.target.closest('.mnode');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();go('city',{id:g.dataset.id})}});
document.addEventListener('input',e=>{if(e.target.id==='sp-days'){view.p.days=+e.target.value;const l=document.getElementById('sp-dn');if(l)l.textContent=e.target.value}});
if(matchMedia('(hover:hover) and (pointer:fine)').matches)document.addEventListener('pointermove',e=>{const c=e.target.closest&&e.target.closest('.pcard,.dcard,.plc,.fx,.wk,.sunc,.spcta,.emt');document.querySelectorAll('.tilt').forEach(x=>{if(x!==c){x.classList.remove('tilt');x.style.transform=''}});if(!c||document.documentElement.classList.contains('y-rm')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;const r=c.getBoundingClientRect(),px=(e.clientX-r.left)/r.width-.5,py=(e.clientY-r.top)/r.height-.5;c.classList.add('tilt');c.style.transform=`perspective(900px) rotateY(${(px*7).toFixed(2)}deg) rotateX(${(-py*7).toFixed(2)}deg) translateY(-3px)`},{passive:true});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD11 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS11 = r"""
/* ---------- v11 ---------- */
.tilt{transition:transform .12s ease-out!important;will-change:transform}
/* sky */
.hx .stars,.hx .dust{position:absolute;inset:0;z-index:-1;pointer-events:none}
.hx .stars{display:none;background-image:radial-gradient(1.6px 1.6px at 12% 18%,#fff,transparent),radial-gradient(1.2px 1.2px at 28% 8%,#fff,transparent),radial-gradient(1.8px 1.8px at 46% 22%,#fff,transparent),radial-gradient(1.2px 1.2px at 63% 12%,#fff,transparent),radial-gradient(1.5px 1.5px at 78% 26%,#fff,transparent),radial-gradient(1.1px 1.1px at 90% 9%,#fff,transparent),radial-gradient(1.3px 1.3px at 35% 34%,#fff,transparent),radial-gradient(1.2px 1.2px at 70% 38%,#fff,transparent),radial-gradient(1.5px 1.5px at 8% 40%,#fff,transparent);animation:tw 4s ease-in-out infinite alternate}
@keyframes tw{from{opacity:.45}to{opacity:1}}
.sky-night .stars{display:block}
.sky-night .hxg{background:linear-gradient(180deg,rgba(8,12,48,.82) 0%,rgba(20,24,80,.45) 40%,rgba(4,8,30,.93) 100%)}
.sky-dusk .hxg{background:linear-gradient(180deg,rgba(124,45,18,.55) 0%,rgba(234,88,12,.18) 38%,rgba(76,29,149,.25) 60%,rgba(20,10,40,.9) 100%)}
.sky-dawn .hxg{background:linear-gradient(180deg,rgba(190,24,93,.4) 0%,rgba(251,191,36,.15) 40%,rgba(4,30,36,.88) 100%)}
.hx .dust{background-image:radial-gradient(2px 2px at 20% 80%,rgba(253,230,138,.9),transparent),radial-gradient(1.5px 1.5px at 60% 90%,rgba(253,230,138,.8),transparent),radial-gradient(2px 2px at 85% 75%,rgba(253,230,138,.7),transparent),radial-gradient(1.5px 1.5px at 40% 70%,rgba(253,230,138,.8),transparent);background-size:100% 100%;animation:dust 14s linear infinite;opacity:.8}
@keyframes dust{from{transform:translateY(0)}to{transform:translateY(-60%)}}
.hxmic{width:44px;height:44px;border-radius:14px;border:none;background:var(--teal-l)!important;display:grid;place-items:center;flex:none}
.hxmic.on{animation:mic 1s ease-in-out infinite;background:#FDE8E0!important}
@keyframes mic{50%{transform:scale(1.12)}}
/* planner CTA */
.spcta{position:relative;width:100%;display:flex;align-items:center;gap:14px;margin-top:12px;padding:16px;border-radius:22px;border:none;text-align:start;color:#fff;background:linear-gradient(120deg,#4C1D95,#7C3AED 35%,#0A7F8A 70%,#C98A2E);background-size:220% 220%;animation:mesh 8s ease infinite;box-shadow:0 14px 34px rgba(124,58,237,.3)}
@keyframes mesh{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.spi{width:56px;height:56px;border-radius:18px;display:grid;place-items:center;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.35);font-size:26px;font-weight:800;flex:none;backdrop-filter:blur(8px)}
.spi.sm{width:46px;height:46px;border-radius:15px}
/* Egypt map */
.emap{position:relative;border-radius:26px;overflow:hidden;padding:14px 10px 10px;background:radial-gradient(120% 80% at 70% 10%,#1E3A8A 0%,#0B1437 55%,#050A1F 100%);box-shadow:0 18px 40px rgba(5,10,31,.35)}
.emap::before{content:'';position:absolute;inset:0;background-image:radial-gradient(1.2px 1.2px at 10% 20%,rgba(255,255,255,.7),transparent),radial-gradient(1px 1px at 30% 70%,rgba(255,255,255,.5),transparent),radial-gradient(1.4px 1.4px at 85% 15%,rgba(255,255,255,.7),transparent),radial-gradient(1px 1px at 70% 85%,rgba(255,255,255,.5),transparent),radial-gradient(1.2px 1.2px at 50% 40%,rgba(255,255,255,.4),transparent);pointer-events:none}
.emap svg{width:100%;height:auto;display:block;max-height:520px;position:relative}
.emap svg>path,.emap svg>circle,.emap svg>text{pointer-events:none}.mnode{cursor:pointer}.mnode:focus{outline:none}.mnode:focus circle:nth-child(3),.mnode:hover circle:nth-child(3){stroke:#fff;stroke-width:4}
.mp1{fill:rgba(253,230,138,.35);transform-box:fill-box;transform-origin:center;animation:mp 2.6s ease-out infinite}.mp1.d2{animation-delay:1.3s}
@keyframes mp{from{transform:scale(.7);opacity:.9}to{transform:scale(2);opacity:0}}
.mlab{fill:#fff;font-size:12.5px;font-weight:800;paint-order:stroke;stroke:rgba(5,10,31,.75);stroke-width:4px;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}.mlab.sm{font-size:10px;font-weight:600}
.msea{fill:rgba(147,197,253,.55);font-size:10px;font-style:italic;letter-spacing:.2em}
.mflow{animation:flow 3s linear infinite}@keyframes flow{to{stroke-dashoffset:-48}}
.mroute{animation:flow 2.4s linear infinite}
.mhint{color:rgba(255,255,255,.8);text-align:center;margin-top:4px;position:relative}
@media(prefers-reduced-motion:reduce){.mp1,.mflow,.mroute,.spcta,.hx .dust,.hx .stars{animation:none}}
/* planner page */
.sphero{position:relative;overflow:hidden;border-radius:26px;padding:22px;color:#fff;display:flex;flex-direction:column;gap:10px;background:linear-gradient(120deg,#4C1D95,#7C3AED 35%,#0A7F8A 75%,#C98A2E);background-size:220% 220%;animation:mesh 8s ease infinite;box-shadow:0 18px 40px rgba(76,29,149,.3)}
.sphero.done{background:linear-gradient(120deg,#047857,#0A7F8A 45%,#C98A2E)}
.sphero h2{margin:4px 0 0;font-size:30px}.spglow{position:absolute;width:260px;height:260px;border-radius:50%;inset-inline-end:-80px;top:-120px;background:radial-gradient(circle,rgba(253,230,138,.45),transparent 70%)}
.spq{background:#fff;border:1px solid rgba(230,223,210,.8);border-radius:22px;padding:16px;box-shadow:var(--sh1);display:flex;flex-direction:column;gap:12px}
.spdays{display:flex;align-items:center;gap:16px}.spdays b{font-size:44px;font-family:'Space Grotesk',sans-serif;min-width:58px;text-align:center;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.spdays input{flex:1;accent-color:#7C3AED;height:28px;border:none;box-shadow:none!important;padding:0}
.spcities{display:grid;grid-template-columns:repeat(auto-fill,minmax(100px,1fr));gap:10px}
.spc{position:relative;height:110px;border-radius:18px;overflow:hidden;border:3px solid transparent;padding:0;color:#fff;text-align:start;filter:grayscale(.7) brightness(.85);transition:filter .2s,border-color .2s,transform .15s;background:#0B3B41}
.spc img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.spc.on{filter:none;border-color:#C98A2E;box-shadow:0 8px 20px rgba(201,138,46,.35)}
.spcn{position:absolute;inset-inline:10px;bottom:8px;font-weight:800;font-size:13px;line-height:1.15}
.spck{position:absolute;top:8px;inset-inline-end:8px;width:24px;height:24px;border-radius:12px;background:var(--gold-g);color:#1E1406;display:none;place-items:center;font-weight:900;font-size:13px}.spc.on .spck{display:grid}
.sppace{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.sppace button{display:flex;flex-direction:column;align-items:center;gap:4px;padding:12px 6px;border-radius:16px;border:2px solid var(--line);background:#fff;font-weight:700;font-size:13px;color:var(--ink)}
.sppace button.on{border-color:#7C3AED;background:#F3EEFF;color:#4C1D95}
.orbit{position:relative;height:220px;display:grid;place-items:center}.orbit b{position:absolute;bottom:0;font-size:15px}
.orbit span{position:absolute;width:120px;height:120px;border-radius:50%;border:3px solid transparent;border-top-color:#7C3AED;animation:spin 1.1s linear infinite;top:30px}
.orbit span:nth-child(2){width:90px;height:90px;top:45px;border-top-color:#0A7F8A;animation-duration:.8s;animation-direction:reverse}.orbit span:nth-child(3){width:60px;height:60px;top:60px;border-top-color:#C98A2E;animation-duration:.6s}
@keyframes spin{to{transform:rotate(360deg)}}
.spday{background:#fff;border:1px solid rgba(230,223,210,.8);border-radius:22px;overflow:hidden;box-shadow:var(--sh1)}
.spdh{position:relative;height:120px;background-size:cover;background-position:center;color:#fff}.spdh .pover{display:flex;flex-direction:column;gap:3px;align-items:flex-start}
/* stamp book */
.pphero{border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#7F1D1D,#B45309 60%,#C98A2E);display:flex;flex-direction:column;gap:12px;box-shadow:0 14px 34px rgba(127,29,29,.28)}
.pphero .badge{background:rgba(255,255,255,.2);color:#fff}
.stamps{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:14px;padding:6px;border-radius:22px;background:#FBF6EC repeating-linear-gradient(0deg,transparent 0 27px,rgba(201,138,46,.12) 27px 28px)}
.stamp{position:relative;border:none;background:none;padding:8px 4px;display:flex;flex-direction:column;align-items:center;gap:6px;color:var(--ink)}
.sti{width:84px;height:84px;border-radius:50%;background-size:cover;background-position:center;border:3px dashed #B9AE9A;filter:grayscale(1) opacity(.55);transition:all .25s}
.stamp.on .sti{filter:none;border:4px double var(--sk);transform:rotate(var(--rot));box-shadow:0 0 0 3px #FBF6EC,0 0 0 5px var(--sk);animation:stamp .35s cubic-bezier(.2,1.6,.4,1)}
@keyframes stamp{from{transform:scale(1.6) rotate(var(--rot));opacity:0}to{transform:scale(1) rotate(var(--rot));opacity:1}}
.stn{font-size:11.5px;font-weight:700;text-align:center;line-height:1.2}.stamp.on .stn{color:var(--sk)}
.stk{position:absolute;top:6px;inset-inline-end:10px;width:26px;height:26px;border-radius:13px;background:var(--sk);color:#fff;display:grid;place-items:center;font-weight:900;font-size:13px;transform:rotate(var(--rot))}
@media(min-width:1024px){.spcities{grid-template-columns:repeat(5,minmax(0,1fr))}.spc{height:150px}.sphero{padding:32px}.sphero h2{font-size:44px}.emap{padding:24px}}
html.dark .spq,html.dark .spday,html.dark .sppace button{background:#16242D;border-color:var(--line);color:var(--ink)}html.dark .stamps{background:#16242D}html.dark .sppace button.on{background:#2E1065;color:#E9D5FF}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS11 + s[_si:]
