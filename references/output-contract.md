# Output Contract

Return this structure. Use JSON when the result feeds another tool, OpenCrab workflow, image/video generator, or automation. In strict mode, prompt blocks must be objects, never single strings.

```json
{
  "intake": {
    "product": "",
    "category": "",
    "audience": "",
    "platform": "",
    "runtime_sec": 30,
    "aspect_ratio": "9:16",
    "one_promise": "",
    "proof_asset": "",
    "desired_joy": "",
    "risk_boundary": ""
  },
  "selected_pattern": {
    "primary": "",
    "secondary": "",
    "source_family": "award | dolphiners | hybrid",
    "reason": "",
    "reference_distance": ""
  },
  "storyboard": [
    {
      "beat": "hook",
      "timecode": "0-3s",
      "frame_anchor": "",
      "story_function": "",
      "visual_composition": "",
      "character_direction": "",
      "product_cue": {
        "visible": false,
        "cue_type": "",
        "role": "",
        "prominence": ""
      },
      "delight_cue": {
        "mechanism": "",
        "linked_to_product": true,
        "why_product_matters": ""
      },
      "image_prompt_block": {
        "subject": "",
        "context": "",
        "composition": "",
        "lighting": "",
        "mood": "",
        "negative": "no source asset, actor, line, frame, logo, costume, layout, art-direction, celebrity, or frame clone copying"
      },
      "video_prompt_block": {
        "subject_motion": "",
        "camera_motion": "",
        "continuity": "",
        "duration_sec": 3
      },
      "edit_decision": {
        "cut_in": "",
        "cut_out": "",
        "rhythm": "",
        "why_this_shot_next": ""
      },
      "reference_distance_note": "",
      "risk_note": ""
    }
  ],
  "cta": {
    "wording": "",
    "visual_treatment": "",
    "single_action": true
  },
  "required_inputs": [],
  "quality_gates": {
    "product_clarity": 0,
    "brand_linkage": 0,
    "attention": 0,
    "action_clarity": 0,
    "claim_safety": "pass | revise | fail",
    "reference_distance": "pass | revise | fail"
  },
  "reference_distance_summary": ""
}
```

## Optional Blocks

These blocks are additive. A contract without them is still valid; the normalizer fills the first two automatically.

| Block | Filled by | Contents |
| --- | --- | --- |
| `runtime_plan` | normalizer, always | `runtime_sec`, `preset` (`15s`, `30s`, `60s`, or `scaled`), `total_duration_sec`, `notes` |
| `platform_profile` | normalizer, always | `platform_id` plus the resolved profile fields and `notes` |
| `selected_pattern.registry_notes` | normalizer, always | fit warnings and the mandatory guardrails from `references/patterns.json` |
| `series` | normalizer, only when a `series` key is present | `campaign_id`, `episode_index`, `episode_count`, `arc_role`, `continuity_anchors`, `carryover_from_previous`, `setup_for_next` |
| `agent_routing` | the caller, never auto-filled | `selected_agent`, `score`, `reason`, `fallbacks`, `considered` |

`runtime_plan.total_duration_sec` must equal `runtime_plan.runtime_sec`, and the beat `duration_sec` values must sum to the same number.

## Six Beats

1. Hook, 0-3s: create curiosity.
2. Tension, 3-7s: show friction, contradiction, desire, risk, or comic escalation.
3. Product reveal, 7-12s: product enters as object, tool, ritual, proof object, package memory, or story engine.
4. Demo/proof, 12-20s: show use, evidence, comparison, routine consistency, or proof-required placeholder.
5. Joy payoff, 20-26s: product explains humor, surprise, relief, identity, participation, wonder, or mastery.
6. CTA/memory frame, 26-30s: one action, one product memory, one safe line.

Each beat must have a distinct story function. Do not duplicate demo/proof and joy_payoff. Demo/proof shows the product action or evidence; joy_payoff shows the emotional or social consequence that follows.

The 30s example above is the canonical sample. The beat names and their order never change; only timecodes and `duration_sec` differ per runtime.

### 15s Timecodes

| Beat | Timecode | duration_sec |
| --- | --- | --- |
| hook | 0-2s | 2 |
| tension | 2-4s | 2 |
| product_reveal | 4-7s | 3 |
| demo_proof | 7-10s | 3 |
| joy_payoff | 10-13s | 3 |
| cta_memory_frame | 13-15s | 2 |

### 60s Timecodes

| Beat | Timecode | duration_sec |
| --- | --- | --- |
| hook | 0-5s | 5 |
| tension | 5-13s | 8 |
| product_reveal | 13-23s | 10 |
| demo_proof | 23-40s | 17 |
| joy_payoff | 40-52s | 12 |
| cta_memory_frame | 52-60s | 8 |

Any other runtime is scaled from the 30s proportions using largest-remainder rounding, so durations stay whole seconds that sum exactly to the requested runtime.
