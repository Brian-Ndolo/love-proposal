"""Pytest suite for The Proposal Flask application."""

from __future__ import annotations

import re

import pytest

from app import create_app
from config import Config, TestingConfig, _resolve_music_filename


@pytest.fixture()
def client():
    """Return a Flask test client using TestingConfig."""
    app = create_app(TestingConfig)
    with app.test_client() as test_client:
        yield test_client


def _assert_no_inline_assets(html: str) -> None:
    """Ensure templates contain no inline CSS or executable inline JS."""
    assert "<style" not in html.lower()
    assert not re.search(r'\sstyle\s*=', html, flags=re.IGNORECASE)
    assert not re.search(r'\son[a-z]+\s*=', html, flags=re.IGNORECASE)
    # Any <script> tag must have a src attribute (no inline scripts)
    for match in re.finditer(r"<script\b([^>]*)>", html, flags=re.IGNORECASE):
        attrs = match.group(1)
        assert re.search(r'\bsrc\s*=', attrs, flags=re.IGNORECASE), (
            f"Found inline <script> tag: {match.group(0)}"
        )


def test_homepage_loads_with_nosh_greeting(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.content_type.startswith("text/html")

    html = response.get_data(as_text=True)
    assert "The Proposal" in html
    assert "Hey NOSH! ❤️" in html
    assert "/proposal" in html
    assert "static/css/style.css" in html
    assert "static/js/script.js" in html
    assert "static/images/heart.svg" in html
    _assert_no_inline_assets(html)


def test_proposal_page_renders_required_messages(client):
    response = client.get("/proposal")
    assert response.status_code == 200

    html = response.get_data(as_text=True)
    assert "NOSH, there&#39;s something special I&#39;ve been wanting to tell you..." in html or (
        "NOSH, there's something special I've been wanting to tell you..." in html
    )
    assert "NOSH, will you be my girlfriend? 🥹❤️" in html
    assert "YES ❤️" in html
    assert "NO 🙈" in html
    assert "YAAAAAY NOSH! 😍❤️ You" in html
    assert "Here&#39;s to something beautiful together." in html or (
        "Here's to something beautiful together." in html
    )
    assert "That&#39;s okay, NOSH. ❤️ Thank you for being honest." in html or (
        "That's okay, NOSH. ❤️ Thank you for being honest." in html
    )
    assert "I respect your feelings." in html

    for message in TestingConfig.PERSONAL_MESSAGES:
        escaped_check = message.replace("'", "&#39;")
        assert message in html or escaped_check in html

    _assert_no_inline_assets(html)


def test_recipient_name_is_normalised_uppercase():
    class LowercaseNameConfig(TestingConfig):
        RECIPIENT_NAME = "  nosh  "

    app = create_app(LowercaseNameConfig)
    assert app.config["RECIPIENT_NAME"] == "NOSH"
    with app.test_client() as test_client:
        html = test_client.get("/").get_data(as_text=True)
        assert "NOSH" in html
        assert "nosh" not in html.split("<title>")[1].split("</title>")[0]


def test_invalid_route_returns_custom_404(client):
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404

    html = response.get_data(as_text=True)
    assert "404" in html
    assert "This page drifted away" in html
    assert "NOSH" in html
    _assert_no_inline_assets(html)


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_security_headers_present(client):
    response = client.get("/")
    assert response.headers.get("X-Content-Type-Options") == "nosniff"
    assert response.headers.get("X-Frame-Options") == "DENY"
    assert response.headers.get("Referrer-Policy") == "no-referrer"
    csp = response.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in csp
    assert "style-src 'self'" in csp
    assert "script-src 'self'" in csp


def test_static_assets_are_served(client):
    for asset_path in (
        "/static/css/style.css",
        "/static/js/script.js",
        "/static/images/heart.svg",
    ):
        response = client.get(asset_path)
        assert response.status_code == 200, f"Asset failed: {asset_path}"
        assert len(response.data) > 0


def test_no_post_persistence_allowed(client):
    response = client.post("/proposal", data={"answer": "yes"})
    assert response.status_code == 405


def test_production_config_disables_debug():
    assert Config.DEBUG is False
    assert Config.RECIPIENT_NAME == "NOSH"


def test_music_filename_rejects_traversal_and_missing_files():
    assert _resolve_music_filename("") == ""
    assert _resolve_music_filename("../app.py") == ""
    assert _resolve_music_filename("sub/song.mp3") == ""
    assert _resolve_music_filename("song.exe") == ""
    assert _resolve_music_filename("nonexistent-song.mp3") == ""
