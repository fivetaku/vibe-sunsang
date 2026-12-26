#!/usr/bin/env python3
"""분석할 대화에서 사람 말만 추려, 한 번에 읽을 만한 크기의 묶음으로 나눈다.

기록이 많으면 에이전트 하나가 다 읽지 못한다. 묶음마다 하나씩 읽히고 마지막에 합친다.
  - 프로그램이 돌린 기록, 사람 말이 없는 기록, 사람 말을 구분하지 못하는 옛 형식은 뺀다.
  - 범위보다 앞선 말과, 이어진 대화에 복사된 같은 말은 한 번만 싣는다.
  - 키와 연락처로 보이는 값은 가린다.

출력(마지막 줄):
  PACKS <묶음 수>  RECORDS <기록 수>  SAID <사람 말 수>  MARKED <사람 말 표시가 있는 기록 수>  OLD <옛 형식이라 뺀 수>  DIR <폴더>
폴더에는 pack-00.txt ...와 manifest.json(기록 번호 → md 경로)이 있다. 다 쓰면 --clean으로 지운다.
"""

from __future__ import annotations  # macOS 기본 Python 3.9에서도 돌게 한다

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis_scope import collect_sessions, load_state, to_dt  # noqa: E402

LIMIT = 45000        # 묶음 하나의 글자 수
MAX_SAID = 1200      # 사람 말 하나를 싣는 최대 길이 (붙여 넣은 긴 글 때문에)
MAX_CLAUDE = 220     # 상황 이해용으로 싣는 Claude 글 길이
MARKER = "vibe-sunsang-packs"
# 한글 조사가 바로 붙어도("010-1234-5678로") 가려지게, 경계는 영문자와 숫자로만 본다.
SECRET = re.compile(
    r"sk-[A-Za-z0-9_-]{12,}|(?:live|test)_[A-Za-z0-9_-]{8,}|SupplierKey_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{20,}|"
    r"AIza[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{12,}|xox[a-z]-[A-Za-z0-9-]+|eyJ[A-Za-z0-9_-]{20,}[A-Za-z0-9_.-]*|"
    r"(?<![A-Za-z0-9])(?:[A-Fa-f0-9]{32,}|(?=[A-Za-z_]*\d)(?=[0-9_]*[A-Za-z])[A-Za-z0-9_]{36,})(?![A-Za-z0-9])|"
    r"(?<!\d)(?:\+82[- ]?|0)1\d[- .]?\d{3,4}[- .]?\d{4}(?!\d)|[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]"
)
SECTION = re.compile(r"^## (User|Assistant|Auto) \(([^)]*)\)[^\n]*\n", re.M)


def mask(text: str) -> str:
    return SECRET.sub("[가림]", text)


def said_lines(md: str, since, seen: set) -> tuple:
    """md 하나에서 (줄 목록, 사람 말 수)를 만든다. 바로 앞 Claude 글은 짧게 함께 싣는다."""
    parts = SECTION.split(md)
    lines, count, before = [], 0, ""
    for i in range(1, len(parts) - 2, 3):
        role, at, text = parts[i], parts[i + 1], parts[i + 2].strip()
        if role == "Assistant":
            before = " ".join(text.split())[:MAX_CLAUDE]
        if role != "User" or (since and to_dt(at) and to_dt(at) <= since) or (at, text) in seen:
            continue
        seen.add((at, text))
        count += 1
        if before:
            lines.append("[Claude] " + mask(before))
            before = ""
        # 가린 뒤에 자른다. 먼저 자르면 잘린 키가 가려지지 않을 수 있다.
        text = mask(text)
        lines.append(f"[사람 {at}] " + (text[:MAX_SAID] + " …(뒤 줄임)" if len(text) > MAX_SAID else text))
    if count and before:
        lines.append("[Claude] " + mask(before))
    return lines, count


def split_record(head: str, lines: list) -> list:
    """기록 하나가 묶음보다 크면 줄 사이에서 나누고, 조각마다 머리말을 다시 붙인다."""
    pieces, cur, size = [], [], 0
    for line in lines:
        if cur and size + len(line) > LIMIT:
            pieces.append(cur)
            cur, size = [], 0
        cur.append(line)
        size += len(line) + 1
    pieces.append(cur)
    return [head + "\n".join(p) + "\n" for p in pieces]


