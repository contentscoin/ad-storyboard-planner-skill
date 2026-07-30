---
name: ad-storyboard-planner
description: Generate original advertising storyboards from award-winning ad and Korean Dolphiners-style reference patterns. Use when planning ad concepts, scene-by-scene storyboards, hooks, product-delight links, character staging, visual composition, image/video prompts, CTA, claim safety, strict JSON storyboard contracts, or OpenCrab-backed ad reference workflows.
---

# Ad Storyboard Planner

Use this skill to turn an ad brief into an original, reference-informed storyboard. It uses the OpenCrab workflow when available and falls back to the bundled references in this skill.

OpenCrab context. `references/opencrab.json` is the single source of truth for these identifiers; `references/opencrab-workflow.md` explains the workflow. The values are restated here for quick reference and must stay in sync.

- Project: `ad-storyboard-skill-crabagent`
- Project ID: `5bd35b3d-fa6f-42f2-81f5-a6af730b50e4`
- Workflow: `Ad Storyboard Skill Workflow`
- Workflow ID: `9eedf85d-430c-4cd7-814f-dae1ee93b258`
- Kernel package: `04f03bfa-87b7-4a44-ac52-92c5f421b742`
- Award scan packages:
  - One Show: `cc52d7f5-984a-48dd-bfda-8936b5d3ae69`
  - Cannes: `2ea852b1-0847-4d39-8fc1-6aefd341041b`
  - D&AD: `ed5199ab-ee84-4e2f-9891-4b054f14479f`
- Korean Dolphiners shard packages:
  - `3d2b1ad7-eb59-44d2-a1a3-721963816229`
  - `cacdbd48-8a9d-4b49-98a0-2627a16fc641`
  - `211eae18-4510-475e-8bdc-2b106aa085ef`
  - `1e83576c-3852-4051-95d8-60d3c04401c5`

## Intake

Capture:

- product, category, target audience
- platform, aspect ratio, runtime
- one promise
- proof asset, if any
- desired joy mechanism
- risk boundary
- brand tone and must-avoid constraints

If product/brand, category, audience, platform, runtime, and desired joy are known, continue with safe assumptions. Ask a question only when the product/brand is unknown or the user requests high-risk claims without proof/legal basis.

## Workflow

1. Classify risk: health, supplement, beauty efficacy, finance, insurance, medical, and safety products are high-risk.
2. Query OpenCrab workflow if available. Read `references/opencrab-workflow.md` when configuring or debugging the workflow. Otherwise read `references/pattern-matrix.md`.
3. Select source family: award, Dolphiners, or hybrid.
4. Select a creative pattern and write the product-delight hypothesis.
5. Generate six beats: hook, tension, product reveal, demo/proof, joy payoff, CTA/memory frame.
6. For each beat, produce visual composition, character direction, product cue, delight cue, image prompt, video prompt, edit decision, and risk note.
7. Apply `references/quality-gates.md`.
8. Normalize the final answer to `references/output-contract.md`.
9. For automation, generate a strict OpenCrab task and normalize the response with `scripts/storyboard_json_wrapper.py`.

## High-Risk Rule

Missing proof blocks unsupported claims, not ideation. For high-risk products without proof assets, create a claim-safe concept skeleton using routine, package memory, serving moment, habit cue, readiness, confidence, or product memory. Put all claim evidence needs in `required_inputs`.

Never invent efficacy, treatment, prevention, diagnosis, before/after, expert, testimonial, ingredient effect, or measurable outcome claims.

## Reference Distance

Use public ads as abstract pattern references only. Do not copy source assets, frames, actors, celebrities, lines, logos, costumes, layouts, titles, or art direction. Every prompt block must include negative constraints.

## Strict Contract Mode

Use strict contract mode when the output will feed another tool, agent, OpenCrab workflow, image generator, video generator, or storyboard production pipeline.

- Return JSON when the user asks for machine-readable output or workflow automation.
- Include exactly six beats.
- Do not write `image_prompt_block`, `video_prompt_block`, or `edit_decision` as single strings.
- Expand every `image_prompt_block` into `subject`, `context`, `composition`, `lighting`, `mood`, and `negative`.
- Expand every `video_prompt_block` into `subject_motion`, `camera_motion`, `continuity`, and `duration_sec`.
- Expand every `edit_decision` into `cut_in`, `cut_out`, `rhythm`, and `why_this_shot_next`.
- Run `python scripts/storyboard_json_wrapper.py build-task brief.json --output task.txt` before calling OpenCrab when exact JSON is required.
- Run `python scripts/storyboard_json_wrapper.py normalize-response response.md --output contract.json` after an OpenCrab response. The wrapper extracts fenced/raw JSON and normalizes nested prompt fields.
- Run `python scripts/normalize_storyboard_contract.py input.json --output normalized.json` when a JSON file already exists and only needs validation/default filling.

## Output

Return:

- brief diagnosis
- selected pattern and why
- six-beat storyboard
- image/video prompt blocks
- CTA
- required inputs
- quality gates
- reference-distance notes

For Korean users, answer in Korean unless they request another language.
