# Yalla v4: responsive web layout (desktop sidebar, full-width pages, tablet sizing). Phone layout unchanged.
# Run by tools/build_index.py after enhance_v3.

# sidebar extras (hidden on phones): logo on top, more links
rep("""if(!inOb){html+=`<nav class="nav" aria-label="Main">""",
    """if(!inOb){html+=`<nav class="nav" aria-label="Main"><button class="nav-logo" data-act="nav" data-v="home" aria-label="Yalla"><img src="${LOGO}" alt="Yalla"></button>""")
# extra desktop links after the main tabs
_r = _re3.search(r"\.join\(''\)\}</nav>`", s)
assert _r, 'nav end not found'
s = s.replace(".join('')}</nav>`", ".join('')}<div class=\"nav-extra\">${[['tools','bulb','toolsT'],['bookings','list','bookingsT'],['settings','gear','settings']].map(([v,i,k])=>`<button class=\"${view.name===v?'on':''}\" data-act=\"nav\" data-v=\"${v}\">${ic(i)}${t(k)}</button>`).join('')}</div></nav>`", 1)

DESK = (
 ".nav .nav-logo,.nav .nav-extra{display:none}"
 # tablet: wider column, same phone design
 "@media(min-width:600px) and (max-width:1023px){#app,.nav,.sheet{max-width:720px}.tgrid{grid-template-columns:repeat(4,minmax(0,1fr))}.hero-photo{height:320px}}"
 # desktop / laptop
 "@media(min-width:1024px){"
 "html,body{height:auto}body{display:block!important;padding:0!important;background:var(--sand)}"
 "#app{max-width:none!important;border-radius:0!important;box-shadow:none!important;min-height:100vh;padding-inline-start:264px}"
 ".nav{position:fixed;top:0;bottom:0;inset-inline-start:0;left:auto;width:264px;max-width:none;height:auto;display:flex;flex-direction:column;gap:4px;padding:20px 16px 24px;border-top:none;border-inline-end:1px solid var(--line);background:#fff;overflow:auto}"
 "[dir=ltr] .nav{left:0}[dir=rtl] .nav{right:0}"
 ".nav-logo{display:block!important;height:auto!important;padding:4px 10px 22px!important;justify-content:flex-start!important}.nav-logo img{height:40px;width:auto}"
 ".nav button{flex-direction:row!important;justify-content:flex-start!important;gap:12px!important;height:46px;padding:0 14px;border-radius:12px;font-size:15px!important;text-align:start}"
 ".nav button:hover{background:var(--sand)}.nav button.on{background:var(--teal-l)}.nav button.on::after{display:none!important}"
 ".nav-extra{display:flex!important;flex-direction:column;gap:4px;border-top:1px solid var(--line);margin-top:10px;padding-top:10px}"
 ".sos-slot{order:99;margin-top:auto;padding:16px 0 0!important;align-items:stretch!important;gap:6px}"
 ".nav .sos-fab,.sos-fab{position:relative!important;top:auto!important;left:auto!important;margin:0!important;width:100%!important;height:58px!important;border-radius:16px!important;outline:none!important;font-size:18px!important}"
 ".sos-hint{text-align:center;font-size:12px!important}"
 ".top{padding:18px 48px;border-bottom:1px solid var(--line);background:rgba(247,243,236,.96)}.top h1{font-size:24px}"
 "main{max-width:1180px;width:100%;margin:0 auto;padding:28px 48px 72px!important}"
 ".grid3{grid-template-columns:repeat(auto-fit,minmax(100px,1fr))}.top>img{display:none}.nav .sos-fab{justify-content:center!important;display:grid!important}.grid2{grid-template-columns:repeat(4,minmax(0,1fr))}"
 ".tgrid{grid-template-columns:repeat(auto-fill,minmax(170px,1fr))}"
 ".qa{height:108px;font-size:14px}.qa svg{width:28px;height:28px}"
 "div.stack:has(> .list-item + .list-item),div.stack:has(> .card + .card + .card){display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}"
 ".hero-photo{height:440px}.hero{padding:36px}"
 ".overlay{align-items:center}.sheet{border-radius:24px;max-width:560px;padding:28px}"
 ".toast{bottom:40px;margin-inline-start:132px}"
 "input,select,textarea{max-width:720px}"
 "h2.h-display{font-size:34px!important}"
 "html.dark .nav{background:#0F1A21}html.dark body{background:#0B141A}"
 "}"
 "@media(min-width:1440px){main{max-width:1280px}}"
)
assert s.count("</style>") >= 1
s = s.replace("</style>", DESK + "</style>", 1)
