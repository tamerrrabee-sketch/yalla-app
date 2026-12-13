# Yalla v12: 3D pyramid splash, floating nav, place page upgrade + postcard, live ticker, profile card, ticket bookings, checkboxes, sourced Cairo prices.
import json as _json12, importlib.util as _ilu12
_sp12 = _ilu12.spec_from_file_location('v12text', str(ROOT / 'tools' / 'enhance_v12_text.py'))
_x12 = _ilu12.module_from_spec(_sp12); _sp12.loader.exec_module(_x12)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T12 = {l: {} for l in _LANGS}
for _k, _v in _x12.X.items():
    assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
    _ph = sorted(_re7.findall(r'\{\w+\}', _v[0]))
    for _l, _txt in zip(_LANGS, _v):
        assert _txt.strip() and sorted(_re7.findall(r'\{\w+\}', _txt)) == _ph, _k + ' ' + _l
        _T12[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[",
    ";const T12=" + _json12.dumps(_T12, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T12).forEach(l=>Object.assign(T3[l],T12[l]));\nfunction t(k,v){let s=(T3[")

# place page: chips under the photo, postcard button, nearby rail
rep1("""Wikimedia Commons</a>`:''}
 <div class="small" style="line-height:1.55">${L(p.desc)}</div>""", """Wikimedia Commons</a>`:''}${placeChips(k)}
 <div class="small" style="line-height:1.55">${L(p.desc)}</div>""")
rep1("""data-act="xDriver" data-id="${k}">${ic('car','currentColor',14)} ${t('drvShow')}</button></div>""",
     """data-act="xDriver" data-id="${k}">${ic('car','currentColor',14)} ${t('drvShow')}</button>${PHOTOS[k]?`<button class="pill pcbtn" data-act="xCard" data-id="${k}">🖼 ${t('pcT')}</button>`:''}</div>""")
rep1("${placeMore(k)}</main>`}", "${placeMore(k)}${nearRail(k)}</main>`}")
# home: live ticker under the trust strip
rep1("${trustV9()}${spCta()}", "${trustV9()}${tickerV12()}${spCta()}")
# settings: profile card on top, no "early version" footer
rep1("V.settings=()=>topbar(t('settings'))+`<main class=\"stack\">${acctCard()}", "V.settings=()=>topbar(t('settings'))+`<main class=\"stack\">${profHero()}${acctCard()}")
rep1("""<div class="xs muted">${t('demoNote')}</div></main>`;""", """</main>`;""")

MOD12 = r"""
// ---------------- v12 ----------------
// official prices with sources (checked December 2026)
Object.assign(PLACES.gem||{},{entry:1830,src:'https://www.egypttoday.com/Article/4/150275/Grand-Egyptian-Museum-Announces-New-Ticket-Prices-Starting-November-1'});
Object.assign(PLACES.pyramids||{},{entry:700,src:'https://www.mota.gov.eg/media/5a2ja2iu/ticket-english-5-11-2024-1.pdf'});
Object.assign(PLACES.citadel||{},{entry:550,hours:'08:00–17:00',src:'https://www.mota.gov.eg/media/5a2ja2iu/ticket-english-5-11-2024-1.pdf'});
function placeChips(k){const p=PLACES[k],o=isOpen(k);return `<div class="pchips">${o!=null?`<span class="pch ${o?'ok':'no'}">● ${t(o?'openNow':'closedNow')}</span>`:''}${p.hours?`<span class="pch">🕐 <span class="ltr">${p.hours}</span></span>`:''}${p.entry?`<span class="pch g">🎟 <span class="ltr">${egp(p.entry)}</span></span>`:''}${p.access?`<span class="pch">♿ ${t('accessible')}</span>`:''}<span class="pch">📍 ${t('city_'+cityOf(k))}</span></div>`}
function nearRail(k){const c=cityOf(k),here=COORDS[k],L1=Object.keys(PLACES).filter(x=>x!==k&&cityOf(x)===c).sort((a,b)=>(here&&COORDS[a]?kmLL(here,COORDS[a]):999)-(here&&COORDS[b]?kmLL(here,COORDS[b]):999)).slice(0,8);return L1.length?`<div class="sech"><div class="sec-title">${t('nearT')}</div></div><div class="rail">${L1.map(x=>pCard(x,{w:1})).join('')}</div>`:''}
function tickerV12(){const op=Object.keys(PLACES).filter(k=>isOpen(k)).length,st=sunTimes(...CITY_C.cairo);const it=[`🕐 ${t('tkCairo')} <b class="ltr">${cairoHM()}</b>`,LIVE.temp!=null?`🌡 <b class="ltr">${LIVE.temp}°C</b>`:'',RATES.USD?`💵 <b class="ltr">1 USD = ${(1/RATES.USD).toFixed(2)} EGP</b>`:'',`✅ ${t('tkOpen',{n:op})}`,st?`🌅 ${t('sunDown')} <b class="ltr">${fmtCairo(st.s)}</b>`:'',RATES.EUR?`💶 <b class="ltr">1 EUR = ${(1/RATES.EUR).toFixed(2)} EGP</b>`:''].filter(Boolean).map(x=>`<span>${x}</span>`).join('<i>✦</i>');
 return `<div class="ticker" aria-hidden="true"><span class="tklive">LIVE</span><div class="tkm"><div class="tkt">${it}<i>✦</i>${it}<i>✦</i></div></div></div>`}
function profHero(){const P=S.profile,nm=P.name||t('profTrav'),n=S.visited.length;return `<div class="profh"><span class="pav">${esc(nm[0]||'Y').toUpperCase()}</span><div style="flex:1;min-width:0"><div class="trt" style="margin:0">${esc(nm)}</div><div class="xs" style="opacity:.9">${P.nationality&&NAT[P.nationality]?esc(L(NAT[P.nationality]))+' · ':''}${t('spDaysN',{n:P.days||3})}</div></div><button class="pstamp" data-act="go" data-v="passport"><b class="ltr">${n}</b><span>${t('profStamps',{n:''}).replace(/\s+/g,' ').trim()}</span></button></div>`}
// postcard
async function makeCard(k){const p=PLACES[k];if(!p||!PHOTOS[k])return;const W=1080,H=1350,cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d');
 const img=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src='photos/'+k+'.webp'});try{await document.fonts.load('700 80px "Space Grotesk"');await document.fonts.load('700 40px "IBM Plex Sans Arabic"')}catch(_){}
 x.fillStyle='#FBF6EC';x.fillRect(0,0,W,H);const pad=48,ph=H-330,sc=Math.max((W-2*pad)/img.width,ph/img.height),iw=img.width*sc,ih=img.height*sc;x.save();x.beginPath();x.roundRect?x.roundRect(pad,pad,W-2*pad,ph,36):x.rect(pad,pad,W-2*pad,ph);x.clip();x.drawImage(img,pad+(W-2*pad-iw)/2,pad+(ph-ih)/2,iw,ih);
 const g=x.createLinearGradient(0,pad+ph*.45,0,pad+ph);g.addColorStop(0,'rgba(4,30,36,0)');g.addColorStop(1,'rgba(4,30,36,.85)');x.fillStyle=g;x.fillRect(pad,pad,W-2*pad,ph);x.restore();
 const rtl=S.lang==='ar',fx=rtl?W-pad-40:pad+40,ff=rtl?'"IBM Plex Sans Arabic",sans-serif':'"Space Grotesk","IBM Plex Sans Arabic",sans-serif';x.direction=rtl?'rtl':'ltr';x.textAlign=rtl?'right':'left';
 x.fillStyle='#FDE68A';x.font='700 34px '+ff;x.fillText(t('pcGreet').toUpperCase(),fx,pad+ph-150);x.fillStyle='#fff';x.font='800 78px '+ff;x.fillText(L(p),fx,pad+ph-70,W-2*pad-80);x.font='500 34px '+ff;x.fillStyle='rgba(255,255,255,.9)';x.fillText(L(p.area),fx,pad+ph-24,W-2*pad-80);
 x.direction='ltr';x.textAlign='left';x.fillStyle='#055C66';x.font='800 92px "Space Grotesk",sans-serif';x.fillText('yalla',pad,H-130);x.fillStyle='#C98A2E';x.font='700 28px "Space Grotesk",sans-serif';x.fillText('LET’S GO, EGYPT',pad+4,H-84);
 x.textAlign='right';x.fillStyle='#5A6670';x.font='500 26px Inter,sans-serif';x.fillText(new Date().toLocaleDateString(LOCALE[S.lang]||'en-GB',{day:'numeric',month:'long',year:'numeric'}),W-pad,H-130);x.font='400 20px Inter,sans-serif';x.fillText('Photo: '+PHOTOS[k].by+' · '+PHOTOS[k].lic,W-pad,H-88);
 x.strokeStyle='#C98A2E';x.lineWidth=4;x.setLineDash([10,10]);x.strokeRect(W-pad-150,H-300,130,150);x.setLineDash([]);x.font='64px serif';x.textAlign='center';x.fillText('𓂀',W-pad-85,H-205);
 const blob=await new Promise(r=>cv.toBlob(r,'image/png'));if(!blob)return;const url=URL.createObjectURL(blob),file=new File([blob],'yalla-'+k+'.png',{type:'image/png'});
 const o=document.createElement('div');o.className='pcov';o.id='pcov';o.innerHTML=`<div class="pcbox"><img src="${url}" alt="${esc(L(p))}"><div class="row" style="gap:8px">${navigator.canShare&&navigator.canShare({files:[file]})?`<button class="btn gold" id="pc-share">${t('pcShare')}</button>`:''}<a class="btn sec" style="display:grid;place-items:center;text-decoration:none" href="${url}" download="yalla-${k}.png">${t('pcSave')}</a></div><button class="btn ghost" data-act="xCardClose">${t('back')}</button></div>`;document.body.appendChild(o);
 const sb=document.getElementById('pc-share');if(sb)sb.onclick=()=>navigator.share({files:[file],title:L(p)}).catch(()=>{})}
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act;
 if(a==='xCard'){el.disabled=true;makeCard(el.dataset.id).catch(()=>toast(t('error'))).finally(()=>{el.disabled=false})}
 else if(a==='xCardClose'){const o=document.getElementById('pcov');if(o)o.remove()}});
// splash with a 3D pyramid (once per visit)
(function(){try{if(sessionStorage.getItem('yalla-splash')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;sessionStorage.setItem('yalla-splash','1')}catch(_){return}
 const d=document.createElement('div');d.className='splash';d.setAttribute('aria-hidden','true');d.innerHTML=`<div class="spsun"></div><div class="pyr3"><i></i><i></i><i></i><i></i></div><div class="spsand"></div><img src="${LOGO}" alt="" class="splogo"><div class="spbar"><i></i></div>`;document.body.appendChild(d);
 setTimeout(()=>d.classList.add('out'),1500);setTimeout(()=>d.remove(),2100)})();
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD12 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS12 = r"""
/* ---------- v12 ---------- */
/* splash */
.splash{position:fixed;inset:0;z-index:200;pointer-events:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;background:radial-gradient(120% 90% at 50% 20%,#1E3A8A 0%,#0B1437 50%,#050A1F 100%);transition:opacity .55s ease,transform .55s ease}
.splash.out{opacity:0;transform:scale(1.04)}
.splash::before{content:'';position:absolute;inset:0;background-image:radial-gradient(1.4px 1.4px at 15% 20%,#fff,transparent),radial-gradient(1px 1px at 35% 12%,#fff,transparent),radial-gradient(1.6px 1.6px at 70% 18%,#fff,transparent),radial-gradient(1px 1px at 85% 35%,#fff,transparent),radial-gradient(1.2px 1.2px at 25% 40%,#fff,transparent),radial-gradient(1px 1px at 60% 30%,#fff,transparent);animation:tw 1.5s ease-in-out infinite alternate}
.spsun{position:absolute;top:22%;width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,rgba(253,230,138,.55),rgba(253,230,138,0) 65%);animation:sunr 1.6s ease-out both}
@keyframes sunr{from{transform:translateY(60px);opacity:0}to{transform:none;opacity:1}}
.pyr3{position:relative;width:130px;height:130px;transform-style:preserve-3d;transform:rotateX(-12deg) rotateY(0);animation:pyr 3.2s cubic-bezier(.45,.05,.3,1) infinite;margin-top:10px}
.pyr3 i{position:absolute;inset:0;clip-path:polygon(50% 0,100% 100%,0 100%);transform-origin:50% 100%}
.pyr3 i:nth-child(1){transform:translateZ(65px) rotateX(30deg);background:linear-gradient(160deg,#FDE68A,#C98A2E)}
.pyr3 i:nth-child(2){transform:rotateY(90deg) translateZ(65px) rotateX(30deg);background:linear-gradient(160deg,#E9B65C,#9A6412)}
.pyr3 i:nth-child(3){transform:rotateY(180deg) translateZ(65px) rotateX(30deg);background:linear-gradient(160deg,#C98A2E,#7A4E10)}
.pyr3 i:nth-child(4){transform:rotateY(270deg) translateZ(65px) rotateX(30deg);background:linear-gradient(160deg,#F3D9A4,#B07A22)}
@keyframes pyr{to{transform:rotateX(-12deg) rotateY(360deg)}}
.spsand{width:240px;height:18px;border-radius:50%;background:radial-gradient(ellipse,rgba(233,182,92,.45),transparent 70%);margin-top:-8px}
.splogo{width:150px;filter:brightness(0) invert(1);opacity:.95}
.spbar{width:140px;height:4px;border-radius:2px;background:rgba(255,255,255,.18);overflow:hidden}.spbar i{display:block;height:100%;width:0;background:var(--gold-g);animation:spb 1.4s ease forwards}
@keyframes spb{to{width:100%}}
/* floating nav on phones and tablets */
@media(max-width:1023px){.nav{bottom:calc(10px + env(safe-area-inset-bottom));width:min(calc(100% - 24px),696px);max-width:none;margin-inline-start:12px;border-radius:26px;border:1px solid rgba(255,255,255,.7);box-shadow:0 14px 38px rgba(19,32,43,.2);height:68px;padding-bottom:0;background:rgba(255,255,255,.82)}
 .nav button.on{color:var(--teal)}.nav button.on svg{background:var(--teal-l);border-radius:12px;padding:3px;box-sizing:content-box}
 html.dark .nav{background:rgba(15,26,33,.85);border-color:rgba(255,255,255,.08)}}
/* place page */
.pchips{display:flex;gap:8px;flex-wrap:wrap}
.pch{display:inline-flex;align-items:center;gap:6px;padding:8px 12px;border-radius:999px;background:#fff;border:1px solid rgba(230,223,210,.9);font-size:12.5px;font-weight:700;box-shadow:var(--sh1)}
.pch.ok{background:#E7F6EC;color:#0E7A3A;border-color:#BFE6CC}.pch.no{background:#FDECEC;color:#B91C1C;border-color:#F6C9C9}.pch.g{background:var(--gold-l);color:#7A4E10;border-color:#F1DDB0}
@media(max-width:1023px){body[data-view=place] .hero-photo{margin:0 -16px;border-radius:0 0 32px 32px;height:360px;min-height:360px;padding:22px}}
body[data-view=place] .hero-photo .h-display{font-size:34px!important;line-height:1.05}
.pcbtn{background:var(--gold-g)!important;color:#1E1406!important;border-color:transparent!important}
.pcov{position:fixed;inset:0;z-index:90;background:rgba(5,10,31,.82);backdrop-filter:blur(8px);display:grid;place-items:center;padding:18px;animation:stIn .25s ease-out}
.pcbox{width:min(440px,100%);display:flex;flex-direction:column;gap:10px}.pcbox img{width:100%;border-radius:18px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
/* live ticker */
.ticker{display:flex;align-items:center;gap:10px;margin-top:12px;border-radius:16px;background:#0B1437;color:#fff;padding:9px 10px;overflow:hidden;box-shadow:0 10px 24px rgba(11,20,55,.25)}
.tklive{flex:none;font-size:10.5px;font-weight:900;letter-spacing:.12em;padding:4px 8px;border-radius:8px;background:#DC2626;animation:tkl 1.4s ease-in-out infinite}@keyframes tkl{50%{opacity:.55}}
.tkm{flex:1;overflow:hidden;mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);-webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}
.tkt{display:inline-flex;gap:14px;white-space:nowrap;font-size:13px;animation:tk 28s linear infinite;align-items:center}.tkt i{color:#E9B65C;font-style:normal}
[dir=rtl] .tkt{animation-name:tkr}
@keyframes tk{to{transform:translateX(-50%)}}@keyframes tkr{to{transform:translateX(50%)}}
@media(prefers-reduced-motion:reduce){.tkt,.tklive{animation:none}}
/* profile card */
.profh{display:flex;align-items:center;gap:14px;padding:18px;border-radius:24px;color:#fff;background:linear-gradient(135deg,#0A7F8A,#055C66 55%,#0B1437);box-shadow:var(--sh2)}
.pav{width:62px;height:62px;border-radius:20px;display:grid;place-items:center;font-size:28px;font-weight:900;background:var(--gold-g);color:#1E1406;flex:none;font-family:'Space Grotesk',sans-serif}
.pstamp{border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.14);color:#fff;border-radius:16px;padding:8px 12px;display:flex;flex-direction:column;align-items:center;line-height:1.1}.pstamp b{font-size:22px}.pstamp span{font-size:11px;opacity:.9}
/* bookings as tickets */
body[data-view=bookings] main>.card{position:relative;border-radius:22px;border:none;background:linear-gradient(#fff,#fff) padding-box;box-shadow:var(--sh2);overflow:visible}
body[data-view=bookings] main>.card::before{content:'';position:absolute;inset-inline-start:0;top:0;bottom:0;width:8px;border-radius:22px 0 0 22px;background:var(--gold-g)}
[dir=rtl] body[data-view=bookings] main>.card::before{border-radius:0 22px 22px 0}
body[data-view=bookings] main>.card .row.between.small{border-top:2px dashed var(--line);padding-top:12px}
/* checkboxes */
.check input[type=checkbox]{appearance:none;-webkit-appearance:none;width:24px;height:24px;border-radius:8px;border:2px solid #CFC6B5;background:#fff;display:inline-grid;place-items:center;flex:none;margin:0;transition:all .15s;cursor:pointer}
.check input[type=checkbox]:checked{background:var(--grad);border-color:transparent;box-shadow:0 4px 10px rgba(5,92,102,.3)}
.check input[type=checkbox]:checked::after{content:'';width:6px;height:11px;border:solid #fff;border-width:0 3px 3px 0;transform:rotate(45deg) translate(-1px,-1px)}
.check:has(input:checked) span{text-decoration:line-through;color:var(--muted)}
.check{border-radius:16px;align-items:center}
/* onboarding banners */
body[data-view=ob1] main::before,body[data-view=ob2] main::before,body[data-view=ob3] main::before{content:'';display:block;height:150px;border-radius:24px;background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.35)),url(photos/pyramids.webp) center 60%/cover;box-shadow:var(--sh2)}
body[data-view=ob2] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.35)),url(photos/karnak.webp) center/cover}
body[data-view=ob3] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.35)),url(photos/rasmohammed.webp) center/cover}
.progress span{height:6px;border-radius:3px}.progress span.on{background:var(--gold-g)}
.opt{border-radius:18px;font-weight:700;box-shadow:var(--sh1);transition:all .15s}.opt.on{border:2px solid #C98A2E;background:var(--gold-l);color:#7A4E10;box-shadow:0 6px 16px rgba(201,138,46,.25)}
@media(min-width:1024px){body[data-view=ob1] main::before,body[data-view=ob2] main::before,body[data-view=ob3] main::before{height:220px}}
html.dark .pch{background:#16242D;border-color:var(--line);color:var(--ink)}html.dark .check input[type=checkbox]{background:#16242D;border-color:#3A4B55}html.dark body[data-view=bookings] main>.card{background:#16242D}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS12 + s[_si:]
