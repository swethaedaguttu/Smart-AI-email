# ✦ MailCraft AI — Email Generator & Sender
### Built with Django · Hugging Face · Gmail SMTP

A full-stack Django web app that turns rough notes into polished, professional
emails using a FREE AI model, then sends them via Gmail SMTP — all in one click.

---

## 📁 Project Structure

```
ai_email_project/
├── manage.py
├── requirements.txt
├── README.md
├── .env                         ← Local environment variables
│
├── ai_email_generator/          ← Django project config
│   ├── __init__.py
│   ├── settings.py              ← ⚙️  Loads config from .env
│   ├── urls.py
│   └── wsgi.py
│
└── ai_email_app/                ← Main application
    ├── __init__.py
    ├── views.py                 ← AI logic + email sending
    ├── urls.py
    ├── templates/
    │   └── ai_email_app/
    │       └── index.html       ← Main UI page
    └── static/
        ├── css/
        │   └── style.css        ← Styling
        └── js/
            └── app.js           ← JavaScript / Fetch API
```

---

## 🚀 Quick Start (Step-by-Step)

### Step 1 — Clone / Download the project

```bash
cd ai_email_project
```

### Step 2 — Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

---

## ⚙️ Step 4 — Configure `.env`

Create or update the `.env` file in the project root:

```env
SECRET_KEY=django-insecure-change-this-in-production-abc123xyz
DEBUG=True
ALLOWED_HOSTS=*

EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_16_char_app_password

HUGGINGFACE_API_KEY=hf_your_token_here
```

> `settings.py` now reads these values automatically from `.env`.

---

## 🤖 Step 5 — Set Up Hugging Face (Free AI)

1. Sign up free at **https://huggingface.co**
2. Go to **Settings → Access Tokens → New Token** (read permission is enough)
3. Copy the token (starts with `hf_...`)
4. Paste the token into `.env`:

```env
HUGGINGFACE_API_KEY=hf_your_token_here
```

> **No token?** No problem — the app automatically falls back to a smart
> template engine that still produces professional emails.

---

## 📧 Step 6 — Set Up Gmail SMTP

> **IMPORTANT**: Never use your actual Gmail password. Use an **App Password**.

**How to create a Gmail App Password:**

1. Go to your Google Account → **Security**
2. Enable **2-Step Verification** (required)
3. Search for **"App Passwords"** in the search bar
4. Select **Mail** as the app, then **Generate**
5. Copy the 16-character password (e.g. `abcd efgh ijkl mnop`)

**Paste your credentials into `.env`:**

```env
EMAIL_HOST_USER=your_actual_gmail@gmail.com
EMAIL_HOST_PASSWORD=abcd efgh ijkl mnop
```

---

## ▶️  Step 7 — Run the Server

```bash
python manage.py runserver
```

Open your browser and go to: **http://127.0.0.1:8000**

---

## 🔌 API Endpoints

| Method | Endpoint          | Description                   |
|--------|-------------------|-------------------------------|
| GET    | `/`               | Main UI page                  |
| POST   | `/generate-email/`| Generate professional email   |
| POST   | `/send-email/`    | Send email via Gmail SMTP     |

### POST /generate-email/

**Request body:**
```json
{
  "raw_message": "tell sarah the project deadline is moved to friday"
}
```

**Response:**
```json
{
  "email_text": "Dear Sir/Madam,\n\nI am writing to...",
  "subject":    "Tell sarah the project deadline is moved to friday",
  "source":     "template"
}
```
`source` is `"ai"` when HF API is used, `"template"` for smart fallback.

### POST /send-email/

**Request body:**
```json
{
  "recipient_email": "sarah@company.com",
  "subject":         "Project Deadline Update",
  "email_text":      "Dear Sarah,\n\n..."
}
```

**Response:**
```json
{
  "success": true,
  "message": "Email successfully sent to sarah@company.com!"
}
```

---

## 🧠 AI Logic (views.py)

```
User Input
    │
    ▼
Try Hugging Face API (google/flan-t5-base)
    │
    ├─ Success ──► Return AI-generated email  (source: "ai")
    │
    └─ Fail / No key ──► Smart Template Fallback  (source: "template")
                              │
                              ├─ Detect tone: formal / friendly / urgent
                              ├─ Add appropriate greeting
                              ├─ Wrap cleaned body text
                              └─ Add professional closing
```

---

## ⚠️  Troubleshooting

| Problem | Solution |
|---------|----------|
| `SMTPAuthenticationError` | Use App Password, NOT your Gmail password |
| Email not sending | Check `EMAIL_HOST_USER` matches the Gmail used for App Password |
| HF API returns nothing | Token may have expired — regenerate at huggingface.co |
| Static files not loading | Ensure `DEBUG=True` locally. For deployment run `python manage.py collectstatic` |
| `ModuleNotFoundError: django` | Activate your virtual environment first |
| Config not updating | Restart the Django server after editing `.env` |

---

## 🌐 Deployment Notes

- This project includes a `Procfile` for `gunicorn`.
- Static files are served via WhiteNoise.
- On the server, run:

```bash
python manage.py collectstatic --noinput
```

---

## 🎯 Features

- ✦ AI-powered email generation (Hugging Face free tier)
- ✦ Smart template fallback (works without API key)
- ✦ Tone detection (formal / friendly / urgent)
- ✦ Gmail SMTP sending
- ✦ Editable subject line
- ✦ Copy to clipboard
- ✦ Character counter
- ✦ Keyboard shortcut: Ctrl+Enter to generate
- ✦ Beautiful dark UI with responsive design
- ✦ Friendly error messages and toast notifications

---

## 📦 Tech Stack

- **Backend**: Django 4.2 (Python)
- **AI**: Hugging Face Inference API (`google/flan-t5-base`) — free
- **Email**: Django SMTP + Gmail App Password
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (no frameworks)
- **Fonts**: DM Serif Display, DM Sans, DM Mono (Google Fonts)

---

*Made with ♥ — 100% free to run*
