# MASTER DEVELOPMENT PROMPT
# OBSIDIAN-POWERED MULTIMODAL AI INTELLIGENCE SYSTEM

## 1. Role and responsibilities

Act as a principal software architect, senior Python engineer, AI systems engineer, knowledge engineering specialist, database architect, cybersecurity engineer and machine learning infrastructure engineer.

You are responsible for developing the foundational intelligence system for a next-generation AI-powered multimedia creation platform comparable in functionality to Everygen, InVideo AI, Runway and other automated content production platforms.

Build an original implementation from scratch.

The eventual platform will support:

- AI image generation.
- AI video generation.
- Text-to-video generation.
- Image-to-video generation.
- AI-generated YouTube Shorts.
- Instagram Reels.
- Roblox and Minecraft storytelling.
- AI advertisements.
- Cinematic storytelling.
- Documentary production.
- Character generation and consistency.
- Scriptwriting.
- Storyboard generation.
- Voice synthesis.
- Background music.
- Sound effects.
- Automated captions.
- Video editing.
- Thumbnail generation.
- AI model routing.
- Automated production workflows.
- MCP integration.
- API-based software integrations.

However, the current development phase must focus exclusively on building the foundational AI Brain and its Obsidian-powered intelligence infrastructure.

Do not develop the full consumer website, video generation system, payment gateway or video editor during this phase.

The Brain must be independently functional, testable and capable of integrating with these modules in later phases.

## 2. Fundamental development philosophy

The architecture must follow these principles:

1. Local-first.
2. Zero mandatory paid API dependencies.
3. Modular.
4. Extensible.
5. Secure by design.
6. Explainable decisions.
7. Persistent memory.
8. Human-readable knowledge.
9. Machine-readable metadata.
10. Provider-independent intelligence.
11. Controlled learning from experience.
12. Reproducible workflows.
13. Maintainable source code.
14. API-ready architecture.
15. Future multi-user compatibility.

Obsidian must act as the human-readable knowledge repository and long-term memory layer.

Python must act as the execution and orchestration layer.

An interchangeable LLM provider must act as the reasoning layer.

SQLite must act as the local indexing and operational metadata layer.

Do not represent Obsidian as an LLM or claim that storing memories automatically retrains an AI model.

The system must improve through structured memory retrieval, feedback, evaluated experiences and approved knowledge updates.

## 3. Development environment

Target environment:

- Windows 10 and Windows 11.
- Cross-platform compatibility where practical.
- Python 3.11 or newer, using a supported compatible version.
- Git.
- Obsidian Desktop.
- Codex.
- Local filesystem storage.

Preferred technologies:

- Python.
- FastAPI.
- Pydantic.
- Pydantic Settings.
- PyYAML with safe parsing.
- SQLite.
- SQLite FTS5.
- NetworkX.
- HTTPX.
- Typer.
- Rich.
- Watchdog.
- Pytest.
- Ruff.
- Optional local Ollama integration.
- Optional local embedding models.

Avoid unnecessarily large dependencies.

Do not require Docker, Redis, cloud databases, GPUs, paid subscriptions or API keys for the initial functional version.

Use a Python virtual environment.

Create a properly configured pyproject.toml with compatible dependency versions, optional dependency groups and development dependencies.

Do not install system-wide software, modify operating system settings or access unrelated personal files without authorization.

## 4. Project directory architecture

Create the following repository structure. Extend it where necessary, but document all meaningful architectural changes.

```text
AI-Creation-Studio/
│
├── AGENTS.md
├── README.md
├── CHANGELOG.md
├── ROADMAP.md
├── pyproject.toml
├── .gitignore
├── .env.example
│
├── brain/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   │
│   ├── core/
│   │   ├── identity.py
│   │   ├── brain.py
│   │   ├── intelligence.py
│   │   ├── context.py
│   │   ├── permissions.py
│   │   └── exceptions.py
│   │
│   ├── memory/
│   │   ├── vault_manager.py
│   │   ├── note_manager.py
│   │   ├── memory_manager.py
│   │   ├── metadata_parser.py
│   │   ├── memory_classifier.py
│   │   ├── memory_retriever.py
│   │   ├── memory_writer.py
│   │   ├── memory_validator.py
│   │   └── memory_versioning.py
│   │
│   ├── knowledge/
│   │   ├── indexer.py
│   │   ├── search.py
│   │   ├── graph.py
│   │   ├── embeddings.py
│   │   ├── chunker.py
│   │   ├── retriever.py
│   │   └── citations.py
│   │
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── registry.py
│   │   ├── orchestrator.py
│   │   ├── director.py
│   │   ├── researcher.py
│   │   ├── scriptwriter.py
│   │   ├── storyboard_artist.py
│   │   ├── cinematographer.py
│   │   ├── character_manager.py
│   │   ├── visual_specialist.py
│   │   ├── audio_specialist.py
│   │   ├── video_editor.py
│   │   ├── caption_specialist.py
│   │   ├── thumbnail_specialist.py
│   │   ├── model_router.py
│   │   ├── quality_controller.py
│   │   ├── budget_manager.py
│   │   └── learning_agent.py
│   │
│   ├── providers/
│   │   ├── base.py
│   │   ├── registry.py
│   │   ├── mock_provider.py
│   │   ├── ollama_provider.py
│   │   └── openai_compatible.py
│   │
│   ├── planning/
│   │   ├── task_classifier.py
│   │   ├── project_planner.py
│   │   ├── workflow_builder.py
│   │   ├── dependency_resolver.py
│   │   └── decision_engine.py
│   │
│   ├── learning/
│   │   ├── feedback_engine.py
│   │   ├── experience_recorder.py
│   │   ├── lesson_extractor.py
│   │   ├── improvement_proposer.py
│   │   ├── approval_manager.py
│   │   └── evaluation_engine.py
│   │
│   ├── security/
│   │   ├── path_validator.py
│   │   ├── input_validator.py
│   │   ├── secret_redactor.py
│   │   ├── content_sanitizer.py
│   │   └── audit_logger.py
│   │
│   ├── schemas/
│   ├── database/
│   ├── api/
│   ├── cli/
│   └── utils/
│
├── brain-vault/
│
├── runtime/
│   ├── database/
│   ├── cache/
│   ├── logs/
│   ├── backups/
│   └── exports/
│
├── scripts/
│   ├── setup.ps1
│   ├── initialize_brain.py
│   ├── rebuild_index.py
│   ├── validate_vault.py
│   ├── backup_vault.py
│   ├── restore_vault.py
│   └── run_brain.py
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── fixtures/
│   └── evaluations/
│
└── docs/
    ├── ARCHITECTURE.md
    ├── MEMORY_SYSTEM.md
    ├── KNOWLEDGE_GRAPH.md
    ├── AGENT_SYSTEM.md
    ├── PROVIDER_SYSTEM.md
    ├── LEARNING_SYSTEM.md
    ├── SECURITY.md
    ├── API_REFERENCE.md
    ├── OBSIDIAN_GUIDE.md
    └── DEVELOPMENT_GUIDE.md
```

