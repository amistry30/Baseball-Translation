"""The large phrase card that staff show to a player."""

from html import escape

import streamlit as st

# Status code -> (label staff see, CSS class)
STATUSES = {
    "verified": ("Human Verified", "badge-verified"),
    "ai": ("AI Generated – Unverified", "badge-ai"),
    "pending": ("Pending Review", "badge-pending"),
}


def status_badge(status: str) -> str:
    """Return the badge HTML. An unknown status is shown as pending."""
    label, css_class = STATUSES.get(status, STATUSES["pending"])
    return f'<span class="badge {css_class}">{label}</span>'


def show_phrase_card(
    spanish: str, english: str, pronunciation: str, status: str
) -> None:
    # escape() stops characters such as < in the data being read as HTML.
    st.html(
        '<div class="phrase-card">'
        f'<p class="phrase-spanish" lang="es">{escape(spanish)}</p>'
        f'<p class="phrase-english">{escape(english)}</p>'
        f'<p class="phrase-say">Say it: {escape(pronunciation)}</p>'
        f"{status_badge(status)}</div>"
    )
