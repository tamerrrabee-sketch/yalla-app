---
name: yalla-image-asset-manager
description: Use when adding, replacing or crediting photos and images in Yalla.
---

# Yalla image asset manager

Allowed sources: Unsplash (through the connector; call download_asset so the download is registered), Wikimedia Commons with a free licence, the owner's own photos. Not allowed: Google Images, random websites, watermark removal, paid stock or AI generation without owner approval, AI images presented as real places.

Steps:
1. Download the original into a scratch folder (not the repo).
2. `python3 tools/photo_pipeline.py <src.jpg> <key>` from the repo root → `photos/<key>.webp` (900 px), `.avif`, `-t.webp` (160 px).
3. Add `{by, lic, src}` to both `photos/credits.json` and `web/src/data/PHOTOS.json`.
4. Add a row to `docs/IMAGE_LICENSE_REGISTER.md`.
5. Show credit where the photo appears if the licence needs it (CC BY / BY-SA).
6. Look at the crop at 390 and 1280 px.
