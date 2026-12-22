"""Tests for loading and validating the phrase library."""

import pandas as pd
import pytest

from modules.phrase_manager import load_phrases
from modules.validation import CATEGORIES, REGIONS, PhraseFileError

GOOD_ROW = {
    "phrase_id": "T001",
    "english": "Are you ready?",
    "spanish": "¿Estás listo?",
    "pronunciation": "ehs-TAHS LEES-toh",
    "category": "Field Instructions",
    "situation": "Pre-practice",
    "answer_with": "",
    "region": "General Latin American",
    "slang": "",
    "slang_explanation": "",
    "slang_register": "",
    "verified": "pending",
    "reviewed_by": "",
    "is_medical": "false",
}


@pytest.fixture
def load_rows(tmp_path):
    """Return a function that writes rows to a temporary CSV and loads it."""

    def load(*rows):
        path = tmp_path / "phrases.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        return load_phrases(path)

    return load


# The real library


def test_library_has_no_problems_and_expected_size():
    phrases, problems = load_phrases()
    assert problems == []
    assert 150 <= len(phrases) <= 200


def test_library_covers_every_category_and_region():
    phrases, _ = load_phrases()
    assert set(phrases["category"]) == set(CATEGORIES)
    assert set(phrases["regions"].explode()) == set(REGIONS)


def test_library_has_no_repeated_phrases():
    phrases, _ = load_phrases()
    assert not phrases["english"].duplicated().any()
    assert not phrases["spanish"].duplicated().any()


# The loading rules


def test_good_row_loads(load_rows):
    phrases, problems = load_rows(GOOD_ROW)
    assert problems == []
    assert phrases.loc[0, "spanish"] == "¿Estás listo?"
    assert not phrases.loc[0, "is_medical"]


def test_missing_file_is_reported(tmp_path):
    with pytest.raises(PhraseFileError, match="not found"):
        load_phrases(tmp_path / "nothing.csv")


def test_empty_file_is_reported(tmp_path):
    path = tmp_path / "phrases.csv"
    path.write_text("")
    with pytest.raises(PhraseFileError, match="could not be read"):
        load_phrases(path)


def test_missing_column_is_named(load_rows):
    row = {name: value for name, value in GOOD_ROW.items() if name != "spanish"}
    with pytest.raises(PhraseFileError, match="spanish"):
        load_rows(row)


def test_row_with_missing_cells_is_left_out(tmp_path):
    path = tmp_path / "phrases.csv"
    path.write_text(",".join(GOOD_ROW) + "\nT001,Hello\n", encoding="utf-8")
    phrases, problems = load_phrases(path)
    assert phrases.empty
    assert "T001: spanish is blank" in problems


@pytest.mark.parametrize(
    "change, expected",
    [
        ({"spanish": "  "}, "spanish is blank"),
        ({"category": "Swimming"}, "category has an unknown value"),
        ({"region": "Atlantis"}, "region has an unknown value"),
        ({"region": "Cuba"}, "needs a slang or regional term"),
        ({"verified": "yes"}, "verified has an unknown value"),
        ({"answer_with": "song"}, "answer_with has an unknown value"),
        ({"is_medical": "maybe"}, "is_medical has an unknown value"),
        ({"slang": "dale", "slang_register": "informal"}, "no slang_explanation"),
        ({"slang": "dale", "slang_explanation": "Go"}, "slang_register must be"),
    ],
)
def test_bad_row_is_left_out_and_explained(load_rows, change, expected):
    good = GOOD_ROW | {"phrase_id": "T002"}
    phrases, problems = load_rows(GOOD_ROW | change, good)
    assert list(phrases["phrase_id"]) == ["T002"]
    assert any(expected in problem for problem in problems)
    assert all(problem.startswith("T001") for problem in problems)


def test_repeated_id_keeps_the_first_phrase(load_rows):
    phrases, problems = load_rows(GOOD_ROW, GOOD_ROW | {"english": "Other"})
    assert list(phrases["english"]) == ["Are you ready?"]
    assert problems == ["T001: phrase_id is already used"]


# Verification safeguards


@pytest.mark.parametrize("category", ["Pitching", "Training Room"])
def test_verified_requires_a_named_reviewer(load_rows, category):
    row = GOOD_ROW | {
        "category": category,
        "is_medical": "true",
        "verified": "verified",
    }
    phrases, problems = load_rows(row)
    assert phrases.empty
    assert "reviewed_by is blank" in problems[0]

    phrases, problems = load_rows(row | {"reviewed_by": "Test Reviewer"})
    assert len(phrases) == 1
    assert problems == []


def test_medical_category_must_be_flagged_medical(load_rows):
    phrases, problems = load_rows(GOOD_ROW | {"category": "Training Room"})
    assert phrases.empty
    assert "is_medical is not true" in problems[0]
