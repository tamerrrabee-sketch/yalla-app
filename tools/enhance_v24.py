# Phase 2 (iteration 40): calm design layer.
# One set of tokens (colour, type, space, radius, elevation); gradients only as photo scrims;
# no endless decorative animation (SOS pulse, spinners and loading shimmer stay); blur only on the top bar,
# bottom bar and toasts; flat brand surfaces; a 3-step indicator in the booking journey.
import json as _json24
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

_T24 = {
 'en': {'stepDetails': 'Details', 'stepConfirm': 'Confirm', 'stepCode': 'Start code', 'stepsLabel': 'Booking steps'},
 'ar': {'stepDetails': 'التفاصيل', 'stepConfirm': 'التأكيد', 'stepCode': 'كود البدء', 'stepsLabel': 'خطوات الحجز'},
 'fr': {'stepDetails': 'Détails', 'stepConfirm': 'Confirmation', 'stepCode': 'Code de départ', 'stepsLabel': 'Étapes de réservation'},
 'de': {'stepDetails': 'Details', 'stepConfirm': 'Bestätigen', 'stepCode': 'Startcode', 'stepsLabel': 'Buchungsschritte'},
 'ru': {'stepDetails': 'Детали', 'stepConfirm': 'Подтверждение', 'stepCode': 'Стартовый код', 'stepsLabel': 'Шаги бронирования'},
 'zh': {'stepDetails': '详情', 'stepConfirm': '确认', 'stepCode': '开始码', 'stepsLabel': '预订步骤'},
}
rep1("\nfunction t(k,v){let s=(T3[", ";const T24=" + _json24.dumps(_T24, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T24).forEach(l=>Object.assign(T3[l],T24[l]));\nfunction t(k,v){let s=(T3[")

# booking journey: step indicator (1 details, 2 confirm, 3 start code)
rep1("function codeOf(b){", "function steps(n){return `<ol class=\"bsteps\" aria-label=\"${t('stepsLabel')}\">${['stepDetails','stepConfirm','stepCode'].map((k,i)=>`<li class=\"${i<n?'done':''}${i===n?' now':''}\"${i===n?' aria-current=\"step\"':''}><span>${i<n?'✓':i+1}</span>${t(k)}</li>`).join('')}</ol>`}\nfunction codeOf(b){")
rep1("return topbar(t('checkoutT'))+`<main class=\"stack\">", "return topbar(t('checkoutT'))+`<main class=\"stack\">${steps(1)}")
rep1("return topbar(t('confirmed'),{noBack:true})+`<main class=\"stack\" style=\"text-align:center\">", "return topbar(t('confirmed'),{noBack:true})+`<main class=\"stack\" style=\"text-align:center\">${steps(2)}")

CSS40 = r"""
/* ================= Phase 2 · iteration 40 · calm design layer ================= */
:root{
  --teal:#0B4F4A;--teal-d:#073833;--teal-l:#E4EFEC;--ink:#0E1A2B;--muted:#55606B;--sand:#F6F1E8;--line:#E4DCCD;
  --gold:#86660F;--gold-l:#F7EED7;
  --fs-display:clamp(28px,6vw,40px);--fs-h1:clamp(22px,4.6vw,30px);--fs-h2:19px;--fs-body:16px;--fs-small:14px;--fs-cap:12px;
  --sp1:4px;--sp2:8px;--sp3:12px;--sp4:16px;--sp5:24px;--sp6:32px;--sp7:48px;
  --rad-s:10px;--rad-m:16px;--rad-l:22px;--r:16px;
  --sh1:0 1px 2px rgba(14,26,43,.06);--sh2:0 4px 16px rgba(14,26,43,.08);--sh3:0 12px 32px rgba(14,26,43,.14);
  --grad:var(--teal);--gold-g:var(--gold);
  --surf:#0B4F4A;
  --scrim:linear-gradient(180deg,rgba(7,20,28,0) 35%,rgba(7,20,28,.72) 100%);
}
body{font-size:var(--fs-body);line-height:1.5}
.small{font-size:var(--fs-small)!important}.xs{font-size:var(--fs-cap)!important}
.h-display{font-size:var(--fs-h1);letter-spacing:-.01em;line-height:1.2}
.sec-title{font-size:var(--fs-h2)!important;letter-spacing:0}

/* motion: entrance animations play once; nothing loops except SOS, spinners and loading shimmer */
*,*::before,*::after{animation-iteration-count:1!important}
.spinner,.skel,.sosi span,#sos::before,#sos::after,.hxmic.on{animation-iteration-count:infinite!important}
.hx .stars,.hx .dust,.orbit,.spglow,.splash::before{display:none!important}
.confetti,.cfx{display:none!important}

/* blur only on the top bar, bottom bar and toasts */
.hxchip,.glass,.btn.ghost,.wcard,.spi,.pcov{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.hxchip,.glass,.spi,.pcov{background:rgba(7,20,28,.55)!important}
.wcard{background:rgba(7,20,28,.58)!important;border:1px solid rgba(255,255,255,.18)!important}

/* surfaces: flat brand colour instead of gradients; photos keep one readability scrim */
.hxg,.sky-night .hxg,.sky-dusk .hxg,.sky-dawn .hxg,.wel .hxg,.trh .hxg{background:var(--scrim)!important}
.sunc,.wk,.fx,.nowc,.profh,.spcta,.sphero,.sphero.done,.pphero,.ghero,.cvh,.tsearch,.info,.sosc,.emap,.prb,.bgprog,
body[data-view=quiz] main>.card,body[data-view=bookings] main>.card,.bkempty .tkt{background-image:none!important}
.sunc,.wk,.fx,.spcta,.sphero,.pphero,.ghero,.profh,.cvh,body[data-view=quiz] main>.card{background-color:var(--surf)!important}
.nowc,.tsearch,.info,.prb,.bgprog,.emap{background-color:#fff!important}
.sunc::after,.emap::before,.pgrad{background:none!important}
body[data-view] main::before,body[data-view=welcome] #app::before{background-image:none!important}
html.dark .nowc,html.dark .tsearch,html.dark .info,html.dark .prb,html.dark .bgprog,html.dark .emap{background-color:#16242D!important}
/* quick actions: one calm style instead of a different gradient per icon */
body[data-view=home] .grid3 .qa svg,.tgrid .qa svg,body[data-view=guides] .list-item .avatar{background:var(--teal-l)!important;color:var(--teal)!important}
body[data-view=guides] .list-item .avatar{color:var(--teal-d)!important}
html.dark body[data-view=home] .grid3 .qa svg,html.dark .tgrid .qa svg,html.dark body[data-view=guides] .list-item .avatar{background:#1E3A3A!important;color:#CDEBE5!important}

/* components */
.card,.list-item,.pcard,.dcard{border-radius:var(--rad-m)!important;box-shadow:var(--sh1)!important;border:1px solid var(--line)}
.card:hover,.list-item:hover,.pcard:hover,.dcard:hover{box-shadow:var(--sh2)!important}
.btn{border-radius:14px!important;box-shadow:none!important;font-weight:650;letter-spacing:0}
.btn:not(.sec):not(.ghost):not(.bad):not(.gold):not(.dark){background:var(--surf)!important;color:#fff!important}
.btn.gold,.gbook,.pcbtn{color:#fff!important}
html.dark{--surf:#0F5A53}
.btn.gold,.gbook{background:var(--gold)!important;color:#fff!important}
.btn.sec{background:#fff!important;color:var(--teal)!important;border:1.5px solid var(--teal)!important}
html.dark .btn.sec{background:transparent!important;color:#CDEBE5!important;border-color:#5FA79E!important}
.pill{border-radius:999px!important}
input,select,textarea{border-radius:var(--rad-s)!important}
.overlay .sheet{border-radius:var(--rad-l) var(--rad-l) 0 0!important}
.tag{border-radius:999px}

/* booking steps */
.bsteps{list-style:none;margin:0 0 var(--sp1);padding:0;display:flex;gap:var(--sp2);justify-content:space-between;counter-reset:none}
.bsteps li{flex:1;display:flex;align-items:center;gap:var(--sp2);font-size:var(--fs-cap);font-weight:600;color:var(--muted);padding-top:var(--sp2);border-top:3px solid var(--line)}
.bsteps li span{width:22px;height:22px;flex:none;border-radius:50%;display:grid;place-items:center;font-size:12px;background:var(--line);color:var(--ink)}
.bsteps li.done{border-top-color:var(--teal);color:var(--teal)}.bsteps li.done span{background:var(--teal);color:#fff}
.bsteps li.now{border-top-color:var(--gold);color:var(--ink)}.bsteps li.now span{background:var(--gold);color:#fff}
html.dark .bsteps li{color:#AFC0C8;border-top-color:#2A3B45}html.dark .bsteps li span{background:#2A3B45;color:#E6EEF1}
html.dark .bsteps li.done{color:#9FD8CE;border-top-color:#5FA79E}html.dark .bsteps li.now{color:#fff}
body[data-view=confirmed] .bsteps{text-align:start}

/* desktop: wider reading column, calmer spacing */
@media(min-width:1024px){main.stack{gap:var(--sp5)}.h-display{font-size:var(--fs-display)}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS40 + s[_si:]
# checkout fields get accessible names (were unlabelled)
rep1('<input type="datetime-local" id="c-when" min="${minWhen()}"', '<input type="datetime-local" id="c-when" aria-label="${t(\'when\')}" min="${minWhen()}"')
rep1('<select id="c-ppl" style="width:90px;height:40px">', '<select id="c-ppl" aria-label="${t(\'people\')}" style="width:90px;height:40px">')
# welcome logo: the real full-colour logo on a white card (was forced to flat white, which hid the gold wave and pyramids)
_si = s.rindex('</style>')
s = s[:_si] + """
.wlogo,html.dark .wlogo{filter:none!important;width:200px;max-width:62%;background:#fff;padding:14px 20px 12px;border-radius:22px;box-shadow:0 10px 30px rgba(7,20,28,.28);box-sizing:border-box}
.welc .hxk{margin-top:14px}
""" + s[_si:]
# arrow follows reading direction (Arabic: ←)
rep1("""data-v="ob1">${t('getStarted')} →</button>""", """data-v="ob1">${t('getStarted')} ${S.lang==='ar'?'←':'→'}</button>""")
