"""Phase 13 browser checks: the private city-stamp passport.
390 and 1280 px, English and Arabic, light and dark; axe-core; no page-wide horizontal scroll; cards open the right
screen; no Content Security Policy violations from the app. Run with the built app served on :8765."""
import asyncio, sys
from playwright.async_api import async_playwright

import os
BASE = os.environ.get('BASE', 'http://localhost:8765/')
AXE = open('web/node_modules/axe-core/axe.min.js').read()
FAILS = []; N = [0]
def check(ok, what):
    if not ok: FAILS.append(what)

CSP_SEEN = {}
async def axe(pg, what, seen):
    n = len(seen)
    [await pg.wait_for_timeout(100) for _ in range(30) if await pg.evaluate("!!document.getElementById('app') && document.getElementById('app').classList.contains('enter')")]  # enter-done: let the screen entrance finish
    await pg.evaluate(AXE)
    v = await pg.evaluate("axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>r.violations.map(v=>v.id+' '+v.nodes[0].target))")
    check(not v, f'axe {what}: {v}'); N[0] += 1
    await pg.wait_for_timeout(400); del seen[n:]   # axe-core adds its own <style>; not the app's

async def page(b, lang, width, theme='light', geo=None):
    ctx = await b.new_context(viewport={'width': width, 'height': 900}, geolocation=geo, permissions=['geolocation'] if geo else [], accept_downloads=True)
    pg = await ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    csp = []; CSP_SEEN[id(pg)] = csp
    pg.on('console', lambda m: csp.append(m.text[5:]) if m.text.startswith('VIOL ') else None)
    # only violations raised by the app's own files count; test tools injected with evaluate() have no source file
    await pg.add_init_script("document.addEventListener('securitypolicyviolation',e=>{if(e.sourceFile)console.log('VIOL '+e.violatedDirective+' '+e.sourceFile+':'+e.lineNumber)})")
    await pg.route('**/config.js', lambda r: r.fulfill(body='window.YALLA_CONFIG={}', content_type='application/javascript'))
    await pg.add_init_script("localStorage.setItem('yalla-demo-v1', JSON.stringify({lang:'%s',theme:'%s',langChosen:true,onboarded:true,currency:'EUR',bookings:[],reports:[],visa:{},depart:{},care:{step:0,hospital:null},itin:[],profile:{name:'T',nationality:'DE',purpose:'ancient',who:'solo',budget:'mid',access:false,arrive:'',days:3,interests:['history']}})); sessionStorage.setItem('yalla-splash','1');" % (lang, theme))
    await pg.goto(BASE); await pg.wait_for_timeout(1200)
    return pg, errs, csp

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for lang, width, theme in [('en', 390, 'light'), ('ar', 390, 'light'), ('en', 1280, 'light'), ('en', 390, 'dark')]:
            tag = f'{lang} {width} {theme}'
            pg, errs, csp = await page(b, lang, width, theme, {'latitude': 25.70, 'longitude': 32.64})
            await pg.evaluate("YallaApp.go('citypass',{})"); await pg.wait_for_timeout(900)
            check(await pg.locator('.cp13ph').count() == 20, f'{tag}: 20 empty slots')
            await axe(pg, tag + ' empty', csp)
            await pg.click('[data-act=cpHere]'); await pg.wait_for_timeout(1500)
            check(await pg.evaluate("!!YallaApp.state().cityStamps.luxor && YallaApp.state().cityStamps.luxor.how==='gps'"), f'{tag}: location stamp for Luxor')
            check(await pg.evaluate("!/latitude|longitude|25\\.7/.test(localStorage.getItem('yalla-demo-v1'))"), f'{tag}: position not stored')
            await pg.click('[data-act=cpSel][data-id=siwa]'); await pg.wait_for_timeout(300)
            await axe(pg, tag + ' sheet', csp)
            await pg.click('[data-act=cpHand]'); await pg.wait_for_timeout(400)
            check(await pg.locator('.cp13st.on').count() == 2, f'{tag}: two stamps shown')
            check(await pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{tag}: no horizontal scroll')
            await axe(pg, tag + ' stamped', csp)
            if lang == 'en' and width == 390 and theme == 'light':
                async with pg.expect_download() as d: await pg.click('[data-act=cpImg]')
                dl = await d.value; pth = await dl.path()
                check(open(pth, 'rb').read(8) == b'\x89PNG\r\n\x1a\n', 'passport image is a PNG')
            if len(sys.argv) > 1: await pg.screenshot(path=f'{sys.argv[1]}/citypass-{lang}-{width}-{theme}.png', full_page=True)
            check(not errs, f'{tag}: page errors {errs}'); check(not csp, f'{tag}: CSP {csp}')
            await pg.context.close()
        # location off: a clear message, nothing stamped
        pg, errs, csp = await page(b, 'en', 390)
        await pg.evaluate("YallaApp.go('citypass',{})"); await pg.wait_for_timeout(700)
        await pg.click('[data-act=cpHere]'); await pg.wait_for_timeout(1500)
        check(await pg.evaluate("Object.keys(YallaApp.state().cityStamps||{}).length") == 0, 'location off: nothing stamped')
        await b.close()
    print(f'phase13: {N[0]} axe checks')
    if FAILS: print('FAILED:'); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('phase13: ALL CHECKS PASSED')
asyncio.run(main())
