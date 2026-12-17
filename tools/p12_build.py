"""Builds web/src/data/STORIES.json from tools/p12_stories.py and merges the screen texts (6 languages)."""
import json, sys
sys.path.insert(0, 'tools')
from p12_stories import STORIES, DISCOVER, UI, L
json.dump(STORIES, open('web/src/data/STORIES.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# small list for the Home band (the full guides load only when opened)
cards = []
for c in DISCOVER:
    if c[0] == 'story':
        st = STORIES[c[1]]; cards.append({'k': 'story', 'id': c[1], 'photo': st['photo'], 'ill': st['ill'], 'kicker': st['kicker'], 'title': st['title']})
    else: cards.append({'k': 'city', 'id': c[1], 'photo': c[2], 'ill': False})
json.dump(cards, open('web/src/data/DISCOVER.json', 'w'), ensure_ascii=False, separators=(',', ':'))
t3 = json.load(open('web/src/data/T3.json'))
for i, l in enumerate(['en', 'ar']):
    for k, v in UI.items(): t3[l][k] = v[l]
json.dump(t3, open('web/src/data/T3.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for l in L[2:]:
    p = f'lang/{l}-x.json'; d = json.load(open(p))
    for k, v in UI.items(): d[k] = v[l]
    json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
OWN = {'own-reef': 'Red Sea reef', 'own-reef2': 'Coral garden, Red Sea', 'own-siwa': 'Salt lake, Siwa', 'own-desertlake': 'Desert lake at sunset',
       'own-cruise': 'Nile cruise boat (illustration)', 'own-felucca': 'Feluccas, Aswan', 'own-felucca2': 'Felucca, Aswan', 'own-dishes': 'Egyptian dishes (illustration)',
       'own-alex': 'Alexandria corniche', 'own-giza': 'Giza pyramids from above', 'own-luxor': 'Temple columns, Luxor'}
cr = json.load(open('photos/credits.json'))
for k, what in OWN.items():
    cr[k] = {'by': 'Yalla team (owner-provided)', 'lic': 'Owner confirmed the right to use, 17 Dec 2026', 'src': 'owner upload', 'ill': 'illustration' in what}
json.dump(cr, open('photos/credits.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(STORIES), 'stories,', len(UI), 'texts,', len(OWN), 'photos')
