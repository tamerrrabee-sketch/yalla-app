"""Phase 11 browser checks (visitor side) with an in-page stand-in for the cloud (no network):
- team alerts on Home and on the named place, with who posted and when; closures first; Arabic text in Arabic.
- inbox: booking update listed; notification setting explains when notifications arrive; axe-core.
- medical visit planner: add appointments, choose rest, plan shows leave-by time and rest days, documents tick,
  Arabic phrases, calendar button; no horizontal scroll at 390 px; RTL; axe-core.
- memories backup on the passport screen: confirmed account saves and restores; guest is asked to sign in.
- no Content Security Policy violations while using these screens (style-src-elem is now strict).
Run with the built app served on :8765 (same as smoke.py)."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from playwright.async_api import async_playwright

import os
BASE = os.environ.get('BASE', 'http://localhost:8765/')
AXE = open('web/node_modules/axe-core/axe.min.js').read()
FAILS = []
def check(ok, what):
    if not ok: FAILS.append(what)

iso = lambda h: (datetime.now(timezone.utc) + timedelta(hours=h)).strftime('%Y-%m-%dT%H:%M:%SZ')
ALERTS = f"""[
 {{ id: 2, level: 'info', title_en: 'Ring road traffic', title_ar: null, body_en: 'Heavy traffic towards Giza this evening.', body_ar: null, place_key: null, city: 'cairo', posted_at: '{iso(-1)}', ends_at: '{iso(5)}' }},
 {{ id: 1, level: 'closure', title_en: 'Karnak closes early today', title_ar: 'الكرنك بيقفل بدري النهارده', body_en: 'Closed from 14:00 for an official visit.', body_ar: 'مقفول من الساعة ٢ لزيارة رسمية.', place_key: 'karnak', city: 'luxor', posted_at: '{iso(-2)}', ends_at: '{iso(6)}' }}]"""
FAKE = r"""
window.__mem = { pushed: [], row: { visited: ['karnak', 'philae', 'nope'], favs: ['qaitbay'], updated_at: '2026-12-10T10:00:00Z' } };
window.YC = { enabled: true, user: %s,
  alerts: async () => ({ ok: true, rows: %s }),
  unreadTeam: async () => ({ ok: true, n: 1, last: '2026-12-17T09:00:00Z' }),
  memPush: async (v, f) => { __mem.pushed.push([v, f]); return { ok: true }; },
  memPull: async () => ({ ok: true, row: __mem.row }),
  chatList: async () => ({ ok: true, rows: [] }), ratingSummary: async () => ({ ok: true, n: 0, avg: null }), myRating: async () => ({ ok: true, stars: 0 }),
  tipsFor: async () => ({ ok: true, rows: [] }), tipSubmit: async () => ({ ok: false }) };
