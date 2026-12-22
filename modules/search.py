"""Search and filter the phrase library.

A search looks for every word the user typed. Results come in this order:
1. The phrase, its Spanish, or its slang contains the words exactly.
2. It contains longer forms of them, such as "slider" for "slide".
3. The words appear in the category or situation.
4. The phrase is related, according to data/synonyms.csv.
"""

import re
import unicodedata
from difflib import get_close_matches
from pathlib import Path

import pandas as pd

SYNONYMS_PATH = Path(__file__).parent.parent / "data" / "synonyms.csv"

# Common words that say nothing about the topic.
IGNORED_WORDS = set(
    "a an the is are do does did you your i it my to of for in on at and me "
    "el la los las un una de del al en y tu te me mi es que se".split()
)

# Also ignored when comparing whole sentences, where they match too easily.
SENTENCE_WORDS = set(
    "when what where how who this that with have can will not cuando que donde como "
    "quien esto eso con por para no".split()
)

# A shorter word must match a whole word, so "bus" doesn't find "busca".
MIN_PARTIAL_LENGTH = 4

WORD_MATCH, TEXT_MATCH, TOPIC_MATCH, RELATED_MATCH = 4, 3, 2, 1


def split_words(text: str) -> list[str]:
    """Lowercase the text, remove accents, and return its words.

    A final "s" is dropped so that "elbows" matches "elbow".
    """
    without_accents = "".join(
        letter
        for letter in unicodedata.normalize("NFD", text.lower())
        if not unicodedata.combining(letter)
    )
    words = re.findall(r"[a-z0-9]+", without_accents)
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words]


def _important(words: list[str]) -> list[str]:
    """Remove ignored words, unless nothing would be left."""
    return [word for word in words if word not in IGNORED_WORDS] or words


def _matches(query: list[str], words: list[str], partial: bool) -> bool:
    """Is every query word in words? Partial also accepts the start of a word."""

    def found(query_word: str) -> bool:
        if partial or len(query_word) >= MIN_PARTIAL_LENGTH:
            return any(word.startswith(query_word) for word in words)
        return query_word in words

    return all(found(query_word) for query_word in query)


def load_synonyms(path: Path = SYNONYMS_PATH) -> dict[str, list[str]]:
    """Return each search term with the searches related to it."""
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    return {
        " ".join(split_words(term)): [item.strip() for item in related.split(";")]
        for term, related in zip(table["search_term"], table["also_search"])
    }


def _score(
    phrases: pd.DataFrame, query: list[str], related: list[list[str]], partial: bool
) -> pd.Series:
    def score(row: pd.Series) -> int:
        text = split_words(f"{row['english']} {row['spanish']} {row['slang']}")
        if set(query) <= set(text):
            return WORD_MATCH
        if _matches(query, text, partial):
            return TEXT_MATCH
        if _matches(query, split_words(f"{row['category']} {row['situation']}"), partial):
            return TOPIC_MATCH
        if any(_matches(words, text, partial=False) for words in related):
            return RELATED_MATCH
        return 0

    return phrases.apply(score, axis=1)


def search_phrases(
    phrases: pd.DataFrame, query: str, synonyms: dict[str, list[str]]
) -> pd.DataFrame:
    """Return the matching phrases, best matches first."""
    words = _important(split_words(query))
    if not words or phrases.empty:
        return phrases

    term = " ".join(split_words(query))
    related = [_important(split_words(item)) for item in synonyms.get(term, [])]

    scores = _score(phrases, words, related, partial=False)
    if not scores.any():
        # Nothing yet: accept the start of a word, as in "elb".
        scores = _score(phrases, words, related, partial=True)

    # Among equal matches, human-verified phrases come first.
    order = pd.DataFrame(
        {"score": scores, "verified": phrases["verified"] == "verified"}
    )
    order = order[order["score"] > 0]
    order = order.sort_values(["score", "verified"], ascending=False, kind="stable")
    return phrases.loc[order.index]


def similar_phrases(
    phrases: pd.DataFrame,
    text: str,
    synonyms: dict[str, list[str]],
    medical_only: bool = False,
    limit: int = 3,
) -> pd.DataFrame:
    """Return the phrases that share the most words with a whole sentence.

    Unlike a search, a phrase doesn't need to contain every word.
    """
    if medical_only:
        phrases = phrases[phrases["is_medical"]]
    ignored = IGNORED_WORDS | SENTENCE_WORDS
    words = [word for word in split_words(text) if word not in ignored]
    if not words or phrases.empty:
        return phrases.head(0)

    def shared_words(row: pd.Series) -> int:
        found = set(split_words(f"{row['english']} {row['spanish']} {row['slang']}"))
        points = 0
        for word in set(words):
            if word in found:
                points += 2
            elif any(
                set(_important(split_words(item))) <= found
                for item in synonyms.get(word, [])
            ):
                points += 1
        return points

    points = phrases.apply(shared_words, axis=1)
    best = points[points >= 2].sort_values(ascending=False, kind="stable")
    return phrases.loc[best.index[:limit]]


def suggest_spelling(
    phrases: pd.DataFrame, query: str, synonyms: dict[str, list[str]]
) -> str | None:
    """Return a corrected query for a likely typo, or None."""
    known = set(" ".join(synonyms).split())
    for column in ("english", "spanish", "slang"):
        for text in phrases[column]:
            known.update(split_words(text))

    corrected = []
    for word in split_words(query):
        if word in known or word in IGNORED_WORDS:
            corrected.append(word)
            continue
        close = get_close_matches(word, sorted(known), n=1, cutoff=0.75)
        if not close:
            return None
        corrected.append(close[0])
    suggestion = " ".join(corrected)
    return suggestion if corrected != split_words(query) else None


def filter_phrases(
    phrases: pd.DataFrame,
    category: str | None = None,
    situation: str | None = None,
    region: str | None = None,
) -> pd.DataFrame:
    """Keep phrases that match every filter that is set."""
    if category:
        phrases = phrases[phrases["category"] == category]
    if situation:
        phrases = phrases[phrases["situation"] == situation]
    if region:
        phrases = phrases[[region in regions for regions in phrases["regions"]]]
    return phrases
