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
