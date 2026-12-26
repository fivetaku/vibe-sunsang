# Changelog

## 3.1.2 — 2026-12-27

### 고친 것
- **작업 폴더의 파이썬 파일을 첫 실행 설정이 실행하던 문제 수정.** `setup.sh`가 파이썬을 `-I -X utf8`로 띄워 작업 폴더의 `json.py` 같은 파일을 부르지 않는다.
- **윈도우 Git Bash에서 대화 변환과 리포트 계산이 결과를 찍다가 멈추던 문제 수정.** 한글 윈도우에서는 `✓`·`—`·이모지에서, 영어 윈도우에서는 한글에서 멈췄다(클로드의 Bash 도구는 윈도우 파이썬의 출력 방식을 정해 주지 않는다). 이제 입출력과 파일을 늘 UTF-8로 읽고 쓴다.

## 3.1.1 — 2026-12-25

### 고친 것
- **대화가 많으면 리포트를 만들 때마다 몇 분씩 기다리던 문제.** 바뀐 대화가 없어도 대화 하나를 볼 때마다 결과 폴더 전체를 다시 훑고 있었다. 이제 한 번만 훑는다. 대화 약 48,000개에서 6분 19초가 걸리던 일이 20초 안팎으로 줄었다. Codex 기록 변환도 같이 고쳤다. 변환 결과는 전과 같다.

## 3.1.0 — 2026-12-25

### 바뀐 점
- **끝난 모습과 확인 방법을 함께 말한 일도 4수준(끝까지 맡기기)이다.** "버튼을 누르면 0.5초 안에 떠야 해. 될 때까지 고치고 시험해"처럼 무엇이 되면 끝인지와 스스로 확인할 방법을 말했으면, 지킬 선이나 한도를 따로 말하지 않아도 된다. 전에는 3수준이었다. 끝난 모습만 말한 일은 그대로 2수준이다.
- 헷갈리던 말의 기준을 적었다. 만들 물건을 설명한 말도 "그렇게 될 때까지 고쳐줘"가 붙으면 끝난 모습이다. "깔끔해질 때까지"처럼 됐는지 알 수 없는 말은 아니다. 잴 수 있는 기준과 함께 "시험해"라고 했으면 확인 방법이고, "확인해줘"만 붙인 말은 아니다.
- 기능 지도에 "될 때까지 스스로 시험하게 하기"를 더했다.

### 업데이트하면
- 수준 이름과 가산점은 그대로다. 위와 같은 말을 한 일이 있으면 지난 리포트보다 수준이 높게 나올 수 있다.

## 3.0.1 — 2026-12-24

### 고친 것
- **개인 대화가 git에 잡힐 수 있던 문제.** 예전 폴더(`40-conversations/`, `90-exports/`)를 새 폴더로 옮길 때 `.gitignore`는 옛 이름만 막고 있었다. 이제 옮기기 전에 `conversations/`, `exports/`, `growth-log/`, `config/`를 `.gitignore`에 넣는다. 이미 git에 기록해 온 폴더와 직접 적어 둔 줄은 건드리지 않고, 대화가 이미 기록돼 있으면 알려 준다.
- **다른 에이전트가 보낸 글을 사람 말로 세던 문제.** Paseo의 완료 알림과 에이전트끼리 주고받은 지시를 뺀다. 음성 통화로 한 말은 앞에 붙는 안내문을 떼고 남긴다.
- **대화가 많으면 다 읽지 못하던 문제.** 사람 말만 추려 묶음으로 나누고, 묶음마다 따로 읽은 뒤 하나로 합친다. 키와 연락처로 보이는 값은 이 단계에서 가린다. 새 대화 수를 셀 때도 프로그램이 돌린 기록은 뺀다.
- **짧은 말이 증거에서 빠지던 문제.** "6시로 해", "수정하지마"처럼 언제 돌지, 건드리지 말 것, 멈출 한도를 정한 말은 짧아도 센다.

### 기능 지도
- 원하는 결과를 크게 말하기, 확인 방법을 스킬로 저장하기, 필요한 자료와 도구를 연결해 주기를 더했다. 한 단계씩 전부 적어 주기와 늘 맡기던 크기로만 맡기기는 "이제 그만해도 되는 습관"에 넣었다.

### 업데이트하면
- 대화 기록이 한 번 더 다시 변환된다.
- `~/vibe-sunsang`을 git으로 관리하고 있다면, 3.0.0으로 올린 뒤 대화 파일을 커밋하지 않았는지 확인한다.

## 3.0.0 — 2026-12-24

