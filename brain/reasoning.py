"""Role-specific vault retrieval and bounded local creative planning."""

import json
import re
from dataclasses import dataclass

from .agents import Input, Output, agents
from .decisions import POLICY_ROLES, choices, render
from .memory import redact
from .production import Audio, Caption, Character, Narration, Scene, Shot, evaluate
from .providers import role_provider


@dataclass(frozen=True)
class Role:
    topic: str
    instruction: str
    fields: str
    per_scene: str = ""
    context: tuple[str, ...] = ()

    def keys(self, n):
        return self.fields.split() + [
            f"{key}_{i + 1}" for i in range(n) for key in self.per_scene.split()
        ]


roles = {
    "Master Director": Role(
        "Short Form Storytelling",
        "Choose a title, a concrete setting and a distinctive creative direction for this brief.",
        "title location direction",
    ),
    "Research Agent": Role(
        "Narrative Resolution",
        "Identify one relevant idea from the supplied notes and a specific uncertainty to verify. No web claims.",
        "finding uncertainty",
    ),
    "Character Manager": Role(
        "Character Consistency",
        "Design one consistent lead matching the brief, including any requested name and style. Keep descriptions short.",
        "name style proportions face hair clothing accessory primary secondary personality invariant avoid",
    ),
    "Scriptwriter": Role(
        "Short Form Storytelling",
        "Write spoken narration in sequence, one short line per scene. Start with a hook, develop the conflict and resolve it. Keep the same lead.",
        "",
        "line",
        ("Character Manager", "Research Agent"),
    ),
    "Storyboard Artist": Role(
        "Scene Planning",
        "Translate each numbered narration line into a distinct visible action in the same order.",
        "",
        "action",
        ("Character Manager", "Scriptwriter"),
    ),
    "Cinematographer": Role(
        "Cinematic Lighting Fundamentals",
        "Choose framing, one camera move and motivated light for each action. Keep directions short.",
        "",
        "framing movement lighting",
        ("Storyboard Artist",),
    ),
    "Visual Specialist": Role(
        "Prompt Structure",
        "Draft one image prompt and one motion prompt per action. Preserve identity and camera continuity.",
        "",
        "image motion",
        ("Character Manager", "Storyboard Artist", "Cinematographer"),
    ),
    "Audio Specialist": Role(
        "Background Music Balancing",
        "Choose voice delivery and music for the script, and one specific sound effect per scene.",
        "delivery music",
        "effect",
        ("Scriptwriter", "Storyboard Artist"),
    ),
    "Caption Specialist": Role(
        "Vertical Video Composition",
        "Choose readable caption placement, palette and emphasis per shot. Keep the focal action clear. Use the allowed values.",
        "",
        "caption",
        ("Scriptwriter",),
    ),
    "Video Editor": Role(
        "Editing Rhythm",
        "Choose a transition and pacing cue for the end of each numbered shot, including the ending.",
        "",
        "transition",
        ("Scriptwriter", "Storyboard Artist", "Audio Specialist"),
    ),
    "Thumbnail Specialist": Role(
        "Thumbnail Composition",
        "Design one cover showing the story's hook. Explain the composition choice.",
        "cover rationale",
        "",
        ("Character Manager", "Storyboard Artist"),
    ),
    "Model Router": Role(
        "Model Capability Selection",
        "Pick the highest priority evidence check for the supplied media routing decision. Use only the allowed values.",
        "assessment missing",
    ),
    "Budget Manager": Role(
        "Generation Failure Handling",
        "Choose the most relevant cost risk for this production from the allowed values. The spending limit is zero.",
        "risk mitigation",
        "",
        ("Model Router",),
    ),
    "Quality Controller": Role(
        "Visual Continuity",
        "Review these drafts against the brief. Identify a concrete weakness and propose a revision. Do not claim to inspect media or change scores.",
        "weakness revision",
        "",
        (
            "Scriptwriter",
            "Storyboard Artist",
            "Character Manager",
            "Cinematographer",
            "Budget Manager",
        ),
    ),
    "Learning Agent": Role(
        "Scene Planning",
        "Use the observation and user feedback to propose a scoped improvement and a way to test it. Treat it as a hypothesis requiring review.",
        "lesson test",
    ),
}


def evidence_for(service, role, brief):
    """Return only real source IDs and the excerpts actually passed to the model."""
    spec = roles[role]
    # Ignore common brief words that otherwise outweigh a single craft term.
    stop = {
        "about",
        "using",
        "seconds",
        "second",
        "create",
        "make",
        "that",
        "from",
        "with",
        "have",
        "this",
        "into",
        "some",
        "what",
        "when",
        "plan",
        "short",
        "video",
        "story",
        "whose",
        "their",
        "which",
        "will",
        "empty",
    }
    terms = [
        w for w in re.findall(r"\w+", brief.casefold()) if len(w) > 3 and w not in stop
    ]
    query = " ".join(terms) or spec.topic
    hits = service.search(query, kind="knowledge", status="approved", limit=10)
    named = [
        r
        for r in hits
        if re.search(r"(?<!\w)" + re.escape(r["title"]) + r"(?!\w)", brief, re.I)
    ]
    topic = service.search(spec.topic, kind="knowledge", status="approved", limit=10)
    topic.sort(key=lambda r: r["title"].casefold() != spec.topic.casefold())
    topic = [
        r for r in topic if r["section"] != "Related" and r["trust"] != "unverified"
    ]
    lessons = service.search(
        query, kind="lesson", trust="reviewed", status="approved", limit=1
    )
    selected = {}
    remaining = service.cfg.context_limit
    matches = named[:1] + topic[:1] + lessons
    if role in POLICY_ROLES and topic:
        matches = topic[:1] + service.search(
            spec.topic, kind="lesson", trust="reviewed", status="approved", limit=1
        )
    if not matches:
        matches = hits
    for row in matches:
        if (
            row["id"] in selected
            or row["trust"] == "unverified"
            or row["section"] == "Related"
        ):
            continue
        excerpt = redact(row["excerpt"])[:remaining]
        if not excerpt:
            break
        selected[row["id"]] = excerpt
        remaining -= len(excerpt)
    if not selected:
        raise ValueError("No approved vault material. Run brain index.")
    return selected


