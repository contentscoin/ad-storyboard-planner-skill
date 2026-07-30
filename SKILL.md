---
name: ad-storyboard-planner
description: Generate original advertising storyboards from award-winning ad and Korean Dolphiners-style reference patterns. Supports 15s/30s/60s runtimes, platform branching for Instagram Reels, YouTube Shorts, TikTok, in-stream and feed placements, multi-episode series campaigns, and multi-agent routing across OpenAI, Claude, and Gemini manifests. Use when planning ad concepts, scene-by-scene storyboards, hooks, product-delight links, character staging, visual composition, image/video prompts, CTA, claim safety, strict JSON storyboard contracts, series campaign arcs, or OpenCrab-backed ad reference workflows.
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
- platform, aspect ratio, runtime (15, 30, or 60 seconds)
- one promise
- proof asset, if any
- desired joy mechanism
- risk boundary
- brand tone and must-avoid constraints
- series campaign shape, if the brief covers more than one episode

If product/brand, category, audience, platform, runtime, and desired joy are known, continue with safe assumptions. Ask a question only when the product/brand is unknown or the user requests high-risk claims without proof/legal basis.

## Workflow

1. Classify risk: health, supplement, beauty efficacy, finance, insurance, medical, and safety products are high-risk.
2. Query OpenCrab workflow if available. Read `references/opencrab-workflow.md` when configuring or debugging the workflow. Otherwise read `references/pattern-matrix.md`.
3. Resolve the runtime preset and the platform profile. See "Runtime and Platform" below.
4. Select source family: award, Dolphiners, or hybrid.
5. Select a creative pattern from `references/patterns.json` and apply its guardrails, then write the product-delight hypothesis.
6. Generate six beats: hook, tension, product reveal, demo/proof, joy payoff, CTA/memory frame. Always exactly six, at every runtime.
7. For each beat, produce visual composition, character direction, product cue, delight cue, image prompt, video prompt, edit decision, and risk note.
8. Apply `references/quality-gates.md`.
9. Normalize the final answer to `references/output-contract.md`.
10. For automation, generate a strict OpenCrab task and normalize the response with `scripts/storyboard_json_wrapper.py`.

## Runtime and Platform

Three runtime presets exist. **Every preset uses exactly six beats**; only timecodes and durations change. Any other runtime is proportionally scaled from the 30s proportions with a note, never rejected.

| Beat | 15s | 30s | 60s |
| --- | --- | --- | --- |
| hook | 0-2s | 0-3s | 0-5s |
| tension | 2-4s | 3-7s | 5-13s |
| product_reveal | 4-7s | 7-12s | 13-23s |
| demo_proof | 7-10s | 12-20s | 23-40s |
| joy_payoff | 10-13s | 20-26s | 40-52s |
| cta_memory_frame | 13-15s | 26-30s | 52-60s |

Platform profiles set aspect ratio, hook window, sound default, caption policy, safe areas, and CTA style:

| Platform id | Aspect | Hook window | Sound default | Max runtime |
| --- | --- | --- | --- | --- |
| instagram_reels | 9:16 | 2s | on | 90s |
| youtube_shorts | 9:16 | 2s | on | 60s |
| tiktok | 9:16 | 1s | on | 60s |
| youtube_in_stream | 16:9 | 5s | on | 180s |
| meta_feed | 4:5 | 3s | off | 60s |
| generic | 9:16 | 3s | on | 180s |

Korean and English aliases both resolve, for example `릴스`/`reels`, `쇼츠`/`shorts`, `틱톡`/`tiktok`. An unknown platform resolves to `generic` with a note. A runtime longer than the platform maximum produces a warning and a cutdown recommendation, not a failure.

## Series Campaigns

A series is several linked spots, not one storyboard split across episodes. Each episode is a complete six-beat spot with its own single-action CTA and its own standalone product-delight link.

Arc roles are `pilot`, `escalation`, `variation`, `payoff`, `finale`. Defaults: 1 episode is `pilot`; 2 is `pilot, payoff`; 3 is `pilot, escalation, payoff`; 4 or more is `pilot`, `escalation`..., `payoff`, `finale`.

The `series` block carries `campaign_id`, `episode_index`, `episode_count`, `arc_role`, `continuity_anchors`, `carryover_from_previous`, and `setup_for_next`. Use `micro_series_cliffhanger` for cliffhanger-driven campaigns; it requires this block. A cliffhanger may never defer the product-delight link to a later episode.

## Agent Routing

`agents/routing.json` is the machine-readable routing table; `agents/openai.yaml`, `agents/claude.yaml`, and `agents/gemini.yaml` are the platform manifests. Routing is deterministic: capabilities are scored, and ties break on the lower `priority` then the alphabetically first id, so the same brief always selects the same agent.

Requirements are derived from the brief: strict-contract need, runtime, platform, series presence, and whether the brief is Korean. Routing is never performed inside the normalizer, so normalization stays independent of the environment. Record the decision under the optional `agent_routing` block when you want it in the contract.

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
- Run `python scripts/storyboard_json_wrapper.py opencrab-payload brief.json` to build the OpenCrab request body offline.
- Run `python scripts/storyboard_json_wrapper.py submit brief.json --dry-run` to inspect the submission without any network call. A real submit needs `OPENCRAB_API_URL` and `OPENCRAB_API_TOKEN`.
- Run `python scripts/storyboard_json_wrapper.py submit-local brief.json --dry-run` to inspect the LLM prompt without invoking. A real submit-local needs `OPENCRAB_LLM_CMD` or `--llm-cmd`.
- Run `python scripts/storyboard_json_wrapper.py submit-local brief.json` to generate a storyboard via a locally installed LLM (e.g. `ollama run mistral`). Set `OPENCRAB_LLM_CMD` or pass `--llm-cmd`.
- Run `python scripts/storyboard_json_wrapper.py plan-series brief.json --episodes 3 --output episodes/` to build one strict task per episode.
- Run `python scripts/storyboard_json_wrapper.py route-agent brief.json` to see the routing decision and its reason.
- Run `python scripts/storyboard_json_wrapper.py production-plan contract.json` to generate a structured production plan with per-beat breakdowns for image, video, and compositing stages. See `references/production-guide.md` for the full step-by-step production workflow.
- Run `python scripts/storyboard_json_wrapper.py run-harness contract.json` to run the full planning harness pipeline. Validates intake fields, pattern selection, beat structure, normalization, quality gates, and production handoff readiness. Outputs JSON with per-stage pass/fail results, a human-readable summary (Korean when the brief is Korean), and an overall `all_passed` flag. Exits 0 if all stages pass, 1 if any stage fails.

Both scripts write contract JSON to stdout and logs to stderr, so output stays pipeable. Use `-v` for info logs, `-q` to silence them, and `--log-format json` for machine-readable logs.

Exit codes: `0` success, `1` contract or validation failure, `2` CLI usage error, `3` I/O error.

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
- runtime plan and platform profile
- series arc position, when the brief is a series

For Korean users, answer in Korean unless they request another language.
