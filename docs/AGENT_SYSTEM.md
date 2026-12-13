# Agents

brain agents list exposes the 15 role definitions. Each role is a planning capability. Execution uses a common Input and Output envelope and typed project components. The planning service builds deterministic artifacts, then dispatches a bounded sequence that validates and records each handoff. The director can request optional advice. Learning is a separate operator-driven flow. No role has a filesystem or shell tool.

Dependencies must refer to earlier stages. Task IDs retain history, attempts and intermediate results. PLAN_READY indicates planning completion only. A threading.Event can cancel between stages through Brain.plan. Timeouts stop waiting and fail the stage. Python cannot forcibly terminate a running worker thread. Only use trusted bounded handlers. HTTP cancellation and distributed queues are unimplemented.

Times use integer milliseconds and half-open intervals. The validator checks contiguous coverage, nested cues, asset IDs and supplied attributes. Omitted details and visual similarity require human review. Quality scores cover assessed rules only. Set BRAIN_RUBRIC to a JSON mapping of the eight keys in production.py and BRAIN_THRESHOLD to a percentage.
