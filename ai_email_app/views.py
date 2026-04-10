"""
views.py — AI Email Generator & Sender
Handles:
  • / ................. index page
  • /generate-email/ .. AI-powered email generation (HF API → smart fallback)
  • /send-email/ ....... Gmail SMTP sender
"""

import json
import re
import textwrap
import requests
import smtplib

from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


# ─────────────────────────────────────────────────────────────────────────────
# HELPER — detect tone keywords
# ─────────────────────────────────────────────────────────────────────────────

def _detect_tone(text: str) -> str:
    """Return 'formal', 'friendly', or 'urgent' based on keywords."""
    text_lower = text.lower()
    urgent_words = ['urgent', 'asap', 'immediately', 'deadline', 'critical', 'emergency']
    friendly_words = ['thanks', 'thank you', 'appreciate', 'kindly', 'please', 'hello', 'hi']
    if any(w in text_lower for w in urgent_words):
        return 'urgent'
    if any(w in text_lower for w in friendly_words):
        return 'friendly'
    return 'formal'


def _extract_subject(text: str) -> str:
    """Best-effort subject line from the raw message."""
    # Take the first sentence or first 60 chars, with light cleanup for "tell/ask John ..."
    first_sentence = re.split(r'[.!?\n]', text.strip())[0].strip()
    first_sentence = re.sub(
        r'^(?:please\s+)?(?:tell|ask|remind|inform|message|email)\s+\w+\s+',
        '',
        first_sentence,
        flags=re.IGNORECASE,
    ).strip()
    if len(first_sentence) > 60:
        first_sentence = first_sentence[:57] + '...'
    return first_sentence.capitalize()


# ─────────────────────────────────────────────────────────────────────────────
# OPTION A — Hugging Face Inference API (Free)
# ─────────────────────────────────────────────────────────────────────────────

HF_API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-base"

def _call_huggingface(raw_message: str) -> str | None:
    """
    Calls HuggingFace free inference API.
    Returns the generated text or None on failure.
    """
    api_key = getattr(settings, 'HUGGINGFACE_API_KEY', '')
    if not api_key or api_key == 'hf_your_token_here':
        return None  # No key configured → fall back

    prompt = (
        "Convert the following rough message into a polished, professional email. "
        "Include a proper greeting, clear body paragraphs, and a professional closing.\n\n"
        f"Rough message: {raw_message}\n\n"
        "Professional email:"
    )

    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 300,
            "temperature": 0.7,
            "do_sample": True,
        },
        "options": {"wait_for_model": True},
    }

    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()

        # HF returns a list of dicts
        if isinstance(result, list) and result:
            generated = result[0].get('generated_text', '')
            # Strip the original prompt echo if present
            if 'Professional email:' in generated:
                generated = generated.split('Professional email:', 1)[-1].strip()
            return generated if len(generated) > 20 else None
    except Exception:
        pass

    return None  # Anything goes wrong → fallback


# ─────────────────────────────────────────────────────────────────────────────
# OPTION B — Smart Template Fallback (always works, zero dependencies)
# ─────────────────────────────────────────────────────────────────────────────

_GREETINGS = {
    'formal':   'Dear Sir/Madam,',
    'friendly': 'Hello,',
    'urgent':   'Dear Sir/Madam,',
}

_CLOSINGS = {
    'formal':   'Yours sincerely,',
    'friendly': 'Best regards,',
    'urgent':   'Thank you for your prompt attention to this matter.\n\nUrgently yours,',
}

_INTROS = {
    'formal':   'I am writing to bring the following matter to your attention.',
    'friendly': 'I hope this message finds you well.',
    'urgent':   'I am writing to you on a matter that requires your immediate attention.',
}

_OUTROS = {
    'formal':   'Please do not hesitate to reach out should you require any further information.',
    'friendly': 'Please feel free to get in touch if you have any questions.',
    'urgent':   'I would appreciate your earliest possible response.',
}


