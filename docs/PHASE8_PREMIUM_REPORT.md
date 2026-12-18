# Phase 8 premium design — implementation and test report

Branch `phase-8-premium-design` (from `main` 3739f9a). Service worker `yalla-v82`. Not released: needs owner approval.
Design direction: the three approved references (Homepage, Explore Egypt, Destination Luxor). Owner decisions (18 Dec): dark side menu on every desktop screen, an original mascot, free licensed photos only, build all stages.

## What changed
| Area | Change |
|---|---|
| Desktop shell (≥1024 px) | Dark Nile side menu with a gold pill on the current page, Yalla wordmark with "Let's go, Egypt", added entries (Ask Yalla, City stamps), language button, palace-and-palm skyline line art. Top-right bar: search, Cairo weather (live, only when loaded), saved places, inbox bell with the real unread count, profile initial. Phones keep the bottom bar. |
| Home | Headline "Your Egypt. Your way." with subline; 8 travel-theme tiles; 6 large destination cards (Pyramids, Luxor, Red Sea, Abu Simbel, Aswan, Alexandria); Ask Yalla card with the original lantern mascot (blinks, waves twice; still with reduced motion); trust band with true facts only. |
| Explore | Photo hero with title, tagline and search; theme tiles overlapping the hero on desktop; desktop filter panel (region, type and options, map card); top destination cards when no filter is set; themes filter real places (e.g. Historical sites = 12 places) and link to the matching guide. List/Map, search and all old filters unchanged. |
| Destination page (all 5 regions; Luxor fullest) | Photo hero with kicker, tagline, region, number of places, suggested stay, live temperature, Plan and Map actions; sticky section tabs; About with highlight circles; photo gallery with previous/next and counter; map card; Plan-your-visit panel (My Trip, ready plans); best-time strip and golden hour (existing); top attractions; Luxor things to do (balloons, Colossi of Memnon, Luxor Temple after dark, felucca — information only); food; Luxor travel tips; visitor-ratings note; more destinations. |
| Photos | 3 new Unsplash photos (Luxor Temple at sunset, balloons over the West Bank, Colossi of Memnon), registered in `photos/credits.json`, `PHOTOS.json` and `docs/IMAGE_LICENSE_REGISTER.md`. Luxor hero colour-polished like the Phase 14 heroes. |
| Texts | About 90 new texts, all in en/ar/fr/de/ru/zh (`tools/p8_dest.py`, T3.json, lang/*-x.json). |

## Honesty rules applied (from the brief)
The references show review counts, named reviews, prices per person, "500K+ visitors", "24/7 support", "Free cancellation", a notification count and "Watch video". None of these exist in Yalla, so none are shown. Replacements: trust band with facts (free and private, works offline, SOS in 3 seconds, official prices); experiences marked "for information only, Yalla does not sell these yet"; ratings note explains that only visitors who stamped a place can rate; the inbox bell shows the real unread count; the helper card says it answers from Yalla's checked information (it is not an AI model).

## Tests (run 18 Dec 2026 on this branch)
| Check | Result |
|---|---|
| Build (tsc + vite) | passed |
| Unit tests (vitest) | 325 passed |
| New `tests/premium8_check.py` | passed: Home, Explore, Luxor at 360, 390, 820, 1366 (en and ar, light and dark), 1600; 18 axe scans (WCAG 2.0/2.1/2.2 A/AA) with 0 violations; no horizontal scroll; theme filter, gallery, tabs, profile button |
| Smoke (all screens, 6 languages) | passed |
| Lazy screens + offline | passed (73 screens) |
| axe on 96 standard screens | 0 violations |
| Team dashboard, provider portal | passed |
| Phase 10–16 checks | passed (Phase 12 test selector updated for the new destination hero) |
| Golden screens | 624 of 642 changed because the new side menu/top bar are part of every page (sample diff reviewed: menu only); re-recorded |
| Database | not touched by this phase |

Not measured here: Core Web Vitals on a real phone network (needs the live preview); Lighthouse in CI.

## Screenshots
`docs/screenshots/phase8-premium/` — home, explore, luxor at 390 and 1366 px.

## Remaining
- Release needs owner approval (app only, no database change).
- Hotels on destination pages: left out until there is real data.
- More golden-hour photos for Aswan, Alexandria and Sinai pages (same free sources).

**Follow-up (18 Dec 2026):** Phase 8b (v83) gave the 17 remaining secondary screens the same photo header; tests `tests/premium8b_check.py`. The ZIP snapshot manifest (`_snapshot/SNAPSHOT_MANIFEST.md`, outside the repository) describes v82 / `88ba4f1`; the live version is now v83 / `4001202`.
