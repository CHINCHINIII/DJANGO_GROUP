---
version: 1
slug: "sms-project-sms-app-templates-sms-app-base-html"
primary_target: "sms_project/sms_app/templates/sms_app/base.html"
related_targets: ["sms_project/sms_app/templates/sms_app/send_sms.html","sms_project/sms_app/templates/sms_app/history.html","sms_project/sms_app/templates/sms_app/contacts.html"]
---

# Surface: TextBridge app shell (Send SMS, History, Contacts)

Scope: every page under sms_app/templates/sms_app/ (base, send_sms, history, contacts). Mode: Operate.
Audience/job: org officers / office staff texting notices to members; must trust per-message status. Demo on a projector.
Constraints: no CDN (self-hosted fonts, own CSS), Django templates, CSRF forms, existing behaviour and copy truths (submitted ≠ delivered).
Chosen: catalog world rw-manual-acetate-tab-board, adopted by the user over the assigned Padala Waybill.
Memorable moment: the stepped section-hue tab rail on the fore edge; vermilion errata slips for errors.
Unresolved: none.

## Direction contract

THESIS: TextBridge is a reference manual for one job, opened at its section: each page is a full-strength section board with milk-acetate leaves hinged above it. It refuses the grey SaaS card dashboard with one blue accent.

OWN-WORLD: Section boards at full hue (Send = chrome yellow, History = ultramarine, Contacts = grass), milk acetate leaves with two punch holes at the bound edge, ink hairline rules, condensed grotesk caps heads, a book serif for helper prose, tabular mono for numbers and labels. Errors are vermilion errata slips. Status marks: filled, half (pending), struck (failed), hollow (not sent), always with text.

STORY: The sender sees which section they are in, composes, sends, reads an honest "submitted" result, then checks History until a message reads Delivered or explains its failure.

FIRST VIEWPORT: Top bar (TextBridge, Send / History / Contacts) over a chrome-yellow board band; the compose leaf left (recipient, contact picker, message, counter, Send SMS primary), the preview leaf and recent texts right; the stepped tab rail runs down the right edge with the current tab extended.

FORM: challenger rw-manual-acetate-tab-board (adopted; not on own list), seed:723811cbff773ceb

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
