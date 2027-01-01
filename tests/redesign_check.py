"""Offline-safe browser regressions for Yalla's visitor redesign (built app)."""
import json
import os
from urllib.parse import parse_qs, urlsplit
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get('BASE', 'http://localhost:8765/')
ORIGIN = urlsplit(BASE).netloc


def local_only(route):
    u = urlsplit(route.request.url)
    if u.netloc != ORIGIN:
        return route.abort()
    if u.path.endswith('/config.js'):
        return route.fulfill(body='window.YALLA_CONFIG={};', content_type='application/javascript')
    return route.continue_()


def context(browser, width, lang='en', theme='light', fresh=False, big=False):
    c = browser.new_context(viewport={'width': width, 'height': 840}, service_workers='block', reduced_motion='reduce')
    c.route('**/*', local_only)
    c.add_init_script("sessionStorage.setItem('yalla-splash','1');")
    if not fresh:
        state = dict(onboarded=True, lang=lang, langChosen=True, theme=theme, textSize='big' if big else 'normal', pins=['rates'], recentTools=['metro','rates'])
        c.add_init_script(f"localStorage.setItem('yalla-demo-v1', {json.dumps(json.dumps(state))});")
    return c


def view(pg, name, **data):
    pg.evaluate('([name,data])=> YallaApp.go(name,data)', [name,data])
    expect(pg.locator('body')).to_have_attribute('data-view', name)
    expect(pg.locator('main[aria-busy=true]')).to_have_count(0)


def contains_page(pg, w):
    assert pg.evaluate('document.documentElement.scrollWidth') <= w, pg.evaluate('document.documentElement.scrollWidth')


def labels(pg):
    return pg.locator('.cd8hl button').evaluate_all('''buttons => buttons.map(b => {
      const rect = b.getBoundingClientRect(), text = b.lastElementChild.firstChild;
      const r = new Range(); r.selectNodeContents(text);
      const contained = [...r.getClientRects()].every(q=>q.left>=rect.left-1 && q.right<=rect.right+1);
      const split = [...text.textContent.matchAll(/[^\\s-]+/g)].some(m=>{
        r.setStart(text,m.index); r.setEnd(text,m.index+m[0].length);
        return new Set([...r.getClientRects()].map(q=>q.top)).size>1;
      });
      return {text:text.textContent,contained,split};
    })''')