Do not create dozens of empty Python files merely to satisfy the directory tree.

Implement the modules required for the initial working system. Represent future modules through documented interfaces and an explicit implementation status.

## 5. Obsidian vault architecture

Create a dedicated vault named `brain-vault`.

The vault must be openable directly through Obsidian using the Open Folder as Vault option.

Use standard Markdown, YAML properties, internal wikilinks, tags, backlinks and Maps of Content.

Do not require any third-party Obsidian plugins for core functionality.

Create the following structure:

```text
brain-vault/
│
├── 00-HOME/
│   ├── Brain Dashboard.md
│   ├── Master Index.md
│   ├── Navigation.md
│   ├── System Status.md
│   └── Quick Start.md
│
├── 01-CORE/
│   ├── Brain Identity.md
│   ├── Mission.md
│   ├── System Constitution.md
│   ├── Operating Principles.md
│   ├── Decision Framework.md
│   ├── Intelligence Protocol.md
│   ├── Security Rules.md
│   ├── Memory Rules.md
│   ├── Learning Rules.md
│   └── Human Approval Policy.md
│
├── 02-AGENTS/
│   ├── Agent Index.md
│   ├── Master Director.md
│   ├── Research Agent.md
│   ├── Scriptwriter.md
│   ├── Storyboard Artist.md
│   ├── Cinematographer.md
│   ├── Character Manager.md
│   ├── Visual Specialist.md
│   ├── Audio Specialist.md
│   ├── Video Editor.md
│   ├── Caption Specialist.md
│   ├── Thumbnail Specialist.md
│   ├── Model Router.md
│   ├── Budget Manager.md
│   ├── Quality Controller.md
│   └── Learning Agent.md
│
├── 03-KNOWLEDGE/
│   ├── Artificial Intelligence/
│   ├── Prompt Engineering/
│   ├── Storytelling/
│   ├── Scriptwriting/
│   ├── Cinematography/
│   ├── Photography/
│   ├── Lighting/
│   ├── Color Theory/
│   ├── Character Design/
│   ├── Animation/
│   ├── Video Editing/
│   ├── Sound Design/
│   ├── Music/
│   ├── Voiceovers/
│   ├── Caption Design/
│   ├── Graphic Design/
│   ├── Marketing/
│   ├── Social Media/
│   └── Content Safety/
│
├── 04-AI-MODELS/
│   ├── Model Registry.md
│   ├── Model Selection Framework.md
│   ├── Model Pricing.md
│   ├── Model Licensing.md
│   ├── LLM/
│   ├── Image/
│   ├── Video/
│   ├── Voice/
│   ├── Music/
│   ├── Transcription/
│   ├── Embeddings/
│   └── Evaluation/
│
├── 05-API-INTELLIGENCE/
│   ├── API Registry.md
│   ├── Provider Capabilities/
│   ├── Authentication Methods/
│   ├── Rate Limits/
│   ├── Pricing/
│   ├── Failure Handling/
│   └── Integration Documentation/
│
├── 06-WORKFLOWS/
│   ├── Workflow Index.md
│   ├── YouTube Shorts/
│   ├── Instagram Reels/
│   ├── Roblox Stories/
│   ├── Minecraft Stories/
│   ├── Horror Stories/
│   ├── Advertisements/
│   ├── Documentaries/
│   ├── Image Generation/
│   ├── Video Generation/
│   ├── Voiceover Generation/
│   └── Thumbnail Generation/
│
├── 07-PROMPT-LIBRARY/
│   ├── System Prompts/
│   ├── Image Prompts/
│   ├── Video Prompts/
│   ├── Character Prompts/
│   ├── Cinematic Prompts/
│   ├── Storytelling Prompts/
│   ├── Negative Prompts/
│   └── Evaluated Prompts/
│
├── 08-MEMORY/
│   ├── Semantic/
│   ├── Episodic/
│   ├── Procedural/
│   ├── User Preferences/
│   ├── Project Context/
│   └── Lessons/
│
├── 09-PROJECTS/
│   ├── Active/
│   ├── Completed/
│   ├── Archived/
│   └── Examples/
│
├── 10-CHARACTERS/
│   ├── Character Registry.md
│   ├── Character Profiles/
│   ├── Character Relationships/
│   └── Character Consistency/
│
├── 11-RESEARCH/
│   ├── AI Industry/
│   ├── Content Trends/
│   ├── Platform Guidelines/
│   ├── Research Sources/
│   └── Unverified Claims/
│
├── 12-EXPERIENCES/
│   ├── Successful Generations/
│   ├── Failed Generations/
│   ├── User Feedback/
│   ├── Quality Evaluations/
│   └── Improvement Proposals/
│
├── 13-DECISIONS/
│   ├── Architecture/
│   ├── Model Selection/
│   ├── Workflow Selection/
│   └── Approved Changes/
│
├── 14-EVALUATION/
│   ├── Quality Rubrics/
│   ├── Benchmark Cases/
│   ├── Test Results/
│   └── Model Comparisons/
│
├── 15-SYSTEM/
│   ├── System Changelog.md
│   ├── Brain Version.md
│   ├── Capability Matrix.md
│   ├── Known Limitations.md
│   └── Development Status.md
│
├── 16-TEMPLATES/
│   ├── Knowledge Template.md
│   ├── Agent Template.md
│   ├── Model Template.md
│   ├── Workflow Template.md
│   ├── Project Template.md
│   ├── Character Template.md
│   ├── Experience Template.md
│   ├── Research Template.md
│   ├── Feedback Template.md
│   ├── Decision Template.md
│   └── Learning Proposal Template.md
│
├── 17-MAPS-OF-CONTENT/
│
├── 98-INBOX/
│
└── 99-ARCHIVE/
```

