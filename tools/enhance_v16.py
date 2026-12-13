# Iteration 11: My Trip – photo timeline with travel time between stops, photo suggestion rail from the same city.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

rep1("""${items.length?items.map((a,i)=>{const pl=PLACES[a.id];return `<div class="list-item"><input aria-label="Time\"""",
     """${items.length?items.map((a,i)=>{const pl=PLACES[a.id];return `${i?legChip(items[i-1],a):''}<div class="list-item itin"><span class="ithumb" style="${thumbBg(a.id,pl.color)}" aria-hidden="true"></span><input aria-label="Time\"""")
_ss = s.index("""<div class="sec-title">${t('suggestions')}</div><div class="stack">${sug.map(k=>""")
_se = s.index("""</button></div>`).join('')}</div>""", _ss) + len("""</button></div>`).join('')}</div>""")
s = s[:_ss] + """<div class="sec-title">${t('suggestions')}</div>${sugRail(sug,d)}""" + s[_se:]

MOD17 = r"""
// ---------------- iteration 11: trip timeline ----------------
function legChip(a,b){const A=COORDS[a.id],B=COORDS[b.id];if(!A||!B)return '<div class="leg"><span></span></div>';const km=kmLL(A,B);let txt;
 if(km<0.15)txt='📍';else if(km<2.5)txt='🚶 '+t('walkMin',{m:Math.max(1,Math.round(km*13))});else if(km<60)txt='🚗 '+t('dsMin',{n:Math.max(5,Math.round(km*1.35/18*60))})+' · <span class="ltr">'+km.toFixed(km<10?1:0)+' km</span>';else txt='✈ <span class="ltr">'+Math.round(km)+' km</span>';
 return `<div class="leg"><span>${txt}</span></div>`}
function sugRail(sug,d){const day=S.itin[d]||[],c=day.length&&PLACES[day[0].id]?cityOf(day[0].id):homeCity();const L1=sug.slice().sort((a,b)=>(cityOf(b)===c)-(cityOf(a)===c)||(PHOTOS[b]?1:0)-(PHOTOS[a]?1:0));
 return `<div class="rail">${L1.map(k=>{const p=PLACES[k];return `<div class="sgc"><button class="sgi" data-act="place" data-id="${k}" aria-label="${esc(L(p))}">${PHOTOS[k]?`<img src="photos/${k}-t.webp" alt="" loading="lazy">`:''}<span class="pgrad"></span><span class="sgn">${esc(L(p))}</span><span class="sga">${t('city_'+cityOf(k))}</span></button><button class="sgadd" data-act="addAct" data-id="${k}" aria-label="${t('addActivity')}: ${esc(L(p))}">${ic('plus','#fff',18)}</button></div>`}).join('')}</div>`}
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD17 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

CSS18 = r"""
/* ---------- iteration 11 ---------- */
.list-item.itin{display:grid;grid-template-columns:54px auto 1fr auto auto auto;grid-template-areas:"th nm nm nm nm rm" "th tm . up dn nx";gap:6px 8px;align-items:center;padding:12px;border-radius:20px}
.itin .ithumb{grid-area:th;width:54px;height:54px;border-radius:16px;align-self:start}
.itin>input{grid-area:tm;width:72px!important;height:36px!important;border-radius:12px!important;text-align:center;background:var(--teal-l)!important;border:none!important;color:var(--teal-d)}
.itin>button[data-act=place]{grid-area:nm}.itin>[data-act=rm]{grid-area:rm}.itin>[data-dir="-1"]{grid-area:up}.itin>[data-dir="1"]{grid-area:dn}.itin>[data-act=xMoveNext]{grid-area:nx}
.itin .iconbtn{width:34px!important;height:34px!important}
.leg{position:relative;display:flex;align-items:center;padding-inline-start:38px;height:34px}
.leg::before{content:'';position:absolute;inset-inline-start:39px;top:-4px;bottom:-4px;border-inline-start:2px dashed #CFC6B5}
.leg>span{position:relative;margin-inline-start:16px;font-size:12px;font-weight:700;color:var(--muted);background:var(--sand);padding:3px 10px;border-radius:999px;border:1px solid var(--line)}
.leg>span:empty{display:none}
.sgc{position:relative;width:170px;height:200px;border-radius:20px;overflow:hidden;box-shadow:var(--sh1)}
.sgi{position:absolute;inset:0;border:none;padding:0;background:linear-gradient(135deg,#0A7F8A,#13202B);color:#fff;text-align:start}
.sgi img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.sgn{position:absolute;inset-inline:12px;bottom:28px;font-weight:800;font-size:14px;line-height:1.2;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}
.sga{position:absolute;inset-inline:12px;bottom:10px;font-size:11.5px;opacity:.9}
.sgadd{position:absolute;top:10px;inset-inline-end:10px;width:38px;height:38px;border-radius:19px;border:none;background:var(--gold-g);display:grid;place-items:center;box-shadow:0 6px 14px rgba(0,0,0,.3)}
.sgadd svg{stroke:#1E1406}
html.dark .leg>span{background:#0F1A21;border-color:var(--line)}html.dark .itin>input{background:#123A3D!important;color:#9FDAD4}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS18 + s[_si:]

# ---------- iteration 12: Arabic / right-to-left fixes ----------
rep1('<div class="emap"><svg viewBox="-10 -12 395 330" role="group"', '<div class="emap"><svg viewBox="-10 -12 395 330" direction="ltr" style="direction:ltr" role="group"')
rep1('<text x="40" y="6" class="msea">Mediterranean</text><text x="330" y="190" class="msea" transform="rotate(62 330 190)">Red Sea</text>',
     '<text x="40" y="6" class="msea">${t(\'seaMed\')}</text><text x="330" y="190" class="msea" transform="rotate(62 330 190)">${t(\'seaRed\')}</text>')

# ---------- iteration 13: first paint – the photo slideshow starts after the first touch, scroll or key ----------
CSS19 = r"""
/* ---------- iteration 13 ---------- */
html:not(.yint) .hxs:not(:first-child){display:none}
html:not(.yint) .hxs:first-child{animation:kb 18s ease-out forwards;opacity:1}
@keyframes kb{from{transform:scale(1.08)}to{transform:scale(1)}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS19 + s[_si:]
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    "['pointerdown','keydown','touchstart','wheel','scroll'].forEach(ev=>addEventListener(ev,function f(){document.documentElement.classList.add('yint');['pointerdown','keydown','touchstart','wheel','scroll'].forEach(x=>removeEventListener(x,f,true))},{passive:true,capture:true,once:true}));\n"
    "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
