"""Staff Mode: English screens for coaches, trainers and clubhouse staff."""

import streamlit as st

from components.header import show_header
from components.phrase_card import show_phrase_card
from components.styling import show_page_intro, show_safety_notice
from modules.phrase_manager import load_phrases
from modules.validation import PhraseFileError


def render(home_page, player_page) -> None:
    show_header(
        "staff", "Staff Mode", {"Home": home_page, "Player Mode": player_page}
    )
    show_page_intro(
        "Show this to the player",
        "This is the first phrase in the library. Search and categories arrive "
        "in Stage 4.",
    )

    try:
        phrases, problems = load_phrases()
    except PhraseFileError as error:
        st.error(f"The phrase library could not be loaded. {error}")
        return

    if problems:
        st.warning(
            f"{len(problems)} problems found in the phrase library. Affected "
            "phrases are hidden. Run python -m modules.phrase_manager for details."
        )
    if phrases.empty:
        st.error("The phrase library has no usable phrases.")
        return

    # Stage 4 replaces this with the phrase the user picks.
    phrase = phrases.iloc[0]
    show_phrase_card(
        phrase["spanish"],
        phrase["english"],
        phrase["pronunciation"],
        phrase["verified"],
    )
    show_safety_notice("en")
