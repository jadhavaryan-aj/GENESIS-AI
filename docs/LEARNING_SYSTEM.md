# Review loop

After a PLAN_READY result, run brain feedback add. Supply the task ID, observation and feedback. In Ollama mode the Learning Agent proposes a scoped lesson and a test. An explicit --hypothesis takes precedence over the generated candidate. Mock mode requires a hypothesis. Review the saved evidence, objective checks and suggested related lessons. Matching normalized proposals are reused. Conflicts require human judgment. Do not generalize from one example.

Use brain learning list and inspect the pending note. Approve or reject its ID. Approval creates a separate reviewed lesson eligible for matching future retrieval. Rejection leaves it out. Rollback archives the lesson and retains history. Proposal snapshots precede edits. Changed proposals and edited lesson bodies can block automatic review. No protected source, provider or rule is rewritten. The model is never retrained.

SQLite owns the approval trail. Keep the operational database with the vault for review continuity. File writes and SQL commits are separate. After an interruption compare proposal notes, history and backups before retrying.
