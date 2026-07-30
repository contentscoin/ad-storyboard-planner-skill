# Rules for Coding Agents

Read this before changing anything in this repository.

## Verification

`python3 scripts/run_checks.py` must exit 0 with every check reporting `PASS`. Run it after each change, not only at the end. It must keep working with **no third-party packages installed**.

## Runtime Target

- Target **Python 3.9**. It is the local runtime.
- Every module keeps `from __future__ import annotations`.
- Never *evaluate* PEP 604 (`X | Y`) or PEP 585 (`list[int]`) forms at runtime. They are legal in annotations only. No `isinstance(x, int | str)`, no `cast(list[str], ...)`.
- Use `typing.Dict`, `typing.List`, `typing.Optional`, and `typing.Tuple` for anything evaluated at runtime.

## Dependencies

- `scripts/` is **standard library only**. No imports outside the stdlib, ever.
- `mypy` and `ruff` in `requirements-dev.txt` are CI-only. If the lint job cannot install them, that is infrastructure, not a code failure. The stdlib test matrix is the authoritative gate.
- Tests use stdlib `unittest`. `unittest.TestCase` classes also run under pytest if someone installs it.

## Domain Invariants

These are non-negotiable. A change that breaks one is wrong, not a trade-off.

- **Exactly six beats**, in order: `hook`, `tension`, `product_reveal`, `demo_proof`, `joy_payoff`, `cta_memory_frame`. At every runtime, on every platform, in every series episode. `normalize_contract` hard-fails on any other count.
- `image_prompt_block` is an object with `subject`, `context`, `composition`, `lighting`, `mood`, `negative`. Never a string.
- `video_prompt_block` is an object with `subject_motion`, `camera_motion`, `continuity`, `duration_sec`. Never a string.
- `edit_decision` is an object with `cut_in`, `cut_out`, `rhythm`, `why_this_shot_next`. Never a string.
- `cta.single_action` stays `true`. Interactive branching is modelled as one "choose one" action resolving to a single CTA.
- Quality gate minimums: `product_clarity >= 4`, `brand_linkage >= 4`, `attention >= 3`, `action_clarity >= 3`, plus `claim_safety` and `reference_distance` as pass/revise/fail.
- Beat durations sum exactly to the runtime, and timecodes are contiguous.

## Claim Safety and Reference Distance

- Health, supplement, beauty efficacy, finance, insurance, medical, and safety products are high-risk.
- **Missing proof blocks unsupported claims, never ideation.** Put evidence needs in `required_inputs` and keep going.
- Never invent efficacy, treatment, prevention, diagnosis, before/after, expert, testimonial, ingredient-effect, or measurable-outcome claims.
- Public ads are abstract pattern references only. Never copy source assets, frames, actors, celebrities, lines, logos, costumes, layouts, titles, or art direction.
- Every new pattern ships with an explicit non-empty `guardrails` list in the same change. Never add a bare pattern name.

## Data Files

Machine-readable data is **JSON, not YAML** — `pyyaml` is unavailable in the verification runtime. YAML survives only where an external platform reads it (`agents/*.yaml`).

These files are single sources of truth and must stay in sync with their Markdown companions. Drift tests enforce it:

| Source of truth | Companion doc |
| --- | --- |
| `references/patterns.json` | `references/pattern-matrix.md` |
| `references/opencrab.json` | `SKILL.md` and `references/opencrab-workflow.md` |
| `agents/routing.json` | `agents/*.yaml` |

## CLI Conventions

- Contract JSON goes to **stdout**. Logs go to **stderr**. Never mix them, or piping breaks.
- Exit codes: `0` success, `1` contract/validation failure, `2` usage error, `3` I/O error. Raise `ContractError` or `UsageError` and let `cli.run_cli` map them.
- `scripts/normalize_storyboard_contract.py` and `scripts/storyboard_json_wrapper.py` are documented in `SKILL.md`. Their paths must not move, and their previously public names stay re-exported.
- Scripts never generate creative content and never require network access to be verified. OpenCrab submission is opt-in and env-driven.

## Test Fixtures

`tests/fixtures/expected_minimal_normalized.json` is **generated**, never hand-written. When a change intentionally adds an additive contract block, regenerate it and review the diff:

```sh
python3 scripts/normalize_storyboard_contract.py \
  tests/fixtures/minimal_contract.json \
  --output tests/fixtures/expected_minimal_normalized.json
```

The diff must show only the intended additive block. Anything else is a regression.

## Language

Korean users get Korean answers by default. Korean on-screen typography guidance must be preserved: keep Korean copy short and composite final typography manually or with a Korean-safe text system.
