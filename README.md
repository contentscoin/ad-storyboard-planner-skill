# Ad Storyboard Planner

> **광고 스토리보드 자동 기획 툴킷** - 광고 브리프를 입력하면 6비트 스토리보드 계약서(JSON)를 생성하는 엔드투엔드 파이프라인

수상 광고 패턴(One Show, Cannes, D&AD)과 한국 돌핀너즈 스타일 레퍼런스를 **추상 문법으로만** 참조하여 오리지널 스토리보드를 생성합니다. 소스 자산, 프레임, 배우, 카피 등은 절대 복사하지 않습니다.

## 목차

1. [핵심 특징](#핵심-특징)
2. [설치](#설치)
3. [빠른 시작 (Quick Start)](#빠른-시작-quick-start)
4. [CLI 사용법](#cli-사용법)
5. [Python API](#python-api)
6. [MCP 서버](#mcp-서버)
7. [REST API (FastAPI)](#rest-api-fastapi)
8. [Docker](#docker)
9. [OpenAI Plugin](#openai-plugin)
10. [로컬 LLM으로 스토리보드 생성](#로컬-llm으로-스토리보드-생성)
11. [워크플로 가이드](#워크플로-가이드)
12. [제작 파이프라인 8단계](#제작-파이프라인-8단계)
13. [런타임 프리셋](#런타임-프리셋)
14. [플랫폼 프로파일](#플랫폼-프로파일)
15. [종료 코드](#종료-코드)
16. [아키텍처](#아키텍처)
17. [파일 맵](#파일-맵)
18. [개발 가이드](#개발-가이드)

---

## 핵심 특징

| 특징 | 설명 |
| --- | --- |
| **6비트 불변식** | 모든 스토리보드는 정확히 6개 비트(hook, tension, product_reveal, demo_proof, joy_payoff, cta_memory_frame)로 구성. 런타임, 플랫폼, 시리즈 에피소드에 관계없이 항상 6개. |
| **3가지 런타임** | 15초 / 30초 / 60초 프리셋. 다른 런타임은 30초 비율에서 비례 스케일링. |
| **6개 플랫폼** | Instagram Reels, YouTube Shorts, TikTok, YouTube In-Stream, Meta Feed, Generic. 한국어/영어 별칭 모두 지원 (`릴스`/`reels`, `쇼츠`/`shorts`, `틱톡`/`tiktok`). |
| **21개 크리에이티브 패턴** | `delightful_twist_demo`, `surreal_product_metaphor`, `cultural_participation`, `proof_experiment`, `story_first_branded_film`, `problem_relief`, `absurd_product_demo` 등 21종. |
| **시리즈 캠페인** | 멀티 에피소드 시리즈 지원. `pilot`, `escalation`, `variation`, `payoff`, `finale` 아크 역할 자동 배정. |
| **멀티 에이전트 라우팅** | OpenAI, Claude, Gemini 매니페스트 기반 결정론적 에이전트 라우팅. 동일 브리프는 항상 동일 에이전트 선택. |
| **로컬 LLM 지원** | `OPENCRAB_LLM_CMD` 환경변수로 ollama 등 로컬 모델을 통한 오프라인 생성. |
| **MCP 서버** | Kiro / Claude Desktop 통합을 위한 JSON-RPC 2.0 MCP 서버. |
| **REST API** | FastAPI 기반 HTTP 서버. 모든 파이프라인 기능을 REST 엔드포인트로 제공. |
| **Docker** | 단일 `docker compose up`으로 서버 실행. 멀티스테이지 빌드. |
| **OpenAI Plugin** | `ai-plugin.json` + `openapi.yaml` 매니페스트로 ChatGPT 플러그인 등록 가능. |
| **제작 파이프라인** | 기획부터 최종 내보내기까지 8단계 제작 가이드 내장. |
| **플래닝 하네스** | 6단계 자동 검증(intake, pattern, beat, normalization, quality gates, production handoff). |

---

## 설치

### pip 설치 (권장)

```bash
# 코어만 설치 (CLI + Python API, 외부 의존성 없음)
pip install .

# REST API 서버 포함 설치
pip install ".[server]"

# 개발 도구 포함 (mypy, ruff)
pip install -e ".[server]" && pip install -r requirements-dev.txt
```

### Git Clone

```bash
git clone https://github.com/contentscoin/ad-storyboard-planner-skill.git
cd ad-storyboard-planner-skill

# 외부 패키지 없이 즉시 사용 가능 (Python 3.9+)
python3 scripts/storyboard_json_wrapper.py --help
```

> **참고:** 코어 기능은 Python 표준 라이브러리만 사용합니다. `pip install`이나 가상환경 없이도 `scripts/` 디렉토리의 CLI를 바로 실행할 수 있습니다.

---

## 빠른 시작 (Quick Start)

5분 안에 첫 스토리보드를 만들어 보세요.

**1단계: 브리프 작성**

```bash
cat > my_brief.json << 'EOF'
{
  "intake": {
    "product": "시트러스 탄산수 350ml 캔",
    "category": "beverage",
    "audience": "25-34세 사무직",
    "platform": "릴스",
    "runtime_sec": 30,
    "one_promise": "긴 오후 한가운데의 2초 리셋",
    "desired_joy": "surprise",
    "risk_boundary": "건강 및 효능 주장 금지"
  },
  "selected_pattern": {
    "primary": "delightful_twist_demo",
    "source_family": "hybrid"
  },
  "storyboard": [
    {"beat": "hook"},
    {"beat": "tension"},
    {"beat": "product_reveal"},
    {"beat": "demo_proof"},
    {"beat": "joy_payoff"},
    {"beat": "cta_memory_frame"}
  ]
}
EOF
```

**2단계: 태스크 프롬프트 생성**

```bash
python3 scripts/storyboard_json_wrapper.py build-task my_brief.json
```

**3단계: 로컬 LLM으로 스토리보드 생성** (ollama 설치 필요)

```bash
export OPENCRAB_LLM_CMD="ollama run mistral"
python3 scripts/storyboard_json_wrapper.py submit-local my_brief.json --output response.json
```

**4단계: 응답 정규화 및 검증**

```bash
python3 scripts/storyboard_json_wrapper.py normalize-response response.json --output contract.json
python3 scripts/storyboard_json_wrapper.py validate contract.json
```

**5단계: 제작 계획 생성**

```bash
python3 scripts/storyboard_json_wrapper.py production-plan contract.json
```

---

## CLI 사용법

메인 CLI는 `scripts/storyboard_json_wrapper.py`이며, 서브커맨드 방식으로 동작합니다. 모든 출력은 **stdout**으로, 로그는 **stderr**로 전달되어 파이프라인 연결이 가능합니다.

공통 플래그: `--output/-o`, `--verbose/-v`, `--quiet/-q`, `--log-format {text,json}`

### `build-task` - 태스크 프롬프트 생성

브리프에서 LLM/OpenCrab에 전달할 스트릭트 태스크 프롬프트를 렌더링합니다.

```bash
python3 scripts/storyboard_json_wrapper.py build-task tests/fixtures/brief_korean_reels.json
```

### `normalize-response` - 모델 응답 정규화

모델 응답(마크다운 펜스 JSON 또는 raw JSON)에서 계약서를 추출하고 정규화합니다.

```bash
python3 scripts/storyboard_json_wrapper.py normalize-response tests/fixtures/response_30s_reels.md \
  --output contract.json
```

### `validate` - 계약서 검증

계약서 파일을 검증하고 정규화합니다.

```bash
python3 scripts/storyboard_json_wrapper.py validate tests/fixtures/brief_60s.json
```

### `opencrab-payload` - OpenCrab 페이로드 생성

OpenCrab API 요청 본문을 오프라인으로 빌드합니다. 인증 정보 불필요.

```bash
python3 scripts/storyboard_json_wrapper.py opencrab-payload tests/fixtures/brief_15s.json
```

### `submit` - OpenCrab API 제출

OpenCrab 워크플로에 제출합니다. `OPENCRAB_API_URL`과 `OPENCRAB_API_TOKEN` 환경변수가 필요합니다.

```bash
# 드라이런 (네트워크 호출 없이 페이로드만 확인)
python3 scripts/storyboard_json_wrapper.py submit tests/fixtures/brief_15s.json --dry-run

# 실제 제출
export OPENCRAB_API_URL="https://api.opencrab.example.com"
export OPENCRAB_API_TOKEN="your-token"
python3 scripts/storyboard_json_wrapper.py submit tests/fixtures/brief_15s.json
```

### `submit-local` - 로컬 LLM 제출

로컬 LLM을 통해 스토리보드를 생성합니다.

```bash
# 드라이런 (프롬프트만 확인)
python3 scripts/storyboard_json_wrapper.py submit-local tests/fixtures/brief_korean_reels.json --dry-run

# 실제 실행 (환경변수 사용)
export OPENCRAB_LLM_CMD="ollama run mistral"
python3 scripts/storyboard_json_wrapper.py submit-local tests/fixtures/brief_korean_reels.json

# 또는 --llm-cmd 플래그로 직접 지정
python3 scripts/storyboard_json_wrapper.py submit-local tests/fixtures/brief_korean_reels.json \
  --llm-cmd "ollama run llama3"
```

### `plan-series` - 시리즈 에피소드 생성

멀티 에피소드 시리즈 캠페인을 위한 에피소드별 태스크를 생성합니다.

```bash
# stdout으로 연속 출력
python3 scripts/storyboard_json_wrapper.py plan-series tests/fixtures/brief_series.json --episodes 3

# 파일로 분리 저장 (episode_01.txt, episode_02.txt, ...)
python3 scripts/storyboard_json_wrapper.py plan-series tests/fixtures/brief_series.json \
  --episodes 3 --output episodes/
```

### `route-agent` - 에이전트 라우팅

브리프의 요구사항을 분석하여 최적 에이전트를 결정론적으로 선택합니다.

```bash
python3 scripts/storyboard_json_wrapper.py route-agent tests/fixtures/brief_series.json
```

### `production-plan` - 제작 계획 생성

정규화된 계약서에서 비트별 이미지/영상/합성 단계 제작 계획을 생성합니다.

```bash
python3 scripts/storyboard_json_wrapper.py production-plan contract.json
```

### `run-harness` - 플래닝 하네스 실행

전체 검증 파이프라인(6단계)을 실행합니다. 인테이크 파싱, 패턴 검증, 비트 구조, 정규화, 품질 게이트, 제작 핸드오프 준비도를 체크합니다.

```bash
python3 scripts/storyboard_json_wrapper.py run-harness contract.json
# 종료 코드 0: 모든 스테이지 통과
# 종료 코드 1: 하나 이상 실패
```

### 독립 정규화 스크립트

이미 JSON으로 존재하는 계약서를 검증/정규화할 때 사용합니다.

```bash
python3 scripts/normalize_storyboard_contract.py tests/fixtures/minimal_contract.json \
  --output normalized.json
```

---

## Python API

`storyboard_kit` 패키지를 직접 임포트하여 Python 코드에서 사용할 수 있습니다.

```python
from storyboard_kit import (
    normalize_contract,
    build_task,
    extract_json,
    episode_briefs,
    requirements_from_brief,
    route,
    run_harness,
    harness_summary,
    production_plan_from_contract,
    validate_production_readiness,
    submit_local,
    build_llm_prompt,
    brief_is_korean,
)

# 계약서 정규화
contract = {"intake": {...}, "storyboard": [...]}
normalized = normalize_contract(contract)

# 태스크 프롬프트 생성
brief = {"intake": {"product": "탄산수", "platform": "릴스", ...}}
prompt = build_task(brief)

# 에이전트 라우팅
reqs = requirements_from_brief(brief)
decision = route(reqs)
print(decision)  # {"agent_id": "...", "reason": "..."}

# 시리즈 에피소드 생성
episodes = episode_briefs(brief, episode_count=3)

# 하네스 실행
stages = run_harness(contract)
summary = harness_summary(stages, korean=True)
print(summary)

# 제작 계획
plan = production_plan_from_contract(normalized)

# 프로덕션 준비 검증
result = validate_production_readiness(normalized)
print(result["ready"], result["issues"])

# 로컬 LLM으로 생성
from storyboard_kit import build_llm_prompt, submit_local
payload = {"task": prompt, "inputs": brief}
contract = submit_local(payload, llm_cmd="ollama run mistral")
```

---

## MCP 서버

Model Context Protocol(MCP) 서버를 통해 Kiro 및 Claude Desktop과 통합할 수 있습니다.

### 서버 실행

```bash
python -m mcp_server
```

서버는 stdin에서 JSON-RPC 2.0 메시지를 읽고 stdout으로 응답합니다. 로그는 stderr로 출력됩니다.

### Kiro 설정

Kiro power 설정에 다음을 추가합니다:

```json
{
  "mcpServers": {
    "ad-storyboard-planner": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/ad-storyboard-planner-skill"
    }
  }
}
```

### Claude Desktop 설정

`claude_desktop_config.json`에 추가합니다:

```json
{
  "mcpServers": {
    "ad-storyboard-planner": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/ad-storyboard-planner-skill"
    }
  }
}
```

### MCP 도구 목록

| 도구 | 설명 |
| --- | --- |
| `normalize_contract` | 스토리보드 계약서 정규화 (6비트 구조 + 필수 필드 검증) |
| `build_task` | 브리프에서 태스크 프롬프트 렌더링 |
| `validate_contract` | 프로덕션 준비 검증 |
| `run_harness` | 전체 검증 하네스 실행 |
| `production_plan` | 제작 계획 생성 |
| `route_agent` | 에이전트 라우팅 결정 |
| `plan_series` | 멀티 에피소드 시리즈 기획 |

### 프로토콜 세부사항

- **전송**: stdin/stdout (한 줄에 하나의 JSON 메시지)
- **프로토콜 버전**: 2024-11-05
- **메서드**: `initialize`, `tools/list`, `tools/call`
- **알림**: `notifications/initialized`

---

## REST API (FastAPI)

FastAPI 기반 HTTP 서버로 모든 파이프라인 기능을 REST 엔드포인트로 제공합니다.

### 서버 시작

```bash
# pip 설치 후 콘솔 스크립트로 실행
pip install ".[server]"
ad-storyboard-server

# 또는 직접 실행
uvicorn storyboard_kit.server:app --host 0.0.0.0 --port 8000

# 또는 모듈로 실행
python -m storyboard_kit.server
```

서버가 `http://localhost:8000`에서 시작됩니다. API 문서는 `http://localhost:8000/docs`에서 확인할 수 있습니다.

### 엔드포인트 목록

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/health` | 헬스 체크 |
| GET | `/version` | storyboard_kit 버전 |
| POST | `/api/v1/normalize` | 계약서 정규화 |
| POST | `/api/v1/build-task` | 태스크 프롬프트 생성 |
| POST | `/api/v1/validate` | 프로덕션 준비 검증 |
| POST | `/api/v1/run-harness` | 하네스 실행 |
| POST | `/api/v1/production-plan` | 제작 계획 생성 |
| POST | `/api/v1/route-agent` | 에이전트 라우팅 |
| POST | `/api/v1/plan-series` | 시리즈 기획 |
| POST | `/api/v1/submit-local` | 로컬 LLM 제출 |

### curl 예제

```bash
# 헬스 체크
curl http://localhost:8000/health

# 버전 확인
curl http://localhost:8000/version

# 계약서 정규화
curl -X POST http://localhost:8000/api/v1/normalize \
  -H "Content-Type: application/json" \
  -d '{"contract": {"intake": {"product": "탄산수", "platform": "릴스", "runtime_sec": 30, "category": "beverage", "audience": "25-34", "desired_joy": "surprise"}, "storyboard": [{"beat": "hook"}, {"beat": "tension"}, {"beat": "product_reveal"}, {"beat": "demo_proof"}, {"beat": "joy_payoff"}, {"beat": "cta_memory_frame"}]}}'

# 태스크 프롬프트 생성
curl -X POST http://localhost:8000/api/v1/build-task \
  -H "Content-Type: application/json" \
  -d '{"brief": {"intake": {"product": "탄산수", "platform": "릴스", "runtime_sec": 30, "category": "beverage", "audience": "25-34", "desired_joy": "surprise"}}}'

# 에이전트 라우팅
curl -X POST http://localhost:8000/api/v1/route-agent \
  -H "Content-Type: application/json" \
  -d '{"brief": {"intake": {"product": "탄산수", "platform": "릴스", "runtime_sec": 30}}}'

# 시리즈 기획
curl -X POST http://localhost:8000/api/v1/plan-series \
  -H "Content-Type: application/json" \
  -d '{"brief": {"intake": {"product": "탄산수", "platform": "릴스", "runtime_sec": 30}}, "episode_count": 3}'

# 제작 계획
curl -X POST http://localhost:8000/api/v1/production-plan \
  -H "Content-Type: application/json" \
  -d @contract.json

# 하네스 실행
curl -X POST http://localhost:8000/api/v1/run-harness \
  -H "Content-Type: application/json" \
  -d '{"brief": {"intake": {"product": "탄산수", "platform": "릴스", "runtime_sec": 30, "category": "beverage", "audience": "25-34", "desired_joy": "surprise"}, "storyboard": [{"beat": "hook"}, {"beat": "tension"}, {"beat": "product_reveal"}, {"beat": "demo_proof"}, {"beat": "joy_payoff"}, {"beat": "cta_memory_frame"}]}}'
```

---

## Docker

### Docker Compose (권장)

```bash
docker compose up
```

서버가 `http://localhost:8000`에서 실행됩니다. 로컬 LLM을 사용하려면 환경변수를 설정합니다:

```bash
OPENCRAB_LLM_CMD="ollama run mistral" docker compose up
```

### 직접 빌드 및 실행

```bash
# 이미지 빌드 (멀티스테이지)
docker build -t ad-storyboard-planner .

# 실행
docker run -p 8000:8000 ad-storyboard-planner

# 로컬 LLM 환경변수 포함 실행
docker run -p 8000:8000 -e OPENCRAB_LLM_CMD="ollama run mistral" ad-storyboard-planner
```

### 헬스체크

Docker Compose에 헬스체크가 내장되어 있습니다 (30초 간격, `/health` 엔드포인트).

---

## OpenAI Plugin

ChatGPT 플러그인으로 등록할 수 있습니다.

### 매니페스트 파일

- `plugin/ai-plugin.json` - 플러그인 메타데이터
- `plugin/openapi.yaml` - OpenAPI 3.0 스펙

### 등록 방법

1. FastAPI 서버를 공개 URL에 배포합니다.
2. ChatGPT Plugin Store에서 "Develop your own plugin"을 선택합니다.
3. 서버 URL을 입력합니다 (예: `https://your-domain.com`).
4. ChatGPT가 `/plugin/ai-plugin.json`과 `/plugin/openapi.yaml`을 자동으로 읽어 플러그인을 등록합니다.

### 플러그인 기능

- 스토리보드 계약서 정규화 및 검증
- 태스크 프롬프트 생성
- 프로덕션 준비 체크
- 하네스 검증
- 제작 계획 생성
- 에이전트 라우팅
- 시리즈 기획

인증: `none` (공개 API). 프로덕션에서는 인증 레이어를 추가하세요.

---

## 로컬 LLM으로 스토리보드 생성

네트워크 없이 로컬에 설치된 LLM을 사용하여 스토리보드를 생성할 수 있습니다.

### 설정

`OPENCRAB_LLM_CMD` 환경변수에 LLM 실행 명령어를 설정합니다. 프롬프트는 stdin으로 전달되며, 모델 응답은 stdout으로 출력되어야 합니다.

```bash
# ollama 사용
export OPENCRAB_LLM_CMD="ollama run mistral"

# llama.cpp 사용
export OPENCRAB_LLM_CMD="./main -m model.gguf -p"

# 또는 커맨드라인에서 직접 지정
python3 scripts/storyboard_json_wrapper.py submit-local brief.json --llm-cmd "ollama run llama3"
```

### 동작 방식

1. 브리프 JSON에서 태스크 프롬프트를 자동 생성합니다.
2. `shlex.split`으로 명령어를 분리하고 셸 없이 실행합니다 (인젝션 방지).
3. 프롬프트를 stdin으로 전달합니다.
4. stdout에서 응답을 읽어 JSON을 추출합니다.
5. 추출된 JSON을 정규화하여 계약서로 반환합니다.

### 보안 주의사항

`OPENCRAB_LLM_CMD`는 운영자가 제어하는 값으로 취급합니다. 웹 폼, 웹훅 페이로드, 네트워크에서 받은 설정 파일 등 신뢰할 수 없는 소스에서 이 값을 채우면 안 됩니다.

### 드라이런

실제 LLM을 호출하지 않고 프롬프트만 확인하고 싶을 때:

```bash
python3 scripts/storyboard_json_wrapper.py submit-local brief.json --dry-run
```

---

## 워크플로 가이드

광고 스토리보드를 만드는 전체 흐름입니다.

```
기획 (Brief)  -->  생성 (Generate)  -->  검증 (Validate)  -->  제작 (Produce)
     |                  |                     |                    |
     v                  v                     v                    v
 brief.json        response.md          contract.json        production plan
```

### 1. 기획 (Brief 작성)

브리프 JSON을 작성합니다. 필수 필드: `product`, `category`, `audience`, `platform`, `runtime_sec`, `desired_joy`.

```bash
python3 scripts/storyboard_json_wrapper.py route-agent brief.json
# 최적 에이전트를 확인한 후 생성 단계로 진행
```

### 2. 생성 (Storyboard Generation)

LLM에 태스크 프롬프트를 전달하여 6비트 스토리보드를 생성합니다.

```bash
# 태스크 프롬프트 확인
python3 scripts/storyboard_json_wrapper.py build-task brief.json

# 로컬 LLM으로 생성
python3 scripts/storyboard_json_wrapper.py submit-local brief.json --output response.json

# 또는 OpenCrab API로 생성
python3 scripts/storyboard_json_wrapper.py submit brief.json
```

### 3. 검증 (Validation)

모델 응답을 정규화하고, 6비트 불변식 및 품질 게이트를 검증합니다.

```bash
# 응답 정규화
python3 scripts/storyboard_json_wrapper.py normalize-response response.json --output contract.json

# 프로덕션 준비 검증
python3 scripts/storyboard_json_wrapper.py validate contract.json

# 전체 하네스 실행 (6단계 검증)
python3 scripts/storyboard_json_wrapper.py run-harness contract.json
```

### 4. 제작 (Production)

검증된 계약서에서 제작 계획을 생성하고 이미지/영상 제작으로 진행합니다.

```bash
python3 scripts/storyboard_json_wrapper.py production-plan contract.json --output plan.json
```

---

## 제작 파이프라인 8단계

정규화된 계약서를 완성된 광고 영상으로 전환하는 8단계입니다. 상세 내용은 `references/production-guide.md`를 참조하세요.

| 단계 | 이름 | 설명 |
| --- | --- | --- |
| 1 | **기획/브리핑** | 구조화된 브리프 작성, 에이전트 라우팅 |
| 2 | **스토리보드 생성** | LLM으로 6비트 계약서 생성 |
| 3 | **계약서 검증** | JSON 추출, 정규화, 6비트 불변 검증 |
| 4 | **이미지 생성** | `image_prompt_block`으로 비트별 키 프레임 이미지 생성 |
| 5 | **영상 생성** | `video_prompt_block`으로 비트별 모션 클립 생성 |
| 6 | **편집/합성** | `edit_decision`으로 6개 클립을 타임라인 조립 |
| 7 | **품질 검토** | quality_gates 충족 확인 (product_clarity, claim_safety 등) |
| 8 | **최종 내보내기** | 플랫폼별 설정(화면비, 사운드, 자막)으로 최종 영상 내보내기 |

### 프롬프트 블록 구조

각 비트에는 세 가지 확장된 프롬프트 블록이 포함됩니다:

**`image_prompt_block`** (이미지 생성용):
- `subject` - 프레임의 주요 피사체
- `context` - 장면 환경/배경
- `composition` - 카메라 프레이밍, 구도
- `lighting` - 조명 소스, 품질
- `mood` - 감정적 톤
- `negative` - 절대 포함하면 안 되는 요소

**`video_prompt_block`** (영상 생성용):
- `subject_motion` - 피사체 움직임
- `camera_motion` - 카메라 움직임
- `continuity` - 다음 비트와의 연결
- `duration_sec` - 클립 길이(초)

**`edit_decision`** (편집용):
- `cut_in` - 비트 시작 전환
- `cut_out` - 비트 종료 전환
- `rhythm` - 편집 리듬/에너지
- `why_this_shot_next` - 시퀀스의 서사적 이유

---

## 런타임 프리셋

모든 프리셋은 **정확히 6비트**를 사용합니다. 타임코드와 듀레이션만 변경됩니다.

| 비트 | 15초 | 30초 | 60초 |
| --- | --- | --- | --- |
| hook | 0-2s (2) | 0-3s (3) | 0-5s (5) |
| tension | 2-4s (2) | 3-7s (4) | 5-13s (8) |
| product_reveal | 4-7s (3) | 7-12s (5) | 13-23s (10) |
| demo_proof | 7-10s (3) | 12-20s (8) | 23-40s (17) |
| joy_payoff | 10-13s (3) | 20-26s (6) | 40-52s (12) |
| cta_memory_frame | 13-15s (2) | 26-30s (4) | 52-60s (8) |

15/30/60초 외의 런타임은 30초 비율에서 비례 스케일링하여 생성합니다 (largest-remainder 라운딩으로 정수 초 합산). 지원하지 않는 런타임도 거부하지 않고 스케일링 후 경고를 붙입니다.

---

## 플랫폼 프로파일

| 플랫폼 ID | 별칭 | 화면비 | 훅 윈도우 | 사운드 | 최대 런타임 |
| --- | --- | --- | --- | --- | --- |
| `instagram_reels` | 릴스, reels | 9:16 | 2초 | on | 90초 |
| `youtube_shorts` | 쇼츠, shorts | 9:16 | 2초 | on | 60초 |
| `tiktok` | 틱톡 | 9:16 | 1초 | on | 60초 |
| `youtube_in_stream` | 유튜브 | 16:9 | 5초 | on | 180초 |
| `meta_feed` | 메타피드 | 4:5 | 3초 | off | 60초 |
| `generic` | - | 9:16 | 3초 | on | 180초 |

- 한국어/영어 별칭 모두 인식합니다.
- 알 수 없는 플랫폼은 `generic`으로 해석하고 경고를 붙입니다.
- 플랫폼 최대 런타임을 초과하면 경고와 컷다운 권고를 생성합니다 (거부하지 않음).

---

## 종료 코드

| 코드 | 의미 |
| --- | --- |
| `0` | 성공 |
| `1` | 계약서 또는 검증 실패 (비트 수 오류, 잘못된 JSON, 모순된 시리즈) |
| `2` | CLI 사용법 오류 (알 수 없는 서브커맨드, 누락된 인증 정보) |
| `3` | I/O 오류 (읽을 수 없거나 존재하지 않는 파일) |

---

## 아키텍처

```
+------------------------------------------------------------------+
|                        사용자 인터페이스                             |
+------------------------------------------------------------------+
|  CLI (wrapper.py)  |  MCP Server  |  REST API  |  OpenAI Plugin  |
+--------------------+--------------+------------+-----------------+
|                                                                  |
|                      storyboard_kit (코어)                        |
|                                                                  |
| +------------+ +----------+ +--------+ +---------+ +-----------+ |
| | contract   | | tasks    | | series | | runtime | | platforms | |
| | (정규화)    | | (프롬프트) | | (시리즈)| | (타임코드)| | (프로파일) | |
| +------------+ +----------+ +--------+ +---------+ +-----------+ |
| +------------+ +----------+ +--------+ +---------+ +-----------+ |
| | patterns   | | harness  | | router | |production| | llm_backend||
| | (패턴 매칭) | | (하네스)  | | (라우팅)| | (제작)   | | (로컬 LLM)| |
| +------------+ +----------+ +--------+ +---------+ +-----------+ |
|                                                                  |
+------------------------------------------------------------------+
|                     references/ (JSON + MD)                       |
| patterns.json | quality-gates.md | output-contract.md | opencrab  |
+------------------------------------------------------------------+
|                     agents/ (라우팅 + 매니페스트)                    |
| routing.json | openai.yaml | claude.yaml | gemini.yaml            |
+------------------------------------------------------------------+
```

### 데이터 흐름

```
brief.json
    |
    v
[build-task] --> task prompt --> [LLM / OpenCrab / submit-local]
                                         |
                                         v
                                   raw response
                                         |
                                         v
                              [normalize-response] --> contract.json
                                                           |
                          +------------------+-------------+----------+
                          |                  |             |          |
                          v                  v             v          v
                   [validate]        [run-harness]  [production-plan] [route-agent]
```

---

## 파일 맵

```
ad-storyboard-planner-skill/
├── SKILL.md                          # 스킬 정의 (인테이크, 워크플로, 규칙)
├── POWER.md                          # MCP 서버 문서
├── AGENTS.md                         # 기여 가이드
├── README.md                         # 이 문서
├── pyproject.toml                    # pip 패키징 설정
├── Dockerfile                        # 멀티스테이지 Docker 빌드
├── docker-compose.yml                # Docker Compose 설정
├── requirements-dev.txt              # 개발 의존성 (mypy, ruff)
│
├── scripts/
│   ├── storyboard_json_wrapper.py    # 메인 CLI (서브커맨드 방식)
│   ├── normalize_storyboard_contract.py  # 독립 정규화 CLI
│   ├── run_checks.py                 # 검증 스크립트 (바이트컴파일 + 테스트)
│   └── storyboard_kit/              # 코어 Python 패키지
│       ├── __init__.py               # 공개 API 내보내기
│       ├── cli.py                    # CLI 인프라
│       ├── contract.py               # 계약서 정규화 로직
│       ├── tasks.py                  # 태스크 프롬프트 빌더 + JSON 추출
│       ├── series.py                 # 시리즈 캠페인 로직
│       ├── runtime.py                # 런타임 프리셋 + 스케일링
│       ├── platforms.py              # 플랫폼 프로파일 해석
│       ├── patterns.py               # 패턴 매칭 + 적합도 체크
│       ├── agent_router.py           # 에이전트 라우팅 로직
│       ├── harness.py                # 6단계 플래닝 하네스
│       ├── production.py             # 제작 계획 생성
│       ├── llm_backend.py            # 로컬 LLM 호출
│       ├── opencrab.py               # OpenCrab API 클라이언트
│       ├── errors.py                 # ContractError, UsageError
│       ├── i18n.py                   # 한국어 감지
│       ├── coerce.py                 # 타입 강제 변환
│       ├── logging_setup.py          # 로깅 설정
│       ├── entry_normalize.py        # pip 엔트리포인트 (normalize)
│       ├── entry_wrapper.py          # pip 엔트리포인트 (wrapper)
│       └── server/                   # FastAPI REST 서버
│           ├── __init__.py
│           ├── __main__.py           # python -m storyboard_kit.server
│           ├── app.py                # FastAPI 앱 팩토리
│           ├── routes.py             # API 라우트 핸들러
│           └── models.py             # Pydantic 모델
│
├── mcp_server/                       # MCP 서버
│   ├── __init__.py
│   ├── __main__.py                   # python -m mcp_server
│   ├── server.py                     # JSON-RPC 2.0 디스패처
│   └── tools.py                      # MCP 도구 정의
│
├── plugin/                           # OpenAI Plugin
│   ├── ai-plugin.json                # 플러그인 매니페스트
│   └── openapi.yaml                  # OpenAPI 3.0 스펙
│
├── agents/                           # 에이전트 라우팅
│   ├── routing.json                  # 라우팅 테이블 (source of truth)
│   ├── openai.yaml                   # OpenAI 매니페스트
│   ├── claude.yaml                   # Claude 매니페스트
│   └── gemini.yaml                   # Gemini 매니페스트
│
├── references/                       # 레퍼런스 데이터
│   ├── patterns.json                 # 21개 패턴 정의 (source of truth)
│   ├── pattern-matrix.md             # 패턴 선택 가이드
│   ├── output-contract.md            # JSON 계약서 스키마
│   ├── quality-gates.md              # 품질 게이트 정의
│   ├── production-guide.md           # 8단계 제작 가이드
│   ├── opencrab.json                 # OpenCrab 식별자
│   └── opencrab-workflow.md          # OpenCrab 워크플로 설명
│
└── tests/                            # 테스트 스위트
    ├── fixtures/                     # 테스트 픽스처
    │   ├── brief_15s.json
    │   ├── brief_60s.json
    │   ├── brief_korean_reels.json   # 한국어 브리프 예제
    │   ├── brief_series.json         # 시리즈 브리프 예제
    │   ├── brief_harness_incomplete.json
    │   ├── response_30s_reels.md     # 모델 응답 예제
    │   ├── minimal_contract.json
    │   └── expected_minimal_normalized.json
    ├── test_agent_router.py
    ├── test_cli_behaviour.py
    ├── test_end_to_end.py
    ├── test_harness.py
    ├── test_llm_backend.py
    ├── test_opencrab.py
    ├── test_patterns.py
    ├── test_platforms.py
    ├── test_production.py
    ├── test_regression_baseline.py
    ├── test_runtime.py
    ├── test_series.py
    └── test_server.py
```

---

## 개발 가이드

### 검증 실행

하나의 명령어로 모든 것을 검증합니다:

```bash
python3 scripts/run_checks.py
```

이 스크립트는 다음을 수행합니다:
1. `scripts/` 디렉토리 바이트컴파일
2. `SKILL.md` 프론트매터 검증
3. 전체 `unittest` 스위트 실행

**외부 패키지 없이** Python 3.9 이상에서 동작합니다. 패키지 인덱스 접근이 불가능한 환경에서도 검증이 가능합니다.

### 개발 도구 (선택사항)

```bash
pip install -r requirements-dev.txt  # mypy, ruff (CI 전용 편의 도구)
```

### pip 설치 후 CLI 커맨드

| 커맨드 | 설명 |
| --- | --- |
| `ad-storyboard` | 메인 CLI (`storyboard_json_wrapper.py` 동일) |
| `ad-storyboard-normalize` | 독립 정규화 (`normalize_storyboard_contract.py` 동일) |
| `ad-storyboard-server` | FastAPI 서버 시작 (`[server]` extras 필요) |

### 기여 전 확인사항

- `AGENTS.md`를 읽어주세요.
- 모든 변경 후 `python3 scripts/run_checks.py` 통과를 확인합니다.
- 계약서 변경 시 `tests/fixtures/` 픽스처를 업데이트합니다.

### 환경변수 요약

| 변수 | 용도 | 필요 커맨드 |
| --- | --- | --- |
| `OPENCRAB_API_URL` | OpenCrab API 엔드포인트 | `submit` |
| `OPENCRAB_API_TOKEN` | API 인증 토큰 | `submit` |
| `OPENCRAB_LLM_CMD` | 로컬 LLM 실행 명령어 (예: `ollama run mistral`) | `submit-local` |

---

## 라이선스

MIT
