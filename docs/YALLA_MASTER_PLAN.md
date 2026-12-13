# Yalla master plan

**Vision.** One trusted app for everyone travelling in Egypt — international visitors, Egyptian residents, families — and for the people who serve them: guides, drivers, hotels, restaurants, experience providers. Discover, plan, book, pay, navigate, get help and keep memories in one place. Built to expand beyond Egypt later.

**Model.** Lean investment, hybrid revenue (booking commission, Yalla Plus, provider/merchant subscriptions, clearly labelled sponsored listings, premium experiences, VIP concierge), Claude-led development. Free tiers first; paid services only when commercially justified (first ones: Supabase Pro for backups, a payment gateway, AI usage).

**Product domains (one identity, one database).**
A. Traveler app · B. Partner (providers) · C. Business (merchants) · D. Operations (team dashboard: support, disputes, SOS, verification, finance) · E. Intelligence (AI concierge, recommendations, search, analytics, fraud signals).

**Where we are (Phase 0 findings).** A broad, polished visitor app and a working but unsafe marketplace core. Four critical issues must be fixed before real providers and customers: provider-readable start codes, phone-set prices, unrestricted reviews, bookable sample providers. No backups. No staging. See AUDIT_REPORT.md.

**Order of work.** Phase 1 security & integrity → Phase 2 premium design → Phase 3 modular build → Phase 4 marketplace & payments → Phase 5 AI → Phase 6 ecosystem → Phase 7 launch. Each phase ends with tests, documentation and owner acceptance (ROADMAP.md).

**Non-negotiables.** No fake reviews, statistics or availability. No unbacked claims (24/7, refunds) until they are real. Server decides prices, codes and payment status. Every privileged change audited. Accessibility AA, Arabic RTL and all 6 languages on every screen. No secret in the repository.

**Documents.** AUDIT_REPORT · ARCHITECTURE · FEATURE_BACKLOG · DATABASE_DESIGN · SECURITY_PLAN · DESIGN_SYSTEM · API_SPECIFICATION · TESTING_STRATEGY · DEPLOYMENT_GUIDE · CHANGELOG · DECISIONS · ROADMAP · ITERATIONS (UI log).
