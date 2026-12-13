# Iterations 33-35: fair-price range bars, trip countdown on the home photo, city weather chip on place pages.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)
# 33 price range bars: one shared scale (log) so items can be compared at a glance
rep1("""${items.map(f=>`<div class="list-item"><div style="flex:1"><div class="b small">${L(f)}</div><div class="xs muted ltr">${conv(f.lo)?conv(f.lo)+' – '+conv(f.hi).replace('≈ ',''):''}</div></div><div class="b small ltr">EGP ${f.lo}–${f.hi}</div></div>`).join('""",
     """${items.map(f=>`<div class="list-item prw"><div style="flex:1;min-width:0"><div class="b small">${L(f)}</div><div class="xs muted ltr">${conv(f.lo)?conv(f.lo)+' – '+conv(f.hi).replace('≈ ',''):''}</div></div><div class="b small ltr">EGP ${f.lo}–${f.hi}</div>${prBar(f)}</div>`).join('""")
# 34 countdown chip on the home photo
rep1("""${LIVE.temp!=null?`<span class="hxchip ltr">☀️ ${LIVE.temp}°C</span>`:''}</div>
 <div class="hxbody">""", """<span style="display:flex;gap:6px;flex-wrap:wrap">${tripCountdown()}${LIVE.temp!=null?`<span class="hxchip ltr">☀️ ${LIVE.temp}°C</span>`:''}</span></div>
 <div class="hxbody">""")
# 35 city weather chip on place pages
rep1("""<span class="pch">📍 ${t('city_'+cityOf(k))}</span></div>`}""", """<span class="pch">📍 ${t('city_'+cityOf(k))}</span>${(()=>{const w=cityWx(cityOf(k));return w&&w.t!=null?`<span class="pch ltr">🌡 ${w.t}°C · ${w.mn}–${w.mx}°</span>`:''})()}</div>`}""")
MOD23 = r"""
// ---------------- iterations 33-35 ----------------
function prBar(f){const lg=v=>Math.log10(Math.max(1,v)),mn=lg(5),mx=lg(2500),a=Math.max(0,(lg(f.lo)-mn)/(mx-mn)),b=Math.min(1,(lg(f.hi)-mn)/(mx-mn));return `<div class="prb" aria-hidden="true"><span style="inset-inline-start:${(a*100).toFixed(1)}%;width:${Math.max(3,(b-a)*100).toFixed(1)}%"></span></div>`}
function tripCountdown(){const P=S.profile;if(!P.arrive)return '';const n=Math.ceil((new Date(P.arrive+'T00:00')-new Date(new Date().toDateString()))/86400000);return n>0?`<span class="hxchip cdn">✈ ${esc(t('bgDays',{n}))}</span>`:''}
{const _cw=cityWx;cityWx=function(c){const had=!!LIVE.cwx[c];const r=_cw(c);if(!had&&view.name==='place'){const w=setInterval(()=>{if(LIVE.cwx[c]&&LIVE.cwx[c].t!=null){clearInterval(w);if(view.name==='place')render()}},800);setTimeout(()=>clearInterval(w),15000)}return r}}
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();", MOD23 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
CSS27 = r"""
/* ---------- iterations 33-35 ---------- */
.prb{position:relative;height:8px;border-radius:4px;margin-top:8px;background:linear-gradient(90deg,#DCFCE7,#FEF3C7 50%,#FEE2E2)}
.prb span{position:absolute;top:-2px;bottom:-2px;border-radius:6px;background:var(--grad);box-shadow:0 2px 6px rgba(5,92,102,.35)}
.prw{align-items:flex-start;flex-wrap:wrap;row-gap:4px}.prw .prb{flex-basis:100%;margin-top:6px}
.hxchip.cdn{background:rgba(233,182,92,.9);color:#1E1406;border-color:transparent}
html.dark .prb{background:linear-gradient(90deg,#14532D,#713F12 50%,#7F1D1D)}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS27 + s[_si:]
