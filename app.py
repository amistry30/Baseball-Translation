"""Dugout Bridge: entry point for the Streamlit app.

Run with: streamlit run app.py
"""

import platform

import pandas as pd
import streamlit as st

SAFETY_NOTICE = (
    "Dugout Bridge supports basic communication and does not replace "
    "qualified interpreters or medical professionals."
)


def show_setup_check() -> None:
    """Show the installed versions. Temporary: Stage 2 replaces this screen."""
    st.subheader("Setup check")
    st.success("The app is running.")
    st.table(
        pd.DataFrame(
            {
                "Component": ["Python", "Streamlit", "pandas"],
                "Version": [
                    platform.python_version(),
                    st.__version__,
                    pd.__version__,
                ],
            }
        ).set_index("Component")
    )


def main() -> None:
    # set_page_config controls the browser tab, so it comes before other output.
    st.set_page_config(page_title="Dugout Bridge", layout="centered")

    st.title("Dugout Bridge")
    st.write("English and Spanish communication for baseball staff and players.")

    show_setup_check()

    st.info(SAFETY_NOTICE)


if __name__ == "__main__":
    main()
