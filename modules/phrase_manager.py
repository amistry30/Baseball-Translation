"""Load the phrase library from data/phrases.csv.

Check the file from the terminal with: python -m modules.phrase_manager
"""

from pathlib import Path

import pandas as pd

from modules.validation import (
    PhraseFileError,
    check_columns,
    find_row_problems,
    split_regions,
)

PHRASES_PATH = Path(__file__).parent.parent / "data" / "phrases.csv"


def load_phrases(path: Path = PHRASES_PATH) -> tuple[pd.DataFrame, list[str]]:
    """Return the usable phrases and a list of problems found.

    A row that breaks a rule is left out and reported, so one mistake doesn't
    stop the app. Raises PhraseFileError if the whole file is unusable.
    """
    try:
        # dtype=str keeps every value as text. keep_default_na=False keeps
        # blank cells as "" instead of pandas' special NaN value.
        phrases = pd.read_csv(path, dtype=str, keep_default_na=False)
    except FileNotFoundError as error:
        raise PhraseFileError(f"Phrase file not found: {path}") from error
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as error:
        raise PhraseFileError(f"Phrase file could not be read: {error}") from error

    check_columns(phrases)
    # Rows with too few cells are padded with NaN, even with keep_default_na off.
    phrases = phrases.fillna("").apply(lambda column: column.str.strip())

    problems = []
    usable = []
    repeated_ids = phrases["phrase_id"].duplicated()
    for index, row in phrases.iterrows():
        row_problems = find_row_problems(row)
        if row["phrase_id"] and repeated_ids[index]:
            row_problems.append("phrase_id is already used")
        usable.append(not row_problems)
        name = row["phrase_id"] or f"Phrase {index + 1}"
        problems += [f"{name}: {problem}" for problem in row_problems]

    phrases = phrases[usable].reset_index(drop=True)
    phrases["is_medical"] = phrases["is_medical"] == "true"
    phrases["regions"] = phrases["region"].map(split_regions)
    return phrases, problems


def main() -> None:
    try:
        phrases, problems = load_phrases()
    except PhraseFileError as error:
        raise SystemExit(str(error)) from error

    print(f"{len(phrases)} phrases loaded, {len(problems)} problems found.")
    for problem in problems:
        print(f"- {problem}")
    if problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
