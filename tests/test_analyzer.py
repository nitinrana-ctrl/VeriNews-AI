import json

import pytest
from streamlit.testing.v1 import AppTest

import analyzer
import generator


def test_languages():
    assert analyzer.detect_language("The council approved the budget.") == "English"
    assert analyzer.detect_language("सरकार ने नई योजना की घोषणा की।") == "Hindi"
    assert analyzer.detect_language("ਸਰਕਾਰ ਨੇ ਨਵੀਂ ਯੋਜਨਾ ਦਾ ਐਲਾਨ ਕੀਤਾ।") == "Punjabi"
    assert analyzer.detect_language("123") == "Unsupported"


@pytest.mark.parametrize("url", ["ftp://x.com", "http://127.0.0.1", "http://192.168.1.1/a", "abc"])
def test_unsafe_urls_rejected(url):
    with pytest.raises(ValueError):
        analyzer.extract_article(url)


def test_invented_quotes_removed(monkeypatch):
    reply = {"political_leaning": "Unclear", "media_bias": "Low", "reason": "r",
             "evidence": [{"quote": "real words"}, {"quote": "made up"}]}
    monkeypatch.setattr(generator, "_generate", lambda p: json.dumps(reply))
    assert analyzer.analyze_bias("some real words here")["evidence"] == [{"quote": "real words"}]


def test_page_with_hindi(monkeypatch):
    monkeypatch.setattr(generator, "_generate", lambda p: "The government announced a new plan today.")
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    at.text_area[0].input("सरकार ने नई योजना की घोषणा की।")
    at.button[0].click().run()
    assert not at.exception
    assert any("Hindi" in m.value for m in at.markdown)


def test_extracts_article(monkeypatch):
    body = "The city council approved the new road budget on Tuesday after a long debate. " * 6
    page = f"<html><head><title>Budget passes</title></head><body><article><p>{body}</p></article></body></html>"

    class Raw:
        def read(self, *a, **k):
            return page.encode()

    class Reply:
        is_redirect, raw = False, Raw()

        def raise_for_status(self):
            pass

    monkeypatch.setattr(analyzer, "_check_url", lambda url: None)
    monkeypatch.setattr(analyzer.requests, "get", lambda *a, **k: Reply())
    article = analyzer.extract_article("https://news.example/a")
    assert article["title"] == "Budget passes" and "road budget" in article["text"]
