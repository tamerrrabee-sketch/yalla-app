# Risk register — Phase 8 (16 Dec 2026)

> **18 Dec 2026:** the current prioritised risk list is in `docs/PHASE9_SECURITY_AUDIT.md` (C-01 … L-02). Rows below are kept for history.

| ID | Risk | Likelihood | Impact | Mitigation / owner |
|---|---|---|---|---|
| R-01 | No database backups until secrets are added | Medium | High | Owner adds `SUPABASE_DB_URL`, `BACKUP_PASSPHRASE` (OWNER_TODO) |
| R-02 | `main` branch not protected; one push deploys | Medium | High | Owner enables branch protection (needs GitHub email code) |
| R-03 | ~~Dev tooling vulnerabilities~~ **Closed 17 Dec: npm audit 0** —: vite ≤6.4.5, postcss ≤8.5.22, @vitest/mocker, tinypool (3 critical, 1 high, 1 moderate). Production bundle: 0 | Low (build-time only) | Medium | Upgrade vite/vitest in a separate tested change (Stage 3) |
| R-04 | Admin MFA not enforced | Medium | High | Enforce Supabase MFA for admins (Stage 3) |
| R-05 | GitHub Pages cannot send HTTP security headers; CSP is a meta tag (no frame-ancestors, HSTS) | Medium | Medium | Move hosting behind Cloudflare/Netlify when a domain is bought |
| R-06 | No real providers or SOS rota; app must stay honest | High | High | Owner recruits; app keeps demo labels and "no 24/7" wording |
| R-07 | Privacy controller and retention not decided | High | High | Owner + lawyer (OWNER_TODO) |
| R-08 | Supabase Free plan pauses after inactivity, no PITR | Medium | High | Supabase Pro $25/month before launch |
| R-09 | Load capacity unknown | Medium | Medium | Run k6 on staging |
| R-10 | Image licences: CC BY-SA photos need visible attribution | Low | Medium | Credits shown in app; registers in `IMAGE_LICENSE_REGISTER.md` |
