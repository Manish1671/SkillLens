"""Outgoing email: a few plain messages, sent through Brevo's web API or SMTP.

Many free hosts block SMTP ports, so the web API is tried first when a key is set.
"""

import logging
import smtplib
from dataclasses import dataclass
from datetime import timedelta
from email.message import EmailMessage
from email.utils import parseaddr
from html import escape

import httpx
from app.core.config import settings
from app.core.security import create_link_token
from app.models.user import User

logger = logging.getLogger(__name__)

RESET, VERIFY, UNSUBSCRIBE = "reset", "verify", "unsubscribe"
RESET_LIFETIME = timedelta(hours=1)
VERIFY_LIFETIME = timedelta(days=3)
UNSUBSCRIBE_LIFETIME = timedelta(days=90)
BREVO_URL = "https://api.brevo.com/v3/smtp/email"
TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class Message:
    to: str
    subject: str
    lines: list[str]
    button: str
    link: str
    footer: str = "If you did not ask for this, you can ignore it."
    unsubscribe: str = ""

    @property
    def text(self) -> str:
        parts = [*self.lines, f"{self.button}: {self.link}", self.footer]
        if self.unsubscribe:
            parts.append(f"Stop these emails: {self.unsubscribe}")
        return "\n\n".join(parts)

    @property
    def html(self) -> str:
        body = "".join(
            f'<p style="margin:0 0 14px;white-space:pre-line">{escape(line)}</p>'
            for line in self.lines
        )
        stop = (
            f' <a href="{escape(self.unsubscribe)}" style="color:#5b6472">Stop these emails</a>'
            if self.unsubscribe
            else ""
        )
        return (
            '<div style="font:16px/1.55 system-ui,sans-serif;color:#14181f;max-width:520px;'
            f'margin:0 auto;padding:24px">{body}'
            f'<p style="margin:22px 0"><a href="{escape(self.link)}" style="background:#14181f;'
            "color:#fff;padding:11px 18px;border-radius:8px;text-decoration:none;"
            f'font-weight:600">{escape(self.button)}</a></p>'
            f'<p style="font-size:13px;color:#5b6472">{escape(self.footer)}{stop}</p></div>'
        )


def _link(path: str, token: str) -> str:
    """The token goes after the #, so it never reaches a server log or another site."""
    return f"{settings.site_url}{path}#{token}"


def reset_message(user: User) -> Message:
    token = create_link_token(user.id, RESET, RESET_LIFETIME, user.password_hash)
    return Message(
        to=user.email,
        subject="Reset your SkillLens password",
        lines=[f"Hi {user.display_name},", "Use this link to choose a new password."],
        button="Choose a new password",
        link=_link("/reset", token),
        footer="It works once, for one hour. If you did not ask for this, you can ignore it.",
    )


def verify_message(user: User) -> Message:
    token = create_link_token(user.id, VERIFY, VERIFY_LIFETIME, user.email)
    return Message(
        to=user.email,
        subject="Confirm your email for SkillLens",
        lines=[
            f"Hi {user.display_name},",
            "Confirm this address so you can reset your password and get weekly reports.",
        ],
        button="Confirm email",
        link=_link("/verify", token),
    )


def unsubscribe_link(user: User) -> str:
    token = create_link_token(user.id, UNSUBSCRIBE, UNSUBSCRIBE_LIFETIME, user.email)
    return _link("/unsubscribe", token)


def send_email(message: Message) -> bool:
    """True if it was handed over. Addresses are never written to the log."""
    try:
        if settings.brevo_api_key:
            _send_brevo(message)
        else:
            _send_smtp(message)
    except (httpx.HTTPError, smtplib.SMTPException, OSError) as error:
        logger.error("email_failed kind=%s", type(error).__name__)
        return False
    return True


def _send_brevo(message: Message) -> None:
    name, address = parseaddr(settings.email_from)
    response = httpx.post(
        BREVO_URL,
        headers={"api-key": settings.brevo_api_key},
        json={
            "sender": {"name": name or "SkillLens", "email": address},
            "to": [{"email": message.to}],
            "subject": message.subject,
            "textContent": message.text,
            "htmlContent": message.html,
        },
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()


def _send_smtp(message: Message) -> None:
    mail = EmailMessage()
    mail["From"], mail["To"], mail["Subject"] = settings.email_from, message.to, message.subject
    mail.set_content(message.text)
    mail.add_alternative(message.html, subtype="html")
    secure = settings.smtp_port == 465
    connect = smtplib.SMTP_SSL if secure else smtplib.SMTP
    with connect(settings.smtp_host, settings.smtp_port, timeout=TIMEOUT_SECONDS) as server:
        if settings.smtp_username:
            if not secure:
                server.starttls()
            server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(mail)
