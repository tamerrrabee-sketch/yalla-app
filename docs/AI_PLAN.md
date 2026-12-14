# Yalla AI plan (Phase 5, waiting for an API key and budget)

Status: **plan only**. No AI feature exists in the app.

## What the owner provides
- An AI provider API key (e.g. Anthropic) stored by the owner in **Supabase → Edge Functions → Secrets** (never in chat or the repo).
- A monthly budget cap (suggested start: US$20/month) and the per-user daily limit.

## Design
- **Edge Function proxy** `ask_yalla`: the phone never sees the key. Signed-in users only (guests allowed with a lower limit), rate-limited per user per day, logs tokens and cost per request in `ai_usage`, hard stop when the monthly cap is reached.
- **Grounded answers only**: the function sends the model the app's own data (places with hours/prices and sources, providers that are real and bookable, emergency numbers from the app's verified list). System rules: never invent prices, availability, emergency contacts or opening hours; say "I don't know" and link the official source instead; never claim a booking is made; booking always goes through `create_booking`.
- **Features, in order**: 1) trip planner assistant (builds a day plan from app places), 2) "explain this" for menus and signs (photo → translation), 3) phrase coach.
- **Tests** before launch: a red-team list of 50 prompts (fake prices, "book it for me", emergency numbers, other cities) must give zero invented facts; cost per active user measured on staging.
