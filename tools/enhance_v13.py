# Iteration 5 (performance + accessibility): non-blocking CSS and fonts, preloaded hero photo, lighter logo, a11y fixes.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)

rep1('<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="">',
     '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preload" as="image" href="photos/pyramids.webp" fetchpriority="high">'
     '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="" media="print" onload="this.media=\'all\'">')
_f = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap">'
rep1(_f, _f.replace('">', '" media="print" onload="this.media=\'all\'"><noscript>' + _f + '</noscript>', 1))
rep1('const LOGO = "icons/logo.png";', 'const LOGO = "icons/logo.webp";')
# accessibility: the map holds buttons, so it is a group, not an image
rep1('<div class="emap"><svg viewBox="-10 -12 395 330" role="img"', '<div class="emap"><svg viewBox="-10 -12 395 330" role="group"')
rep1('<select id="md-blood">', '<select id="md-blood" aria-label="${t(\'medBlood\')}">')
s = s.replace('.pld .up{color:var(--gold);opacity:1}', '.pld .up{color:#8A5A12;opacity:1}html.dark .pld .up{color:#F1C77A}')
