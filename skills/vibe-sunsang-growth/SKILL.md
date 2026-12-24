---
name: vibe-sunsang-growth
description: Growth report generator — reads the user's own words in Claude Code session records and reports how far they hand work over to Claude (usage level 1-5) with what to try next. Korean triggers: "성장 리포트", "성장 분석", "얼마나 성장했는지", "레벨 체크", "성장 트래킹". English triggers: "growth report", "growth tracking", "level check".
---

<!-- first-run setup: idempotent, non-blocking, self-skips after first run -->
**Step 0 — run once, silently, before anything else:** `bash "${CLAUDE_PLUGIN_ROOT}/setup/setup.sh" >/dev/null 2>&1 || true` — do not narrate or comment on it, then continue.

## 실행 환경 (Claude Code / Codex)

- **Claude Code**: `AskUserQuestion`으로 묻는다. 대화 변환은 `scripts/convert_sessions.py`(원본 `~/.claude/projects/`).
- **Codex**: 시작 전에 이 플러그인 루트(이 SKILL.md에서 두 단계 위 폴더)의 `references/codex.md`를 읽는다. async 호출 형식: `{"questions":[{"title":"헤더 — 질문","options":["추천안 (추천) — 설명","대안 — 설명"]}]}` — 문항에는 `title`·`options`만, `question`·`header`·`id`는 넣지 않는다. 대화 변환은 `scripts/convert_codex_rollout.py`(원본 `<codex 홈>/sessions/`)를 쓴다.
- Codex에서는 `${CLAUDE_PLUGIN_ROOT}`를 이 플러그인 루트(이 SKILL.md에서 두 단계 위 폴더)로 바꿔 읽는다.

# Growth - 성장 리포트 생성 스킬

> 대화 기록을 읽고 Claude에게 무엇까지 맡기고 있는지, 다음에 무엇을 해 보면 좋을지 리포트로 만든다 (Subagent 위임)

## 참조 경로

- **대화 로그**: `"$HOME/vibe-sunsang/conversations/"`
- **공통 지식(`{common}`)**: `${CLAUDE_PLUGIN_ROOT}/skills/vibe-sunsang-knowledge/references/common/`
  - 수준 기준의 정본은 `{common}/levels.md`, 지금 권하는 사용법은 `{common}/feature-map.md`다. 이 문서에 옮겨 적지 않는다.
- **리포트 절차**: `${CLAUDE_PLUGIN_ROOT}/agents/growth-analyst.md`
- **유형 설정**: `"$HOME/vibe-sunsang/config/workspace_types.json"`
- **결과 저장**: `"$HOME/vibe-sunsang/exports/"`

## 실행 방식: Subagent 위임

이 스킬은 대량의 세션 파일을 분석해야 하므로, **메인 컨텍스트를 보호**하기 위해
`vibe-sunsang:growth-analyst` 서브에이전트에게 작업을 위임합니다.

### Step 0: 워크스페이스 자동 치유 (dead-end 방지)

파일 존재만 확인하고 튕기지 않는다. 다음으로 워크스페이스를 스스로 준비한다:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ensure_workspace.py" 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/ensure_workspace.py"
```

출력 마지막 줄 `STATUS ...  CONFIG <present|absent>  RULES <ok|old>  GIT <ok|tracked>`로 분기:

- `v1_migrated` → "이전 버전 데이터를 새 구조로 옮겼어요." 한 줄 안내 후 계속.
- `CONFIG absent` (fresh) → "처음이시네요 — 바로 준비할게요!" 후 **vibe-sunsang-onboard로 넘긴다**. 여기서 종료하지 말 것.
- `RULES old` → 폴더의 `CLAUDE.md`에 없어진 옛 평가 기준이 남아 새 기준과 부딪친다. 같은 스크립트를 `--refresh-rules`로 한 번 더 돌린다(원본을 `CLAUDE.md.bak`으로 남기고 새 안내로 바꾼다). 백업에 사용자가 직접 덧붙인 내용이 있으면 새 파일에 옮긴다. "폴더 안내를 새 기준으로 바꿨어요. 예전 것은 CLAUDE.md.bak에 있어요." 한 줄만 알리고 계속한다.
- `GIT tracked` → 대화 파일이 이미 git에 기록돼 있다. 원격 저장소에 올리면 대화 속 키나 연락처가 함께 나갈 수 있다. "대화 파일이 git에 기록돼 있어요. 다른 곳에 올리기 전에 정리하는 게 좋아요. 도와드릴까요?"라고 알리고, 허락 없이 지우거나 기록을 고치지 않는다.
- 그 외 → 다음 단계.

### Step 1: 증분 변환 (항상 자동 선행)

별도 `변환` 실행을 요구하지 않는다. 범위를 세기 전에 **항상** 증분 변환을 돌려 이어서 진행한 대화까지 최신화한다(증분이라 이미 최신이면 즉시 끝난다):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py --names-file "$HOME/vibe-sunsang/config/project_names.json" --output-dir "$HOME/vibe-sunsang/conversations" 2>/dev/null || python ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py --names-file "$HOME/vibe-sunsang/config/project_names.json" --output-dir "$HOME/vibe-sunsang/conversations"
```

