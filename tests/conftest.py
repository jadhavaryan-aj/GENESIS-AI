import pytest

from brain.config import Settings
from brain.memory import atomic, encode, safe
from brain.schemas import metadata
from brain.service import Brain


@pytest.fixture
def s(tmp_path):
    b = Brain(Settings(root=tmp_path, _env_file=None))
    b.v.mkdir()
    yield b
    b.db.close()


@pytest.fixture
def add(s):
    def write(
        title="Lighting", body="cinematic lighting", folder="03-KNOWLEDGE", id="light"
    ):
        p = safe(s.v, f"{folder}/{title}.md")
        atomic(p, encode(metadata(title, "knowledge", "cinema", id), body))
        return p

    return write
