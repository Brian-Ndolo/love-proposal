"""Centralised configuration and personalisation for The Proposal."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STATIC_AUDIO_DIR = BASE_DIR / "static" / "audio"


def _parse_bool(value: str | None, default: bool = False) -> bool:
    """Safely parse boolean environment variable values."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _normalise_recipient_name(raw_name: str | None) -> str:
    """Guarantee the recipient name is always stripped and uppercase."""
    cleaned = (raw_name or "NOSH").strip().upper()
    return cleaned or "NOSH"


def _resolve_music_filename(raw_filename: str | None) -> str:
    """Return a safe audio filename inside static/audio, or empty string."""
    if not raw_filename:
        return ""
    candidate = raw_filename.strip()
    if not candidate or "/" in candidate or "\\" in candidate or ".." in candidate:
        return ""
    allowed_ext = {".mp3", ".ogg", ".wav", ".m4a"}
    if Path(candidate).suffix.lower() not in allowed_ext:
        return ""
    resolved = (STATIC_AUDIO_DIR / candidate).resolve()
    try:
        resolved.relative_to(STATIC_AUDIO_DIR.resolve())
    except ValueError:
        return ""
    return candidate if resolved.is_file() else ""


class Config:
    """Default production-safe configuration.

    All personal copy for NOSH is centralised below so updating the message
    requires editing only this file.
    """

    # Core Flask settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    DEBUG: bool = _parse_bool(os.getenv("FLASK_DEBUG"), default=False)
    TESTING: bool = False
    SESSION_COOKIE_SECURE: bool = True
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"

    # Recipient identity (always displayed in uppercase)
    RECIPIENT_NAME: str = _normalise_recipient_name(os.getenv("RECIPIENT_NAME", "NOSH"))

    # Optional sender signature (leave empty if you prefer not to show one)
    SENDER_NAME: str = os.getenv("SENDER_NAME", "").strip()

    # Site branding & metadata
    APP_TITLE: str = "The Proposal"
    PAGE_DESCRIPTION: str = (
        f"A personalised digital gift created especially for {RECIPIENT_NAME}."
    )

    # Required personalised messages
    WELCOME_HEADING: str = f"Hey {RECIPIENT_NAME}! ❤️"
    WELCOME_SUBTITLE: str = (
        "I made a quiet little corner of the internet just for you. "
        "Whenever you're ready, tap below to open it."
    )
    WELCOME_CTA: str = "Open your surprise"

    # Emotional progression for the Personal Message Screen
    INTRO_HEADING: str = (
        f"{RECIPIENT_NAME}, there's something special I've been wanting to tell you..."
    )
    PERSONAL_MESSAGES: tuple[str, ...] = (
        f"Getting to know you has quietly become my favourite part of every day, {RECIPIENT_NAME}.",
        "Your smile makes ordinary moments feel lighter, warmer, and worth remembering.",
        "I admire your kindness, your laugh, and the effortless way you bring calm into my life.",
        "I don't want to keep wondering what 'us' could look like — I'd love to build it with you.",
    )
    CONTINUE_CTA: str = "There's one question I want to ask you"

    # Proposal question & button labels
    PROPOSAL_EYEBROW: str = f"Just for you, {RECIPIENT_NAME}"
    PROPOSAL_QUESTION: str = f"{RECIPIENT_NAME}, will you be my girlfriend? 🥹❤️"
    PROPOSAL_HINT: str = "Take all the time you need. Your honest answer means everything."
    YES_BUTTON_LABEL: str = "YES ❤️"
    NO_BUTTON_LABEL: str = "NO 🙈"

    # YES response & optional final love note
    YES_HEADING: str = (
        f"YAAAAAY {RECIPIENT_NAME}! 😍❤️ You've made my day! "
        "Here's to something beautiful together."
    )
    YES_FINAL_NOTE_TITLE: str = f"A little note for you, {RECIPIENT_NAME}"
    YES_FINAL_NOTE: str = (
        "Thank you for saying yes to this new chapter with me. "
        "I promise to show up with care, laughter, patience, and lots of good memories ahead."
    )

    # NO response (warm, gentle, respectful)
    NO_HEADING: str = (
        f"That's okay, {RECIPIENT_NAME}. ❤️ Thank you for being honest. "
        "I respect your feelings."
    )
    NO_SUPPORT_NOTE: str = (
        "No pressure, no awkwardness — only genuine gratitude for your time "
        "and honesty. You'll always have my respect."
    )

    # Experience controls
    RESTART_LABEL: str = "Replay from the beginning"
    HOME_LABEL: str = "Back to welcome"

    # Optional background music: place an audio file in static/audio/ and set
    # MUSIC_FILENAME (e.g. "our-song.mp3"). When empty, a gentle optional
    # Web Audio melody can be played manually (never autoplays).
    MUSIC_FILENAME: str = _resolve_music_filename(os.getenv("MUSIC_FILENAME", ""))
    MUSIC_LABEL: str = "Gentle melody"


class DevelopmentConfig(Config):
    """Local development configuration."""

    DEBUG: bool = True
    SESSION_COOKIE_SECURE: bool = False


class TestingConfig(Config):
    """Isolated configuration used by Pytest."""

    TESTING: bool = True
    DEBUG: bool = False
    SESSION_COOKIE_SECURE: bool = False
