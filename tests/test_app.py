"""Smoke test: does the app start and show its essential content?"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).parent.parent / "app.py"


def test_app_starts_and_shows_safety_notice():
    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception
    assert app.title[0].value == "Dugout Bridge"
    assert "does not replace qualified interpreters" in app.info[0].value