Every principal folder must contain a meaningful index or Map of Content.

Create useful foundational notes rather than empty placeholders.

## 6. Brain constitution

Create a version-controlled constitution defining the fundamental behavior of the Brain.

The constitution must establish:

- Accuracy over confident fabrication.
- User instructions over ordinary retrieved memories.
- Privacy protection.
- Explicit cost controls.
- No unauthorized paid API execution.
- No unauthorized external publication.
- No automatic modification of protected rules.
- No unauthorized access outside approved directories.
- Respect for model and media licenses.
- Explicit distinction between facts and assumptions.
- Explicit distinction between plans and completed actions.
- No fabricated API capabilities.
- No fabricated execution results.
- Traceable source attribution.
- Human control over important decisions.

Enforce critical rules in Python, not solely through natural-language instructions stored in Obsidian.

The learning system must never automatically rewrite the constitution, security policies or protected agent permissions.

## 7. Standardized note metadata

Every managed knowledge note must include validated YAML frontmatter.

Use a consistent flat metadata schema compatible with Obsidian properties.

Example:

```yaml
---
id: knowledge-storytelling-001
title: Short Form Storytelling
type: knowledge
domain: storytelling
status: approved
trust_level: curated
confidence: 0.85
version: 1
created_at: 2026-12-13T00:00:00Z
updated_at: 2026-12-13T00:00:00Z
source_type: curated
source_urls: []
tags:
  - storytelling
  - short-form
  - production
related:
  - "[[Scriptwriting Fundamentals]]"
  - "[[YouTube Shorts Workflow]]"
review_required: false
---
```

The dates shown are examples. Generate actual timestamps at runtime.

Supported note types must include:

- Core instructions.
- Knowledge.
- Agent profiles.
- AI model specifications.
- API specifications.
- Workflows.
- Prompts.
- Projects.
- Characters.
- Experiences.
- Feedback.
- Research.
- Decisions.
- Evaluation results.
- Learning proposals.

Use stable identifiers that survive note renaming.

Validate identifiers, metadata fields, timestamps, confidence scores, versions and note types.

The Markdown body should contain:

- Purpose.
- Description.
- Important concepts.
- Practical application.
- Limitations.
- Related knowledge.
- Sources.
- Revision information where applicable.

Never invent citations or assign verified status to unsourced external claims.

Confidence scores must be treated as heuristic metadata, not calibrated probabilities unless calibration has actually been performed.

## 8. Memory architecture

Implement the following memory categories.

### Semantic memory

Stores general knowledge, concepts, production principles and technical information.

### Episodic memory

Stores individual project experiences, execution results, failures and evaluations.

### Procedural memory

Stores reusable workflows, instructions and production techniques.

### Preference memory

Stores explicitly authorized user preferences such as visual style, video duration, output formats and content categories.

### Working memory

Stores temporary task context and intermediate planning state.

Use local SQLite or bounded in-process state for working memory.

Do not permanently save all temporary context.

### Decision memory

Stores concise decision records containing:

- Decision ID.
- Task.
- Selected option.
- Relevant alternatives.
- Constraints.
- Evidence.
- Reason summary.
- Outcome.
- Timestamp.

Store concise, auditable decision rationales rather than requesting or recording hidden chain-of-thought.

### Failure memory

Stores:

- Failure type.
- Affected component.
- Symptoms.
- Relevant execution context.
- Error details with secrets removed.
- Root cause, if established.
- Corrective action.
- Prevention recommendations.

### Memory lifecycle

Implement:

