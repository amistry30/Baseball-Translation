"""Tests for AI translation. A fake client stands in for the real service."""

import json
from types import SimpleNamespace

import httpx2
import openai
import pytest
from streamlit.testing.v1 import AppTest

from modules import translation
from modules.phrase_manager import PHRASES_PATH, load_phrases
from modules.search import load_synonyms, similar_phrases
from modules.translation import (
    TO_SPANISH,
    Translation,
    TranslationError,
    looks_medical,
    translate,
)

REPLY = {
    "translation": "Cubre la tercera base.",
    "pronunciation": "KOO-breh lah tehr-SEH-rah BAH-seh",
    "alternative": "",
    "notes": "",
    "is_medical": False,
}


@pytest.fixture(autouse=True)
def no_real_key(monkeypatch):
    """Keep tests away from a developer's own .env file and key."""
    monkeypatch.setattr(translation, "load_dotenv", lambda: None)
    for name in ("AI_API_KEY", "AI_BASE_URL", "AI_MODEL"):
        monkeypatch.delenv(name, raising=False)


class FakeClient:
    """Returns a prepared reply, or raises a prepared error."""

    def __init__(self, reply):
        self.reply = reply
        self.requests = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **request):
        self.requests.append(request)
        if isinstance(self.reply, Exception):
            raise self.reply
        content = self.reply if isinstance(self.reply, str) else json.dumps(self.reply)
        message = SimpleNamespace(content=content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def run(reply=REPLY, text="Cover third base.", region="Dominican"):
    client = FakeClient(reply)
    return translate(text, TO_SPANISH, region, client), client


def api_error(kind, code):
    request = httpx2.Request("POST", "https://example.com")
    response = httpx2.Response(code, request=request)
    return kind("details that staff should not see", response=response, body=None)


def test_translation_is_labelled_ai():
    result, _ = run()
    assert result.translation == "Cubre la tercera base."
    assert result.status == "ai"


def test_status_can_not_be_set_to_verified():
    with pytest.raises(TypeError):
        Translation("a", TO_SPANISH, "b", "", "", "", False, status="verified")
    result, _ = run()
    with pytest.raises(AttributeError):
        result.status = "verified"


def test_a_reply_that_claims_to_be_verified_is_still_ai():
    result, _ = run(REPLY | {"status": "verified", "verified": True})
    assert result.status == "ai"


def test_request_describes_baseball_and_the_region():
    _, client = run(region="Venezuelan")
    system, user = client.requests[0]["messages"]
    assert "baseball" in system["content"]
    assert "Venezuela" in system["content"]
    assert user["content"] == "Cover third base."


def test_translating_does_not_change_the_library():
    before = PHRASES_PATH.read_bytes()
    run(text="Does your elbow hurt?")
    assert PHRASES_PATH.read_bytes() == before


def test_missing_key_is_explained():
    with pytest.raises(TranslationError, match="needs an API key"):
        translate("Hello", TO_SPANISH, "Dominican")


@pytest.mark.parametrize(
    "error, message",
    [
        (api_error(openai.AuthenticationError, 401), "did not accept the API key"),
        (api_error(openai.RateLimitError, 429), "usage limit"),
        (api_error(openai.InternalServerError, 500), "returned an error"),
        (
            openai.APITimeoutError(httpx2.Request("POST", "https://example.com")),
            "could not be reached",
        ),
    ],
)
def test_service_errors_become_readable_messages(error, message):
    with pytest.raises(TranslationError, match=message) as caught:
        run(error)
    assert "details" not in str(caught.value)


@pytest.mark.parametrize(
    "reply",
    ["", "not json", "[]", "{}", REPLY | {"translation": " "}, REPLY | {"notes": 5}],
)
def test_unusable_replies_are_rejected(reply):
    with pytest.raises(TranslationError, match="could not be used"):
        run(reply)


@pytest.mark.parametrize("text", ["", "   ", "a" * 301])
def test_bad_input_is_not_sent(text):
    client = FakeClient(REPLY)
    with pytest.raises(TranslationError):
        translate(text, TO_SPANISH, "Dominican", client)
    assert client.requests == []


# Medical safeguards


@pytest.mark.parametrize(
    "text",
    ["My elbow hurts", "He feels dizzy", "Me duele el codo", "¿Tomó la pastilla?"],
)
def test_medical_messages_are_recognized(text):
    assert looks_medical(text)


@pytest.mark.parametrize("text", ["Throw to second", "La práctica empieza a las dos"])
def test_ordinary_messages_are_not_medical(text):
    assert not looks_medical(text)


def test_either_medical_check_is_enough():
    assert run(text="My elbow hurts")[0].is_medical
    assert run(REPLY | {"is_medical": True}, text="Something is wrong")[0].is_medical


def test_medical_message_suggests_library_phrases():
    phrases, _ = load_phrases()
    matches = similar_phrases(
        phrases, "My elbow hurts when I throw", load_synonyms(), True
    )
    assert "Does it hurt when you throw?" in matches["english"].tolist()
    assert "Does your elbow hurt?" in matches["english"].tolist()
    assert matches["is_medical"].all()


# The screen


def translate_screen():
    import streamlit as st

    from modules import translate_page

    page = st.Page(lambda: None, title="Other", url_path="other")
    st.navigation([page], position="hidden")
    translate_page.render(page, page)


def submit(app: AppTest, text: str) -> AppTest:
    app.text_area(key="ai_text").set_value(text)
    return next(b for b in app.button if b.label == "Translate with AI").click().run()


def test_screen_without_a_key_explains_and_offers_no_form():
    app = AppTest.from_function(translate_screen).run()
    assert not app.exception
    assert "not set up" in app.info[0].value
    assert not app.text_area


def test_screen_shows_unverified_label(monkeypatch):
    client = FakeClient(REPLY)
    monkeypatch.setenv("AI_API_KEY", "test")
    monkeypatch.setattr(translation, "_create_client", lambda: client)
    app = submit(AppTest.from_function(translate_screen).run(), "Cover third base.")
    html = " ".join(block.proto.body for block in app.get("html"))
    assert "Cubre la tercera base." in html
    assert "AI Generated – Unverified" in html
    assert "Human Verified" not in html


def test_medical_message_is_not_sent_until_confirmed(monkeypatch):
    client = FakeClient(REPLY | {"translation": "Me duele el codo."})
    monkeypatch.setenv("AI_API_KEY", "test")
    monkeypatch.setattr(translation, "_create_client", lambda: client)
    app = submit(AppTest.from_function(translate_screen).run(), "My elbow hurts")
    assert client.requests == []
    assert "medical" in app.warning[0].value

    next(b for b in app.button if b.label == "Translate with AI anyway").click().run()
    assert not app.exception
    assert len(client.requests) == 1
    html = " ".join(block.proto.body for block in app.get("html"))
    assert "not a diagnosis" in html
