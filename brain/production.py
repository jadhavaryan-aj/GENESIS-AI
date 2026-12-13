import json
import re
from typing import Annotated

from pydantic import Field, model_validator

from .agents import Output
from .routing import Recommendation
from .schemas import ID, Schema, Text
from .workflows import Workflow

Ms = Annotated[int, Field(ge=0, strict=True)]


class Request(Schema):
    brief: Text
    duration_ms: Ms | None = None
    budget_usd: float = Field(0, ge=0, le=0)

    @model_validator(mode="after")
    def timing(self):
        match = re.search(
            r"(?i)\b(\d+)(?:[ -]*)(seconds?|secs?|s|minutes?|mins?)\b", self.brief
        )
        length = (
            int(match[1]) * (60000 if match[2].lower().startswith("m") else 1000)
            if match
            else None
        )
        if length and self.duration_ms is not None and self.duration_ms != length:
            raise ValueError("Conflicting duration")
        if self.duration_ms is None:
            self.duration_ms = 40000 if length is None else length
        if not 5000 <= self.duration_ms <= 600000:
            raise ValueError("Choose 5 to 600 seconds")
        return self


class Project(Schema):
    id: ID
    request: Request
    workflow: Workflow


class Character(Schema):
    id: ID
    name: Text
    role: Text
    style: Text
    proportions: Text
    face: Text
    hair: Text
    clothing: Text
    accessories: list[str]
    primary: list[str]
    secondary: list[str]
    personality: Text
    references: list[ID] = []
    rules: list[Text]
    disallowed: list[Text]
    history: list[ID]


class Shot(Schema):
    framing: Text
    movement: Text


class Segment(Schema):
    start: Ms
    end: Ms
    text: Text

    @model_validator(mode="after")
    def times(self):
        if self.end <= self.start:
            raise ValueError("Reversed timing")
        return self


class Narration(Segment):
    delivery: Text


class Caption(Segment):
    animation: Text


class Audio(Schema):
    music: Text
    effect: Text


class Asset(Schema):
    id: ID
    description: Text


class Scene(Schema):
    id: ID
    start: Ms
    end: Ms
    duration: Ms
    visual: Text
    characters: dict[ID, dict[str, str]]
    location: Text
    camera: Shot
    lighting: Text
    image_prompt: Text
    video_prompt: Text
    narration: Narration
    caption: Caption
    sound: Audio
    transition: Text
    dependencies: list[ID]

    @model_validator(mode="after")
    def timeline(self):
        if (
            self.end - self.start != self.duration
            or not self.duration
            or any(
                not self.start <= s.start < s.end <= self.end
                for s in (self.narration, self.caption)
            )
        ):
            raise ValueError("Invalid scene timing")
        return self


class Story(Schema):
    title: Text
    scenes: list[Scene] = Field(min_length=1, max_length=100)


class Budget(Schema):
    api_usd: float = Field(0, ge=0, le=0)
    scope: str = "Planning API fees only. Production costs unknown."


class Evaluation(Schema):
    scores: dict[str, Annotated[int, Field(ge=0, le=100)] | None]
    observations: dict[str, str]
    weights: dict[str, int]
    assessed_score: float | None
    threshold: int
    passed: bool | None


class Plan(Schema):
    agent_outputs: dict[str, Output] = {}
    project: Project
    story: Story
    characters: list[Character]
    assets: list[Asset]
    advice: Text
    recommendations: list[Recommendation]
    budget: Budget
    quality: Evaluation
    sources: list[str]
    mode: str = "Deterministic simulated draft. No media generated."

    @model_validator(mode="after")
    def validate_plan(self):
        cursor = 0
        ids = set()
        for s in self.story.scenes:
            if (
                s.start != cursor
                or s.id in ids
                or not set(s.dependencies) <= {a.id for a in self.assets}
            ):
                raise ValueError("Timeline gap, duplicate scene or unknown asset")
            cursor = s.end
            ids.add(s.id)
        if cursor != self.project.request.duration_ms or continuity(
            self.characters, self.story.scenes
        ):
            raise ValueError("Duration or character mismatch")
        return self

    def markdown(self):
        out = [
            f"# {self.story.title}",
            self.mode,
            self.project.request.brief,
            f"Workflow [[{self.project.workflow.name}]] · {self.project.request.duration_ms} ms · API fees USD 0",
            self.advice,
        ]
        for c in self.characters:
            out += ["## Character · " + c.name, c.model_dump_json()]
        for s in self.story.scenes:
            out += [
                f"## {s.id} · {s.start}–{s.end} ms",
                s.visual,
                f"{s.camera.framing}, {s.camera.movement}. {s.lighting}",
                f"> {s.narration.text}",
                s.narration.delivery + " · " + s.caption.animation,
                s.sound.music + " · " + s.sound.effect + " · " + s.transition,
                "**Image** " + s.image_prompt,
                "**Motion** " + s.video_prompt,
            ]
        if self.agent_outputs:
            out += ["## Agent contributions"]
            for role, result in self.agent_outputs.items():
                out += ["### " + role, "Vault notes · " + ", ".join(result.sources)]
                out += [
                    f"- **{k}** · {v}" for k, v in json.loads(result.artifact).items()
                ]
        out += [
            "## Routing",
            *[
                str(r.selected or "Blocked") + " — " + r.reason
                for r in self.recommendations
            ],
            "## Checks",
            *[f"- {k} · {v}" for k, v in self.quality.observations.items()],
            "## Evidence",
            *self.sources,
        ]
        return "\n\n".join(out)


def continuity(characters, scenes):
    profiles = {c.id: c.model_dump() for c in characters}
    return [
        (s.id, id)
        for s in scenes
        for id, attrs in s.characters.items()
        if id not in profiles or any(profiles[id].get(k) != v for k, v in attrs.items())
    ]


rubric = {
    "requirements": 20,
    "structure": 15,
    "continuity": 15,
    "feasibility": 10,
    "duration": 10,
    "visual": 10,
    "alignment": 10,
    "budget": 10,
}


def evaluate(req, scenes, chars, threshold, weights=None):
    weights = weights or rubric
    if (
        set(weights) != set(rubric)
        or any(x < 0 for x in weights.values())
        or not sum(weights.values())
    ):
        raise ValueError("Invalid rubric weights")
    checks = {
        "duration": (
            sum(s.duration for s in scenes) == req.duration_ms,
            "Total milliseconds match brief",
        ),
        "continuity": (
            not continuity(chars, scenes),
            "Structured character attributes agree",
        ),
        "alignment": (
            all(
                (s.caption.text, s.caption.start, s.caption.end)
                == (s.narration.text, s.narration.start, s.narration.end)
                for s in scenes
            ),
            "Text and cue boundaries agree",
        ),
        "budget": (req.budget_usd == 0, "Planning restricted to zero API fees"),
    }
    scores = {k: 100 * int(checks[k][0]) if k in checks else None for k in weights}
    obs = {
        k: ("Pass · " if checks[k][0] else "Fail · ") + checks[k][1]
        if k in checks
        else "Not assessed. Requires creative review."
        for k in weights
    }
    total = sum(weights[k] for k, v in scores.items() if v is not None)
    score = (
        sum(weights[k] * (v or 0) for k, v in scores.items()) / total if total else None
    )
    return Evaluation(
        scores=scores,
        observations=obs,
        weights=weights,
        assessed_score=score,
        threshold=threshold,
        passed=score >= threshold if total else None,
    )
