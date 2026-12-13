# Architecture
CLI and HTTP share a Python service. The project root is the trust boundary. Markdown owns knowledge and human-readable records. SQLite owns tasks, approvals and audit history, with disposable search tables. Code owns permissions and workflow constraints. Typed provider output has no execution authority. The vault is a sibling of runtime so caches and secrets stay outside Obsidian.
 
Small related modules are consolidated by subsystem. Packaged JSON holds the seed catalog, and the CLI replaces duplicate maintenance scripts. Manual reindexing avoids watcher feedback loops. Each installation uses a single trusted operator and a single writer process.
