"""Shows a player's answers in English for staff."""

from html import escape

import streamlit as st

from components.phrase_card import status_badge
from modules.player_responses import (
    AnswerChoices,
    describe_in_english,
    describe_in_spanish,
    has_answers,
    is_health_answer,
    translation_status,
)


def _english_html(answers: dict, choices: AnswerChoices) -> str:
    lines = "".join(
        f'<p class="answer-english">{escape(line)}</p>'
        for line in describe_in_english(answers, choices)
    )
    status = translation_status(answers, choices)
    badge = status_badge(status) if status else ""
    note = "This is not a diagnosis." if is_health_answer(answers) else ""
    return f'{lines}<p class="answer-note">{badge} {note}</p>'


def show_staff_answers(answers: dict, choices: AnswerChoices) -> None:
    """Show the answers in Staff Mode, if there are any."""
    if has_answers(answers):
        st.html(f'<div class="answer-panel">{_english_html(answers, choices)}</div>')


def show_player_answers(answers: dict, choices: AnswerChoices) -> None:
    """Confirm the answers to the player and show staff the English."""
    spanish = " ".join(describe_in_spanish(answers, choices))
    st.html(
        '<div class="answer-panel" role="status">'
        f'<p class="answer-spanish" lang="es">Respuesta registrada: {escape(spanish)}</p>'
        f"{_english_html(answers, choices)}</div>"
    )
