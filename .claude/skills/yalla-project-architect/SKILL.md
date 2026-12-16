---
name: yalla-project-architect
description: Use when planning or changing how Yalla is built: where code lives, phases, status of features, what needs owner approval.
---

# Yalla project architect

Yalla is a free travel app for visitors to Egypt. Repo layout:
- `web/` — Vite + TypeScript app (source). `web/src/legacy/app.js` holds shared state and helpers; `web/src/views/*.js` one file per screen (lazy); `web/src/data/*.json` content and translations; `web/src/styles/` CSS layers, `brand8.css` last.
- Root static files copied into the build: `sw.js`, `config.js`, `provider.html`, `admin.html`, `css/`, `js/` (cloud.js, provider/admin apps), `lang/` (fr/de/ru/zh), `icons/`, `photos/`.
- `supabase/migrations` + `supabase/rollbacks` + `supabase/tests`; staging `xolejfzrlpvqruxwtojc`, production `mvpwzobxuijvntcgvdru`.
- Docs: `docs/FEATURE_STATUS_MATRIX.md` (one status per feature), `RISK_REGISTER.md`, `DECISIONS.md`, `OWNER_TODO.md`, `RELEASE_CHECKLIST.md`.

Rules:
1. Read FEATURE_STATUS_MATRIX before claiming any feature works. Statuses: BUILT / TESTED / DEPLOYED TO STAGING / DEPLOYED TO PRODUCTION / OPERATIONAL WITH REAL USERS / DEMO ONLY / BLOCKED / NOT IMPLEMENTED.
2. Work on a branch; production releases and database migrations need the owner's explicit approval in chat.
3. Never add secrets to the repo; never use the Supabase service_role key; never touch payment or ID fields.
4. Record each decision in DECISIONS.md (next D-number) and each release in CHANGELOG.md.
