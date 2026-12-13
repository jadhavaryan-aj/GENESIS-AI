import hashlib
import os
import re
import stat
import tempfile
from pathlib import Path
from threading import RLock

import yaml

from .schemas import Capture, Meta, metadata, now
from .seed import folders, seeds

lock = RLock()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def redact(s):
    return re.sub(
        r"(?i)(?:bearer\s+|(?:api[_-]?key|password|secret|token)\s*[:=]\s*|sk-)[^\s,]+",
        "[REDACTED]",
        s,
    )


def safe(root, rel):
    root = Path(root)
    if root.is_symlink() or (
        root.exists() and getattr(root.lstat(), "st_file_attributes", 0) & 1024
    ):
        raise ValueError("Unsafe root")
    p = root
    for part in str(rel).replace("\\", "/").split("/"):
        if (
            part in ("", ".", "..")
            or part.endswith((" ", "."))
            or re.search(r'[:*?"<>|\x00-\x1f]', part)
            or re.fullmatch(r"(?i)(con|prn|aux|nul|com\d|lpt\d)(\..*)?", part)
        ):
            raise ValueError("Unsafe path")
        p = p / part
        try:
            s = p.lstat()
        except FileNotFoundError:
            continue
        if (
            stat.S_ISLNK(s.st_mode)
            or getattr(s, "st_file_attributes", 0) & 1024
            or (stat.S_ISREG(s.st_mode) and s.st_nlink > 1)
        ):
            raise ValueError("Linked path denied")
    return p


def atomic(p, data, expected=None):
    with lock:
        p.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
            f.write(data)
        tmp = Path(f.name)
        try:
            if (
                expected is not None
                and (digest(p.read_bytes()) if p.exists() else "") != expected
            ):
                raise ValueError("Revision conflict. Reindex first.")
            os.replace(tmp, p)
        finally:
            tmp.unlink(missing_ok=True)


def encode(m, b):
    Meta.model_validate(m.model_dump())
    if not b.strip() or redact(b) != b:
        raise ValueError("Empty body or potential credential")
    raw = (
        "---\n"
        + yaml.safe_dump(
            m.model_dump(mode="json", exclude_none=True),
            allow_unicode=True,
            sort_keys=False,
        )
        + "---\n"
        + b
    ).encode()
    if redact(raw.decode()) != raw.decode():
        raise ValueError("Potential credential")
    if len(raw) > 256000:
        raise ValueError("Note too large")
    return raw


def parse(raw):
    s = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if not s.startswith("---\n"):
        raise ValueError("Missing metadata")
    head, sep, body = s[4:].partition("\n---\n")
    if not sep or not body.strip() or len(head) > 32000:
        raise ValueError("Malformed note")
    if any(
        isinstance(t, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken))
        for t in yaml.scan(head)
    ):
        raise ValueError("No YAML references")
    node = yaml.compose(head, Loader=yaml.SafeLoader)
    if not isinstance(node, yaml.MappingNode) or len(
        {k.value for k, v in node.value if isinstance(k, yaml.ScalarNode)}
    ) != len(node.value):
        raise ValueError("Duplicate or invalid keys")
    return Meta.model_validate(yaml.safe_load(head)), body