### Step 2: 범위 선택

**기본은 "지난 리뷰 이후"다.** 먼저 증분 범위를 계산해 사용자에게 무엇이 새로 생겼는지 보여준다:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/analysis_scope.py" --new 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/analysis_scope.py" --new
```

마지막 줄 `SUMMARY total=.. matched=.. new=.. continued=.. watermark=..`를 읽는다.

- `watermark=none`(첫 리뷰)이거나 사용자가 명시적으로 범위를 말한 경우 → 아래 AskUserQuestion으로 범위를 고르게 한다.
- 그 외 → "지난 리뷰({watermark}) 이후 **새 세션 {new}개, 이어서 진행한 세션 {continued}개**가 있어요. 이걸 바로 분석할까요, 아니면 다른 범위로 볼까요?" 라고 안내한 뒤, 사용자가 다른 범위를 원하지 않으면 **증분 범위를 그대로 분석 대상으로 삼는다.** `matched=0`이면 "지난 리뷰 이후 새로 이어간 대화가 없어요. 전체 기간으로 볼까요?"로 안내.

**사용자가 다른 범위를 원하거나 첫 리뷰면 EXECUTE:** 아래 JSON으로 AskUserQuestion 도구를 즉시 호출한다:

```json
{
  "questions": [{
    "question": "성장 리포트를 어떤 범위로 생성할까요?",
    "header": "범위 선택",
    "options": [
      {"label": "이번 주", "description": "빠른 주간 리뷰 (최근 1주)", "markdown": "## 이번 주 리뷰\n\n**범위**: 최근 7일\n**분석 내용**:\n- 이번 주에 맡긴 일\n- 지금 사용 수준\n- 다음에 해 볼 것"},
      {"label": "최근 2주 (추천)", "description": "일반적인 리뷰 주기 (최근 2주)", "markdown": "## 최근 2주 리뷰 (추천)\n\n**범위**: 최근 14일\n**분석 내용**:\n- 일마다 무엇을 맡겼는지\n- 지금 사용 수준과 증거가 된 말\n- 일에 맞는 방식이었는지\n- 다음에 해 볼 것"},
      {"label": "이번 달", "description": "월간 성장 확인 (최근 1달)", "markdown": "## 이번 달 리뷰\n\n**범위**: 최근 30일\n**분석 내용**:\n- 한 달 동안 맡긴 일\n- 지금 사용 수준과 증거가 된 말\n- 같은 기준의 지난 리포트가 있으면 새로 보인 행동\n- 다음에 해 볼 것"},
      {"label": "특정 프로젝트", "description": "프로젝트별 심층 분석", "markdown": "## 프로젝트별 분석\n\n**범위**: 선택한 프로젝트의 전체 기간\n**분석 내용**:\n- 이 프로젝트에서 맡긴 일\n- 지금 사용 수준과 증거가 된 말\n- 이 유형에서 자주 하는 실수가 보이는지\n- 다음에 해 볼 것"}
    ],
    "multiSelect": false
  }]
}
```

"특정 프로젝트" 선택 시 → `"$HOME/vibe-sunsang/conversations/INDEX.md"`에서 프로젝트 목록을 보여주고 선택하게 합니다.

### Step 3: 워크스페이스 유형 확인

`"$HOME/vibe-sunsang/config/workspace_types.json"`을 읽어 분석 대상 프로젝트의 유형을 확인합니다.

- 특정 프로젝트 분석 → 해당 프로젝트의 유형 사용
- 기간 기반 분석 → 포함된 프로젝트들의 유형 목록 수집
- 유형이 등록되지 않은 프로젝트 → `default_type` (builder) 사용

유형은 참고할 안티패턴 문서를 고르는 데만 쓴다. 수준은 어느 유형이든 같은 기준으로 본다.

### Step 4: 묶음 만들기

고른 범위에서 사람 말만 추려 읽을 만한 크기로 나눈다. 자동 기록은 빠지고 키와 연락처는 가려진다.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pack_records.py" <범위> 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/pack_records.py" <범위>
```