평가 기준을 비개발자에게 맞춘 5단계 "사용 수준"으로 바꿨다. 6축 점수와 L1~L7 레벨은 없앴다.

### 바뀐 점
- **수준은 "Claude에게 무엇까지 넘길 수 있나"로 나눈다.** 시키기, 보고 고치기, 확인까지 맡기기, 끝까지 맡기기, 알아서 돌게 하기의 다섯 단계다. 같은 수준이 일 2건 이상에서 보여야 인정한다. 간단한 일을 간단히 시켜도 수준이 내려가지 않는다.
- **골, 반복·예약, 여러 에이전트는 가산점이다.** 일에 맞게 쓰면 종류마다 +1, 최대 +3을 수준 옆에 붙인다. 수준을 올리거나 내리지 않고, 안 썼다고 깎지 않는다. 작은 일에 쓴 것은 주지 않는다.
- **일에 맞는 방식인지는 따로 알려 준다.** 맞음, 과함, 더 맡겨도 됨으로 나누며 수준에는 넣지 않는다. 짧은 글 한 장에 `/goal`을 쓰면 높은 수준이 아니라 "과함"이다.
- **사람이 직접 한 말만 본다.** 스킬 본문, 훅 알림, 자동 요약처럼 프로그램이 넣은 글은 `## Auto`로 나눠 평가에서 뺀다. 이전에는 이런 글의 "완료 기준" 같은 단어도 점수에 들어갔다. Codex 기록에서 `AGENTS.md` 안내문이 사용자 말로 들어가고, 이미지를 붙여 쓴 말이 빠지던 문제도 고쳤다.
- **AI는 증거만 적고 수준은 스크립트가 계산한다.** 증거로 든 문장이 기록 속 사람 말에 실제로 있는지 대조하고, 없으면 버린다.

### 고친 것
- macOS에 기본으로 들어 있는 Python 3.9에서 대화 변환이 실패하던 문제를 고쳤다.

### 새로 생긴 것
- `common/levels.md` 수준 기준, `common/feature-map.md` 기능 지도(언제 쓰고 언제 필요 없는지, 이제 그만해도 되는 습관)
- `scripts/usage_level.py` 수준 계산, `scripts/human_text.py` 사람 말 구분, `scripts/check_updates.py` 기능 지도가 최신인지 확인
- `tests/` 단위 시험

### 없앤 것
- `scripts/fit_score.py`, `common/weights.md`, 유형별 `growth-metrics.md`

### 업데이트하면
- 대화 기록은 새 형식으로 한 번 다시 변환된다. 예전 리포트는 그대로 남지만 새 수준과 숫자를 비교하지 않는다.
- `~/vibe-sunsang/CLAUDE.md`에 옛 평가 기준이 남아 있으면 `CLAUDE.md.bak`으로 백업하고 새 안내로 바꾼다.

## 2.5.0 — 2026-11-23
- Codex에서도 같은 스킬로 동작: 스킬 6종에 실행 환경 블록, `references/codex.md` 추가
- Codex rollout(`<codex 홈>/sessions`)을 같은 형식으로 변환하는 `scripts/convert_codex_rollout.py` 이식, 실행 환경에 따라 변환기 선택
- `/vibe-sunsang` 메뉴·분기 절차를 `skills/vibe-sunsang/SKILL.md`로 옮기고 명령은 얇게 정리 (Claude Code 동작 동일)

## 2.4.0 — 2026-11-22
- Growth rubric rewards done criteria, executed verification, /goal/Workflow/plan mode
- Bypass ratio no longer rewarded
- Deterministic fit_score.py

## 2.3.2 — 2026-10-14
- **gptaku-core routing tuned.** Adjusted keywords and exclusions in `routing.json` against false matches found in real conversations. Takes effect together with gptaku-core 0.1.1.

## 2.3.1 — 2026-10-13
- **Routed through gptaku-core.** Declares `gptaku-core` as a dependency and adds `routing.json`, so requests that match this plugin's skills are pointed to them before Claude handles the work itself or reaches for native tools. Existing users: run `/reload-plugins` after updating, or reinstall the plugin, so gptaku-core gets installed. Opt out with `GPTAKU_ROUTER=off`.

## 2.3.0 — 2026-09-01

- **Growth reports lead with one verdict and a to-do list.** The report now opens with a single level headline (`## L3.5 <level name>`, or `L3.0 → L3.5` when a prior report exists) followed by a flat `다음 한 수` list of at most three concrete actions, weakest axis first. Everything that justifies the verdict — six-axis scores, internal score, weights, Fit Score and gate arithmetic, radar chart — stays in the report file below, and is only spoken aloud when the user asks ("왜 그 레벨이야", "6축 보여줘").
- Chat output follows the same discipline: headline, next moves, file path. No re-printing the report body, no separate longitudinal summary block — level change is carried by the headline itself.
- Rationale: a growth report is read for "where am I and what do I do next", and six axes of scores ahead of that answer buried it.


