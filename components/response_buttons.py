"""Large answer buttons for players."""

from collections.abc import Callable, Hashable, Iterable

import streamlit as st


def show_answer_buttons(
    name: str,
    options: Iterable[tuple[Hashable, str]],
    selected: Iterable[Hashable],
    on_tap: Callable,
) -> None:
    """Show a grid of buttons.

    name: identifies the grid. styles.css uses it for the layout.
    options: pairs of (value, Spanish label).
    selected: the values that are currently chosen.
    on_tap: called with the value when its button is tapped.
    """
    selected = set(selected)
    with st.container(key=f"answers-{name}"):
        for value, label in options:
            chosen = value in selected
            st.button(
                label,
                key=f"{name}-{value}",
                type="primary" if chosen else "secondary",
                # A check mark, so the choice isn't shown by color alone.
                icon=":material/check:" if chosen else None,
                width="stretch",
                on_click=on_tap,
                args=(value,),
            )
