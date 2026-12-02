# TextBridge – Django SMS Sender

**IT 120 – Integrative Programming and Technologies · Group Assignment: Build a Django Application for Sending SMS**

TextBridge is a Django web application that lets a user type a recipient's phone number and a message, validates both, sends the message through the **TextBee SMS gateway API**, and clearly reports the result. Every attempt is saved so users can see their history, check delivery status, and reuse saved contacts.

**Why TextBee instead of Twilio?** Twilio trial accounts can only send to verified numbers, and messages from international senders are often filtered by Philippine networks. TextBee is an SMS gateway with a REST API: our app calls TextBee's cloud API, and TextBee forwards the message to an Android phone linked to our account, which sends it from its own Philippine SIM. Delivery is reliable and the free plan is enough for this project.

**Intended users:** students, staff or small offices that need to send short SMS notices (reminders, announcements) from a browser to authorized recipients.

---

## Group Members and Responsibilities

| Member | Name | Responsibilities |
|---|---|---|
| Member 1 | **Jan Franscine Herbolingo** | Django project setup, settings and environment configuration, URL routing, views and application logic (`settings.py`, `urls.py`, `views.py`, `models.py`) |
| Member 2 | **Renalyn Laurente** | User interface, templates and CSS, forms, input validation and user feedback (`templates/`, `static/`, `forms.py`, character counter / preview) |
| Member 3 | **John Kirk Emboy** | TextBee SMS gateway integration, error handling, automated testing, documentation and demo video (`services.py`, `tests.py`, `README.md`) |

All members reviewed the full code and can explain the complete workflow.

---

## Main Features

**Core**
- SMS composition form: recipient phone number, message, **Send SMS** button (CSRF-protected).
- Input validation: empty number, empty/whitespace-only message, invalid phone format, message over 1,600 characters.
- Phone normalization: accepts `+639171234567`, `09171234567`, `0917-123-4567`, `(0917) 123 4567` → converted to E.164.
- TextBee integration through its REST API (`requests`), with an `x-api-key` header.
- Error handling with friendly messages for missing/incorrect API key, no phone linked, unknown device ID, unverified account, network errors and timeouts, free-plan limits, invalid/rejected numbers and TextBee server errors. Secrets are never shown to the user.
- **Submission vs. delivery:** a successful API call is reported as *"submitted to TextBee … Delivery is not yet confirmed"*. Only a `delivered` status reported back by TextBee is shown as Delivered.

**Additional features**
1. **Message history dashboard** – every attempt (successful or failed) with totals for delivered, pending and failed, plus a status filter.
2. **Message status tracking** – "Check status" button fetches the latest status from TextBee (`GET /gateway/devices/{id}/sms-batch/{batchId}`): queued → sending → sent → delivered / failed.
3. **Contact management** – add, delete and pick saved contacts; "Send SMS" from a contact pre-fills the number.
4. **Character counter & SMS segment estimate** – live count with GSM-7 / Unicode segment calculation.
5. **Live message preview** – shows the message as a chat bubble before sending.
6. **Django admin** for contacts and messages (`/admin/`).

---

## Technologies and Dependencies

