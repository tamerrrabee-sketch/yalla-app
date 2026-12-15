"""Accessibility (axe-core, WCAG 2 A/AA) and screenshots of the standard screens, in light, dark and Arabic.

  python3 tests/ui_check.py axe                 # 0 violations required; BASE defaults to http://localhost:8765/
  python3 tests/ui_check.py shots OUTDIR        # 390 and 1280 px screenshots (look at them)
  python3 tests/ui_check.py compare OUTDIR REF_BASE   # pixel comparison of BASE against REF_BASE (old build)
  python3 tests/ui_check.py styles REF_BASE     # computed style of every element (and every custom property on <html>)
                                                # identical to REF_BASE: 17 screens x light/dark/Arabic/high contrast x 390/1280
Needs: (cd web && npm ci) for axe-core, Playwright with Chromium.
"""
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = os.environ.get('BASE', 'http://localhost:8765/')
SCREENS = ['welcome', 'home', 'explore', ['place', {'id': 'pyramids'}], 'guides', ['guide', {'id': 'mona'}], 'move', 'trip',
           'bookings', 'help', 'settings', 'search', 'eat', 'stay', 'care']
MODES = [('light', 'en', 'light'), ('dark', 'en', 'dark'), ('arabic', 'ar', 'light')]
REAL_GUIDE = """YallaApp.setGuides([{id:'t_real',name:'Test',ar:'تست',f:false,langs:['EN'],rating:0,n:0,price:1200,
    svc:{en:'Test tour',ar:'جولة'},bio:{en:'',ar:''}}])"""

from smoke import FREE_NONE, FREE_SOME  # noqa: E402  (stand-in database answers for the checkout)
# Phase 6 step 3: stand-in accounts for the journal backup card (no network)
JB_GUEST = "Object.assign(window.YC,{enabled:true,user:{id:'g',is_anonymous:true},journalPush:async()=>({ok:false})})"
JB_SIGNED = """Object.assign(window.YC,{enabled:true,user:{id:'u1',is_anonymous:false,email_confirmed_at:'2026-12-01T10:00:00Z'},
  journalPush:async e=>({ok:true,n:e.length}),journalPull:async()=>({ok:true,rows:[]}),journalDelete:async()=>({ok:true})});
  (()=>{const S=YallaApp.state();S.journal={0:'Pyramids at sunrise'};YallaApp.save()})()"""
# Phase 6 step 5a: stand-in tips service (approved tips for the place, own tips with every status)
TP_ROWS = """[{id:1,place_id:'pyramids',lang:'en',body:'Go at 8:00: the south side is quieter and the light is soft.',created_at:'2026-12-10T09:00:00Z'},
  {id:2,place_id:'pyramids',lang:'ar',body:'خد مية كتير وطاقية، مفيش ضل جنب الهرم.',created_at:'2026-12-11T09:00:00Z'}]"""
TP_MINE = """[{id:5,place_id:'pyramids',lang:'en',body:'Buy the ticket online the day before.',status:'pending',review_note:null,created_at:'2026-12-12T09:00:00Z'},
  {id:6,place_id:'karnak',lang:'en',body:'The sound and light show is worth it.',status:'rejected',review_note:'Please add when and how much',created_at:'2026-12-12T08:00:00Z'},
  {id:7,place_id:null,lang:'en',body:'Carry small notes for tips.',status:'approved',review_note:null,created_at:'2026-12-11T08:00:00Z'},
  {id:8,place_id:'pyramids',lang:'en',body:'Camel rides start at the panorama.',status:'hidden',review_note:'Prices changed',created_at:'2026-12-09T08:00:00Z'}]"""
def tp_fake(user):
    return f"""Object.assign(window.YC,{{enabled:true,user:{user},tipsFor:async()=>({{ok:true,rows:{TP_ROWS}}}),
  tipSubmit:async()=>({{ok:false,code:'rate_limited'}}),myTips:async()=>({{ok:true,rows:{TP_MINE}}}),tipDelete:async()=>({{ok:true}})}})"""
