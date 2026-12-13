import json
import sqlite3
import zipfile

import typer
from fastapi.encoders import jsonable_encoder

from . import backup as recovery
from .agents import agents
from .config import Settings
from .memory import atomic, safe
from .planner import DEMO
from .production import Request
from .routing import Route
from .service import Brain, Experience
from .workflows import workflows

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Local planning and Obsidian memory. Output is JSON.",
)


def group(name, help):
    g = typer.Typer(no_args_is_help=True)
    app.add_typer(g, name=name, help=help)
    return g


def show(x):
    typer.echo(json.dumps(jsonable_encoder(x), indent=2))


def service():
    return Brain(Settings())


@app.command()
def init():
    """Seed missing notes without replacing existing files."""
    s = service()
    s.init()
    show(s.dashboard())


@app.command()
def index(rebuild: bool = False):
    """Reconcile Markdown changes or rebuild all chunks."""
    show(service().index(rebuild))


@app.command()
def validate():
    """Report invalid notes, identifiers and links. Exit 1 on problems."""
    r = service().index()
    show(r)
    if r["errors"]:
        raise typer.Exit(1)


@app.command()
def dashboard():
    """Refresh only the marked statistics section."""
    show(service().dashboard())


@app.command()
def doctor():
    """Inspect local runtime capabilities."""
    show(service().doctor())


@app.command()
def status():
    """Show indexed totals and review queue size."""
    show(service().status())


@app.command()
def search(
    q: str,
    kind: str | None = None,
    domain: str | None = None,
    tag: str | None = None,
    trust: str | None = None,
    project: str | None = None,
):
    """Find ranked excerpts with optional metadata filters."""
    show(service().search(q, tag, domain, kind, trust, project))


@group("note", "Read canonical records by ID.").command("show")
def lookup(id: str):
    """Read one indexed note."""
    show(service().note(id))


@group("agents", "Inspect role permissions.").command("list")
def roster():
    show(agents)


models = group("models", "Inspect model evidence and constraints.")


@models.command("list")
def registry():
    show(service().models())


@models.command()
def recommend(category: str = "LLM", output: str = "plan", modality: str = "text"):
    """Explain zero-cost routing without running a model."""
    show(service().route(Route(category=category, output=output, modality=modality)))


@group("workflows", "View stage dependencies.").command("list")
def flows():
    show([w for _, w in workflows])


@group("graph", "Inspect vault relationships.").command()
def export():
    """Write graph.json with centrality and orphans."""
    s = service()
    p = safe(s.r, "exports/graph.json")
    atomic(p, json.dumps(s.export_graph()).encode())
    show(str(p))


@app.command()
def plan(brief: str, duration_ms: int | None = None):
    """Create a planning package with the configured provider in runtime/exports."""
    show(service().plan(Request(brief=brief, duration_ms=duration_ms)))


@app.command()
def demo():
    """Create a fresh 40-second example project."""
    show(service().plan(Request(brief=DEMO), example=True))


@group("feedback", "Capture planning observations.").command()
def add(
    task: str = typer.Option(..., prompt=True),
    observation: str = typer.Option(..., prompt=True),
    feedback: str = typer.Option(..., prompt=True),
    hypothesis: str | None = typer.Option(
        None, help="Optional with Ollama. Required in mock mode."
    ),
):
    """Create an evidence-linked proposal for review."""
    s = service()
    if not hypothesis and s.cfg.provider == "mock":
        hypothesis = typer.prompt("Hypothesis")
    show(
        s.feedback(
            Experience(
                task=task,
                observation=observation,
                feedback=feedback,
                hypothesis=hypothesis,
            )
        )
    )


learning = group("learning", "Review, approve or archive proposed lessons.")


@learning.command("list")
def proposals():
    show(service().proposals())


@learning.command()
def approve(id: str):
    show(service().decide(id, "approved"))


@learning.command()
def reject(id: str):
    show(service().decide(id, "rejected"))


@learning.command()
def rollback(id: str, confirm: bool = False):
    """Archive a previously approved lesson with --confirm."""
    if not confirm:
        raise PermissionError("Pass --confirm")
    show(service().decide(id, "rolled-back"))


@app.command()
def backup():
    """Snapshot Markdown and the SQLite database."""
    show(recovery.backup(service()))


@app.command()
def restore(name: str, confirm: bool = False):
    """Replace managed notes from a trusted backup filename with --confirm."""
    show(recovery.restore(service(), name, confirm))


@app.command()
def serve(port: int = typer.Option(8000, min=1024, max=65535)):
    """Serve the local API on IPv4 loopback only."""
    import uvicorn

    from .api import create_app

    uvicorn.run(create_app(), host="127.0.0.1", port=port, access_log=False)


def main():
    try:
        app()
    except (ValueError, KeyError, OSError, sqlite3.Error, zipfile.BadZipFile) as e:
        typer.echo(
            f"{type(e).__name__}: {str(e).splitlines()[0][:180]}. Check arguments and run brain validate.",
            err=True,
        )
        raise SystemExit(1)


if __name__ == "__main__":
    main()
