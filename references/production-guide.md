# Production Guide / 제작 가이드

A step-by-step guide for turning a storyboard contract into a finished advertising video. Each stage documents the inputs, outputs, CLI commands, and common pitfalls.

스토리보드 계약서를 완성된 광고 영상으로 전환하기 위한 단계별 가이드입니다. 각 단계는 입력, 출력, CLI 명령어, 주의사항을 설명합니다.

---

## Stage 1: Planning / Briefing (기획/브리핑)

**Goal:** Create a structured brief that captures all creative requirements.

**목표:** 모든 크리에이티브 요구사항을 포함하는 구조화된 브리프를 작성합니다.

### Inputs
- Product/brand information
- Target audience, platform, runtime
- Creative constraints and risk boundaries

### Outputs
- `brief.json` with intake, selected_pattern, and storyboard skeleton

### Commands
```bash
# Route to the best-suited agent for this brief
python3 scripts/storyboard_json_wrapper.py route-agent brief.json
```

### Key Fields
- `intake.product`, `intake.category`, `intake.audience`
- `intake.platform` (릴스/reels, 쇼츠/shorts, 틱톡/tiktok)
- `intake.runtime_sec` (15, 30, or 60)
- `intake.one_promise`, `intake.desired_joy`
- `intake.risk_boundary`

### Pitfalls / 주의사항
- The storyboard must always contain exactly 6 beat objects
- Korean briefs are auto-detected via Hangul in intake values
- High-risk products (health, supplement, beauty efficacy) require proof assets

---

## Stage 2: Storyboard Generation (스토리보드 생성)

**Goal:** Generate a complete 6-beat storyboard contract from the brief.

**목표:** 브리프에서 완전한 6비트 스토리보드 계약서를 생성합니다.

### Inputs
- `brief.json` (validated brief from Stage 1)

### Outputs
- Raw model response (markdown or JSON)

### Commands
```bash
# Build the strict task prompt
python3 scripts/storyboard_json_wrapper.py build-task brief.json

# Submit to a local LLM (requires OPENCRAB_LLM_CMD or --llm-cmd)
python3 scripts/storyboard_json_wrapper.py submit-local brief.json

# Or submit via OpenCrab API (requires OPENCRAB_API_URL + OPENCRAB_API_TOKEN)
python3 scripts/storyboard_json_wrapper.py submit brief.json

# Dry-run to inspect the prompt without invoking
python3 scripts/storyboard_json_wrapper.py submit-local brief.json --dry-run
```

### Environment Variables
- `OPENCRAB_LLM_CMD`: Command to invoke local LLM (e.g., `ollama run mistral`)
- `OPENCRAB_API_URL`: OpenCrab API endpoint
- `OPENCRAB_API_TOKEN`: API authentication token

### Pitfalls / 주의사항
- The model must return exactly 6 beats with all prompt blocks as objects
- Use `build-task` to verify the prompt before submitting
- Series campaigns need `plan-series` for multi-episode generation

---

## Stage 3: Contract Validation (계약서 검증)

**Goal:** Extract JSON from model output, normalize all fields, and validate the 6-beat invariant.

**목표:** 모델 출력에서 JSON을 추출하고, 모든 필드를 정규화하며, 6비트 불변 조건을 검증합니다.

### Inputs
- Raw model response file (markdown with fenced JSON, or raw JSON)

### Outputs
- `contract.json` (fully normalized storyboard contract)

### Commands
```bash
# Extract and normalize from a model response
python3 scripts/storyboard_json_wrapper.py normalize-response response.md --output contract.json

# Validate an existing contract JSON
python3 scripts/storyboard_json_wrapper.py validate contract.json

# Or use the standalone normalizer
python3 scripts/normalize_storyboard_contract.py contract.json --output normalized.json
```

### Validation Checks
- Exactly 6 beats present
- All prompt blocks are objects (not strings)
- `image_prompt_block`: subject, context, composition, lighting, mood, negative
- `video_prompt_block`: subject_motion, camera_motion, continuity, duration_sec
- `edit_decision`: cut_in, cut_out, rhythm, why_this_shot_next
- Runtime timecodes are consistent
- `cta.single_action` is true
- Platform profile is resolved

### Pitfalls / 주의사항
- If the model returns prompt blocks as strings, normalization will fail
- The normalizer fills defaults for missing fields but cannot invent content
- Always run validation before proceeding to image/video generation

---

## Stage 4: Image Generation (이미지 생성)

