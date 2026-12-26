#!/usr/bin/env python3
"""기능 지도가 확인된 버전 뒤로 Claude Code 사용법에 영향을 줄 만한 변경이 있는지 본다.

feature-map.md 맨 위의 verified_version과 공식 변경 기록을 비교해 새 항목만 출력한다.
사용자 정보는 보내지 않고 공개 파일 하나만 받는다. 인터넷이 안 되면 조용히 '확인 못 함'으로 끝난다.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

URL = "https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md"
MAP = (Path(__file__).resolve().parent.parent / "skills" / "vibe-sunsang-knowledge"
       / "references" / "common" / "feature-map.md")
TOPIC = re.compile(
    r"/goal|/loop|/schedule|scheduled task|dynamic workflow|ultracode|plan mode|auto mode|auto memory|"
    r"CLAUDE\.md|/compact|/clear|/rewind|/verify|/code-review|/insights|/effort|/usage|agent view|\bProjects\b|\bskills?\b",
    re.I,
)
SKIP = re.compile(r"^(Fixed|Bug fixes|Improved (?:performance|startup|memory usage))", re.I)


def ver(text: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", text)[:3])


def verified_version(path: Path) -> str:
    m = re.search(r"^verified_version:\s*([\d.]+)", path.read_text(encoding="utf-8"), re.M)
    if not m:
        raise ValueError("feature-map.md에 verified_version이 없습니다")
    return m.group(1)


def new_entries(changelog: str, since: str) -> list:
    out = []
    for sec in re.split(r"^## ", changelog, flags=re.M)[1:]:
        head, _, body = sec.partition("\n")
        if not re.match(r"\d+\.\d+\.\d+", head.strip()) or ver(head) <= ver(since):
            continue
        out += [{"version": head.strip(), "change": b} for b in re.findall(r"^- (.*)$", body, re.M)
                if TOPIC.search(b) and not SKIP.match(b)]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Claude Code 업데이트 확인")
    ap.add_argument("--file", type=Path, help="받아 둔 변경 기록 파일(없으면 공식 주소에서 받음)")
    ap.add_argument("--map", type=Path, default=MAP)
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args(argv)
    since = verified_version(args.map)
    try:
        if args.file:
            text = args.file.read_text(encoding="utf-8")
        else:
            r = subprocess.run(["curl", "-fsSL", "--max-time", "15", URL], capture_output=True, timeout=20)
            text = r.stdout.decode("utf-8", errors="replace") if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        text = ""
    if not text:
        print(json.dumps({"status": "확인 못 함", "verified_version": since}, ensure_ascii=False))
        return 0
    found = new_entries(text, since)
    print(json.dumps({"status": "새 변경 있음" if found else "최신", "verified_version": since,
                      "count": len(found), "changes": found[: args.limit]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
