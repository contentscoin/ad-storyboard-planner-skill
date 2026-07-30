## What changed

<!-- One or two sentences. -->

## Invariant checklist

Mirrors `AGENTS.md`. Tick every box or explain why it does not apply.

- [ ] `python3 scripts/run_checks.py` exits 0 with every check `PASS`
- [ ] No third-party import was added to `scripts/`
- [ ] Python 3.9 compatible: `from __future__ import annotations` present, no runtime `X | Y` or `list[int]` evaluation
- [ ] Storyboards still contain **exactly six beats** in canonical order at every runtime
- [ ] `image_prompt_block`, `video_prompt_block`, and `edit_decision` remain objects, never strings
- [ ] `cta.single_action` stays `true`
- [ ] Beat durations sum exactly to the runtime and timecodes stay contiguous
- [ ] Any new pattern ships with a non-empty `guardrails` list
- [ ] Claim-safety rules intact: no invented efficacy, testimonial, expert, before/after, or measurable-outcome claims
- [ ] Reference-distance rules intact: no source asset, actor, celebrity, line, logo, costume, layout, title, or art-direction copying
- [ ] Machine-readable data stayed JSON, and sources of truth stayed in sync with their Markdown companions
- [ ] Contract JSON still goes to stdout and logs to stderr
- [ ] Korean typography guidance preserved
- [ ] `tests/fixtures/expected_minimal_normalized.json` was regenerated (not hand-edited) if the contract gained a block
