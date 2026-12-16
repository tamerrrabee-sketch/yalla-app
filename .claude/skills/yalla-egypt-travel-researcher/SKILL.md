---
name: yalla-egypt-travel-researcher
description: Use when adding or checking Egypt travel facts in Yalla: places, opening hours, prices, rules, emergency numbers.
---

# Yalla Egypt travel researcher

- Facts that change (opening hours, entry fees, visa rules, exchange rates, holidays) must be checked against official sources (egymonuments.gov.eg, visa2egypt.gov.eg, official museum sites) and dated: "Hours and prices checked in <month year> with official sources. They can change."
- Emergency numbers in the app: 122 police, 123 ambulance, 126 tourist police, 19654 tourist complaints. Re-verify before changing.
- Never invent availability, prices or ratings. Example content must be labelled (`demo`, "Example profile", "sample rating").
- Place data lives in `web/src/data/PLACES*.json` (en/ar names, area, hours, entry, coordinates in app.js COORDS). Add translations for all 6 languages.
- Cultural notes: respectful, practical, no stereotypes; avoid pyramid/hieroglyph clichés in graphics.
