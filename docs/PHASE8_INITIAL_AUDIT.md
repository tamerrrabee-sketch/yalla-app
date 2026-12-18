# Phase 8 (premium design) — Stage 0 audit

Date: 18 Dec 2026. Branch: `phase-8-premium-design` from `main` 3739f9a (live as yalla-v81).
References: the three approved mockups (Homepage, Explore Egypt, Destination Luxor).

## 1. Architecture (verified)
- Vite + TypeScript PWA in `web/`; app shell and router in `web/src/legacy/app.js` (state `S`, views `V`, click actions via `data-act`); 70+ screens in `web/src/views/*.js`, most loaded on first use.
- Styles: `web/src/styles/base.css` … `brand8.css` (last layer, brand tokens Nile #073F3D, gold #C99A43, sand #E8D7B9, midnight #10242B, warm white #FAF8F3; Fraunces for display, Inter body, IBM Plex Sans Arabic).
- Data: `web/src/data/*.json` (28 places: 24 sights, 1 food, 3 useful; 5 regions: Cairo & Giza, Luxor, Aswan, Alexandria, Sinai & Red Sea; 4 guides; 20 passport cities). Texts in 6 languages (en/ar in T3.json, fr/de/ru/zh in `lang/`).
- Backend: Supabase (production `mvpwzobxuijvntcgvdru`, staging `xolejfzrlpvqruxwtojc`); all writes via security-definer functions with RLS and audit. Production migrations verified on 17 Dec: 19 applied, latest `20261217_06`. This redesign changes no database.
- Other surfaces: `admin.html` (team dashboard), `provider.html` (provider portal), Capacitor Android/iOS builds in CI.
- Release: GitHub Pages from `main`; service worker `sw.js` (yalla-v81).

## 2. Baseline (run today, all passing)
Build OK; 324 unit tests; smoke in 6 languages; 73 lazy screens + offline; axe 0 violations on 96 screen checks; admin and provider checks; Phase 10–16 checks; 642 golden screens; 47 database test groups (local); CI tests, Android and iOS builds green. JS shipped: about 968 KB across all chunks (most screens load on demand). 49 full-size photos (+ thumbnails), every one listed in `docs/IMAGE_LICENSE_REGISTER.md`.

## 3. Gap against the three references
| Area | Today | Reference |
|---|---|---|
| Desktop navigation | Light sidebar, small logo, plain list | Dark Nile sidebar, gold active pill, large logo, illustration at the foot (Explore, Luxor); top navigation bar (Homepage) |
| Top bar | Language only | Global search, weather, favourites, notifications, profile |
| Home | Cinematic hero (Phase 14), shortcuts, cards | Headline "Your Egypt. Your way.", search with dates and travellers, 8 category tiles, photo cards, trust band, AI concierge card |
| Explore | List/Map switch, region chips, filter chips, 3-column cards | Photo hero with search, 8 category tiles, filter panel (region, type, duration), large destination cards, map card, trust band |
| Destination (Luxor) | Hero, best-time strip, golden hour, places grid, ready plans | Hero with tagline and actions, section tabs, About + highlight icons, gallery carousel, map card, Plan-your-visit panel, top experiences, reviews |
| Photography | Mixed daylight photos, some dated | Warm golden-hour, consistent grade |
| Missing content | — | Colossi of Memnon, hot-air balloon, Nile cruise and felucca experiences, Hurghada / Sharm / Siwa as destinations |

## 4. Content in the mockups that Yalla cannot show truthfully today
Review counts and star ratings (4.8, 12.5K reviews), named reviews ("Sarah Mitchell"), prices per person ($75), "500K+ happy visitors", "24/7 support", "Free cancellation", notification count, "Watch video", "50+ photos". Yalla has no such data yet; the brief forbids inventing it. Proposed honest replacements: Yalla visitor ratings only where real (else "No ratings yet"), official ticket prices from egymonuments (already in the app), "Prices from providers when available", trust band with real facts (free, works offline, SOS in 3 seconds, verified providers only), notification bell only with real team replies.

## 5. Risks
- Layout rewrite of shared shell touches every screen: guard with golden screens (642), smoke and axe on each step.
- Sidebar redesign must keep SOS reachable (hold-3s) and RTL mirroring.
- New photos: only Unsplash (via connector, download registered), Wikimedia free licences, owner photos; record each in the register.
- Performance: keep hero images ≤ 1440 px WebP, lazy below the fold.

## 6. Proposed sequence
1. Design system pass (tokens already exist; add sidebar, top bar, category tile, destination card, tab bar, filter panel, trust band components + gallery page `design.html`).
2. Desktop shell: dark sidebar + top bar (search, weather, favourites, real inbox bell, profile).
3. Home to the Homepage reference.
4. Explore to the Explore reference (categories mapped to real data, filter panel, map card).
5. Destination page (Luxor first, then every region) to the Luxor reference, with new places (Colossi of Memnon) and experiences (balloon, Nile cruise) as information, not fake bookings.
6. Photo pass: golden-hour photos for the 8 destinations and experiences, one grade.
7. Responsive (360/390/820/1366/1600), RTL, dark mode, accessibility, performance; docs and screenshots; owner approval before release.
