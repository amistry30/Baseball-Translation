"""Shared styling: loads the stylesheet, logo, and small text blocks."""

from base64 import b64encode
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent.parent / "assets"

SAFETY_NOTICE = {
    "en": (
        "Dugout Bridge supports basic communication and does not replace "
        "qualified interpreters or medical professionals."
    ),
    "es": (
        "Dugout Bridge facilita la comunicación básica y no reemplaza a "
        "intérpretes calificados ni a profesionales médicos."
    ),
}


def _logo_tag(filename: str) -> str:
    """Return an <img> tag with the SVG embedded in it.

    st.html removes inline <svg> code for security, but allows images.
    """
    data = b64encode((ASSETS / filename).read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" alt="">'


LOGO = _logo_tag("logo.svg")  # blue mark, for navy or light backgrounds
LOGO_LIGHT = _logo_tag("logo-light.svg")  # white mark, for blue backgrounds


def load_styles() -> None:
    """Add assets/styles.css to the page."""
    st.html(ASSETS / "styles.css")


def show_page_intro(title: str, text: str = "") -> None:
    st.html(f'<h1 class="page-title">{title}</h1>')
    if text:
        st.html(f'<p class="page-text">{text}</p>')


def show_safety_notice(language: str = "en") -> None:
    st.html(
        f'<p class="safety-notice" lang="{language}">{SAFETY_NOTICE[language]}</p>'
    )
