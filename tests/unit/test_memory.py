import pytest

from brain.memory import parse
from brain.schemas import Capture


def test_memory(s):
    c = Capture(title="Draft", domain="cinema", body="Dress in blue")
    id = s.capture(c)
    assert s.capture(c) == id
    old = s.note(id)
    s.revise(id, old["hash"], "red")
    with pytest.raises(ValueError):
        s.revise(id, old["hash"], "race")
    s.revise(id, s.note(id)["hash"], version=old["hash"])
    assert s.note(id)["body"] == c.body
    s.revise(id, s.note(id)["hash"], action="archive")
    assert not s.search("blue")
    with pytest.raises(PermissionError):
        s.revise(id, s.note(id)["hash"], action="delete")
    s.revise(id, s.note(id)["hash"], action="delete", confirm=True)
    with pytest.raises(KeyError):
        s.note(id)


def test_validation(add, s):
    p = add()
    raw = p.read_bytes()
    for bad in [
        b"confidence: 4",
        b"version: -1",
        b"id: bad/path",
        b"type: root",
        b"updated_at: nonsense",
    ]:
        with pytest.raises(ValueError):
            parse(raw.replace(b"---\n", b"---\n" + bad + b"\n", 1))
    add("Conflict")
    assert s.index()["errors"][0][0] == "duplicate" and not s.search("lighting")


def test_search(add, s):
    p = add()
    assert s.index()["changed"] == 1
    assert not s.index()["changed"]
    assert (
        s.search(
            "lighting", domain="cinema", tag="cinema", kind="knowledge", trust="curated"
        )[0]["id"]
        == "light"
    )
    assert not s.search("lighting", tag="other")
    p = p.rename(p.with_name("Lamp.md"))
    s.index()
    assert s.note("light")["path"].endswith("Lamp.md")
    p.write_bytes(p.read_bytes().replace(b"cinematic", b"gaslight"))
    s.index()
    assert s.search("gaslight") and not s.search("cinematic")
    s.fts = False
    assert s.search("gaslight")
    s.fts = True
    s.index(True)
    p.unlink()
    s.index()
    assert not s.search("gaslight")


def test_graph(s, add):
    add(body="uses_model:: [[B|test]]\n[[Gone]]")
    add("B", "[[C#note]]", id="b")
    add("C", "hi", id="c")
    assert "broken" in str(s.index())
    assert s.neighbors("light") == {"b": 1}
    assert s.neighbors("light", 2)["c"] == 2
    assert any(x["relation"] == "uses_model" for x in s.export_graph()["edges"])
    with pytest.raises(ValueError):
        s.neighbors("b", 8)
    add("B", "hi", "98-INBOX", "d")
    assert "ambiguous" in str(s.index())
