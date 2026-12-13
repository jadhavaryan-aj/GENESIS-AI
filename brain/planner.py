import json
import re

from .agents import Input, Task
from .knowledge import Index
from .memory import atomic, lock, redact, safe
from .production import (
    Asset,
    Audio,
    Budget,
    Caption,
    Character,
    Narration,
    Plan,
    Project,
    Request,
    Scene,
    Shot,
    Story,
    evaluate,
)
from .providers import Brief, provider
from .reasoning import generate_plan
from .routing import Model, Recommendation, Route, candidates, recommend
from .schemas import metadata, now
from .workflows import classify, workflows

DEMO = "Create a 40-second cinematic Roblox horror story for YouTube Shorts. Use a consistent protagonist, suspenseful narration, an abandoned town, animated captions and background music. Do not use any paid API."
beats = [
    (
        "A dead street clock flashes 00:01 as Nia enters the square.",
        "The town had been empty for years. Then it counted down.",
        "wide",
        "descend behind Nia",
        "cold moonlight",
        "one relay click",
    ),
    (
        "A payphone rings. Nia lifts the receiver with her left hand.",
        "The voice on the line was mine.",
        "medium profile",
        "track right",
        "cyan booth spill",
        "two metallic rings",
    ),
    (
        "Her brass compass points straight at the boarded station.",
        "It whispered, ‘Whatever you do, don't let me out.’",
        "insert",
        "rack focus to station",
        "amber reflection",
        "a breath through static",
    ),
    (
        "A second yellow sleeve pushes through a crack in the station door.",
        "I knew that sleeve. I knew that shaking hand.",
        "over shoulder",
        "creep forward",
        "thin backlight",
        "timber strains",
    ),
    (
        "Nia drops the phone. Behind the glass, her reflection keeps talking.",
        "I ran. My reflection stayed to answer the phone.",
        "close reflection",
        "hold as Nia exits",
        "cyan fades to black",
        "dial tone cuts to silence",
    ),
]


