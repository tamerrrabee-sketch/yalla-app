"""Team dashboard two-factor sign-in (Jan 2027), in the browser against the in-browser fake Supabase (no network).

Checks: a team account signed in with a password only (aal1) and no authenticator set up sees the set-up screen
(QR code and key), no team data is read, a wrong or short code is refused with a message, the right code opens the
dashboard; an account with a set-up authenticator sees the code screen only; an older database without
is_admin_account still lets the dashboard decide with is_admin; a non-team account is signed out; an unfinished
earlier set-up is removed before a new one; both screens pass axe. Run with the built site served at BASE.
"""
import asyncio, os, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(path):
    src = path.read_text(); ns = {'__file__': str(path), '__name__': 'helper'}
    exec(compile(src[:src.index('async def main')], str(path), 'exec'), ns); return ns
A = load(ROOT / 'tests' / 'admin_check.py')
FAILS = []
def check(cond, msg):
    if not cond: FAILS.append(msg)

TEAM_READS = "__calls.filter(c => c[0]==='from' || (c[0]==='rpc' && !['is_admin','is_admin_account'].includes(c[1]))).length"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        S = A['SEED']
        # 1 password only, nothing set up: set-up screen, no team data read
        ctx, pg = await A['open_page'](b, seed={**S, 'aal': 'aal1', 'factors': [{'id': 'f-old', 'factor_type': 'totp', 'status': 'unverified'}]})
        t = await pg.evaluate("document.body.innerText")
        check('Set up two-factor sign-in' in t and await pg.locator('#mfa-qr').count() == 1 and 'JBSWY3DPEHPK3PXP' in t, f'set-up screen with QR and key ({t[:200]!r})')
        check(await pg.evaluate(TEAM_READS) == 0, 'no team data read before the second factor')
        check(await pg.evaluate("__calls.some(c => c[0]==='mfa' && c[1]==='unenroll' && c[2]==='f-old')"), 'unfinished earlier set-up removed first')
        await A['axe'](pg, 'mfa setup')
        await pg.fill('#mfa-code', '12'); await pg.click('#mfa-go'); await pg.wait_for_timeout(150)
        check('Enter the 6 digits' in await pg.inner_text('#mfa-msg'), 'short code refused with a message')
        check(not await pg.evaluate("__calls.some(c => c[0]==='mfa' && c[1]==='verify')"), 'short code not sent')
        await pg.fill('#mfa-code', '000000'); await pg.click('#mfa-go'); await pg.wait_for_timeout(200)
        check('did not work' in await pg.inner_text('#mfa-msg') and await pg.locator('#mfa-code').count() == 1, 'wrong code refused, still on the set-up screen')
        await pg.fill('#mfa-code', '123456'); await pg.press('#mfa-code', 'Enter'); await pg.wait_for_timeout(700)
        t = await pg.evaluate("document.body.innerText")
        check(await pg.locator('#mfa-code').count() == 0 and 'team@example.com' in await pg.inner_text('#who'), f'right code opens the dashboard ({t[:160]!r})')
        check(await pg.evaluate(TEAM_READS) > 0, 'team data read after the second factor')
        await ctx.close()
        # 2 authenticator already set up: code screen only, no QR
        ctx, pg = await A['open_page'](b, seed={**S, 'aal': 'aal1', 'factors': [{'id': 'f1', 'factor_type': 'totp', 'status': 'verified'}]})
        t = await pg.evaluate("document.body.innerText")
        check('Two-factor sign-in' in t and await pg.locator('#mfa-qr').count() == 0 and not await pg.evaluate("__calls.some(c => c[1]==='enroll')"), f'code screen without a new set-up ({t[:160]!r})')
        await A['axe'](pg, 'mfa code')
        await pg.fill('#mfa-code', '123456'); await pg.click('#mfa-go'); await pg.wait_for_timeout(700)
        check(await pg.evaluate("__calls.some(c => c[0]==='mfa' && c[1]==='verify' && c[2]==='f1')") and await pg.locator('#mfa-code').count() == 0, 'code verified against the set-up factor, dashboard opens')
        await ctx.close()
        # 3 older database without is_admin_account: falls back to is_admin
        ctx, pg = await A['open_page'](b, seed={**S, 'noAccountRpc': True})
        check(await pg.evaluate("__calls.some(c => c[0]==='rpc' && c[1]==='is_admin')") and 'team@example.com' in await pg.inner_text('#who'), 'fallback to is_admin before the database change')
        await ctx.close()
        # 4 not on the team: signed out, no second-factor screen
        ctx, pg = await A['open_page'](b, seed={**S, 'admin': False, 'aal': 'aal1'})
        t = await pg.evaluate("document.body.innerText")
        check('not on the Yalla team list' in t and 'two-factor' not in t.lower() and await pg.evaluate("__fakeDb.signedIn === false"), f'non-team account signed out ({t[:160]!r})')
        await ctx.close()
        await b.close()
    if A['leaks']: FAILS.append(f'network leaks: {A["leaks"][:3]}')
    if A['fails']: FAILS.extend(A['fails'])
    if FAILS:
        print('FAIL:'); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('Team two-factor sign-in OK: set-up (QR + key, old set-up removed), short/wrong codes refused, right code opens the dashboard, code screen for a set-up factor, no team reads before aal2, fallback before the database change, non-team signed out, axe 0')

asyncio.run(main())