## 2.2.1 — 2026-08-24

- **Fix: first-run setup could wipe `settings.json`** — if the file was corrupted or contained comments (JSONC), the shared update-notifier installer re-wrote it as an empty object plus the hook, silently destroying all user settings. It now refuses to write when parsing fails and writes atomically (tmp + rename). Marketplace-wide propagation of the fix found in the ddiring v0.1.1 external review; reproduction-verified.

## 2.2.0 — 2026-07-08

시나리오 점검에서 드러난 "이어서 대화한 뒤 재분석이 번거롭다"는 핵심 불편을 해소.

### Added
- `scripts/ensure_workspace.py` — 워크스페이스 상태 자동 치유. v2 표준 디렉토리를 보장하고, v1 번호 접두사 구조(`40-conversations`/`90-exports`/`30-growth-log`)와 **`10-scripts/*.json` config**를 비파괴적으로 이관한다(기존 파일 미덮어씀). 구 onboard 마이그레이션이 config를 누락하던 유실 결함 수정.
- `scripts/analysis_scope.py` — 증분 분석 워터마크. 세션 frontmatter `end`(마지막 활동) 기준으로 "지난 리뷰 이후 새/이어진 세션"을 계산(`--new`)하고, 분석 완료 시 워터마크를 전진(`--mark`)시킨다. `config/analysis_state.json`에 상태 저장.

### Changed
- **dead-end 제거**: retro/mentor/growth Step 0이 "설정 먼저 하세요"로 튕기지 않고 `ensure_workspace.py`로 자가 치유한다. `fresh`면 온보딩으로 자동 라우팅, `v1_migrated`면 이관 안내 후 계속.
- **재분석 원터치**: mentor/growth 진입 시 증분 변환을 항상 자동 선행(별도 `변환` 실행 불필요). 기본 분석 범위가 "지난 리뷰 이후"로 바뀜.
- **날짜 시맨틱을 '마지막 활동' 기준으로**: `convert_sessions.py` INDEX에 "최근 활동"(frontmatter `end`) 컬럼 추가 + 최근 활동 순 정렬. 오래전 시작해 최근 이어간 세션이 주간 리뷰에서 누락되던 문제 해소.
- `convert_sessions.py --project`가 표시 이름(INDEX.md의 이름)도 허용 — 원본 디렉토리로 자동 역매핑. 스킬-스크립트 이름 체계 불일치 수정.
- mentor: 세션 본문 통독 대신 frontmatter 지표 1차 스크리닝 → 필요한 구간만 부분 Read (컨텍스트 보호).
- onboard: 디렉토리 생성/마이그레이션을 `ensure_workspace.py`에 위임(4개 스킬 중복 로직 단일화).

## 2.1.3 — 2026-06-21

- The GitHub-star prompt is shown in the user's current language; on a fresh session with no language signal yet, it falls back to the language detected from your recent Claude sessions (else English).
- GitHub star is now **opt-in** — on first run the command asks once via AskUserQuestion (`네, ⭐ 눌러주기` / `아니요`) instead of auto-starring. The star logic moved into `setup.sh` and records the choice (`~/.gptaku-setup/<plugin>.star.json`) so it never re-asks. `setup.sh` no longer stars anything automatically.

## [2.0.2] - 2026-05-04

### Added
- `convert_sessions.py`: 크로스 환경 / 비표준 위치 지원
  - `--projects-dir` CLI 플래그 — projects 디렉토리 직접 지정
  - `CLAUDE_CONFIG_DIR` 환경변수 인식 (Claude Code 공식 컨벤션)
  - WSL 자동 감지 + `/mnt/c/Users/$USER/.claude/projects` 폴백
  - 디렉토리 부재 시 디버깅 정보(env / WSL 상태) 포함된 에러 메시지

### Changed
- README / README.ko: "Conversation source path" / "대화 세션 경로" 섹션 추가
- mentor SKILL.md "3단계 행동 계획" 시간축 가변화 (fossil v3 처치) — 단계 수 3은 인지 부하 본질로 유지, 시간축은 도메인별 조정 가능 (즉시/단기/중기 또는 사용자 정의)

