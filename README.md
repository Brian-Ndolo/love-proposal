# The Proposal ❤️

A private, personalised, responsive romantic proposal website dedicated to **NOSH**.

Built as a thoughtful digital gift with pure HTML5, CSS3, Vanilla JavaScript ES6+, and Python/Flask — with zero tracking, zero database storage, and zero unnecessary dependencies.

---

## Features

- **Welcome Screen (`/`)** — Romantic blush-and-lavender atmosphere, animated SVG heart illustration with soft pulsing halos, prominent uppercase **NOSH** greeting, and a gentle call to action.
- **Personal Message Reveal (`/proposal`)** — Gradual, emotionally paced message progression with accessible `aria-live` updates, a subtle *"Reveal all notes"* shortcut, and a continuation button.
- **Interactive Proposal** — Prominent question (`NOSH, will you be my girlfriend? 🥹❤️`) with two equally respected, touch-friendly buttons:
  - **YES ❤️** — Triggers a controlled, throttled floating-hearts celebration, displays the personalised YES message, and reveals a heartfelt final love note.
  - **NO 🙈** — Displays a gentle, respectful response with zero manipulation, dodging buttons, or guilt-tripping.
- **Optional Background Music** — Manual **Play/Pause** and **Mute/Unmute** controls with **no autoplay**. Uses a soft built-in Web Audio melody by default, or any custom audio file placed in `static/audio/`.
- **Restart & Replay** — Return to the beginning of the message reveal or replay the celebration safely (with animation cooldown protection).
- **Custom 404 Page** — Gentle branded not-found experience.
- **Accessible & Responsive** — Mobile-first layout for phones, tablets, and desktops, keyboard navigation, skip link, strict Content Security Policy (zero inline CSS/JS), and full `prefers-reduced-motion` support.
- **Privacy First** — No database, no cookies for tracking, no analytics, and no server-side logging of NOSH's answer. `POST` requests to `/proposal` are rejected (`405`).

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask, Jinja2 |
| Frontend | HTML5, CSS3, Vanilla JavaScript (ES6+) |
| Testing | Pytest |
| Production Server | Gunicorn (Linux / Render) |
| Hosting | Render (free web service tier) |

---

## Folder Structure

```text
love-proposal/
├── app.py                  # Flask app factory, routes, headers, 404 handler, WSGI `app`
├── config.py               # Environment config & centralised NOSH personalisation
├── requirements.txt        # Minimal Python dependencies
├── Procfile                # Render process definition (`gunicorn app:app`)
├── README.md               # Project documentation
├── .gitignore              # Python, venv, cache, and env exclusions
│
├── templates/
│   ├── base.html           # Shared layout, ambient hearts, music controls, footer
│   ├── index.html          # Welcome screen
│   ├── proposal.html       # Message reveal, proposal question, YES & NO states
│   └── 404.html            # Custom 404 page
│
├── static/
│   ├── css/
│   │   └── style.css       # Design tokens, animations, responsive rules, reduced-motion
│   ├── js/
│   │   └── script.js       # Reveal pacing, celebration hearts, audio controls, restart
│   ├── images/
│   │   └── heart.svg       # Vector favicon
│   └── audio/
│       └── .gitkeep        # Optional user-supplied audio file
│
└── tests/
    └── test_app.py         # Pytest suite
```

---

## Local Setup & Virtual Environment

### 1. Clone the repository (or open the project directory)

```powershell
cd love-proposal
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running Locally

> **Note:** Gunicorn is Unix-only and cannot run natively on Windows. Use Flask's built-in development server locally on Windows; Render runs `gunicorn app:app` on Linux.

**Windows (PowerShell):**
```powershell
$env:FLASK_ENV="development"
python app.py
```

**macOS / Linux:**
```bash
FLASK_ENV=development python3 app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Running Tests

Run the automated Pytest suite from the project root:

```bash
pytest -v
```

