"""Opt-in, loopback-only integration test on an isolated Markdown snapshot."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from brain.agents import agents
from brain.config import Settings
from brain.memory import safe
from brain.production import Request
from brain.providers import Ollama
from brain.service import Brain, Experience


def check():
    cfg = Settings()
    if cfg.provider != "ollama" or not Ollama(cfg).health_check():
        raise RuntimeError("Configure and start the local Ollama model first")
    start = monotonic()
    live = Brain(cfg)
    live.db.close()
    with TemporaryDirectory(dir=safe(live.r, "cache")) as tmp:
        s = Brain(cfg.model_copy(update={"root": Path(tmp)}))
        s.v.mkdir(exist_ok=True)
        try:
            for p in live.files():
                target = safe(s.v, p.relative_to(live.v))
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_bytes(live.read(p))
            print(s.index(), flush=True)
            s.db.set_trace_callback(
                lambda sql: (
                    print(f"{monotonic() - start:.1f}s · stage recorded", flush=True)
                    if sql.startswith("insert into runs")
                    else None
                )
            )
            plan = s.plan(
                Request(
                    brief="Plan a 40-second mystery short about Mira, a lighthouse keeper who receives a signal from an empty boat. Use suspense."
                )
            )
            task = plan.project.id
            print(
                plan.mode,
                plan.story.title,
                plan.story.scenes[0].narration.text,
                flush=True,
            )
            proposal = s.feedback(
                Experience(
                    task=task,
                    observation="The first shot has a lot of information.",
                    feedback="Introduce the signal earlier.",
                )
            )
            result = s.task(task)
            outputs = {
                row["agent"]: json.loads(row["output"]) for row in result["runs"]
            }
            for agent in agents.values():
                out = outputs[agent.id]
                assert (
                    out["model"] == cfg.model
                    and out["sources"]
                    and json.loads(out["artifact"])
                )
                print(agent.name, out["sources"], out["artifact"][:90], flush=True)
            assert result["state"] == "PLAN_READY" and proposal.status == "pending"
            assert (
                sum(x.duration for x in plan.story.scenes) == 40000
                and plan.budget.api_usd == 0
            )
            assert not s.index()["errors"]
            print(f"{len(outputs)} roles verified in {monotonic() - start:.1f}s")
        except Exception:
            print(
                [
                    tuple(row)
                    for row in s.db.execute(
                        "select agent,attempt,substr(output,1,90) from runs"
                    )
                ]
            )
            raise
        finally:
            s.db.close()


if __name__ == "__main__":
    check()
