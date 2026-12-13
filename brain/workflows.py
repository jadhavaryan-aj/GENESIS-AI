from pydantic import Field, model_validator

from .agents import agents
from .schemas import Schema, Text


class Stage(Schema):
    agent: Text
    needs: list[str]
    output: Text
    check: Text


class Workflow(Schema):
    name: Text
    purpose: Text
    required: list[Text]
    optional: list[Text] = ["reference IDs", "style"]
    constraints: list[Text]
    stages: list[Stage] = Field(min_length=1, max_length=15)
    failure: str = "Stop at the failed stage and review recorded inputs before retry."
    approval: str = (
        "Approve the brief and inspect the final draft before any production."
    )
    final: str = "Markdown and JSON planning package"

    @model_validator(mode="after")
    def validate_order(self):
        done = set()
        for s in self.stages:
            if s.agent not in agents or s.agent in done or not set(s.needs) <= done:
                raise ValueError("Unknown or unordered stage")
            done.add(s.agent)
        return self

    def describe(self):
        return (
            "\n\n".join(
                f"**{k}**  " + str(v)
                for k, v in self.model_dump().items()
                if k != "stages"
            )
            + "\n\n## Sequence\n"
            + "\n".join(
                f"{i}. {s.agent} after {', '.join(s.needs) or 'brief'} → {s.output}. Check {s.check}."
                for i, s in enumerate(self.stages, 1)
            )
        )


specs = [
    ("YouTube Shorts", "Open on a vertical hook", "payoff visible on mute"),
    ("Instagram Reels", "Plan a looping reveal", "cover crop and last frame match"),
    (
        "Roblox Stories",
        "Stage a block-style horror mystery",
        "fixed protagonist and spatial threat",
    ),
    ("Minecraft Stories", "Build a grid-based survival arc", "consistent inventory"),
    ("Horror Stories", "Delay a cinematic threat", "motivate each shadow"),
    ("Advertisements", "Demonstrate a product benefit", "claims require evidence"),
    ("Educational Explainers", "Show one worked example", "verify the explanation"),
    ("Documentaries", "Trace a question through evidence", "identify reconstructions"),
    ("Image Generation", "Design a single illustration", "one focal subject"),
    (
        "Thumbnail Generation",
        "Compress the premise into a cover",
        "legible at small size",
    ),
]


def workflow(i):
    name, purpose, constraint = specs[i]
    stages = []
    for actor, artifact, check in [
        ("Master Director", "brief", "constraints"),
        ("Research Agent", "citations", "sources"),
        ("Character Manager", "identity card", "invariants"),
        ("Scriptwriter", "beats", "payoff"),
        ("Storyboard Artist", "scene sequence", "order"),
        ("Cinematographer", "shots", "direction"),
        ("Visual Specialist", "prompts", "style"),
        ("Audio Specialist", "mix", "clarity"),
        ("Caption Specialist", "cue sheet", "alignment"),
        ("Video Editor", "timeline", "duration"),
        ("Thumbnail Specialist", "cover", "readability"),
        ("Model Router", "candidates", "availability"),
        ("Budget Manager", "estimate", "zero spend"),
        ("Quality Controller", "rubric", "unassessed criteria"),
    ]:
        if i >= 8 and actor in [
            "Audio Specialist",
            "Caption Specialist",
            "Video Editor",
        ]:
            continue
        stages.append(
            Stage(
                agent=actor,
                needs=[stages[-1].agent] if stages else [],
                output=artifact,
                check=check,
            )
        )
    return name, Workflow(
        name=name + " Workflow",
        purpose=purpose,
        required=["subject brief"],
        constraints=[constraint, "planning only", "no paid calls"],
        stages=stages,
    )


workflows = [workflow(i) for i in range(10)]


def classify(q):
    return next(
        (
            i
            for word, i in [
                ("thumbnail", 9),
                ("roblox", 2),
                ("minecraft", 3),
                ("reel", 1),
                ("documentary", 7),
                ("explain", 6),
                ("advert", 5),
                ("product", 5),
                ("image", 8),
                ("horror", 4),
            ]
            if word in q.lower()
        ),
        0,
    )
