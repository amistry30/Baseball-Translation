"""Do the screens start and show their essential content?"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from components.phrase_card import status_badge
from modules.phrase_manager import load_phrases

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
    staff_mode.render(page, page, page)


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


def test_player_answer_shows_english_and_can_be_changed():
    app = AppTest.from_function(player_page).run()
    assert not app.exception
    assert "Respuesta registrada" not in page_html(app)

    app.button(key="basic-R003").click().run()
    html = page_html(app)
    assert "Respuesta registrada: Un poco." in html
    assert "Player says: &quot;A little.&quot;" in html

    app.button(key="basic-R002").click().run()
    html = page_html(app)
    assert "Player says: &quot;No.&quot;" in html
    assert "A little" not in html


def player_mode_for(phrase_english: str) -> AppTest:
    """Open Player Mode while staff have a phrase open."""
    phrases, _ = load_phrases()
    phrase_id = phrases.set_index("english").loc[phrase_english, "phrase_id"]
    app = AppTest.from_function(player_page)
    app.session_state["open_phrase"] = phrase_id
    app.run()
    assert not app.exception
    return app


def button_labels(app: AppTest) -> list[str]:
    return [button.label for button in app.button]


def test_answers_change_with_the_staff_question():
    labels = button_labels(player_mode_for("Does your elbow hurt?"))
    assert {"Sí", "No", "Un poco", "Me duele al lanzar"} <= set(labels)

    labels = button_labels(player_mode_for("Are you hungry?"))
    assert "Tengo hambre" in labels
    assert "Me duele al lanzar" not in labels


def test_pain_question_opens_the_pain_scale():
    app = player_mode_for("How much does it hurt, from zero to ten?")
    app.button(key="pain-7").click().run()
    html = page_html(app)
    assert "Player reports pain level: 7/10." in html
    assert "not a diagnosis" in html

    app.button(key="pain-0").click().run()
    assert "Player reports pain level: 0/10." in page_html(app)


def test_body_question_accepts_several_parts():
    app = player_mode_for("Where does it hurt?")
    for key in ("body1-B09", "body1-B08", "body1-B06"):
        app.button(key=key).click().run()
    assert "Player selects: Shoulder, Elbow, Forearm." in page_html(app)

    app.button(key="body1-B06").click().run()
    assert "Player selects: Elbow, Forearm." in page_html(app)


def test_a_new_question_clears_the_old_answer():
    app = player_mode_for("Where does it hurt?")
    app.button(key="body1-B08").click().run()
    assert "Elbow" in page_html(app)

    phrases, _ = load_phrases()
    new_id = phrases.set_index("english").loc["Are you hungry?", "phrase_id"]
    app.session_state["open_phrase"] = new_id
    app.run()
    assert "Elbow" not in page_html(app)
    assert "Tengo hambre" in button_labels(app)


def test_clear_button_removes_the_answer():
    app = player_mode_for("Are you ready?")
    app.button(key="basic-R001").click().run()
    next(b for b in app.button if b.label == "Borrar").click().run()
    assert "Respuesta registrada" not in page_html(app)


@pytest.mark.parametrize("status", ["", "Verified", "something-else"])
def test_unknown_status_is_never_shown_as_verified(status):
    assert "Pending Review" in status_badge(status)
