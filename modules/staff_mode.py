"""Staff Mode: search the phrase library and show a phrase to a player."""

import streamlit as st

from components.answer_panel import show_staff_answers
from components.header import show_header
from components.phrase_card import show_phrase_card
from components.styling import show_page_intro, show_safety_notice
from modules.phrase_manager import PHRASES_PATH, load_phrases
from modules.player_responses import get_answers, load_answer_choices
from modules.search import (
    SYNONYMS_PATH,
    filter_phrases,
    load_synonyms,
    search_phrases,
    suggest_spelling,
)
from modules.validation import CATEGORIES, GENERAL_REGION, REGIONS, PhraseFileError

COUNTRIES = [region for region in REGIONS if region != GENERAL_REGION]


@st.cache_data(show_spinner=False)
def _load_library(phrases_changed: float, synonyms_changed: float):
    """Load the data once and reuse it until either file changes."""
    phrases, problems = load_phrases()
    return phrases, problems, load_synonyms()


# Callbacks: Streamlit runs these before it redraws the page.


def _open_phrase(phrase_id: str) -> None:
    st.session_state["open_phrase"] = phrase_id


def _close_phrase() -> None:
    st.session_state["open_phrase"] = None


def _choose_category(category: str) -> None:
    st.session_state["category"] = category


def _category_changed() -> None:
    """Situations belong to a category, so start again with all of them."""
    st.session_state["situation"] = None


def _start_over() -> None:
    st.session_state["query"] = ""
    for name in ("category", "situation", "region"):
        st.session_state[name] = None


# Screens


def _show_search_controls(phrases) -> None:
    st.text_input(
        "Search phrases in English or Spanish",
        type="search",
        placeholder="Try elbow, fastball or guagua",
        live=True,  # update the results while the user types
        key="query",
        persist_state="session",  # keep the search when the user returns
    )
    with st.container(key="filters", horizontal=True, wrap=False):
        # filter_mode=None stops phones from opening the keyboard.
        st.selectbox(
            "Category",
            CATEGORIES,
            index=None,
            placeholder="All",
            key="category",
            on_change=_category_changed,
            filter_mode=None,
            persist_state="session",
        )
        st.selectbox(
            "Regional term",
            COUNTRIES,
            index=None,
            placeholder="Any",
            key="region",
            filter_mode=None,
            persist_state="session",
        )
    category = st.session_state["category"]
    if category:
        in_category = filter_phrases(phrases, category=category)
        st.pills(
            "Situation",
            in_category["situation"].unique().tolist(),
            key="situation",
            persist_state="session",
        )


def _show_category_tiles() -> None:
    with st.container(key="category-tiles"):
        for category in CATEGORIES:
            st.button(
                category,
                key=f"tile-{category}",
                width="stretch",
                on_click=_choose_category,
                args=(category,),
            )


def _show_results(phrases, synonyms) -> None:
    query = st.session_state["query"]
    category = st.session_state["category"]
    situation = st.session_state.get("situation") if category else None
    allowed = filter_phrases(
        phrases, category, situation, st.session_state["region"]
    )
    results = search_phrases(allowed, query, synonyms)

    suggestion = None
    if results.empty and query:
        suggestion = suggest_spelling(phrases, query, synonyms)
        if suggestion:
            results = search_phrases(allowed, suggestion, synonyms)

    with st.container(key="results-bar", horizontal=True, vertical_alignment="center"):
        count = len(results)
        if results.empty:
            st.markdown("No phrases found. Try another word, or start over.")
        elif suggestion:
            st.markdown(f'No match for "{query}". Showing results for "{suggestion}".')
        else:
            st.markdown("1 phrase" if count == 1 else f"{count} phrases")
        st.button("Start over", on_click=_start_over, type="tertiary")

    with st.container(key="results"):
        for phrase in results.itertuples():
            st.button(
                f"**{phrase.english}**  \n{phrase.spanish}",
                key=f"result-{phrase.phrase_id}",
                width="stretch",
                on_click=_open_phrase,
                args=(phrase.phrase_id,),
            )


def _show_open_phrase(phrase, player_page) -> None:
    with st.container(
        key="card-actions", horizontal=True, vertical_alignment="center"
    ):
        st.button("Back to phrases", on_click=_close_phrase)
        st.page_link(player_page, label="Open player answers")
    answers = get_answers(st.session_state)
    if answers["question"] == phrase["phrase_id"]:
        show_staff_answers(answers, load_answer_choices())
    show_phrase_card(phrase)


def render(home_page, player_page, translate_page) -> None:
    show_header(
        "staff", "Staff Mode", {"Home": home_page, "Player Mode": player_page}
    )

    try:
        phrases, problems, synonyms = _load_library(
            PHRASES_PATH.stat().st_mtime, SYNONYMS_PATH.stat().st_mtime
        )
    except (PhraseFileError, OSError) as error:
        st.error(f"The phrase library could not be loaded. {error}")
        return

    open_id = st.session_state.get("open_phrase")
    opened = phrases[phrases["phrase_id"] == open_id]
    if not opened.empty:
        _show_open_phrase(opened.iloc[0], player_page)
        show_safety_notice("en")
        return

    answers = get_answers(st.session_state)
    if answers["question"] is None:
        show_staff_answers(answers, load_answer_choices())
    show_page_intro("Find a phrase")
    if problems:
        st.warning(
            f"{len(problems)} problems found in the phrase library. Affected "
            "phrases are hidden. Run python -m modules.phrase_manager for details."
        )
    _show_search_controls(phrases)
    if any(st.session_state[name] for name in ("query", "category", "region")):
        _show_results(phrases, synonyms)
    else:
        _show_category_tiles()
    with st.container(key="ai-link"):
        st.page_link(translate_page, label="Can't find it? Translate with AI")
    show_safety_notice("en")
