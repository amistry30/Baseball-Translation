"""The bar at the top of every screen: brand, current mode, and mode switch."""

import streamlit as st

from components.styling import LOGO, LOGO_LIGHT


def show_header(mode: str, mode_label: str = "", links: dict | None = None) -> None:
    """Show the header.

    mode: "home", "staff" or "player". Sets the bar color in styles.css.
    mode_label: the mode name shown under the brand.
    links: button label -> page to open.
    """
    with st.container(
        key=f"header-{mode}",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        logo = LOGO_LIGHT if mode == "player" else LOGO
        label = f'<div class="brand-mode">{mode_label}</div>' if mode_label else ""
        st.html(
            f'<div class="brand">{logo}<div>'
            f'<div class="brand-name">Dugout Bridge</div>{label}</div></div>',
            width="content",
        )
        if links:
            with st.container(horizontal=True, width="content", gap="small"):
                for link_label, page in links.items():
                    st.page_link(page, label=link_label)
