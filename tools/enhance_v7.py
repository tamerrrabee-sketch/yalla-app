# Yalla v7: real provider bookings (statuses, meeting point, live updates), terms, provider sign-in link, error log.
import json as _json7, re as _re7, importlib.util as _ilu7
_sp7 = _ilu7.spec_from_file_location('v7text', str(ROOT / 'tools' / 'enhance_v7_text.py'))
_m7 = _ilu7.module_from_spec(_sp7); _sp7.loader.exec_module(_m7)
_T7 = {l: {} for l in _LANGS}
def _chk7(d, new):
    for _k, _v in d.items():
        assert len(_v) == 6, _k
        if new:
            assert _k not in _m.X and _k not in _m5.X and _k not in _m6.X, 'key used: ' + _k
            assert not _re7.search(r"[{,]" + _k + r":'", s), 'key used in app: ' + _k
        _ph = sorted(_re7.findall(r'\{\w+\}', _v[0])); _n = _v[0].count('|')
        for _l, _txt in zip(_LANGS, _v):
            assert _txt.strip() and sorted(_re7.findall(r'\{\w+\}', _txt)) == _ph and _txt.count('|') == _n, _k + ' ' + _l
            _T7[_l][_k] = _txt
_chk7(_m7.X, True); _chk7(_m7.OVERRIDE, False)
rep("\nfunction t(k,v){let s=(T3[",
    ";const T7=" + _json7.dumps(_T7, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T7).forEach(l=>Object.assign(T3[l],T7[l]));\nfunction t(k,v){let s=(T3[")

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:70]
    rep(old, new)

# status shown to the visitor
assert s.count("t('status_'+b.status)") == 2
s = s.replace("t('status_'+b.status)", "stLabel(b)")
rep1("const canCancel=b=>b.status==='confirmed'&&", "const canCancel=b=>(b.status==='confirmed'||b.status==='accepted')&&")
rep1("""<span class="tag ${b.status==='reported'?'gold':''}">""", """<span class="tag ${b.status==='reported'||b.status==='declined'?'gold':''}">""")
# meeting point on the booking form
rep1("""<input type="datetime-local" id="c-when" min="${minWhen()}" style="width:auto;height:40px"></div>""",
     """<input type="datetime-local" id="c-when" min="${minWhen()}" style="width:auto;height:40px"></div><div class="row between small" style="gap:10px"><span>${t('meetPt')}</span><input id="c-meet" maxlength="200" placeholder="${t('meetPh')}" style="flex:1;max-width:240px;height:40px" value="${esc(S.profile.hotel||'')}"></div>""")
rep1("people:+((document.getElementById('c-ppl')||{}).value||1)})", "people:+((document.getElementById('c-ppl')||{}).value||1),meet:((document.getElementById('c-meet')||{}).value||'').trim().slice(0,200)})")
# help: provider sign-in + terms
rep1("""<button class="list-item" data-act="go" data-v="join" style="margin-top:8px">""",
     """<a class="list-item" style="margin-top:8px;text-decoration:none;color:inherit" href="provider.html"><div class="thumb" style="background:var(--ink)">${ic('guide','#fff')}</div><div style="flex:1"><div class="b">${t('provT')}</div><div class="xs muted">${t('provD')}</div></div></a><button class="list-item" data-act="go" data-v="terms" style="margin-top:8px"><div class="thumb" style="background:#5A6670">${ic('doc','#fff')}</div><div style="flex:1"><div class="b">${t('termsT')}</div></div></button><button class="list-item" data-act="go" data-v="join" style="margin-top:8px">""")

MOD7 = r"""
// ---------------- v7: real provider bookings ----------------
function stLabel(b){const st=b.status==='confirmed'&&b.pid?'waiting':b.status;return t('status_'+st)+(b.pnote?` · <span class="xs">${esc(b.pnote)}</span>`:'')}
V.terms=()=>topbar(t('termsT'))+`<main class="stack"><div class="card">${bullets(tl('termsL'))}</div><button class="btn sec" data-act="go" data-v="privacy">${t('privT')}</button></main>`;
SEARCH_TOOLS.push(['terms','termsT']);
// status changes from the provider arrive through the cloud layer
window.addEventListener('yalla-booking-status',e=>{const {b,prev}=e.detail||{};if(!b||b.status===prev)return;const m={accepted:'bkAccepted',declined:'bkDeclined',started:'bkStarted',completed:'bkDone'}[b.status];if(m){toast(t(m));try{navigator.vibrate&&navigator.vibrate([120,60,120])}catch(_){}try{if(document.hidden&&window.Notification&&Notification.permission==='granted')new Notification('Yalla',{body:t(m),icon:'icons/icon-192.png'})}catch(_){}}if(['bookings','confirmed','home'].includes(view.name))render()});
// ask once for notification permission after the first booking with a provider
const _addBk7=addBooking;addBooking=function(b){const r=_addBk7(b);try{if(b.pid&&window.Notification&&Notification.permission==='default')Notification.requestPermission().catch(()=>{})}catch(_){}return r};
// app errors are sent to the team log (no personal data, at most 5 per visit)
LIVE.errN=0;window.addEventListener('error',e=>{if(LIVE.errN++>=5||!window.YC||!YC.logError)return;YC.logError(String(e.message||'error').slice(0,500),String((e.filename||'').split('/').pop()+':'+(e.lineno||'')).slice(0,300),view&&view.name)});
window.addEventListener('unhandledrejection',e=>{if(LIVE.errN++>=5||!window.YC||!YC.logError)return;YC.logError(String((e.reason&&e.reason.message)||e.reason||'rejection').slice(0,500),'promise',view&&view.name)});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD7 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
