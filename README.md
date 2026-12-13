# GENESIS AI

**Local-first production planning for short-form video.** Turn a creative brief into a scene-by-scene plan with narration, camera directions, generation prompts, caption cues, and sound design. Keep your production knowledge in an Obsidian vault and export each plan as Markdown and JSON.

[Explore the sample plan](docs/examples/878389a1934b4afd9cd62e393218a6b5.md) · [View the JSON](docs/examples/878389a1934b4afd9cd62e393218a6b5.json) · [API reference](docs/API_REFERENCE.md) · [Roadmap](ROADMAP.md)

## What you get

The included example, **The Last Call**, follows a character through an abandoned town. Its 40-second timeline contains five eight-second scenes. Each scene pairs a visual action with a shot, a narration line, a timed caption, and audio cues. The plan also records the notes retrieved for the brief and the results of its automated checks.

| Capability | How it works |
| --- | --- |
| Knowledge retrieval | Search Markdown notes by keyword, tag, domain, type, or trust level. Follow links between notes and export the knowledge graph. |
| Production planning | Match a brief to one of 10 workflow specifications and inspect the responsibilities of 15 specialist roles. Preserve character details and asset references across scenes. |
| Plan validation | Check the timeline for gaps, compare structured character attributes, and verify caption timing against narration. Creative quality remains subject to human review. |
| Review and memory | Record feedback, review proposed lessons, and approve, reject, or roll back changes. Approved lessons can inform future retrieval. |

**Current scope** — The default planner uses deterministic templates and runs without an API key, GPU, or model download. With Ollama enabled, 14 planning roles use vault excerpts and earlier drafts to produce a video plan. Still-image workflows skip audio, captioning, and editing. A separate Learning Agent reviews feedback and proposes lessons for human approval. Python enforces timing, spending limits, and permissions. GENESIS AI produces planning documents and does not render or publish media.

## Quick start

You need Git and Python 3.11 or newer. The following commands use Windows PowerShell and call the virtual environment directly, so you can leave your PowerShell execution policy unchanged.

```powershell
git clone https://github.com/jadhavaryan-aj/GENESIS-AI.git
Set-Location GENESIS-AI
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
Set-Alias brain (Resolve-Path .\.venv\Scripts\brain.exe).Path

brain init
brain validate
brain demo
```

If you use `uv` and the Windows launcher cannot find Python, substitute `uv venv --python ">=3.11" .venv` and `uv pip install --python .venv\Scripts\python.exe -e ".[dev]"` for the two Python setup commands.

Open `runtime/exports/` to compare the Markdown plan with its JSON counterpart. Both files share the same task ID. The demo also creates a project note in `brain-vault/09-PROJECTS/Examples/`.

The `brain` alias lasts for the current PowerShell session. In a new terminal, repeat the `Set-Alias` command from the repository root or use `.\.venv\Scripts\brain.exe` directly.

### Explore the knowledge base

In Obsidian, select **Open folder as vault** and choose `brain-vault/`. Start with the [Brain Dashboard](brain-vault/00-HOME/Brain%20Dashboard.md). The vault uses native Markdown, properties, and wikilinks. No community plugins are required.

```powershell
brain search "cinematic lighting"
brain note show suspense
brain workflows list
brain plan "Plan a 40-second lighthouse mystery using Suspense"
```

After editing notes in Obsidian, run `brain index` to refresh search results and `brain dashboard` to update the dashboard statistics. Markdown is the source of truth for knowledge. SQLite stores the rebuildable search index and operational records such as task history and approvals.

### Enable local multi-agent planning

If Ollama is running with an installed local model, create a `.env` file in the repository root. This example uses Qwen3.5 0.8B.

```dotenv
BRAIN_PROVIDER=ollama
BRAIN_MODEL=qwen3.5:0.8b
BRAIN_ENDPOINT=http://127.0.0.1:11434
BRAIN_TIMEOUT=120
BRAIN_RETRIES=0
BRAIN_CONTEXT_LIMIT=1800
```

Run `brain doctor` and check that `configured_model_ready` is `true`. Restart any running API process after changing the configuration. Review model suggestions against the source notes before relying on them.

Try `brain plan "Plan a lighthouse mystery using Suspense"` after enabling Ollama. The **Agent contributions** section in the exported Markdown shows each role’s output and the note IDs supplied to it. Use `brain feedback add` to request a reviewable lesson. Run one writer at a time and stop the API before using CLI commands that write to the vault.

### Run the local API

```powershell
brain serve
```

Open the [interactive API documentation](http://127.0.0.1:8000/docs) or check [service health](http://127.0.0.1:8000/health). Stop the server with **Ctrl+C**.

> [!IMPORTANT]
> The API is designed for one trusted local user and has no authentication. Keep it on loopback. The repository includes a tracked example vault, so review changes before committing personal notes. Keep credentials out of Markdown and store backups privately.

## Development

Run the offline test suite and lint checks from the repository root.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check brain scripts tests
```

With a local Ollama model ready, run `.\.venv\Scripts\python.exe scripts/check_agents.py` for an end-to-end check on a temporary vault copy. Run `.\.venv\Scripts\python.exe scripts/evaluate_agents.py` for six focused checks of caption styling, routing explanations, and budget advice. Reports stay in `runtime/exports/`. These checks cover output requirements, not creative quality.

| Directory | Contents |
| --- | --- |
| [`brain/`](brain/) | Python planner, retrieval engine, provider adapters, CLI, and FastAPI service |
| [`brain-vault/`](brain-vault/) | Knowledge notes, agent profiles, workflows, templates, and example projects |
| [`tests/`](tests/) | Unit, integration, security, and planning evaluation tests |
| `runtime/` | Local database, exports, backups, and revision history created during use |

## Documentation

- [Architecture](docs/ARCHITECTURE.md) and [development guide](docs/DEVELOPMENT_GUIDE.md)
- [Obsidian setup](docs/OBSIDIAN_GUIDE.md), [memory](docs/MEMORY_SYSTEM.md), and [knowledge graph](docs/KNOWLEDGE_GRAPH.md)
- [Agent roles](docs/AGENT_SYSTEM.md), [model providers](docs/PROVIDER_SYSTEM.md), and [learning review](docs/LEARNING_SYSTEM.md)
- [Security, backups, and recovery](docs/SECURITY.md)
