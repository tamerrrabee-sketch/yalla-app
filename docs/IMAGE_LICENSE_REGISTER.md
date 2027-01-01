# Image licence & source register

Source of truth: `photos/credits.json` (also bundled as `web/src/data/PHOTOS.json`). Every photo shipped in `photos/` must have an entry.
Rules: official APIs or licensed sources only; no scraping, no watermark removal, no AI images presented as real places.

## Wikimedia Commons (22, added Phases 1–3)
CC BY-SA 4.0 ×10, CC BY-SA 3.0 ×5, CC BY 4.0 ×2, CC BY 3.0 ×1, CC BY-SA 2.0 ×1, CC BY 2.0 ×1, Public domain ×2.
Attribution + licence + link are in `credits.json`. CC BY-SA requires credit and licence notice wherever shown.

## Unsplash (6, added Phase 8, 16 Dec 2026) — Unsplash License (free commercial use, no attribution required; credited anyway)
Fetched through the Unsplash API (MCP connector); each download was registered with `download_asset` as the API rules require.

| Key | Photographer | Source | Shown as |
|---|---|---|---|
| siwa | S L | https://unsplash.com/photos/-jNns1TqMa0 | Siwa Oasis (Mountain of the Dead) |
| whitedesert | Ahmed Azab | https://unsplash.com/photos/otWbS3M7Qpo | White Desert |
| hurghada | Bahaa Mourad | https://unsplash.com/photos/3mraFOnRu3s | Hurghada; also Sinai & Red Sea city card |
| redsea | Kilian Karger | https://unsplash.com/photos/qOM6lWiD7AU | Red Sea sunset |
| aswanfelucca | Eszter Kisgyura | https://unsplash.com/photos/7ObNCbySGGc | Felucca, Aswan |
| nileview | Martijn Vonk | https://unsplash.com/photos/604NDw5t-Xg | The Nile at Aswan |

| own-reef, own-reef2 | Yalla team (owner-provided) | owner upload, rights confirmed by owner 17 Dec 2026 | Red Sea reefs (Discover band, reef guide) |
| own-siwa, own-desertlake | Yalla team (owner-provided) | owner upload, rights confirmed by owner 17 Dec 2026 | Siwa salt lake; desert lake (Siwa guide) |
| own-felucca, own-felucca2 | Yalla team (owner-provided) | owner upload, rights confirmed by owner 17 Dec 2026 | Feluccas, Aswan (cruise guide, Aswan card) |
| own-alex, own-giza, own-luxor | Yalla team (owner-provided) | owner upload, rights confirmed by owner 17 Dec 2026 | Destination cards: Alexandria, Cairo & Giza, Luxor |
| own-cruise, own-dishes | Yalla team (owner-provided) | owner upload, rights confirmed by owner 17 Dec 2026 | **Illustrations** (look AI-made): always captioned "Illustration, not a photo of a real scene" |
| luxorsunset(-hero, -hero-s) | Valentin Karisch | Unsplash License — https://unsplash.com/photos/s7y0nJm-qOU (downloaded via the Unsplash API, download registered); hero copy colour/tone polished by Yalla | Destination page Luxor (acquired 18 Dec 2026) |
| balloons | Wendy Morris | Unsplash License — https://unsplash.com/photos/P_yRfaxvrbc (downloaded via the Unsplash API, download registered) | Destination page Luxor (acquired 18 Dec 2026) |
| memnon | Jean Carlo Emer | Unsplash License — https://unsplash.com/photos/zqKGH9cHz_s (downloaded via the Unsplash API, download registered) | Destination page Luxor (acquired 18 Dec 2026) |
| pyramids-hero(-s) | Ricardo Liberato | CC BY-SA 2.0 (Wikimedia Commons, 1920 px original) — modified: colour/tone polish by Yalla, shared under CC BY-SA 2.0 | Home hero (Cairo & Giza). Credit says "Colours enhanced by Yalla" |
| karnak-hero(-s) | Diego Delso | CC BY-SA 4.0 (Wikimedia Commons) — modified: cropped, colour/tone polish by Yalla, shared under CC BY-SA 4.0 | Home hero (Luxor) |
| philae-hero(-s) | Marc Ryckaert | CC BY 3.0 (Wikimedia Commons) — modified: colour/tone polish by Yalla | Home hero (Aswan) |
| qaitbay-hero(-s) | لا روسا | CC BY-SA 3.0 (Wikimedia Commons) — modified: cropped, colour/tone polish by Yalla, shared under CC BY-SA 3.0 | Home hero (Alexandria) |
| hurghada-hero(-s) | Bahaa Mourad | Unsplash License — modified: colour/tone polish by Yalla | Home hero (Sinai & Red Sea) |

Owner upload of 17 Dec 2026 (49 images): 33 are other companies' app designs, used only as style references and not shipped. Not used: one passport-stamp photo carrying a third-party watermark (watermarks are never removed), one composite placing the pyramids across the Nile (misleading geography), and two duplicates.

Pipeline: `tools/photo_pipeline.py` → 900 px WebP + AVIF and a 160 px square thumbnail, self-hosted (no hotlinks), lazy-loaded.
Not used: Unsplash+ (paid), Adobe Stock (paid licence), Higgsfield/AI generation (paid; and never for documentary photos).

## Phase 8b page headers (existing photos, new places they appear)
Help aswanfelucca · Travel tools gem · My bookings felucca · Guides luxortemple · Passport abusimbel · Ask Yalla nubia · Phrasebook coptic · Saved places siwa · Search citadel · Ready-made plans saqqara · Eat nileview · Stay hurghada · Getting around own-felucca · Fair prices khan · Packing whitedesert · Budget pyramids · Nearby azhar. Credit (photographer + licence) is printed on each header. Owner illustrations (ill: true) are not used.
| koshary | Yalla team (owner-provided illustration, same file as own-dishes) | Owner confirmed the right to use, 17 Dec 2026 | owner upload | Shown with the label "Illustration" (Jan 2027) |
| komombo | Yalla team (owner-provided image made with ChatGPT, shared link i_6b37c98f…) | Owner confirmed the right to use, 1 Jan 2027 | owner upload | AI-made: shown with the label "Illustration" |
| sharmmuseum | Yalla team (owner-provided image made with ChatGPT, shared link i_6b37c9ba…; sharper file from the owner used 1 Jan 2027) | Owner confirmed the right to use, 1 Jan 2027 | owner upload | AI-made: shown with the label "Illustration" |
