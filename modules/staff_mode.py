"""Staff Mode: English screens for coaches, trainers and clubhouse staff."""

from components.header import show_header
from components.phrase_card import show_phrase_card
from components.styling import show_page_intro, show_safety_notice

# One example so the card can be reviewed. Stage 3 replaces it with the CSV.
EXAMPLE_PHRASE = {
    "spanish": "¿Estás listo?",
    "english": "Are you ready?",
    "pronunciation": "es-TAS LEES-toh",
    "status": "pending",
}


def render(home_page, player_page) -> None:
    show_header(
        "staff", "Staff Mode", {"Home": home_page, "Player Mode": player_page}
    )
    show_page_intro(
        "Show this to the player",
        "This is an example phrase. Search and categories arrive in Stage 4.",
    )
    show_phrase_card(**EXAMPLE_PHRASE)
    show_safety_notice("en")
