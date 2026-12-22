<img src="assets/logo.png" alt="Dugout Bridge logo" width="96">

# Dugout Bridge

A bilingual English and Spanish communication app for baseball staff and
Spanish-speaking players.

> Dugout Bridge supports basic communication and does not replace qualified
> interpreters or medical professionals.

**Status:** Stage 3 of 8, phrase database. The phrase library is drafted, and every
translation is awaiting human review. Search, full player responses, and AI
translation are not built yet.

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
