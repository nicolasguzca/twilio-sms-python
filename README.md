# Twilio SMS Config Tool

A lightweight Django web app for configuring and testing Twilio SMS credentials. Enter your Account SID, Auth Token, and phone number, save them, then fire a test message to any number — all from a single-page UI. The auth token is encrypted at rest using Fernet symmetric encryption.

![Python](https://img.shields.io/badge/Python-3.11%2B-blue) ![Django](https://img.shields.io/badge/Django-5.2-green) ![Twilio](https://img.shields.io/badge/Twilio-SMS-red)

---

## Features

- **Credential management** — Store Account SID, Auth Token, and From Number in a local SQLite database
- **Encrypted at rest** — Auth token is Fernet-encrypted before being written to the database; never stored in plaintext
- **Prefilled form** — Saved credentials are loaded and prefilled on every page load
- **Test SMS** — Send a real test message and see the full Twilio API response inline
- **Debug output** — Full Twilio response surfaced in the UI: status, error code, error message, price, direction, and more
- **Single-page UI** — No full-page reloads; all interactions use `fetch()` with inline status banners

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, Django 5.2 |
| Database | SQLite (Django default) |
| SMS | Twilio Python SDK |
| Encryption | `cryptography` (Fernet) |
| Frontend | Tailwind CSS (CDN), Vanilla JS |

---

## Prerequisites

- Python 3.11 or higher
- A [Twilio account](https://www.twilio.com/) with:
  - Account SID
  - Auth Token
  - A Twilio phone number capable of sending SMS

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/nicolasguzca/twilio-sms-python.git
cd twilio-sms-python
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate       # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Open `.env` and set the following:

```env
DJANGO_SECRET_KEY=your-django-secret-key
FIELD_ENCRYPTION_KEY=your-fernet-encryption-key
DEBUG=True
```

**Generating a Django secret key:**

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Generating a Fernet encryption key:**

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

> These two keys should be treated as secrets. Never commit `.env` to version control — it is already in `.gitignore`.

### 4. Run database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
source .venv/bin/activate && python manage.py runserver
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

| Screen | URL |
|---|---|
| Auth Token | http://localhost:8000 |
| API Keys | http://localhost:8000/api-key/ |

> **Subsequent runs:** just `source .venv/bin/activate && python manage.py runserver` — no need to repeat the setup steps.

---

## Usage

The app has two independent screens, selectable via the tab nav at the top:

| Screen | URL | Auth method |
|---|---|---|
| Auth Token | `http://localhost:8000/` | Account SID + Auth Token |
| API Keys | `http://localhost:8000/api-key/` | Account SID + API Key SID + API Key Secret |

Both screens work the same way and store their credentials independently in SQLite.

### Auth Token screen

1. Open `http://localhost:8000`
2. In the **Credentials** card, enter:
   - **Account SID** — starts with `AC`, found in your [Twilio Console](https://console.twilio.com)
   - **Auth Token** — found below the Account SID in the console (use the eye icon to show/hide)
   - **From Phone Number** — your Twilio number in E.164 format (e.g. `+15551234567`)
3. Click **Save Credentials** — a green banner confirms the save

### API Keys screen

API Keys are the recommended auth method — they can be revoked individually without rotating your master auth token, and each key can have limited permissions.

1. Open `http://localhost:8000/api-key/`
2. Create an API key in the [Twilio Console → API keys & tokens](https://console.twilio.com/us1/account/keys-credentials/api-keys) (copy the secret on creation — it's only shown once)
3. In the **API Key Credentials** card, enter:
   - **Account SID** — still required; used in Twilio API URL paths
   - **API Key SID** — starts with `SK`
   - **API Key Secret** — the secret shown when you created the key
   - **From Phone Number** — your Twilio number in E.164 format
4. Click **Save API Key Credentials**

Credentials persist across server restarts. Both forms prefill with saved values on every page load. The API Key Secret is encrypted at rest using Fernet (same as the Auth Token).

### Sending a test SMS

1. In the **Send Test SMS** card, enter the recipient's phone number in E.164 format
2. Click **Send Test SMS**
3. The status banner shows the result, and a **Twilio Response** debug panel appears below with the full API response

### Reading the debug output

The debug panel shows the raw Twilio message object:

```json
{
  "sid": "SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "status": "queued",
  "to": "+15559876543",
  "from": "+15551234567",
  "direction": "outbound-api",
  "error_code": null,
  "error_message": null,
  "price": null,
  "price_unit": "USD",
  "date_created": "2026-05-06 18:00:00+00:00"
}
```

**Common statuses:**

| Status | Meaning |
|---|---|
| `queued` | Twilio accepted the message; delivery is in progress |
| `sent` | Passed to the carrier |
| `delivered` | Confirmed delivered (requires status callbacks) |
| `failed` | Twilio rejected it before sending — check `error_code` |
| `undelivered` | Carrier rejected it — check `error_code` |

**Common error codes:**

| Code | Meaning |
|---|---|
| `21211` | Invalid `To` phone number |
| `21614` | `To` number is not a mobile number |
| `21408` | Permission to send to this region not enabled |
| `30003` | Unreachable destination handset |
| `30005` | Unknown destination handset |

---

## Project Structure

```
twilio-sms-python/
├── .env                          # Local secrets (gitignored)
├── .env.example                  # Template for .env
├── .gitignore
├── manage.py
├── requirements.txt
├── config/                       # Django project package
│   ├── settings.py               # App settings, loads from .env
│   ├── urls.py                   # Root URL config
│   └── wsgi.py
└── sms/                          # Main Django app
    ├── crypto.py                 # Fernet encrypt/decrypt helpers
    ├── models.py                 # TwilioConfig singleton model
    ├── views.py                  # index, save_credentials, send_test_sms
    ├── urls.py                   # App URL routes
    ├── migrations/
    └── templates/
        └── sms/
            └── index.html        # Single-page UI
```

### Key files

**`sms/models.py`** — Two singleton models (`TwilioConfig` and `TwilioApiKeyConfig`), each enforced via `pk=1`. Only one row is ever written per model; saving always updates it in place.

**`sms/crypto.py`** — Fernet symmetric encryption wrappers. The `FIELD_ENCRYPTION_KEY` env var must be a valid 32-byte URL-safe base64 Fernet key. Both the auth token and API key secret are encrypted before every database write and decrypted on every read.

**`sms/views.py`** — Six views (three per auth method):
- `GET /` — Auth Token screen with prefilled credentials
- `POST /api/credentials/` — validates and saves Auth Token credentials
- `POST /api/send-test/` — sends a test SMS via Auth Token auth
- `GET /api-key/` — API Keys screen with prefilled credentials
- `POST /api/credentials-api-key/` — validates and saves API Key credentials
- `POST /api/send-test-api-key/` — sends a test SMS via API Key auth

---

## API Reference

### `POST /api/credentials/`

Saves Twilio credentials to the database.

**Request body:**
```json
{
  "account_sid": "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "auth_token": "your_auth_token",
  "from_number": "+15551234567"
}
```

**Response (success):**
```json
{ "success": true }
```

**Response (error):**
```json
{ "success": false, "error": "Account SID must start with 'AC'" }
```

---

### `POST /api/send-test/`

Sends a test SMS using the saved credentials.

**Request body:**
```json
{ "to_number": "+15559876543" }
```

**Response (success):**
```json
{
  "success": true,
  "debug": {
    "sid": "SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "status": "queued",
    "to": "+15559876543",
    "from": "+15551234567",
    "direction": "outbound-api",
    "error_code": null,
    "error_message": null,
    "price": null,
    "price_unit": "USD",
    "date_created": "2026-05-06 18:00:00+00:00"
  }
}
```

**Response (Twilio error):**
```json
{
  "success": false,
  "error": "The 'To' number is not a valid phone number.",
  "debug": {
    "twilio_code": 21211,
    "status": 400,
    "details": {}
  }
}
```

---

## Security Notes

- **Auth token encryption** — The Twilio auth token is encrypted with Fernet (AES-128-CBC + HMAC-SHA256) before being stored in SQLite. The encryption key lives in `.env` and is never committed.
- **CSRF protection** — All POST endpoints are protected by Django's CSRF middleware. The JS reads the `csrftoken` cookie and sends it as the `X-CSRFToken` header.
- **Local use only** — `ALLOWED_HOSTS` is restricted to `localhost` and `127.0.0.1`. This app is intended as a local developer tool, not a production service. Do not expose it to the public internet without adding authentication.

---

## Development

**Run checks:**
```bash
python manage.py check
```

**Verify credentials are encrypted in the database:**
```bash
sqlite3 db.sqlite3 "SELECT account_sid, from_number, auth_token_encrypted FROM sms_twilioconfig;"
```
The `auth_token_encrypted` column should contain Fernet ciphertext beginning with `gAAAAA` — never your raw token.

**Reset saved credentials:**
```bash
sqlite3 db.sqlite3 "DELETE FROM sms_twilioconfig;"
```

---

## License

MIT
