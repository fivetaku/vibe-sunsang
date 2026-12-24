---
name: vibe-sunsang-onboard
description: Vibe-sunsang initial setup — guides through workspace creation, project linking, type classification, and first conversion. Korean triggers: "바선생 시작", "온보딩", "초기 설정", "초기화", "셋업". English triggers: "onboarding", "init", "setup", "start vibe-sunsang".
---

<!-- first-run setup: idempotent, non-blocking, self-skips after first run -->
**Step 0 — run once, silently, before anything else:** `bash "${CLAUDE_PLUGIN_ROOT}/setup/setup.sh" >/dev/null 2>&1 || true` — do not narrate or comment on it, then continue.

## 실행 환경 (Claude Code / Codex)

- **Claude Code**: `AskUserQuestion`으로 묻는다. 대화 변환은 `scripts/convert_sessions.py`(원본 `~/.claude/projects/`).
- **Codex**: 시작 전에 이 플러그인 루트(이 SKILL.md에서 두 단계 위 폴더)의 `references/codex.md`를 읽는다. async 호출 형식: `{"questions":[{"title":"헤더 — 질문","options":["추천안 (추천) — 설명","대안 — 설명"]}]}` — 문항에는 `title`·`options`만, `question`·`header`·`id`는 넣지 않는다. 대화 변환은 `scripts/convert_codex_rollout.py`(원본 `<codex 홈>/sessions/`)를 쓴다.
- Codex에서는 `${CLAUDE_PLUGIN_ROOT}`를 이 플러그인 루트(이 SKILL.md에서 두 단계 위 폴더)로 바꿔 읽는다.

## 바선생 온보딩

### Step 0: 사용자 데이터 디렉토리 준비

`"$HOME/vibe-sunsang/"` 디렉토리가 있는지 확인합니다.

**이미 존재하는 경우 (재온보딩):**
> "이전에 설정한 바선생 데이터가 있습니다. 기존 설정을 유지하면서 새 프로젝트만 추가할까요, 아니면 처음부터 다시 설정할까요?"

**EXECUTE:** 아래 JSON으로 AskUserQuestion 도구를 즉시 호출한다:

```json
{
  "questions": [{
    "question": "이전에 설정한 바선생 데이터가 있습니다. 어떻게 할까요?",
    "header": "재설정",
    "options": [
      {"label": "새 프로젝트만 추가", "description": "기존 설정을 유지하면서 새 프로젝트만 추가해요"},
      {"label": "처음부터 다시", "description": "기존 설정을 백업하고 새로 시작해요"}
    ],
    "multiSelect": false
  }]
}
```

선택에 따라:
- "새 프로젝트만 추가" → 기존 config 파일을 읽어 매핑된 프로젝트를 건너뛰고 새 프로젝트만 진행
- "처음부터 다시" → 기존 config 파일을 백업(`*.bak`) 후 새로 생성

