# Yalla – Let's go, Egypt 🇪🇬

One trusted app for every visitor to Egypt: verified guides and drivers at fixed prices, a start code so you only pay the right person, one-tap SOS with your location, complaints with a case number, live exchange rates, fair-price checks, phrases and hospitals – in English and Arabic.

**Open the app:** https://tamerrrabee-sketch.github.io/yalla-app/

Everything here runs on free plans: GitHub Pages (hosting), GitHub Actions (Android build), Supabase free tier (accounts and data), Open-Meteo (weather), open.er-api.com (exchange rates), OpenStreetMap (map).

---

## Install it

### iPhone / iPad
1. Open the link above in **Safari**.
2. Tap **Share** (square with arrow) → **Add to Home Screen** → **Add**.
3. Yalla opens full-screen from your home screen, like any app.

### Android
- **Option A (quickest):** open the link in **Chrome** → tap **Install** (or menu ⋮ → *Install app*).
- **Option B (APK):** go to [Releases → Latest Android build](../../releases/latest), download **Yalla.apk** on your phone, open it and allow *Install unknown apps*.

> Publishing in the App Store ($99/year) and Google Play ($25 once) is the only part that is not free. The same code is ready for both when the project gets funding.

---

## Set up the free backend (one time, 3 minutes)

1. In your Supabase project, open **SQL Editor → New query**, paste everything from [`supabase/schema.sql`](supabase/schema.sql) and press **Run**.
2. Open **Authentication → Sign In / Providers** and turn on **Allow anonymous sign-ins** (so visitors can book without creating an account first).
3. Open **Authentication → URL Configuration** and set **Site URL** to `https://tamerrrabee-sketch.github.io/yalla-app/`.
4. Put your **Project URL** and **anon public key** in [`config.js`](config.js). (Never put the `service_role` key or the database password in this repo.)

Without step 4 the app still works fully on the phone; it just doesn't sync.

### Where the data appears
Supabase → **Table Editor**:
- `bookings` – every confirmed booking
- `reports` – complaints, each with a case number (YL-…)
- `sos_events` – SOS presses with GPS location
- `profiles` – visitor preferences from onboarding
- `providers` – the guides shown in the app (edit here to add real providers)
- `provider_applications` – guides, drivers, boats, hotels and clinics who applied through **Help → Join Yalla as a provider** (only you can see these)
- `provider_vetting` – private licence and ID checks (never visible to the app)

---

## How it is built

| Part | What it does |
|---|---|
| `index.html` | The whole app (built from `prototype/src.html` by `tools/build_index.py`) |
| `js/cloud.js` | Supabase sync: guest account, bookings, reports, SOS, sign-in, offline outbox |
| `sw.js` + `manifest.webmanifest` | Makes it installable and lets it open offline |
| `.github/workflows/pages.yml` | Publishes the site to GitHub Pages on every push |
| `.github/workflows/android.yml` | Builds `Yalla.apk` with Capacitor on every push |
| `supabase/schema.sql` | Tables and security rules (each visitor sees only their own data) |

To change the app: edit `prototype/src.html`, run `python3 tools/build_index.py`, commit and push. The site and the APK update by themselves in a few minutes.

---

## Free live data the app uses

Exchange rates (open.er-api.com), Giza weather and 16-day forecast (Open-Meteo), Egyptian public holidays (Nager.Date), prayer times, Ramadan and Eid dates (Aladhan), sunrise and sunset (Open-Meteo), embassies in Cairo (OpenStreetMap via Overpass), map (OpenStreetMap). No keys or fees.

## Automatic checks

After every change GitHub runs `tests/smoke.py` (Actions → "Test app"): it opens all screens in the 6 languages and tests booking and SOS. A red ✗ means something broke.
Every morning "Uptime check" also confirms the live app is online; if it fails, GitHub emails you.

## Provider app (provider.html)

Guides, drivers and other partners sign in at `provider.html` (Arabic and English) to accept or decline new bookings, start a booking with the visitor's 4-digit code and mark it completed. Visitors see each change live in My bookings.

To add a provider: create their row in the dashboard (Provider applications → List as provider), then type the email they use for their Yalla account in Providers → Sign-in email. They can turn on free booking alerts (ntfy app) inside the provider app; the alerts carry no visitor details.

Database: run `supabase/v7_providers.sql` once after `schema.sql`. Providers can only change bookings through `provider_set_status`, which checks every step.

## Design (v9)