class Vault:
    def __init__(self, settings):
        self.cfg = settings
        self.root = settings.root.resolve()
        self.v = safe(self.root, "brain-vault")
        self.r = safe(self.root, "runtime")
        for x in [
            "database",
            "cache",
            "logs",
            "backups",
            "exports",
            "assets",
            "versions",
        ]:
            safe(self.r, x).mkdir(parents=True, exist_ok=True)

    def files(self):
        def walk(folder):
            for f in folder.iterdir():
                if f.name.startswith((".", "~")) or f.name.endswith(
                    (".tmp.md", ".bak.md")
                ):
                    continue
                p = safe(self.v, f.relative_to(self.v))
                if p.is_dir():
                    yield from walk(p)
                elif p.suffix.lower() == ".md":
                    yield p

        if self.v.exists():
            yield from walk(self.v)

    def init(self, workflows=(), models=()):
        for folder, items in folders.items():
            for item in ["", *items]:
                if not item or item.endswith("/"):
                    safe(self.v, (folder + "/" + item).rstrip("/")).mkdir(
                        parents=True, exist_ok=True
                    )
        existing = set()
        for p in self.files():
            try:
                existing.add(parse(self.read(p))[0].id)
            except (ValueError, yaml.YAMLError, RecursionError):
                pass
        for rel, (m, b) in seeds(self.cfg.name, workflows, models).items():
            p = safe(self.v, rel)
            if not p.exists() and m.id not in existing:
                atomic(p, encode(m, b), "")

    def read(self, p):
        if p.stat().st_size > 256000:
            raise ValueError("Oversized note")
        return p.read_bytes()

    def snapshot(self, m, raw):
        p = safe(self.r, f"versions/{m.id}/{digest(raw)}.md")
        if not p.exists():
            atomic(p, raw, "")

    def record(self, folder, m, body):
        if folder.split("/")[0] not in {
            "08-MEMORY",
            "09-PROJECTS",
            "10-CHARACTERS",
            "12-EXPERIENCES",
            "13-DECISIONS",
            "14-EVALUATION",
            "98-INBOX",
        }:
            raise PermissionError("Protected collection")
        if self.db.execute("select 1 from notes where id=?", (m.id,)).fetchone():
            raise ValueError("Duplicate ID")
        atomic(safe(self.v, folder + "/" + m.id + ".md"), encode(m, body), "")
        return m.id

    def capture(self, c: Capture):
        if c.type == "preference" and not c.consent:
            raise PermissionError("Preference consent required")
        with lock:
            self.index()
            for row in self.db.execute(
                "select id,body,meta from notes where kind=?", (c.type,)
            ):
                if (
                    row["body"].strip() == c.body
                    and Meta.model_validate_json(row["meta"]).project == c.project
                ):
                    return row["id"]
            m = metadata(c.title, c.type, c.domain, project=c.project)
            m.trust_level = "unverified"
            m.review_required = True
            m.status = "draft"
            m.confidence = 0.3
            folder = {
                "semantic": "Semantic",
                "episodic": "Episodic",
                "procedural": "Procedural",
                "preference": "User Preferences",
            }.get(c.type)
            self.record(
                "08-MEMORY/" + folder if folder else "98-INBOX", m, redact(c.body)
            )
            self.index()
            return m.id

    def revise(
        self, id, expected, body=None, action="update", confirm=False, version=None
    ):
        with lock:
            row = self.note(id)
            if not row["path"].startswith(
                (
                    "08-MEMORY/",
                    "98-INBOX/",
                    "99-ARCHIVE/",
                    "12-EXPERIENCES/Improvement Proposals/",
                )
            ) or row["kind"] not in {
                "semantic",
                "procedural",
                "episodic",
                "knowledge",
                "preference",
                "research",
                "lesson",
                "proposal",
                "failure",
            }:
                raise PermissionError("Protected note")
            p = safe(self.v, row["path"])
            raw = self.read(p)
            if digest(raw) != expected:
                raise ValueError("Revision conflict")
            m, old = parse(raw)
            if action == "delete" and not confirm:
                raise PermissionError("Explicit confirmation required")
            self.snapshot(m, raw)
            if action == "delete":
                p.unlink()
            else:
                if version:
                    prior = safe(self.r, f"versions/{id}/{version}.md").read_bytes()
                    if digest(prior) != version:
                        raise ValueError("Invalid snapshot")
                    m, body = parse(prior)
                m.version = Meta.model_validate_json(row["meta"]).version + 1
                m.updated_at = now()
                if action == "archive":
                    m.status = "archived"
                if action in ("approved", "rejected", "rolled-back"):
                    m.status = action
                    m.review_required = False
                atomic(p, encode(m, body if body is not None else old), expected)
            self.index()
            self.audit(action, id)
