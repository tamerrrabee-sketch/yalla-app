# Visitor requests, December 2026

Seven requests from the owner (30 Dec 2026). Status at sw `yalla-v85` (new build hash).

| # | Request | Status | Where |
|---|---|---|---|
| 1 | Restaurants in every city by type, with Egyptian prices, split by breakfast / lunch / dinner | Built | `web/src/views/eat.js`, button on each city page |
| 2a | Transport booking with Uber and Careem | Built as links | `web/src/views/move.js` |
| 2b | Hotels: best price, Airbnb | Built as comparison links | `web/src/views/stay.js` |
| 3 | Official money exchange places by location | Built | `web/src/views/rates.js` |
| 4 | Screens follow the visit purpose (medical → specialties and hospitals; study → universities and subjects) | Built | `web/src/views/visit.js`, Home card, after onboarding |
| 5 | Rename the Settings "About my trip" button to "Change my trip" | Built | `web/src/views/settings.js` (`chTrip`) |
| 6 | Registration: personal data, profile photo, linked accounts | Photo built (phone only). Linked accounts not built | `web/src/views/settings.js` |
| 7 | Driver / staff photo and ID photo shown to visitors | Not built: needs a database change and owner decisions | — |

## What is honest about each

- Restaurants: Yalla keeps no restaurant database. "Find" opens Google Maps with the city, meal and cuisine, where real places, menus, prices and hours are. The price table is a dated range per person.
- Uber: universal link `https://m.uber.com/ul/?action=setPickup&pickup=my_location&dropoff[...]` (Uber developer docs). Careem publishes no public link that sets a destination, so it opens Careem's start page. No API, no booking inside Yalla, no commission. A real in-app booking would need partner agreements with Uber and Careem.
- Hotels: Google Hotels shows one hotel from many booking sites. An AI price finder inside Yalla would need a licensed price-data feed (for example an affiliate API), which the owner must sign up for.
- Exchange: no shop addresses are bundled, because they change. The map search shows what is there today.
- Medical: no medical advice. Accreditation is as published and dated, and the screen says to confirm with the hospital.

## Sources (checked 30 Dec 2026)

Prices (per person, EGP):
- Ful / taameya breakfast 20–50: quantocustaviajar.com Cairo food prices (2026).
- Koshary bowl 30–80: travelwithhello.com (40–80, 2026), newarab.com 3 Nov 2026 (25–50 at neighbourhood restaurants), journeys.breadfast.com Jul 2026 (30–60).
- Lunch dish at a local restaurant, Cairo ~250: combien-coute.net, 2026.
- Fast-food meal ~250: trek.zone Egypt prices.
- Three-course dinner, good restaurant 300–1,250 (average 500): combien-coute.net, updated 18 Jul 2026.
- Koshary in a 5-star hotel 380: Four Seasons Cairo in-room menu.
- Regional difference (Alexandria cheaper, Hurghada / Sharm dearer): routri.com citing Numbeo, Apr 2026.

Exchange:
- Foreign currency only through banks or CBE-licensed exchange bureaus: US trade.gov Egypt Country Commercial Guide.
- Cairo Airport counters, 24 hours: Embassy of Japan in Egypt guide.

Hospitals:
- Dar Al Fouad: JCI accredited, heart / transplant / orthopaedics (Wikipedia, ITIJ, Lyfboat).
- As-Salam International Hospital: JCI since 2015 (Vaidam).
- Cleopatra Hospital: Cleopatra Hospitals Group, GAHAR accredited (my1health).

Study:
- Study in Egypt portal (study-in-egypt.gov.eg), run by the Central Administration for International Students Affairs (Egypt Today, 12 Mar 2026; university pages for MSA, Minia, Assiut).
- Al-Azhar has its own foreign students office; AUC, GUC and BUE use their own application portals (study-abroad.org 2026 guide).

## Needs the owner

1. Linked accounts (Google / Apple sign-in): create OAuth clients at Google and Apple, add them in Supabase Auth → Providers, then a small app change. Apple sign-in needs an Apple Developer account.
2. Verified personal data at sign-up (phone number check): needs an SMS provider in Supabase (cost per message).
3. Driver / staff photo and ID: provider ID files already go to a private bucket and the team reviews them (`20261214_06_provider_documents`). Showing a face photo to visitors needs a new public `provider_photo` field approved by the team (a migration, staging first). Visitors should see the photo and a "ID checked by Yalla" badge, never the ID document itself. Decide: who approves photos, and whether ID numbers are hidden (recommended).
4. Real in-app ride or hotel booking, or an in-app best-price finder: partner or affiliate agreements (Uber, Careem, Booking.com / Expedia / Airbnb affiliate programmes).
