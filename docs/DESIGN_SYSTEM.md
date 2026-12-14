# Design system

## Current state (audited)
- Tokens exist as CSS variables: `--teal #055C66`, `--teal-d`, `--teal-l`, `--ink #13202B`, `--muted`, `--sand #F7F3EC`, `--line`, `--gold #C98A2E`, `--gold-l`, `--sos #C2410C`, plus `--grad`, `--gold-g`, shadows `--sh1/--sh2`, radius 18 px. Dark theme overrides on `html.dark`.
- Fonts: Space Grotesk (display), Inter (text), IBM Plex Sans Arabic (Arabic).
- Components are CSS classes, not reusable code components: `.card`, `.list-item`, `.pcard`, `.dcard`, `.pill`, `.btn` (+ `.sec`, `.gold`, `.ghost`), `.hx` (hero), `.sunc`, `.wk`, `.fx`, `.nowc`, `.trust`, `.emt`, `.sgrp`.
- Accessibility: WCAG AA contrast passes in light, dark and Arabic (axe-core, 15 screens). Focus rings on interactive components. Reduced-motion respected.
- Issues against the new brief: **too many gradient cards** (golden hour, weather, rates, planner, help, profile…), repeated large rounded cards, some glass effects, decorative animations (confetti, slideshow, dust, tilt). The brief asks to avoid excessive gradients/glass/animation and repeated oversized cards — the Phase 2 redesign should **reduce** these.

## Target (Phase 2)
Brand palette: Deep Nile green `#0B4F4A`, Egyptian gold `#C9A227`, Desert sand `#F4EBDD`, Midnight blue `#0E1A2B`, neutrals from `#FFFFFF` to `#0B1117`; one accent per screen; gradients only on hero photography overlays.

Type scale (mobile → desktop): Display 32/48, H1 26/36, H2 20/24, Body 16, Small 14, Caption 12; line-height 1.4–1.5; Arabic uses IBM Plex Sans Arabic at +1 px.

Spacing: 4-point scale (4, 8, 12, 16, 24, 32, 48, 64). Radius: 8 (inputs), 12 (cards), 20 (sheets), full (pills). Elevation: 3 levels only.

Components to build once and reuse (with RTL and dark variants): Button, IconButton, Chip, Card (media / list / stat), Sheet, Dialog, Tabs, SegmentedControl, Input, Select, DatePicker, Map pin, Price tag, Rating (only from real reviews), Status badge, Empty state, Skeleton, Toast, Stepper (booking), Timeline (itinerary).

Motion: 150–250 ms ease-out for state changes; no idle animations except the SOS pulse; all motion off with reduced-motion.

Photography: licensed, credited, consistent grade; no stock imagery of identifiable people without releases.

Deliverable for Phase 2: token file (`tokens.css` / `tokens.ts`), component gallery page, redesigned Home, Destination, Search, Booking journey, Partner dashboard — each checked at 360/390/820/1366 px, light/dark, EN/AR.


## Implemented 14 Dec 2026 (Phase 2)
Tokens live in the calm layer (`tools/enhance_v24.py`): `--teal #0B4F4A`, `--surf` (white-text surface, `#0F5A53` in dark), `--gold #86660F`, `--sand`, `--ink`, `--fs-*`, `--sp1…7`, `--rad-s/m/l`, `--sh1…3`, `--scrim`. Use these for all new UI.
