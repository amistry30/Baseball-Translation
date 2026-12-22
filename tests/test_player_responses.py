"""Tests for player answers and their English meaning."""

import shutil

import pytest

from modules.phrase_manager import load_phrases
from modules.player_responses import (
    DATA,
    PAIN_LEVELS,
    describe_in_english,
    describe_in_spanish,
    has_answers,
    load_answer_choices,
    new_answers,
    responses_for,
    toggle_body_part,
    translation_status,
)
from modules.validation import PhraseFileError

CHOICES = load_answer_choices()


def english(**changes) -> list[str]:
    return describe_in_english(new_answers() | changes, CHOICES)


@pytest.mark.parametrize(
    "spanish, meaning",
    [
        ("Sí.", "Yes."),
        ("No.", "No."),
        ("Un poco.", "A little."),
        ("No sé.", "I don't know."),
        ("No entiendo.", "I don't understand."),
    ],
)
def test_basic_answers(spanish, meaning):
    basic = responses_for(CHOICES, "basic")
    response_id = basic.index[basic["spanish"] == spanish][0]
    assert english(response=response_id) == [f'Player says: "{meaning}"']


@pytest.mark.parametrize("level", PAIN_LEVELS)
def test_every_pain_level_including_zero(level):
    assert has_answers(new_answers() | {"pain": level})
    assert english(pain=level) == [f"Player reports pain level: {level}/10."]


def test_body_has_all_twenty_parts():
    assert len(CHOICES.body_parts) == 20


def test_body_parts_toggle_and_keep_body_order():
    answers = new_answers()
    for part_id in ("B09", "B06", "B08"):
        toggle_body_part(answers, part_id)
    toggle_body_part(answers, "B08")
    assert describe_in_english(answers, CHOICES) == [
        "Player selects: Shoulder, Forearm."
    ]
    assert describe_in_spanish(answers, CHOICES) == ["Hombro, Antebrazo."]


def test_answers_can_be_combined():
    lines = english(response="R001", pain=4, body=["B08"])
    assert len(lines) == 3


def test_new_answers_do_not_share_a_list():
    toggle_body_part(new_answers(), "B01")
    assert new_answers()["body"] == []


def test_situation_answers_belong_to_real_situations():
    phrases, _ = load_phrases()
    situations = set(responses_for(CHOICES, "situation")["situation"])
    assert situations <= set(phrases["situation"])


def test_status_is_the_least_reliable_one():
    assert translation_status(new_answers() | {"pain": 5}, CHOICES) is None
    answers = new_answers() | {"response": "R001", "body": ["B08"]}
    choices = load_answer_choices()
    choices.responses.loc["R001", "verified"] = "verified"
    assert translation_status(answers, choices) == "pending"
    choices.body_parts.loc["B08", "verified"] = "verified"
    assert translation_status(answers, choices) == "verified"


@pytest.mark.parametrize("filename", ["responses.csv", "body_parts.csv"])
def test_verified_answer_requires_a_named_reviewer(tmp_path, filename):
    for name in ("responses.csv", "body_parts.csv"):
        shutil.copy(DATA / name, tmp_path)
    path = tmp_path / filename
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("pending", "verified", 1), encoding="utf-8")
    with pytest.raises(PhraseFileError, match="reviewed_by is blank"):
        load_answer_choices(tmp_path)