def bundle(by_project: dict) -> list:
    """같은 프로젝트를 되도록 한 묶음에 담는다. 이어진 일을 한 사람이 읽게 하려는 것이다."""
    packs = []
    for pieces in sorted(by_project.values(), key=lambda v: -sum(map(len, v))):
        size = sum(map(len, pieces))
        room = next((p for p in packs if sum(map(len, p)) + size <= LIMIT), None)
        if room is not None:
            room.extend(pieces)
            continue
        cur = []
        for piece in pieces:
            if cur and sum(map(len, cur)) + len(piece) > LIMIT:
                packs.append(cur)
                cur = []
            cur.append(piece)
        packs.append(cur)
    return packs


def clean(folder: Path) -> int:
    """이 스크립트가 만든 폴더만 지운다."""
    try:
        ours = json.loads((folder / "manifest.json").read_text(encoding="utf-8")).get("marker") == MARKER
    except (OSError, ValueError, AttributeError):
        ours = False
    if not ours:
        print(f"묶음 폴더가 아니라서 지우지 않았습니다: {folder}")
        return 2
    shutil.rmtree(folder)
    print("CLEANED")
    return 0


def main(argv=None) -> int:
    home = Path.home() / "vibe-sunsang"
    ap = argparse.ArgumentParser(description="바선생 대화 묶음 만들기")
    pick = ap.add_mutually_exclusive_group(required=True)
    pick.add_argument("--new", action="store_true", help="지난 리뷰 이후에 한 말만")
    pick.add_argument("--window-days", type=int, help="최근 N일에 한 말만")
    pick.add_argument("--all", action="store_true", help="전체 기간")
    pick.add_argument("--clean", type=Path, metavar="DIR", help="다 쓴 묶음 폴더를 지운다")
    ap.add_argument("--project", help="conversations/ 아래 폴더 이름 하나만")
    ap.add_argument("--conversations-dir", type=Path, default=home / "conversations")
    ap.add_argument("--state-file", type=Path, default=home / "config" / "analysis_state.json")
    args = ap.parse_args(argv)
    if args.clean:
        return clean(args.clean.expanduser())

    since = None
    if args.window_days is not None:
        since = datetime.now(timezone.utc) - timedelta(days=args.window_days)
    elif args.new:
        since = to_dt(load_state(args.state_file.expanduser()).get("last_analyzed_at", ""))

    sessions, old = collect_sessions(args.conversations_dir.expanduser(), with_old_count=True)
    sessions = [s for s in sessions if not args.project or Path(s["path"]).parent.name == args.project]
    sessions.sort(key=lambda s: (s["start"] or datetime.min.replace(tzinfo=timezone.utc), s["path"]))

    seen, records, by_project, said, marked = set(), {}, {}, 0, 0
    for s in sessions:
        if since and s["end"] and s["end"] <= since:
            continue
        lines, count = said_lines(Path(s["path"]).read_text(encoding="utf-8", errors="replace"), since, seen)
        if not count:
            continue
        rid = f"R{len(records) + 1:03d}"
        records[rid] = s["path"]
        said += count
        marked += s["marked"]
        head = f"######## 기록 {rid} (프로젝트: {s['project']}, 사람 말 표시 {'있음' if s['marked'] else '없음'})\n"
        by_project.setdefault(Path(s["path"]).parent.name, []).extend(split_record(head, lines))

    os.umask(0o077)  # 대화 내용이 들어가므로 본인만 읽게 한다
    out = Path(tempfile.mkdtemp(prefix="vibe-sunsang-"))
    packs = bundle(by_project)
    for i, pieces in enumerate(packs):
        (out / f"pack-{i:02d}.txt").write_text("\n".join(pieces), encoding="utf-8")
    (out / "manifest.json").write_text(
        json.dumps({"marker": MARKER, "records": records}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"PACKS {len(packs)}  RECORDS {len(records)}  SAID {said}  MARKED {marked}  OLD {old}  DIR {out}")
    return 0


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
