import json
import re
from collections import defaultdict
from typing import Protocol

import networkx as nx
import yaml

from .database import connect
from .memory import Vault, digest, lock, parse, redact, safe
from .schemas import Meta, now


class Embeddings(Protocol):
    model_id: str
    index_version: int

    def embed(self, chunks: list[str]) -> list[list[float]]: ...


class VectorStore(Protocol):
    def reset(self, model_id: str, index_version: int): ...
    def nearest(self, vector: list[float], limit: int) -> list[tuple[int, float]]: ...


def chunks(body):
    h = "Introduction"
    lines = []
    for line in body.splitlines() + ["# "]:
        if re.match("^#{1,6} ", line):
            s = "\n".join(lines).strip()
            for i in range(0, len(s), 1400):
                yield h, s[i : i + 1400]
            h = line.lstrip("# ")
            lines = []
        else:
            lines.append(line)


class Index(Vault):
    def __init__(self, cfg):
        super().__init__(cfg)
        for suffix in ("-journal", "-wal", "-shm"):
            safe(self.r, "database/brain.sqlite" + suffix)
        self.db, self.fts = connect(safe(self.r, "database/brain.sqlite"))

    def audit(self, action, id):
        self.db.execute(
            "insert into audit(action,ref,stamp) values(?,?,?)",
            (action, id, now().isoformat()),
        )
        self.db.commit()

    def note(self, id):
        row = self.db.execute("select * from notes where id=?", (id,)).fetchone()
        if not row:
            raise KeyError(id)
        return dict(row)

    def index(self, rebuild=False):
        with lock, self.db:
            db = self.db
            old = {r["path"]: r for r in db.execute("select * from notes")}
            seen = defaultdict(list)
            errors = []
            fresh = {}
            for p in self.files():
                path = p.relative_to(self.v).as_posix()
                try:
                    raw = self.read(p)
                    if redact(raw.decode()) != raw.decode():
                        raise ValueError("Possible credential in note")
                    sha = digest(raw)
                    prev = old.get(path)
                    if not rebuild and prev and sha == prev["hash"]:
                        m, b = Meta.model_validate_json(prev["meta"]), prev["body"]
                    else:
                        m, b = parse(raw)
                    seen[m.id].append(path)
                    fresh[path] = (m, b, sha, p.stat().st_mtime_ns)
                except (ValueError, yaml.YAMLError, RecursionError) as e:
                    errors.append([path, type(e).__name__])
            for id, paths in seen.items():
                if len(paths) > 1:
                    errors.append(["duplicate", id, *paths])
                    for path in paths:
                        del fresh[path]
            removed = set(old) - set(fresh)
            changed = set()
            for path, (m, b, sha, mtime) in fresh.items():
                if rebuild or path not in old or old[path]["hash"] != sha:
                    changed.add(path)
                elif old[path]["mtime"] != mtime:
                    db.execute("update notes set mtime=? where path=?", (mtime, path))
            for path in (removed | changed) & old.keys():
                if self.fts:
                    db.execute(
                        "delete from ft where rowid in (select id from chunks where note=?)",
                        (old[path]["id"],),
                    )
                db.execute("delete from notes where path=?", (path,))
            for path in sorted(changed):
                m, b, sha, mtime = fresh[path]
                db.execute(
                    "insert into notes values(?,?,?,?,?,?,?,?)",
                    (m.id, path, m.title, m.type, m.model_dump_json(), b, sha, mtime),
                )
                for h, c in chunks(b):
                    n = db.execute(
                        "insert into chunks(note,section,content) values(?,?,?)",
                        (m.id, h, c),
                    ).lastrowid
                    if self.fts:
                        db.execute(
                            "insert into ft(rowid,title,content) values(?,?,?)",
                            (n, m.title, h + " " + c),
                        )
            self.graph_index(fresh, errors)
            return dict(
                count=len(fresh),
                changed=len(changed),
                removed=len(removed),
                errors=errors,
            )

    def graph_index(self, fresh, errors):
        names = defaultdict(set)
        edges = set()
        for path, (m, *_) in fresh.items():
            for key in (path[:-3], path[:-3].split("/")[-1], m.title):
                names[key.casefold()].add(m.id)
        for path, (m, b, *_) in fresh.items():
            for rel, target in re.findall(
                r"(?:(\w+):: *)?\[\[([^|\]#\n]+)", b + "\n" + "\n".join(m.related)
            ):
                options = names[target.strip().removesuffix(".md").casefold()]
                if len(options) != 1:
                    issue = [path, "ambiguous" if options else "broken", target]
                    if issue not in errors:
                        errors.append(issue)
                else:
                    edges.add((m.id, next(iter(options)), rel or "related"))
        self.db.execute("delete from edges")
        self.db.executemany("insert into edges values(?,?,?)", sorted(edges))

    def graph(self):
        g = nx.MultiDiGraph()
        for r in self.db.execute("select id,title,meta from notes"):
            g.add_node(r[0], title=r[1], domain=json.loads(r[2])["domain"])
        for a, b, t in self.db.execute("select * from edges"):
            g.add_edge(a, b, relation=t)
        return g

    def neighbors(self, id, depth=1):
        if not 1 <= depth <= 4:
            raise ValueError("Depth must be 1 to 4")
        self.note(id)
        d = nx.single_source_shortest_path_length(
            self.graph().to_undirected(), id, cutoff=depth
        )
        del d[id]
        return dict(sorted(d.items(), key=lambda x: (x[1], x[0]))[:200])

    def export_graph(self):
        g = self.graph()
        return dict(
            nodes=[dict(id=i, **v) for i, v in g.nodes(data=True)],
            edges=[dict(source=a, target=b, **d) for a, b, d in g.edges(data=True)],
            orphans=list(nx.isolates(g)),
            centrality=nx.degree_centrality(g),
        )

    def search(
        self,
        q="",
        tag=None,
        domain=None,
        kind=None,
        trust=None,
        project=None,
        limit=10,
        near=None,
        memory=False,
        status=None,
    ):
        terms = list(dict.fromkeys(re.findall(r"\w+", q.casefold())))[:24]
        if len(q) > 4000 or not 1 <= limit <= 100:
            raise ValueError("Invalid query size")
        sql = "select n.*,c.section,c.content from chunks c join notes n on n.id=c.note"
        params = []
        if self.fts and terms:
            sql += " join ft on ft.rowid=c.id where ft match ?"
            params = [" OR ".join('"' + t + '"' for t in terms)]
        related = self.neighbors(near) if near else {}
        results = {}
        for r in self.db.execute(sql, params):
            m = Meta.model_validate_json(r["meta"])
            if memory and not r["path"].startswith("08-MEMORY/"):
                continue
            if (
                (status is None and m.status == "archived")
                or any(
                    x and x.casefold() != str(y).casefold()
                    for x, y in [
                        (domain, m.domain),
                        (kind, m.type),
                        (trust, m.trust_level),
                        (project, m.project),
                        (status, m.status),
                    ]
                )
                or (tag and tag not in m.tags)
            ):
                continue
            content = r["content"]
            words = set(
                re.findall(
                    r"\w+", (m.title + " " + r["section"] + " " + content).casefold()
                )
            )
            hits = words.intersection(terms)
            if terms and not hits:
                continue
            w = self.cfg.weights
            signals = dict(
                keyword=len(hits) / max(1, len(terms)),
                metadata=float(any(t in m.title.casefold() for t in terms)),
                trust={"curated": 0.85, "reviewed": 1, "unverified": 0.2}[
                    m.trust_level
                ],
                related=float(m.id in related),
            )
            score = round(
                sum(w.get(k, 0) * v for k, v in signals.items())
                / max(0.001, sum(w.values())),
                5,
            )
            if m.id in results and results[m.id]["score"] >= score:
                continue
            start = max(
                0,
                min(
                    (content.lower().find(t) for t in hits if t in content.lower()),
                    default=0,
                )
                - 60,
            )
            start = min(start, max(0, len(content) - 300))
            results[m.id] = dict(
                id=m.id,
                title=m.title,
                path=r["path"],
                excerpt=content[start : start + 300],
                score=score,
                trust=m.trust_level,
                section=r["section"],
                source=m.source_type,
                urls=list(map(str, m.source_urls)),
            )
        return sorted(results.values(), key=lambda x: (-x["score"], x["id"]))[:limit]

    def context(self, q, *, brief=None):
        if not q.strip():
            return ""
        lessons = self.search(
            q, kind="lesson", status="approved", trust="reviewed", limit=2
        )
        knowledge = self.search(q, kind="knowledge", status="approved", limit=6)
        # An explicitly named source takes priority over incidental keyword hits.
        if brief:
            named = [
                r
                for r in knowledge
                if re.search(
                    r"(?<!\w)" + re.escape(r["title"]) + r"(?!\w)", brief, re.I
                )
            ]
            if named:
                knowledge, lessons = named, []
        return "\n".join(
            f"[{r['id']}] {redact(r['excerpt'])}" for r in lessons + knowledge
        )[: self.cfg.context_limit]
