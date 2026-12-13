import json
import zipfile

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from brain.api import create_app
from brain.backup import backup, restore
from brain.main import app
from brain.planner import DEMO


def test_api(s, add):
    add()
    s.index()
    with TestClient(create_app(s)) as c:
        v = "/api/v1/"
        assert c.get("/health").is_success
        assert c.get("/openapi.json").is_success
        assert c.get(v + "knowledge/search?q=lighting").json()
        assert c.get(v + "knowledge/notes/unknown").status_code == 404
        assert c.post(v + "plans", json={}).status_code == 422
        assert (
            c.post(v + "plans", headers={"origin": "https://example.com"}).status_code
            == 403
        )
        task = c.post(v + "plans", json={"brief": DEMO}).json()["project"]["id"]
        x = dict(
            task=task, observation="Draft", feedback="slow", hypothesis="Start earlier"
        )
        pid = c.post(v + "feedback", json=x).json()["id"]
        assert c.post(v + "feedback", json=x).json()["id"] == pid
        base = v + "learning/proposals/"
        assert c.post(base + pid + "/approve").is_success
        assert s.search("earlier", kind="lesson")
        assert c.post(base + pid + "/rollback").is_success
        assert not s.search("earlier", kind="lesson")
        x["hypothesis"] = "Other"
        pid = c.post(v + "feedback", json=x).json()["id"]
        assert c.post(base + pid + "/reject").is_success
        assert c.post(base + pid + "/approve").status_code == 409


def test_cli(s, monkeypatch):
    monkeypatch.setattr("brain.main.service", lambda: s)
    r = CliRunner()
    for args in [
        ["init"],
        ["search", "lighting"],
        ["validate"],
        ["dashboard"],
        ["graph", "export"],
    ]:
        out = r.invoke(app, args)
        assert out.exit_code == 0, (out.output, out.exception)
        assert json.loads(out.output)
    assert len(s.models()) == 16
    assert (
        s.route(__import__("brain.routing", fromlist=["Route"]).Route()).selected
        == "mock-planner"
    )


def test_recovery(s, add):
    p = add()
    s.index()
    n = backup(s)
    with pytest.raises(PermissionError):
        restore(s, n)
    p.unlink()
    s.index()
    assert restore(s, n, True)["index"]["count"] == 1
    assert p.exists() and s.search("cinematic")
    with zipfile.ZipFile(s.r / "backups" / n, "a") as z:
        z.writestr("../evil.md", "bad")
    with pytest.raises(ValueError):
        restore(s, n, True)
