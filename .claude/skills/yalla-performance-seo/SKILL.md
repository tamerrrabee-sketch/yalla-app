---
name: yalla-performance-seo
description: Use when measuring or improving Yalla's speed, page weight, SEO or Core Web Vitals.
---

# Yalla performance and SEO

- Measure with Lighthouse (mobile) on the live site and on a local build; note that the local Python server does not gzip.
- Budget: first-visit weight under 1 MB, CLS under 0.05, TBT under 100 ms.
- Images: 900 px WebP/AVIF, `loading="lazy"` below the fold, width/height attributes, thumbnails 160 px.
- Fonts: async stylesheets (`media="print" data-async-font`, switched in `web/src/fonts.ts`); the headline font uses `display=optional` to avoid layout shift.
- Heavy third-party code (Cloudflare Turnstile ~1.4 MB) must not load before the first screen; it starts after load on first visit (`js/cloud.js afterFirstPaint`).
- Record results in `docs/PERFORMANCE_REPORT.md`.