What is verified automatically:
- Homepage (`/`) and proposal page (`/proposal`) load with HTTP `200`.
- Exact **NOSH** spelling and uppercase normalisation.
- All required messages render correctly.
- Zero inline `<style>`, inline `style=""`, inline `<script>`, or inline `on*=` handlers.
- Custom `404` page for invalid routes.
- Health endpoint (`/health`) returns `{"status": "ok"}`.
- Security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Content-Security-Policy`).
- Static assets (`style.css`, `script.js`, `heart.svg`) are served cleanly.
- `POST /proposal` returns `405` (no server-side response tracking).
- Production `Config.DEBUG` defaults to `False`.
- Music filename validation blocks path traversal and missing files.

---

## Customising NOSH's Message

All personalisation is centralised in [`config.py`](config.py). You do not need to edit HTML templates or JavaScript to change the copy:

- `RECIPIENT_NAME` — Defaults to `"NOSH"` (always normalised to uppercase).
- `SENDER_NAME` — Optional signature displayed in the footer (empty by default).
- `WELCOME_HEADING`, `WELCOME_SUBTITLE`, `WELCOME_CTA` — Welcome screen text.
- `INTRO_HEADING`, `PERSONAL_MESSAGES`, `CONTINUE_CTA` — Message reveal screen lines.
- `PROPOSAL_QUESTION`, `PROPOSAL_HINT`, `YES_BUTTON_LABEL`, `NO_BUTTON_LABEL` — Main proposal screen.
- `YES_HEADING`, `YES_FINAL_NOTE_TITLE`, `YES_FINAL_NOTE` — YES celebration response and final love note.
- `NO_HEADING`, `NO_SUPPORT_NOTE` — Gentle, respectful NO response.

### Adding a Custom Song (Optional)

1. Place a royalty-free or personal audio file (`.mp3`, `.ogg`, `.wav`, or `.m4a`) inside `static/audio/`.
2. Set the environment variable `MUSIC_FILENAME=our-song.mp3` (locally or in Render's Environment settings).
3. If `MUSIC_FILENAME` is unset or missing, the site gracefully uses a soft, gentle Web Audio melody when the user clicks **Play music** — never autoplaying and never causing 404 errors.

---

## Deployment on Render

1. **Commit and push** the repository to your own GitHub repository.
2. Sign in to [Render](https://render.com) and click **New → Web Service**.
3. Connect your GitHub repository.
4. Configure the service:
   - **Environment / Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance Type:** Free
5. Optional environment variables in Render:
   - `FLASK_ENV=production`
   - `FLASK_DEBUG=false`
   - `SECRET_KEY=<generate-a-random-value>`
   - `RECIPIENT_NAME=NOSH`
   - `SENDER_NAME=<optional>`
   - `MUSIC_FILENAME=<optional filename in static/audio/>`
   - `PYTHON_VERSION=<optional pin, e.g. 3.13.2 if your Render region does not yet default to your local version>`
6. Click **Create Web Service**.
7. Once deployed, Render provides an HTTPS subdomain (`https://<service-name>.onrender.com`).

### Post-Deployment Verification Checklist
- Open the public `https://` URL and confirm the lock icon (valid TLS).
- Confirm `/health` returns `{"status": "ok"}`.
- Test on both a mobile phone and a desktop browser.
- Verify the **Welcome** CTA, gradual message reveal, **YES ❤️** celebration, **NO 🙈** respectful message, **Restart**, and **Play/Mute** audio controls.
- Check browser DevTools console for zero errors and zero missing assets.

---

## Known Limitations

- **Render Free-Tier Sleep:** Free web services spin down after ~15 minutes of inactivity. The first visit after sleep may take 30–60 seconds to wake up. (Tip: open the link yourself a minute before sharing it with NOSH so it loads instantly.)
- **No Response Persistence:** By design, NOSH's answer is never saved to a database or sent to the server — it stays purely private in her browser session.
- **Audio Browser Rules:** Mobile browsers strictly require a user tap before starting audio; playback is therefore manual only.
- **Gunicorn on Windows:** Gunicorn only runs on Unix/Linux environments such as Render.
