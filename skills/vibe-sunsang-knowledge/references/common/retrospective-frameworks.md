# 개인 회고 프레임워크

> "We do not learn from experience. We learn from our reflection on experience." — John Dewey

## 1. WWI (What Went Well / What to Improve / Action Items)

가장 기본적이고 효과적인 회고 프레임워크입니다.

### 구조

| 섹션 | 질문 | 예시 |
|------|------|------|
| What Went Well | 이번에 잘한 것은? | "3월 합계가 원본과 다른 것을 짚어서 한 번에 고쳤다" |
| What to Improve | 개선할 점은? | "누가 볼 자료인지 말하지 않아서 처음부터 다시 만들었다" |
| Action Items | 다음에 할 행동은? | "큰일을 맡길 때는 무엇이 되면 끝인지 한 줄로 말한다" |

### 실행 방법

1. **빈도**: 주 1회 (금요일 추천), 15~20분
2. **준비**: 지난 주 변환된 대화 로그를 훑어봄
3. **기록**: 각 섹션 2~3개씩
4. **행동**: Action Items는 **1~3개**로 제한 (작은 것이 쌓여 큰 변화)

---

## 2. Start / Stop / Continue

새로운 행동을 시작하고, 나쁜 습관을 멈추고, 좋은 습관을 유지하는 프레임워크.

| 카테고리 | 설명 | 비개발자 예시 |
|----------|------|---------------|
| **Start** | 새로 시작할 것 | "표를 받을 때 원본 합계와 맞춰 보게 하기" |
| **Stop** | 멈출 것 | "마음에 안 들 때 '다시 해줘'만 되풀이하기" |
| **Continue** | 계속할 것 | "간단한 일은 지금처럼 간단히 시키기" |

---

## 3. 4L 프레임워크 (Liked / Learned / Lacked / Longed for)

감정과 학습에 초점을 맞춘 프레임워크. 비개발자에게 특히 유용합니다.

| L | 질문 | 포인트 |
|---|------|--------|
| **Liked** | 즐거웠던 순간은? | 성취감, AI와의 협업이 잘 된 경험 |
| **Learned** | 새로 배운 것은? | 새 개념, 도구 사용법, 패턴 |
| **Lacked** | 부족했던 것은? | 미리 알려 주지 못한 사정, 정해 두지 않은 끝난 모습, 맞춰 볼 자료 |
| **Longed for** | 있었으면 좋겠는 것은? | 더 나은 가이드, 자동 체크, 학습 자료 |

---

## 4. AI와 한 일 전용 회고 템플릿

위 프레임워크들을 AI에게 맡긴 일에 맞게 바꾼 템플릿입니다. 큰일이나 다시 할 일에만 씁니다. 해당 없는 줄은 비워 두면 됩니다.

```markdown
## 회고: [날짜] [프로젝트명]

### 이번 세션 요약
- 맡긴 일:
- 결과:
- 내가 붙잡혀 있던 부분: (매번 확인하기, 다음 단계 시키기, 같은 일 다시 시키기 등)

### 무엇을 넘겼나
- 알려 준 사정: (볼 사람, 이미 정한 것, 건넨 자료)
- 맞는지 볼 방법: (맞춰 볼 원본, 보여 달라고 한 화면)
- 끝난 모습과 지킬 선:

### 방식이 일에 맞았나
- [ ] 맞았다. 이대로 좋다
- [ ] 과했다. 더 간단히 시켜도 됐다
- [ ] 더 맡겨도 됐다. 넘겨 볼 것 하나:

### 새로 배운 것
1.
2.
3.

### 반복된 문제
1.
2.

### 다음에 해 볼 것 (최대 3개)
1.
2.
3.
```

같은 문제가 되풀이되면 그것만 고치지 말고 "앞으로도 지키게 적어 둬"라고 부탁합니다.

---

## 5. 회고 주기 가이드

| 주기 | 범위 | 질문 |
|------|------|------|
| **매 세션** | 방금 끝난 대화 | "맡긴 방식이 일의 크기에 맞았나?" |
| **주간** | 이번 주 전체 | "반복된 실수나 패턴이 있나?" |
| **월간** | 이번 달 전체 | "이번 달에 새로 맡겨 본 것이 있나?" |
| **분기** | 3개월 | "매번 붙잡혀 있던 일 가운데 이제 넘긴 것이 있나?" |

높은 수준으로 올라가는 것이 회고의 목표는 아닙니다. 일에 맞는 방식을 골랐는지 봅니다. 수준 기준은 [`levels.md`](./levels.md), 지금 권하는 사용법은 [`feature-map.md`](./feature-map.md)에 있습니다.

## 출처

- [Personal Retrospectives for Developers (HackerNoon)](https://hackernoon.com/personal-retrospectives-for-developers-e5d86813d65a)
- [What Went Well Retrospective Template (EasyRetro)](https://easyretro.io/templates/went-well-to-improve-action-items/)
- [Sprint Retrospective (Atlassian)](https://www.atlassian.com/team-playbook/plays/retrospective)
- [54 Retrospective Templates (Echometer)](https://echometerapp.com/en/retrospective-ideas-agile)
