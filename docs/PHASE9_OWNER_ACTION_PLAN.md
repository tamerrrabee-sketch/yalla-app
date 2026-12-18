# Phase 9 owner action plan (18 Dec 2026)

Everything here needs the owner (Tamer): his accounts, money, signature or decisions. Claude cannot do these, and
must never receive passwords, API keys or database passwords in chat; secrets go straight into GitHub or Supabase
settings. Ordered by priority, free and cheap items first. Costs are estimates checked on 18 Dec 2026; confirm before
paying.

## Priority 1 — this week (free or under $30/month)

| # | What is needed | Why it matters | Who | Exact steps | Cost | Depends on |
|---|---|---|---|---|---|---|
| A1 | Protect the `main` branch | One push to the public repo deploys straight to users (risk H-02) | Owner | GitHub → yalla-app → Settings → Branches → Add classic branch protection rule → pattern `main` → tick "Require status checks to pass" and choose **Test app** → leave force-push and deletion unticked → Create → enter the code GitHub emails you | Free | — |
| A2 | Start database backups | No backup of production exists (risk C-01) | Owner, then Claude | GitHub → Settings → Secrets and variables → Actions → New secret `SUPABASE_DB_URL` (Supabase → Connect → Session pooler string, with your DB password) and `BACKUP_PASSPHRASE` (a long phrase; keep a copy offline) → Actions → "Weekly database backup" → Run workflow. Then tell Claude: Claude restores the backup into **staging** and reports whether it works | Free | — |
| A3 | Turn on MFA for the team dashboard | A stolen password would expose SOS locations, care requests and provider ID documents (H-01) | Owner, then Claude | Supabase → Authentication → Sign In / Providers → Multi-Factor → enable TOTP. Then tell Claude: Claude writes a migration that makes `is_admin()` require MFA, tests it on staging, and asks you before production | Free | — |
| A4 | Prove SOS alerts reach a phone | An SOS that reaches nobody is worse than none (H-03) | Owner + 1 helper | Install the ntfy app on 2 phones; subscribe to the team topic (Supabase → SQL editor → `select value from app_settings where key='ntfy_topic'`, read it yourself, do not paste it in chat); Claude triggers a test SOS on **staging** if staging uses the same topic, otherwise you press SOS once with a note "TEST" and acknowledge it in the dashboard | Free | — |
| A5 | Supabase Pro | Daily backups (7 days), no pausing after a week without visitors (C-01, M-04) | Owner | Supabase → Organization → Billing → Upgrade to Pro (production project only; staging can stay Free) | $25/month (the included $10 credit covers the smallest compute size) | Payment card |
| A6 | Decide 4 business rules | Needed before any real booking | Owner | Tell Claude: commission % per kind; cancellation rule (keep "24 h before"?); no-show rule; support hours to show visitors | Free | — |

## Priority 2 — before the first real provider (2–6 weeks)

| # | What is needed | Why it matters | Who | Exact steps | Cost | Depends on |
|---|---|---|---|---|---|---|
| B1 | Legal entity | Needed for privacy law, provider contracts, bank account and payments | Owner + lawyer/accountant | Choose: Egyptian company (LLC or sole establishment) or another structure; register; get tax card | Varies; ask a Cairo lawyer for a quote | — |
| B2 | Privacy compliance under Egypt's law 151/2020 | Regulations in force since Nov 2025 with a one-year grace period; data is stored outside Egypt (C-02) | Owner + lawyer | Give the lawyer `docs/PHASE9_SUPPORT_AND_LEGAL.md` and `docs/LEGAL_REVIEW.md`; ask: which licence (controller/processor), cross-border transfer permit, privacy notice wording, retention periods, consent for health data. Then give Claude: legal name, address, privacy email, retention periods | Lawyer's fee + PDPC licence fees (ask the lawyer) | B1 |
| B3 | Provider agreement | Defines duties, commission, cancellations, liability | Owner + lawyer | Lawyer drafts; Claude adds an "I accept" step in the provider portal with the version stored | Lawyer's fee | B1, A6 |
| B4 | Recruit and vet the first 8 providers | No real provider exists | Owner / team | Follow the plan in `docs/PHASE9_MARKETPLACE_AND_PAYMENTS.md`: Cairo/Giza first, licence checked with the issuing body, video call, approve in the dashboard | Your time | B3 |
| B5 | Name the support team and a rota | Cases need owners; SOS needs people (H-03) | Owner | Write who covers which hours; give Claude the short names for the dashboard | Staff cost | A4, A6 |
| B6 | Remove the 5 example guides when real ones exist | Avoid showing examples next to real guides | Owner tells Claude | "Remove example guides" | Free | B4 |
| B7 | Custom domain + Cloudflare | Security headers, anti-framing, nicer address (H-04) | Owner, then Claude | Buy a domain (e.g. yalla-egypt.com if free) → add it to a free Cloudflare account → tell Claude; Claude sets GitHub Pages custom domain and headers | ~$10–15/year | — |

## Priority 3 — before taking money or going to the stores

| # | What is needed | Why it matters | Who | Exact steps | Cost | Depends on |
|---|---|---|---|---|---|---|
| C1 | Paymob merchant account | Online payments | Owner | Apply at paymob.com with company papers and bank account; start in test mode; put `PAYMOB_SECRET_KEY`, `PAYMOB_PUBLIC_KEY`, `PAYMOB_HMAC_SECRET` and integration IDs in Supabase → Edge Functions → Secrets (staging first) | 2.75% + EGP 3 per card payment (published standard rate), no monthly fee | B1, bank account |
| C2 | Approve staging payment tests | Real money only after proof | Owner | Review Claude's staging test report; say "activate payments in production" | Free | C1 |
| C3 | Accountant | VAT on commission, e-invoicing, provider payouts | Owner | Ask whether Yalla must issue e-invoices/e-receipts on commission | Accountant's fee | B1 |
| C4 | Google Play account + upload key | Android store release | Owner | play.google.com/console; create the upload key on your own computer (see `docs/OWNER_TODO.md` item 6); add the 4 secrets in GitHub | $25 once | — |
| C5 | Apple developer account | iPhone release | Owner | developer.apple.com; sign the build in Xcode on a Mac (Claude never sets signing) | $99/year | Mac |
| C6 | Staging load test | Know capacity before marketing | Owner gives access, Claude runs | Give the scheduled task browser access (OWNER_TODO 10 method) or add the staging publishable key as a GitHub secret | Free | — |
| C7 | AI concierge (optional) | Smarter answers | Owner | Choose a provider and a monthly cap; put the key in Supabase secrets | Budget you choose (e.g. $20–50/month cap) | — |

## What Claude can do now without the owner
- Bundle the outside libraries so the CDNs can leave the security policy (M-01).
- Prepare (not apply) the migrations for: server-side 24-hour cancellation and commission void on cancel (M-02), MFA requirement (H-01), retention clean-up jobs (waiting for periods).
- Build the support dashboard improvements and the mobile speed fixes.
- Draft the payment Edge Functions against Paymob's test documentation, ready for staging.
Each of these goes to a branch and is published only with your approval.
