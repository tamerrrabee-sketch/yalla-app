"""Smoke test: opens every screen in all 6 languages and runs the key flows. Fails on any page error.
Run locally:  python3 -m http.server 8765 &  python3 tests/smoke.py"""
import asyncio, json, sys
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/'
VIEWS = ['welcome', 'ob1', 'ob2', 'ob3', 'home', 'visa', 'arrival', 'trip', 'explore', ['place', {'id': 'pyramids'}], 'guides', ['guide', {'id': 'mona'}],
         'move', 'bookings', 'price', 'eat', 'stay', 'care', ['careReq', {'i': 0}], 'help', 'settings', 'join', 'privacy',
         'tools', 'saferide', 'fakecall', 'embassy', 'plans', 'before', 'packing', 'ramadan', 'metro', 'transit', 'shopping', 'passport', 'journal', 'meds', ['receipt', {'id': 'none'}],
         'excards', 'alarm', 'ecard', 'split', 'budget', 'bargain', 'tripprint', 'favs', 'distance', 'hotelloc', 'nearby', 'units', 'numbers', 'bigtext',
         'water', 'stats', 'data', 'display', 'keys', 'search',
         'daymap', 'planqr', 'trips', 'areas', 'compare', 'cash', 'rates', 'phrases', 'quiz', 'days', 'signs', 'holidays', 'qibla', 'timer', 'timeconv', 'pins', 'whatsnew', 'terms', 'planner'] + [['g', {'id': g}] for g in ['sc', 'lp', 'hl', 'mn', 'cs', 'fd', 'wm', 'ag', 'nt', 'dh', 'nl', 'pg', 'kf', 'su', 'mc', 'mq', 'tp', 'qf', 'bp', 'tx']] + [['city', {'id': c}] for c in ['cairo', 'luxor', 'aswan', 'alex', 'sinai']]

async def main():
    problems = []
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": "/usr/bin/google-chrome", "args": ["--no-sandbox"]} if __import__("os").path.exists("/usr/bin/google-chrome") and not __import__("os").environ.get("CI") else {}))
        for lang in ['en', 'ar', 'fr', 'de', 'ru', 'zh']:
            ctx = await b.new_context(viewport={'width': 360, 'height': 780}, geolocation={'latitude': 29.98, 'longitude': 31.13}, permissions=['geolocation'])
            # CSP (C16): every refused script/style/connection is recorded and fails the test.
            await ctx.add_init_script("window.__csp=[];document.addEventListener('securitypolicyviolation',e=>window.__csp.push(e.effectiveDirective+' '+(e.blockedURI||'inline')+' @'+(e.sourceFile||'')+':'+e.lineNumber))")
            pg = await ctx.new_page()
            pg.on('pageerror', lambda e, l=lang: problems.append(f'[{l}] page error: {e}'))
            await pg.route('**/config.js', lambda r: r.fulfill(body='window.YALLA_CONFIG={}', content_type='application/javascript'))
            await pg.goto(BASE, wait_until='load'); await pg.wait_for_timeout(800)
            await pg.click('.lang'); await pg.click(f'[data-act="pickLang"][data-l="{lang}"]'); await pg.wait_for_timeout(600)
            if await pg.evaluate('YallaApp.state().lang') != lang: problems.append(f'[{lang}] language did not switch')
            for v in VIEWS:
                name, arg = (v if isinstance(v, list) else [v, {}])
                await pg.evaluate(f'YallaApp.go({json.dumps(name)},{json.dumps(arg)})'); await pg.wait_for_timeout(150)
                if not (await pg.inner_text('#app')).strip(): problems.append(f'[{lang}] {name}: empty screen')
            # booking flow
            # sample guides are labelled examples and cannot be booked
            await pg.evaluate("YallaApp.go('guide',{id:'mona'})"); await pg.wait_for_timeout(200)
            if await pg.locator('[data-act="bookGuide"]').count():
                problems.append(f'[{lang}] sample guide could be booked')
            # a real (non-sample) guide can be booked
            await pg.evaluate("""YallaApp.setGuides([{id:'t_real',name:'Test',ar:'تست',f:false,langs:['EN'],rating:0,n:0,price:1200,
                svc:{en:'Test tour',ar:'جولة'},bio:{en:'',ar:''}}])""")
            await pg.evaluate("YallaApp.go('guide',{id:'t_real'})"); await pg.click('[data-act="bookGuide"]')
            await pg.fill('#c-when', '2030-01-10T09:00'); await pg.click('[data-act="pay"]'); await pg.wait_for_timeout(300)
            if await pg.evaluate('YallaApp.state().bookings.length') < 1: problems.append(f'[{lang}] booking failed')
            # SOS hold
            await pg.evaluate("YallaApp.go('home')"); await pg.wait_for_timeout(200)
            box = await pg.locator('#sos').bounding_box(); await pg.mouse.move(box['x'] + 30, box['y'] + 30)
            await pg.mouse.down(); await pg.wait_for_timeout(3300); await pg.mouse.up(); await pg.wait_for_timeout(300)
            if not await pg.locator('.overlay a[href="tel:126"]').count(): problems.append(f'[{lang}] SOS screen did not open')
            await pg.wait_for_timeout(300)
            # without the cloud, SOS must not claim it was sent
            if await pg.evaluate("document.querySelector('#sos-h').textContent===YallaApp.t('sosSent')"): problems.append(f'[{lang}] SOS claims sent while offline from Yalla')
            for v in await pg.evaluate('window.__csp||[]'): problems.append(f'[{lang}] CSP refused: {v}')
            # the async web-font stylesheet (src/fonts.ts, no inline onload) is switched on once it has loaded
            if await pg.evaluate("(l=>!!(l&&l.sheet&&l.media!=='all'))(document.querySelector('link[data-async-font]'))"):
                problems.append(f'[{lang}] web fonts loaded but not applied')
            await ctx.close()
        await b.close()
    print('\n'.join(problems) or 'All screens and flows OK in 6 languages.')
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    asyncio.run(main())
