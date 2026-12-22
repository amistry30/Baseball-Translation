"""Dugout Bridge: entry point for the Streamlit app.

Run with: streamlit run app.py
"""

import streamlit as st

from components.styling import ASSETS, load_styles
from modules import home, player_mode, staff_mode


def show_home() -> None:
    home.render(staff_page, player_page)


def show_staff() -> None:
    staff_mode.render(home_page, player_page)


def show_player() -> None:
    player_mode.render(home_page, staff_page)


st.set_page_config(
    page_title="Dugout Bridge", page_icon=ASSETS / "logo.png", layout="wide"
)
load_styles()

home_page = st.Page(show_home, title="Dugout Bridge", default=True)
staff_page = st.Page(show_staff, title="Staff Mode", url_path="staff")
player_page = st.Page(show_player, title="Modo Jugador", url_path="player")

# position="hidden" turns off Streamlit's menu, because the header has links.
st.navigation([home_page, staff_page, player_page], position="hidden").run()
