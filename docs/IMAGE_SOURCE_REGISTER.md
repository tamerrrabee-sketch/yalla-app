# Image source register (same content as IMAGE_LICENSE_REGISTER.md; kept under both names the Phase 8 brief uses)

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

Pipeline: `tools/photo_pipeline.py` → 900 px WebP + AVIF and a 160 px square thumbnail, self-hosted (no hotlinks), lazy-loaded.
Not used: Unsplash+ (paid), Adobe Stock (paid licence), Higgsfield/AI generation (paid; and never for documentary photos).
