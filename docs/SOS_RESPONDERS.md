# SOS responders (Jan 2027)

- Six named responders in 4-hour shifts, Riyadh time, every day: 00–04, 04–08, 08–12, 12–16, 16–20, 20–24.
- Names and phone numbers are stored only in the database table `sos_responders` (no numbers in this repository). The team sees and edits them in the dashboard → Team & community.
- A visitor who records an SOS sees "Yalla team (name)" and a WhatsApp button for the person on duty. The app never prints the number; WhatsApp shows it once the chat opens (hiding it completely needs the paid WhatsApp Business API).
- Alerts: every recorded SOS also goes to the team dashboard and, when switched on, to the free ntfy app (topic kept private; responders subscribe to it).
- 122 police, 123 ambulance and 126 tourist police stay on the SOS screen as direct calls.
- Only say "24/7" publicly while every shift has a confirmed person.
