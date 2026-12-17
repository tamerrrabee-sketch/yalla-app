"""Phase 16 browser check: the personal "fill my passport" link asks first, then fills all city and place stamps."""
import asyncio, sys, os
from playwright.async_api import async_playwright
BASE = os.environ.get('BASE', 'http://localhost:8765/')
FAILS = []
def check(ok, msg):
    if not ok: FAILS.append(msg)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for lang in ['en', 'ar']:
            pg = await b.new_page(viewport={'width': 390, 'height': 844}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script("sessionStorage.setItem('yalla-splash','1');if(!localStorage.getItem('yalla-demo-v1'))localStorage.setItem('yalla-demo-v1', JSON.stringify({lang:'%s',langChosen:true,onboarded:true,currency:'EUR',bookings:[],reports:[],visa:{},depart:{},care:{step:0,hospital:null},itin:[],profile:{name:'',nationality:'EG',purpose:'ancient',who:'solo',budget:'mid',access:false,arrive:'',days:3,interests:['history']}}))" % lang)
            await pg.goto(BASE + '#fill-passport=Elmassrey&nat=EG&pur=ancient&who=family&bud=high&int=history,food,markets,shopping,nile,nature&days=25&arr=2027-01-20&acc=0', wait_until='load'); await pg.wait_for_timeout(2000)
            check(await pg.evaluate("document.body.dataset.view") == 'citypass', f'{lang}: link opens City stamps')
            check(await pg.evaluate("location.hash") == '', f'{lang}: link removed from the address')
            check(await pg.evaluate("Object.keys(YallaApp.state().cityStamps||{}).length") == 0, f'{lang}: nothing changed before confirming')
            await pg.click('[data-act=cpFill]'); await pg.wait_for_timeout(600)
            st = await pg.evaluate("(()=>{const s=YallaApp.state();return [Object.keys(s.cityStamps).length, Object.values(s.cityStamps).every(x=>x.how==='hand'), s.visited.length, s.profile.name, s.profile.who, s.profile.budget, s.profile.days, s.profile.arrive, s.profile.interests.length, s.profile.access]})()")
            check(st[0] == 20 and st[1] and st[2] >= 24 and st[3] == 'Elmassrey' and st[4:] == ['family', 'high', 25, '2027-01-20', 6, False], f'{lang}: filled {st}')
            check(await pg.locator('.cp13st.on').count() == 20, f'{lang}: 20 stamps shown')
            check(not errs, f'{lang}: errors {errs}')
            await pg.close()
        await b.close()
    if FAILS: print('PHASE 16 CHECK FAILED:'); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('Phase 16 checks OK (fill-my-passport link: asks first, 20 city stamps by hand, all sights, holder name)')
asyncio.run(main())
