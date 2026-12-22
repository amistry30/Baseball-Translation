"""Tests for searching and filtering, run against the real phrase library."""

import pytest

from modules.phrase_manager import load_phrases
from modules.search import (
    filter_phrases,
    load_synonyms,
    search_phrases,
    split_words,
    suggest_spelling,
)

PHRASES, _ = load_phrases()
SYNONYMS = load_synonyms()


def search(query, phrases=PHRASES):
    return search_phrases(phrases, query, SYNONYMS)["english"].tolist()


def test_elbow_finds_the_phrases_in_the_brief():
    results = search("elbow")
    assert results[0] == "Does your elbow hurt?"
    assert "Where does it hurt?" in results
    assert "Does it hurt when you throw?" in results
    assert "Do you need the athletic trainer?" in results


@pytest.mark.parametrize(
    "query, expected",
    [
        ("fastball", "Throw me a fastball."),
        ("FASTBALLS", "Throw me a fastball."),
        ("heater", "Throw me a fastball."),  # synonym
        ("¿Estás listo?", "Are you ready?"),
        ("estas listo", "Are you ready?"),  # no accents
        ("codo", "Does your elbow hurt?"),
        ("guagua", "The bus leaves at eight."),  # regional term
        ("baserunning", "Steal second."),  # category
        ("elb", "Does your elbow hurt?"),  # still typing
        ("does your knee hurt", "Does your knee hurt?"),
    ],
)
def test_search_finds_phrase(query, expected):
    assert expected in search(query)


def test_short_word_does_not_match_inside_other_words():
    # "Busca tu guante" starts with "bus" but has nothing to do with a bus.
    assert "Get your glove." not in search("bus")


def test_exact_word_comes_before_longer_words():
    results = search("slide")
    assert results.index("Slide!") < results.index("Throw me a slider.")


def test_empty_search_returns_everything():
    assert len(search("  ")) == len(PHRASES)


def test_nonsense_search_returns_nothing():
    assert search("zzzz") == []
    assert suggest_spelling(PHRASES, "zzzz", SYNONYMS) is None


@pytest.mark.parametrize("query", ["elbw", "sholder", "fasball"])
def test_typo_gets_a_suggestion_with_results(query):
    assert search(query) == []
    assert search(suggest_spelling(PHRASES, query, SYNONYMS))


def test_verified_phrases_come_first_among_equal_matches():
    phrases = PHRASES.copy()
    # The last phrase that contains the word itself, not just a related one.
    promoted = [p for p in search("hurt") if "hurt" in p.lower()][-1]
    assert search("hurt")[0] != promoted

    phrases.loc[phrases["english"] == promoted, "verified"] = "verified"
    assert search("hurt", phrases)[0] == promoted


def test_every_synonym_leads_to_a_phrase():
    texts = [set(split_words(f"{p.english} {p.spanish}")) for p in PHRASES.itertuples()]
    for term, related in SYNONYMS.items():
        assert any(set(split_words(r)) & text for r in related for text in texts), term
        assert search(term), term


def test_filters_combine():
    results = filter_phrases(PHRASES, category="Pitching", situation="Bullpen")
    assert set(results["category"]) == {"Pitching"}
    assert set(results["situation"]) == {"Bullpen"}


def test_region_filter_includes_phrases_shared_by_several_regions():
    results = filter_phrases(PHRASES, region="Puerto Rico")
    assert "The bus leaves at eight." in results["english"].tolist()
    assert all("Puerto Rico" in regions for regions in results["regions"])
