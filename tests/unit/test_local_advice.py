from brain.providers import Brief, Ollama


def test_named_note_preserves_short_example(s, add):
    body = (
        "A clock strikes in a town without power. " + "Listen closely. " * 5 + "Reveal."
    )
    add("Opening Hooks", body, id="hooks")
    add("Match Cuts", "A clock can match a tunnel. Reveal.", id="cuts")
    s.index()
    assert (
        s.context("opening hooks reveal", brief="Use Opening Hooks.")
        == "[hooks] " + body
    )


def test_local_director_schema(s, monkeypatch):
    model = Ollama(s.cfg.model_copy(update={"model": "qwen3.5:0.8b"}))

    def generate(path, payload):
        assert path == "/api/generate"
        assert payload["format"]["required"] == ["suggestion"]
        assert "clock" in payload["prompt"]
        return {"response": '{"suggestion":"Hold on the clock."}'}

    monkeypatch.setattr(model, "request", generate)
    advice = model.generate_structured(Brief(prompt="Suggest a shot", evidence="clock"))
    assert not advice.simulated and advice.suggestion == "Hold on the clock."