window.dispatchEvent(new Event('yalla-cloud'));
"""
CONFIRMED = "{ id: 'u1', email: 'v@example.com', is_anonymous: false, email_confirmed_at: '2026-12-01T00:00:00Z' }"
GUEST = "{ id: 'g1', is_anonymous: true }"

CSP_SEEN = {}
async def axe(pg, what):
    # axe-core itself adds a <style> element while it runs; violations raised during the axe run are the tool's, not the app's
    seen = CSP_SEEN.get(id(pg)); n = len(seen) if seen is not None else 0
    [await pg.wait_for_timeout(100) for _ in range(30) if await pg.evaluate("!!document.getElementById('app') && document.getElementById('app').classList.contains('enter')")]  # enter-done: let the screen entrance finish
    await pg.evaluate(AXE)
    v = await pg.evaluate("axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>r.violations.map(v=>v.id+' '+v.nodes[0].target))")
    check(not v, f'axe {what}: {v}')
    await pg.wait_for_timeout(100)
    if seen is not None: del seen[n:]

async def page(b, user, lang='en', width=390):
    ctx = await b.new_context(viewport={'width': width, 'height': 844})
    pg = await ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    csp = []; CSP_SEEN[id(pg)] = csp
    pg.on('console', lambda m: csp.append(m.text[5:]) if m.text.startswith('VIOL ') else None)
    # only violations raised by the app's own files count; test tools injected with evaluate() have no source file
    await pg.add_init_script("document.addEventListener('securitypolicyviolation',e=>{if(e.sourceFile)console.log('VIOL '+e.violatedDirective+' '+e.sourceFile+':'+e.lineNumber)})")
    await pg.route('**/config.js', lambda r: r.fulfill(body='window.YALLA_CONFIG={}', content_type='application/javascript'))
    await pg.add_init_script(f"localStorage.setItem('yalla-demo-v1', JSON.stringify({{lang:'{lang}',langChosen:true,onboarded:true,currency:'EUR',bookings:[],reports:[],visa:{{}},depart:{{}},care:{{step:0,hospital:null}},itin:[],visited:['pyramids'],favs:[],profile:{{name:'T',nationality:'DE',purpose:'medical',who:'solo',budget:'mid',access:false,arrive:'',days:3,interests:['history']}}}})); sessionStorage.setItem('yalla-splash','1');")
    await pg.goto(BASE); await pg.wait_for_timeout(900)
    if user: await pg.evaluate(FAKE % (user, ALERTS))
    return pg, errs, csp

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # ---------- alerts ----------
        pg, errs, csp = await page(b, CONFIRMED)
        await pg.evaluate("YallaApp.go('help',{})"); await pg.wait_for_timeout(5000)  # alerts load 4 s after start
        await pg.evaluate("YallaApp.go('home',{})"); await pg.wait_for_timeout(400)
        h = await pg.inner_text('main')
        check('Karnak closes early today' in h and 'Ring road traffic' in h, 'Home shows both alerts')
        check(h.index('Karnak closes early today') < h.index('Ring road traffic'), 'closure shown first')
        check('From the Yalla team' in h, 'alert says who posted')
        await axe(pg, 'home with alerts')
        await pg.evaluate("YallaApp.go('place',{id:'karnak'})"); await pg.wait_for_timeout(400)
        h = await pg.inner_text('main')
        check('Karnak closes early today' in h and 'Ring road traffic' not in h, 'place page shows only its alert')
        # ---------- inbox ----------
        await pg.evaluate("window.dispatchEvent(new CustomEvent('yalla-booking-status',{detail:{b:{id:'b1',cloudId:'c1',status:'accepted',title:'Luxor guide'},prev:'confirmed'}}))")
        await pg.evaluate("YallaApp.go('inbox',{})"); await pg.wait_for_timeout(500)
        h = await pg.inner_text('main')
        check('Luxor guide' in h, 'inbox lists the booking update')
        check('The Yalla team replied to you' in h, 'inbox shows unread team reply')
        check('Not yet when the app is fully closed' in h or 'Notifications are blocked for Yalla' in h, 'notification setting explained')
        await axe(pg, 'inbox')
        check(await pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'inbox 390: no horizontal scroll')
        # ---------- medical visit planner ----------
        await pg.evaluate("YallaApp.go('medplan',{})"); await pg.wait_for_timeout(700)
        check('Yalla does not give medical advice' in await pg.inner_text('main'), 'no-advice note')
        await pg.click('[data-act="mdAdd"]'); await pg.wait_for_timeout(200)
        await pg.fill('[data-md="date"][data-i="0"]', '2027-03-10'); await pg.wait_for_timeout(150)
        await pg.fill('[data-md="time"][data-i="0"]', '09:30'); await pg.wait_for_timeout(150)
        await pg.fill('[data-md="what"][data-i="0"]', 'Knee surgery'); await pg.wait_for_timeout(100)
        await pg.check('input[name="md8m"][value="rest"]'); await pg.wait_for_timeout(250)
        h = await pg.inner_text('main')
        check('Leave by 08:00' in h, f'leave-by time shown')
        check(h.count('Rest day. No sightseeing.') == 2, 'two rest days after surgery')
        check('فين الاستقبال؟' in h, 'Arabic hospital phrase shown')
        await pg.check('[data-k="md8d2"]'); await pg.wait_for_timeout(200)
        check('1 / 8' in await pg.inner_text('main'), 'document tick counted')
        check(await pg.evaluate("YallaApp.state().medplan.appts[0].what") == 'Knee surgery', 'appointment saved on the phone')
        await axe(pg, 'medical planner')
        check(await pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'medplan 390: no horizontal scroll')
        if len(sys.argv) > 1: await pg.screenshot(path=sys.argv[1] + '/medplan-390.png', full_page=True)
        async with pg.expect_download() as dl:
            await pg.click('[data-act="mdIcs"]')
        check((await dl.value).suggested_filename == 'yalla-appointments.ics', 'calendar file downloaded')
        # ---------- memories backup ----------
        await pg.evaluate("YallaApp.go('passport',{})"); await pg.wait_for_timeout(500)
        check('Back up stamps and saved places' in await pg.inner_text('main'), 'backup card on passport')
        await pg.click('[data-act="mbUp"]'); await pg.wait_for_timeout(300)
        check(await pg.evaluate('__mem.pushed') == [[['pyramids'], []]], 'save sends stamps and saved places')
        await pg.click('[data-act="mbDown"]'); await pg.wait_for_timeout(300)
        st = await pg.evaluate("[YallaApp.state().visited, YallaApp.state().favs]")
        check(st == [['pyramids', 'karnak', 'philae'], ['qaitbay']], f'restore adds known places only: {st}')
        check('Added 3 places' in await pg.inner_text('main'), 'restore message')
        await axe(pg, 'passport with backup')
        check(not errs, f'page errors: {errs}')
        check(not csp, f'CSP violations: {csp[:3]}')
        # ---------- guest; Arabic ----------
        pg, errs, csp = await page(b, GUEST, 'ar')
        await pg.evaluate("YallaApp.go('passport',{})"); await pg.wait_for_timeout(500)
        check(await pg.locator('[data-act="mbUp"]').count() == 0 and 'احفظ نسخة' in await pg.inner_text('main'), 'guest asked to sign in, no save button')
        await pg.evaluate("YallaApp.go('help',{})"); await pg.wait_for_timeout(5000)
        await pg.evaluate("YallaApp.go('home',{})"); await pg.wait_for_timeout(400)
        check('الكرنك بيقفل بدري النهارده' in await pg.inner_text('main'), 'Arabic alert title in Arabic')
        await pg.evaluate("YallaApp.go('medplan',{})"); await pg.wait_for_timeout(700)
        check(await pg.evaluate("document.documentElement.dir") == 'rtl', 'Arabic planner is RTL')
        await axe(pg, 'medical planner ar')
        check(not errs, f'page errors ar: {errs}')
        check(not csp, f'CSP violations ar: {csp[:3]}')
        await b.close()
    if FAILS:
        print('PHASE 11 CHECK FAILED:'); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('Phase 11 checks OK (alerts, inbox, medical planner, memories backup, no CSP violations)')

asyncio.run(main())
