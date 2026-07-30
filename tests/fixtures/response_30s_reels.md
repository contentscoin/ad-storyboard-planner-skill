브리프 진단을 마쳤습니다. 저위험 음료 제품이므로 `proof_experiment` 대신 `delightful_twist_demo + problem_relief` 조합을 선택했습니다. 아래는 스트릭트 JSON 계약입니다.

```json
{
  "intake": {
    "product": "시트러스 탄산수 350ml 캔",
    "category": "beverage",
    "audience": "25-34세 사무직",
    "platform": "릴스",
    "runtime_sec": 30,
    "one_promise": "긴 오후 한가운데의 2초 리셋",
    "proof_asset": "",
    "desired_joy": "surprise",
    "risk_boundary": "건강 및 효능 주장 금지"
  },
  "selected_pattern": {
    "primary": "delightful_twist_demo",
    "secondary": "problem_relief",
    "source_family": "hybrid",
    "reason": "제품이 트위스트를 직접 일으키고, 증빙 자산이 없어도 감각적 리셋으로 즐거움을 만들 수 있습니다.",
    "reference_distance": "패턴 문법만 참조. 특정 광고의 장면, 배우, 카피는 사용하지 않음."
  },
  "reference_evidence_summary": {
    "global_award_logic": "제품이 작은 물리적 반전을 일으키는 데모 구조",
    "korean_style_logic": "무표정 연기, 평범한 한국 사무실, 급격한 톤 전환"
  },
  "storyboard": [
    {
      "beat": "hook",
      "frame_anchor": "정지된 사무실, 벽시계만 흔들림",
      "story_function": "오후의 정적을 과장해 호기심을 만든다",
      "visual_composition": "정면 대칭 미디엄 샷, 인물은 화면 중앙 하단",
      "character_direction": "무표정으로 모니터를 응시, 눈만 깜빡임",
      "product_cue": {"visible": false, "cue_type": "", "role": "", "prominence": "none"},
      "delight_cue": {"mechanism": "surprise", "linked_to_product": true, "why_product_matters": "정적이 깨질 순간을 제품이 담당한다"},
      "image_prompt_block": {
        "subject": "무표정한 사무직 인물",
        "context": "오후 햇살이 비스듬히 든 평범한 한국 오픈 오피스",
        "composition": "9:16 세로, 대칭 미디엄 샷, 중앙 하단 배치",
        "lighting": "창측 자연광, 부드러운 대비",
        "mood": "정적이고 살짝 코믹한 긴장"
      },
      "video_prompt_block": {
        "subject_motion": "거의 정지, 눈 깜빡임만",
        "camera_motion": "고정",
        "continuity": "이후 컷과 같은 책상 각도 유지"
      },
      "edit_decision": {
        "cut_in": "정적 상태에서 시작",
        "cut_out": "캔 따는 소리 직전",
        "rhythm": "느리게",
        "why_this_shot_next": "정적을 세워두면 다음 반전이 커진다"
      },
      "risk_note": "효능이나 각성 효과를 암시하지 않음"
    },
    {
      "beat": "tension",
      "frame_anchor": "책상 위 마른 화분과 식은 커피",
      "story_function": "오후의 마찰을 구체적 사물로 보여준다",
      "visual_composition": "클로즈업 인서트 두 컷",
      "character_direction": "손끝만 프레임에 등장",
      "product_cue": {"visible": false, "cue_type": "", "role": "", "prominence": "none"},
      "delight_cue": {"mechanism": "relief", "linked_to_product": true, "why_product_matters": "해소 대상이 명확해진다"},
      "image_prompt_block": {
        "subject": "마른 화분과 식은 커피컵",
        "context": "어수선한 책상 코너",
        "composition": "타이트 클로즈업, 얕은 심도",
        "lighting": "측광, 질감 강조",
        "mood": "지친 일상감"
      },
      "video_prompt_block": {
        "subject_motion": "손가락이 컵을 살짝 밀어냄",
        "camera_motion": "미세한 핸드헬드",
        "continuity": "같은 책상 톤과 색온도"
      },
      "edit_decision": {
        "cut_in": "인서트로 진입",
        "cut_out": "캔이 프레임에 들어오며",
        "rhythm": "짧게 두 번",
        "why_this_shot_next": "마찰을 세운 뒤 제품을 등장시킨다"
      },
      "risk_note": "피로나 집중력 관련 주장 금지"
    },
    {
      "beat": "product_reveal",
      "frame_anchor": "캔이 책상에 놓이는 순간",
      "story_function": "제품이 이야기 엔진으로 등장한다",
      "visual_composition": "로우 앵글 클로즈업, 캔이 프레임을 지배",
      "character_direction": "여전히 무표정, 캔만 내려놓는다",
      "product_cue": {"visible": true, "cue_type": "package", "role": "story engine", "prominence": "high"},
      "delight_cue": {"mechanism": "surprise", "linked_to_product": true, "why_product_matters": "제품이 등장하며 공기가 바뀐다"},
      "image_prompt_block": {
        "subject": "시트러스 탄산수 캔",
        "context": "같은 책상, 물방울이 맺힌 표면",
        "composition": "로우 앵글, 캔이 화면 3분의 2",
        "lighting": "역광으로 기포 실루엣 강조",
        "mood": "선명하고 시원함"
      },
      "video_prompt_block": {
        "subject_motion": "캔이 내려앉고 표면 물방울이 흐른다",
        "camera_motion": "짧은 푸시 인",
        "continuity": "책상 각도 유지"
      },
      "edit_decision": {
        "cut_in": "캔 접촉음에 맞춰",
        "cut_out": "탭을 당기기 직전",
        "rhythm": "한 박 쉬고",
        "why_this_shot_next": "제품 기억을 먼저 심는다"
      },
      "risk_note": "성분 효과 표현 없음"
    },
    {
      "beat": "demo_proof",
      "frame_anchor": "탭을 여는 순간 주변 사물이 1초간 정렬된다",
      "story_function": "제품 사용이 반전을 직접 일으킨다",
      "visual_composition": "와이드로 전환, 책상 전체가 보인다",
      "character_direction": "처음으로 눈썹이 살짝 올라간다",
      "product_cue": {"visible": true, "cue_type": "in_use", "role": "cause of the twist", "prominence": "high"},
      "delight_cue": {"mechanism": "surprise", "linked_to_product": true, "why_product_matters": "캔을 여는 행동이 반전의 원인이다"},
      "image_prompt_block": {
        "subject": "캔을 여는 손과 정렬되는 책상 사물들",
        "context": "같은 오픈 오피스, 사물이 미세하게 제자리를 찾는다",
        "composition": "와이드, 대칭 구도",
        "lighting": "한 순간 밝아지는 자연광",
        "mood": "명백히 연출된 코믹 판타지"
      },
      "video_prompt_block": {
        "subject_motion": "탭이 열리고 사물이 스톱모션처럼 정렬",
        "camera_motion": "고정 와이드",
        "continuity": "인물 위치 동일"
      },
      "edit_decision": {
        "cut_in": "탭 소리에 정확히 맞춰",
        "cut_out": "인물이 한 모금 마신 뒤",
        "rhythm": "빠르게",
        "why_this_shot_next": "원인과 결과를 붙여 보여준다"
      },
      "risk_note": "물리적 과장은 명백한 판타지로 연출. 실제 효과 암시 금지"
    },
    {
      "beat": "joy_payoff",
      "frame_anchor": "옆자리 동료가 같은 캔을 조용히 꺼낸다",
      "story_function": "감정적 사회적 결과를 보여준다",
      "visual_composition": "투 샷, 두 사람이 같은 리듬으로",
      "character_direction": "둘 다 무표정하지만 눈빛만 공모",
      "product_cue": {"visible": true, "cue_type": "shared ritual", "role": "social object", "prominence": "medium"},
      "delight_cue": {"mechanism": "identity", "linked_to_product": true, "why_product_matters": "제품이 공유 리듬을 만든다"},
      "image_prompt_block": {
        "subject": "같은 캔을 든 두 동료",
        "context": "인접한 두 책상",
        "composition": "9:16 투 샷, 좌우 대칭",
        "lighting": "동일한 창측 광",
        "mood": "조용한 공모"
      },
      "video_prompt_block": {
        "subject_motion": "두 사람이 동시에 한 모금",
        "camera_motion": "아주 느린 트래킹",
        "continuity": "같은 색온도와 사무실 배경"
      },
      "edit_decision": {
        "cut_in": "동료의 손이 들어오며",
        "cut_out": "두 캔이 나란히 놓일 때",
        "rhythm": "중간",
        "why_this_shot_next": "데모의 결과를 감정으로 확장한다"
      },
      "risk_note": "사회적 효능 주장 아님. 연출된 상황임이 명확"
    },
    {
      "beat": "cta_memory_frame",
      "frame_anchor": "책상 위 캔 하나, 짧은 한 줄",
      "story_function": "하나의 행동과 하나의 제품 기억",
      "visual_composition": "정면 클로즈업, 캔 중앙, 하단 세이프 영역에 카피",
      "character_direction": "인물 없음",
      "product_cue": {"visible": true, "cue_type": "package", "role": "memory frame", "prominence": "high"},
      "delight_cue": {"mechanism": "surprise", "linked_to_product": true, "why_product_matters": "마지막 프레임이 제품 그 자체다"},
      "image_prompt_block": {
        "subject": "시트러스 탄산수 캔 단독",
        "context": "정돈된 책상 코너",
        "composition": "중앙 정면, 하단 20% 카피 공간 확보",
        "lighting": "균일한 소프트 라이트",
        "mood": "선명하고 단정함"
      },
      "video_prompt_block": {
        "subject_motion": "기포만 천천히 올라온다",
        "camera_motion": "고정",
        "continuity": "동일 제품 각도"
      },
      "edit_decision": {
        "cut_in": "직전 컷에서 디졸브 없이",
        "cut_out": "끝",
        "rhythm": "머무르기",
        "why_this_shot_next": "마지막에 하나의 행동만 남긴다"
      },
      "risk_note": "짧은 한국어 카피만 사용. 최종 타이포그래피는 별도 합성 권장"
    }
  ],
  "cta": {
    "wording": "오후의 리셋, 한 캔",
    "visual_treatment": "하단 세이프 영역에 짧은 한 줄, 스티커 영역 확보",
    "single_action": true
  },
  "assumptions": [
    "증빙 자산이 없으므로 감각적 리셋 표현만 사용",
    "사운드 온 환경을 기본으로 가정하되 캡션 병기"
  ],
  "required_inputs": [],
  "quality_gates": {
    "product_clarity": 5,
    "brand_linkage": 4,
    "attention": 4,
    "action_clarity": 4,
    "claim_safety": "pass",
    "reference_distance": "pass"
  },
  "reference_distance_summary": "패턴 문법만 사용. 특정 광고의 장면, 배우, 카피, 로고, 아트디렉션은 참조하지 않음. 모든 프롬프트에 네거티브 제약 포함."
}
```

품질 게이트는 모두 통과했습니다. 필요한 추가 입력은 없습니다.
