# Yalla v8: real content beyond Cairo (Luxor, Aswan, Alexandria, Sinai), real hospitals, city filter, sourced hours/prices.
import json as _json8, importlib.util as _ilu8
_sp8 = _ilu8.spec_from_file_location('v8data', str(ROOT / 'tools' / 'enhance_v8_data.py'))
_d8 = _ilu8.module_from_spec(_sp8); _sp8.loader.exec_module(_d8)

def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:70]
    rep(old, new)

_T8 = {l: {} for l in _LANGS}
for _k, _v in list(_d8.TEXT.items()) + [(k, v[0]) for k, v in _d8.PLANS.items()] + [('city_' + k, v) for k, v in _d8.CITIES.items()]:
    assert not _re7.search(r"[{,]" + _k + r":'", s), 'key used in app: ' + _k
    for _l in _LANGS: _T8[_l][_k] = _v[_l]
rep("\nfunction t(k,v){let s=(T3[",
    ";const T8=" + _json8.dumps(_T8, ensure_ascii=False, separators=(',', ':')) + ";Object.keys(T8).forEach(l=>Object.assign(T3[l],T8[l]));\nfunction t(k,v){let s=(T3[")

# place names/areas/descriptions can carry their own translations
rep1("const L=o=>o?(S.lang==='ar'&&o.ar?o.ar:", "const L=o=>o?(S.lang!=='en'&&S.lang!=='ar'&&o[S.lang]?o[S.lang]:S.lang==='ar'&&o.ar?o.ar:")

_places = {}
_coords = {}
for k, (city, nm, area, c, hours, entry, src, step, col, desc) in _d8.PLACES.items():
    _places[k] = dict(nm, cat='sight', city=city, area=area, color=col, entry=entry, hours=hours, cam=0, access=step, desc=desc, src=src)
    _coords[k] = c
_hosp = [dict(nm, area=area, acc=acc, src=src, q='') for nm, area, acc, src in _d8.HOSP]
_plans = {k: v[1] for k, v in _d8.PLANS.items()}

MOD8 = ("\n// ---------------- v8: real content beyond Cairo ----------------\n"
  "Object.assign(PLACES," + _json8.dumps(_places, ensure_ascii=False, separators=(',', ':')) + ");\n"
  "Object.assign(COORDS," + _json8.dumps(_coords, separators=(',', ':')) + ");\n"
  "HOSP.splice(0,HOSP.length,..." + _json8.dumps(_hosp, ensure_ascii=False, separators=(',', ':')) + ");\n"
  "Object.assign(PLANS," + _json8.dumps(_plans, separators=(',', ':')) + ");\n"
  "const CITY_KEYS=" + _json8.dumps(list(_d8.CITIES.keys())) + ";\n")
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();",
    MOD8 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")

# Explore: filter by city
rep1("(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&", "(cat==='all'||PLACES[k].cat===cat)&&(!acc||PLACES[k].access)&&(!view.p.city||(PLACES[k].city||'cairo')===view.p.city)&&")
rep1("""<input id="xq" type="search\"""",
     """<div class="scroll-x" style="margin-top:12px"><button class="pill ${!view.p.city?'on':''}" data-act="exp" data-k="city" data-v="">${t('allCities')}</button>${CITY_KEYS.map(c=>`<button class="pill ${view.p.city===c?'on':''}" data-act="exp" data-k="city" data-v="${c}">${t('city_'+c)}</button>`).join('')}</div><input id="xq" type="search\"""")
# fallback map only draws Cairo pins
rep1("""${keys.map(k=>`<button class="pin" style="left:${PLACES[k].x}%""", """${keys.filter(k=>PLACES[k].x!=null).map(k=>`<button class="pin" style="left:${PLACES[k].x}%""")
# place page: official price / source, hours fallback, checked date
rep1("""<b>${p.entry?egp(p.entry):'—'} ${demoTag()}</b>""", """<b>${p.entry?egp(p.entry):'—'} ${p.src?`<a class="xs" href="${p.src}" target="_blank" rel="noopener">${t(p.entry?'feeChecked':'feeCheck')}</a>`:p.city?'':demoTag()}</b>""")
rep1("""<b><span class="ltr">${p.hours}</span>${openBadge(k)}</b>""", """<b>${p.hours?`<span class="ltr">${p.hours}</span>${openBadge(k)}`:t('hoursCheck')}</b>""")
rep1("""<div class="warn">${t('fakeFees')}</div>""", """<div class="warn">${t('fakeFees')}</div>${p.src?`<div class="xs muted">${t('factsChecked')}</div>`:''}""")
# hospitals: show the real accreditation with its source
assert s.count("${t('hospVet')}") == 2
s = s.replace("${t('hospVet')}", "${h.acc?`${esc(h.acc)} · <a href=\"${h.src}\" target=\"_blank\" rel=\"noopener\">${t('accSrc')}</a>`:t('hospVet')}")