**Goal:** Generate a key frame image for each of the 6 beats using the image_prompt_block fields.

**목표:** image_prompt_block 필드를 사용하여 6개 비트 각각에 대한 키 프레임 이미지를 생성합니다.

### Inputs
- `contract.json` with fully populated `image_prompt_block` per beat

### Outputs
- 6 images (one per beat): `beat_01_hook.png` through `beat_06_cta.png`

### Prompt Block Fields
Each beat's `image_prompt_block` contains:
| Field | Purpose | Example |
|-------|---------|---------|
| `subject` | Main subject of the frame | "Woman at desk reaching for sparkling can" |
| `context` | Scene environment/setting | "Modern open office, afternoon light" |
| `composition` | Camera framing and layout | "Medium close-up, rule of thirds" |
| `lighting` | Light source and quality | "Warm side light from window, soft shadows" |
| `mood` | Emotional tone | "Anticipation, subtle excitement" |
| `negative` | What must NOT appear | "no source asset, actor, line..." |

### Workflow per Beat
1. Read `storyboard[i].image_prompt_block`
2. Compose the image generation prompt from the 6 fields
3. Include the `negative` field as negative prompt
4. Generate at the platform's aspect ratio (`intake.aspect_ratio`)
5. Name output consistently for the compositing stage

### Pitfalls / 주의사항
- Always include the `negative` field to prevent reference copying
- Match the platform aspect ratio (9:16 for reels/shorts/tiktok, 16:9 for in-stream)
- Verify subject consistency across beats (same character, same setting)

---

## Stage 5: Video Generation (영상 생성)

**Goal:** Generate motion video clips for each beat using the video_prompt_block fields.

**목표:** video_prompt_block 필드를 사용하여 각 비트의 모션 비디오 클립을 생성합니다.

### Inputs
- `contract.json` with `video_prompt_block` per beat
- Generated key frame images from Stage 4

### Outputs
- 6 video clips: `beat_01_hook.mp4` through `beat_06_cta.mp4`

### Prompt Block Fields
Each beat's `video_prompt_block` contains:
| Field | Purpose | Example |
|-------|---------|---------|
| `subject_motion` | How the subject moves | "Hand reaches forward, fingers wrap around can" |
| `camera_motion` | Camera movement | "Slow push-in, slight tilt up" |
| `continuity` | What connects to next beat | "Can label remains visible as hand lifts" |
| `duration_sec` | Clip duration in seconds | 3 |

### Workflow per Beat
1. Read `storyboard[i].video_prompt_block`
2. Use the key frame image as the starting frame (image-to-video)
3. Apply `subject_motion` as the primary animation directive
4. Apply `camera_motion` for virtual camera movement
5. Generate exactly `duration_sec` seconds of video
6. Verify `continuity` connects smoothly to the next beat

### Duration Budget
The sum of all `duration_sec` values equals the runtime:
- 15s preset: 2 + 2 + 3 + 3 + 3 + 2 = 15
- 30s preset: 3 + 4 + 5 + 8 + 6 + 4 = 30
- 60s preset: 5 + 8 + 10 + 17 + 12 + 8 = 60

### Pitfalls / 주의사항
- Each clip must match its `duration_sec` exactly
- `continuity` field is critical for smooth beat transitions
- Check that total duration equals `runtime_plan.total_duration_sec`

---

## Stage 6: Edit / Compositing (편집/합성)

**Goal:** Assemble the 6 video clips into a single timeline using the edit_decision fields.

**목표:** edit_decision 필드를 사용하여 6개 비디오 클립을 하나의 타임라인으로 조립합니다.

### Inputs
- 6 video clips from Stage 5
- `contract.json` with `edit_decision` per beat

### Outputs
- `assembled_timeline.mp4` (complete ad video)

### Edit Decision Fields
Each beat's `edit_decision` contains:
| Field | Purpose | Example |
|-------|---------|---------|
| `cut_in` | How this beat enters | "Hard cut on action" |
| `cut_out` | How this beat exits | "Match cut to next subject" |
| `rhythm` | Pacing/energy of the edit | "Quick, energetic" |
| `why_this_shot_next` | Narrative reason for sequence | "Builds anticipation before reveal" |

### Workflow
1. Place clips on timeline in beat order (hook through cta_memory_frame)
2. Apply `cut_in` transition at each beat's start point
3. Apply `cut_out` transition at each beat's end point
4. Verify `rhythm` matches the pacing across the edit
5. Use `why_this_shot_next` to validate narrative flow
6. Cross-reference timecodes from the contract

