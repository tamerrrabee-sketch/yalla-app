# Phase 8 master plan — production readiness & visual transformation

> **18 Dec 2026:** Phase 8 is complete and live: premium design v82 (owner-approved snapshot `88ba4f1`) and Phase 8b v83 (all secondary screens). Stage 3 blockers (admin MFA, branch protection, backups) are still open and move to Phase 9 (`docs/PHASE9_OWNER_ACTION_PLAN.md`).

Order follows the Phase 8 brief. Nothing reaches production without the owner's explicit approval.

| Stage | Content | State (16 Dec) | Cost |
|---|---|---|---|
| 1 Audit | repo, tools, staging/production state | Done: prod + staging both at migrations 01–14; deployed = `main` b6cf87a | — |
| 2 Docs/status | matrix, risks, image registers, this plan | Done (this branch) | — |
| 3 Blockers | vite/vitest upgrade, admin MFA, branch protection, backups | Next; protection + backup secrets need owner | $0 |
| 4 Brand/design system | Phase 8 palette, serif display type, calm icon system, contrast fixes | **Done on `phase-8-visual`, awaiting approval** | $0 |
| 5 Visitor screens | discovery, destination detail, trip planner, My Trip, booking, SOS, empty/error states | Planned | $0 |
| 6 Photography | more Unsplash photos for every place; responsive srcset | Started (6 photos) | $0 (Unsplash) |
| 7 Provider/admin | apply brand layer to provider.html/admin.html | Planned | $0 |
| 8 Testing | golden screenshots refresh, Lighthouse, Playwright journeys on staging | Partly (smoke, axe, vitest) | $0 |
| 9 Release | merge to `main` → Pages deploy | Needs owner approval | $0 |

Paid options needing approval: Supabase Pro $25/mo, Adobe Stock, Higgsfield generation, Google Play $25, Apple $99/yr, AI API budget.
Remaining brief docs (Security/Migration verification, Performance, Accessibility, Playwright report, Release checklist, 9 Claude skills) follow in Stages 3–8.
