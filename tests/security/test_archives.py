import json
import zipfile

import pytest

from brain.backup import backup, restore


@pytest.mark.parametrize("attack", ["traversal", "corruption"])
def test_integrity(s, add, attack):
    p = add()
    add("Second", "detail", id="second")
    name = backup(s)
    with zipfile.ZipFile(s.r / "backups" / name) as z:
        content = {k: z.read(k) for k in z.namelist()}
    assert len(content) == 4
    path = "vault/03-KNOWLEDGE/Lighting.md"
    if attack == "traversal":
        manifest = json.loads(content["manifest.json"])
        bad = "vault/../outside.md"
        manifest["files"][bad] = manifest["files"].pop(path)
        content[bad] = content.pop(path)
        content["manifest.json"] = json.dumps(manifest).encode()
    else:
        content[path] += b"bad"
    with zipfile.ZipFile(s.r / "backups/bad.zip", "w") as z:
        for k, v in content.items():
            z.writestr(k, v)
    with pytest.raises(ValueError):
        restore(s, "bad.zip", True)
    assert p.exists() and not (s.root / "outside.md").exists()
