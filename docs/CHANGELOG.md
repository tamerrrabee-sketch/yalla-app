# Changelog

## Staging payment test page (2 Jan 2027)
- `js/staging-pay.html`: provider page wired to the staging database and Paymob test mode for testing the payment QR. Not linked anywhere; remove after testing. Live app unchanged.

## Guide checks, SOS responders, community Q&A, payment QR, Google/phone sign-in (1 Jan 2027, sw yalla-v85 with a new build hash, branch feat/fixes-jan)
- Guides upload licence (front and back), syndicate card and profile photo; the team records licence number, video call (by one of the six named reviewers), face match and syndicate check before approval. The database refuses a guide approval without it and gives the approved guide a "Licensed guide" badge. Checklist: docs/GUIDE_VERIFICATION.md.
- SOS: six named responders in 4-hour shifts (Riyadh time). After an SOS a signed-in visitor sees "Yalla team (name)" with a WhatsApp button for the responder on duty; numbers are kept only in the database and never shown. Team tab "Team & community" lists responders and the on-duty person.
- Community: questions and answers on each place, checked by the team before they appear; "Yalla team" and "Licensed guide" badges (the owner's account has "Tamer · Yalla team"). Links refused, 5 posts a day.
- Ready but off until configured: payment QR on the provider page (Paymob, needs the owner's account and keys), Google and phone sign-in buttons (appear once turned on in Supabase). docs/PAYMENTS_QR.md, docs/SIGN_IN_SETUP.md.
- Database: 20270102_01..03 applied on staging and production after an in-database backup (backup_20270102). Tests: 61 database, 433 unit, all browser checks, golden 648 unchanged.

## Redesign: photo-led Home, new bottom bar, More menu (1 Jan 2027, branch feat/fixes-jan)
- Design approved by the owner in Figma ("Yalla app redesign", page 2). Signature shape: the temple arch.
- Home: the photo fills the top of the phone screen (top bar floats on it), headline "Egypt, made simple.", Arabic welcome line, Holiday / Treatment / Study switch, photo tiles (My Trip, Getting around, Fair prices, SOS), arch-framed sights for the visitor's city with fee, Arabic name and hours, "Say it like a local" card (bikam?), city arches.
- Bottom bar on phones: dark floating bar with Home, Explore, SOS (raised, hold 3 s as before), My Trip, More. Travel tools moved into More (still in the desktop side menu).
- Help became More: SOS and the emergency numbers stay first; then photo-icon rows grouped On the ground / Your visit / App and account.
- Explore: city tabs with arch photos; place cards as a photo mosaic with Arabic names. Place page: taller photo, Arabic name, fact bar (entry, hours with open/closed, step-free access), "Plan your visit" (best time, ride fare from the fair-price list, gate warning).
- Fair prices opens with the "bikam?" card. Sharper owner-provided Sharm El-Sheikh Museum image.
- New texts in 6 languages; tests: 426 unit, all browser checks, axe 0 on 96 checks; golden 648 re-recorded. No database change.

## Pictures for Kom Ombo and Sharm El-Sheikh Museum; team two-factor enforced (1 Jan 2027, branch feat/fixes-jan)
- Kom Ombo Temple and Sharm El-Sheikh Museum get owner-provided images made with ChatGPT, labelled "Illustration" (not photos of the real scene). Every place card now has a picture.
- Production database: migration 20270101_01_admin_mfa applied on 1 Jan 2027 at the owner's request; read-only check passed (team powers only after the second factor; anon cannot call is_admin_account).

## Visual audit fixes (1 Jan 2027, branch feat/fixes-jan)
- Audit of 20 main screens at phone size (ui-ux-pro-max rules). Fixed:
- Your visit: photo cards to pick Holiday, Medical or Study right on the screen (before: a line pointing to Settings).
- Wheelchair emoji on place cards replaced by a line icon with a screen-reader label.
- "Reset sample plan" -> "Start over with the suggested plan"; "See example guides" / "See guides (coming soon)" -> "Find a licensed guide".
- Texts in 6 languages; tests extended; golden render re-recorded. No database change.

## Explore: real places with pictures only (1 Jan 2027, branch feat/fixes-jan)
- The made-up "24h pharmacy", "International hospital" and "Bank ATM" cards are removed. In their place a photo banner ("Need a pharmacy, hospital or ATM?") opens the Nearby tool, which shows real places from OpenStreetMap; it also shows on the "Useful" filter.
- "Koshary corner" becomes the real Koshary Abou Tarek (Downtown, near Tahrir Square), with the owner-provided Egyptian dishes picture, clearly labelled "Illustration". No invented hours or accessibility.
- Place pages credit photos correctly (Wikimedia Commons, Unsplash, Yalla team, or "Illustration, not a photo of a real scene"); before, every photo said Wikimedia Commons.
- Kom Ombo Temple and Sharm El-Sheikh Museum still have no licensed photo (Wikimedia refused downloads today); they keep the drawn card until one is added.
- Texts in 6 languages; web/test/live-content.test.ts; golden render re-recorded. No database change.

## About Yalla screen (1 Jan 2027, branch feat/fixes-jan)
- New screen "About Yalla" (web/src/views/about.js, loaded on first use), opened from Settings and Help: what Yalla is, the no-invented-data promise, that it is independent and not a government website, free and live since 24 December 2026, how it is made and tested, and where photos, maps and rides come from (no fees taken). Links to Help and contact, the provider application, Privacy and Terms.
- 17 new texts in 6 languages; new "info" icon; web/test/live-content.test.ts extended; golden render re-recorded (about, help, settings). No database change.

## No sample content on the live service (1 Jan 2027, sw yalla-v85 with a new build hash, branch feat/fixes-jan)
- Guides: the bundled sample profiles are no longer shown. Only guides loaded from the database are listed. Until the first ones are verified, the screen explains how to hire a licensed guide safely: the Ministry of Tourism and Antiquities licence card, booking through the hotel or a licensed agency with the terms in writing, and the ministry's minimum fees (EGP 1,800 for a full day, EGP 1,100 for 4 hours). It links to the provider application. Checked January 2027.
- Getting around: the list of invented ride prices is removed. Uber, Careem and Google Maps links stay.
- Fair prices and tips: ranges updated from 2026 travel guides and dated (January 2027); the "sample" labels are gone.
- Visa: USD 30 single entry (USD 33 expected from January 2027), USD 65 multiple, dated with official and news sources; label now "Likely visa option for your nationality".
- Ask Yalla: the restaurant answer no longer calls the lists sample data.
- 12 texts changed or added in 6 languages; web/test/live-content.test.ts; golden render re-recorded (guides, move, price, visa, bookings). No database change.

## Real places, faster start-up, team two-factor sign-in (1 Jan 2027, release 7ebd174)
- Eat and Stay: sample lists replaced by real well-known restaurants and hotels per city (web/src/data/KNOWN_PLACES.json), each with a Google Maps link, no ratings or prices.
- Start-up download split into two files that load in parallel (index + appdata); no size warning.
- Team dashboard asks for an authenticator-app code (Supabase MFA); migration 20270101_01_admin_mfa makes team powers require it in the database (rollback in supabase/rollbacks/).

## Visitor requests (30 Dec 2026, sw yalla-v85 with a new build hash, branch feat/visitor-requests)
- Restaurants: every city has a restaurants view (also from each city page) with breakfast / lunch / dinner and 7 cuisines; "Find" opens Google Maps with the city, meal and cuisine filled in (real places, menus and hours). A dated EGP price table per meal (December 2026 price guides). The bundled list stays labelled as sample data.
- Getting around: "Book a real ride" opens Uber with the destination set, Careem (start screen; Careem publishes no link that sets a destination) and Google Maps directions. Prices and payment stay in those apps.
- Stay: Google Hotels (compares the same hotel across booking sites), Airbnb and Booking.com open with city, dates and guests. Yalla takes no fee; no in-app price finder is claimed.
- Currency: "Where to change money officially": banks, Central Bank-licensed exchange companies, Cairo Airport counters, and a Google Maps search around the visitor.
- Visit purpose: after the start questions, medical visitors get specialties and hospitals that treat international patients (accreditation as published, no medical advice); study visitors get the official Study in Egypt portal, subjects and universities. A card on Home leads there.
- Settings: "About your trip" button renamed "Change my trip"; profile photo kept on the phone only (256 px JPEG, never uploaded).
- 97 new texts in 6 languages; web/test/visitor-requests.test.ts. No database change.

## Phase 9 audit and plan (18 Dec 2026, documents only, nothing deployed)
- New: `PHASE9_READINESS_REPORT.md`, `PHASE9_OWNER_ACTION_PLAN.md`, `PHASE9_SECURITY_AUDIT.md`, `PHASE9_MARKETPLACE_AND_PAYMENTS.md`, `PHASE9_SUPPORT_AND_LEGAL.md`.
- Reconciled: `FEATURE_STATUS_MATRIX.md` rewritten with built / tested / deployed / database / real use / blocked columns; migration, production-readiness, owner to-do, roadmap, Phase 8 plan, risk register and performance report updated to the 18 Dec evidence (v83, 19 migrations).

## Phase 8b premium design on every screen (sw yalla-v83, branch phase-8b-premium-all)
- 17 secondary screens get the same photo header as Explore and the destination pages: Help, Travel tools, My bookings, Guides, My Egypt passport, Ask Yalla, Phrasebook, Saved places, Search, Ready-made plans, Eat, Stay, Getting around, Fair prices, Packing, Budget, Nearby.
- Each header: a licensed photo already in the app, a short line in Fraunces with the gold rule, and the photographer and licence on the photo. 17 new lines in 6 languages.
- Travel tools search is now a calm white field; the empty My bookings note is a sand card instead of a gold ticket. The older plain photo strips on 8 screens are replaced.
- No illustration is used as a photo; no new photos, no data or database change.
- Tests: tests/premium8b_check.py (17 screens, 360/390/1366, en/ar/zh, light/dark, axe) added to CI; 102 reference screens re-recorded; hero parallax timing ignored in reference screens.

## Phase 8 premium design (sw yalla-v82, branch phase-8-premium-design)
- Desktop: dark Nile side menu with gold highlight, wordmark and skyline; top bar with search, weather, saved, inbox, profile.
- Home: "Your Egypt. Your way.", travel themes, destination cards, Ask Yalla card with an original lantern mascot, honest trust band.
- Explore: photo hero with search, themes filtering real places, desktop filter panel and map card, top destinations.
- Destination pages (Luxor fullest): new hero, section tabs, About, gallery, map card, plan panel, things to do (information only), food, tips, ratings note, more destinations. 3 new Unsplash photos.
- Tests: tests/premium8_check.py (CI). Report: docs/PHASE8_PREMIUM_REPORT.md.

## Phase 17: visual and menu audit fixes (sw yalla-v81)
- UX audit of menus and graphics (375/1280 px, light, dark, Arabic). Fixed: microphone in the Home search invisible in dark mode; photo credit on the Home hero cut off (it must show "Colours enhanced by Yalla"); the hero's gold arch crossed the pyramids on desktop (now fades out below the curve); "1 stops" now reads "1 stop" (singular forms in all languages); removing a city stamp now asks first (tap again, button names the city); photo credit link made a proper tap size.
- Motion now uses only movement and fade: the press ripple scales a circle instead of redrawing a gradient; the headline shimmer and the turning ring on destination circles were removed.

## Phase 16: fill-my-passport link (sw yalla-v80)
- Personal link `#fill-passport=<name>` (optional profile fields: nat, pur, who, bud, int, days, arr, acc; each checked against the allowed values) opens City stamps with a confirmation. On "Fill my passport" it adds all 20 city stamps (marked BY HAND, as no location confirmed them), marks every sight as visited and puts the name on the passport. Nothing changes until the visitor confirms; everything stays on the phone. 6 languages. Test: tests/phase16_check.py (CI).
- Requested by the owner, who has visited all the cities. Reviews were not added on his behalf: ratings come only from the visitor in the app (D-047).

## Phase 15: 3D icons and app-wide motion (sw yalla-v79)
- Whole-app scan (16 screens, phone, desktop, dark, Arabic). Fixed: the Inbox icon (bell) was never defined, so its tile was blank; Home shortcuts left one tile alone on a second row on big screens; the trust tiles on Home squeezed their text on phones.
- 3D icon tiles everywhere icons sit in tiles: glossy, lit from the top, with thickness and a soft shadow; they tilt toward the pointer and press in when tapped. Colours by meaning: coral safety, gold money and ideas, blue getting around, green planning, Nile teal the rest. "Right now" icons get the same finish.
- Motion: screens slide in with a short stagger (only when the screen changes), tiles pop in, a soft ripple where you press, cards lift under the pointer, the chosen bottom-bar tab pops, the gold ring of the destination circles turns on hover, section markers settle in, buttons press in.
- All motion is off for visitors who ask for reduced motion. Tests: tests/phase15_check.py (CI); accessibility checks wait for the entrance to finish.

## Phase 14: cinematic Home hero (sw yalla-v78)
- Home hero redesigned: the city photo now fills the card (right side on wide screens, top on phones) behind the text, framed by a gold arch of light that draws in once, with a soft sun glow and turning light rays, a slow camera drift, drifting gold dust and a gentle tilt with the mouse.
- Enhanced hero photos for all five cities: full-resolution originals (1920 px) from Wikimedia Commons, polished for local contrast, warmth on stone and sand, a deeper clear sky and sharper detail; sized 820 px for phones and 1440 px for big screens. Credit line now says "Colours enhanced by Yalla" (6 languages).
- Glowing search bar on focus, a light sweep on the gold button; destination circles centred on wide screens.
- All motion stops for visitors who ask for reduced motion, and the dust animation pauses when the hero is off screen or the tab is hidden.
- Tests: tests/phase14_check.py (CI).

## Phase 13: private city-stamp passport (sw yalla-v77)
- New screen "City stamps" (My Egypt passport): one stamp for each of 20 Egyptian cities (Cairo, Giza, Alexandria, Rosetta, Fayoum, Luxor, Edfu, Kom Ombo, Aswan, Abu Simbel, Hurghada, El Gouna, Marsa Alam, Sharm El Sheikh, Dahab, Saint Catherine, Siwa, Bahariya, Port Said, Ismailia), each with its own ink, shape and drawing, the city name in the visitor's language and Arabic (English on Arabic phones) and the date.
- Ways to earn a stamp: "Stamp the city I'm in" (location read once, only the city and date kept), stamping a place of that city, or adding it by hand (marked BY HAND). Stamps can be removed. "Save passport image" makes a PNG to keep or share.
- Private: stays on this phone only; not in the cloud backup. Labelled as a keepsake, not an official travel document.
- Opened from My Egypt passport (place stamps) and from search. 6 languages. Tests: web/test/phase13.test.ts, tests/phase13_check.py (CI).

## 17 Dec 2026 — Phase 12: Discover Egypt and photo guides (branch `phase-12-visual`, sw `yalla-v76`)
- Home: dark **Discover Egypt** band with 8 large photo cards (owner photos): four new guides and four destinations.
- New guide screens (`story`): **Red Sea reefs**, **Siwa Oasis**, **Nile cruises**, **Egyptian dishes** — full-photo header, key facts, guidance, galleries, Arabic phrases and links to places; 6 languages.
- Photos credited "Yalla team"; the cruise and dishes images are labelled as illustrations everywhere.
- Fixed contrast of today's temperature in the 7-day weather strip (dark mode).
- Tests: vitest `phase12.test.ts`, browser `tests/phase12_check.py` (390/1280, Arabic, dark, axe, no CSP violations).

## 17 Dec 2026 — Phase 11: alerts, inbox, medical visit planner, owners and reply-by, memories backup (branch `phase-11-more`, sw `yalla-v75`, not live)
- Team alerts (migration `20261217_04`): the team posts closures, road problems and weather warnings from the dashboard (**Alerts for visitors** tab); the app shows them on Home and on the named place, closures first, always "From the Yalla team · posted …"; they expire on their own (1 h–30 days) or are withdrawn.
- Case owners and reply-by (migration `20261217_05`): complaints, care requests and team chats get an owner and a 24-hour first-reply target; late cases are highlighted and counted at the top of the dashboard. Complaint wording no longer promises a reply "within 1 hour".
- Inbox (`inbox` screen, Help and Home): team replies (counted without marking them read, migration `20261217_06`), booking updates and alerts; phone notifications while Yalla is open or in the background (no server push yet — needs a push key, OWNER_TODO).
- Medical visit planner (`medplan`, from Care): appointments → days arranged around them (leave 90 min early, two rest days after surgery, short step-free visits otherwise), documents checklist, Arabic hospital phrases, appointments calendar file (Cairo time), links to the medical desk, team chat and 123. No medical advice.
- Back up passport stamps and saved places to a confirmed account (migration `20261217_06`, table `user_memories`); restore adds, never removes. *Delete my data* now also removes memories and case owners.
- Guides show the Verified shield only when the database marks them verified.
- Official prices checked Dec 2026 on egymonuments.gov.eg / Ahram: Giza 700 (08:00–16:00), GEM 1,830 (from 1 Nov 2026), Cairo Citadel 550, Karnak 600, Valley of the Kings 750, Philae 550, Abu Simbel 750 (1,200 on 22 Feb / 22 Oct); new places Kom Ombo (450, incl. Crocodile Museum) and Sharm El-Sheikh Museum (200).
- Security: inline `<style>` elements are now refused on all three pages (`style-src-elem` without `unsafe-inline`; inline style attributes still allowed); dashboard and provider styles moved to `css/admin-base.css`, `css/provider-base.css`.
- Tests: SQL `phase11_test.sql` (47 TESTS PASSED lines in CI), vitest `phase11.test.ts` + CSP test, browser `tests/phase11_check.py` (incl. no CSP violations), dashboard check extended (alerts, owners, late).

## 16 Dec 2026 — Phases 4, 6 and 7 live (sw `yalla-v65`)
Database migrations 04–14 applied to staging (all SQL tests passed there) and production (after snapshot `backup_20261216`). Live: provider services and prices, free time slots, private document upload and team approval, commission fields (not charged), loyalty points, journal cloud backup, moderated community tips, Delete my data, App health dashboard. See PHASE4/6/7 logs and reports.

## 15 Dec 2026 — Phase 7 step 8: launch checklist and Phase 7 report (branch `phase-7-launch`, not live)
Launch checklist checked against everything built; `docs/PHASE7_REPORT.md` (draft: built and tested, not live); `docs/OWNER_TODO.md` now lists, in order, what only the owner can provide. The branch passed every local merge-gate test this run; it waits for migrations 04–14 on staging/production (OWNER_TODO 10).

## 15 Dec 2026 — Phase 7 step 7: Android release build config (branch `phase-7-launch`, not live)
Play-ready Android release: CI builds an AAB + APK (target SDK 35, not debuggable, no device backup, no cleartext HTTP, location-only permissions), signed only once the owner adds upload-key secrets; nothing is uploaded to Google Play (D-026). The debug APK uses the same configuration script.

## 14 Dec 2026 — Phase 3 architecture (production, sw `yalla-v54`)
The app is now built with Vite + TypeScript from `web/` (D-001): data and 84 screens as modules, 65 screens lazy-loaded (first-load JS 365 → 318 KB) and precached for offline, design tokens in `tokens.css`, 52 vitest unit tests, Pages/Android deploy the Vite build, and the page's CSP no longer allows inline scripts (C16). Same screens and texts (golden 612/612 identical). Evidence in `docs/PHASE3_REPORT.md`.

## 14 Dec 2026 — Visual sweep fixes (sw `yalla-v52`)
Welcome cards and logo, photo banners, Help SOS card, bookings ticket, tools header, before-you-go card, dark-mode Flashing light button and emergency-card text; terms and FAQ no longer promise refunds or mention 4-digit codes.

## 14 Dec 2026 — Phase 2 premium design, calm layer (production, sw `yalla-v49`)
Design tokens; gradients only as photo shades; no looping decoration except SOS/loading; blur only on bars and toasts; one button/card/chip style; booking step indicator; checkout fields labelled. Evidence in `docs/PHASE2_REPORT.md`.

## 14 Dec 2026 — Phase 1 security & integrity (production)
Database (migrations `20261214_01`, `_02`, `_03`, all with rollbacks; applied to staging, tested, then production after an in-database snapshot):
- Bookings only through `create_booking()`: server price + price snapshot, idempotent `client_ref`, 10/hour limit, example providers refused.
- Start code: 6 digits, bcrypt hash in private `booking_secrets`, 5-try lock (1 h), expiry, single use, every attempt in `audit_log`; `renew_start_code()` for the visitor.
- `cancel_booking()` only before start; visitors can no longer insert/update booking rows.
- Reviews only via `submit_review()` for own completed booking, one per booking; unverifiable old reviews hidden; ratings from published reviews only; team moderation logged.
- Sample providers: `is_demo`, not verified, rating 0, not bookable.
- Provider sign-in email and alert topic moved to private `provider_private`; `admin_set_provider_email()`.
- Team and provider identity require a confirmed, non-guest email.
- `audit_log` for provider, team, visitor security actions; team edits logged by trigger.
- SOS: `ack_sos()`, re-alert at 3/8/15 min if nobody acknowledges (pg_cron every minute).
- New complaints, SOS alerts, care requests and applications always start in their first status (migration `20261214_03`).
- Anonymous API access revoked from all private tables; error log limited to 60/min and kept 30 days; `schema_migrations` history.
App (sw `yalla-v48`): server start code shown (or "get a new code"), example guides labelled with no shield/rating/reviews/Book button, SOS says "sent" only after the server has it (else "not sent yet", 12 s timeout), removed 24/7, 48-hour refund and "every driver ID-checked" claims, 6 languages. Provider app: 6-digit code, lock/expiry messages. Dashboard: private fields via RPC, "I'm handling it" SOS button, code column removed.
Testing/ops: SQL test suites (local + staging + CI), API end-to-end checks on staging (16/16) and production read-only checks (12/12), smoke 6 languages, axe 0; staging Supabase project; weekly encrypted backup workflow (needs secrets).

## 14 Dec 2026 — Phase 0 (audit, no production changes)
- Added AUDIT_REPORT, YALLA_MASTER_PLAN, ARCHITECTURE, FEATURE_BACKLOG, DATABASE_DESIGN, SECURITY_PLAN, DESIGN_SYSTEM, API_SPECIFICATION, TESTING_STRATEGY, DEPLOYMENT_GUIDE, CHANGELOG, DECISIONS, ROADMAP (branch `phase-0-audit`).
- Created `develop` branch and source backup archive; paused the hourly automatic improvement task.

## 13–14 Dec 2026 — UI iterations 1–38 (production)
Logged in `docs/ITERATIONS.md`: visual redesign layers (hero, photo cards, city pages, stories, planner, map, stamp book, dark mode, RTL fixes), performance (lazy map library, per-language text files), CSP, deep links, day picker, converter, holidays, etc.

## 13 Dec 2026 — v7/v8 (production)
- Provider app, booking status flow with start code, realtime status, meeting point, terms page, error log, DB length/format limits (`supabase/v7_providers.sql` applied).
- Real content beyond Cairo: Luxor, Aswan, Abu Simbel, Alexandria, Saqqara, Sinai with sourced hours/prices; JCI hospitals.

## Earlier (Nov–Dec 2026)
- Prototype → PWA on GitHub Pages, Supabase backend (accounts, bookings, reports, SOS, reviews, care requests, provider applications), team dashboard with ntfy alerts, Android APK via Capacitor, 6 languages, offline service worker.

## 16 Dec 2026 — Phase 8 visual layer live (sw yalla-v66)
- New brand palette (Nile green, Egyptian gold, desert sand, midnight, warm white), serif headlines, calm icon tiles, gold story rings.
- "More of Egypt" photo row (6 Unsplash photos, AVIF + WebP, credited); Sinai & Red Sea card uses a Hurghada photo.
- Contrast fixes; axe 0 violations, smoke 6 languages, vitest 184/184. No database change. Approved by owner in chat.

## 16 Dec 2026 — Fix: "Update now" button did nothing (sw yalla-v67)
- Cause: the button used an inline onclick="", which the app's CSP (no script 'unsafe-inline') blocks silently. Present since the C16 CSP change.
- Fix: click handler attached in code; gold button. New test `web/test/no-inline-handlers.test.ts` fails on any inline handler.
- Verified in a browser: banner appears on a new service worker, tap reloads, 0 CSP errors; the old build fails the same test.

## 17 Dec 2026 — "Egypt, thoughtfully explored" redesign (branch phase-8-redesign, sw yalla-v68, awaiting go-live)
- Home hero rebuilt: Nile-green panel, arched photo with credit, real trip context (day from arrival date, next stop from My Trip), search, "Plan my days", "Open the map".
- "LIVE" ticker → static "Today in Cairo" strip naming sources; rates marked approximate when using the built-in fallback.
- Honest copy: no "Verified people / Fixed prices" promises; guides "coming soon", example profiles noted on Guides and My bookings; Safe ride explains WhatsApp + app-must-be-open.
- One icon system (19 new icons), emoji removed from key screens; rainbow/purple/gradient tiles unified; mobile bottom spacing fixed.
- Checks: vitest 273/273, smoke 6 languages, axe 0 violations on 96 checks.

## 17 Dec 2026 — Provider/team pages restyled, remaining emoji replaced (branch phase-8-portals, sw yalla-v69, awaiting go-live)
- New `css/portal8.css`: provider.html and admin.html share the app palette and serif headings; table headers no longer all caps; gold focus rings. Build check requires the file.
- Weather, distances between stops, near-me, postcard, ticket, step-free, PIN and "what's new" use the line-icon set (8 more icons); weather icons have spoken names in 6 languages.
- Accessibility fix: listen buttons were named "🔊" and the phrase favourite "★" for screen readers; now "Listen" / "Save phrase" (+ pressed state).
- Checks: vitest 273/273, smoke 6 languages, axe 0 (96 app checks, 37 team dashboard, 48 provider page).

## 17 Dec 2026 — Phase 8 finish (sw yalla-v70)
- Faster first visit: Cloudflare bot check (~1.4 MB) starts after the first screen; guest sign-in is single-flight (SOS/bookings never create two accounts). First-visit weight 2.4 MB → ~0.8 MB.
- No layout jump on the welcome screen: headline font is one static weight, `display=optional`, non-blocking (CLS 0.11 → ~0).
- Dev tools: vite 6.4.6, vitest 4.1.12, postcss 8.5.35 — npm audit 0 vulnerabilities.
- Golden render re-recorded for the intended redesign (630 screens); CI "Test app" green again.
- Docs: production readiness, security and migration verification, performance, accessibility, browser tests, release checklist, MCP guide, asset catalog, image source register, design system (Phase 8), decisions D-027–D-032. Nine project Claude skills in `.claude/skills/`.
- Not possible from here: GitHub branch protection (API refused) — owner sets it.

## 17 Dec 2026 — Trust layer and safety explainers (sw yalla-v71)
- Every figure on Home says what it is: a small label for live data (source + time), Yalla guide information (checked date), estimates, stale data or unavailable data.
- Exchange rates: the app now keeps the provider's **publish** time (ExchangeRate-API publishes once a day) instead of our fetch time, shows it in Cairo time, marks rates **out of date** after 36 h, and says when only the approximate built-in rates exist. Same on the Home card and the rates screen.
- Weather shows "unavailable (no connection)" instead of disappearing silently.
- My Trip: each stop shows opening hours and entry fee; totals carry an "Estimates" label explaining straight-line travel times and when fees were checked.
- SOS: new "What SOS does" explainer (what happens, who is contacted — only the Yalla team, permissions, no internet) on Help and Settings; result message no longer promises a quick reply (no 24-hour team) and says whether the location was included; a copy without the Yalla connection says "SOS not sent".
- Safe ride: same structured explainer (nothing is sent until you press Send in WhatsApp; checks only while the app is open; messages never reach Yalla's servers).
- "Works offline" → "Works offline after first visit" (verified: 63 of 68 lazy screens open offline after one visit; photos need a visit or "Download for offline").
- Time inputs in My Trip have real names for screen readers.
- Golden render re-recorded: only help, home, rates, saferide, settings and trip changed (6 languages).

## 17 Dec 2026 — Ask Yalla and Google Maps ratings (sw yalla-v72)
- **Ask Yalla** (new screen, entry on Home, Help and Travel tools): a question box that answers only from Yalla's own information — emergencies first (call 122/123/126), any place by English or Arabic name (open now, hours, fee, add to My Trip, Google reviews), taxis/fair prices, exchange rates with source and age, weather, visas, health care, phrases, metro, trip planning; honest "no answer yet" + search otherwise. It says it is not AI and not a person; nothing typed leaves the phone. 6 languages; unit tests in `web/test/ask.test.ts`.
- **Google Maps ratings**: every place page links to "Ratings and reviews on Google Maps" (labelled: ratings come from Google users, not from Yalla) plus a Google Maps pin link. No Google API key or cost; showing Google's star numbers inside Yalla would need a Places API key with billing.
- Prepared (not applied): `supabase/migrations/20261217_01_owner_admin.sql` adds the owner's email to the team admins (+ rollback). Needs the browser to run.
- Checks: vitest 280/280, smoke 6 languages (incl. Ask Yalla), lazy 69 screens, axe 0 (96 app + Ask Yalla light/dark/Arabic + 37 team + 48 provider), golden re-recorded (ask, help, home, place, tools).

## 17 Dec 2026 — Trip reminders (branch phase-9-reminders, sw yalla-v73, awaiting go-live)
- My Trip "Trip reminders" card: **Add all stops to my calendar** (one .ics, exact Cairo times converted to UTC, place, coordinates, hours, fee, alarm 30 min before) works with Yalla closed; **In-app reminders** (30 min before a stop, 1 h before a place closes) only while Yalla is open, once each, 8 s message + phone notification if allowed. Without an arrival date the calendar button is disabled and links to trip details.
- The older calendar export (time-zone tag some calendars ignore, stops without a valid time) now uses the same generator.
- Not added: offline OpenStreetMap tiles (bulk download is against their usage policy); offline photos already exist in Travel tools.
- Checks: vitest 282/282 (`reminders.test.ts`), smoke, lazy, axe 0, golden re-recorded (My Trip only), browser test of the calendar download and an in-app reminder.

## 17 Dec 2026 — Yalla's own ratings and team chat (branch phase-10-own, sw yalla-v74, migrations 20261217_02/03)
- **Yalla visitor ratings** (instead of Google stars): 1–5 stars per confirmed (non-guest) account per place, change or remove any time; the score appears only from 3 ratings and never shows who rated; 30 changes per account per day; audit without personal data. Place page card in 6 languages.
- **Chat with the Yalla team** (instead of a WhatsApp Business line): one conversation per account (guests too), topics General / Trip / Booking / Health / Safety; the team answers in the dashboard's new **Messages** tab (unread count, open, reply); each visitor message sends a text-free ntfy alert to the team. The screen says there is no 24-hour cover and shows 122/123. No links from visitors; 20 messages per hour. Entry from Help and from Ask Yalla.
- "Delete my data" now also removes ratings and team messages.
- Medical desk already existed (care requests → dashboard "Care requests").
- Tests: SQL `phase10_ratings_test.sql`, `phase10_chat_test.sql` (45 results incl. rollback/re-apply), browser `tests/phase10_check.py` (now in CI), admin_check messages flow, vitest 284/284, smoke, lazy, axe 0, golden re-recorded (help, team).
