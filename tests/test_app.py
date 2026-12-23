from streamlit.testing.v1 import AppTest

import generator
from predict import predict_news

NEWS = "The city council voted on Tuesday to approve a new budget for road repairs."


def app():
    return AppTest.from_file("../app.py", default_timeout=60).run()


def test_english_prediction():
    label, confidence = predict_news(NEWS)
    assert "News Detected" in label and 50 <= confidence <= 100


def test_unsupported_input():
    for text in ["सरकार ने नई योजना की घोषणा की।", "ਸਰਕਾਰ ਨੇ ਨਵੀਂ ਯੋਜਨਾ ਦਾ ਐਲਾਨ ਕੀਤਾ।", "123 !!!"]:
        assert predict_news(text)[1] is None


def test_missing_key(monkeypatch):
    monkeypatch.setattr(generator, "_setting", lambda name: None)
    assert "GEMINI_API_KEY" in generator.generate_fake_headline("x", "Neutral")


def test_analyze_and_empty_topic():
    at = app()
    at.text_area[0].input(NEWS)
    at.button[0].click().run()
    at.button[1].click().run()
    assert not at.exception


def test_generated_html_is_escaped(monkeypatch):
    monkeypatch.setattr(generator, "_generate", lambda prompt: "<script>x</script>")
    at = app()
    at.text_input[0].input("topic")
    at.button[1].click().run()
    assert not at.exception
    assert any("&lt;script&gt;" in m.value for m in at.markdown)
