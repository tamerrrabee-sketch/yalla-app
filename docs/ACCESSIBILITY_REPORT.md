# Accessibility report — Phase 8

| Suite | Scope | Result |
|---|---|---|
| `tests/ui_check.py axe` | 96 screen checks: 15 standard screens + checkout, confirmation, backup, tips, points, delete-my-data, privacy, terms; light, dark, Arabic | 0 violations (WCAG 2.0/2.1 A + AA) |
| `tests/admin_check.py` | team dashboard, 37 checks | 0 violations |
| `tests/provider_check.py` | provider page, 6 languages, 48 checks | 0 violations |
| Lighthouse accessibility | welcome screen | 100 |

Phase 8 fixes: gold buttons use midnight text (white on gold was 2.4:1); dark-mode Nile buttons deepened to 6.3:1; icon-only "listen" buttons were named "🔊" and the phrase favourite "★" — now real names in 6 languages, with pressed state; weather icons have spoken names; mobile pages leave room for the bottom bar and SOS so the last controls are reachable; serif headlines are not used for Arabic; motion respects `prefers-reduced-motion`.
Not automated: screen-reader walkthrough on a real phone (VoiceOver/TalkBack) — recommended before launch.