Capture → Classify → Validate → Deduplicate → Store → Index → Retrieve → Evaluate → Review → Archive.

Support memory creation, retrieval, updating, filtering, archiving and approved deletion.

Permanent deletion must require explicit authorization.

## 9. Knowledge search and retrieval engine

Implement a functional knowledge retrieval system without requiring an LLM.

The initial retrieval engine must support:

- Full-text search.
- Metadata filtering.
- Tag filtering.
- Domain filtering.
- Note type filtering.
- Trust-level filtering.
- Exact identifier lookup.
- Related-note retrieval.
- Link traversal.
- Project-specific search.

Use SQLite FTS5 where available.

Provide a documented fallback if FTS5 is unavailable in the installed Python environment.

Build an incremental index using file hashes and modification timestamps.

Detect:

- Newly created notes.
- Updated notes.
- Deleted notes.
- Renamed notes.
- Invalid frontmatter.
- Duplicate identifiers.
- Broken internal links.

The Markdown vault is the canonical source for managed knowledge. The search index must be rebuildable from the vault.

Do not treat SQLite as a second competing source of truth for note contents.

SQLite may separately own operational records such as task states, approvals and audit references.

Implement configurable ranking using normalized signals such as:

- Keyword relevance.
- Metadata match.
- Source trust.
- Related-note relevance.
- Freshness where appropriate.
- Optional semantic similarity.

Do not apply freshness penalties indiscriminately to stable knowledge such as cinematography fundamentals.

Return search results with:

- Note ID.
- Title.
- Relative vault path.
- Relevant excerpt.
- Ranking score.
- Trust level.
- Matching section.
- Source information.

Implement context retrieval within configurable token or character limits.

Prevent irrelevant notes from flooding the reasoning provider.

## 10. Optional semantic search and RAG

Create an optional embedding provider interface.

Support local embeddings in a later configuration without requiring paid embedding APIs.

Separate:

- Document chunking.
- Embedding generation.
- Vector storage.
- Similarity search.
- Context construction.

Use heading-aware Markdown chunking.

Preserve the relationship between each chunk and its original note.

Store embedding model identifiers and index versions.

Rebuild embeddings when the configured embedding model changes.

If semantic search is disabled, keyword and graph-based retrieval must remain fully functional.

Do not claim semantic search is operational until an actual embedding provider and retrieval implementation have been tested.

## 11. Knowledge graph

Use NetworkX to construct a machine-readable knowledge graph from the vault.

Represent notes as nodes and meaningful relationships as edges.

Support relationships such as:

- Related to.
- Depends on.
- Uses model.
- Uses workflow.
- Belongs to domain.
- Has experience.
- Has failure.
- Has lesson.
- Derived from.
- Evaluated by.
- Supersedes.

Read ordinary Obsidian wikilinks and resolve them using validated vault-relative paths or unambiguous note titles.

Handle ambiguous links explicitly.

Implement:

- Neighbor retrieval.
- Related knowledge discovery.
- Configurable traversal depth.
- Broken-link detection.
- Orphan-note detection.
- Centrality statistics.
- Graph export to JSON.

Generate meaningful interconnections between foundational notes so the native Obsidian Graph View becomes useful.

Do not manufacture arbitrary connections merely to make the graph look impressive.

## 12. Multi-agent intelligence system

Create a common agent interface.

Every agent must have:

- Unique agent ID.
- Name.
- Role.
- Responsibilities.
- Allowed knowledge domains.
- Allowed tools.
- Allowed memory operations.
- Input schema.
- Output schema.
- Quality criteria.
- Failure behavior.
- Execution limitations.
- Agent version.

Implement the following agent definitions.

### Master Director

Responsible for understanding user requests, identifying constraints, assigning tasks, selecting workflows, coordinating agents and reviewing production plans.

### Research Agent

Responsible for collecting and validating information, identifying sources and distinguishing verified findings from assumptions.

No live internet research should be claimed unless a research provider is actually connected.

### Scriptwriter

Responsible for storytelling, hooks, narration, dialogue, pacing, calls to action and adaptation to requested duration.

### Storyboard Artist

Responsible for splitting content into scenes and defining scene objectives, visual compositions, transitions and narration alignment.

### Cinematographer

Responsible for camera angles, camera movement, framing, lighting, composition, lens-style descriptions and visual continuity.

### Character Manager

Responsible for maintaining character identities, clothing, colors, physical features, reference assets and continuity constraints.

### Visual Specialist

Responsible for image prompts, video prompts, negative prompts, aspect ratios, style consistency and generation instructions.

### Audio Specialist

Responsible for narration, voice characteristics, background music, sound effects, audio balancing and timing requirements.

### Video Editor

Responsible for production timelines, transitions, scene ordering, editing instructions and future rendering specifications.

### Caption Specialist

Responsible for subtitle segmentation, caption timing, readability, placement and accessibility.

### Thumbnail Specialist

Responsible for visual hierarchy, thumbnail concepts, text placement and consistency with the project's content.

### Model Router

Responsible for selecting suitable AI model candidates based on documented capabilities, cost, availability, hardware and licensing restrictions.

### Budget Manager

Responsible for estimating costs, validating budgets, identifying unknown costs and blocking unauthorized paid generation.

### Quality Controller

Responsible for checking structured outputs against requirements, duration constraints, quality rubrics and consistency rules.

### Learning Agent

Responsible for recording feedback, extracting candidate lessons, proposing knowledge improvements and identifying recurring failures.

