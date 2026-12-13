# Agents

## How specialist decisions work

The Caption Specialist chooses placement, an explicit color pair and emphasis per scene. Caption text and timing remain aligned with narration. The Model Router prioritizes the next verification step. Python reports the actual selection or block from the routing policy. The Budget Manager picks a cost risk paired with a predefined precaution. These three roles use constrained JSON choices that the service validates again. Model and budget reviews use policy context and matching craft notes when available to reduce distractions from narrative details. These suggestions confer no permission to spend.

Run `python scripts/evaluate_agents.py` from the project root with Ollama enabled for a targeted local check. It makes six requests over two synthetic briefs and saves a timestamped JSON report under `runtime/exports/`. The script checks for style instructions, blocked media status with evidence requirements, and cost risks with precautions. Its word checks cannot evaluate aesthetic quality or prove that a recommendation is optimal. The two briefs can receive the same choices. Review outputs manually before expanding the allowed options in `brain/decisions.py`.

## Planning and feedback

Run `brain agents list` to inspect all 15 roles. In Ollama mode, `brain plan` calls the configured local model sequentially for the 14 video planning roles. A still workflow skips audio, captions and editing. The Learning Agent runs on `brain feedback add`. The mock provider retains the deterministic demonstration for offline testing.

Each role gets the original brief, a role-specific instruction, excerpts from approved knowledge or reviewed lessons and selected upstream drafts. Run `brain index` after vault edits. Retrieved material is reference data. No role receives a filesystem or shell tool. A missing evidence set or invalid output stops the local run. Check task records for the last successful stage. Use `python scripts/check_agents.py` for an opt-in live test in a temporary copy.

| Roles | Work contributed |
|---|---|
| Master Director, Research Agent | Title, setting, direction, grounded idea and uncertainty |
| Character Manager, Scriptwriter, Storyboard Artist | Lead identity, narration and corresponding action |
| Cinematographer, Visual Specialist | Framing, movement, lighting and generation prompts |
| Audio Specialist, Caption Specialist, Video Editor | Delivery, music, effects, caption styling and transitions |
| Thumbnail Specialist | Cover composition and rationale |
| Model Router, Budget Manager, Quality Controller | Advisory reviews of eligibility, spend risk and creative gaps |
| Learning Agent | Hypothesis and test for human approval |

Inspect Agent contributions in the Markdown plan or agent_outputs in JSON. Each record holds the model, supplied vault note IDs and a JSON string in artifact. Source IDs identify inputs and do not certify every claim. Python selects workflows, assigns equal-length slots (two to five for video), aligns caption text, and enforces permissions, routing, budgets and objective checks. A generated critique never changes a score or permission. Still plans retain the shared timeline schema with one slot.

Dependencies must refer to earlier stages. Task IDs retain history, attempts and intermediate results. PLAN_READY indicates planning completion only. A threading.Event can cancel between stages through Brain.plan. Timeouts stop waiting and fail the stage. Python cannot forcibly terminate a running worker thread. Only use trusted bounded handlers. HTTP cancellation and distributed queues are unimplemented.

Times use integer milliseconds and half-open intervals. The validator checks contiguous coverage, nested cues, asset IDs and supplied attributes. Omitted details and visual similarity require human review. Quality scores cover assessed rules only. Set BRAIN_RUBRIC to a JSON mapping of the eight keys in production.py and BRAIN_THRESHOLD to a percentage.
