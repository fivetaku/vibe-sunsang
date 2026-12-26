#!/usr/bin/env python3
"""일별 증거 → 사용 수준(1~5)을 결정적으로 계산한다.

AI는 "어떤 일에서 어떤 행동이 보였고, 그 증거가 되는 사람 말은 무엇인가"만 적는다.
이 스크립트가 (1) 그 말이 정말 기록 속 사람 말인지 대조하고 (2) 수준을 계산한다.
기준 설명의 정본은 skills/vibe-sunsang-knowledge/references/common/levels.md 다.

입력 JSON:
{"works": [
  {"id": "w1", "title": "거래처 견적 비교표", "sessions": ["<변환된 md 경로>", ...],
   "evidence": [{"kind": "done_state", "session": "<md 경로>", "quote": "사람이 한 말 그대로"}],
   "way": "맞음 | 과함 | 더 맡겨도 됨 | 판단 불가", "repeats": true}
 ],
 "standing": [{"kind": "boundary", "file": "~/.claude/CLAUDE.md", "quote": "미리 적어 둔 규칙 그대로"}],
 "records": "<묶음 폴더>/manifest.json",   # session에 R001 같은 기록 번호를 쓸 때
 "previous_level": 3}   # 지난 v3 리포트의 "지금까지" 수준. 없으면 뺀다
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

NAMES = {1: "시키기", 2: "보고 고치기", 3: "확인까지 맡기기", 4: "끝까지 맡기기", 5: "알아서 돌게 하기"}
KINDS = {
    "context": "Claude가 알 수 없는 사정을 알려 줌",
    "specific_fix": "무엇이 어떻게 다른지 짚어 고침",
    "check_handed": "맞는지 확인할 방법을 줌",
    "done_state": "끝난 모습을 정함",
    "boundary": "건드리면 안 되는 것이나 물어볼 일을 정함",
    "limit": "멈출 한도를 정함",
    "trigger": "언제 다시 돌지 정하거나 다시 쓸 방법으로 저장함",
    "loop_review": "먼저 시험하거나, 돌고 난 결과를 보고 고침",
}
# 가산점: 수준과 따로 붙는다. 수준을 올리거나 내리지 않고, 없다고 깎지 않는다.
BONUS = {"goal": "골", "loop": "반복·예약", "agents": "여러 에이전트"}
BONUS_KINDS = {
    "goal_used": "골(/goal)을 쓰게 함",
    "agents_used": "여러 에이전트나 워크플로, 다른 AI를 쓰게 함",
}
FIT_WAYS = ("맞음", "더 맡겨도 됨")  # "과함"과 "판단 불가"인 일에는 가산점이 없다
STANDING_KINDS = ("check_handed", "boundary", "limit")  # CLAUDE.md에 미리 적어 둘 수 있는 것
WAYS = ("맞음", "과함", "더 맡겨도 됨", "판단 불가")
MIN_WORKS = 3      # 이보다 적으면 잠정
CONFIRM_WORKS = 2  # 같은 수준이 일 몇 건에서 보여야 인정하나
MIN_QUOTE = 6
SHORT_QUOTE = 3    # "골로 해줘", "6시로 해", "수정하지마"처럼 짧아도 뜻이 분명한 행동에 쓴다
SHORT_KINDS = ("trigger", "boundary", "limit", *BONUS_KINDS)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().lower()


def human_said(md_path: str) -> list:
    """변환된 md에서 '## User' 구역(사람 말)만 (시각, 말) 목록으로 모은다."""
    text = Path(md_path).expanduser().read_text(encoding="utf-8")
    parts = re.split(r"^## (User|Assistant|Auto) \(([^)]*)\)[^\n]*\n", text, flags=re.M)
    return [(parts[i + 1], _norm(parts[i + 2])) for i in range(1, len(parts) - 2, 3) if parts[i] == "User"]


def work_level(kinds: set) -> int:
    if {"trigger", "loop_review"} <= kinds:
        return 5
    if "done_state" in kinds and kinds & {"check_handed", "boundary", "limit"}:
        return 4
    if "check_handed" in kinds:
        return 3
    return 2 if kinds else 1


def work_bonus(kinds: set, way: str) -> list:
    """일 한 건에서 받는 가산점 종류. 일에 맞게 쓴 것만 준다."""
    if way not in FIT_WAYS:
        return []
    got = {
        "goal": {"goal_used", "done_state"} <= kinds,  # 끝난 모습 없이 이름만 부른 골은 빼고
        "loop": "trigger" in kinds,
        "agents": "agents_used" in kinds,
    }
    return [k for k in BONUS if got[k]]


def compute(data: dict) -> dict:
    cache, seen, works, dropped = {}, set(), [], []
    if not isinstance(data.get("works"), list):
        raise ValueError("works 배열이 필요합니다")
    previous = data.get("previous_level") or 0
    if previous not in (0, *NAMES):
        raise ValueError(f"previous_level 값 오류: {previous!r} (1~5)")
    records = {}
    if data.get("records"):
        records = json.loads(Path(data["records"]).expanduser().read_text(encoding="utf-8"))["records"]
    standing = {}
    for e in data.get("standing", []):
        kind, quote = e.get("kind"), e.get("quote", "")
        if kind not in STANDING_KINDS:
            raise ValueError(f"미리 적어 둔 규칙으로 볼 수 없는 행동: {kind!r}")
        try:
            found = len(_norm(quote)) >= MIN_QUOTE and _norm(quote) in _norm(
                Path(e.get("file", "")).expanduser().read_text(encoding="utf-8"))
        except OSError:
            found = False
        if found:
            standing.setdefault(kind, quote)
        else:
            dropped.append({"work": None, "kind": kind, "quote": quote[:80], "reason": "파일에 없는 규칙"})

    for w in data["works"]:
        kinds = {}
        for e in w.get("evidence", []):
            kind, quote, sess = e.get("kind"), e.get("quote", ""), e.get("session", "")
            sess = records.get(sess, sess)
            if kind not in KINDS and kind not in BONUS_KINDS:
                raise ValueError(f"모르는 행동 이름: {kind!r} (가능: {', '.join([*KINDS, *BONUS_KINDS])})")
            q, why, new = _norm(quote), None, None
            if len(q) < (SHORT_QUOTE if kind in SHORT_KINDS else MIN_QUOTE):
                why = "인용이 너무 짧음"
            else:
                if sess not in cache:
                    try:
                        cache[sess] = human_said(sess)
                    except OSError:
                        cache[sess] = None
                if cache[sess] is None:
                    why = "기록 파일 없음"
                else:
                    # 이어진 대화는 앞 대화의 말을 시각까지 그대로 복사한다. 그것만 중복으로 본다.
                    # 다른 때 한 같은 말("원본은 건드리지 마")은 일마다 센다.
                    found = [(kind, at, said) for at, said in cache[sess] if q in said]
                    new = next((k for k in found if k not in seen), None)
                    if not found:
                        why = "기록 속 사람 말에 없음"
                    elif new is None:
                        why = "이어진 대화에서 이미 센 말"
            if why:
                dropped.append({"work": w.get("id"), "kind": kind, "quote": quote[:80], "reason": why})
                continue
            seen.add(new)
            kinds.setdefault(kind, quote)
        way = w.get("way", "판단 불가")
        if way not in WAYS:
            raise ValueError(f"way 값 오류: {way!r} (가능: {', '.join(WAYS)})")
        # 미리 적어 둔 선과 한도는 끝난 모습을 직접 말한 일에서만 합쳐 본다.
        # 규칙 파일이 있다는 것만으로 수준이 오르지 않게 한다.
        # 확인 방법은 일마다 달라서, 적어 둔 것은 합치지 않고 그 일에서 직접 말한 것만 본다.
        seen_kinds = set(kinds) & set(KINDS)
        shown = seen_kinds | ({"boundary", "limit"} & set(standing) if "done_state" in kinds else set())
        works.append({"id": w.get("id"), "title": w.get("title", ""), "level": work_level(shown),
                      "shown": sorted(seen_kinds), "way": way, "repeats": bool(w.get("repeats")),
                      "bonus": work_bonus(set(kinds), way)})

    n = len(works)
    count = {lv: sum(x["level"] >= lv for x in works) for lv in NAMES}
    top = max((x["level"] for x in works), default=0)
    level = max((lv for lv in NAMES if count[lv] >= CONFIRM_WORKS), default=1 if n >= CONFIRM_WORKS else 0)
    so_far = max(level, previous)  # 수준은 할 수 있는 폭이라, 간단한 일만 한 기간에도 내려가지 않는다
    # 종류마다 한 번만 센다. 많이 썼다고 더 주지 않는다.
    bonus = [{"kind": k, "name": name, "works": [x["title"] or x["id"] for x in works if k in x["bonus"]]}
             for k, name in BONUS.items() if any(k in x["bonus"] for x in works)]
    behaviors = {k: sum(k in x["shown"] for x in works) for k in KINDS}
    return {
        "level": level,
        "name": NAMES.get(level, "기록 부족"),
        "so_far": {"level": so_far, "name": NAMES.get(so_far, "기록 부족")},
        "provisional": n < MIN_WORKS,
        "seen_once": {"level": top, "name": NAMES[top]} if top > so_far else None,
        "loop_chance": any(x["repeats"] for x in works),
        "bonus": {"points": len(bonus), "items": bonus},
        "work_count": n,
        "behaviors": behaviors,
        "standing": standing,
        "ways": {k: sum(x["way"] == k for x in works) for k in WAYS},
        "works": works,
        "dropped_evidence": dropped,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="바선생 사용 수준 계산기")
    ap.add_argument("--input", required=True, help="증거 JSON 파일 경로 (- 이면 표준 입력)")
    args = ap.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).expanduser().read_text(encoding="utf-8")
        out = compute(json.loads(raw))
    except (OSError, ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