TP_GUEST = tp_fake("{id:'g',is_anonymous:true}")
TP_SIGNED = tp_fake("{id:'u1',is_anonymous:false,email_confirmed_at:'2026-12-01T10:00:00Z'}")
# Phase 6 step 6a: stand-in points service (balance + ledger rows of both kinds)
PT_ROWS = """[{id:3,points:-10,reason:'team_adjust',note:'Booking was reported as not done',booking_id:null,created_at:'2026-12-13T09:00:00Z'},
  {id:2,points:30,reason:'booking_completed',note:null,booking_id:'b1',created_at:'2026-12-12T09:00:00Z'},
  {id:1,points:15,reason:'booking_completed',note:null,booking_id:'b2',created_at:'2026-12-11T09:00:00Z'}]"""
def pt_fake(user):
    return f"Object.assign(window.YC,{{enabled:true,user:{user},myPoints:async()=>({{ok:true,sum:{{balance:35,earned:45}},rows:{PT_ROWS}}})}})"
PT_GUEST = pt_fake("{id:'g',is_anonymous:true}")
PT_SIGNED = pt_fake("{id:'u1',is_anonymous:false,email_confirmed_at:'2026-12-01T10:00:00Z'}")
# Phase 7 step 2b: stand-in for my_data_summary() / delete_my_data() (the real rules: supabase/tests/phase7_delete_test.sql)
def dd_fake(blockers):
    return ("Object.assign(window.YC,{enabled:true,user:{id:'u1',is_anonymous:false,email_confirmed_at:'2026-12-01T10:00:00Z'},"
            "myDataSummary:async()=>({ok:true,sum:{result:'ok',profile:1,journal:3,tips:1,reviews:1,care_requests:0,sos:0,points_rows:2,bookings:2,reports:1,blockers:" + blockers + "}}),"
            "deleteMyData:async()=>({ok:true,done:{profile:1,journal:3,tips:1,reviews:1,points_rows:2,bookings_anonymised:2,reports_anonymised:1}})})")
DD_OK = dd_fake('[]')
DD_BLOCKED = dd_fake("['open_booking','open_report']")

async def open_app(b, base, lang, theme, width):
    ctx = await b.new_context(viewport={'width': width, 'height': 844}, timezone_id='Africa/Cairo', service_workers='block',
                              reduced_motion='reduce')
    pg = await ctx.new_page()
    await pg.clock.set_fixed_time('2026-12-14T10:00:00+02:00')
    host = base.rstrip('/')
    async def route(r):
        u = r.request.url
        if u.endswith('/config.js'):
            return await r.fulfill(body='window.YALLA_CONFIG={}', content_type='application/javascript')
        if u.startswith(host) or 'fonts.g' in u:
            return await r.continue_()
        return await r.abort()
    await pg.route('**/*', route)
    await pg.goto(base, wait_until='load'); await pg.wait_for_timeout(600)
    await pg.evaluate(f"(()=>{{const S=YallaApp.state();S.lang={json.dumps(lang)};S.theme={json.dumps(theme)};S.onboarded=true;YallaApp.save();}})()")
    await pg.reload(wait_until='load'); await pg.wait_for_timeout(700)
    return ctx, pg

def screens():
    for v in SCREENS:
        yield (v if isinstance(v, list) else [v, {}])
    yield ['checkout-off', None]
    yield ['checkout-none', None]
    yield ['checkout', None]
    yield ['confirmed', None]
    yield ['journal-off', None]
    yield ['journal-guest', None]
    yield ['journal-signed', None]
    yield ['tips-guest', None]
    yield ['tips-form', None]
    yield ['mytips-signed', None]
    yield ['points-signed', None]
    yield ['mydata-form', None]
    yield ['mydata-blocked', None]
    yield ['mydata-done', None]
    yield ['points-guest', None]
    yield ['privacy', {}]
    yield ['terms', {}]

