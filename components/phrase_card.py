"""The large phrase card that staff show to a player."""

from html import escape

import streamlit as st

# Status code -> (label, CSS class, what it means)
STATUSES = {
    "verified": ("Human Verified", "badge-verified", "Checked by a reviewer."),
    "ai": (
        "AI Generated – Unverified",
        "badge-ai",
        "Written by AI. No person has checked it.",
    ),
    "pending": (
        "Pending Review",
        "badge-pending",
        "No person has checked this translation yet.",
    ),
}

MEDICAL_NOTE = (
    "Medical phrase. An answer is not a diagnosis. For anything complex or urgent, "
    "get qualified medical staff and a professional interpreter."
)

# Slang register -> what staff see
REGISTER_LABELS = {
    "neutral": "Everyday word",
    "informal": "Informal",
    "potentially offensive": "Potentially offensive",
    "vulgar": "Vulgar",
}

# Long phrases and phrases with a long word use smaller text, to fit a phone.
LONG_PHRASE = 28
LONG_WORD = 10


def status_badge(status: str) -> str:
    """Return the badge HTML. An unknown status is shown as pending."""
    label, css_class, _ = STATUSES.get(status, STATUSES["pending"])
    return f'<span class="badge {css_class}">{label}</span>'


def _needs_smaller_text(spanish: str) -> bool:
    longest_word = max(len(word.strip("¿?¡!.,")) for word in spanish.split())
    return len(spanish) > LONG_PHRASE or longest_word >= LONG_WORD


def _slang_section(phrase) -> str:
    if not phrase["slang"]:
        return ""
    places = phrase["region"].replace(";", ",")
    caution = phrase["slang_register"] in ("potentially offensive", "vulgar")
    register = REGISTER_LABELS[phrase["slang_register"]]
    return (
        f'<div class="slang{" slang-caution" if caution else ""}">'
        f'<p class="slang-term" lang="es">{escape(phrase["slang"])}</p>'
        f'<p class="slang-place">{escape(places)}. {register}.</p>'
        f"<p>{escape(phrase['slang_explanation'])}</p></div>"
    )


def show_ai_card(result) -> None:
    """Show an AI translation, always labelled with its unverified status."""
    language = "es" if result.direction == "English to Spanish" else "en"
    parts = [
        f'<p class="phrase-spanish" lang="{language}">'
        f"{escape(result.translation)}</p>",
        f'<p class="phrase-english">{escape(result.original)}</p>',
    ]
    if result.pronunciation:
        parts.append(f'<p class="phrase-say">Say it: {escape(result.pronunciation)}</p>')
    parts.append(
        f'<p class="phrase-status">{status_badge(result.status)} '
        f"{STATUSES[result.status][2]}</p>"
    )
    if result.is_medical:
        parts.append(f'<p class="medical-note">{MEDICAL_NOTE}</p>')
    if result.alternative or result.notes:
        parts.append('<div class="slang">')
        if result.alternative:
            parts.append("<p>Another way to say it</p>")
            parts.append(
                f'<p class="slang-term" lang="{language}">{escape(result.alternative)}</p>'
            )
        if result.notes:
            parts.append(f"<p>{escape(result.notes)}</p>")
        parts.append("</div>")
    st.html(f'<div class="phrase-card phrase-card-ai">{"".join(parts)}</div>')


def show_phrase_card(phrase) -> None:
    """Show one phrase. It can be a dict or a row of the phrase library."""
    size = " phrase-long" if _needs_smaller_text(phrase["spanish"]) else ""
    meaning = STATUSES.get(phrase["verified"], STATUSES["pending"])[2]
    medical = (
        f'<p class="medical-note">{MEDICAL_NOTE}</p>' if phrase["is_medical"] else ""
    )
    # escape() stops characters such as < in the data being read as HTML.
    st.html(
        '<div class="phrase-card">'
        f'<p class="phrase-spanish{size}" lang="es">{escape(phrase["spanish"])}</p>'
        f'<p class="phrase-english">{escape(phrase["english"])}</p>'
        f'<p class="phrase-say">Say it: {escape(phrase["pronunciation"])}</p>'
        f'<p class="phrase-status">{status_badge(phrase["verified"])} {meaning}</p>'
        f"{medical}{_slang_section(phrase)}</div>"
    )
