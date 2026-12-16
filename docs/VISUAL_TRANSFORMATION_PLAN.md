# Visual transformation plan (Phase 8B–8D)

**Implemented in `web/src/styles/brand8.css`** (loaded last, so earlier layers are retuned, not rewritten; easy to roll back by removing one import):
- Palette: Deep Nile Green #073F3D (primary), Egyptian Gold #C99A43 (accent fills only), Desert Sand #E8D7B9, Midnight #10242B (text, dark surfaces), Warm White #FAF8F3 (background).
- Gold text uses #8C6620 (4.9:1). Gold fills carry Midnight text (6.3:1), never white (2.4:1 fails).
- Type: Fraunces serif for headlines/section titles/destination names; Inter body; IBM Plex Sans Arabic for Arabic (serif is not applied in RTL).
- Removed: rainbow story rings, multi-colour gradient icon tiles, electric-navy live strip. Replaced by one gold ring, sand+Nile icon tiles, midnight strip.
- Destination cards and photo rails use a Midnight scrim, not black.
- Home: new "More of Egypt" rail (Siwa, White Desert, Hurghada, Red Sea, Aswan felucca, the Nile) — inspiration only, labelled "no guides or bookings yet"; Aswan cards open the Aswan city page. Sinai & Red Sea card now uses the Hurghada aerial photo instead of the coral close-up.
- Motion: subtle image zoom on hover only; off under `prefers-reduced-motion`.

Checks run: vitest 184/184, smoke (all screens × 6 languages, CSP), axe-core 0 violations on 96 screen checks (light, dark, Arabic).
Not yet done: golden screenshots must be re-baselined (expected visual change), Lighthouse run, provider/admin pages.
