# Dugout Bridge

A bilingual English and Spanish communication app for baseball staff and
Spanish-speaking players.

> Dugout Bridge supports basic communication and does not replace qualified
> interpreters or medical professionals.

**Status:** Stage 1 of 8, project setup. The phrase library, Staff Mode, Player
Mode, and AI translation are not built yet.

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
| `modules/` | Application logic, such as phrase loading and search |
| `components/` | Reusable interface pieces, such as styling and buttons |
| `data/` | The phrase library, stored as CSV |
| `tests/` | Automated tests |
| `assets/` | Logo and images |
| `requirements.txt` | Packages needed to run the app |
| `requirements-dev.txt` | The same packages plus testing tools |
| `.env.example` | Template for the optional OpenAI key |