def draft(i, req):
    horror = i in (2, 4)
    rows = (
        beats
        if horror
        else [
            (v + " · " + req.brief[:120], line, cam, move, light, fx)
            for (v, line), (_, _, cam, move, light, fx) in zip(
                [
                    ("Establish the subject", "What changes if we look closer?"),
                    ("Isolate the key detail", "Start with the smallest detail."),
                    ("Show the obstacle", "Here is where things get complicated."),
                    (
                        "Demonstrate the change",
                        "Watch what happens when we change one thing.",
                    ),
                    ("Return to the opening frame", "Now look at the beginning again."),
                ],
                beats,
            )
        ]
    )
    style = "block-based" if i in (2, 3) else "stylized"
    char = Character(
        id="nia",
        name="Nia",
        role="protagonist",
        style=style,
        proportions="square head and rectangular limbs"
        if i in (2, 3)
        else "compact silhouette",
        face="freckled cheeks",
        hair="black bob",
        clothing="yellow raincoat",
        accessories=["brass compass"],
        primary=["yellow"],
        secondary=["black"],
        personality="curious but wary",
        rules=["keep compass on right wrist"],
        disallowed=["costume swaps"],
        history=[f"s{k + 1}" for k in range(len(rows))],
    )
    scenes = []
    for k, (v, line, cam, move, light, fx) in enumerate(rows):
        start, end = [req.duration_ms * n // len(rows) for n in (k, k + 1)]
        loc = "abandoned town" if horror else "brief setting"
        cue = dict(start=start, end=end - 150, text=line)
        profile = {
            key: getattr(char, key)
            for key in ("style", "hair", "clothing", "face", "proportions")
        }
        image = f"Vertical 9x16, {loc}, {cam}, {light}. Nia, {', '.join(profile.values())}, brass compass on right wrist. {v}"
        scenes.append(
            Scene(
                id=char.history[k],
                start=start,
                end=end,
                duration=end - start,
                visual=v,
                characters={"nia": profile},
                location=loc,
                camera=Shot(framing=cam, movement=move),
                lighting=light,
                image_prompt=image,
                video_prompt=f"{image} {move} over {end - start} ms, preserve silhouette.",
                narration=Narration(
                    **cue,
                    delivery="Suspenseful close whisper, pause at punctuation"
                    if horror
                    else "Measured explanatory voice",
                ),
                caption=Caption(
                    **cue, animation="Animate active word in amber on dark lower third"
                ),
                sound=Audio(
                    music="Low bowed drone ducked under speech"
                    if horror
                    else "Soft pulse under voice",
                    effect=fx if horror else "Soft cue on cut",
                ),
                transition="cut" if k < 4 else "fade to black",
                dependencies=["portrait", "bed"],
            )
        )
    return char, scenes


class Planner(Index):
    def init(self):
        super().init(workflows, candidates())
        return self.index()

    def graph_index(self, fresh, errors):
        super().graph_index(fresh, errors)
        self.db.execute("delete from models")
        for path, (m, b, *_) in fresh.items():
            if m.type != "model":
                continue
            try:
                model = Model.model_validate_json(b.split("```json")[1].split("```")[0])
                if model.id != m.id:
                    raise ValueError()
                self.db.execute(
                    "insert into models values(?,?)", (m.id, model.model_dump_json())
                )
            except (ValueError, IndexError):
                errors.append([path, "Invalid model record"])

    def models(self):
        return [
            Model.model_validate_json(r[0])
            for r in self.db.execute("select data from models")
        ]

    def route(self, r):
        # Vault records can restrict eligibility, never enable execution.
        trusted = {m.id: m for m in candidates() if m.verified}
        records = self.models()
        for m in records:
            if trusted.get(m.id) != m:
                m.verified = False
        rec = recommend(r, records)
        self.audit("recommend", rec.model_dump_json())
        return rec

    def plan(self, req: Request, example=False, cancel=None):
        if redact(req.brief) != req.brief:
            raise ValueError("Remove credentials from brief")
        with lock:
            task = Task(self)
            try:
                return self.build(task, req, example, cancel)
            except Exception as e:
                if task.history[-1] not in ("FAILED", "CANCELLED"):
                    task.move("FAILED", {"error": type(e).__name__})
                raise

    def build(self, t, req, example, cancel):
        t.move("VALIDATED")
        i = classify(req.brief)
        wf = workflows[i][1]
        t.move("CLASSIFIED")
        query = " ".join(
            x
            for x in re.findall(r"\w+", req.brief.lower())
            if len(x) > 3
            and x not in ("create", "with", "from", "story", "short", "consistent")
        )
        # Live agents retrieve their own evidence at dispatch.
        evidence = (
            self.context(query, brief=req.brief) if self.cfg.provider == "mock" else ""
        )
        t.move("CONTEXT_RETRIEVED")
        t.move("PLANNING")
        routes = [
            (
                Recommendation(
                    selected=self.cfg.model,
                    reason="Configured local Ollama planning model. Zero API charge.",
                    excluded={},
                )
                if self.cfg.provider == "ollama"
                else self.route(Route())
            ),
            self.route(
                Route(
                    category="Image" if i >= 8 else "Video",
                    output="image" if i >= 8 else "video",
                    modality="visual",
                    duration_ms=0 if i >= 8 else req.duration_ms,
                )
            ),
        ]
        local = self.cfg.provider == "ollama"
        if local:
            char, scenes, quality, outputs, director = generate_plan(
                self, t, req, wf, routes, cancel
            )
            title = director["title"]
            advice = director["direction"]
            sources = list(
                dict.fromkeys(key for out in outputs.values() for key in out.sources)
            )
        else:
            char, scenes, quality, outputs = self.mock_stages(
                t, req, i, evidence, routes, wf, cancel
            )
            title = "The Last Call" if i in (2, 4) else wf.purpose
            advice = outputs["Master Director"].artifact
            sources = [
                k
                for k in re.findall(r"^\[([\w-]+)\]", evidence, re.MULTILINE)
                if self.db.execute("select 1 from notes where id=?", (k,)).fetchone()
            ]
        t.move("EVALUATING")
        plan = Plan(
            project=Project(id=t.id, request=req, workflow=wf),
            story=Story(title=title, scenes=scenes),
            characters=[char],
            assets=[
                Asset(id="portrait", description="Original character sheet required")
            ]
            + (
                [Asset(id="bed", description="Cleared music required")]
                if any("bed" in scene.dependencies for scene in scenes)
                else []
            ),
            advice=advice,
            agent_outputs=outputs if local else {},
            **(
                {
                    "mode": f"Agent drafts by local Ollama ({self.cfg.model}). "
                    "Python-validated timeline. No media generated."
                }
                if self.cfg.provider == "ollama"
                else {}
            ),
            recommendations=routes,
            budget=Budget(),
            quality=quality,
            sources=sources,
        )
        md = plan.markdown()
        if redact(md) != md:
            raise ValueError("Potential secret in draft")
        for ext, data in [("json", plan.model_dump_json(indent=2)), ("md", md)]:
            atomic(safe(self.r, f"exports/{t.id}.{ext}"), data.encode(), "")

        def save(folder, title, kind, body):
            m = metadata(title + " " + t.id[:8], kind, "planning", project=t.id)
            if kind != "project":
                body += f"\n\nrelated:: [[{project_note}|{plan.story.title}]]"
            return self.record(folder, m, body)

        note_title = re.sub(r"[^\w .()&-]", "", title)[:90].strip() or "Draft"
        project_note = save(
            "09-PROJECTS/" + ("Examples" if example else "Active"),
            note_title,
            "project",
            md
            + "\n\n## Reading list\n"
            + "\n".join("- [[" + self.note(key)["path"][:-3] + "]]" for key in sources),
        )
        save(
            "10-CHARACTERS/Character Profiles",
            "Lead" if local else "Nia",
            "character",
            char.model_dump_json(indent=2),
        )
        save(
            "08-MEMORY/Project Context",
            "Project",
            "episodic",
            f"Task {t.id} drafted [[{wf.name}]]. No media produced.",
        )
        reason = (
            f"Task {t.id} selected [[{wf.name}]] by keyword classification. Alternative workflows: "
            + ", ".join(w.name for _, w in workflows if w != wf)
            + f". Zero API budget. Evidence {sources}. {routes[0].reason}. Outcome draft exported at {now().isoformat()}."
        )
        did = save(
            "13-DECISIONS/Workflow Selection", "Workflow decision", "decision", reason
        )
        self.db.execute("insert into decisions values(?,?,?)", (did, t.id, reason))
        save(
            "14-EVALUATION/Test Results",
            "Plan checks",
            "evaluation",
            quality.model_dump_json(indent=2),
        )
        save(
            "12-EXPERIENCES/Quality Evaluations",
            "Draft experience",
            "experience",
            f"Draft {t.id} exported. Deterministic checks {quality.observations}. Awaiting feedback.",
        )
        self.index()
        t.move("PLAN_READY", plan.model_dump(mode="json"))
        return plan

    def mock_stages(self, t, req, i, evidence, routes, wf, cancel):
        char, scenes = draft(i, req)
        quality = evaluate(req, scenes, [char], self.cfg.threshold, self.cfg.rubric)
        artifacts = {
            "Research Agent": evidence[:3500] or "No matching local evidence",
            "Character Manager": char.model_dump_json(),
            "Scriptwriter": [s.narration.text for s in scenes],
            "Storyboard Artist": [s.visual for s in scenes],
            "Cinematographer": [s.camera.model_dump() for s in scenes],
            "Visual Specialist": [s.image_prompt for s in scenes],
            "Audio Specialist": [s.sound.model_dump() for s in scenes],
            "Caption Specialist": [s.caption.model_dump() for s in scenes],
            "Video Editor": [s.end for s in scenes],
            "Thumbnail Specialist": scenes[-1].image_prompt,
            "Model Router": [r.model_dump() for r in routes],
            "Budget Manager": Budget().model_dump(),
            "Quality Controller": quality.model_dump(),
        }
        outputs = {}
        for stage in wf.stages:
            name = stage.agent

            def execute(x, role=name):
                if role == "Master Director":
                    return {
                        "artifact": provider(self.cfg)
                        .generate_structured(Brief(prompt=x.task, evidence=evidence))
                        .suggestion
                    }
                return {"artifact": json.dumps(artifacts[role], ensure_ascii=False)}

            outputs[name] = t.run(
                name,
                Input(
                    task=req.brief,
                    context=" ".join(outputs[d].artifact for d in stage.needs),
                ),
                execute,
                cancel,
            )
        return char, scenes, quality, outputs
