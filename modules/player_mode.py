"""Player Mode: simple Spanish screens. Players tap answers and never type.

If staff have a phrase open, it appears here as the question, and the answers
change to fit it.
"""

from html import escape

import streamlit as st

from components.answer_panel import show_player_answers
from components.header import show_header
from components.response_buttons import show_answer_buttons
from components.styling import show_page_intro, show_safety_notice
from modules.phrase_manager import load_phrases
from modules.player_responses import (
    PAIN_LEVELS,
    AnswerChoices,
    get_answers,
    has_answers,
    load_answer_choices,
    new_answers,
    responses_for,
    toggle_body_part,
)
from modules.validation import PhraseFileError

# phrases.csv "answer_with" value -> the tab the player sees
TABS = {"": "Respuestas", "pain": "Dolor", "body": "Cuerpo"}


def _set_answer(kind: str, value) -> None:
    get_answers(st.session_state)[kind] = value


def _clear_answers() -> None:
    question = get_answers(st.session_state)["question"]
    st.session_state["answers"] = new_answers(question)


def _current_question():
    """Return the phrase staff have open, or None."""
    open_id = st.session_state.get("open_phrase")
    if not open_id:
        return None
    phrases, _ = load_phrases()
    match = phrases[phrases["phrase_id"] == open_id]
    return None if match.empty else match.iloc[0]


def _start_question(question) -> None:
    """Clear old answers and pick the right tab when the question changes."""
    question_id = None if question is None else question["phrase_id"]
    if get_answers(st.session_state)["question"] != question_id:
        st.session_state["answers"] = new_answers(question_id)
        st.session_state.pop("answer_tab", None)
    if "answer_tab" not in st.session_state:
        answer_with = "" if question is None else question["answer_with"]
        st.session_state["answer_tab"] = TABS[answer_with]


def _show_word_answers(answers: dict, choices: AnswerChoices, question) -> None:
    def show(name: str, responses) -> None:
        show_answer_buttons(
            name,
            responses["spanish"].str.rstrip(".").items(),
            [answers["response"]],
            lambda value: _set_answer("response", value),
        )

    show("basic", responses_for(choices, "basic"))
    if question is not None:
        specific = responses_for(choices, "situation", question["situation"])
        if not specific.empty:
            show("situation", specific)
    st.html('<h2 class="answer-heading">Más respuestas</h2>')
    show("common", responses_for(choices, "common"))


def _show_tab_intro(kind: str, question, title: str, text: str) -> None:
    """Explain a tab. Skip the title if staff already asked that question."""
    if question is None or question["answer_with"] != kind:
        st.html(f'<h2 class="answer-heading">{title}</h2>')
    st.html(f'<p class="page-text">{text}</p>')


def _show_pain_scale(answers: dict, question) -> None:
    _show_tab_intro(
        "pain", question, "¿Cuánto te duele?", "0 es sin dolor. 10 es el peor dolor."
    )
    show_answer_buttons(
        "pain",
        [(level, str(level)) for level in PAIN_LEVELS],
        [answers["pain"]],
        lambda value: _set_answer("pain", value),
    )


def _show_body_parts(answers: dict, choices: AnswerChoices, question) -> None:
    _show_tab_intro(
        "body", question, "¿Dónde te duele?", "Puedes tocar más de una parte."
    )
    sections = choices.body_parts.groupby("section", sort=False)
    for number, (section, parts) in enumerate(sections):
        st.html(f'<h3 class="answer-subheading">{escape(section)}</h3>')
        show_answer_buttons(
            f"body{number}",
            parts["spanish"].items(),
            answers["body"],
            lambda value: toggle_body_part(get_answers(st.session_state), value),
        )


def render(home_page, staff_page) -> None:
    show_header(
        "player", "Modo Jugador", {"Inicio": home_page, "Staff Mode": staff_page}
    )
    try:
        choices = load_answer_choices()
        question = _current_question()
    except PhraseFileError as error:
        st.error(f"The player answers could not be loaded. {error}")
        return

    _start_question(question)
    answers = get_answers(st.session_state)

    if question is None:
        show_page_intro("¿Qué quieres decir?", "Toca una respuesta.")
    else:
        show_page_intro(escape(question["spanish"]), "Toca una respuesta.")

    tab = st.segmented_control(
        "Tipo de respuesta",
        list(TABS.values()),
        key="answer_tab",
        required=True,
        label_visibility="collapsed",
        width="stretch",
        persist_state="session",
    )
    if tab == TABS["pain"]:
        _show_pain_scale(answers, question)
    elif tab == TABS["body"]:
        _show_body_parts(answers, choices, question)
    else:
        _show_word_answers(answers, choices, question)
    show_safety_notice("es")

    if has_answers(answers):
        # st.bottom stays on screen, so the answer is visible without scrolling.
        with st.bottom, st.container(key="player-panel"):
            show_player_answers(answers, choices)
            with st.container(
                key="panel-actions", horizontal=True, vertical_alignment="center"
            ):
                st.button("Borrar", on_click=_clear_answers)
                st.page_link(staff_page, label="Back to Staff Mode")
