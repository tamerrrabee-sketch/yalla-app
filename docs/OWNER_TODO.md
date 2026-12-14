# What only the owner (Tamer) can do

Claude cannot do these: they need your identity, passwords, money or legal signature.

| # | Item | Unblocks | How |
|---|---|---|---|
| 1 | Protect GitHub `main` | Safe releases | GitHub → yalla-app → Settings → Branches → Add classic branch protection rule → pattern `main`, leave force-push and deletion unticked → Create → enter the code GitHub emails you |
| 2 | Backup secrets | Weekly encrypted DB backup | GitHub → Settings → Secrets and variables → Actions → add `SUPABASE_DB_URL` (Supabase → Connect → Session pooler string) and `BACKUP_PASSPHRASE` (long phrase, keep a copy) → Actions → "Weekly database backup" → Run |
| 3 | Supabase Pro ($25/month) | Daily managed backups | Before real customers |
| 4 | Paymob merchant account | Phase 4 online payments | Business registration + bank account; put keys in Supabase Edge Function secrets yourself (see PAYMENTS_PLAN.md) |
| 5 | AI API key + monthly budget | Phase 5 Yalla AI | Put the key in Supabase Edge Function secrets yourself (see AI_PLAN.md) |
| 6 | Google Play account ($25) | Android store release | play.google.com/console |
| 7 | Apple developer account ($99/yr) | iPhone release | developer.apple.com |
| 8 | Real providers + SOS rota | Real bookings, support hours | Recruit, vet and link guides in the team dashboard; name who answers SOS and when |
| 9 | Delete or keep the 5 example guides | Cleaner catalogue | Tell Claude; they are safe as labelled examples |
| 10 | **Let the scheduled task use your computer's Chrome** (blocks Phase 4 go-live now) | Applying database migrations 04–10 to staging and production through the Supabase SQL editor; every merge after that | The scheduled runs happen in the cloud with no browser, so they cannot open the Supabase dashboard. In the Claude desktop app on your computer: open this scheduled task → turn on **Require this computer**; keep Chrome open with the Claude extension and signed in to supabase.com. Nothing else is needed — no password is shared with Claude. (Alternative: run `supabase/migrations/…04` to `…10` yourself in the staging then production SQL editor, after `supabase/backups/snapshot.sql`, and tell Claude.) |