**존재하지 않거나 v1 구조인 경우 — 디렉토리 생성/마이그레이션은 스크립트에 위임:**

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ensure_workspace.py" 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/ensure_workspace.py"
```

이 스크립트가 `config/ conversations/ exports/ growth-log/weekly/`를 보장하고, v1 번호 접두사 구조(`40-conversations`, `90-exports`, `30-growth-log`, **그리고 `10-scripts/*.json` config**)를 **비파괴적으로** 새 구조로 이관한다. 출력 `STATUS v1_migrated`면 다음과 같이 안내한다:

> "이전 버전의 폴더 구조를 감지해 데이터(대화·리포트·성장로그·설정)를 새 구조로 자동 이관했습니다. 기존 파일은 덮어쓰지 않았어요."

`00-system/`, `20-knowledge-base/`, `.claude/` 등 나머지 v1 잔여물은 데이터가 아니므로 그대로 두거나, 사용자가 원하면 정리하도록 안내만 한다(자동 삭제 금지).

### Step 0.5: 워크스페이스 환경 구성

> 디렉토리 생성·마이그레이션은 Step 0의 `ensure_workspace.py`가 이미 끝냈다. 아래는 나머지 초기화만 수행한다.

**CLAUDE.md 생성:**

`$HOME/vibe-sunsang/CLAUDE.md`가 없으면:
1. `${CLAUDE_PLUGIN_ROOT}/references/CLAUDE-MD-TEMPLATE.md`의 내용을 읽는다
2. `$HOME/vibe-sunsang/CLAUDE.md`에 Write로 저장한다

이미 있으면 Step 0 출력의 `RULES` 값을 본다(출력이 없으면 스크립트를 한 번 돌린다):
- `RULES ok` → "기존 CLAUDE.md를 유지합니다."
- `RULES old` → 폴더의 `CLAUDE.md`에 없어진 옛 평가 기준이 남아 새 기준과 부딪친다. 같은 스크립트를 `--refresh-rules`로 한 번 더 돌린다(원본을 `CLAUDE.md.bak`으로 남기고 새 안내로 바꾼다). 백업에 사용자가 직접 덧붙인 내용이 있으면 새 파일에 옮긴다. "폴더 안내를 새 기준으로 바꿨어요. 예전 것은 CLAUDE.md.bak에 있어요." 한 줄만 알리고 계속한다.

**.gitignore:**

Step 0의 `ensure_workspace.py`가 `conversations/`, `exports/`, `growth-log/`, `config/`를 `.gitignore`에 넣는다. 개인 대화가 들어 있는 폴더라서다. 따로 만들지 않고, 넣어 둔 줄을 빼지 않는다. Step 0 출력이 `GIT tracked`이면 "대화 파일이 이미 git에 기록돼 있어요. 다른 곳에 올리기 전에 정리하는 게 좋아요."라고 알리고, 허락 없이 지우지 않는다.

**git init:**

`$HOME/vibe-sunsang/.git`이 없으면:
```bash
cd "$HOME/vibe-sunsang" && git init
```

이미 있으면 건너뛴다.

### Gotchas

- CLAUDE-MD-TEMPLATE.md를 인라인으로 하드코딩하지 않는다. 반드시 `${CLAUDE_PLUGIN_ROOT}/references/CLAUDE-MD-TEMPLATE.md`에서 읽는다.
- 마이그레이션 시 기존 데이터가 있는 디렉토리를 덮어쓰지 않도록 주의한다. 충돌 시 사용자에게 확인받는다.
- git init은 사용자 워크스페이스에서만 실행한다. 플러그인 디렉토리에서 실행하지 않는다.

### Step 1: 환영 & 설명

다음 메시지를 사용자에게 보여줍니다:

---

**바선생에 오신 것을 환영합니다!**

바선생은 Claude Code와 나눈 대화를 돌아보고, **AI와 더 잘 협업하는 법**을 배우게 해주는 AI 멘토 에이전트입니다.

매주 한 번 여기서 이번 주 대화를 리뷰하면:
- 내가 어떤 실수를 반복하고 있는지
- AI에게 어떻게 요청하면 더 효과적인지
- 어떤 개념을 모르고 넘어갔는지

를 발견할 수 있습니다.

지금부터 초기 설정을 진행하겠습니다.

---

### Step 2: Claude Code 세션 확인

`"$HOME/.claude/projects/"` 디렉토리를 확인하여 사용 가능한 프로젝트 목록을 가져옵니다.

```bash
ls "$HOME/.claude/projects/"
```

프로젝트가 없으면:
> "아직 Claude Code 대화 기록이 없습니다. 먼저 다른 프로젝트에서 Claude Code를 사용한 후 다시 와주세요."
> → 여기서 종료

프로젝트가 있으면 다음 단계로 진행합니다.

### Step 3: 프로젝트 이름 매핑

발견된 프로젝트 디렉토리 목록을 보여주고, 사용자에게 읽기 좋은 이름을 지정하도록 안내합니다.

**안내 메시지:**

> Claude Code가 저장한 프로젝트들을 발견했습니다.
> 각 프로젝트에 알아보기 쉬운 이름을 붙여주세요.
>
> 디렉토리 이름이 복잡해 보여도 걱정하지 마세요 - 실제 프로젝트 폴더 경로입니다.

각 프로젝트 디렉토리에 대해:
1. 디렉토리명에서 프로젝트명을 추측합니다 (경로의 마지막 의미 있는 부분 추출)
2. **EXECUTE:** 아래 JSON으로 AskUserQuestion 도구를 즉시 호출한다 (프로젝트별로 반복):

```json
{
  "questions": [{
    "question": "이 프로젝트(`-Users-xxx-my-project`)의 이름을 뭐라고 할까요?",
    "header": "프로젝트명",
    "options": [
      {"label": "{추측한 이름}", "description": "디렉토리 경로에서 추측한 이름이에요"},
      {"label": "다른 이름", "description": "Other에 원하는 이름을 입력해주세요"},
      {"label": "건너뛰기", "description": "이름을 붙이지 않고 넘어가요. 대화는 폴더 이름 그대로 함께 변환돼요"}
    ],
    "multiSelect": false
  }]
}
```

> question과 첫 번째 옵션의 label은 각 프로젝트에 맞게 동적 생성한다.

**규칙:**
- 한 번에 5개까지만 질문합니다 (너무 많으면 피로)
- 프로젝트가 5개를 초과하면 5개씩 나눠서 반복합니다. 각 묶음 후 "더 진행할까요?"를 확인합니다.
- 세션이 5개 미만인 프로젝트는 이름을 묻지 않고 넘어갑니다 (사용자에게 알림)
- 이름을 묻지 않았거나 "건너뛰기"를 고른 프로젝트는 이름 매핑에서만 빠집니다. 변환과 분석에는 폴더 이름 그대로 들어가므로 "분석하지 않는다"고 말하지 않습니다
- **재온보딩 시**: 이미 매핑된 프로젝트는 건너뛰고 새 프로젝트만 질문

결과를 `"$HOME/vibe-sunsang/config/project_names.json"`에 저장합니다.

### Step 4: 워크스페이스 유형 분류

**각 프로젝트의 CLAUDE.md 또는 README.md를 읽어서 유형을 추론합니다.**

분류 흐름:
1. 프로젝트 경로에서 `CLAUDE.md` 또는 `README.md`를 찾아 읽기
2. 내용을 기반으로 유형을 추론
3. 사용자에게 추론 결과를 보여주고 확인받기

**유형 분류 기준:**

| 유형 | 키워드/패턴 | 설명 |
|------|------------|------|
| **Builder** (구현자) | build, test, deploy, component, API, 코딩, 개발, 앱 | 코딩/개발 프로젝트 |
| **Explorer** (탐험자) | research, study, analyze, 리서치, 학습, 스터디, Q&A, 질문 | 리서치/Q&A/학습 |
| **Designer** (기획자) | plan, design, ideation, 기획, 아이디어, 콘텐츠, 글쓰기 | 기획/아이디에이션 |
| **Operator** (운영자) | automate, workflow, schedule, 자동화, 연동, 스크립트, MCP | 업무 자동화 |

**CLAUDE.md/README를 찾을 수 없는 경우:**
- 해당 프로젝트의 파일 구조를 간단히 확인 (`.py`, `.js` 파일이 많으면 Builder 등)
- 추론이 어려우면 사용자에게 직접 질문

각 프로젝트에 대해 **EXECUTE:** 아래 JSON으로 AskUserQuestion 도구를 즉시 호출한다:

```json
{
  "questions": [{
    "question": "[프로젝트명]의 CLAUDE.md를 분석해보니 [유형] 워크스페이스로 보입니다. 맞나요?",
    "header": "유형 확인",
    "options": [
      {"label": "Builder (코딩)", "description": "코딩/개발 프로젝트"},
      {"label": "Explorer (리서치/학습)", "description": "리서치/Q&A/스터디"},
      {"label": "Designer (기획)", "description": "기획/아이디에이션"},
      {"label": "Operator (자동화)", "description": "업무 자동화/데이터처리"}
    ],
    "multiSelect": false
  }]
}
```

> question은 각 프로젝트의 이름과 추론된 유형으로 동적 생성한다.

**규칙:**
- 프로젝트가 여러 목적이면 주된 목적 1개를 선택
- 같은 유형이 여러 프로젝트에 반복되면 묶어서 한 번에 확인

결과를 `"$HOME/vibe-sunsang/config/workspace_types.json"`에 저장:

```json
{
  "schema_version": 1,
  "type_definitions": {
    "builder": "코딩/개발",
    "explorer": "리서치/Q&A/스터디",
    "designer": "기획/아이디에이션",
    "operator": "자동화/데이터처리"
  },
  "default_type": "builder",
  "workspaces": {
    "-Users-xxx-my-app": {
      "type": "builder",
      "name": "my-app",
      "detected_from": "CLAUDE.md",
      "confirmed": true
    }
  }
}
```

### Step 5: 첫 변환 실행

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py --force --names-file "$HOME/vibe-sunsang/config/project_names.json" --output-dir "$HOME/vibe-sunsang/conversations" 2>/dev/null || python ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py --force --names-file "$HOME/vibe-sunsang/config/project_names.json" --output-dir "$HOME/vibe-sunsang/conversations"
```

변환 진행 상황을 보여주고, 완료되면 결과를 요약합니다:
- 총 프로젝트 수
- 총 세션 수
- 가장 활발한 프로젝트 TOP 3
- **유형별 분포** (Builder N개, Explorer N개, ...)

### Step 6: 사용법 안내

---

**설정 완료!**

방금 고른 프로젝트 유형은 자주 하는 실수와 알아두면 좋은 개념을 골라 드리는 데 쓰여요. 사용 수준을 보는 기준은 어떤 유형이든 같아요.

**사용 수준 5가지:**

바선생은 **내가 Claude에게 무엇까지 넘길 수 있나**를 봅니다: 시키기, 보고 고치기, 확인까지 맡기기, 끝까지 맡기기, 알아서 돌게 하기.

높은 수준이 정답은 아니에요. 간단한 일을 간단하게 시킨 것도 잘한 선택이에요. 바선생은 일마다 방식이 맞았는지 보고, 요즘 Claude Code가 권하는 사용법에서 다음에 해 볼 것을 골라 드려요.

사용할 수 있는 기능:

| 명령 | 설명 |
|------|------|
| `/vibe-sunsang 변환` | 새 대화 변환 (매주 실행 권장) |
| `/vibe-sunsang 멘토링` | 내가 한 요청을 바탕으로 한 AI 활용 코칭 |
| `/vibe-sunsang 성장` | 성장 리포트 (지금 사용 수준과 다음에 해 볼 것) |
| `/vibe-sunsang 지식` | 사용 수준, 요즘 권하는 사용법, 개념 설명 |

**추천 루틴:**
1. 매주 금요일, `/vibe-sunsang 변환` 으로 이번 주 대화 변환
2. "멘토링해줘" 로 이번 주 리뷰
3. 행동 계획 실천

---

> 사용자가 수준 기준을 더 물으면 `${CLAUDE_PLUGIN_ROOT}/skills/vibe-sunsang-knowledge/references/common/levels.md`를, 요즘 사용법을 물으면 같은 폴더의 `feature-map.md`를 읽고 답한다.

### Step 7: 바로 시작할지 물어보기

**EXECUTE:** 아래 JSON으로 AskUserQuestion 도구를 즉시 호출한다:

```json
{
  "questions": [{
    "question": "바로 이번 주 리뷰를 시작해볼까요?",
    "header": "다음 단계",
    "options": [
      {"label": "멘토링 시작", "description": "내가 한 요청을 바탕으로 코칭을 바로 시작해요"},
      {"label": "성장 리포트 생성", "description": "지금 사용 수준과 다음에 해 볼 것을 리포트로 정리해요"},
      {"label": "나중에 할게요", "description": "여기서 마무리할게요"}
    ],
    "multiSelect": false
  }]
}
```

선택에 따라:
- "멘토링 시작" → vibe-sunsang-mentor 스킬 실행
- "성장 리포트 생성" → vibe-sunsang-growth 스킬 실행
- "나중에 할게요" → 종료
