"""Player Mode: simple Spanish screens. Players tap answers and never type."""

from components.header import show_header
from components.response_buttons import show_confirmation, show_response_buttons
from components.styling import show_page_intro, show_safety_notice

BASIC_RESPONSES = ["Sí", "No", "Un poco", "No sé", "No entiendo"]


def render(home_page, staff_page) -> None:
    show_header(
        "player", "Modo Jugador", {"Inicio": home_page, "Staff Mode": staff_page}
    )
    show_page_intro("¿Cuál es tu respuesta?", "Toca un botón.")

    answer = show_response_buttons(BASIC_RESPONSES, state_key="basic_response")
    if answer:
        # Stage 5 adds the English meaning for staff.
        show_confirmation(f"Tu respuesta: {answer}")

    show_safety_notice("es")