async def show(pg, name, arg):
    if name in ('checkout-off', 'checkout-none'):
        # Phase 4: no cloud → "free times need a connection"; provider without free times → "no free times yet"
        await pg.evaluate(REAL_GUIDE)
        if name == 'checkout-none': await pg.evaluate(FREE_NONE)
        await pg.evaluate("YallaApp.go('guide',{id:'t_real'})"); await pg.wait_for_timeout(150)
        await pg.click('[data-act="bookGuide"]')
    elif name == 'checkout':
        await pg.evaluate(REAL_GUIDE); await pg.evaluate("YallaApp.go('guide',{id:'t_real'})"); await pg.wait_for_timeout(150)
        await pg.evaluate(FREE_SOME); await pg.click('[data-act="bookGuide"]'); await pg.wait_for_timeout(300)
        await pg.check('input[name="c-sl"][value="s2"]')
    elif name == 'confirmed':
        await pg.click('[data-act="pay"]')
    elif name.startswith('journal-'):
        if name == 'journal-guest': await pg.evaluate(JB_GUEST)
        if name == 'journal-signed': await pg.evaluate(JB_SIGNED)
        await pg.evaluate("YallaApp.go('journal')"); await pg.wait_for_timeout(300)
        if name == 'journal-signed':
            await pg.click('[data-act="jbUp"]'); await pg.wait_for_timeout(200)
    elif name in ('tips-guest', 'tips-form'):
        await pg.evaluate(TP_GUEST if name == 'tips-guest' else TP_SIGNED)
        await pg.evaluate("YallaApp.go('place',{id:'pyramids'})"); await pg.wait_for_timeout(300)
        if name == 'tips-form':
            await pg.click('[data-act="tipOpen"]'); await pg.fill('#tip-body', 'Bring water: there is no shade near the pyramid.')
            await pg.click('[data-act="tipSend"]'); await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-tp]').scrollIntoView()")
    elif name == 'mytips-signed':
        await pg.evaluate(TP_SIGNED); await pg.evaluate("YallaApp.go('mytips')"); await pg.wait_for_timeout(300)
    elif name.startswith('mydata-'):
        await pg.evaluate(DD_BLOCKED if name == 'mydata-blocked' else DD_OK); await pg.evaluate("YallaApp.go('mydata')"); await pg.wait_for_timeout(300)
        if name in ('mydata-form', 'mydata-done'):
            await pg.fill('#dd-word', 'DELETE')
        if name == 'mydata-done':
            await pg.click('.dd-btn'); await pg.wait_for_timeout(200)
    elif name in ('points-signed', 'points-guest'):
        await pg.evaluate(PT_SIGNED if name == 'points-signed' else PT_GUEST); await pg.evaluate("YallaApp.go('points')"); await pg.wait_for_timeout(300)
    else:
        await pg.evaluate(f'YallaApp.go({json.dumps(name)},{json.dumps(arg)})')
    await pg.wait_for_timeout(400)
    await pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))"); await pg.wait_for_timeout(100)

async def run_axe(b):
    axe = (ROOT / 'web' / 'node_modules' / 'axe-core' / 'axe.min.js').read_text()
    bad, info = [], []
    for mode, lang, theme in MODES:
        ctx, pg = await open_app(b, BASE, lang, theme, 390)
        for name, arg in screens():
            await show(pg, name, arg)
            await pg.evaluate(axe)
            # Default axe rule set (WCAG 2.0/2.1 A + AA, best practices off); experimental rules reported separately.
            res = await pg.evaluate("axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>r.violations.map(v=>[v.tags.includes('experimental'),v.id+' x'+v.nodes.length+' '+(v.nodes[0]||{}).target]))")
            for exp, v in res: (info if exp else bad).append(f'{mode} {name}: {v}')
        await ctx.close()
    n = len(MODES) * len(list(screens()))
    if info: print(f'experimental rules (not counted): {len(info)} findings, e.g. {sorted(set(i.split(": ",1)[1].split(" x")[0] for i in info))}')
    print('\n'.join(bad) or f'axe-core: 0 violations on {n} screen checks ({len(SCREENS)} standard + checkout (offline, no free times, free times) + confirmation + journal backup (no cloud, guest, signed in) + visitor tips (place as guest, share form, my tips) + points (signed in, guest) + delete my data (form, blocked, done) + privacy + terms; light, dark, Arabic).')
    return 1 if bad else 0

