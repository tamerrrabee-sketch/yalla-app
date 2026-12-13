# Iterations 18-22: tools search header, onboarding tiles, currency converter, toasts + skeletons, Today cards.
import json as _json18, importlib.util as _ilu18
_sp18 = _ilu18.spec_from_file_location('v18text', str(ROOT / 'tools' / 'enhance_v18_text.py'))
_x18 = _ilu18.module_from_spec(_sp18); _sp18.loader.exec_module(_x18)
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)
_T18 = {l: {} for l in _LANGS}
for _k, _v in _x18.X.items():
    assert not _re7.search(r"[{,\"]" + _k + r"\"?:['\"]", s), 'key used in app: ' + _k
    for _l, _txt in zip(_LANGS, _v): _T18[_l][_k] = _txt
rep("\nfunction t(k,v){let s=(T3[", ";const T18=" + _json18.dumps(_T18, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T18).forEach(l=>Object.assign(T3[l],T18[l]));\nfunction t(k,v){let s=(T3[")

# 18 tools: search header
rep1("""<button class="list-item" data-act="go" data-v="search"><div class="thumb" style="background:var(--teal)">${ic('explore','#fff')}</div><div style="flex:1" class="muted">${t('srchPh')}</div></button>""",
     """<button class="tsearch" data-act="go" data-v="search"><span class="spglow"></span><span class="tsk">${t('toolsT')}</span><span class="tsbox">${ic('search','#5A6670',20)}<span>${t('srchPh')}</span></span></button>""")
# 19 onboarding purpose tiles with icons
rep1("""<button class="opt ${P.purpose===k?'on':''}" data-act="setP" data-k="purpose" data-v="${k}" aria-pressed="${P.purpose===k}"><div class="b">${t('purpose_'+k)}</div></button>""",
     """<button class="opt pur ${P.purpose===k?'on':''}" data-act="setP" data-k="purpose" data-v="${k}" aria-pressed="${P.purpose===k}"><span class="pe" aria-hidden="true">${{ancient:'🏛️',sea:'🏖️',medical:'🏥',study:'🎓',business:'💼',family:'👨‍👩‍👧'}[k]}</span><div class="b">${t('purpose_'+k)}</div></button>""")
# 20 rates: converter + flag cards
_rs = s.index("V.rates=()=>{let at=null;")
_re_ = s.index("</main>`};", _rs) + len("</main>`};")
s = s[:_rs] + r"""V.rates=()=>{let at=null;try{at=(JSON.parse(localStorage.getItem('yalla-rates')||'null')||{}).at}catch(_){}const amt=Math.max(0,+(view.p.amt||1000)),FL={USD:'🇺🇸',EUR:'🇪🇺',GBP:'🇬🇧',SAR:'🇸🇦',AED:'🇦🇪',KWD:'🇰🇼',CNY:'🇨🇳',JPY:'🇯🇵',INR:'🇮🇳',RUB:'🇷🇺',TRY:'🇹🇷',CHF:'🇨🇭',CAD:'🇨🇦',AUD:'🇦🇺'};
 return topbar(t('ratesT'))+`<main class="stack"><div class="cvh"><label class="xs up" for="cv-amt">${t('cvAmt')}</label><div class="cvin"><span>EGP</span><input id="cv-amt" type="number" inputmode="decimal" min="0" value="${amt}"></div><div class="xs" style="opacity:.85">${at?t('ratesUpd',{t:new Date(at).toLocaleString(LOCALE[S.lang]||'en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}):''}</div></div>
 <div class="cvgrid">${Object.keys(RATES).filter(k=>k!=='EGP').sort((a,b)=>(b===S.currency)-(a===S.currency)).map(k=>`<div class="cvc${k===S.currency?' on':''}"><span class="cvf">${FL[k]||'💱'}</span><span class="xs b">${k}</span><b class="ltr" data-cv="${k}">${SYM[k]||''}${(amt*RATES[k]).toLocaleString('en-US',{maximumFractionDigits:amt*RATES[k]<100?2:0})}</b></div>`).join('')}</div></main>`};""" + s[_re_:]
# 22 home Today: photo timeline cards
rep1("""${today.length?`<div class="stack">${today.map(a=>{const pl=PLACES[a.id];return `<button class="list-item" data-act="place" data-id="${a.id}"><div class="thumb" style="${thumbBg(a.id,pl.color,1)}">${a.time}</div><div style="flex:1"><div class="b">${L(pl)}</div><div class="small muted">${L(pl.area)}</div></div></button>`}).join('')}</div>`""",
     """${today.length?`<div class="rail todayr">${today.map(a=>{const pl=PLACES[a.id];return `<button class="tdc" data-act="place" data-id="${a.id}"><span class="tdi" style="${thumbBg(a.id,pl.color)}"></span><span class="pgrad"></span><span class="tdt ltr">${a.time}</span><span class="tdn">${esc(L(pl))}</span><span class="tda">${esc(L(pl.area))}</span></button>`}).join('')}</div>`""")
MOD20 = r"""
// ---------------- iterations 20-21: converter input, toasts ----------------
document.addEventListener('input',e=>{if(e.target.id!=='cv-amt')return;const a=Math.max(0,+e.target.value||0);view.p.amt=a;document.querySelectorAll('[data-cv]').forEach(el=>{const k=el.dataset.cv,v=a*RATES[k];el.textContent=(SYM[k]||'')+v.toLocaleString('en-US',{maximumFractionDigits:v<100?2:0})})});
toast=function(msg){document.querySelectorAll('.toast').forEach(x=>x.remove());const d=document.createElement('div');d.className='toast';d.setAttribute('role','status');const ok=/^✓|✓$/.test(msg);d.innerHTML=`<span class="tsi">${ok?'✓':'i'}</span><span></span>`;d.lastChild.textContent=msg;document.body.appendChild(d);setTimeout(()=>d.classList.add('out'),2100);setTimeout(()=>d.remove(),2500)};
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();", MOD20 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
CSS23 = r"""
/* ---------- iterations 18-22 ---------- */
.tsearch{position:relative;overflow:hidden;width:100%;border:none;text-align:start;border-radius:24px;padding:18px;display:flex;flex-direction:column;gap:12px;color:#fff;background:linear-gradient(120deg,#055C66,#0A7F8A 50%,#C98A2E);box-shadow:var(--sh2)}
.tsk{font-size:24px;font-weight:800;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif;position:relative}
.tsbox{position:relative;display:flex;align-items:center;gap:10px;background:#fff;color:var(--muted);border-radius:16px;padding:14px;font-size:15px;box-shadow:0 10px 24px rgba(0,0,0,.18)}
.opt.pur{display:flex;flex-direction:column;align-items:flex-start;gap:8px;padding:16px;min-height:104px}.pe{font-size:30px;line-height:1}
.cvh{border-radius:24px;padding:18px;color:#fff;background:linear-gradient(135deg,#10B981,#047857 60%,#064E3B);display:flex;flex-direction:column;gap:8px;box-shadow:var(--sh2)}
.cvin{display:flex;align-items:center;gap:10px;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.3);border-radius:16px;padding:6px 14px}
.cvin span{font-weight:800;opacity:.9}.cvin input{flex:1;min-width:0;border:none!important;background:transparent!important;color:#fff!important;font-size:34px;font-weight:800;font-family:'Space Grotesk',sans-serif;box-shadow:none!important;padding:4px 0;height:auto}
.cvgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.cvc{display:flex;flex-direction:column;gap:2px;padding:14px;border-radius:18px;background:#fff;border:1px solid rgba(230,223,210,.8);box-shadow:var(--sh1)}
.cvc.on{border:2px solid #10B981}.cvf{font-size:24px}.cvc b{font-size:20px;font-family:'Space Grotesk',sans-serif;margin-top:4px}
.toast{display:flex!important;align-items:center;gap:10px;background:rgba(19,32,43,.92)!important;backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.12);border-radius:16px!important;padding:12px 16px 12px 12px!important;animation:tIn .3s cubic-bezier(.2,1.4,.4,1);transition:opacity .35s,transform .35s;bottom:110px!important}
.toast.out{opacity:0;transform:translateX(-50%) translateY(10px)}
@keyframes tIn{from{opacity:0;transform:translateX(-50%) translateY(16px) scale(.96)}to{opacity:1;transform:translateX(-50%)}}
.tsi{width:26px;height:26px;border-radius:13px;display:grid;place-items:center;background:var(--gold-g);color:#1E1406;font-weight:900;font-size:13px;flex:none}
.skel{height:240px!important;border-radius:22px!important;background:linear-gradient(100deg,#ece5d8 30%,#f8f4ec 50%,#ece5d8 70%)!important;background-size:300% 100%!important;animation:sh 1.3s ease-in-out infinite!important}
.tdc{position:relative;width:200px;height:150px;border-radius:20px;overflow:hidden;border:none;padding:0;color:#fff;text-align:start;box-shadow:var(--sh1);background:#0B3B41}
.tdi{position:absolute;inset:0;background-size:cover!important;background-position:center!important}
.tdt{position:absolute;top:10px;inset-inline-start:10px;background:rgba(255,255,255,.92);color:#13202B;font-weight:800;font-size:13px;padding:4px 10px;border-radius:999px}
.tdn{position:absolute;inset-inline:12px;bottom:28px;font-weight:800;font-size:15px;line-height:1.2;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}.tda{position:absolute;inset-inline:12px;bottom:10px;font-size:11.5px;opacity:.9}
html.dark .cvc{background:#16242D;border-color:var(--line)}html.dark .tsbox{background:#16242D;color:#C9D4DA}html.dark .skel{background:linear-gradient(100deg,#16242D 30%,#1F303A 50%,#16242D 70%)!important;background-size:300% 100%!important}
@media(prefers-reduced-motion:reduce){.toast{animation:none}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS23 + s[_si:]