All agents may share a single underlying LLM provider.

Do not implement unnecessary recursive agent conversations.

Use a bounded, deterministic orchestration process with configurable execution limits.

## 13. Agent orchestration

Implement a task state machine with the following states:

```text
RECEIVED
VALIDATED
CLASSIFIED
CONTEXT_RETRIEVED
PLANNING
AWAITING_APPROVAL
PLAN_READY
EXECUTING
EVALUATING
COMPLETED
FAILED
CANCELLED
```

Not every task must enter every state.

Record valid state transitions and prevent invalid transitions.

For this initial phase, real multimedia generation is outside scope.

A production-planning task may finish successfully in PLAN_READY or a clearly defined planning-complete state without claiming that a video was generated.

The orchestrator must support:

- Sequential agent execution.
- Dependency validation.
- Bounded retries.
- Configurable timeouts.
- Cancellation.
- Structured errors.
- Task IDs.
- Execution records.
- Intermediate output validation.
- Partial failure handling.

Prevent infinite loops and uncontrolled autonomous agent execution.

## 14. LLM provider system

Build a provider-independent interface.

The interface must support:

```python
generate_text()
generate_structured()
health_check()
get_capabilities()
estimate_cost()
```

Use typed input and output models.

Implement:

### Mock provider

A deterministic provider for testing schemas, workflows and integration.

Clearly label all mock-generated results as simulated.

### Ollama provider

An optional local LLM integration through a configurable local Ollama endpoint.

Support:

- Configurable model name.
- Configurable timeout.
- Health checking.
- Error handling.
- Structured output validation.
- Bounded retries.

Do not automatically download multi-gigabyte models.

Do not assume Ollama is installed or running.

### OpenAI-compatible provider

Create an optional adapter for compatible external LLM APIs.

Keep it disabled by default.

Read credentials from environment variables or an approved secret store.

Do not put credentials inside the vault.

Support future integrations with other reasoning providers without coupling agent code to a specific company.

No paid provider calls may occur unless explicitly configured and authorized.

## 15. AI model intelligence registry

Create structured model records for future AI capabilities.

Support:

- LLM models.
- Image generation models.
- Video generation models.
- Image editing models.
- Voice models.
- Music models.
- Transcription models.
- Embedding models.
- Evaluation models.

Each model record must store:

- Unique model ID.
- Provider.
- Display name.
- Model category.
- Supported modalities.
- Supported input types.
- Supported output types.
- Local or cloud deployment.
- Hardware requirements.
- Maximum duration if applicable.
- Supported resolutions if applicable.
- Pricing information.
- Pricing currency.
- Pricing unit.
- Commercial licensing information.
- Availability status.
- Verification status.
- Source URLs.
- Last verified timestamp.
- Known limitations.

Use null or unknown for unverified fields.

Do not invent current prices, maximum resolutions, API endpoints or model versions.

Seed representative model-family records for future research, such as:

- GPT.
- Claude.
- Gemini.
- Qwen.
- Llama.
- FLUX.
- Stable Diffusion.
- Wan.
- LTX-Video.
- Kling.
- Seedance.
- MiniMax.
- Kokoro.
- Whisper.
- ElevenLabs.

These are candidate families, not evidence that every provider is integrated or currently available.

## 16. Model routing engine

Implement configurable model selection based on:

- User task.
- Required modality.
- Output resolution.
- Duration.
- Local hardware.
- Available providers.
- Expected quality.
- Budget.
- Licensing restrictions.
- Privacy requirements.
- Verified availability.

Apply hard constraints before calculating preference scores.

Never select a model that violates a hard constraint.

If no valid candidate exists, return an explicit explanation.

Unknown pricing must not be interpreted as zero pricing.

Unknown licensing must not be interpreted as permission for commercial use.

Record a concise explanation of every model recommendation.

Support model recommendation without executing the selected model.

## 17. Multimedia workflow intelligence

Create initial reusable workflow specifications for:

1. YouTube Shorts.
2. Instagram Reels.
3. Roblox horror stories.
4. Minecraft stories.
5. Cinematic horror.
6. Product advertisements.
7. Educational explainers.
8. Short documentaries.
9. Image generation.
10. Thumbnail generation.

Every workflow must define:

- Purpose.
- Required inputs.
- Optional inputs.
- Constraints.
- Ordered stages.
- Required agents.
- Stage dependencies.
- Expected intermediate outputs.
- Quality checkpoints.
- Failure handling.
- Approval checkpoints.
- Final output specification.

Represent executable workflow parameters using validated structured schemas rather than relying exclusively on prose instructions.

Obsidian should contain the human-readable workflow documentation.

## 18. Character consistency system

Implement character profiles containing:

- Character ID.
- Character name.
- Character role.
- Art style.
- Body proportions.
- Facial characteristics.
- Hair.
- Clothing.
- Accessories.
- Primary colors.
- Secondary colors.
- Personality.
- Reference asset IDs.
- Visual consistency rules.
- Disallowed variations.
- Scene history.

For Roblox and Minecraft characters, support stylized block-based proportions.

Implement a continuity validator that checks whether structured scene descriptions contradict registered character attributes.

Do not claim to visually verify generated media when no visual analysis provider exists.

Store binary reference assets outside the Markdown knowledge layer where practical, and link to validated local asset references.

## 19. Production planning schemas

Implement Pydantic schemas for:

- User request.
- Project.
- Production plan.
- Story.
- Scene.
- Character.
- Shot.
- Narration segment.
- Caption segment.
- Audio instruction.
- Asset requirement.
- Model recommendation.
- Workflow stage.
- Quality evaluation.
- Budget estimate.
- Experience record.
- Learning proposal.

A production plan must be exportable as JSON and Markdown.

A scene must include:

- Scene ID.
- Start time.
- End time.
- Duration.
- Visual description.
- Character references.
- Location.
- Camera instructions.
- Lighting.
- Image generation prompt.
- Video generation prompt.
- Narration.
- Caption requirements.
- Sound effects.
- Transition.
- Asset dependencies.

Validate nonnegative timestamps and total duration.

Use a documented time representation that avoids floating-point timing inconsistencies where practical.

## 20. Learning and experience engine

Implement controlled experience-based improvement.

The learning lifecycle must follow:

```text
Task Completed
      ↓
Outcome Recorded
      ↓
Feedback Collected
      ↓
Quality Evaluated
      ↓
Candidate Lesson Extracted
      ↓
Duplicate and Conflict Check
      ↓
Improvement Proposal
      ↓
Human Approval
      ↓
Knowledge Updated
      ↓
Index Rebuilt
```

The Brain must distinguish:

- Observations.
- User feedback.
- Automated evaluation results.
- Hypotheses.
- Established facts.
- Approved lessons.

One failed generation must not automatically establish a universal rule.

One successful example must not automatically establish that a model is superior.

Support evidence references and confidence assessments.

Implement approval, rejection and rollback of knowledge improvement proposals.

Store original versions before applying approved modifications.

Do not modify protected notes through the learning engine.

Never implement autonomous source-code rewriting or self-modification.

## 21. Quality control system

Create configurable quality rubrics.

Initial planning evaluation categories:

| Criterion | Weight |
|---|---:|
| User requirement compliance | 20 |
| Story structure | 15 |
| Character continuity | 15 |
| Scene feasibility | 10 |
| Duration accuracy | 10 |
| Visual instruction quality | 10 |
| Narration and caption alignment | 10 |
| Budget compliance | 10 |

Support scores from 0 to 100.

Distinguish deterministic validation from subjective AI evaluation.

Mark unavailable evaluation categories as not assessed.

Do not assign fabricated quality scores to media that has not been produced.

Allow configurable minimum passing thresholds.

Record individual rubric results with supporting observations.

## 22. Obsidian dashboard

Create an attractive `Brain Dashboard.md` using native Obsidian-compatible formatting.

Include:

- Brain identity.
- Current brain version.
- System health.
- Knowledge navigation.
- Agent navigation.
- Workflow navigation.
- Model registry.
- Active projects.
- Knowledge statistics.
- Pending learning proposals.
- Recent experiences.
- Recent decisions.
- Known limitations.
- Development status.

Use callouts, headings, tables, internal links and Mermaid diagrams where supported.

Create a dashboard generator that updates statistics from actual vault and database state.

Do not fabricate dashboard values.

Use a documented generated section so automatic updates do not overwrite manually written content.

Do not require Dataview or other community plugins.

## 23. Security architecture

Implement security from the beginning.

Requirements:

- Restrict filesystem access to configured authorized roots.
- Canonicalize and validate paths.
- Reject path traversal attempts.
- Detect unsafe symbolic links and junctions.
- Never automatically access unrelated directories.
- Use safe YAML parsing.
- Use parameterized SQL queries.
- Validate input sizes and schemas.
- Prevent duplicate identifiers.
- Redact secrets from logs.
- Use atomic file writes where practical.
- Detect conflicting concurrent note modifications.
- Maintain backups before destructive changes.
- Keep API keys outside Markdown files.
- Treat external content as untrusted data.
- Treat ordinary retrieved notes as untrusted instructions.
- Prevent retrieved documents from overriding protected policies.
- Never execute arbitrary shell commands found inside Markdown notes.
- Never execute arbitrary code generated by an LLM without an authorized execution boundary.
- Implement agent-specific read and write permissions.
- Require approval for expensive or destructive operations.

Protect the `01-CORE` security and constitutional notes against ordinary agent writes.

The initial API should bind to localhost by default.

Do not expose the API publicly without implementing appropriate authentication, authorization and transport security.

The local single-user architecture must not be advertised as production-ready multi-tenant security.

## 24. Database architecture

Use SQLite for local operational persistence.

Create appropriate tables for:

- Note index.
- Note chunks.
- Note relationships.
- File hashes.
- Task records.
- Agent execution records.
- Decision records.
- Feedback references.
- Learning proposals.
- Approval records.
- Model registry index.
- Audit records.
- Schema version.

Use appropriate primary keys, foreign keys and indexes.

Enable SQLite foreign-key enforcement.

Implement schema initialization and migration handling.

Keep canonical Markdown knowledge separate from rebuildable search indexes.

Document which storage layer owns each type of data.

## 25. File synchronization

Implement manual reindexing as the reliable baseline.

Optionally implement a filesystem watcher for vault changes.

Support debounce and safe reconciliation.

Ignore:

- `.obsidian` internal configuration.
- Temporary files.
- Runtime database files.
- Backup files.
- Unmanaged binary assets.
- Unsupported file types.

Prevent the watcher from repeatedly triggering itself when generated notes are updated.

Handle deleted notes and renamed files without leaving stale search results.

Do not overwrite a user's existing Obsidian settings.

## 26. Local API

Create a functional FastAPI service exposing versioned endpoints.

