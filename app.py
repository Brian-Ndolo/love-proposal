"""Flask application entry point for The Proposal."""

from __future__ import annotations

import os
from typing import Any

from flask import Flask, Response, render_template, url_for

from config import Config, DevelopmentConfig


def _build_proposal_context(app_config: dict[str, Any]) -> dict[str, Any]:
    """Build the shared Jinja2 personalisation context from Flask config."""
    recipient_name = str(app_config.get("RECIPIENT_NAME", "NOSH")).strip().upper() or "NOSH"
    music_filename = str(app_config.get("MUSIC_FILENAME", "")).strip()
    music_url = (
        url_for("static", filename=f"audio/{music_filename}") if music_filename else ""
    )

    return {
        "app_title": app_config.get("APP_TITLE", "The Proposal"),
        "page_description": app_config.get("PAGE_DESCRIPTION", ""),
        "recipient_name": recipient_name,
        "sender_name": app_config.get("SENDER_NAME", ""),
        "welcome_heading": app_config.get("WELCOME_HEADING", f"Hey {recipient_name}! ❤️"),
        "welcome_subtitle": app_config.get("WELCOME_SUBTITLE", ""),
        "welcome_cta": app_config.get("WELCOME_CTA", "Open your surprise"),
        "intro_heading": app_config.get(
            "INTRO_HEADING",
            f"{recipient_name}, there's something special I've been wanting to tell you...",
        ),
        "personal_messages": app_config.get("PERSONAL_MESSAGES", ()),
        "continue_cta": app_config.get("CONTINUE_CTA", "Continue"),
        "proposal_eyebrow": app_config.get("PROPOSAL_EYEBROW", f"Just for you, {recipient_name}"),
        "proposal_question": app_config.get(
            "PROPOSAL_QUESTION",
            f"{recipient_name}, will you be my girlfriend? 🥹❤️",
        ),
        "proposal_hint": app_config.get("PROPOSAL_HINT", ""),
        "yes_button_label": app_config.get("YES_BUTTON_LABEL", "YES ❤️"),
        "no_button_label": app_config.get("NO_BUTTON_LABEL", "NO 🙈"),
        "yes_heading": app_config.get(
            "YES_HEADING",
            f"YAAAAAY {recipient_name}! 😍❤️ You've made my day! "
            "Here's to something beautiful together.",
        ),
        "yes_final_note_title": app_config.get("YES_FINAL_NOTE_TITLE", ""),
        "yes_final_note": app_config.get("YES_FINAL_NOTE", ""),
        "no_heading": app_config.get(
            "NO_HEADING",
            f"That's okay, {recipient_name}. ❤️ Thank you for being honest. "
            "I respect your feelings.",
        ),
        "no_support_note": app_config.get("NO_SUPPORT_NOTE", ""),
        "restart_label": app_config.get("RESTART_LABEL", "Replay from the beginning"),
        "home_label": app_config.get("HOME_LABEL", "Back to welcome"),
        "music_url": music_url,
        "music_label": app_config.get("MUSIC_LABEL", "Gentle melody"),
    }


def _select_config_class() -> type[Config]:
    """Choose configuration class based on FLASK_ENV / FLASK_DEBUG."""
    env = os.getenv("FLASK_ENV", "production").strip().lower()
    if env == "development":
        return DevelopmentConfig
    return Config


def create_app(config_class: type[Config] | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    flask_app = Flask(__name__, template_folder="templates", static_folder="static")
    flask_app.config.from_object(config_class or _select_config_class())

    # Guarantee uppercase recipient invariant even when custom config overrides it.
    flask_app.config["RECIPIENT_NAME"] = (
        str(flask_app.config.get("RECIPIENT_NAME", "NOSH")).strip().upper() or "NOSH"
    )

    @flask_app.context_processor
    def inject_proposal_context() -> dict[str, Any]:
        return _build_proposal_context(flask_app.config)

    @flask_app.after_request
    def apply_security_headers(response: Response) -> Response:
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), interest-cohort=()",
        )
        response.headers.setdefault(
            "Content-Security-Policy",
            (
                "default-src 'self'; "
                "img-src 'self' data:; "
                "style-src 'self'; "
                "script-src 'self'; "
                "media-src 'self'; "
                "font-src 'self'; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "frame-ancestors 'none'; "
                "form-action 'self'"
            ),
        )
        return response

    @flask_app.route("/", methods=["GET"])
    def index() -> str:
        """Render the welcome screen."""
        return render_template("index.html", page_id="welcome")

    @flask_app.route("/proposal", methods=["GET"])
    def proposal() -> str:
        """Render the personal message reveal and proposal experience."""
        return render_template("proposal.html", page_id="proposal")

    @flask_app.route("/health", methods=["GET"])
    def health() -> tuple[dict[str, str], int]:
        """Lightweight health check endpoint for Render monitoring."""
        return {"status": "ok"}, 200

    @flask_app.errorhandler(404)
    def page_not_found(_error: Exception) -> tuple[str, int]:
        """Render a gentle, custom 404 page."""
        return render_template("404.html", page_id="not-found"), 404

    return flask_app


# Production WSGI entry point for `gunicorn app:app`
app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    host = os.getenv("HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=bool(app.config.get("DEBUG", False)))
