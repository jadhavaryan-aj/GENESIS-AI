import pytest

from brain.providers import Brief, Mock
from brain.schemas import Meta, metadata


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("id", "../id"),
        ("confidence", 1.1),
        ("type", "bad"),
        ("version", 0),
        ("created_at", "bad"),
    ],
)
def test_metadata(field, value):
    data = metadata("Test", "knowledge", "test").model_dump()
    data[field] = value
    with pytest.raises(ValueError):
        Meta.model_validate(data)


def test_mock():
    b = Brief(prompt="brief")
    assert Mock().generate_structured(b).simulated and Mock().estimate_cost(b) == 0


def test_conflicting_update(s, add):
    p = add(folder="98-INBOX")
    s.index()
    p.write_bytes(p.read_bytes() + b"changed")
    with pytest.raises(ValueError):
        s.revise("light", s.note("light")["hash"], "new")
    assert p.read_bytes().endswith(b"changed")
