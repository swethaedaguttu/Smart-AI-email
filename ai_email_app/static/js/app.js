/* ═══════════════════════════════════════════════════════════════════════════
   MailCraft AI — app.js
   Handles: generate-email, send-email, copy, char-count, toast system
   ═══════════════════════════════════════════════════════════════════════════ */

/* ── DOM refs ────────────────────────────────────────────────────────────── */
const recipientInput  = document.getElementById('recipient');
const rawMessageInput = document.getElementById('raw-message');
const charCountEl     = document.getElementById('char-count');
const btnGenerate     = document.getElementById('btn-generate');
const btnSend         = document.getElementById('btn-send');
const btnCopy         = document.getElementById('btn-copy');
const emptyState      = document.getElementById('empty-state');
const resultArea      = document.getElementById('result-area');
const emailOutput     = document.getElementById('email-output');
const emailSubject    = document.getElementById('email-subject');
const sourceBadge     = document.getElementById('source-badge');
const toastEl         = document.getElementById('toast');

let toastTimer = null;

/* ── Toast notification ──────────────────────────────────────────────────── */
function showToast(message, type = 'info', duration = 4000) {
  toastEl.textContent = message;
  toastEl.className   = `toast ${type}`;
  // Force reflow so animation re-triggers
  void toastEl.offsetWidth;
  toastEl.classList.add('show');

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.classList.remove('show');
  }, duration);
}

/* ── Button loading state helpers ───────────────────────────────────────── */
function setLoading(btn, state) {
  const label  = btn.querySelector('.btn-label');
  const loader = btn.querySelector('.btn-loader');
  const icon   = btn.querySelector('.btn-icon');

  btn.disabled = state;
  if (label)  label.hidden  = state;
  if (loader) loader.hidden = !state;
  if (icon)   icon.hidden   = state;
}

/* ── Character counter ──────────────────────────────────────────────────── */
rawMessageInput.addEventListener('input', () => {
  const len = rawMessageInput.value.length;
  charCountEl.textContent = len;
  charCountEl.parentElement.classList.toggle('warn', len > 1800);
});

/* ── GENERATE EMAIL ──────────────────────────────────────────────────────── */
btnGenerate.addEventListener('click', async () => {
  const raw = rawMessageInput.value.trim();

  if (!raw) {
    showToast('Please write your rough message first.', 'error');
    rawMessageInput.focus();
    return;
  }
  if (raw.length > 2000) {
    showToast('Message is too long. Keep it under 2000 characters.', 'error');
    return;
  }

  setLoading(btnGenerate, true);

  try {
    const response = await fetch('/generate-email/', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ raw_message: raw }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || `Server error: ${response.status}`);
    }

    // Populate output
    emailOutput.value  = data.email_text;
    emailSubject.value = data.subject;

    // Update AI/template badge
    const isAI = data.source === 'ai';
    sourceBadge.textContent = isAI ? '✦ AI Generated' : '⬡ Smart Template';
    sourceBadge.className   = `source-badge ${isAI ? 'ai' : 'template'}`;

    // Show result panel
    emptyState.hidden  = true;
    resultArea.hidden  = false;

    showToast(
      isAI
        ? '✦ Email generated using Hugging Face AI!'
        : '⬡ Email generated using Smart Template (add HF API key for AI).',
      isAI ? 'success' : 'info'
    );
  } catch (err) {
    showToast(`Generation failed: ${err.message}`, 'error', 6000);
  } finally {
    setLoading(btnGenerate, false);
  }
});

/* ── SEND EMAIL ──────────────────────────────────────────────────────────── */
btnSend.addEventListener('click', async () => {
  const recipient = recipientInput.value.trim();
  const body      = emailOutput.value.trim();
  const subject   = emailSubject.value.trim() || 'Email from MailCraft AI';

  if (!recipient) {
    showToast('Please enter a recipient email address.', 'error');
    recipientInput.focus();
    return;
  }
  if (!isValidEmail(recipient)) {
    showToast('Please enter a valid email address.', 'error');
    recipientInput.focus();
    return;
  }
  if (!body) {
    showToast('Generate an email first before sending.', 'error');
    return;
  }

  // Confirm before sending
  const confirmed = confirm(
    `Send this email to:\n${recipient}\n\nSubject: ${subject}\n\nContinue?`
  );
  if (!confirmed) return;

  setLoading(btnSend, true);

  try {
    const response = await fetch('/send-email/', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({
        recipient_email: recipient,
        subject:         subject,
        email_text:      body,
      }),
    });

    const data = await response.json();

    if (data.success) {
      showToast(`✓ ${data.message}`, 'success', 5000);
    } else {
      showToast(`Send failed: ${data.message}`, 'error', 8000);
    }
  } catch (err) {
    showToast(`Network error: ${err.message}`, 'error', 6000);
  } finally {
    setLoading(btnSend, false);
  }
});

/* ── COPY TO CLIPBOARD ──────────────────────────────────────────────────── */
btnCopy.addEventListener('click', async () => {
  const text = emailOutput.value.trim();
  if (!text) return;

  try {
    await navigator.clipboard.writeText(text);
    const orig = btnCopy.innerHTML;
    btnCopy.innerHTML = '<span>✓</span> Copied!';
    btnCopy.style.color = '#3ecf8e';
    setTimeout(() => {
      btnCopy.innerHTML = orig;
      btnCopy.style.color = '';
    }, 2000);
  } catch {
    // Fallback for older browsers
    emailOutput.select();
    document.execCommand('copy');
    showToast('Copied to clipboard!', 'info');
  }
});

/* ── Keyboard shortcut: Ctrl+Enter to generate ──────────────────────────── */
rawMessageInput.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault();
    btnGenerate.click();
  }
});

/* ── Email validation helper ────────────────────────────────────────────── */
function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

/* ── Live email validation feedback ────────────────────────────────────── */
recipientInput.addEventListener('blur', () => {
  const val = recipientInput.value.trim();
  if (val && !isValidEmail(val)) {
    recipientInput.style.borderColor = 'var(--error)';
  } else {
    recipientInput.style.borderColor = '';
  }
});
recipientInput.addEventListener('focus', () => {
  recipientInput.style.borderColor = '';
});