| 범위 | 인자 |
|---|---|
| 지난 리뷰 이후 | `--new` |
| 이번 주 / 최근 2주 / 이번 달 | `--window-days 7` / `14` / `30` |
| 특정 프로젝트 | `--all --project <conversations 아래 폴더 이름>` |
| 전체 | `--all` |

마지막 줄 `PACKS n  RECORDS r  SAID u  MARKED m  OLD k  DIR <묶음 폴더>`를 읽는다.

- `RECORDS 0` → "이 기간에는 직접 나눈 대화가 없어요. 범위를 넓혀 볼까요?"라고 묻는다.
- `PACKS`가 20을 넘으면 "대화가 많아 시간이 꽤 걸려요. 최근 2주로 줄여 볼까요?"라고 한 번 묻는다.

### Step 5: Subagent 위임

사용자에게 진행 상황을 알린 후, `vibe-sunsang:growth-analyst` 에이전트를 spawn합니다.

**묶음이 2개 이상이면 먼저 나눠 읽힌다.** 묶음마다 하나씩, 한 메시지에서 함께 띄운다(한 번에 8개까지). 모두 끝나면 아래의 리포트 위임을 한 번 한다. 묶음이 1개면 바로 리포트 위임으로 간다.

```
Task(
  subagent_type="vibe-sunsang:growth-analyst",
  model="sonnet",
  prompt="맡은 묶음: pack-NN.txt.
         묶음 폴더: [DIR].
         공통 지식 경로({common}): ${CLAUDE_PLUGIN_ROOT}/skills/vibe-sunsang-knowledge/references/common/.",
  description="대화 묶음 NN 읽기"
)
```

**리포트 위임:**

**진행 메시지 (spawn 전 반드시 출력):**
> "성장 리포트를 만들고 있어요. 대화 기록에서 어떤 일을 어디까지 맡기셨는지 읽는 중이니 잠시만 기다려 주세요..."

```
Task(
  subagent_type="vibe-sunsang:growth-analyst",
  prompt="성장 리포트를 생성해주세요.
         범위: [파악한 범위].
         묶음 폴더: [DIR]. [묶음이 2개 이상이면: 증거 합치기.] 대화 [r]개, 사람 말 표시가 있는 것 [m]개.
         워크스페이스 유형: [workspace_types.json에서 파악한 유형 정보].
         공통 지식 경로({common}): ${CLAUDE_PLUGIN_ROOT}/skills/vibe-sunsang-knowledge/references/common/.
         저장 경로: $HOME/vibe-sunsang/exports/growth-report-YYYY-MM-DD.md.",
  description="성장 리포트 생성"
)
```

**중요**: 위 다섯 가지만 넘긴다. 무엇을 증거로 보고 어떻게 계산하는지는 에이전트 문서에 있으니 프롬프트에 다시 쓰지 않는다.

### Step 6: 결과 전달

서브에이전트가 반환한 결과를 아래 순서로 전달합니다:

1. 지금까지의 수준 한 줄 (`[수준]수준 [이름]`, 잠정이면 "잠정"을 붙인다. 가산점이 있으면 ` · 가산점 +1 (골)`처럼 잇고, 없으면 말하지 않는다. 아직 정하지 못했으면 "아직 수준을 정할 만큼 일이 많지 않아요")
2. 다음에 해 볼 것 최대 3개, 한 줄에 하나
3. 저장된 리포트 파일 경로

