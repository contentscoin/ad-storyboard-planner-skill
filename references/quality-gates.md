# Quality Gates

## Minimum Scores

- product_clarity >= 4
- brand_linkage >= 4
- attention >= 3
- action_clarity >= 3

## Product-Delight Gate

The product must cause, unlock, explain, intensify, or make memorable the fun. If the same scene works after removing the product, rewrite.

Hard fail:

- product is unclear
- product only appears as a detached final logo
- delight is unrelated to product
- proof is invented or misleading
- CTA asks for multiple actions
- prompt would clone a reference asset too closely
- `proof_experiment` selected without proof, comparison, metric, expert evidence, or claim need
- demo/proof and joy_payoff repeat the same scene function

## Runtime Integrity Gate

- The six beat `duration_sec` values must sum exactly to `runtime_plan.runtime_sec`.
- Timecodes must be contiguous: no gaps, no overlaps, starting at 0 and ending at the runtime.
- There are always exactly six beats. A shorter runtime compresses beats; it never removes one.

Hard fail: a beat count other than six, or durations that do not sum to the runtime.

## Platform Hook Gate

- The hook must land inside the platform's `hook_window_sec`. On TikTok that is one second; on Reels and Shorts two.
- On a sound-off-by-default placement such as `meta_feed`, the spot must read completely with captions alone.
- Key subject and on-screen text must sit inside the platform's safe area.
- A runtime above the platform's `max_runtime_sec` needs a planned cutdown, not a trim note.

## Series Continuity Gate

- Each episode contains exactly six beats and its own single-action CTA.
- Each episode carries its own product-delight link. Deferring the link to a later episode is a hard fail.
- The pilot must work standalone for a viewer who never sees another episode.
- `episode_index` must fall within `1..episode_count`.
- Continuity anchors must recur; do not re-explain the product from scratch each episode.

## Pattern Guardrail Gates

Guardrails come from `references/patterns.json` and land in `selected_pattern.registry_notes`.

- `ugc_creator_format`: the creator format is grammar only. No fabricated user quote may be presented as a real testimonial. Any spoken benefit claim requires a supplied proof asset. Do not imply the speaker is a verified customer, expert, or clinician.
- `ai_generated_surrealism`: every beat using generated footage needs a synthetic-imagery disclosure in `risk_note`. No real person's likeness. No photoreal medical, clinical, or before/after depiction. Generated imagery is never evidence.
- `interactive_choice_ad`: branch choices count as one action, and every branch resolves to the same single CTA so `cta.single_action` stays `true`.
- `livestream_commerce_cutdown`: price, stock, and offer terms come from the brief only. Never fabricate scarcity or a countdown.
- `micro_series_cliffhanger`: requires the `series` block.

Hard fail: any of the above guardrails violated, or `selected_pattern.primary` carrying a claim above its `claim_risk_allowed` level without supplied proof.

## Agent Routing Transparency

When a routing decision is recorded, `agent_routing.reason` must state which capabilities matched. Routing is advisory and deterministic; it never changes the storyboard content, the beat count, or any gate above.

## Claim Safety

For health, supplement, beauty efficacy, finance, insurance, medical, or safety-related products:

- Missing proof blocks unsupported claims, not ideation.
- Use routine, package memory, serving moment, habit cue, readiness, confidence, or product memory.
- Put proof needs in `required_inputs`.
- Do not claim cure, treatment, prevention, diagnosis, physical transformation, measurable outcome, testimonial, expert proof, or ingredient effect without supplied proof.

## Reference Distance

Every prompt must say:

- no source asset reuse
- no actor or celebrity recreation
- no exact line, title, dialogue, copy, logo, costume, layout, or art-direction copying
- no frame clone
- no private product or customer data in shared packs

## Korean Text Rendering

If the storyboard requires Korean on-screen text, keep text short and specify that final typography should be composited manually or rendered with a Korean-safe text system. Do not rely on image generation to render long Korean copy perfectly.
