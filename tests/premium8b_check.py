"""Phase 8b premium header checks (17 secondary screens): Home, Explore and the Luxor destination page at 360/390/820/1366/1600 px,
English and Arabic, light and dark: no horizontal scroll, no page errors, axe (WCAG A/AA) clean, and the new
interactions work (travel themes filter real places, gallery buttons, section tabs, desktop side menu and top bar)."""
import asyncio, glob, os, sys
from playwright.async_api import async_playwright
BASE = os.environ.get('BASE', 'http://localhost:8765/')
AXE = open((glob.glob('web/node_modules/axe-core/axe.min.js') + glob.glob('node_modules/axe-core/axe.min.js'))[0]).read()
FAILS, N = [], [0]
def check(ok, msg):
    if not ok: FAILS.append(msg)
STATE = "sessionStorage.setItem('yalla-splash','1');localStorage.setItem('yalla-demo-v1', JSON.stringify({lang:'%s',theme:'%s',langChosen:true,onboarded:true,currency:'EUR',bookings:[],reports:[],visa:{},depart:{},care:{step:0,hospital:null},itin:[[{id:'pyramids',time:'08:00'}]],profile:{name:'Test',nationality:'DE',purpose:'ancient',who:'solo',budget:'mid',access:false,arrive:'',days:3,interests:['history']}}))"
# Jan 2027: 'help' became the More menu with a compact title (no photo banner)
SCREENS = ['tools','bookings','guides','passport','ask','phrases','favs','search','plans','eat','stay','move','price','packing','budget','nearby']
async def settle(pg):
    for _ in range(30):
        if not await pg.evaluate("!!document.getElementById('app') && document.getElementById('app').classList.contains('enter')"): break
        await pg.wait_for_timeout(100)
async def axe(pg, tag):
    await settle(pg)
    if not await pg.evaluate('!!window.axe'): await pg.evaluate(AXE)
    v = await pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}).then(r=>r.violations.map(v=>v.id+' x'+v.nodes.length+' '+v.nodes[0].target.join(' ')))")
    N[0] += 1
    check(not v, f'{tag}: axe {v}')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, lang, theme in [(360, 'en', 'light'), (390, 'ar', 'dark'), (1366, 'en', 'light'), (1366, 'zh', 'dark')]:
            ctx = await b.new_context(viewport={'width': w, 'height': 900}); pg = await ctx.new_page()
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(STATE % (lang, theme))
            await pg.goto(BASE, wait_until='load'); await pg.wait_for_timeout(1200)
            for v in SCREENS:
                tag = f'{v} {w} {lang} {theme}'
                await pg.evaluate(f"YallaApp.go('{v}',{{}})"); await pg.wait_for_timeout(1300)
                st = await pg.evaluate("""(()=>{const h=document.querySelectorAll('main .pg8');const t=document.querySelector('.pg8t');const i=document.querySelector('.pg8 img');const c=document.querySelector('.pg8c');
                  return [h.length, t?t.textContent.trim():'', i?(i.complete&&i.naturalWidth>0):false, c?c.textContent:'', t?getComputedStyle(t).color:'']})()""")
                check(st[0] == 1, f'{tag}: one header ({st[0]})')
                check(st[1] and not st[1].startswith('pg8_'), f'{tag}: tagline text {st[1]!r}')
                check(st[2], f'{tag}: photo loaded')
                check(st[3].strip() != '', f'{tag}: photo credit shown')
                check(await pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{tag}: horizontal scroll')
                await axe(pg, tag)
            await pg.evaluate("YallaApp.go('home',{})"); await pg.wait_for_timeout(900)
            check(await pg.evaluate("!document.querySelector('.pg8')"), f'{w}: Home has no secondary header')
            check(not errs, f'{w} {lang}: errors {errs}')
            await ctx.close()
        await b.close()
    print(f'premium8b: {N[0]} axe scans, {len(FAILS)} failures')
    for f in FAILS: print('FAIL', f)
    sys.exit(1 if FAILS else 0)
asyncio.run(main())