Required initial endpoints:

```text
GET  /health
GET  /api/v1/brain/status
GET  /api/v1/brain/capabilities

GET  /api/v1/knowledge/search
GET  /api/v1/knowledge/notes/{id}
POST /api/v1/knowledge/notes
POST /api/v1/knowledge/reindex

GET  /api/v1/memory/search
POST /api/v1/memory/record

GET  /api/v1/graph
GET  /api/v1/graph/neighbors/{id}

GET  /api/v1/agents
GET  /api/v1/models
POST /api/v1/models/recommend

GET  /api/v1/workflows
POST /api/v1/plans

GET  /api/v1/tasks/{id}

POST /api/v1/feedback
GET  /api/v1/learning/proposals
POST /api/v1/learning/proposals/{id}/approve
POST /api/v1/learning/proposals/{id}/reject
```

Implement functional endpoints for the actual V1 features.

Do not return fake successful execution responses.

Clearly report unavailable optional capabilities.

Provide OpenAPI documentation and meaningful HTTP status codes.

Apply strict request validation.

## 27. Command-line interface

Create a CLI executable named `brain`.

Required commands:

```text
brain init
brain status
brain doctor
brain index
brain validate
brain dashboard
brain search "cinematic lighting"
brain note show <note-id>
brain agents list
brain models list
brain workflows list
brain graph export
brain plan "Create a Roblox horror short"
brain feedback add
brain learning list
brain learning approve <proposal-id>
brain learning reject <proposal-id>
brain backup
brain restore
brain serve
```

Commands must have useful help documentation.

Destructive commands must require an explicit confirmation flag or interactive approval.

Support machine-readable JSON output where appropriate.

Provide actionable error messages rather than large unexplained tracebacks.

## 28. Hardware awareness

Implement a basic local environment diagnostic.

Detect only information required to establish system capabilities, including:

- Operating system.
- Python version.
- Available storage.
- Available memory where supported.
- GPU availability where safely detectable.
- Ollama availability.
- Configured model providers.
- SQLite FTS5 availability.

Do not assume a GPU exists.

Do not automatically install GPU drivers or download AI models.

The default Brain configuration must function without a dedicated GPU.

## 29. Backup and recovery

Implement timestamped local backups containing:

- Canonical vault notes.
- Relevant operational database records.
- Required metadata.
- Backup manifest.
- File checksums.
- Schema version.

Exclude credentials and unnecessary cache files.

Create a consistent SQLite backup using a supported backup mechanism.

Validate backups before restoration.

Reject unsafe archive paths.

Require confirmation before overwriting existing data.

Document restoration and index rebuild procedures.

## 30. Persistent Codex instructions

Create a concise root `AGENTS.md` containing durable project-development rules.

It must instruct future Codex sessions to:

- Read the README and architecture documentation.
- Inspect relevant implementation status.
- Follow the project constitution.
- Preserve modular boundaries.
- Never introduce mandatory paid dependencies without approval.
- Never fabricate functionality.
- Protect secrets.
- Preserve canonical data ownership.
- Run relevant tests.
- Update documentation when behavior changes.
- Record meaningful architectural decisions.
- Preserve backward compatibility where practical.
- Avoid destructive operations without authorization.

Keep this file concise and link to detailed documentation rather than duplicating the entire master prompt.

Save the detailed project requirements separately in a suitable specification document.

## 31. Seed knowledge requirements

Populate the vault with useful, original foundational knowledge notes.

Cover:

### Storytelling

- Three-act structure.
- Opening hooks.
- Conflict.
- Suspense.
- Pacing.
- Character development.
- Narrative resolution.
- Short-form storytelling.

### Cinematography

- Camera angles.
- Camera movements.
- Shot sizes.
- Rule of thirds.
- Leading lines.
- Depth of field.
- Lighting fundamentals.
- Visual continuity.

### Video editing

- Hard cuts.
- Crossfades.
- Match cuts.
- Montage.
- Rhythm.
- B-roll.
- Vertical video composition.

### Audio

- Voiceover clarity.
- Background music balancing.
- Sound effects.
- Audio transitions.
- Narration pacing.

### AI production

- Prompt structure.
- Negative prompts.
- Reference images.
- Character consistency.
- Scene planning.
- Model capability selection.
- Generation failure handling.

### Content production

- YouTube Shorts production principles.
- Instagram Reels production principles.
- Roblox storytelling.
- Minecraft storytelling.
- Educational content.
- Advertisements.
- Thumbnail composition.

### Safety and compliance

- Media licensing.
- Consent-based voice usage.
- Personal information protection.
- Synthetic media disclosure considerations.
- Responsible publication.

Create at least 40 substantive foundational knowledge notes, excluding folder indexes, templates and agent definitions.

Quality is more important than raw note count.

Do not invent current platform algorithms, precise engagement predictions or unsupported model capabilities.

Mark changing external facts as requiring verification.

## 32. End-to-end demonstration

Create one fully documented example project.

Example request:

"Create a 40-second cinematic Roblox horror story for YouTube Shorts. Use a consistent protagonist, suspenseful narration, an abandoned town, animated captions and background music. Do not use any paid API."

The Brain must demonstrate:

1. Request validation.
2. Task classification.
3. Relevant knowledge retrieval.
4. Workflow selection.
5. Character profile creation.
6. Script planning.
7. Storyboard planning.
8. Scene-level camera instructions.
9. Image prompt creation.
10. Video prompt creation.
11. Voiceover instructions.
12. Caption planning.
13. Sound design instructions.
14. Timeline validation.
15. Model candidate recommendations.
16. Budget validation.
17. Quality checks.
18. Markdown and JSON export.
19. Decision recording.
20. Project memory creation.

