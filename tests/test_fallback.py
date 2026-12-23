from types import SimpleNamespace

import generator


class Failure(Exception):
    def __init__(self, code):
        self.code = code


def setup(monkeypatch, behaviour):
    calls = []

    def client(api_key, **kwargs):
        def generate_content(model, contents):
            calls.append((model, api_key))
            return SimpleNamespace(text=behaviour(model, api_key))

        return SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))

    settings = {"GEMINI_API_KEYS": "a,b", "GEMINI_MODEL": "m1", "GEMINI_FALLBACK_MODELS": "m2"}
    monkeypatch.setattr(generator, "_setting", settings.get)
    monkeypatch.setattr(generator.genai, "Client", client)
    return calls


def test_next_key_after_limit(monkeypatch):
    def behaviour(model, key):
        if key == "a":
            raise Failure(429)
        return "ok"

    calls = setup(monkeypatch, behaviour)
    assert generator._generate("x") == "ok" and calls == [("m1", "a"), ("m1", "b")]


def test_missing_model_skips_to_backup(monkeypatch):
    def behaviour(model, key):
        if model == "m1":
            raise Failure(404)
        return "ok"

    calls = setup(monkeypatch, behaviour)
    assert generator._generate("x") == "ok" and calls == [("m1", "a"), ("m2", "a")]


def test_all_fail(monkeypatch):
    def behaviour(model, key):
        raise Failure(503)

    calls = setup(monkeypatch, behaviour)
    assert "busy" in generator._generate("x") and len(calls) == 4