with sync_playwright() as p:
    b = p.chromium.launch()
    c = context(b, 390, fresh=True); pg = c.new_page(); pg.goto(BASE)
    expect(pg.locator('main.yalla-wel h1')).to_be_visible()
    expect(pg.locator('.yalla-wel-photo')).to_be_visible()
    assert pg.locator('.yalla-wel-photo').evaluate('i => i.complete && i.naturalWidth>0')
    pg.locator('[data-act=skipOb]').click(); expect(pg.locator('main.yalla-home')).to_be_visible(); c.close()

    for w, lang, theme in [(320,'de','light'),(320,'ar','dark'),(390,'en','light'),(390,'ar','dark'),(768,'en','light'),(1023,'en','light'),(1024,'en','light'),(1280,'en','light'),(1440,'zh','dark')]:
        c=context(b,w,lang,theme,big=w==320); pg=c.new_page(); errors=[]; pg.on('pageerror',lambda e: errors.append(str(e))); pg.goto(BASE)
        expect(pg.locator('.yalla-home h1')).to_be_visible(); contains_page(pg,w)
        expect(pg.locator('html')).to_have_attribute('dir','rtl' if lang=='ar' else 'ltr')
        assert pg.locator('html').evaluate("e => e.classList.contains('dark')") == (theme=='dark')
        expect(pg.locator('.nav [aria-current=page]')).to_have_count(1)
        expect(pg.locator('#sos')).to_be_visible()
        if w >= 1024:
            assert pg.locator('.dbar').evaluate('b => b.getBoundingClientRect().bottom') <= pg.locator('.h14').evaluate('h => h.getBoundingClientRect().top')
        svc=pg.locator('[data-home-more]'); svc.locator('summary').click()
        for name in ('eat','stay','care','visit','citypass'):
            expect(svc.locator(f'.yalla-services-grid [data-v={name}]')).to_be_visible()
        pg.evaluate('YallaApp.render()'); assert svc.evaluate('e => e.open')
        # Jan 2027: Travel tools moved from the phone bottom bar into More (side menu keeps it on desktop)
        pg.locator('.nav > button[data-v=help]').click(); pg.locator('main .mo9r[data-v=tools]').click(); expect(pg.locator('body')).to_have_attribute('data-view','tools')
        expect(pg.locator('#tl9-q')).to_be_visible(); contains_page(pg,w)
        if w >= 1024: expect(pg.locator('.nav [aria-current=page][data-v=tools]')).to_be_visible()
        assert pg.locator('.tl9bookmarks .tl9c[data-v=rates]').count() == 1
        pg.locator('#tl9-q').fill('airport'); expect(pg.locator('.tl9qb[data-v=arrival]')).to_be_visible()
        pg.locator('.nav > button[data-v=help]').click(); expect(pg.locator('body')).to_have_attribute('data-view','help')
        expect(pg.locator('main [data-v=team]')).to_be_visible(); expect(pg.locator('main [data-v=ask]')).to_be_visible()
        assert not errors, errors
        c.close()

    c=context(b,390,'ar','dark'); pg=c.new_page(); pg.goto(BASE)
    pg.locator('.nav > button[data-v=explore]').click()
    panel=pg.locator('[data-explore-filters]'); assert not panel.evaluate('e => e.open')
    panel.locator('summary').focus(); pg.keyboard.press('Enter'); assert panel.evaluate('e => e.open')
    panel.locator('button[data-k=city][data-v=luxor]').click(); assert panel.evaluate('e => e.open')
    expect(panel.locator('button.on[data-k=city][data-v=luxor]')).to_be_visible()
    pg.locator('#xq').fill('الأقصر'); expect(pg.locator('.pgrid .pcard').first).to_be_visible(); c.close()

    for w,lang,city,big in [(1280,'en','sinai',False),(1280,'en','alex',True),(320,'fr','cairo',False),(320,'de','sinai',True),(320,'ru','luxor',True)]:
        c=context(b,w,lang,big=big); pg=c.new_page(); pg.goto(BASE); view(pg,'city',id=city); pg.evaluate('document.fonts.ready'); contains_page(pg,w)
        stats=labels(pg); assert stats and all(x['contained'] and not x['split'] for x in stats), (lang,city,stats)
        pg.locator('.cd8hl button').first.click(); expect(pg.locator('body')).to_have_attribute('data-view','place'); c.close()

    c=context(b,390); pg=c.new_page(); pg.goto(BASE+'?go=city&id=luxor'); expect(pg.locator('.cd8t')).to_be_visible()
    pg.goto(BASE+'?go=city&id=not-a-city'); expect(pg.locator('.yalla-home')).to_be_visible()
    view(pg,'careReq',i=0); assert pg.locator('[data-act=careSend]').count()==0; expect(pg.locator('main [role=status]')).to_be_visible()
    view(pg,'stay')
    pg.locator('#s9-in').fill('2099-03-12'); pg.locator('#s9-out').fill('2099-03-09')
    for partner in ('google', 'airbnb', 'booking'):
        link = pg.locator('#s9-'+partner)
        expect(link).to_have_attribute('aria-disabled', 'true')
        assert link.get_attribute('href') is None
    pg.locator('#s9-out').fill('2099-03-16')
    pg.locator('#s9-g').fill('17'); expect(pg.locator('#s9-g')).to_have_attribute('aria-invalid','true')
    pg.locator('#s9-g').fill('4')
    for partner in ('google', 'airbnb', 'booking'):
        q = parse_qs(urlsplit(pg.locator('#s9-'+partner).get_attribute('href')).query)
        assert q['checkin']==['2099-03-12'] and q['checkout']==['2099-03-16']
        assert q.get('adults', q.get('group_adults'))==['4']
    view(pg,'move')
    pg.locator('#r-from').select_option('pyramids'); pg.locator('#r-to').select_option('tahrir')
    q = parse_qs(urlsplit(pg.locator('#r9-maps').get_attribute('href')).query)
    assert q['origin']==['29.9792,31.1342'] and q['destination']==['30.0478,31.2336']
    assert 'pickup=my_location' in pg.locator('#r9-uber').get_attribute('href')
    assert pg.locator('#r9-careem').get_attribute('href')=='https://www.careem.com/'
    pg.locator('#r-from').select_option('hotel')
    assert 'origin=' not in pg.locator('#r9-maps').get_attribute('href')
    view(pg,'ask')
    for text in ('Hi', 'Can I book a hotel in Cairo?'):
        pg.locator('#ask8-q').fill(text); pg.locator('#ask8-q').press('Enter')
    reply = pg.locator('.ask8m.bot').last
    expect(reply.locator('[data-v=stay]')).to_be_visible()
    pg.wait_for_function('''() => {
      const reply = document.querySelector('.ask8m.bot:last-child')?.getBoundingClientRect();
      const form = document.querySelector('#ask8-form')?.getBoundingClientRect();
      return reply && form && reply.bottom <= form.top + 1;
    }''')
    expect(pg.locator('#ask8-q')).to_be_focused()
    b.close()

print('Visitor redesign OK: onboarding, tools and support, saved shortcuts, Arabic filters, 5 City Highlights cases, deep links, disconnected care, hotel searches, directions and chat scrolling.')
