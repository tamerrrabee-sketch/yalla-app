# Google and text-message sign-in (Jan 2027)

The app shows "Continue with Google" and "Sign in with a code by text message" automatically once each provider is switched on in Supabase → Authentication → Sign In / Providers. Nothing else changes in the app.

**Google (free):** Google Cloud project "Yalla" → OAuth consent screen (External, app name Yalla, support email) → Credentials → OAuth client ID (Web application) with the authorised redirect URI `https://mvpwzobxuijvntcgvdru.supabase.co/auth/v1/callback`. Paste the client ID and client secret into Supabase → Google and switch it on (the owner pastes the secret; Claude never handles it). Add `https://tamerrrabee-sketch.github.io/yalla-app/` to Supabase → URL Configuration → Redirect URLs.

**Text messages (paid per message):** no free SMS service exists for real use. Free alternative until launch: email sign-in (already on). When ready: a Twilio or Vonage account, keys pasted into Supabase → Phone by the owner, a daily spending limit set at the provider, and the Egyptian sender-name rules checked.
