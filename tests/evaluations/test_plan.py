import threading

import pytest

from brain.agents import Input, Task, agents
from brain.planner import DEMO, Request
from brain.production import Plan
from brain.workflows import Workflow, workflows


def test_demo(s):
    p = s.plan(Request(brief=DEMO))
    assert len(agents) == 15 and len(workflows) == 10
    assert sum(x.duration for x in p.story.scenes) == 40000
    assert s.task(p.project.id)["state"] == "PLAN_READY"
    assert p.quality.scores["structure"] is None
    data = p.model_dump()
    data["story"]["scenes"][0]["duration"] = 5
    with pytest.raises(ValueError):
        Plan.model_validate(data)
    data = p.model_dump()
    data["story"]["scenes"][0]["characters"]["nia"]["hair"] = "green"
    with pytest.raises(ValueError):
        Plan.model_validate(data)
    with pytest.raises(ValueError):
        Request(brief=DEMO, budget_usd=1)


def test_order(s):
    d = workflows[0][1].model_dump()
    d["stages"].reverse()
    with pytest.raises(ValueError):
        Workflow.model_validate(d)
    t = Task(s)
    with pytest.raises(ValueError):
        t.move("PLAN_READY")
    with pytest.raises(ValueError):
        t.run("Scriptwriter", Input(task="brief"), lambda _: {})
    assert len(s.task(t.id)["runs"]) == 2
    t = Task(s)
    e = threading.Event()
    e.set()
    with pytest.raises(ValueError):
        t.run("Scriptwriter", Input(task="brief"), lambda _: None, e)
    assert t.history[-1] == "CANCELLED"
