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


def open_staff_mode() -> AppTest:
    app = AppTest.from_function(staff_page).run()
    assert not app.exception
    return app


def result_buttons(app: AppTest) -> list:
    return [b for b in app.button if (b.key or "").startswith("result-")]


def result_labels(app: AppTest) -> str:
    return " ".join(button.label for button in result_buttons(app))


def test_staff_can_browse_a_category_and_open_a_phrase():
    app = open_staff_mode()
    app.button(key="tile-Pitching").click().run()
    assert "Throw strikes." in result_labels(app)

    first = result_buttons(app)[0]
    first.click().run()
    assert "phrase-card" in page_html(app)


def test_staff_search_opens_medical_phrase_with_warnings():
    app = open_staff_mode()
    app.text_input(key="query").set_value("elbow").run()
    first = result_buttons(app)[0]
    assert "elbow" in first.label

    first.click().run()
    html = page_html(app)
    assert "¿Te duele el codo?" in html
    assert "Pending Review" in html
    assert "not a diagnosis" in html

    next(b for b in app.button if b.label == "Back to phrases").click().run()
    assert app.text_input(key="query").value == "elbow"


def test_changing_category_clears_the_situation():
    app = open_staff_mode()
    app.button(key="tile-Pitching").click().run()
    app.pills(key="situation").set_value("Bullpen").run()
    assert "Throw strikes." not in result_labels(app)

    app.selectbox(key="category").set_value("Defense").run()
    assert not app.exception
    assert "Stay low." in result_labels(app)


def test_start_over_returns_to_the_categories():
    app = open_staff_mode()
    app.text_input(key="query").set_value("zzzz").run()
    assert result_labels(app) == ""

    next(b for b in app.button if b.label == "Start over").click().run()
    assert app.button(key="tile-Pitching")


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
