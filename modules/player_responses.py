"""Player answers: the choices, what was tapped, and what it means in English.

Answers live in Streamlit's session state, so Staff Mode and Player Mode share
them on one device. Nothing is saved to disk.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from modules.validation import PhraseFileError, find_status_problems, read_table

DATA = Path(__file__).parent.parent / "data"
RESPONSE_COLUMNS = [
    "response_id",
    "group",
    "situation",
    "spanish",
    "english",
    "verified",
    "reviewed_by",
]
BODY_COLUMNS = [
    "part_id",
    "section",
    "spanish",
    "english",
    "verified",
    "reviewed_by",
]
GROUPS = ["basic", "common", "situation"]
PAIN_LEVELS = range(11)


@dataclass
class AnswerChoices:
    """Everything a player can tap, indexed by ID."""

    responses: pd.DataFrame
    body_parts: pd.DataFrame


def _load(path: Path, columns: list[str]) -> pd.DataFrame:
    """Load a file of answers. Any mistake stops loading.

    Unlike a phrase, a missing answer would go unnoticed, so nothing is skipped.
    """
    table = read_table(path, columns)
    id_column = columns[0]
    for _, row in table.iterrows():
        problems = [
            f"{name} is blank"
            for name in (id_column, "spanish", "english")
            if not row[name]
        ]
        problems += find_status_problems(row)
        if "group" in columns:
            if row["group"] not in GROUPS:
                problems.append(f'group has an unknown value: "{row["group"]}"')
            if (row["group"] == "situation") != bool(row["situation"]):
                problems.append("only the situation group has a situation")
        if problems:
            raise PhraseFileError(f"{path.name}, {row[id_column]}: {problems[0]}")
    if table[id_column].duplicated().any():
        raise PhraseFileError(f"{path.name} uses the same {id_column} twice")
    return table.set_index(id_column)


def load_answer_choices(folder: Path = DATA) -> AnswerChoices:
    return AnswerChoices(
        responses=_load(folder / "responses.csv", RESPONSE_COLUMNS),
        body_parts=_load(folder / "body_parts.csv", BODY_COLUMNS),
    )


def responses_for(
    choices: AnswerChoices, group: str, situation: str | None = None
) -> pd.DataFrame:
    """Return one group of answers, limited to a situation if one is given."""
    responses = choices.responses[choices.responses["group"] == group]
    if situation is not None:
        responses = responses[responses["situation"] == situation]
    return responses


# What the player has tapped


def new_answers(question: str | None = None) -> dict:
    """Return empty answers to a phrase ID, or to no particular question."""
    return {"question": question, "response": None, "pain": None, "body": []}


def get_answers(state) -> dict:
    """Return the current answers from session state."""
    if "answers" not in state:
        state["answers"] = new_answers()
    return state["answers"]


def toggle_body_part(answers: dict, part_id: str) -> None:
    if part_id in answers["body"]:
        answers["body"].remove(part_id)
    else:
        answers["body"].append(part_id)


def has_answers(answers: dict) -> bool:
    return bool(
        answers["response"] or answers["pain"] is not None or answers["body"]
    )


def _selected_parts(answers: dict, choices: AnswerChoices) -> pd.DataFrame:
    """Return the selected body parts from head to toe, not in tapping order."""
    return choices.body_parts[choices.body_parts.index.isin(answers["body"])]


def describe_in_english(answers: dict, choices: AnswerChoices) -> list[str]:
    """Say what the player tapped, without interpreting it."""
    lines = []
    if answers["response"]:
        english = choices.responses.loc[answers["response"], "english"]
        lines.append(f'Player says: "{english}"')
    if answers["pain"] is not None:
        lines.append(f"Player reports pain level: {answers['pain']}/10.")
    if answers["body"]:
        parts = ", ".join(_selected_parts(answers, choices)["english"])
        lines.append(f"Player selects: {parts}.")
    return lines


def describe_in_spanish(answers: dict, choices: AnswerChoices) -> list[str]:
    """Repeat the player's own answers back to them."""
    lines = []
    if answers["response"]:
        lines.append(choices.responses.loc[answers["response"], "spanish"])
    if answers["pain"] is not None:
        lines.append(f"Dolor: {answers['pain']} de 10.")
    if answers["body"]:
        parts = ", ".join(_selected_parts(answers, choices)["spanish"])
        lines.append(f"{parts}.")
    return lines


def translation_status(answers: dict, choices: AnswerChoices) -> str | None:
    """Return the least reliable status among the translations shown.

    Returns None for a pain score alone, because a number needs no translation.
    """
    statuses = set(_selected_parts(answers, choices)["verified"])
    if answers["response"]:
        statuses.add(choices.responses.loc[answers["response"], "verified"])
    for status in ("ai", "pending", "verified"):
        if status in statuses:
            return status
    return None


def is_health_answer(answers: dict) -> bool:
    return answers["pain"] is not None or bool(answers["body"])