def _smart_fallback(raw_message: str) -> str:
    """
    Build a professional email using smart templates.
    Cleans up the raw message, fixes capitalisation and punctuation,
    and wraps it in a proper email structure.
    """
    tone = _detect_tone(raw_message)

    text = raw_message.strip()

    # Best-effort recipient detection.
    # Handles: "tell John ...", "ask John ...", "remind John ...", otherwise "John ..."
    name = None
    m = re.match(r'^(?:please\s+)?(?:tell|ask|remind|inform|message|email)\s+([A-Za-z]{2,20})\b', text, flags=re.IGNORECASE)
    if m:
        name = m.group(1).capitalize()
        # Remove the command + name from the message so the email body reads naturally.
        text = re.sub(
            r'^(?:please\s+)?(?:tell|ask|remind|inform|message|email)\s+[A-Za-z]{2,20}\b[,:]?\s*',
            '',
            text,
            flags=re.IGNORECASE,
        ).strip()
    else:
        first_token = re.split(r'[\s,.;:!?()\[\]{}"“”\'`]+', text)[0]
        if first_token and first_token.isalpha() and 2 <= len(first_token) <= 20:
            lowered = first_token.lower()
            if lowered not in {'i', 'we', 'please', 'hi', 'hello', 'dear', 'hey', 'thanks', 'thank'}:
                name = first_token.capitalize()

    # Clean raw message
    cleaned = text
    # Capitalise first letter
    if cleaned:
        cleaned = cleaned[0].upper() + cleaned[1:]
    # Ensure ends with a period
    if cleaned and cleaned[-1] not in '.!?':
        cleaned += '.'
    # Wrap long lines
    body_lines = textwrap.fill(cleaned, width=80)

    greeting = f"Dear {name}," if name else _GREETINGS[tone]
    intro    = _INTROS[tone]
    outro    = _OUTROS[tone]
    closing  = _CLOSINGS[tone]

    email_text = (
        f"{greeting}\n\n"
        f"{intro}\n\n"
        f"{body_lines}\n\n"
        f"{outro}\n\n"
        f"{closing}\n"
        f"[Your Name]"
    )

    return email_text


# ─────────────────────────────────────────────────────────────────────────────
# VIEWS
# ─────────────────────────────────────────────────────────────────────────────

def index(request):
    """Render the main UI page."""
    return render(request, 'ai_email_app/index.html')


@csrf_exempt
@require_POST
def generate_email(request):
    """
    POST /generate-email/
    Body JSON: { "raw_message": "..." }
    Returns: { "email_text": "...", "subject": "...", "source": "ai|template" }
    """
    try:
        data = json.loads(request.body)
        raw_message = data.get('raw_message', '').strip()
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Invalid JSON body.'}, status=400)

    if not raw_message:
        return JsonResponse({'error': 'raw_message is required.'}, status=400)

    if len(raw_message) > 2000:
        return JsonResponse({'error': 'Message too long (max 2000 chars).'}, status=400)

    # Try AI first, fallback to template
    email_text = _call_huggingface(raw_message)
    source = 'ai'

    if not email_text:
        email_text = _smart_fallback(raw_message)
        source = 'template'

    subject = _extract_subject(raw_message)

    return JsonResponse({
        'email_text': email_text,
        'subject':    subject,
        'source':     source,
    })


@csrf_exempt
@require_POST
def send_email(request):
    """
    POST /send-email/
    Body JSON: {
        "recipient_email": "...",
        "subject":         "...",
        "email_text":      "..."
    }
    Returns: { "success": true, "message": "..." }
    """
    try:
        data = json.loads(request.body)
        recipient = data.get('recipient_email', '').strip()
        subject   = data.get('subject', 'No Subject').strip()
        body      = data.get('email_text', '').strip()
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'success': False, 'message': 'Invalid JSON body.'}, status=400)

    # Validate
    if not recipient:
        return JsonResponse({'success': False, 'message': 'Recipient email is required.'}, status=400)
    if not body:
        return JsonResponse({'success': False, 'message': 'Email body is empty.'}, status=400)
    if '@' not in recipient or '.' not in recipient.split('@')[-1]:
        return JsonResponse({'success': False, 'message': 'Invalid recipient email address.'}, status=400)

    # Check email config
    if settings.EMAIL_HOST_USER in ('your_gmail@gmail.com', ''):
        return JsonResponse({
            'success': False,
            'message': (
                'Email not configured. Open settings.py and set '
                'EMAIL_HOST_USER and EMAIL_HOST_PASSWORD.'
            )
        }, status=500)

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[recipient],
            fail_silently=False,
        )
        return JsonResponse({
            'success': True,
            'message': f'Email successfully sent to {recipient}!'
        })
    except smtplib.SMTPAuthenticationError:
        return JsonResponse({
            'success': False,
            'message': (
                'Gmail authentication failed. Make sure you are using an '
                'App Password (not your Gmail password). '
                'Go to Google Account → Security → App Passwords to create one.'
            )
        }, status=500)
    except smtplib.SMTPException as e:
        return JsonResponse({'success': False, 'message': f'SMTP error: {str(e)}'}, status=500)
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Unexpected error: {str(e)}'}, status=500)
