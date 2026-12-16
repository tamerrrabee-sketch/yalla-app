# Connectors and tools used for Yalla (Phase 8)

| Tool | Use | Cost | Rules |
|---|---|---|---|
| Unsplash connector | search and download photos (download is registered as Unsplash requires) | free | record photographer, URL, licence in `photos/credits.json`; self-host via `tools/photo_pipeline.py` |
| Wikimedia Commons | landmark photos | free | keep CC credit visible (shown under photos) |
| Claude in Chrome | Supabase SQL editor for staging/production migrations | free | never read or type secret keys; snapshot before production |
| GitHub CLI (`gh`) | branches, CI status, deploy checks | free | cannot change repository settings from this environment |
| Playwright + axe-core + Lighthouse | browser tests, accessibility, performance | free | — |
| Figma / Canva / Gamma | optional design exploration | free tiers | not required for the app |
| Adobe Stock, Higgsfield, other image/video generation | **not used** | paid | owner approval and budget first; AI images never presented as real places |