def invoke(service, role, brief, n, context):
    agent = agents[role]
    agent.permit("draft", "planning", "read")
    spec = roles[role]
    vault = evidence_for(service, role, brief)
    keys = list(choices(role, n)) or spec.keys(n)
    if role in POLICY_ROLES:
        context = {"policy": context["policy"], "api_budget_usd": 0}
    payload = {"brief": brief, "vault": vault, "scene_count": n, "previous": context}
    model = role_provider(service.cfg)
    data = model.generate_role(role, spec.instruction, keys, payload)
    if not isinstance(data, dict) or set(data) != set(keys):
        raise ValueError("Wrong role fields")
    clean = {}
    for k in keys:
        value = data[k]
        if (
            not isinstance(value, str)
            or not value.strip()
            or len(value) > 350
            or redact(value) != value
        ):
            raise ValueError("Invalid draft text")
        # Prevent generated note embeds, wikilinks and raw HTML.
        clean[k] = " ".join(value.translate(str.maketrans("[]<>", "()()")).split())
    clean = render(role, n, context, clean)
    return Output(
        artifact=json.dumps(clean, ensure_ascii=False),
        sources=list(vault),
        model=service.cfg.model,
    )


def assemble(d, req, n):
    identity = d["Character Manager"]
    char = Character(
        id="lead",
        role="protagonist",
        history=[f"s{i + 1}" for i in range(n)],
        **{
            key: identity[key]
            for key in (
                "name",
                "style",
                "proportions",
                "face",
                "hair",
                "clothing",
                "personality",
            )
        },
        accessories=[identity["accessory"]],
        primary=[identity["primary"]],
        secondary=[identity["secondary"]],
        rules=[identity["invariant"]],
        disallowed=[identity["avoid"]],
    )
    profile = {
        k: identity[k]
        for k in ("name", "style", "clothing", "face", "hair", "proportions")
    }
    audio = d.get("Audio Specialist")
    location = d["Master Director"]["location"]
    scenes = []
    for i in range(1, n + 1):
        start, end = req.duration_ms * (i - 1) // n, req.duration_ms * i // n

        def field(role, key):
            return d[role][f"{key}_{i}"]

        line = field("Scriptwriter", "line")
        cue = dict(start=start, end=end - 150, text=line)
        cam = "Cinematographer"
        image = (
            f"{location}. {', '.join(profile.values())}. {identity['invariant']}. "
            + field("Visual Specialist", "image")
        )
        scenes.append(
            Scene(
                id=f"s{i}",
                start=start,
                end=end,
                duration=end - start,
                location=location,
                characters={"lead": profile},
                visual=field("Storyboard Artist", "action"),
                camera=Shot(
                    framing=field(cam, "framing"), movement=field(cam, "movement")
                ),
                lighting=field(cam, "lighting"),
                image_prompt=image,
                video_prompt=field("Visual Specialist", "motion"),
                narration=Narration(
                    **cue, delivery=audio["delivery"] if audio else "Still concept only"
                ),
                caption=Caption(
                    **cue,
                    animation=field("Caption Specialist", "caption")
                    if audio
                    else "Still concept only",
                ),
                sound=Audio(
                    music=audio["music"] if audio else "None",
                    effect=field("Audio Specialist", "effect") if audio else "None",
                ),
                transition=field("Video Editor", "transition") if audio else "Still",
                dependencies=["portrait", "bed"] if audio else ["portrait"],
            )
        )
    return char, scenes


def generate_plan(service, task, req, wf, routes, cancel):
    n = (
        min(5, max(2, req.duration_ms // 8000))
        if any(s.agent == "Video Editor" for s in wf.stages)
        else 1
    )
    drafts = {}
    results = {}
    for stage in wf.stages:
        name = stage.agent
        context = {"workflow": wf.name, "duration_ms": req.duration_ms}
        for key in dict.fromkeys(
            ("Master Director", *roles[name].context, *stage.needs)
        ):
            if key in drafts:
                context[key] = drafts[key]
        if name in ("Budget Manager", "Model Router"):
            context["policy"] = [r.model_dump() for r in routes]
        if name == "Quality Controller":
            char, scenes = assemble(drafts, req, n)
            quality = evaluate(
                req, scenes, [char], service.cfg.threshold, service.cfg.rubric
            )
            context["checks"] = quality.observations

        def run(x, role=name):
            return invoke(service, role, x.task, n, json.loads(x.context))

        out = task.run(
            name,
            Input(task=req.brief, context=json.dumps(context, ensure_ascii=False)),
            run,
            cancel,
        )
        results[name] = out
        drafts[name] = json.loads(out.artifact)
    return char, scenes, quality, results, drafts["Master Director"]
