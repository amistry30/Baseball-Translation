"""Do the screens start and show their essential content?"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from components.phrase_card import status_badge

APP_PATH = Path(__file__).parent.parent / "app.py"


def page_html(app: AppTest) -> str:
    """Join all the HTML blocks on the page."""
    return " ".join(block.proto.body for block in app.get("html"))


def player_page():
    import streamlit as st

    from modules import player_mode

    page = st.Page(lambda: None, title="Other", url_path="other")
    st.navigation([page], position="hidden")
    player_mode.render(page, page)


def staff_page():
    import streamlit as st

    from modules import staff_mode

    page = st.Page(lambda: None, title="Other", url_path="other")
    st.navigation([page], position="hidden")
    staff_mode.render(page, page)


def test_home_offers_both_modes_and_shows_safety_notice():
    app = AppTest.from_file(str(APP_PATH)).run()

    assert not app.exception
    html = page_html(app)
    assert "Staff Mode" in html
    assert "Modo Jugador" in html
    assert "does not replace qualified interpreters" in html


def test_staff_example_is_labelled_pending():
    app = AppTest.from_function(staff_page).run()

    assert not app.exception
    html = page_html(app)
    assert "¿Estás listo?" in html
    assert "Pending Review" in html
    assert "Human Verified" not in html


def test_player_answer_is_confirmed_and_can_be_changed():
    app = AppTest.from_function(player_page).run()
    assert not app.exception
    assert "Tu respuesta" not in page_html(app)

    app.button(key="basic_response-Un poco").click().run()
    assert "Tu respuesta: Un poco" in page_html(app)

    app.button(key="basic_response-No").click().run()
    assert "Tu respuesta: No<" in page_html(app)


@pytest.mark.parametrize("status", ["", "Verified", "something-else"])
def test_unknown_status_is_never_shown_as_verified(status):
    assert "Pending Review" in status_badge(status)
