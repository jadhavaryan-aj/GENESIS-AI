"""Build the initial static folder and role manifest from the project brief."""

import json
import re
from pathlib import Path


def build():
    s = Path("docs/SPECIFICATION.md").read_text(encoding="utf8")
    tree = (
        s.split("## 5. Obsidian vault architecture")[1]
        .split("```text")[1]
        .split("```")[0]
    )
    folders = {}
    for line in tree.splitlines():
        if "── " not in line:
            continue
        name = line.split("── ")[1].strip()
        if line.startswith(("├", "└")):
            key = name.rstrip("/")
            folders[key] = []
        else:
            folders[key].append(name)
    roles = dict(
        re.findall(
            r"### (.+)\n\n(Responsible[^\n]+)", s.split("## 12.")[1].split("## 13.")[0]
        )
    )
    assert len(roles) == 15 and len(folders) == 20
    Path("brain/catalog.json").write_text(
        json.dumps(dict(folders=folders, roles=roles), indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    build()
