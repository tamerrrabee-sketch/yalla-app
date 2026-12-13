# Iteration 6 (dark theme + page background): one continuous background on long pages, dark-mode fixes.
CSS14 = r"""
/* ---------- iteration 6 ---------- */
html{background:var(--sand)}body{min-height:100vh;height:auto!important}
html.dark{background:#0B141A}html.dark body{background-color:#0B141A}
html.dark .hxq{background:#16242D}html.dark .hxq input{background:transparent!important;color:var(--ink)!important}
html.dark .hxmic{background:#123A3D!important}
html.dark .trust .tr svg{background:#123A3D}
html.dark .card.empty::before{background-color:#123A3D}
html.dark .emap{box-shadow:0 0 0 1px rgba(255,255,255,.06)}
html.dark .ticker{box-shadow:0 0 0 1px rgba(255,255,255,.08)}
html.dark .pphero .badge{background:rgba(255,255,255,.18)}
html.dark .stamp .stn{color:var(--ink)}
html.dark .sti{border-color:#3A4B55}
html.dark body[data-view=home] .grid3 .qa,html.dark .tgrid .qa{background:#16242D}
html.dark .sppace button.on{border-color:#A78BFA}
html.dark .ptag.g,html.dark .pch.g,html.dark .tag.gold{color:#F1C77A}html.dark .pch.ok{background:#0F2E1C;color:#6EE7A0;border-color:#1F5135}html.dark .pch.no{background:#3B1414;color:#FCA5A5;border-color:#5B2121}
html.dark a,html.dark .tl .tm,html.dark .nav button.on,html.dark .tel{color:#5EEAD4}
html.dark .sos-hint{color:#FB923C!important}
html.dark [style*="color:#B91C1C"]{color:#FCA5A5!important}html.dark [style*="color:#0E7A3A"]{color:#6EE7A0!important}
html.dark body[data-view=guides] .list-item .small.b{color:#F1C77A}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS14 + s[_si:]

# ---------- iteration 7: desktop home composition (map beside golden hour, weather and rates) ----------
rep("h+=egyptMap();h+=`<div class=\"sech\"><div class=\"sec-title\">${t('topSights')}", "h+=`<div class=\"hgrid\"><div class=\"hmain\">${egyptMap()}</div><div class=\"hside\">${goldCard(homeCity())}${wk7()}${fxV10()}</div></div>`;h+=`<div class=\"sech\"><div class=\"sec-title\">${t('topSights')}")
rep("h+=goldCard(homeCity())+wk7()+fxV10();", "")
CSS15 = r"""
/* ---------- iteration 7 ---------- */
.hside .sunc,.hside .wk,.hside .fx{margin-top:16px}
@media(min-width:1024px){
 .hgrid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:20px;align-items:start}
 .hside{display:flex;flex-direction:column;gap:16px;padding-top:44px}.hside .sunc,.hside .wk,.hside .fx{margin-top:0}
 .hside .sunc{flex-direction:column;align-items:stretch;gap:12px;padding:18px}.hside .sunc>.xs{max-width:none}
 .emap svg{max-height:460px}
 .stories{gap:20px}.sring{width:78px;height:78px}.sbub{width:84px}
}
@media(min-width:1440px){.hgrid{grid-template-columns:minmax(0,1.5fr) minmax(0,1fr)}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS15 + s[_si:]

# ---------- iteration 10: content security policy (limits where the app may load from and send data to) ----------
_CSP = ("default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://unpkg.com https://esm.sh https://challenges.cloudflare.com; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data: blob: https://tile.openstreetmap.org https://*.tile.openstreetmap.org https://unpkg.com https://api.qrserver.com; "
        "connect-src 'self' https://esm.sh https://mvpwzobxuijvntcgvdru.supabase.co wss://mvpwzobxuijvntcgvdru.supabase.co https://api.open-meteo.com https://air-quality-api.open-meteo.com https://api.aladhan.com https://date.nager.at https://overpass-api.de https://open.er-api.com https://unpkg.com https://fonts.googleapis.com https://fonts.gstatic.com; "
        "frame-src https://challenges.cloudflare.com; worker-src 'self'; manifest-src 'self'; media-src 'self' data: blob:; "
        "object-src 'none'; base-uri 'self'; form-action 'self'")
assert s.count('<link rel="manifest" href="manifest.webmanifest">') == 1
s = s.replace('<link rel="manifest" href="manifest.webmanifest">', '<meta http-equiv="Content-Security-Policy" content="' + _CSP + '">\n<meta name="referrer" content="strict-origin-when-cross-origin">\n<link rel="manifest" href="manifest.webmanifest">')