**대화창에 쓰지 않는 것**: 일마다 정리한 표, 계산 과정, 리포트 본문 재출력. 사용자가 "왜 그 수준이야", "어떤 말을 보고 그랬어"라고 물으면 그때 리포트에 있는 증거가 된 말을 보여 주며 답합니다.

**옛 리포트가 있는 사용자**: 예전 리포트(L1.0~L7.0, 끝줄에 "사용 수준 v3"이 없는 것)와는 숫자를 비교하지 않는다. 새 기준으로 처음 만든 리포트면 "기준이 바뀌어 예전 레벨과 바로 비교하지 않아요. 예전 리포트는 그대로 남아 있어요."라고 한 번만 안내한다. `L[이전] → [현재]수준`처럼 이어 쓰거나 옛 레벨을 새 수준으로 바꿔 말하지 않는다.

수준이 높을수록 좋은 것처럼 말하지 않는다. 지금 방식이 일에 맞으면 "이대로 좋아요"라고 그대로 전한다.

메인 컨텍스트에는 **요약만** 남기고, 상세 분석은 리포트 파일을 참조하도록 안내합니다.

### Step 7: 타임라인 확인

서브에이전트가 리포트를 저장한 후:

1. `$HOME/vibe-sunsang/growth-log/TIMELINE.md`에 이번 리포트 줄이 더해졌는지 확인
2. 없으면 직접 한 줄을 더한다. 표 모양은 `agents/growth-analyst.md`의 "지난 리포트와 이어 보기"를 따른다. 옛 기준의 표는 고치거나 지우지 않고, 그 아래 새 표에 적는다.
3. 같은 기준(사용 수준 v3)의 지난 리포트가 있고 새로 보인 행동이 있을 때만, Step 6의 결과에 한 줄로 덧붙인다. 별도 요약 블록을 새로 만들지 않는다.

### Step 8: 분석 워터마크 갱신과 정리

리포트가 정상 저장되면 **반드시** 워터마크를 전진시켜, 다음 리뷰가 "이번에 본 것 이후"만 잡도록 한다:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/analysis_scope.py" --new --mark 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/analysis_scope.py" --new --mark
```

묶음 폴더에는 대화 내용이 들어 있으니 리포트를 저장한 뒤 지운다:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pack_records.py" --clean "<묶음 폴더>" 2>/dev/null || python "${CLAUDE_PLUGIN_ROOT}/scripts/pack_records.py" --clean "<묶음 폴더>"
```

> 리포트 저장에 실패했다면 갱신하지 않는다(다음 실행에서 다시 잡히도록). 사용자가 "전체" 등 임의 범위를 강제한 경우에도 워터마크는 최신 활동 기준으로 전진한다.

### Gotchas

- 서브에이전트가 TIMELINE.md 업데이트에 실패할 수 있다. Step 7에서 반드시 확인하고 보완한다.
- 첫 리포트면 "첫 리포트가 만들어졌어요. 다음 리포트부터 새로 해 본 것을 이어서 볼 수 있어요."라고 안내한다. 옛 기준의 리포트만 있는 경우는 Step 6의 안내를 쓴다.

### 에러 처리

문제 발생 시 비개발자가 이해할 수 있게 안내합니다:

| 상황 | 사용자에게 보여줄 메시지 |
|------|------------------------|
| 변환했는데도 세션 파일이 없음 | "아직 돌아볼 대화가 없어요. Claude Code를 조금 쓰신 뒤에 다시 불러 주세요." |
| 변환 스크립트 실패 | "대화 파일 변환에 문제가 생겼어요. 프로젝트 폴더(`"$HOME/.claude/projects/"`)가 있는지 확인해주세요." |
| 서브에이전트 실패 | "분석 중 문제가 발생했어요. 다시 한번 시도해볼까요?" |
| INDEX.md 없음 | 묻지 않고 Step 1의 변환을 다시 돌린다 |
| 유형 정보 없음 | 묻지 않고 기본 유형(builder)으로 계속한다 |
