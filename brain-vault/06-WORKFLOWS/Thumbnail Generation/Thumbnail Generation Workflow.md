---
id: thumbnail-generation-workflow
title: Thumbnail Generation Workflow
type: workflow
domain: workflows
status: approved
trust_level: curated
confidence: 0.7
version: 1
created_at: '2026-12-13T04:56:29.742123Z'
updated_at: '2026-12-13T04:56:29.742123Z'
source_type: original
source_urls: []
tags:
- workflows
related:
- '[[Workflow Index]]'
review_required: false
---
# Thumbnail Generation Workflow

**name**  Thumbnail Generation Workflow

**purpose**  Compress the premise into a cover

**required**  ['subject brief']

**optional**  ['reference IDs', 'style']

**constraints**  ['legible at small size', 'planning only', 'no paid calls']

**failure**  Stop at the failed stage and review recorded inputs before retry.

**approval**  Approve the brief and inspect the final draft before any production.

**final**  Markdown and JSON planning package

## Sequence
1. Master Director after brief → brief. Check constraints.
2. Research Agent after Master Director → citations. Check sources.
3. Character Manager after Research Agent → identity card. Check invariants.
4. Scriptwriter after Character Manager → beats. Check payoff.
5. Storyboard Artist after Scriptwriter → scene sequence. Check order.
6. Cinematographer after Storyboard Artist → shots. Check direction.
7. Visual Specialist after Cinematographer → prompts. Check style.
8. Thumbnail Specialist after Visual Specialist → cover. Check readability.
9. Model Router after Thumbnail Specialist → candidates. Check availability.
10. Budget Manager after Model Router → estimate. Check zero spend.
11. Quality Controller after Budget Manager → rubric. Check unassessed criteria.
[[Workflow Index]]
