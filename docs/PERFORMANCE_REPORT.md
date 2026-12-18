# Performance report — Phase 8 (17 Dec 2026)

Lighthouse 12, mobile emulation (Moto G-class, slow 4G), first visit to the welcome screen, local build (local server has **no gzip**, so script size is over-counted).

| | Before fixes | After fixes |
|---|---|---|
| Page weight, first visit | 2,389 KB | ~790 KB |
| Cumulative layout shift | 0.11 (headline font swap) | 0–0.005 |
| Total blocking time | 60 ms | 30 ms |
| First contentful paint | 3.5 s | 3.5 s |
| Largest contentful paint | 4.2 s | 4.2–6.4 s (noisy run to run) |
| Accessibility / Best practices / SEO | 100 / 100 / 100 | 100 / 96–100 / 100 |
| Performance score | 77 | 69–78 (local, uncompressed) |

Fixes: the Cloudflare bot check (~1.4 MB) now starts after the first screen loads (first visit only); the headline font loads as one static weight with `display=optional` and does not block rendering.
Images: 900 px WebP (+AVIF for new photos), lazy below the fold, 160 px thumbnails.
Next: measure on the live site (GitHub Pages compresses JS ~350 KB → ~123 KB); consider preloading the welcome photo and trimming unused CSS (95 KB) from earlier layers.

## Phase 9 measurement (18 Dec 2026, live site v83)
Lighthouse 12, lab run from a cloud machine with headless Chromium (not a real phone; simulated slow 4G for mobile).

| Run | Performance | Accessibility | Best practices | SEO | FCP | LCP | TBT | CLS | Page weight |
|---|---|---|---|---|---|---|---|---|---|
| Mobile | 81 | 100 | 100 | 100 | 2.2 s | 4.3 s | 60 ms | 0 | 1,991 KiB |
| Desktop | 88 | 100 | 100 | 100 | 0.7 s | 2.0 s | 0 ms | 0.001 | 517 KiB |

- Mobile LCP 4.3 s is above Google's "good" limit (2.5 s). The measured page is the first-visit welcome screen (its background photo is the largest element). Main causes: that photo, render-blocking fonts/styles, ~2 MB on first load.
- Next steps (no cost): preload the welcome and Home photos at phone size, give every image width/height, defer the map library, trim unused CSS/JS, lighter first-screen photos.
- **Not measured:** real-user Core Web Vitals (no field data: no analytics and too little traffic for Chrome's public report), real phones on real networks, staging load test.
