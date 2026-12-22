"""Large answer buttons for players."""

from html import escape

import streamlit as st


def show_response_buttons(options: list[str], state_key: str) -> str | None:
    """Show one large button per option and return the selected option."""

    def select(option: str) -> None:
        st.session_state[state_key] = option

    selected = st.session_state.get(state_key)
    with st.container(key="answers"):
        for option in options:
            st.button(
                option,
                key=f"{state_key}-{option}",
                type="primary" if option == selected else "secondary",
                width="stretch",
                on_click=select,
                args=(option,),
            )
    return selected


def show_confirmation(message: str) -> None:
    st.html(f'<div class="confirmation" role="status">{escape(message)}</div>')
