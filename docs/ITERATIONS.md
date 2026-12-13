# Yalla improvement log

Every iteration follows the same loop: inspect the rendered screens (Playwright screenshots on a 390 px phone and a 1366 px desktop), criticise, implement, look again, run the full smoke test (every screen and flow in 6 languages), score, publish.

Measurement tools: Playwright + axe-core (WCAG 2 A/AA rules, 15 main screens), Lighthouse 12 (mobile, against the live site), `tests/smoke.py`.

Baseline before iteration 5 (live site, Lighthouse mobile): Performance 72 · Accessibility 100 · Best practices 100 · SEO 100. LCP 5.8 s, FCP 2.6 s, TBT 110 ms, CLS 0. axe-core: 14 violations on 3 screens (12 low-contrast labels on Plans, 1 nested-interactive on the Home map, 1 unlabelled select in Settings).

| # | Focus | What changed | Evidence |
|---|---|---|---|
| 1 | Visual system | Photo hero with search, destinations, photo cards, golden hour, plan covers, city pages (`enhance_v9.py`) | Screens checked phone + desktop, EN + AR; smoke test passed |
| 2 | Visual + features | Photo welcome, city stories, 7-day weather, exchange rates, trip summary ring, bold Help, colour tools (`enhance_v10.py`) | Story flow and weather card tested with simulated data; smoke passed |
| 3 | Features | Smart trip planner, illuminated Egypt map, voice search, time-of-day sky, 3D tilt, stamp book (`enhance_v11.py`) | Planner built a 6-day, 18-stop plan in travel order; map → city page; smoke passed |
| 4 | Visual + content | 3D pyramid splash, floating bar, place chips, postcard maker, live ticker, profile card, ticket bookings, custom checkboxes, onboarding banners, sourced prices for Pyramids/Citadel/GEM (`enhance_v12.py`) | Postcard rendered; smoke passed |
| 5 | Performance + accessibility | Fonts and map CSS no longer block first paint; hero photo preloaded; logo 57 KB PNG → 19 KB WebP; photos and icons served cache-first, all thumbnails + hero photos precached for offline; map marked as a group; blood-type select labelled; plan day labels darker for contrast (`enhance_v13.py`, `sw.js`) | axe-core: 14 → 0 violations on 15 screens; smoke passed |
| 6 | Dark theme + backgrounds | Long pages no longer show a lighter band below the first screen (page and body backgrounds unified in both themes); dark-mode search box, tiles, chips, stamps; readable teal/red/green/gold text on dark surfaces (`enhance_v14.py`) | axe-core in dark mode: 56 contrast failures on 10 screens → 0; light and Arabic runs also 0; smoke passed |
| 7 | Desktop layout | Home on wide screens: the Egypt map now sits beside golden hour, weather and exchange rates instead of stretching full width (map height capped), larger story bubbles (`enhance_v14.py`) | Desktop 1366 px screenshot: home page 3,464 → 3,070 px tall, no empty side space; phone layout unchanged |
| 8 | Intelligence | "Right now" card on Home: up to three live suggestions worked out on the phone from Cairo time, each place's opening hours, today's sunset, the heat forecast and the trip plan (beat the crowds at opening, a sight closing within 90 minutes, golden hour, an evening spot open late, build a plan if today is empty); each one opens the place or tool (`enhance_v15.py`) | Tested at 07:30, 15:30 and 20:30 Cairo time with a frozen clock: correct suggestions each time; axe 0 in light and dark; smoke passed |
| 9 | Explore | Map mode now follows every filter (city, search, open now, free, step-free) and shows photo pins with name tooltips, softer warm map colours, dark-mode map; result count with one-tap "Clear filters"; designed empty state instead of a dash (`enhance_v15.py`) | Luxor filter → 4 photo pins framed automatically; "zzzz" search → empty state → Clear → 26 places; tried CARTO tiles (now need an API key) and reverted to OpenStreetMap; axe 0; smoke passed |
