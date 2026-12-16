# Asset catalog

- `photos/` — 28 destination photos: 22 from Wikimedia Commons, 6 from Unsplash. Each has `<key>.webp` (900 px), `<key>-t.webp` (160 px square); Unsplash ones also `<key>.avif`. Credits: `photos/credits.json` (= `web/src/data/PHOTOS.json`). Register: `docs/IMAGE_LICENSE_REGISTER.md`.
- `icons/` — app logo (`logo.png/.webp`), mark, app icons (32–512 px), `og.jpg` share image, QR poster.
- Line icons — drawn for Yalla, defined in `web/src/data/ICONS.json` (31) plus 27 in `web/src/legacy/app.js` (`Object.assign(ICONS,…)`): clock, thermo, cash, sunset, check, pin, ticket, temple, wave, cross, cap, case, users, leaf, scale, zap, offline, access, star, cloud, rain, storm, fog, partsun, walk, lock, image. 24 px grid, 2 px stroke, round caps.
- Fonts (Google Fonts): Fraunces 600 (headlines), Inter (text), IBM Plex Sans Arabic (Arabic), Space Grotesk (older display spots).
