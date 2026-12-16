---
name: yalla-release-manager
description: Use when releasing Yalla to the live site or rolling back.
---

# Yalla release manager

Follow `docs/RELEASE_CHECKLIST.md` exactly:
1. All suites green on the branch; screenshots reviewed.
2. `sw.js` VERSION bumped; CHANGELOG entry written.
3. Ask the owner for approval in chat; production is never released without it.
4. Fast-forward `main`, push, wait for "Deploy app to GitHub Pages" = success.
5. Verify live: `curl …/sw.js` shows the new version; open the live app with Playwright and check for page errors.
6. Tell the owner to close and reopen the app (or tap "Update now").
Rollback: `git revert <release>` on main and push. Database rollbacks use `supabase/rollbacks/` and need owner approval.
