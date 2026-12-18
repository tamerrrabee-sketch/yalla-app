# What only the owner (Tamer) can do

> **18 Dec 2026:** the current, prioritised list with costs and exact steps is `docs/PHASE9_OWNER_ACTION_PLAN.md`. Item 10 below is done (migrations are applied). This file is kept for history.

Claude cannot do these: they need your identity, passwords, money or legal signature.

**Updated 16 Dec 2026:** item 10 is no longer needed — Phases 4, 6 and 7 were applied to staging and production and are live (version `yalla-v65`). **Earlier list, 15 Dec 2026.** Every part of Phases 3–7 that needs no account of yours is built and tested (Phase 3 is live; Phases 4, 6 and 7 wait on branches — see docs/PHASE7_REPORT.md). Nothing more can be built until you do at least one of the items below. In order of what unblocks the most:

1. **Item 10 — let the scheduled task use your Chrome** (or run migrations 04–14 yourself). This alone takes the provider marketplace (listings, prices, free times, documents, approvals), loyalty points, journal backup, community tips, *Delete my data*, the App health dashboard and the staging load test live.
2. Items 11–12 — privacy controller name, privacy email, retention periods, lawyer's check.
3. Items 1–3 — protect `main`, backup secrets, Supabase Pro (before real customers).
4. Item 8 — real vetted providers and a named SOS rota.
5. Items 6–7 — Google Play and Apple accounts for the stores.
6. Items 4–5 — Paymob account (online payments) and AI key + budget (Yalla AI).

| # | Item | Unblocks | How |
|---|---|---|---|
| 1 | Protect GitHub `main` | Safe releases | GitHub → yalla-app → Settings → Branches → Add classic branch protection rule → pattern `main`, leave force-push and deletion unticked → Create → enter the code GitHub emails you |
| 2 | Backup secrets | Weekly encrypted DB backup | GitHub → Settings → Secrets and variables → Actions → add `SUPABASE_DB_URL` (Supabase → Connect → Session pooler string) and `BACKUP_PASSPHRASE` (long phrase, keep a copy) → Actions → "Weekly database backup" → Run |
| 3 | Supabase Pro ($25/month) | Daily managed backups | Before real customers |
| 4 | Paymob merchant account | Phase 4 online payments | Business registration + bank account; put keys in Supabase Edge Function secrets yourself (see PAYMENTS_PLAN.md) |
| 5 | AI API key + monthly budget | Phase 5 Yalla AI | Put the key in Supabase Edge Function secrets yourself (see AI_PLAN.md) |
| 6 | Google Play account ($25) + upload key | Android store release | play.google.com/console. The release build is ready (CI `Build Android release (Play-ready)`, unsigned AAB). After you have the account: on your computer run `keytool -genkeypair -keystore upload.jks -alias upload -keyalg RSA -keysize 2048 -validity 10000` (choose the passwords yourself, keep the file and passwords safe), then GitHub → Settings → Secrets and variables → Actions → add `ANDROID_UPLOAD_KEYSTORE_B64` (output of `base64 -w0 upload.jks`), `ANDROID_UPLOAD_KEYSTORE_PASSWORD`, `ANDROID_UPLOAD_KEY_ALIAS` (`upload`), `ANDROID_UPLOAD_KEY_PASSWORD` → Actions → Build Android release → Run → download the signed `.aab` → Play Console → create app → turn on Play App Signing → upload. Claude never sees the key. |
| 7 | Apple developer account ($99/yr) | iPhone release | developer.apple.com. The iOS project is ready in `ios/` (builds unsigned in CI). After you have the account: on a Mac open `ios/App/App.xcodeproj` in Xcode → App target → Signing & Capabilities → choose your team (Claude never sets it) → Product → Archive → upload to TestFlight. |
| 8 | Real providers + SOS rota | Real bookings, support hours | Recruit, vet and link guides in the team dashboard; name who answers SOS and when |
| 9 | Delete or keep the 5 example guides | Cleaner catalogue | Tell Claude; they are safe as labelled examples |
| 10 | **Let the scheduled task use your computer's Chrome** (blocks Phase 4 go-live now) | Applying database migrations 04–14 to staging and production through the Supabase SQL editor; the staging load test (it also needs the staging publishable key, read from the dashboard); every merge after that | The scheduled runs happen in the cloud with no browser, so they cannot open the Supabase dashboard. In the Claude desktop app on your computer: open this scheduled task → turn on **Require this computer**; keep Chrome open with the Claude extension and signed in to supabase.com. Nothing else is needed — no password is shared with Claude. (Alternative: run `supabase/migrations/…04` to `…14` yourself in the staging then production SQL editor, after `supabase/backups/snapshot.sql`, and tell Claude.) |
| 11 | **Privacy: who is responsible + a contact email** | Privacy page can say how to ask for data deletion; store forms | Give Claude the legal name (company or person), country and a privacy email to print on the Privacy page (see docs/LEGAL_REVIEW.md) |
| 12 | **Privacy: how long to keep data + a lawyer's check** | Retention rules in code; launch checklist item | Decide how long bookings, SOS events and rejected providers' documents are kept (error reports already 30 days); have a lawyer check against Egypt's data protection law 151/2020 and GDPR (docs/LEGAL_REVIEW.md) |
| 13 | Cancellation window (D-022) | Terms and app agree | Terms now say: cancel in the app up to 24 hours before (what the app does). Tell Claude if you prefer "any time before the service starts" |

## Phase 11 additions (17 Dec 2026)
- **Phone notifications when the app is closed (optional):** needs a web-push key pair stored as a Supabase secret and a small Supabase Edge Function. Claude can prepare the code; you create the key in Supabase yourself (never paste keys in chat).
- **Team names for case owners:** decide who owns complaints, care requests and chats, and use the same short names in the dashboard.
- **Who may post alerts:** only team accounts in the `admins` table can; agree that alerts state where the information comes from.