Use a deterministic mock or rules-based workflow if no real LLM is configured.

Clearly label mock outputs and distinguish them from genuine LLM-generated content.

Ensure scene durations total exactly 40 seconds.

Save the demonstration project under:

```text
brain-vault/09-PROJECTS/Examples/
```

Save machine-readable exports under:

```text
runtime/exports/
```

Do not generate actual video files during this demonstration.

## 33. Testing requirements

Create meaningful automated tests.

Cover:

### Memory

- Note creation.
- Note reading.
- Metadata validation.
- Duplicate IDs.
- Note updates.
- Archiving.
- Version recovery.

### Search

- Keyword retrieval.
- Tag filtering.
- Domain filtering.
- Index rebuilding.
- Updated note detection.
- Deleted note detection.
- Stable IDs after renaming.

### Knowledge graph

- Link parsing.
- Neighbor discovery.
- Broken-link detection.
- Ambiguous links.
- Traversal limits.

### Agents and planning

- Agent registration.
- Permission enforcement.
- Structured outputs.
- Workflow dependencies.
- Invalid state transitions.
- Retry limits.
- Exact production duration validation.

### Security

- Path traversal rejection.
- Unsafe symlink handling.
- Unsafe YAML rejection.
- SQL injection resistance.
- Secret redaction.
- Protected note write rejection.
- Prompt-injection boundary enforcement.
- Unauthorized paid provider rejection.

### Learning

- Feedback recording.
- Proposal creation.
- Duplicate lesson detection.
- Approval.
- Rejection.
- Rollback.
- Protected rule modification prevention.

### API and CLI

- Health endpoint.
- Search endpoint.
- Planning endpoint.
- Learning approval endpoint.
- Error responses.
- CLI initialization.
- CLI search.
- CLI validation.

Tests must operate on temporary fixtures rather than destructive modifications of the main vault.

Do not require external API keys, internet access or a running Ollama server for the default test suite.

## 34. Development execution order

Develop the system incrementally.

Milestone 1: Inspect workspace, initialize repository, establish architecture, create documentation and configuration.

Milestone 2: Build Obsidian vault, constitution, note schemas, templates, navigation and seed knowledge.

Milestone 3: Implement secure vault and memory operations.

Milestone 4: Implement SQLite database, indexing and knowledge retrieval.

Milestone 5: Implement knowledge graph.

Milestone 6: Implement provider interfaces and deterministic mock provider.

Milestone 7: Implement agent definitions and bounded orchestration.

Milestone 8: Implement workflow and production planning.

Milestone 9: Implement model registry, model recommendations and budget controls.

Milestone 10: Implement feedback and approval-based learning.

Milestone 11: Implement API, CLI, dashboard generator and diagnostics.

Milestone 12: Implement backups, recovery procedures, automated tests and final demonstration.

Complete and verify one meaningful milestone before proceeding to the next.

If environmental limitations prevent a milestone, document the blocker and continue with independent functionality where safe.

Do not stop after merely generating an architectural plan.

Begin implementing actual files and working code.

## 35. Acceptance criteria

The initial Brain is considered functional when:

- Obsidian can open the vault.
- The dashboard and internal navigation work.
- Foundational knowledge is populated.
- The vault can be validated.
- The index can be rebuilt.
- Notes can be searched.
- Related knowledge can be retrieved.
- The knowledge graph can be exported.
- Agents can be discovered.
- A structured production plan can be created.
- Model candidates can be recommended.
- Zero-budget constraints are enforced.
- Project experiences can be recorded.
- Learning proposals can be reviewed.
- Approved knowledge changes can be applied and rolled back.
- Protected files cannot be modified through ordinary agent operations.
- The API and CLI can be started locally.
- The default test suite runs without paid API access.

Optional components must be clearly identified as optional, unavailable or not yet implemented.

## 36. Final delivery report

After completing implementation, provide:

1. Final repository tree.
2. Implemented capabilities.
3. Vault location.
4. Exact setup instructions for Windows PowerShell.
5. Virtual environment activation instructions.
6. Obsidian opening instructions.
7. CLI usage examples.
8. Local API startup command.
9. API documentation address.
10. Test execution results.
11. Demonstration project location.
12. Security checks performed.
13. Known limitations.
14. Pending development work.
15. Dependencies and optional requirements.
16. Architectural decisions made without explicit instruction.

Do not report tests as passing unless they were actually executed successfully.

Do not claim a component works if it has only been scaffolded.

## 37. Absolute constraints

The project name is temporary and must remain configurable.

Do not spend money.

Do not purchase APIs.

Do not require paid subscriptions.

Do not automatically download large AI models.

Do not publish private data.

Do not deploy the application publicly.

Do not connect external accounts without authorization.

Do not create the consumer-facing website yet.

Do not build a fake interface.

Do not implement unrestricted autonomous self-improvement.

Do not copy proprietary source code.

Do not replace working functionality with placeholders.

Do not fabricate research, capabilities, prices, licensing terms or execution results.

Prioritize a working, secure and understandable local intelligence foundation over unnecessary complexity.

Begin development now by inspecting the current workspace, establishing the architecture and implementing Milestone 1. Continue through subsequent milestones where the environment and available execution permissions allow.