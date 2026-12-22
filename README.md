<img src="assets/logo.png" alt="Dugout Bridge logo" width="96">

# Dugout Bridge

A bilingual English and Spanish communication app for baseball staff and
Spanish-speaking players.

> Dugout Bridge supports basic communication and does not replace qualified
> interpreters or medical professionals.

**Status:** Stage 6 of 8, AI translation. Staff can find and show a phrase, the
player can answer by tapping, and AI can translate other messages. Every library
translation is awaiting human review.

## How it works

Staff and player share one phone or tablet.

1. In Staff Mode, find a phrase and show the large Spanish text to the player.
2. Tap **Open player answers** and hand over the device.
3. The player taps words, a pain level from 0 to 10, or body parts.
4. The English meaning appears straight away, and again in Staff Mode.

Answers are kept only while the app is open in that browser tab. They are never
saved to a file.

## Run it locally

You need Python 3.11 or newer and Git.

```bash
git clone https://github.com/amistry30/Baseball-Translation.git
cd Baseball-Translation
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Then, on any system:

```bash
python -m pip install -r requirements-dev.txt
streamlit run app.py
```

The app opens at http://localhost:8501. Press Ctrl+C in the terminal to stop it.

## Turn on AI translation (optional, free)

Everything else works without this.

1. Create a free key at [console.groq.com/keys](https://console.groq.com/keys). No
   payment card is needed.
2. Copy `.env.example` to a new file named `.env`.
3. Put the key after `AI_API_KEY=`, save, and restart the app.

Never commit `.env` or share the key. Git already ignores the file.

**Limits.** In December 2026, Groq's
[free plan](https://console.groq.com/docs/rate-limits) allowed 10 requests a minute
and 100 a day for the default model. Everyone using the app shares that allowance,
and Groq can change it.

**Privacy.** Messages are sent to Groq. Its
[data page](https://console.groq.com/docs/your-data) says it does not keep them by
default, but may log them for up to 30 days to investigate errors or abuse. You can
turn that off in Groq's Data Controls. Its
[terms](https://console.groq.com/docs/legal/services-agreement) do not allow
protected health information without a separate agreement, so never enter names or a
player's private health details.

**Safeguards.** Every AI translation is labelled "AI Generated – Unverified" and
never enters the phrase library. Messages that look medical are held on the device
until staff confirm, and library phrases are offered first. The medical check looks
for common words and can miss some.

**Other providers.** `AI_BASE_URL` and `AI_MODEL` in `.env` switch to another service
that supports OpenAI's API and structured outputs, including OpenAI itself.

## Run the tests

```bash
python -m pytest
```

## Project structure

| Path | Purpose |
| --- | --- |
| `app.py` | Entry point that Streamlit runs |
| `modules/` | One file per screen, plus application logic from Stage 3 |
| `components/` | Reusable interface pieces, such as styling and buttons |
| `data/` | The phrase library, stored as CSV, and [how to edit it](data/README.md) |
| `tests/` | Automated tests |
| `assets/` | Logo and `styles.css` |
| `static/` | The Archivo font (SIL Open Font License) |
| `.streamlit/config.toml` | Theme colors, font, and server settings |
| `requirements.txt` | Packages needed to run the app |
| `requirements-dev.txt` | The same packages plus testing tools |
| `.env.example` | Template for the optional AI translation settings |
