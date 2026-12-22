"""Rules the data files must follow."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "phrase_id",
    "english",
    "spanish",
    "pronunciation",
    "category",
    "situation",
    "answer_with",
    "region",
    "slang",
    "slang_explanation",
    "slang_register",
    "verified",
    "reviewed_by",
    "is_medical",
]

# These may never be blank. The other columns can be.
NEVER_BLANK = [
    "phrase_id",
    "english",
    "spanish",
    "pronunciation",
    "category",
    "situation",
    "region",
    "is_medical",
]

CATEGORIES = [
    "Field Instructions",
    "Batting and Hitting",
    "Pitching",
    "Defense",
    "Baserunning",
    "Strength and Conditioning",
    "Training Room",
    "Injury and Pain Communication",
    "Travel and Scheduling",
    "Housing and Food",
    "Clubhouse Operations",
    "Encouragement and Motivation",
    "Everyday Conversation",
]
MEDICAL_CATEGORIES = ["Training Room", "Injury and Pain Communication"]

GENERAL_REGION = "General Latin American"
REGIONS = [
    GENERAL_REGION,
    "Dominican Republic",
    "Venezuela",
    "Puerto Rico",
    "Cuba",
    "Mexico",
    "Colombia",
]

# How a player answers a phrase. Blank means with words, such as "Sí".
ANSWER_TYPES = ["", "pain", "body"]

STATUS_VALUES = ["verified", "ai", "pending"]
REGISTERS = ["neutral", "informal", "potentially offensive", "vulgar"]


class PhraseFileError(Exception):
    """A data file is missing or can't be used at all."""


def split_regions(region: str) -> list[str]:
    """Turn "Cuba; Mexico" into ["Cuba", "Mexico"]."""
    return [name.strip() for name in region.split(";")]


def read_table(path: Path, required_columns: list[str]) -> pd.DataFrame:
    """Read a CSV as plain text. Raises PhraseFileError if it can't be used."""
    try:
        # dtype=str keeps every value as text. keep_default_na=False keeps
        # blank cells as "" instead of pandas' special NaN value.
        table = pd.read_csv(path, dtype=str, keep_default_na=False)
    except FileNotFoundError as error:
        raise PhraseFileError(f"File not found: {path}") from error
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as error:
        raise PhraseFileError(f"{path.name} could not be read: {error}") from error

    missing = [name for name in required_columns if name not in table.columns]
    if missing:
        raise PhraseFileError(f"{path.name} is missing columns: {', '.join(missing)}")
    # Rows with too few cells are padded with NaN, even with keep_default_na off.
    return table.fillna("").apply(lambda column: column.str.strip())


def find_status_problems(row: pd.Series) -> list[str]:
    """Check the review status, which every translation has."""
    if row["verified"] not in STATUS_VALUES:
        return [f'verified has an unknown value: "{row["verified"]}"']
    # A translation only counts as verified when a named person reviewed it.
    if row["verified"] == "verified" and not row["reviewed_by"]:
        return ["marked verified, but reviewed_by is blank"]
    return []


def find_row_problems(row: pd.Series) -> list[str]:
    """Return a plain-English list of what is wrong with one phrase."""
    problems = [f"{name} is blank" for name in NEVER_BLANK if not row[name]]

    allowed_values = {
        "category": CATEGORIES,
        "is_medical": ["true", "false"],
    }
    for name, allowed in allowed_values.items():
        if row[name] and row[name] not in allowed:
            problems.append(f'{name} has an unknown value: "{row[name]}"')

    for region in split_regions(row["region"]):
        if region and region not in REGIONS:
            problems.append(f'region has an unknown value: "{region}"')

    if row["answer_with"] not in ANSWER_TYPES:
        problems.append(f'answer_with has an unknown value: "{row["answer_with"]}"')

    problems += find_status_problems(row)

    if row["category"] in MEDICAL_CATEGORIES and row["is_medical"] != "true":
        problems.append("medical category, but is_medical is not true")

    if row["slang"]:
        if not row["slang_explanation"]:
            problems.append("slang has no slang_explanation")
        if row["slang_register"] not in REGISTERS:
            problems.append(f"slang_register must be one of: {', '.join(REGISTERS)}")
    elif row["region"] and row["region"] != GENERAL_REGION:
        problems.append("a regional row needs a slang or regional term")

    return problems
