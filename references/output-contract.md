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

## Six Beats

1. Hook, 0-3s: create curiosity.
2. Tension, 3-7s: show friction, contradiction, desire, risk, or comic escalation.
3. Product reveal, 7-12s: product enters as object, tool, ritual, proof object, package memory, or story engine.
4. Demo/proof, 12-20s: show use, evidence, comparison, routine consistency, or proof-required placeholder.
5. Joy payoff, 20-26s: product explains humor, surprise, relief, identity, participation, wonder, or mastery.
6. CTA/memory frame, 26-30s: one action, one product memory, one safe line.

Each beat must have a distinct story function. Do not duplicate demo/proof and joy_payoff. Demo/proof shows the product action or evidence; joy_payoff shows the emotional or social consequence that follows.