Photo-first look: a home hero with a crossfading photo slideshow, greeting and search; colour-coded quick actions; a destinations rail with a page per city (photo hero, live weather, places, plans); "Must-see sights" and "Recently viewed" photo rails; a golden-hour card with sunrise and sunset worked out on the phone; photo cards in Explore; ready-made plans with photo covers and a timeline. Code: `tools/enhance_v9.py`, texts in `tools/enhance_v9_text.py`.

## Design (v10)

Full-screen photo welcome; city "stories" (tap through each city's places full screen); 7-day weather card and live exchange-rate card on Home; My Trip summary with photo and a visited-sights ring; bold SOS card and coloured emergency-number tiles on Help; colour icons across Travel tools; gradient guide avatars; cards fade in as you scroll (off when reduced motion is on). Code: `tools/enhance_v10.py`.

## v11: smart planner, live map, voice

Smart trip planner (days, cities, pace → day-by-day plan in travel order, loads into My Trip); illuminated Egypt map with flowing Nile and tappable glowing cities; voice search on Home (where the browser supports it); home sky that changes with Cairo time (dawn, day, dusk, night with stars); 3D tilt on cards for mouse users; stamp-book Egypt passport. Code: `tools/enhance_v11.py`.

## v12: splash, postcards, live ticker

3D pyramid splash on first open; floating glass bottom bar; place pages with status chips, a postcard maker (photo card to share or save) and an "Also in this city" rail; live ticker on Home (Cairo time, temperature, rates, places open now, sunset); profile card in Settings; bookings shown as tickets; custom checkboxes; photo banners in onboarding. Official prices with sources for the Pyramids (EGP 700), the Citadel (EGP 550) and the Grand Egyptian Museum (EGP 1,830 from 1 Nov 2026). Code: `tools/enhance_v12.py`.

## Build order note

`tools/build_index.py` runs the `enhance_v*.py` scripts in the listed order. `enhance_v19.py` must stay last: it moves French, German, Russian and Chinese texts out of the page into `lang/<code>-x.json` (loaded only when that language is picked). Register new scripts just before it.

## Places and sources

Places cover Cairo and Giza, Luxor, Aswan and Abu Simbel, Alexandria, and Sinai and the Red Sea (`tools/enhance_v8_data.py`). Opening hours and foreign-adult ticket prices were checked in December 2026 on the Ministry of Tourism and Antiquities site (egymonuments.gov.eg) and the Bibliotheca Alexandrina site; each place links to its source. Where no official hours were found (Sinai nature sites), the app says to check before going. Hospitals list their JCI accreditation with a source link. Photos come from Wikimedia Commons with credits in `photos/credits.json`.

## Travel tools

Home → Travel tools (also in Help). All free, no account needed:

- **Safety:** safe ride check-in (sends your location to your emergency contact by WhatsApp, asks "arrived safely?" when time is up, opens SOS after 10 minutes without an answer), fake call, embassy finder for your nationality.
- **Plan:** ready-made Cairo plans that load into My Trip, "Before you go" countdown and to-do list with Ramadan/Eid warnings for your dates, packing list by season, Ramadan and Eid tips with today's iftar time.
- **Get around:** Cairo metro guide, airport and intercity guide, shopping guide.
- **My trip:** Egypt passport with badges and a shareable trip card image, travel journal, medicine reminders with calendar alarms.
- **Also:** shortest-route button in My Trip, best time to visit and walking/driving directions on each sight, receipts for bookings (print or PDF), medical visa letter and companion help in care requests.

**50 more (v5):** emergency cards in Arabic, flashing light and siren, printable emergency card, scams and lost-passport guides, send your plan to your contact, health and water tips; bill splitter, daily budget with CSV export, bargaining helper, money tips; "open now" on places, Cairo and home clock, next prayer, UV index and air quality, trip countdown and "next up" on Home, whole trip to calendar, printable plan, copy and clear a day; saved places, recently viewed, personal notes, share a place, show-to-driver card in Arabic; distance between places, hotel location and the way back, nearby pharmacies, ATMs and hospitals; Arabic numbers with audio and a converter, big-text display, unit converter; water reminder; customs, food, women travellers and accessible travel guides, Surprise me; trip stats, download and restore your data, high contrast, reduce motion, easy-read mode, search, keyboard shortcuts.

**100 more (v6):** My Trip undo, move a stop to the next day, day names, day map, entry fees and walking distance per day, closed-at-this-time warnings, hot-day tips, free-time ideas, share a plan by link or QR, saved trips, calendar alarms; Explore filters (open now, free entry, A–Z), areas, compare places, ratings, nearby and similar places, step-free badge, other maps, you-are-here on the map; "I'm safe" message, call your contact, share location now, offline download, night/desert/Nile guides; cash counter, exchange rates, spending categories and charts; phrasebook search, favourites and slow audio, phrase practice, days and months, Arabic signs, bazaar and taxi phrases, translate; holidays, Hijri and Coptic dates, Ramadan countdown, tip of the day, quick facts; Qibla compass, timer, time converter, custom packing and to-do items, battery warning, offline bar; Home shortcuts, accent colours, auto dark mode, wider spacing, vibration, What's new, back to top, update banner, deep links and long-press app shortcuts; app lock with PIN, storage use, clear journal/notes/spending, read page aloud; guides for children, students, medical trips, mosques, tipping and photography. Team dashboard: SOS map, providers tab (verify and list), filter, CSV, print, date range, pause, counts in tabs.

On computers the app uses a full-width layout with a side menu; on phones and in the Android app it keeps the phone layout.

Texts for these tools are in `tools/enhance_v3_text.py` and `tools/enhance_v5_text.py` (all 6 languages, checked when the app is built).

## Languages

English, Arabic, French, German, Russian and Chinese. Tap the 🌐 button at the top of any screen. The app opens in the phone's language the first time.
Translations live in `lang/src/<code>.txt` (one line per text). After editing, run `python3 tools/build_langs.py` – it checks nothing is missing – then commit.

## Team dashboard

**https://tamerrrabee-sketch.github.io/yalla-app/admin.html** – for the Yalla team only.
Starts with an Overview (last 30 days: bookings, value, cancellations, complaints per booking, average rating, plus a 14-day bookings chart). Shows open SOS alerts (with a map link), complaints, bookings, provider applications and ratings; change a status with one click; new SOS alerts appear instantly.

To get access: create an account in the app (Settings → Your account), confirm the email, then in Supabase → SQL Editor run
`insert into public.admins (email) values ('your@email.com');`

## Adding a real provider

1. A provider applies in the app (Help → Join Yalla as a provider). It appears in `provider_applications`.
2. Call them, check their ID and licence, and note it in `provider_vetting` (private).
3. Add them to `providers` with `active = true` and `verified = true`. The app shows them on next open.
4. Set the sample providers (`mona`, `salma`, `ahmed`, `hassan`, `youssef`) to `active = false` when you have real ones.

## Photo credits

Photos of the sights are from Wikimedia Commons, resized for the app.

| Place | Photographer | Licence | |
|---|---|---|---|
| Pyramids of Giza | Ricardo Liberato | CC BY-SA 2.0 | [source](https://commons.wikimedia.org/wiki/File:All_Gizah_Pyramids.jpg) |
| Grand Egyptian Museum | Amr F.Nagy | Public domain | [source](https://commons.wikimedia.org/wiki/File:Grand_Egyptian_Museum_2025_(70046).jpg) |
| Khan El Khalili | V Manninen from Funland | CC BY 2.0 | [source](https://commons.wikimedia.org/wiki/File:The_Khan_el-Khalili_market_in_Cairo,_Egypt_(2743501345).jpg) |
| Al-Azhar Park | Synaps commons | CC BY-SA 4.0 | [source](https://commons.wikimedia.org/wiki/File:Azhar_Park_in_Cairo,_Egypt.jpg) |
| Hanging Church, Coptic Cairo | Ovedc | CC BY-SA 4.0 | [source](https://commons.wikimedia.org/wiki/File:By_ovedc_-_Hanging_Church_(Cairo)_-_01.jpg) |
| Egyptian Museum, Tahrir | Diego Delso | CC BY-SA 3.0 | [source](https://commons.wikimedia.org/wiki/File:Facade_of_the_Egyptian_Museum,_Tahrir_Square,_Cairo,_Egypt1.jpg) |
| Felucca on the Nile | Myousry6666 | CC BY-SA 4.0 | [source](https://commons.wikimedia.org/wiki/File:FELUCCA_NILE_TRIP_(2).jpg) |
| Muhammad Ali Mosque, Citadel | kallerna | CC BY-SA 3.0 | [source](https://commons.wikimedia.org/wiki/File:Muhammad_Ali_Mosque_1.jpg) |
