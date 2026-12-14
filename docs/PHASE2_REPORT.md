# Phase 2 report — premium design (calm layer)

**Date:** 14 Dec 2026 · **Status:** live (service worker `yalla-v49`) · Source: `tools/enhance_v24.py`

## What changed
- **Design tokens** in one place (`:root` in the calm layer): Nile green `#0B4F4A`, gold `#86660F` (text-safe), sand `#F6F1E8`, ink `#0E1A2B`; type scale display/h1 responsive with `clamp`, h2 19, body 16, small 14, caption 12; 4-point spacing; radius 10/16/22/full; 3 elevations.
- **Fewer gradients:** card, button and page-wash gradients replaced by flat brand surfaces; gradients remain only as a dark shade over photos so white text stays readable.
- **Less motion:** no endlessly looping decoration (stars, dust, orbit, glow, confetti). Loops kept only for the SOS button, loading spinners and loading shimmer. Everything off with "reduce motion".
- **Less glass:** blur only on the top bar, bottom bar and toasts.
- **Components:** one button style (primary dark green, secondary outlined, gold for "book"), one card style with a hairline border and light shadow, pill chips, consistent input radius.
- **Booking journey:** step indicator Details → Confirm → Start code (6 languages, right-to-left in Arabic); checkout "When" and "People" fields now have accessible names.

## Evidence (run 14 Dec 2026)
- `tests/smoke.py`: all 102 screen states × 6 languages, booking and SOS flows: OK.
- axe-core: 0 violations on 15 standard screens in light, dark and Arabic; 0 on guide, checkout and confirmation in light, dark and Arabic (2 old label errors fixed).
- Lighthouse (local, 2 runs): accessibility 100, best practices 100, performance 74 / 68 (before Phase 2: 65–72 locally), LCP ~5 s on the throttled profile.
- Screenshots at 390 px and 1280 px of home, place, explore, guide, checkout, confirmation, and Arabic checkout were looked at.

## Limits / not done
- This is a CSS/template layer on the existing app, not a rebuilt component library; a component gallery page and `tokens.ts` come with the Phase 3 module build.
- Provider app and team dashboard were not restyled (kept out of scope to protect Phase 1 security code).
- Some per-screen sizes inside older components still use their own pixel values; they now sit on the shared colours, radius and shadows.
- Performance score is unchanged; LCP improvements belong to Phase 3 (code-splitting the 440 KB page).
