# Phase 2 log — premium design

| Date | Area | What changed | Tests run (results) | Merged |
|---|---|---|---|---|
| 14 Dec 2026 | Tokens & components | Colour, type (display/h1/h2/body/small/caption), spacing (4-pt), radius (10/16/22/full), 3 elevations as CSS variables; one button, card, chip, input style; flat brand surfaces | smoke 6 languages OK; axe 0 on 15 screens light/dark/Arabic | yes |
| 14 Dec 2026 | Home | Purple sky gradient + stars + dust removed; photo with one readability shade; quick-action icons one calm style | as above + screenshots 390/1280 looked at | yes |
| 14 Dec 2026 | Destination (place, city) | Flat surfaces, gradient page washes removed, gold action button readable (white on dark gold 5.4:1) | as above | yes |
| 14 Dec 2026 | Search / Explore | Card and chip styles unified; no looping animations | as above | yes |
| 14 Dec 2026 | Booking journey | 3-step indicator (Details → Confirm → Start code) on checkout and confirmation, RTL-correct; guide hero flat; checkout fields given accessible names (fixed 2 axe errors) | axe 0 on guide/checkout/confirmed in light, dark, Arabic; smoke booking flow OK | yes |
| 14 Dec 2026 | Full visual sweep (102 screens × light/dark) after owner found white welcome cards | Fixed regressions from the calm layer: welcome cards, welcome logo (real colours on white card), photo banners on setup/tool screens, Help SOS card, bookings ticket, tools search header, before-you-go card; older dark-mode bugs: Flashing light button, emergency card SOS text. Honest text: terms (6-digit code, cancel before start, no refund promise), FAQ (removed 'we refund you' and 'refund plus 10% credit'), 'How booking works' | smoke 6 languages OK; axe 0 on 15 standard + 7 touched screens in light/dark/Arabic; every screen screenshot looked at | yes |
