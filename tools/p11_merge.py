import json, sys
sys.path.insert(0, 'tools')
from p11_strings import S
L = ['en', 'ar', 'fr', 'de', 'ru', 'zh']
for k, v in S.items(): assert len(v) == 6 and all(v), k
t3 = json.load(open('web/src/data/T3.json'))
for i, l in enumerate(['en', 'ar']):
    for k, v in S.items(): t3[l][k] = v[i]
json.dump(t3, open('web/src/data/T3.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for i, l in enumerate(L[2:], 2):
    p = f'lang/{l}-x.json'; d = json.load(open(p))
    for k, v in S.items(): d[k] = v[i]
    json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
print('merged', len(S), 'keys')
