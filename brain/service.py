import json
import platform
import re
import shutil
import sys

import psutil

from . import VERSION
from .memory import atomic, digest, encode, lock, parse, redact, safe
from .planner import Planner
from .providers import Ollama
from .reasoning import invoke
from .schemas import ID, Schema, Text, metadata, now, uid


class Experience(Schema):
    task: ID
    observation: Text
    feedback: Text
    hypothesis: Text | None = None


class Proposal(Schema):
    id: ID
    feedback: ID
    lesson: Text
    status: str
    revision: str


class Failure(Schema):
    component: Text
    symptoms: Text
    context: Text
    error: Text
    cause: str | None = None
    correction: Text
    prevention: Text
    type: Text


class Brain(Planner):
    def task(self, id):
        r = self.db.execute("select * from tasks where id=?", (id,)).fetchone()
        if not r:
            raise KeyError(id)
        return dict(
            id=id,
            state=r["state"],
            history=json.loads(r["history"]),
            result=json.loads(r["result"]),
            runs=[
                dict(x)
                for x in self.db.execute("select * from runs where task=?", (id,))
            ],
        )

    def proposals(self):
        return [Proposal(**dict(r)) for r in self.db.execute("select * from proposals")]

    def feedback(self, x: Experience):
        with lock:
            task = self.task(x.task)
            if task["state"] != "PLAN_READY":
                raise ValueError("Feedback needs a finished draft")
            lesson = redact(" ".join((x.hypothesis or "").split()))
            review = ""
            if self.cfg.provider == "ollama":
                result = task["result"]
                out = invoke(
                    self,
                    "Learning Agent",
                    result["project"]["request"]["brief"],
                    0,
                    {
                        "observation": redact(x.observation),
                        "feedback": redact(x.feedback),
                        "operator_hypothesis": lesson,
                        "checks": result["quality"]["observations"],
                        "script": [
                            scene["narration"]["text"]
                            for scene in result["story"]["scenes"]
                        ],
                    },
                )
                analysis = json.loads(out.artifact)
                lesson = lesson or analysis["lesson"]
                review = f"\n\n## Learning Agent · {out.model}\n{analysis['lesson']}\n\nSuggested test · {analysis['test']}\n\nVault notes · {', '.join(out.sources)}"
                with self.db as db:
                    db.execute(
                        "insert into runs(task,agent,attempt,output) values(?,?,?,?)",
                        (x.task, "learning-agent", 0, out.model_dump_json()),
                    )
            if not lesson:
                raise ValueError("Mock feedback requires a hypothesis")
            for p in self.proposals():
                if p.lesson.casefold() == lesson.casefold():
                    return p
            fid = uid()
            pid = uid()
            related = self.search(lesson, kind="lesson", limit=3)
            body = f"## Observation\n{redact(x.observation)}\n## Feedback\n{redact(x.feedback)}\n## Evaluation\n{task['result']['quality']['observations']}"
            self.record(
                "12-EXPERIENCES/User Feedback",
                metadata(
                    "Feedback " + fid[:8], "feedback", "planning", fid, project=x.task
                ),
                body,
            )
            m = metadata(
                "Proposal " + pid[:8], "proposal", "planning", pid, project=x.task
            )
            m.review_required = True
            m.status = "pending"
            m.trust_level = "unverified"
            m.confidence = 0.3
            self.record(
                "12-EXPERIENCES/Improvement Proposals",
                m,
                f"Evidence [[{fid}]]\n\n## Hypothesis\n{lesson}\n\nReview for conflict with {[r['id'] for r in related]} before approval. One example only.{review}",
            )
            self.index()
            p = Proposal(
                id=pid,
                feedback=fid,
                lesson=lesson,
                status="pending",
                revision=self.note(pid)["hash"],
            )
            with self.db as db:
                db.execute("insert into feedback values(?,?)", (fid, x.task))
                db.execute(
                    "insert into proposals values(?,?,?,?,?)",
                    tuple(p.model_dump().values()),
                )
            self.audit("proposed", pid)
            return p

    def decide(self, id, action):
        with lock:
            p = next((x for x in self.proposals() if x.id == id), None)
            if not p:
                raise KeyError(id)
            if (p.status, action) not in [
                ("pending", "approved"),
                ("pending", "rejected"),
                ("approved", "rolled-back"),
            ]:
                raise ValueError("Invalid review state")
            row = self.note(id)
            if (
                row["kind"] != "proposal"
                or row["hash"] != p.revision
                or digest(safe(self.v, row["path"]).read_bytes()) != p.revision
            ):
                raise ValueError("Proposal changed")
            lid = "lesson-" + id
            if action == "approved":
                m = metadata("Lesson " + id[:8], "lesson", "planning", lid)
                m.trust_level = "reviewed"
                m.confidence = 0.5
                self.record(
                    "08-MEMORY/Lessons", m, f"Scoped lesson from [[{id}]]\n\n{p.lesson}"
                )
            if action == "rolled-back":
                lesson = self.note(lid)
                if (
                    lesson["kind"] != "lesson"
                    or lesson["body"] != f"Scoped lesson from [[{id}]]\n\n{p.lesson}"
                ):
                    raise ValueError("Edited lesson requires manual review")
                self.revise(lid, lesson["hash"], action="archive")
            self.revise(id, p.revision, action=action)
            with self.db as db:
                db.execute(
                    "update proposals set status=?,revision=? where id=?",
                    (action, self.note(id)["hash"], id),
                )
                db.execute(
                    "insert into approvals(proposal,action,stamp) values(?,?,?)",
                    (id, action, now().isoformat()),
                )
            return {"id": id, "status": action}

    def status(self):
        return dict(
            name=self.cfg.name,
            version=VERSION,
            notes=self.db.execute("select count(*) from notes").fetchone()[0],
            provider=self.cfg.provider,
            model=self.cfg.model if self.cfg.provider == "ollama" else None,
            fts5=self.fts,
            pending=sum(p.status == "pending" for p in self.proposals()),
        )

    def doctor(self):
        return dict(
            **self.status(),
            os=platform.system(),
            python=sys.version.split()[0],
            free_bytes=shutil.disk_usage(self.root).free,
            memory_bytes=psutil.virtual_memory().available,
            gpu="not probed",
            ollama_installed=bool(shutil.which("ollama")),
            configured_model_ready=Ollama(self.cfg).health_check()
            if self.cfg.provider == "ollama"
            else None,
        )

    def dashboard(self):
        with lock:
            report = self.index()
            status = self.status()
            row = self.note("brain-dashboard")
            if row["path"] != "00-HOME/Brain Dashboard.md":
                raise ValueError("Unexpected dashboard location")
            path = safe(self.v, row["path"])
            raw = self.read(path)
            m, b = parse(raw)
            if b.count("<!-- stats -->") != 1 or b.count("<!-- end -->") != 1:
                raise ValueError("Restore dashboard markers")
            lines = [
                "## Local snapshot",
                f"**{self.cfg.name}** · v{VERSION} · {status['notes']} notes · {len(report['errors'])} validation issues · {status['pending']} pending reviews",
                f"Search · {'FTS5' if self.fts else 'keyword fallback'}",
            ]
            for kind, title in [
                ("project", "Active projects"),
                ("example", "Example projects"),
                ("proposal", "Pending proposals"),
                ("experience", "Recent experiences"),
                ("decision", "Recent decisions"),
                ("lesson", "Approved lessons"),
            ]:
                rows = self.db.execute(
                    "select path,title from notes where kind=? and json_extract(meta,'$.status')=? and (?!='project' or path like '09-PROJECTS/Active/%') and (?!='example' or path like '09-PROJECTS/Examples/%') order by json_extract(meta,'$.updated_at') desc limit 5",
                    (
                        "project" if kind == "example" else kind,
                        "pending" if kind == "proposal" else "approved",
                        kind,
                        kind,
                    ),
                )
                lines += [
                    "### " + title,
                    "\n".join("- [[" + r[0][:-3] + "|" + r[1] + "]]" for r in rows)
                    or "None recorded",
                ]
            lines += [
                "### Library",
                " · ".join(
                    f"{r[0]} {r[1]}"
                    for r in self.db.execute(
                        "select kind,count(*) from notes group by kind"
                    )
                ),
            ]
            new = re.sub(
                "<!-- stats -->.*?<!-- end -->",
                lambda _: "<!-- stats -->\n" + "\n\n".join(lines) + "\n<!-- end -->",
                b,
                flags=re.DOTALL,
            )
            if new != b:
                self.snapshot(m, raw)
                m.updated_at = now()
                m.version += 1
                atomic(path, encode(m, new), row["hash"])
            return self.index()
