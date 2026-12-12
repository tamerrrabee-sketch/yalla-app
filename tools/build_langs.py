"""Builds lang/<code>.json from lang/src/<code>.txt and checks every English text is translated.
Format: key=value (lists as JSON) · @@English=>translation (content) · ##phrase1|phrase2|… (phrasebook)."""
import json, re, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
EN = json.loads((ROOT/'lang/src/en_keys.json').read_text(encoding='utf-8'))
DATA = json.loads((ROOT/'lang/src/en_data.json').read_text(encoding='utf-8'))
ok = True
for src in sorted((ROOT/'lang/src').glob('*.txt')):
    code = src.stem; t = {}; d = {}; p = []
    for ln in src.read_text(encoding='utf-8').splitlines():
        if not ln.strip(): continue
        if ln.startswith('@@'): a, b = ln[2:].split('=>', 1); d[a] = b; continue
        if ln.startswith('##'): p = ln[2:].split('|'); continue
        k, v = ln.split('=', 1)
        t[k] = json.loads(v) if v.startswith('[') else v
    miss = [k for k in EN if k not in t]; extra = [k for k in t if k not in EN]
    dmiss = [x for x in DATA if x not in d]
    bad = [k for k in EN if k in t and isinstance(EN[k], str) and sorted(re.findall(r'\{\w+\}', EN[k])) != sorted(re.findall(r'\{\w+\}', t[k]))]
    shape = [k for k in EN if k in t and type(EN[k]) != type(t[k])]
    print(f'{code}: {len(t)} texts, {len(d)} content, {len(p)} phrases | missing {miss} | extra {extra} | content missing {dmiss} | placeholders {bad} | shape {shape}')
    if miss or dmiss or bad or shape or len(p) != 15: ok = False
    (ROOT/'lang'/f'{code}.json').write_text(json.dumps({'t': t, 'd': d, 'p': p}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
sys.exit(0 if ok else 1)
