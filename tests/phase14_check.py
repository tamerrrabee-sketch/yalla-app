"""Phase 14 browser checks: the cinematic Home hero (enhanced photo, light effects, credit, reduced motion)."""
import asyncio, sys
from playwright.async_api import async_playwright
import os
BASE = os.environ.get('BASE', 'http://localhost:8765/')
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
STATE = "sessionStorage.setItem('yalla-splash','1');localStorage.setItem('yalla-demo-v1', JSON.stringify({lang:'%s',langChosen:true,onboarded:true,currency:'EUR',bookings:[],reports:[],visa:{},depart:{},care:{step:0,hospital:null},itin:[[{id:'pyramids',time:'08:00'}]],profile:{name:'',nationality:'DE',purpose:'ancient',who:'solo',budget:'mid',access:false,arrive:'',days:3,interests:['history']}}))"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        axe_src = open([*__import__('glob').glob('web/node_modules/axe-core/axe.min.js'), *__import__('glob').glob('node_modules/axe-core/axe.min.js')][0]).read()
        for lang, w, motion in [('en', 390, 'no-preference'), ('ar', 390, 'no-preference'), ('en', 1280, 'no-preference'), ('ar', 1280, 'no-preference'), ('en', 390, 'reduce')]:
            tag = f'{lang} {w} {motion}'
            ctx = await b.new_context(viewport={'width': w, 'height': 860}, reduced_motion=motion)
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(STATE % lang)
            await pg.goto(BASE, wait_until='load'); await pg.wait_for_timeout(3000)
            src = await pg.evaluate("document.querySelector('.h14img').currentSrc")
            check('-hero' in src, f'{tag}: enhanced photo used ({src})')
            check(await pg.evaluate("document.querySelector('.h14img').naturalWidth>0"), f'{tag}: photo loaded')
            check(await pg.evaluate("/Yalla|يلا/.test(document.querySelector('.h8cr').textContent)"), f'{tag}: credit says the colours were enhanced')
            fx = await pg.evaluate("document.querySelector('.h14').classList.contains('fx')")
            check(fx == (motion != 'reduce'), f'{tag}: effects on={fx}')
            check(await pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'{tag}: no horizontal scroll')
            await pg.evaluate(axe_src)
            res = await pg.evaluate("axe.run(document.querySelector('.h14'),{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+': '+v.nodes.length))")
            check(not res, f'{tag}: axe {res}')
            check(not errs, f'{tag}: errors {errs}')
            if len(sys.argv) > 1: await pg.screenshot(path=f'{sys.argv[1]}/hero-{lang}-{w}-{motion}.png')
            await ctx.close()
        await b.close()
    if FAILS: print('PHASE 14 CHECK FAILED:'); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('Phase 14 checks OK (hero: enhanced photo, credit, effects off with reduced motion, 390/1280, Arabic, axe 0 violations)')
asyncio.run(main())
