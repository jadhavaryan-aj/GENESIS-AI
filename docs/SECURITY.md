# Single-operator boundary

Run only on a trusted local machine. Keep the project, configured root, .env and runtime under your control. Avoid shared writable folders. Do not expose the port or use a reverse proxy. Loopback, host checks, browser-origin checks and request size limits are defensive measures. There is no authentication, TLS or tenant isolation. Local software with account access can change files and call the API.

The Brain checks relative paths and links, rejects unsafe YAML references, uses SQL parameters, limits note size and compares revision hashes. Files are atomically replaced individually. These controls do not defend against a hostile local process racing filesystem access. Agents receive quoted data and cannot run returned code. Secret filters are heuristic. Keep all credentials outside notes, briefs and feedback. Exports, backups, the database and history are private plaintext.

## Recovery

Stop the server and pause editing. Run brain validate then brain backup. Store the returned ZIP securely. It includes managed Markdown, a SQLite snapshot and a SHA-256 manifest. It excludes .env, settings, binary assets, exports, prior versions and caches. Back these up separately when needed. Only restore trusted local archives made with a compatible schema and SQLite build. Checksums cannot prove authenticity.

Use brain restore FILENAME.zip --confirm with a filename from runtime/backups. Restore validates the archive, creates a pre-restore backup and replaces Markdown and operational data. Notes added since the snapshot are removed. If interrupted use the pre-restore snapshot. Run brain index --rebuild then brain validate and brain dashboard. The current restore input limit is 256 MiB uncompressed.
