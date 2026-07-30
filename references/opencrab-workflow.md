# OpenCrab Workflow Reference

Use this file when configuring, debugging, or explaining the OpenCrab-backed storyboard workflow.

`references/opencrab.json` is the machine-readable source of truth for every identifier below. The scripts read the JSON; this document is the human-readable companion. A test asserts that every id in the JSON also appears here and in `SKILL.md`.

## Project

- Project: `ad-storyboard-skill-crabagent`
- Project ID: `5bd35b3d-fa6f-42f2-81f5-a6af730b50e4`
- Workflow: `Ad Storyboard Skill Workflow`
- Workflow ID: `9eedf85d-430c-4cd7-814f-dae1ee93b258`
- Status: active

## Package Nodes

1. `kernel_qc_gate` -> `04f03bfa-87b7-4a44-ac52-92c5f421b742`
2. `kernel_pattern_selection` -> `04f03bfa-87b7-4a44-ac52-92c5f421b742`
3. `award_one_show_scan` -> `cc52d7f5-984a-48dd-bfda-8936b5d3ae69`
4. `award_cannes_scan` -> `2ea852b1-0847-4d39-8fc1-6aefd341041b`
5. `award_dandad_scan` -> `ed5199ab-ee84-4e2f-9891-4b054f14479f`
6. `korean_style_scan_01` -> `3d2b1ad7-eb59-44d2-a1a3-721963816229`
7. `korean_style_scan_02` -> `cacdbd48-8a9d-4b49-98a0-2627a16fc641`
8. `korean_style_scan_03` -> `211eae18-4510-475e-8bdc-2b106aa085ef`
9. `korean_style_scan_04` -> `1e83576c-3852-4051-95d8-60d3c04401c5`
10. `storyboard_beats` -> `04f03bfa-87b7-4a44-ac52-92c5f421b742`
11. `prompt_and_risk` -> `04f03bfa-87b7-4a44-ac52-92c5f421b742`
12. `final_output_contract` -> `04f03bfa-87b7-4a44-ac52-92c5f421b742`

## Operating Rules

- Complete the storyboard when product/brand, category, audience, platform, runtime, and desired joy are known.
- Do not stop because reference evidence is sparse. Use safe assumptions and note them.
- Put only true blockers in `required_inputs`.
- Do not choose `proof_experiment` without proof assets, comparison, metrics, expert evidence, tests, substantiated ingredient story, or claim-risk need.
- Treat Korean Dolphiners-style references as reusable grammar only: deadpan acting, everyday Korean settings, abrupt tonal turns, product-anchored reveals, prop/action gags, and payoff shape.
- Do not copy any source ad, actor, line, costume, thumbnail, layout, prop arrangement, logo, art direction, or frame composition.
- Prefer strict JSON output when the result will feed another tool.

## Local LLM Backend

When network access is unavailable or you prefer offline generation, set
`OPENCRAB_LLM_CMD` to a locally installed LLM command (e.g. `ollama run mistral`).
The skill will pipe the formatted prompt on stdin and read the storyboard JSON
from stdout.

### Configuration

```bash
export OPENCRAB_LLM_CMD="ollama run mistral"
```

Any command that reads from stdin and writes to stdout works. Examples:

- `ollama run mistral`
- `llama-cli --model path/to/model.gguf -p -`
- `cat model_response.txt` (for testing with pre-recorded responses)

### Usage

```bash
# Generate a storyboard contract using the local LLM
python scripts/storyboard_json_wrapper.py submit-local brief.json

# Inspect the prompt without invoking the LLM
python scripts/storyboard_json_wrapper.py submit-local brief.json --dry-run

# Override the command for a single invocation
python scripts/storyboard_json_wrapper.py submit-local brief.json --llm-cmd "ollama run llama3"
```

### Backend Resolution

The skill resolves the submission backend in order:

1. If `OPENCRAB_LLM_CMD` is set, use the **local** LLM backend.
2. If `OPENCRAB_API_URL` is set, use the **remote** HTTP API.
3. If neither is set, report a usage error.

The `submit-local --dry-run` flag always works regardless of configuration and
prints the formatted prompt that would be sent to the LLM.
