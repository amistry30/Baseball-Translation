"""Home screen: choose Staff Mode or Player Mode."""

import streamlit as st

from components.header import show_header
from components.styling import LOGO_LIGHT, show_safety_notice


def _show_side(key: str, title: str, text: str, button: str, page, lang: str) -> None:
    with st.container(key=f"side-{key}"):
        st.html(
            f'<div lang="{lang}"><h2 class="side-title">{title}</h2>'
            f'<p class="side-text">{text}</p></div>'
        )
        st.page_link(page, label=button)


def render(staff_page, player_page) -> None:
    show_header("home")

    with st.container(key="home-sides"):
        left, right = st.columns(2, gap=None)
        with left:
            _show_side(
                "staff",
                "Staff Mode",
                "Find a phrase and show it to a player in Spanish.",
                "Open Staff Mode",
                staff_page,
                "en",
            )
        with right:
            _show_side(
                "player",
                "Modo Jugador",
                "Toca un botón para responder en español.",
                "Abrir Modo Jugador",
                player_page,
                "es",
            )
        st.html(f'<div class="seam-logo" aria-hidden="true">{LOGO_LIGHT}</div>')

    show_safety_notice("en")