async def shots(b, base, out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    for mode, lang, theme in MODES:
        for w in (390, 1280):
            ctx, pg = await open_app(b, base, lang, theme, w)
            for name, arg in screens():
                await show(pg, name, arg)
                await pg.screenshot(path=str(out / f'{mode}-{w}-{name}.png'))
            await ctx.close()

STYLE_JS = r"""(()=>{const out=[];const props=(cs)=>{const o=[];for(let i=0;i<cs.length;i++){const k=cs[i];o.push(k+':'+cs.getPropertyValue(k))}return o.sort().join(';')};
const h=document.documentElement;const hcs=getComputedStyle(h);const vars=[];for(const sh of document.styleSheets){let rules;try{rules=sh.cssRules}catch(e){continue}
for(const r of rules){if(r.style)for(let i=0;i<r.style.length;i++){const k=r.style[i];if(k.startsWith('--'))vars.push(k)}}}
out.push('html-vars '+[...new Set(vars)].sort().map(k=>k+'='+hcs.getPropertyValue(k)).join(';'));
document.querySelectorAll('#app *, body > *').forEach((e,i)=>{for(const pe of ['', '::before','::after']){const cs=getComputedStyle(e,pe||null);
out.push(i+pe+' '+e.tagName+' '+props(cs).replace(/url\("?[^)"]*\/([^/)"]+)"?\)/g,'url($1)'))}});return out})()"""

async def styles(b, ref):
    modes = MODES + [('hc', 'en', 'light')]
    diffs, n = [], 0
    for mode, lang, theme in modes:
        for w in (390, 1280):
            got = {}
            for base in (BASE, ref):
                ctx, pg = await open_app(b, base, lang, theme, w)
                if mode == 'hc':
                    await pg.evaluate("(()=>{const S=YallaApp.state();S.hc=true;YallaApp.save();})()"); await pg.reload(wait_until='load'); await pg.wait_for_timeout(700)
                await pg.add_style_tag(content='*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}')
                res = []
                for name, arg in screens():
                    await show(pg, name, arg)
                    res.append((name, await pg.evaluate(STYLE_JS)))
                got[base] = res; await ctx.close()
            for (name, a), (_, c) in zip(got[BASE], got[ref]):
                n += 1
                if a != c:
                    d = []
                    for x, y in zip(a, c):
                        if x != y:
                            px, py = x.split(';'), y.split(';')
                            d.append(x.split(' ', 2)[0] + ' ' + ', '.join(f'{u} <> {v}' for u, v in zip(px, py) if u != v)[:300])
                    d = d[:3] or [f'{len(a)} vs {len(c)} elements']
                    diffs.append(f'{mode}-{w}-{name}: ' + ' | '.join(d))
    print('\n'.join(diffs) or f'Computed styles identical: {n} screen checks (17 screens x light/dark/Arabic/high contrast x 390/1280).')
    return 1 if diffs else 0

async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        kw = {"executable_path": "/usr/bin/google-chrome", "args": ["--no-sandbox"]} if os.path.exists('/usr/bin/google-chrome') and not os.environ.get('CI') else {}
        b = await p.chromium.launch(**kw)
        try:
            if mode == 'axe':
                return await run_axe(b)
            if mode == 'shots':
                await shots(b, BASE, sys.argv[2]); print('screenshots in', sys.argv[2]); return 0
            if mode == 'styles':
                return await styles(b, sys.argv[2])
            if mode == 'compare':
                from PIL import Image, ImageChops
                out = pathlib.Path(sys.argv[2]); await shots(b, BASE, out / 'new'); await shots(b, sys.argv[3], out / 'ref')
                diffs = []
                for f in sorted((out / 'ref').glob('*.png')):
                    a, c = Image.open(f).convert('RGB'), Image.open(out / 'new' / f.name).convert('RGB')
                    if a.size != c.size: diffs.append(f'{f.name}: size {a.size} vs {c.size}'); continue
                    bbox = ImageChops.difference(a, c).getbbox()
                    if bbox: diffs.append(f'{f.name}: differs in {bbox}')
                print('\n'.join(diffs) or f'Pixel-identical: {len(list((out / "ref").glob("*.png")))} screenshots.')
                return 1 if diffs else 0
        finally:
            await b.close()

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
