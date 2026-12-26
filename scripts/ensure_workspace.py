#!/usr/bin/env python3
"""
바선생 워크스페이스 상태 보증기 (self-healing).

모든 스킬(retro/mentor/growth/onboard)의 Step 0에서 호출한다.
- v2 레이아웃(config/ conversations/ exports/ growth-log/)을 보장한다.
- v1 번호 접두사 레이아웃(10-scripts/ 30-growth-log/ 40-conversations/ 90-exports/)이
  감지되면 데이터를 비파괴적으로 이관한다. **기존 파일은 절대 덮어쓰지 않는다.**
- v1 config(10-scripts/*.json)를 config/로 이관한다 — 구 onboard 마이그레이션이
  누락하던 유실 결함을 여기서 수정한다.

출력(마지막 줄, `--json` 시 JSON):
  STATUS <fresh|v2|v1_migrated>  CONFIG <present|absent>  RULES <ok|old>  GIT <ok|tracked>
GIT tracked는 대화 파일이 이미 git에 기록돼 있다는 뜻이다(자동으로 지우지 않는다).
RULES old는 폴더의 CLAUDE.md에 없어진 옛 평가 기준이 남아 있다는 뜻이다.
`--refresh-rules`를 주면 원본을 백업하고 새 안내로 바꾼다.
호출부(스킬)는 이 한 줄만 보면 초기설정 여부를 판단할 수 있다.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

V1_DATA_DIRS = {
    "40-conversations": "conversations",
    "90-exports": "exports",
    "30-growth-log": "growth-log",
}
V1_CONFIG_DIR = "10-scripts"
CONFIG_FILES = ("project_names.json", "workspace_types.json")
TEMPLATE = Path(__file__).resolve().parent.parent / "references" / "CLAUDE-MD-TEMPLATE.md"
OLD_RULES = re.compile(r"DECOMP|Fit Score|6축|레벨 시스템")


# 대화·리포트·설정에는 키, 연락처, 회사 일이 그대로 들어 있을 수 있다.
PRIVATE_DIRS = ("conversations", "exports", "growth-log", "config")


def tracked_dirs(base: Path) -> set:
    """이미 git에 기록돼 있는 개인 폴더. git이 없거나 저장소가 아니면 빈 집합."""
    try:
        r = subprocess.run(["git", "-C", str(base), "ls-files", "-z", "--", *PRIVATE_DIRS],
                           capture_output=True, text=True, timeout=30, encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return set()
    names = [n for n in r.stdout.split("\0") if n and not n.endswith(".gitkeep")]
    return {n.split("/", 1)[0] for n in names}


def protect_private(base: Path, actions: list) -> set:
    """개인 폴더를 .gitignore에 넣는다. 파일을 옮기기 전에 불러야 한다.

    사용자가 이미 적어 둔 줄은 고치지 않는다. 리포트처럼 일부러 git에 기록해 온 폴더도 그대로 둔다.
    """
    tracked = tracked_dirs(base)
    ignore = base / ".gitignore"
    text = ignore.read_text(encoding="utf-8", errors="replace") if ignore.is_file() else ""
    lines = [ln.strip().lstrip("/") for ln in text.splitlines()]
    missing = [d for d in PRIVATE_DIRS if d not in tracked
               and not any(ln == d or ln.startswith(d + "/") for ln in lines)]
    if "CLAUDE.md.bak*" not in lines and missing:
        missing.append("CLAUDE.md.bak*")
    if missing:
        base.mkdir(parents=True, exist_ok=True)
        block = "# 바선생: 개인 대화와 리포트라 git에 올리지 않는다\n" + "".join(
            f"{d}/\n" if d in PRIVATE_DIRS else f"{d}\n" for d in missing)
        ignore.write_text(text + ("" if not text or text.endswith("\n") else "\n") + ("\n" if text else "") + block,
                          encoding="utf-8")
        actions.append(f"gitignore {', '.join(missing)}")
    return tracked


def merge_move(src: Path, dst: Path, actions: list) -> None:
    """src의 모든 파일을 dst로 이동한다. dst에 이미 있는 파일은 건드리지 않는다."""
    if not src.exists():
        return
    for item in sorted(src.rglob("*")):
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        target = dst / rel
        if target.exists():
            continue  # 비파괴: 기존 데이터 보존
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(item), str(target))
        actions.append(f"move {item} -> {target}")


def rules_are_old(base: Path) -> bool:
    rules = base / "CLAUDE.md"
    return rules.is_file() and bool(OLD_RULES.search(rules.read_text(encoding="utf-8", errors="replace")))


def refresh_rules(base: Path, actions: list) -> None:
    """옛 기준이 남은 CLAUDE.md를 백업하고 새 안내로 바꾼다. 옛 기준이 없으면 아무것도 하지 않는다."""
    if not rules_are_old(base):
        return
    rules, backup, n = base / "CLAUDE.md", base / "CLAUDE.md.bak", 1
    while backup.exists():
        n += 1
        backup = base / f"CLAUDE.md.bak{n}"
    shutil.copy2(str(rules), str(backup))
    shutil.copyfile(str(TEMPLATE), str(rules))
    actions.append(f"backup {rules} -> {backup}")


def ensure(base: Path, refresh: bool = False) -> dict:
    base = base.expanduser()
    actions: list = []
    tracked = protect_private(base, actions)

    if refresh:
        refresh_rules(base, actions)

    # v2 표준 디렉토리 보장
    for d in ("config", "conversations", "exports", "growth-log/weekly"):
        p = base / d
        if not p.exists():
            p.mkdir(parents=True, exist_ok=True)
            actions.append(f"mkdir {p}")

    # v1 데이터 디렉토리 이관 (비파괴 병합)
    for old, new in V1_DATA_DIRS.items():
        old_p = base / old
        if old_p.exists():
            merge_move(old_p, base / new, actions)

    # v1 config 이관 — 복사(원본은 백업으로 보존)
    for name in CONFIG_FILES:
        src = base / V1_CONFIG_DIR / name
        dst = base / "config" / name
        if src.exists() and not dst.exists():
            shutil.copy2(str(src), str(dst))
            actions.append(f"copy {src} -> {dst}")

    # 데이터를 옮기고 비어버린 v1 디렉토리 정리 (비어있을 때만 rmdir)
    for old in V1_DATA_DIRS:
        old_p = base / old
        if old_p.exists():
            for sub in sorted(old_p.rglob("*"), reverse=True):
                if sub.is_dir() and not any(sub.iterdir()):
                    sub.rmdir()
            if not any(old_p.iterdir()):
                old_p.rmdir()
                actions.append(f"rmdir empty {old_p}")

    migrated = any(a.startswith(("move ", "copy ")) for a in actions)
    config_present = any((base / "config" / n).exists() for n in CONFIG_FILES)

    if migrated:
        status = "v1_migrated"
    elif config_present:
        status = "v2"
    else:
        status = "fresh"

    return {
        "base": str(base),
        "status": status,
        "config_present": config_present,
        "rules_old": rules_are_old(base),
        "git_tracked": sorted(tracked),
        "actions": actions,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="바선생 워크스페이스 상태 보증기")
    ap.add_argument("--base", type=Path, default=Path.home() / "vibe-sunsang",
                    help="워크스페이스 루트 (기본: ~/vibe-sunsang)")
    ap.add_argument("--json", action="store_true", help="JSON으로 상세 출력")
    ap.add_argument("--refresh-rules", action="store_true",
                    help="옛 평가 기준이 남은 CLAUDE.md를 백업하고 새 안내로 바꾼다")
    args = ap.parse_args()

    result = ensure(args.base, args.refresh_rules)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for a in result["actions"]:
            print(f"  {a}")
    # 스킬이 파싱하는 상태 라인 (항상 마지막)
    print(f"STATUS {result['status']}  CONFIG "
          f"{'present' if result['config_present'] else 'absent'}  "
          f"RULES {'old' if result['rules_old'] else 'ok'}  "
          f"GIT {'tracked' if 'conversations' in result['git_tracked'] else 'ok'}")
    return 0


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
