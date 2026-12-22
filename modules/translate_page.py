"""AI translation screen, kept separate from the phrase library."""

import streamlit as st

from components.header import show_header
from components.phrase_card import show_ai_card
from components.styling import show_page_intro, show_safety_notice
from modules.phrase_manager import load_phrases
from modules.search import load_synonyms, similar_phrases
from modules.translation import (
    AI_REGIONS,
    DIRECTIONS,
    MAX_LENGTH,
    TranslationError,
    is_configured,
    looks_medical,
    translate,
)
from modules.validation import PhraseFileError

MEDICAL_WARNING = (
    "This looks like a medical or safety message. AI can get these wrong. Use a "
    "phrase from the library if one fits, and get a professional interpreter for "
    "anything complex or urgent."
)


def _show_library_matches(text: str, medical: bool, staff_page) -> None:
    """Offer library phrases before, or beside, an AI translation."""
    try:
        phrases, _ = load_phrases()
        matches = similar_phrases(phrases, text, load_synonyms(), medical)
    except (PhraseFileError, OSError):
        return  # the AI screen still works without the library
    if matches.empty:
        return

    st.markdown("**From the phrase library**")
    with st.container(key="results"):
        for phrase in matches.itertuples():
            if st.button(
                f"**{phrase.english}**  \n{phrase.spanish}",
                key=f"match-{phrase.phrase_id}",
                width="stretch",
            ):
                st.session_state["open_phrase"] = phrase.phrase_id
                st.switch_page(staff_page)


def _run_translation(request: tuple[str, str, str]) -> None:
    st.session_state["ai_result"] = None
    try:
        with st.spinner("Translating"):
            st.session_state["ai_result"] = translate(*request)
    except TranslationError as error:
        st.error(str(error))


def _show_form() -> tuple[str, str, str] | None:
    """Show the form. Return the request when staff tap Translate."""
    if "ai_text" not in st.session_state:
        # Start with whatever staff just searched for.
        st.session_state["ai_text"] = st.session_state.get("query", "")

    # A form waits for its button, so typing never uses up the free allowance.
    with st.form("ai-form", border=False):
        text = st.text_area(
            "Message",
            key="ai_text",
            max_chars=MAX_LENGTH,
            persist_state="session",
        )
        st.caption("Do not include names or a player's private health details.")
        with st.container(key="ai-options", horizontal=True):
            direction = st.selectbox(
                "Direction",
                DIRECTIONS,
                key="ai_direction",
                filter_mode=None,
                persist_state="session",
            )
            region = st.selectbox(
                "Regional Spanish",
                list(AI_REGIONS),
                key="ai_region",
                filter_mode=None,
                persist_state="session",
            )
        submitted = st.form_submit_button("Translate with AI", type="primary")
    return (text, direction, region) if submitted else None


def render(home_page, staff_page) -> None:
    show_header(
        "staff", "AI Translation", {"Home": home_page, "Staff Mode": staff_page}
    )
    show_page_intro(
        "Translate with AI",
        "For messages that aren't in the phrase library. No person checks these "
        "translations.",
    )
    if not is_configured():
        st.info(
            "AI translation is not set up on this device. The phrase library and "
            "player answers work without it. The README explains how to add a free key."
        )
        show_safety_notice("en")
        return

    request = _show_form()
    if request:
        st.session_state["ai_result"] = None
        # Medical messages wait for a second tap before they are sent.
        medical = looks_medical(request[0])
        st.session_state["ai_waiting"] = request if medical else None
        if not medical:
            _run_translation(request)

    waiting = st.session_state.get("ai_waiting")
    if waiting:
        st.warning(MEDICAL_WARNING)
        _show_library_matches(waiting[0], True, staff_page)
        if st.button("Translate with AI anyway", key="ai-anyway"):
            st.session_state["ai_waiting"] = None
            _run_translation(waiting)
            if st.session_state["ai_result"]:
                st.rerun()

    result = st.session_state.get("ai_result")
    if result:
        show_ai_card(result)
        _show_library_matches(result.original, result.is_medical, staff_page)
    show_safety_notice("en")
