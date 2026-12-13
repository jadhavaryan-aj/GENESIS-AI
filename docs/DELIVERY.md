# Local Brain 0.1.0 · delivery report

## Open the installed copy

The repository lives at `C:\GENESIS AI\AI-Creation-Studio`. Your prior vault remains separate. In Obsidian select **Open folder as vault** and choose `C:\GENESIS AI\AI-Creation-Studio\brain-vault`. Open [Brain Dashboard](../brain-vault/00-HOME/Brain%20Dashboard.md). The Markdown and links were validated programmatically. Desktop rendering was not inspected.

PowerShell in the existing installation

```powershell
Set-Location 'C:\GENESIS AI\AI-Creation-Studio'
.\.venv\Scripts\Activate.ps1
brain status
brain doctor
brain validate
brain search "cinematic lighting"
brain note show suspense
brain agents list
brain models list
brain models recommend
brain workflows list
brain graph export
brain plan "Create a Roblox horror short"
brain dashboard
brain serve
```

Use http://127.0.0.1:8000/docs and http://127.0.0.1:8000/openapi.json while serving. Stop with Ctrl+C. The smoke server has been stopped. If script activation is restricted, run `.\.venv\Scripts\brain.exe status` and other commands using the same executable path. No execution-policy change is needed.

## Recreate an environment

Python 3.11 or newer is required. The tested interpreter is installed CPython 3.14.0 via uv. The Windows launcher did not identify this interpreter. From the repository root on this machine use these commands for a fresh environment only.

```powershell
uv venv --no-python-downloads --python 3.14 .venv
uv pip install --python .venv\Scripts\python.exe -e '.[dev]'
.\.venv\Scripts\Activate.ps1
brain init
brain index --rebuild
brain validate
python -m pytest -q
ruff check brain scripts tests
```

Alternatively run `.\scripts\setup.ps1` with uv or a registered Python and pip. The individual uv commands were used for installation. The PowerShell wrapper was not separately exercised. Dependencies are FastAPI, Uvicorn, Pydantic via Pydantic Settings, PyYAML, NetworkX, HTTPX, Typer and psutil. SQLite ships with Python. Pytest and Ruff are development extras. Installation may require network access. Default operation uses no account, keys, models, GPU or paid API. Copy .env.example to .env only for overrides. BRAIN_NAME controls the display name. The dashboard's generated section reflects it on refresh. Existing manually editable seed headings retain their original text.

## Review and recovery

```powershell
brain feedback add
brain learning list
brain backup
```

Supply a plan's project.id and the requested observations at the prompts. Substitute the actual proposal ID for ID in `brain learning approve ID` or `brain learning reject ID`. Use `brain learning rollback ID --confirm` for an approved lesson. See [security and recovery](SECURITY.md) before using `brain restore FILENAME.zip --confirm`. Backups and SQLite history remain local to this installation. Cloning source alone cannot recreate the operational history.

## Example and verification

[The Last Call](../brain-vault/09-PROJECTS/Examples/711e1d44f3614799a7e4d5b4cfca057b.md) is a simulated original short. Its [JSON](../runtime/exports/878389a1934b4afd9cd62e393218a6b5.json) and [Markdown](../runtime/exports/878389a1934b4afd9cd62e393218a6b5.md) exports use the task ID as their filename. Run `brain demo` to create a new example with fresh IDs. The original run validated the brief, retrieved six local excerpts, chose Roblox Stories, drafted a protagonist and five 8-second scenes, recorded prompts, sound and aligned animated captions, evaluated timing and continuity, exported both formats and logged a decision, experience and memory. Mock Planner was eligible. No verified video model qualified. No media was produced. Estimated API spend was USD 0.

- A clean reindex found 156 notes including 47 craft exercises, 15 agent definitions, 10 workflows and 16 model records. The [graph](../runtime/exports/graph.json) has 391 edges, no reported link errors and no isolated nodes.
- The final offline test run passed 28 tests in 17.77 seconds. One Starlette TestClient deprecation warning concerns HTTPX. Ruff checks passed. A real temporary loopback server returned 200 for health, docs, OpenAPI, status and search.
- Tests cover traversal, symlinks, unsafe YAML, attempted SQL injection, secret masking, protected paths, agent permissions, prompt boundaries, unknown or paid costs, archive tampering, review state, revision conflicts and recovery. The [local snapshot](../runtime/backups/20261213T050440-333e3242.zip) passed ZIP integrity verification. Restore was exercised only on temporary fixtures.
- No live model calls, third-party accounts, public hosting or purchases were used.

## Final layout

```text
AI-Creation-Studio/
  AGENTS.md  README.md  ROADMAP.md  CHANGELOG.md
  pyproject.toml  .env.example  .gitignore
  brain/
    __init__.py  main.py  api.py  config.py  service.py
    catalog.py  catalog.json  lessons.json  seed.py  schemas.py
    memory.py  database.py  knowledge.py  backup.py
    agents.py  providers.py  routing.py  workflows.py  production.py  planner.py
  brain-vault/
    00-HOME  01-CORE  02-AGENTS  03-KNOWLEDGE  04-AI-MODELS
    05-API-INTELLIGENCE  06-WORKFLOWS  07-PROMPT-LIBRARY
    08-MEMORY  09-PROJECTS  10-CHARACTERS  11-RESEARCH
    12-EXPERIENCES  13-DECISIONS  14-EVALUATION  15-SYSTEM
    16-TEMPLATES  17-MAPS-OF-CONTENT  98-INBOX  99-ARCHIVE
  runtime/
    assets  backups  cache  database  exports  logs  versions
  scripts/
    setup.ps1  check_api.py
  tests/
    conftest.py  evaluations  integration  security  unit
  docs/
    SPECIFICATION.md  DELIVERY.md  ARCHITECTURE.md  API_REFERENCE.md
    AGENT_SYSTEM.md  MEMORY_SYSTEM.md  KNOWLEDGE_GRAPH.md
    LEARNING_SYSTEM.md  PROVIDER_SYSTEM.md  SECURITY.md
    OBSIDIAN_GUIDE.md  DEVELOPMENT_GUIDE.md
```

## Design choices and boundaries

The implementation consolidates related Python modules and exposes maintenance through one CLI. It uses manual synchronization, a single writer and a local single-user API. Learning adds scoped lessons and archives them on rollback. It does not patch arbitrary notes. Conflict checks suggest related evidence for a human to inspect. Controller rules and typed agents share a deterministic planner. The horror demonstration has a dedicated script. Other categories largely reuse a five-beat outline, including still-image planning. Review all creative assumptions, timing feasibility, identity details and rights manually.

The optional local and external adapters lack live verification. GPU availability is unassessed. Embeddings are interfaces only. Visual inspection, automatic asset ingestion, background monitoring, robust multi-process locking, crash-atomic operations across SQLite and Markdown, multi-user security and media production are pending or outside scope. See [roadmap](../ROADMAP.md) and [architecture](ARCHITECTURE.md).
