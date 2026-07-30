# ad-storyboard-planner

An Agent Skill that turns an advertising brief into an original, reference-informed **six-beat storyboard** and emits a strict JSON contract that can feed image/video generators, production pipelines, and the OpenCrab reference workflow.

The skill draws on award-ad and Korean Dolphiners-style patterns as *abstract grammar only*. It never copies source assets, frames, actors, celebrities, lines, logos, costumes, layouts, titles, or art direction.

## File Map

| Path | Purpose |
| --- | --- |
| `SKILL.md` | The skill itself: front matter plus intake, workflow, and rules. |
| `references/pattern-matrix.md` | Human-readable pattern selection guide. |
| `references/patterns.json` | **Source of truth** for pattern ids, fit, and guardrails. |
| `references/output-contract.md` | The JSON contract shape, per-runtime timecodes. |
| `references/quality-gates.md` | Score minimums and hard-fail gates. |
| `references/opencrab-workflow.md` | Workflow explanation for humans. |
| `references/opencrab.json` | **Source of truth** for OpenCrab identifiers. |
| `agents/openai.yaml`, `agents/claude.yaml`, `agents/gemini.yaml` | Platform manifests. |
| `agents/routing.json` | **Source of truth** for agent routing. |
| `scripts/storyboard_kit/` | Shared implementation package. |
| `scripts/normalize_storyboard_contract.py` | CLI: validate and normalize a contract. |
| `scripts/storyboard_json_wrapper.py` | CLI: tasks, responses, OpenCrab, series, routing. |
| `scripts/run_checks.py` | The single verification command. |
| `tests/` | stdlib `unittest` suite and fixtures. |

## The Six-Beat Invariant

Every storyboard has **exactly six beats, in this order**: `hook`, `tension`, `product_reveal`, `demo_proof`, `joy_payoff`, `cta_memory_frame`. This holds at every runtime, on every platform, and in every series episode. A runtime variant changes timecodes and durations only.

## Runtime Presets

| Beat | 15s | 30s | 60s |
| --- | --- | --- | --- |
| hook | 0-2s (2) | 0-3s (3) | 0-5s (5) |
| tension | 2-4s (2) | 3-7s (4) | 5-13s (8) |
| product_reveal | 4-7s (3) | 7-12s (5) | 13-23s (10) |
| demo_proof | 7-10s (3) | 12-20s (8) | 23-40s (17) |
| joy_payoff | 10-13s (3) | 20-26s (6) | 40-52s (12) |
| cta_memory_frame | 13-15s (2) | 26-30s (4) | 52-60s (8) |

Any other runtime is scaled from the 30s proportions with largest-remainder rounding, so durations are whole seconds summing exactly to the request. Missing or unusable runtimes fall back to 30s with a warning; nothing is rejected.

## Platform Profiles

| Platform id | Aspect | Recommended | Max | Hook window | Sound |
| --- | --- | --- | --- | --- | --- |
| `instagram_reels` | 9:16 | 15, 30 | 90s | 2s | on |
| `youtube_shorts` | 9:16 | 15, 30, 60 | 60s | 2s | on |
| `tiktok` | 9:16 | 15, 30 | 60s | 1s | on |
| `youtube_in_stream` | 16:9 | 15, 30, 60 | 180s | 5s | on |
| `meta_feed` | 4:5 | 15, 30 | 60s | 3s | off |
| `generic` | 9:16 | 15, 30, 60 | 180s | 3s | on |

Korean and English aliases both resolve, for example `릴스`/`reels`, `쇼츠`/`shorts`, `틱톡`/`tiktok`, `유튜브`. Unknown platforms resolve to `generic` with a note.

## CLI Reference

Both scripts write their result to **stdout** and all logs to **stderr**, so output stays pipeable. Common flags: `--output/-o`, `--verbose/-v` (repeatable), `--quiet/-q`, `--log-format {text,json}`.

### `normalize_storyboard_contract.py`

Validate and fill defaults for a contract that already exists as JSON.

```sh
python3 scripts/normalize_storyboard_contract.py tests/fixtures/minimal_contract.json
```

### `storyboard_json_wrapper.py build-task`

Build the strict task prompt to send to a model or OpenCrab.

```sh
python3 scripts/storyboard_json_wrapper.py build-task tests/fixtures/brief_15s.json
```

### `storyboard_json_wrapper.py normalize-response`

Recover fenced or raw JSON from a model response and normalize it.

```sh
python3 scripts/storyboard_json_wrapper.py normalize-response tests/fixtures/response_30s_reels.md
```

### `storyboard_json_wrapper.py validate`

Validate and normalize a contract file.

```sh
python3 scripts/storyboard_json_wrapper.py validate tests/fixtures/brief_60s.json
```

### `storyboard_json_wrapper.py opencrab-payload`

Build the OpenCrab request body offline. Always available, no credentials needed.

```sh
python3 scripts/storyboard_json_wrapper.py opencrab-payload tests/fixtures/brief_15s.json
```

### `storyboard_json_wrapper.py submit`

Submit to OpenCrab. Opt-in: needs `OPENCRAB_API_URL` and `OPENCRAB_API_TOKEN`, or `--endpoint`. `--dry-run` prints the payload and makes no network call.

```sh
python3 scripts/storyboard_json_wrapper.py submit tests/fixtures/brief_15s.json --dry-run
```

### `storyboard_json_wrapper.py plan-series`

Build one strict task per episode. With `--output` it writes `episode_01.txt … episode_NN.txt`; without it, a single concatenated stream to stdout.

```sh
python3 scripts/storyboard_json_wrapper.py plan-series tests/fixtures/brief_series.json --episodes 3
```

### `storyboard_json_wrapper.py route-agent`

Show the deterministic routing decision and its reason.

```sh
python3 scripts/storyboard_json_wrapper.py route-agent tests/fixtures/brief_series.json
```

## Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | Contract or validation failure (wrong beat count, bad JSON, contradictory series) |
| `2` | CLI usage error (unknown subcommand, missing credentials) |
| `3` | I/O error (unreadable or missing file) |

## Development

One command verifies everything:

```sh
python3 scripts/run_checks.py
```

It byte-compiles `scripts/`, checks the `SKILL.md` front matter, and runs the full `unittest` suite. **It needs no third-party packages** and works on Python 3.9 and newer, so verification never depends on a package index being reachable.

`requirements-dev.txt` lists `mypy` and `ruff`. Those are CI-only conveniences, not requirements for running or verifying the skill.

Before contributing, read `AGENTS.md`.