### Preserved (vibe-sunsang 정체성 — 모든 결정 contract 보존)
- 6축 × 7단계 × 4유형 enum (측정 도구 재현성 본질)
- Fit Score 공식 + 게이트 조건
- TIMELINE.md 9 컬럼 schema
- 0.5 단위 + 소수점 2자리 정확성
- 자동 감지 & 개입 규칙 임계점 (멘토 본질)

## [2.0.0] - 2026-03-21

### Breaking Changes
- 레벨 시스템 전면 개편: 5단계 → 7단계 (+0.5 단위 세분화)
- 평가 체계 변경: 단일 레벨 → 6축(DECOMP/VERIFY/ORCH/FAIL/CTX/META) 독립 평가
- growth-metrics.md 포맷 변경: 6축×7레벨 행동 기술자 매트릭스

### Added
- 7단계 레벨 시스템 설계: "할 수 있는가"가 아닌 "일관되게 하는가" 기준
- 6대 기술 차원: 작업 분해, 검증 전략, 오케스트레이션, 실패 대응, 맥락 관리, 메타인지
- 0.5 단위 레벨 세분화 (L1.0~L7.0, 내부 소수점 2자리 추적)
- 3단계 레이팅: 자기평가 → 동적 레이팅 → 공식 레이팅
- Strike 시스템: Dunning-Kruger 효과 보정을 위한 자기평가 보정
- Fit Score 기반 다차원 레벨 판정 알고리즘
- 유형별 동적 가중치 (Builder/Explorer/Designer/Operator)
- 바닥 효과 보정 + 게이트 조건
- convert_sessions.py: P0 지표 8개 추가 (avg_user_msg_len, bypass_ratio 등)
- 사용자/도구결과 메시지 구분 버그 수정
- 승급 경험 설계: 불꽃 메타포(○→◈), 벽 돌파 이벤트
- 정체기 대응: 마이크로 마일스톤 시스템
- 4유형별 7단계 레벨명 체계

### Changed
- growth-analyst 에이전트: 6축 평가 + Fit Score + 종단 비교 강화
- mentor 스킬: 6축 기반 멘토링 모드 재설계
- growth 스킬: v2 지표 전달 + 종단 추적 확장
- knowledge 스킬: 6축 개념 학습 추가
- README: v2 레벨 시스템 반영

### References
- SFIA 7단계 (Skills Framework for the Information Age)
- Bloom's Taxonomy, Dreyfus Model
- Boris Cherny (Claude Code), Andrej Karpathy (Vibe Coding → Agentic Engineering)
- Addy Osmani (80% Problem)

## [1.4.0] - 2026-03-18

### Added
- `/vibe-sunsang 지식` 커맨드: 바선생 고유 개념(레벨 시스템, 안티패턴, 워크스페이스 유형) 학습 기능
  - knowledge SKILL.md Step 0~3 실행 흐름으로 재구성
  - commands/vibe-sunsang.md에 `지식/knowledge/개념/용어` 인자 + AskUserQuestion 옵션 추가
- 성장 리포트 종단 추적: Step 6 종단비교 + TIMELINE.md 자동 업데이트
- 온보딩 Init 통합: Step 0.5에서 CLAUDE.md, .gitignore, git init 자동 생성
- 마이그레이션 자동 감지: v1.3.x 이전 워크스페이스 구조 감지 시 안내
- 대화 변환 프로젝트 선택 UI: retro SKILL.md에 AskUserQuestion 기반 프로젝트 선택 추가
- CLAUDE-MD-TEMPLATE.md: 워크스페이스용 CLAUDE.md 템플릿 (references/에 저장)
- 각 스킬에 Gotchas 섹션 추가 (growth, onboard, growth-analyst)

### Changed
- knowledge SKILL.md description 트리거 범위 축소 (바선생 고유 개념으로 한정)
- onboard Step 3 프로젝트 매핑: 5개 초과 시 "5개씩 나눠서 반복" 처리 명확화
- growth-analyst 에이전트: 종단비교 섹션 + TIMELINE.md 자동 업데이트 추가
- README.md: Init, 종단추적, growth-log 구조, SSOT 안내 반영

## [1.2.0] - 2026-02-25

### Changed
- CCPS v2.0 호환: 에이전트 예시, gitignore 추가

## [1.1.0] - 2026-02-24

### Added
- 워크스페이스 유형별 멘토링 시스템 (Builder/Explorer/Designer/Operator)

### Changed
- 워크스페이스 → 에이전트 리브랜딩
- 워크스페이스 → 플러그인 전환

## [1.0.0] - 2026-02-20

### Added
- 최초 릴리스 (바선생 v1.0.0)
- 바이브 코딩 멘토링 스킬
- 바선생 마스코트 이미지
- Windows WSL2 요구사항 안내
