import json

import pytest

from brain.agents import agents
from brain.decisions import choices
from brain.production import Request
from brain.providers import Ollama
from brain.reasoning import evidence_for, roles
from brain.service import Experience


@pytest.fixture
def local(s, add, monkeypatch):
    add("Lighting", "A distinctive lantern lights this room.", id="lamp")
    add("Opening Hooks", "Begin with a visible contradiction.", id="hooks")
    s.index()
    s.cfg.provider = "ollama"
    s.cfg.model = "qwen3.5:0.8b"
    calls = {}

    def generate(self, role, instruction, fields, data):
        calls[role] = data
        options = choices(role, data["scene_count"])
        if options:
            return {key: options[key][0] for key in fields}
        return {key: f"{role} generated {key}" for key in fields}

    monkeypatch.setattr(Ollama, "generate_role", generate)
    return calls


def test_every_role(s, local):
    p = s.plan(Request(brief="Plan 40 seconds of Lighting"))
    assert p.story.title == "Master Director generated title"
    assert p.characters[0].name == "Character Manager generated name"
    assert p.story.scenes[-1].narration.text == "Scriptwriter generated line_5"
    assert p.story.scenes[0].caption.text == p.story.scenes[0].narration.text
    assert p.story.scenes[0].camera.framing == "Cinematographer generated framing_1"
    assert p.story.scenes[-1].end == 40000
    assert p.budget.api_usd == 0 and p.recommendations[1].selected is None
    assert p.quality.scores["visual"] is None
    assert len(p.agent_outputs) == 14
    assert "Scriptwriter generated line_1" in json.dumps(
        local["Storyboard Artist"]["previous"]
    )
    assert "Thumbnail Specialist generated cover" in p.markdown()
    proposal = s.feedback(
        Experience(task=p.project.id, observation="Slow", feedback="Cut opening")
    )
    assert (
        proposal.lesson == "Learning Agent generated lesson"
        and proposal.status == "pending"
    )
    assert not s.search("generated", kind="lesson")
    assert set(local) == set(agents) == set(roles)
    assert all("lantern" in call["vault"]["lamp"] for call in local.values())
    assert len(s.task(p.project.id)["runs"]) == 15
    assert "Learning Agent generated test" in s.note(proposal.id)["body"]
    s.decide(proposal.id, "approved")
    assert s.search("generated", kind="lesson")


def test_still(s, local):
    p = s.plan(Request(brief="Lighting thumbnail"))
    assert len(p.story.scenes) == 1
    assert "Audio Specialist" not in local
    assert p.story.scenes[0].dependencies == ["portrait"]


def test_topic_and_brief_exclude_incidental_words(s, add):
    add(
        "Camera Angles",
        "Plan a short from the same angle with an empty frame.",
        id="angle",
    )
    add("Suspense", "Show a clue.", id="clue")
    add("Prompt Structure", "Name the action.", id="prompt")
    s.index()
    examples = evidence_for(
        s, "Visual Specialist", "Plan a short from an empty boat with suspense."
    )
    assert set(examples) == {"clue", "prompt"}
    s.cfg.context_limit = 10
    assert (
        sum(map(len, evidence_for(s, "Visual Specialist", "Use Suspense").values()))
        <= 10
    )


def test_no_sources_fail_closed(s, monkeypatch):
    s.cfg.provider = "ollama"
    s.cfg.retries = 0
    monkeypatch.setattr(Ollama, "generate_role", lambda *_: pytest.fail("No evidence"))
    with pytest.raises(ValueError, match="Master Director failed"):
        s.plan(Request(brief="mystery"))


def test_lesson_enters_context_only_while_approved(s, local):
    plan = s.plan(Request(brief="Lighting"))
    proposal = s.feedback(
        Experience(
            task=plan.project.id,
            observation="Dim set",
            feedback="Improve visibility",
            hypothesis="Lighting should separate the silhouette",
        )
    )

    def context():
        return evidence_for(s, "Cinematographer", "Lighting")

    key = "lesson-" + proposal.id
    assert key not in context()
    s.decide(proposal.id, "approved")
    assert "separate the silhouette" in context()[key]
    s.decide(proposal.id, "rolled-back")
    assert key not in context()


def test_operator_controls_learning(s, local):
    p = s.plan(Request(brief="Lighting"))
    result = s.feedback(
        Experience(
            task=p.project.id,
            observation="Dim",
            feedback="Add detail",
            hypothesis="Test a rim light",
        )
    )
    assert result.lesson == "Test a rim light"
    assert "Learning Agent generated lesson" in s.note(result.id)["body"]
    s.decide(result.id, "rejected")
    assert not s.search("light", kind="lesson")


def test_failure_never_substitutes_mock(s, local, monkeypatch):
    monkeypatch.setattr(Ollama, "generate_role", lambda *_: {"title": "incomplete"})
    with pytest.raises(ValueError, match="Master Director failed"):
        s.plan(Request(brief="Lighting"))
    assert s.db.execute("select state from tasks").fetchone()[0] == "FAILED"
    assert not s.search(kind="project")
    assert not list((s.r / "exports").glob("*.json"))
