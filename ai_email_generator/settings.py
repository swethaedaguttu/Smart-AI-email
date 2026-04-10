"""
Django settings for AI Email Generator & Sender
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file() -> None:
    """Load key=value pairs from the project .env file."""
    env_path = BASE_DIR / '.env'
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue

        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_env_file()

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-change-this-in-production-abc123xyz')

DEBUG = os.getenv('DEBUG', 'True').lower() in {'1', 'true', 'yes', 'on'}

ALLOWED_HOSTS = [
    host.strip() for host in os.getenv('ALLOWED_HOSTS', '*').split(',') if host.strip()
]

INSTALLED_APPS = [
    'django.contrib.staticfiles',
    'ai_email_app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# WhiteNoise is used for production static file serving.
# If it's not installed (e.g., running outside venv), don't crash locally.
try:
    import whitenoise  # noqa: F401
except Exception:
    whitenoise = None
else:
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

ROOT_URLCONF = 'ai_email_generator.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
            ],
        },
    },
]

WSGI_APPLICATION = 'ai_email_generator.wsgi.application'

# ─────────────────────────────────────────────────────────────────────────────
# 📧 EMAIL CONFIGURATION — Gmail SMTP
# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Enable 2-Factor Authentication on your Gmail account
# STEP 2: Go to Google Account → Security → App Passwords
# STEP 3: Generate an App Password (select "Mail" and your device)
# STEP 4: Paste the 16-character App Password below (NOT your Gmail password)
# ─────────────────────────────────────────────────────────────────────────────

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')

# ─────────────────────────────────────────────────────────────────────────────
# 🤖 HUGGING FACE API KEY (Free Tier)
# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Sign up free at https://huggingface.co
# STEP 2: Go to Settings → Access Tokens → New Token (read permission)
# STEP 3: Paste it below
# ─────────────────────────────────────────────────────────────────────────────

HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY', 'hf_your_token_here')

# Static files
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

if whitenoise is not None:
    # Serve static files in production without needing a separate server.
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
