import json
import re
import sqlite3
import zipfile

from .memory import atomic, digest, lock, parse, redact, safe
from .schemas import now, uid


def backup(s):
    with lock:
        name = now().strftime("%Y%m%dT%H%M%S") + "-" + uid()[:8] + ".zip"
        zpath = safe(s.r, "backups/" + name)
        tmp = safe(s.r, "cache/" + uid() + ".sqlite")
        try:
            conn = sqlite3.connect(tmp)
            try:
                s.db.backup(conn)
            finally:
                conn.close()
            checks = {}
            with zipfile.ZipFile(zpath, "x", zipfile.ZIP_DEFLATED) as z:

                def add(key, data):
                    z.writestr(key, data)
                    checks[key] = digest(data)

                for p in s.files():
                    data = s.read(p)
                    if redact(data.decode()) != data.decode():
                        raise ValueError("Remove potential secrets before backup")
                    add("vault/" + p.relative_to(s.v).as_posix(), data)
                add("brain.sqlite", tmp.read_bytes())
                z.writestr(
                    "manifest.json",
                    json.dumps(dict(schema=1, stamp=now().isoformat(), files=checks)),
                )
            return name
        finally:
            tmp.unlink(missing_ok=True)


def restore(s, name, confirm=False):
    if not confirm:
        raise PermissionError("Supply --confirm to overwrite")
    if not re.fullmatch(r"[\w-]+\.zip", name):
        raise ValueError("Invalid backup name")
    with lock, zipfile.ZipFile(safe(s.r, "backups/" + name)) as z:
        if sum(i.file_size for i in z.infolist()) > 256 * 1024**2:
            raise ValueError("Archive too large")
        manifest = json.loads(z.read("manifest.json"))
        files = manifest["files"]
        if (
            manifest["schema"] != 1
            or "brain.sqlite" not in files
            or set(z.namelist()) != set(files) | {"manifest.json"}
            or len(files) + 1 != len(z.namelist())
        ):
            raise ValueError("Invalid manifest")
        paths = {}
        names = set()
        for key, sha in files.items():
            data = z.read(key)
            if digest(data) != sha:
                raise ValueError("Checksum mismatch")
            if key == "brain.sqlite":
                continue
            if (
                not key.startswith("vault/")
                or not key.endswith(".md")
                or "\\" in key
                or any(x.startswith(".") for x in key.split("/"))
                or key.casefold() in names
            ):
                raise ValueError("Unsafe archive path")
            names.add(key.casefold())
            paths[safe(s.v, key[6:])] = key
            parse(data)
        if not paths:
            raise ValueError("Missing vault")
        tmp = safe(s.r, "cache/" + uid() + ".sqlite")
        try:
            atomic(tmp, z.read("brain.sqlite"), "")
            db = sqlite3.connect(tmp)
            db.row_factory = sqlite3.Row
            try:
                db.execute("pragma trusted_schema=off")
                if (
                    db.execute("pragma integrity_check").fetchone()[0] != "ok"
                    or db.execute("pragma user_version").fetchone()[0] != 1
                    or db.execute("pragma foreign_key_check").fetchone()
                ):
                    raise ValueError("Database validation failed")
                if set(db.execute("select type,name,sql from sqlite_master")) != set(
                    s.db.execute("select type,name,sql from sqlite_master")
                ):
                    raise ValueError("Unexpected database schema")
                prior = backup(s)
                for p, key in paths.items():
                    atomic(p, z.read(key))
                for p in list(s.files()):
                    if p not in paths:
                        p.unlink()
                db.backup(s.db)
            finally:
                db.close()
        finally:
            tmp.unlink(missing_ok=True)
        return dict(previous=prior, index=s.index(True))
