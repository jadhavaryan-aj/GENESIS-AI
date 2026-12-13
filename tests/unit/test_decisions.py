import pytest

from brain.decisions import choices, render
from brain.providers import Ollama


def test_caption_options_enforced_by_service(s, monkeypatch):
    s.cfg.model = "qwen3.5:0.8b"
    role = "Caption Specialist"
    options = choices(role, 5)

    def request(path, payload):
        assert path == "/api/generate"
        for key, values in options.items():
            assert payload["format"]["properties"][key]["enum"] == list(values)
        return {"response": "{}"}

    monkeypatch.setattr(Ollama, "request", lambda self, *args: request(*args))
    Ollama(s.cfg).generate_role(role, "style", list(options), {"scene_count": 5})
    draft = {k: v[0] for k, v in options.items()}
    assert len(render(role, 5, {}, draft)) == 5
    draft["placement_2"] = "Repeat dialogue"
    with pytest.raises(ValueError):
        render(role, 5, {}, draft)


def test_router_keeps_actual_decision():
    role = "Model Router"
    policy = [{"selected": "local"}, {"selected": None, "reason": "Unknown price"}]
    inputs = {"policy": policy}
    for key in choices(role, 1)["priority"]:
        out = render(role, 1, inputs, {"priority": key})
        assert "Blocked" in out["assessment"] and "Unknown price" in out["assessment"]
    with pytest.raises(ValueError):
        render(role, 1, inputs, {"priority": "cost", "selected": "override"})
    policy[1] = {"selected": "candidate", "reason": "Reviewed"}
    assert (
        "Candidate candidate"
        in render(role, 1, inputs, {"priority": "license"})["assessment"]
    )


def test_budget_rejects_unapproved_advice():
    with pytest.raises(ValueError):
        render("Budget Manager", 1, {}, {"risk": "Send a payment"})
