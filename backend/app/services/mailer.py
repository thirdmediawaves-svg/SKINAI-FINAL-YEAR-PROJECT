"""FR-03: send the password-reset email.

If SMTP is not configured (the usual case on the free deployment), nothing is sent. The reset
request is still recorded, and the administrator can copy the reset link from the admin
dashboard and pass it to the user. The API response never reveals whether an email exists.
"""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from ..config import SMTP_FROM, SMTP_HOST, SMTP_PASSWORD, SMTP_PORT, SMTP_USER


def smtp_enabled() -> bool:
    return bool(SMTP_HOST)


def send_reset_email(to_email: str, name: str, link: str) -> bool:
    """Return True when the mail was handed to the SMTP server."""
    if not smtp_enabled():
        return False
    msg = EmailMessage()
    msg["Subject"] = "SkinAI - reset your password"
    msg["From"] = SMTP_FROM
    msg["To"] = to_email
    msg.set_content(
        f"Hello {name},\n\nSomeone asked to reset the password of your SkinAI account.\n"
        f"Open this link within 2 hours to choose a new password:\n\n{link}\n\n"
        "If you did not ask for this, you can ignore this email; your password stays the same.\n\n"
        "SkinAI - AI-Powered Personalized Skincare Recommendation System"
    )
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as smtp:
            smtp.starttls()
            if SMTP_USER:
                smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(msg)
        return True
    except (smtplib.SMTPException, OSError):
        return False
