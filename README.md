<img src="assets/logo.png" alt="Dugout Bridge logo" width="96">

# Dugout Bridge

A bilingual English and Spanish communication app for baseball staff and
Spanish-speaking players.

> Dugout Bridge supports basic communication and does not replace qualified
> interpreters or medical professionals.

**Status:** Stage 5 of 8, Player Mode. Staff can find and show a phrase, and the
player can answer by tapping. Every translation is awaiting human review. AI
translation is not built yet.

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
| `.env.example` | Template for the optional OpenAI key |
