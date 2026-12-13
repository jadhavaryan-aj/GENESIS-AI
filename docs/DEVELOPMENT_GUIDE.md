# Development

Read AGENTS.md and the specification. Install editable with the dev extra. Run python -m pytest -q, ruff check brain scripts tests, ruff format --check brain scripts tests and python scripts/check_api.py. Tests use temporary directories. The smoke script reads the configured index and briefly opens a loopback socket.

The packaged catalog.json describes the folder and agent manifest. Regenerate it with python -m brain.catalog only after reviewing changes to the specification. lessons.json holds seed exercises. Initialization skips existing paths and stable IDs. Update live Markdown separately if revising seed text. Runtime SQL schema 1 uses PRAGMA user_version. Before adding migrations test both a fresh installation and an upgrade from a backup.

Use an editable installation and a trusted working directory. Do not commit private runtime data, secrets, generated personal notes or local settings. Inspect git status before staging.