- Python 3.12+ (developed on Python 3.15)
- Django 6.1
- requests (HTTP client for the TextBee REST API)
- python-dotenv (loads `.env` into environment variables)
- SQLite (default Django database) for history and contacts
- HTML, hand-written CSS and vanilla JavaScript; self-hosted fonts (Archivo, Archivo Narrow, Source Serif 4, Spline Sans Mono). No CDN, so the UI renders fully offline
- UI designed with the [Impeccable](https://github.com/pbakaus/impeccable) design skill; the design system is documented in [`DESIGN.md`](DESIGN.md) and product context in [`PRODUCT.md`](PRODUCT.md)
- TextBee SMS gateway + an Android phone with a SIM (sends the SMS)

Full pinned list: [`requirements.txt`](requirements.txt).

---

## Project Structure

```
DJANGO_GROUP ACTIVITY/
├── README.md
├── requirements.txt
├── .gitignore
└── sms_project/
    ├── manage.py
    ├── .env.example          # placeholder config – copy to .env
    ├── sms_project/          # project settings & root URLs
    │   ├── settings.py
    │   └── urls.py
    └── sms_app/              # the SMS application
        ├── models.py         # Contact, SMSMessage
        ├── forms.py          # SMSForm, ContactForm (validation)
        ├── services.py       # TextBee API client + phone normalization
        ├── views.py          # send, history, status refresh, contacts
        ├── urls.py
        ├── admin.py
        ├── tests.py          # 27 automated tests (TextBee mocked)
        ├── templates/sms_app/  base, send_sms, history, contacts
        └── static/sms_app/     style.css, fonts.css, fonts/, compose.js
```

---

## SMS Workflow

1. The user opens the app (`/`).
2. The user enters a recipient phone number (or picks a saved contact).
3. The user composes a message (live counter and preview update).
4. On submit, Django validates the CSRF token and the form (`SMSForm`): required fields, phone format → E.164, message length.
5. If valid, `services.send_sms()` sends `POST https://api.textbee.dev/api/v1/gateway/devices/{TEXTBEE_DEVICE_ID}/send-sms` with header `x-api-key: {TEXTBEE_API_KEY}` and body `{"recipients": ["+639…"], "message": "…"}`. If no device ID is set, it first looks up the first enabled phone with `GET /gateway/devices`.
6. TextBee replies `{"data": {"success": true, "smsBatchId": "…"}}` (queued) and pushes the message to the linked Android phone, which sends it from its SIM.
7. The result is saved as an `SMSMessage` and the user is shown:
   - **Success** – "Message submitted to TextBee (status: Queued). Delivery is not yet confirmed."
   - **Failure** – a clear reason (e.g. "No phone is connected to TextBee…", "Authentication with the SMS provider failed…").
8. On the **History** page the user can press **Check status** to fetch the latest status of that batch from TextBee.

---

## Installation and Setup

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd "DJANGO_GROUP ACTIVITY"

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your local configuration
cd sms_project
copy .env.example .env         # Windows   (cp .env.example .env on macOS/Linux)
#    then edit .env with your TextBee values (see next section)

# 5. Create the database
python manage.py migrate

# 6. (Optional) create an admin account
python manage.py createsuperuser
```

---

## Configuring the SMS Provider (TextBee)

You need: a computer for the Django app, and **one Android phone (Android 7+) with a SIM that has load** (or an unlimited-text promo). That phone becomes the SMS gateway – every SMS is sent from its number.

1. **Create an account** – go to <https://app.textbee.dev/register>, sign up, and **verify your email** (sending fails until it is verified).
2. **Install the app on the Android phone** – download the APK from <https://textbee.dev/download> and install it (allow *Install unknown apps* for your browser). On Android 13+ you may need *Settings → Apps → TextBee → ⋮ → Allow restricted settings* before the SMS permission can be granted.
3. **Link the phone** – open the TextBee app, grant the SMS permissions, then link it to your account: in the web dashboard click **Register Device** and scan the QR code with the app (or sign in inside the app). The phone now appears in the dashboard's **Devices** list as enabled.
4. **Create an API key** – dashboard → **API Keys → Generate API Key**. Copy it immediately (the full key is shown only once).
5. **Copy the device ID** – from the **Devices** list (the long ID of your phone). This is optional; if left empty the app uses the first enabled phone.
6. **Fill in `sms_project/.env`:**

| Variable | Required | Description |
|---|---|---|
| `TEXTBEE_API_KEY` | yes | API key from step 4 |
| `TEXTBEE_DEVICE_ID` | recommended | Device ID from step 5 (empty = first enabled phone) |
| `SMS_TIMEOUT` | no | Seconds to wait for TextBee (default 15) |
| `SMS_DEFAULT_COUNTRY_CODE` | no | Code applied to local numbers starting with `0` (default `63`) |
| `DJANGO_SECRET_KEY` | recommended | Any long random string |
| `DJANGO_DEBUG` | no | `True` for development |
| `DJANGO_ALLOWED_HOSTS` | no | Comma-separated hosts, default `127.0.0.1,localhost` |

7. **Quick test from the dashboard** (optional) – use *Send SMS* in the TextBee dashboard to send to your own number, to confirm the phone works before testing the Django app.
8. **While sending:** keep the gateway phone **on, connected to the internet, with the TextBee app allowed to run in the background** (disable battery optimization for TextBee). If the phone is offline, messages wait as *Queued* until it reconnects.
9. Only send to **authorized test recipients** (group members who agreed to receive test messages). Free plan limits apply (daily/monthly quotas); the app shows a clear message when they are reached.

**Security:** the API key lives only in `.env`, which is listed in `.gitignore` and must never be committed. Only `.env.example` (placeholders) is in the repository. Do not show `.env` or the dashboard's API Keys page in screenshots or the demo video. If the key leaks, delete it in the dashboard and generate a new one.

---

## Running the Application

```bash
cd sms_project
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

| Page | URL |
|---|---|
| Send SMS | `/` |
| History / dashboard | `/history/` |
| Contacts | `/contacts/` |
| Django admin | `/admin/` |

---

## Testing

### Automated tests

```bash
cd sms_project
python manage.py test
```

The TextBee API is mocked in the tests, so they run without an API key and never send real SMS.

**Result:** `Ran 27 tests … OK` (all passing).

### Test cases and results

| # | Test case | Expected result | Actual result | Status |
|---|---|---|---|---|
| 1 | Valid phone number and message | App submits to TextBee and shows provider response | "Message submitted to TextBee … (status: Queued). Delivery is not yet confirmed"; correct URL, `x-api-key` header and body sent | Pass |
| 2 | Empty phone number | Rejected with validation message | "Please enter the recipient phone number."; TextBee not called | Pass |
| 3 | Empty / whitespace-only message | Rejected with validation message | "Message cannot be empty…"; TextBee not called | Pass |
| 4 | Invalid phone number (`12ab`, `12345`) | Validation error | "Invalid phone number. Use international format such as +639171234567…" | Pass |
| 5 | Message longer than 1,600 chars | Validation error | "Message is too long (maximum 1600 characters)." | Pass |
| 6 | Missing API key | Handled without exposing secrets | "SMS provider is not configured. Set TEXTBEE_API_KEY…"; no request made; logged as *Not sent* | Pass |
| 7 | Incorrect API key (HTTP 401) | Handled without exposing secrets | "Authentication with the SMS provider failed…"; key not in page | Pass |
| 8 | Unknown device ID (HTTP 404) / no phone linked | Clear failure message | "TextBee could not find the phone…" / "No phone is connected to TextBee…" | Pass |
| 9 | Free-plan limit (HTTP 429) | Clear failure message | "The TextBee sending limit was reached…" | Pass |
| 10 | Other rejection (HTTP 400 / `success: false`) | Provider rejection handled | "The SMS provider rejected the message. Reason: …" | Pass |
| 11 | Server error (HTTP 503) / non-JSON reply | Understandable failure message | "server error … try again later" / "unexpected response" | Pass |
| 12 | Network error / timeout | Understandable failure message | "Could not connect to the SMS provider…" / "took too long to respond" | Pass |
| 13 | Successful provider response | Confirms submission, does not claim delivery | Status *Queued*; "Delivered" only after TextBee reports `delivered` | Pass |
| 14 | Check status | Status updated from TextBee | Changes to *Delivered*, or *Failed* with the reason | Pass |
| 15 | No device ID set | First enabled phone is used | Disabled phones skipped | Pass |
| 16 | Form without CSRF token | Rejected | HTTP 403 Forbidden | Pass |
| 17 | Contacts: add, duplicate, invalid, delete | Normalized, duplicates/invalid rejected | Works as expected | Pass |

### Manual test with the real TextBee gateway

1. Fill in `.env`, make sure the gateway phone is on and online, run the server.
2. Send to a group member's phone. The page should say "submitted to TextBee…" and the SMS should arrive from the gateway phone's number.
3. On **History**, press **Check status** – it should change to *Sent by phone* / *Delivered*.
4. Turn off the PC's internet and send again → "Could not connect to the SMS provider…".
5. Put a wrong `TEXTBEE_API_KEY` in `.env`, restart the server, send → "Authentication with the SMS provider failed…".

Record the outcome here before submitting:

| Date | Recipient (masked) | Result shown in app | Received on phone? |
|---|---|---|---|
| _to fill_ | +63917•••4567 | _e.g. Submitted (Queued) → Delivered_ | _Yes / No_ |

---

## Known Limitations

- **The gateway phone must stay on and online.** If it is off or offline, TextBee keeps the message *Queued* until the phone reconnects.
- **SIM load is used:** each SMS is a normal text from the gateway phone's SIM, charged by its network.
- **Free plan limits** (daily/monthly quotas, one device). When reached, the app shows a clear message.
- Delivery status is updated when the user presses **Check status** (no webhook), because webhooks need a public URL. "Delivered" depends on the network sending delivery reports to the phone; otherwise it stays *Sent by phone*.
- No user login – anyone who can reach the server can send messages, so it is meant to run locally / on a trusted network.

---

## Demo Video

_Link: to be added_ (3–10 minutes; shows the UI, sending to a verified number, success/error feedback, a validation test, the additional features, and member contributions — without showing any credentials).
