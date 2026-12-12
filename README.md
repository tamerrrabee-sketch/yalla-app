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