### Pitfalls / 주의사항
- Beat order is fixed: hook, tension, product_reveal, demo_proof, joy_payoff, cta_memory_frame
- Total timeline must match `runtime_plan.total_duration_sec`
- The hook must complete within the platform's `hook_window_sec`

---

## Stage 7: Quality Review (품질 검토)

**Goal:** Verify the assembled ad meets all quality gates defined in the contract.

**목표:** 조립된 광고가 계약서에 정의된 모든 품질 게이트를 충족하는지 확인합니다.

### Inputs
- `assembled_timeline.mp4`
- `contract.json` (quality_gates block)

### Outputs
- Quality report (pass/fail per gate)

### Commands
```bash
# Re-validate the contract
python3 scripts/storyboard_json_wrapper.py validate contract.json
```

### Quality Gates (from references/quality-gates.md)
| Gate | Minimum | Description |
|------|---------|-------------|
| `product_clarity` | 4/5 | Product is clearly visible and identifiable |
| `brand_linkage` | 4/5 | Brand connection is unmistakable |
| `attention` | 3/5 | Hook captures attention within platform window |
| `action_clarity` | 3/5 | CTA is clear and single-action |
| `claim_safety` | pass | No unsupported claims |
| `reference_distance` | pass | No copied source material |

### Review Checklist
- [ ] All 6 beats are present and in order
- [ ] Hook fits within the platform hook window
- [ ] Product appears clearly in product_reveal beat
- [ ] CTA is a single action (not multiple choices)
- [ ] No copied elements from reference ads
- [ ] No unsupported health/efficacy claims
- [ ] Total duration matches runtime plan

### Pitfalls / 주의사항
- A quality gate failure means returning to the relevant earlier stage
- `claim_safety` failure requires rewriting the brief (Stage 1)
- `reference_distance` failure requires regenerating prompts (Stage 4-5)

---

## Stage 8: Final Export (최종 내보내기)

**Goal:** Export the final video with platform-specific settings.

**목표:** 플랫폼별 설정으로 최종 영상을 내보냅니다.

### Inputs
- `assembled_timeline.mp4` (quality-approved)
- Platform profile from contract

### Outputs
- `final_ad.mp4` (platform-optimized final deliverable)

### Platform Export Settings
| Platform | Aspect Ratio | Max Runtime | Sound Default | Caption Policy |
|----------|-------------|-------------|---------------|----------------|
| instagram_reels | 9:16 | 90s | on | burned_in |
| youtube_shorts | 9:16 | 60s | on | burned_in |
| tiktok | 9:16 | 60s | on | burned_in |
| youtube_in_stream | 16:9 | 180s | on | optional |
| meta_feed | 4:5 | 60s | off | burned_in |

### Export Checklist
- [ ] Correct aspect ratio for platform
- [ ] Duration within platform maximum
- [ ] Sound enabled/disabled per platform default
- [ ] Captions burned in if required
- [ ] Safe areas respected (no text in crop zones)
- [ ] CTA placement matches platform conventions

### Pitfalls / 주의사항
- Instagram Reels allows up to 90s but engagement drops after 30s
- TikTok has a 1s hook window (the tightest of all platforms)
- meta_feed defaults to sound-off, so visual storytelling must work silently
- Always check platform-specific safe areas for text and CTA placement

---

## Quick Reference / 빠른 참조

### Full Pipeline Commands
```bash
# 1. Route agent
python3 scripts/storyboard_json_wrapper.py route-agent brief.json

# 2. Generate storyboard
python3 scripts/storyboard_json_wrapper.py submit-local brief.json --output response.json

# 3. Normalize and validate
python3 scripts/storyboard_json_wrapper.py normalize-response response.json --output contract.json

# 4-6. Generate production plan
python3 scripts/storyboard_json_wrapper.py production-plan contract.json --output plan.json

# 7. Validate quality
python3 scripts/storyboard_json_wrapper.py validate contract.json
```

### Environment Variables
| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENCRAB_API_URL` | OpenCrab API endpoint | `submit` command |
| `OPENCRAB_API_TOKEN` | API authentication | `submit` command |
| `OPENCRAB_LLM_CMD` | Local LLM command | `submit-local` command |

### Exit Codes
| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Contract or validation failure |
| 2 | CLI usage error |
| 3 | I/O error |
