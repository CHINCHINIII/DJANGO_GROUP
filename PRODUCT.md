# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Officers of a student organization or staff of a campus office (e.g. at Caraga State University) who need to text short reminders and announcements to members from a laptop. They send in bursts around events and deadlines, usually to people they know, and need to trust that each text actually went out. Secondary audience: the IT 120 instructor evaluating the group project through a live demo.

## Product Purpose
TextBridge is a Django web app that sends SMS through the TextBee gateway: the user types a recipient and a message, the app validates both, submits them to TextBee, and reports honestly what happened. Success means a notice reaches the right phone and the sender can see, per message, whether it was only submitted, sent by the phone, delivered, or failed and why.

## Positioning
Messages leave from the organization's own Android phone and Philippine SIM (via TextBee), not an international short code, so they arrive like a normal text from a known number. The app never claims delivery it cannot verify: "submitted" and "delivered" are different states.

## Operating Context
- Runs locally (`python manage.py runserver`) on a group member's laptop; the gateway phone (Samsung SM-A145F) must be on and online.
- Campus internet can be unreliable, so the UI must render fully without any CDN.
- Recipients are authorized test recipients (group members) during development and the demo.
- Typical flow: compose → send → check History → "Check status".

## Capabilities and Constraints
- Pages: Send SMS (compose, contact picker, character/segment counter, live preview, recent attempts), History (stats, status filter, per-message status check), Contacts (add, delete, send-to), Django admin.
- Phone numbers normalized to E.164; local `09…` numbers become `+639…`. Message max 1,600 characters.
- Statuses: Not sent, Queued, Sending, Sent by phone, Delivered, Undelivered, Failed.
- Stack: Django templates, plain CSS and vanilla JS served from `sms_app/static/` (no CDN, no build step).
- No user login; single trusted operator.
- TextBee free plan has daily/monthly limits.

## Brand Commitments
- Name: **TextBridge**.
- Course footer credits the group: Herbolingo, Laurente, Emboy (IT 120).

## Evidence on Hand
No real organization, testimonials, or usage numbers exist. Do not invent organizations, member counts, or delivery statistics; demo data must be labeled as sample.

## Product Principles
1. Honest status over reassuring status: never imply delivery that wasn't confirmed.
2. Errors explain what to do next, in plain language, and never expose secrets.
3. Sending a notice should take seconds for a repeat user (saved contacts, sensible defaults).
4. Works on a classroom projector and on flaky internet: legible, self-contained.

## Accessibility & Inclusion
Readable on a projector during a live demo: strong contrast, large enough type, status never conveyed by color alone.
