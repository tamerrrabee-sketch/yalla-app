# Phase 9 safety, customer support and legal readiness (18 Dec 2026)

## What happens today when a visitor asks for help

| Channel | What the app does | What the team side does | Gap |
|---|---|---|---|
| **SOS** (hold 3 s) | Saves position, accuracy, language and latest booking to `sos_events`; tells the visitor Yalla does **not** call the police and to call 122 / 123 / 126 | An alert is sent to the team's notification topic; if nobody acknowledges, it is re-sent at 3, 8 and 15 minutes (pg_cron, every minute); the dashboard shows the event and an "acknowledge" button | No rota; no proof that any staff phone receives the topic; on Supabase Free the project pauses after a week with no activity |
| **Safe ride** | Opens WhatsApp with the visitor's location for **their own** emergency contact (the visitor taps Send); while the app is open it asks "did you arrive?" and opens SOS after 10 minutes with no answer | Nothing (the team is not involved) | Works only while the app is open; this is stated in the app |
| **Chat with the Yalla team** | Message stored in `support_messages`; replies appear in the Inbox | Dashboard thread list, case owner, 24-hour reply-by, late cases counted | No named staff, no hours shown to visitors |
| **Care (treatment) request** | Hospital, treatment, time, contact; consent box first | Dashboard list with case owner and reply-by | Same; health data, so a retention period is needed |
| **Problem report on a booking** | `reports` row with a case number | Dashboard complaints list with owner and reply-by | Same |

The app already avoids false promises: it does not claim 24/7 support, it does not claim to call emergency services,
and the complaint text no longer promises a reply within 1 hour.

## Proposed support operation (owner to approve; nothing is shown in the app until a rota exists)

| Item | Proposal for a small team |
|---|---|
| Support hours | Start with stated hours, for example 09:00–21:00 Cairo time, 7 days; outside hours the app says replies come the next morning and SOS points to 122/123/126 |
| Case ownership | Every case gets one named owner at creation (round-robin between the people on shift); the owner keeps it until closed |
| Response targets | SOS acknowledged within 5 minutes during hours; care requests 1 hour; booking problems 4 hours; general chat 24 hours (the 24 h target is already in the dashboard) |
| Escalation | SOS: alert → re-alert at 3/8/15 min (built) → phone call to the shift lead → if the visitor is in danger and unreachable, the team calls the tourist police (126) with the stored location. Booking problems: owner → shift lead → provider suspended pending review |
| Emergency disclaimer | Keep the current wording: Yalla is not an emergency service; call 122 police, 123 ambulance, 126 tourist police |
| Before saying "24/7" | At least 3 trained people on a written rota covering nights, a tested alert path to each phone, and a month of logged response times |

### Dashboard improvements (to build, no owner input needed)
1. A shift view: who is on now, their open cases, SOS unacknowledged at the top with a timer.
2. "Call visitor" and "Open location in maps" buttons on SOS events.
3. Case history: every status change and note, with the staff name.
4. Weekly report: response times per channel against the targets above.
5. A test-SOS button on staging that proves the alert reaches each phone.

## Legal and privacy readiness

**Important change since the last review:** Egypt's Personal Data Protection Law 151/2020 is now fully in force. Its
executive regulations (Decree 816/2025) were issued on 1 November 2025, starting a one-year grace period. They require
most controllers and processors to hold a licence from the Personal Data Protection Centre, and transfers of personal
data outside Egypt need a separate licence or permit. Health data (care requests, SOS context) is sensitive data with
extra protection. Yalla's database is hosted by Supabase outside Egypt. This needs a lawyer now, before any marketing
or real customers.

| Item | State | Needs |
|---|---|---|
| Privacy page | Accurate to the code (every data flow and outside service listed, checked 15 Dec) | Controller's legal name and address, privacy contact, legal basis per purpose, retention periods, licence numbers once granted |
| Terms | Exist; cancellation wording matches the app (24 h) | Lawyer review; payment and refund terms once payments exist; governing law |
| Cookies / local storage | The app uses local storage for its own data and no advertising or analytics cookies; outside services see the IP address (listed) | Lawyer to confirm whether a consent banner is needed (EU visitors, GDPR) |
| Data deletion | In-app "Delete my data" works for visitors | A written way for providers and staff; a process to answer requests within the legal deadline |
| Retention | Only error reports have a limit (30 days) | Periods for bookings, SOS events, care requests, chats, provider documents (owner + lawyer) |
| Provider agreement | Does not exist | Lawyer: duties, licences, commission, cancellations, liability, insurance, data handling |
| Data processing agreements | Not reviewed | Supabase, GitHub, Cloudflare, ntfy, future Paymob |

Claude will not invent the legal entity, the privacy contact or the retention periods. The owner must decide these with
a lawyer.
