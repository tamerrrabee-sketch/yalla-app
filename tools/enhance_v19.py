# Iteration 27 (performance): French/German/Russian/Chinese texts move out of the page into lang/<code>-x.json,
# loaded only when that language is chosen. English and Arabic stay built in.
import json as _json19, re as _re19
_EXTRA = {l: {} for l in ('fr', 'de', 'ru', 'zh')}
def _strip(m):
    name, body = m.group(1), m.group(2)
    d = _json19.loads(body)
    for l in list(d.keys()):
        if l in _EXTRA:
            _EXTRA[l].update(d.pop(l))
    return 'const ' + name + '=' + _json19.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';'
_n0 = len(s)
s, _cnt = _re19.subn(r'const (T\d+)=(\{"en":.*?\}\});(?=\n|Object\.keys)', _strip, s)
assert _cnt >= 10, _cnt
# T3 holds every language; give the moved-out languages an empty table to merge into
s = s.replace("Object.keys(T5).forEach(l=>Object.assign(T3[l],T5[l]));", "Object.keys(T5).forEach(l=>Object.assign(T3[l],T5[l]));", 1)
for _l, _d in _EXTRA.items():
    (ROOT / 'lang' / (_l + '-x.json')).write_text(_json19.dumps(_d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
_old = "function loadLang(l){if(l==='en'||l==='ar'||T[l])return Promise.resolve();return fetch('lang/'+l+'.json').then(r=>r.json()).then(j=>{T[l]=j.t;DICT[l]=j.d;PHR[l]=j.p})}"
assert s.count(_old) == 1
s = s.replace(_old, "function loadLang(l){if(l==='en'||l==='ar'||(T[l]&&T3[l]))return Promise.resolve();return Promise.all([fetch('lang/'+l+'.json').then(r=>r.json()),fetch('lang/'+l+'-x.json').then(r=>r.json())]).then(([j,x])=>{T[l]=j.t;DICT[l]=j.d;PHR[l]=j.p;T3[l]=Object.assign(T3[l]||{},x)})}")
print('moved', sum(len(_json19.dumps(v, ensure_ascii=False).encode()) for v in _EXTRA.values()), 'bytes of texts;', _n0 - len(s), 'chars smaller')
# visual part: language sheet with flags in a 2-column grid
assert s.count("""<button class="opt ${S.lang===k?'on':''}" data-act="pickLang" data-l="${k}" lang="${k}"><b>${LANGS[k]}</b></button>""") == 1
s = s.replace("""<button class="opt ${S.lang===k?'on':''}" data-act="pickLang" data-l="${k}" lang="${k}"><b>${LANGS[k]}</b></button>""",
 """<button class="opt lgo ${S.lang===k?'on':''}" data-act="pickLang" data-l="${k}" lang="${k}"><span class="lgf" aria-hidden="true">${{en:'🇬🇧',ar:'🇪🇬',fr:'🇫🇷',de:'🇩🇪',ru:'🇷🇺',zh:'🇨🇳'}[k]||'🌐'}</span><b>${LANGS[k]}</b></button>""")
_si = s.rindex('</style>')
s = s[:_si] + """
/* ---------- iteration 27: language sheet ---------- */
.sheet:has(.lgo){display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.sheet:has(.lgo)>.b{grid-column:1/-1}
.lgo{display:flex!important;align-items:center;gap:10px;padding:14px!important}.lgf{font-size:26px;line-height:1}
""" + s[_si:]
