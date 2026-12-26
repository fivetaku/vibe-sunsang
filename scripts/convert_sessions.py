#!/usr/bin/env python3
"""
Claude Code 세션 JSONL → Markdown 변환기
- 프로젝트별로 대화를 읽기 좋은 Markdown으로 변환
- 도구 사용 로그는 요약, 사람-AI 대화는 전문 보존
- 메타데이터를 프론트매터로 포함
"""

from __future__ import annotations  # macOS 기본 Python 3.9에서도 돌게 한다

import argparse
import json
import os
import platform
import re
import sys
from datetime import datetime
from pathlib import Path

from human_text import classify, is_automated, text_of


def _is_wsl() -> bool:
    try:
        return "microsoft" in platform.uname().release.lower()
    except Exception:
        return False


def _wsl_windows_projects() -> Path | None:
    """WSL 환경에서 Windows 측 Claude 세션 디렉토리 추정."""
    user = os.environ.get("USER")
    if not user:
        return None
    candidate = Path(f"/mnt/c/Users/{user}/.claude/projects")
    return candidate if candidate.exists() else None


def resolve_projects_dir(override: Path | None = None) -> Path:
    """Claude projects 디렉토리 결정.

    우선순위:
        1. override (--projects-dir CLI 플래그)
        2. $CLAUDE_CONFIG_DIR/projects (Claude Code 공식 컨벤션)
        3. ~/.claude/projects (기본값, 존재 시)
        4. WSL 환경: /mnt/c/Users/$USER/.claude/projects (폴백)
        5. 기본값 (~/.claude/projects) — 호출부에서 부재 안내
    """
    if override:
        return override.expanduser()
    if env := os.environ.get("CLAUDE_CONFIG_DIR"):
        return Path(env).expanduser() / "projects"
    default = Path.home() / ".claude" / "projects"
    if default.exists():
        return default
    if _is_wsl() and (wsl_path := _wsl_windows_projects()):
        return wsl_path
    return default


CLAUDE_PROJECTS_DIR = resolve_projects_dir()
DEFAULT_OUTPUT_DIR = Path.home() / "vibe-sunsang" / "conversations"
DEFAULT_NAMES_FILE = Path.home() / "vibe-sunsang" / "config" / "project_names.json"

# Tool formatters: maps tool name -> lambda(input_dict) -> summary string
TOOL_FORMATTERS = {
    "Read":      lambda i: f"*[Tool: Read → `{i.get('file_path', '?')}`]*",
    "Write":     lambda i: f"*[Tool: Write → `{i.get('file_path', '?')}`]*",
    "Edit":      lambda i: f"*[Tool: Edit → `{i.get('file_path', '?')}`]*",
    "Bash":      lambda i: f"*[Tool: Bash → `{i.get('command', '?')[:80]}`]*",
    "Grep":      lambda i: f"*[Tool: Grep → `{i.get('pattern', '?')}`]*",
    "Glob":      lambda i: f"*[Tool: Glob → `{i.get('pattern', '?')}`]*",
    "WebSearch": lambda i: f"*[Tool: WebSearch → `{i.get('query', '?')}`]*",
    "WebFetch":  lambda i: f"*[Tool: WebFetch → `{i.get('url', '?')}`]*",
    "Task":      lambda i: f"*[Tool: Task → `{i.get('description', '?')}`]*",
}


# 어떤 기능을 썼는지는 코칭 참고용으로만 남긴다. 수준 계산에는 쓰지 않는다.
SCHEMA_VERSION = 4
_FEATURE_TOOLS = {
    "Workflow": "워크플로", "EnterPlanMode": "플랜 모드", "ExitPlanMode": "플랜 모드",
    "CronCreate": "예약", "ScheduleWakeup": "반복(/loop)", "RemoteTrigger": "예약",
    "Agent": "하위 에이전트", "Task": "하위 에이전트", "Skill": "스킬",
}
_FEATURE_COMMANDS = {
    "goal": "골(/goal)", "loop": "반복(/loop)", "schedule": "예약", "plan": "플랜 모드",
    "clear": "새로 시작(/clear)", "rewind": "되돌리기(/rewind)", "verify": "실행 확인(/verify)",
    "code-review": "검토(/code-review)", "insights": "돌아보기(/insights)",
}


def load_project_names(names_file: Path) -> dict:
    """Load project name mappings from JSON config file."""
    if names_file.exists():
        try:
            with open(names_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _resolve_target(value: str, project_names: dict) -> str:
    """--project 인자 해석: 원본 디렉토리명이면 그대로, 표시 이름이면 역매핑.

    스킬은 INDEX.md의 표시 이름(예: budongsan_ai_book)을 넘기지만 변환기는
    원본 디렉토리명(-Users-...-)을 기대한다. 이 불일치를 여기서 흡수한다.
    """
    # 이미 실제 디렉토리면 그대로
    if (CLAUDE_PROJECTS_DIR / value).exists():
        return value
    # 명시 매핑(dir -> 표시이름)의 역방향 검색
    for dir_name, display in project_names.items():
        if display == value:
            return dir_name
    # 자동 생성 표시이름(get_project_name)과 매칭되는 디렉토리 검색
    if CLAUDE_PROJECTS_DIR.exists():
        for d in CLAUDE_PROJECTS_DIR.iterdir():
            if d.is_dir() and get_project_name(d.name, project_names) == value:
                return d.name
    return value  # 못 찾으면 원본 유지 → 호출부에서 [SKIP] 처리


def get_project_name(dir_name: str, project_names: dict) -> str:
    """프로젝트 디렉토리명을 사람이 읽기 좋은 이름으로 변환"""
    if dir_name in project_names:
        return project_names[dir_name]
    # 매핑에 없으면 자동 정리
    # -Users-{username}-{project} 패턴에서 프로젝트명만 추출
    import re
    name = re.sub(r"^-Users-[^-]+-", "", dir_name).replace("-", "_").lower()
    return name or "unknown"


def extract_text_content(content, verbose: bool = False) -> str:
    """메시지 content에서 텍스트만 추출"""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    texts.append(block.get("text", ""))
                elif block.get("type") == "tool_use":
                    tool_name = block.get("name", "unknown")
                    tool_input = block.get("input", {})
                    formatter = TOOL_FORMATTERS.get(tool_name)
                    if formatter:
                        texts.append(formatter(tool_input))
                    else:
                        texts.append(f"*[Tool: {tool_name}]*")
                elif block.get("type") == "tool_result":
                    result_content = block.get("content", "")
                    if isinstance(result_content, str) and result_content.strip():
                        if verbose:
                            texts.append(f"\n> *[Result]:*\n> {result_content}\n")
                        else:
                            preview = result_content[:200].replace("\n", " ")
                            if len(result_content) > 200:
                                preview += "..."
                            texts.append(f"\n> *[Result]: {preview}*\n")
        return "\n".join(texts)
    return str(content)


def format_timestamp(ts) -> str:
    """타임스탬프를 읽기 좋은 형태로"""
    if isinstance(ts, str):
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return ts
    if isinstance(ts, (int, float)):
        try:
            if ts > 1e12:  # milliseconds
                dt = datetime.utcfromtimestamp(ts / 1000)
            else:  # seconds
                dt = datetime.utcfromtimestamp(ts)
            return dt.strftime("%Y-%m-%d %H:%M")
        except Exception:
            return str(ts)
    return str(ts)


def get_session_date(ts) -> str:
    """타임스탬프에서 날짜만 추출"""
    if isinstance(ts, str):
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d")
        except Exception:
            return "unknown-date"
    if isinstance(ts, (int, float)):
        try:
            if ts > 1e12:  # milliseconds
                dt = datetime.utcfromtimestamp(ts / 1000)
            else:  # seconds
                dt = datetime.utcfromtimestamp(ts)
            return dt.strftime("%Y-%m-%d")
        except Exception:
            return "unknown-date"
    return "unknown-date"


def convert_session(jsonl_path: Path, verbose: bool = False) -> dict:
    """단일 세션 JSONL을 파싱"""
    messages = []
    metadata = {
        "session_id": jsonl_path.stem,
        "models_used": set(),
        "tools_used": set(),
        "total_input_tokens": 0,
        "total_output_tokens": 0,
        "start_time": None,
        "end_time": None,
        "git_branch": None,
        "cwd": None,
    }

    human_turns = marked_human = tool_error_count = compact_boundary_count = 0
    features, entrypoint, version, last_said = set(), None, None, None

    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(entry, dict):
                continue

            entry_type = entry.get("type", "")
            timestamp = entry.get("timestamp", "")
            if metadata["start_time"] is None and timestamp:
                metadata["start_time"] = timestamp
            if timestamp:
                metadata["end_time"] = timestamp
            if entry.get("gitBranch"):
                metadata["git_branch"] = entry["gitBranch"]
            if entry.get("cwd"):
                metadata["cwd"] = entry["cwd"]
            entrypoint = entrypoint or entry.get("entrypoint")
            version = entry.get("version") or version

            if entry_type == "system" and entry.get("subtype") == "compact_boundary":
                compact_boundary_count += 1
            attachment = entry.get("attachment")
            if isinstance(attachment, dict) and attachment.get("type") == "goal_status":
                features.add("골(/goal)")

            # 사람이 직접 한 말 (작업 중 끼어든 말은 attachment에만 남는다)
            kind, said = classify(entry)
            if said and said == last_said and len(said) >= 12:
                continue  # 같은 말이 첨부와 user 줄 두 곳에 남은 것
            if said:
                last_said = said
                human_turns += 1
                marked_human += kind == "human"
                if said.startswith("/"):
                    name = said[1:].split(None, 1)[0]
                    if name in _FEATURE_COMMANDS:
                        features.add(_FEATURE_COMMANDS[name])
                messages.append({"role": "user", "content": said, "time": format_timestamp(timestamp)})

            msg = entry.get("message")
            if not isinstance(msg, dict) or entry_type not in ("user", "human", "assistant"):
                continue  # api-request-blob 같은 사본 줄은 대화가 아니다
            role = msg.get("role", entry_type)
            if msg.get("model"):
                metadata["models_used"].add(msg["model"])
            usage = msg.get("usage") or {}
            metadata["total_input_tokens"] += usage.get("input_tokens", 0) or 0
            metadata["total_output_tokens"] += usage.get("output_tokens", 0) or 0

            content = msg.get("content", "")
            if not content:
                continue
            if isinstance(content, list):
                for block in content:
                    if not isinstance(block, dict):
                        continue
                    if block.get("type") == "tool_use":
                        tool = block.get("name", "unknown")
                        metadata["tools_used"].add(tool)
                        if tool in _FEATURE_TOOLS:
                            features.add(_FEATURE_TOOLS[tool])
                    elif block.get("is_error"):
                        tool_error_count += 1

            text = extract_text_content(content, verbose=verbose)
            if not text.strip():
                continue
            if role == "assistant":
                messages.append({"role": "assistant", "content": text, "time": format_timestamp(timestamp)})
            elif role in ("user", "human") and not (said and text_of(content).strip()):
                # 도구 결과와 자동 삽입 문구. 사람 말과 섞이지 않게 따로, 짧게 남긴다.
                body = text if verbose else " ".join(text.split())[:300]
                messages.append({"role": "auto", "content": body, "time": format_timestamp(timestamp)})

    metadata["models_used"] = sorted(metadata["models_used"])
    metadata["tools_used"] = sorted(metadata["tools_used"])
    metadata["message_count"] = len(messages)
    metadata["human_turn_count"] = human_turns
    metadata["origin_marked"] = marked_human > 0
    metadata["automated"] = is_automated(entrypoint, human_turns, marked_human)
    metadata["features_used"] = sorted(features)
    metadata["claude_code_version"] = version or "unknown"
    metadata["tool_error_count"] = tool_error_count
    metadata["compact_boundaries"] = compact_boundary_count
    return {"messages": messages, "metadata": metadata}


def session_to_markdown(session_data: dict, project_name: str) -> str:
    """파싱된 세션을 Markdown으로 변환"""
    meta = session_data["metadata"]
    messages = session_data["messages"]

    if not messages:
        return ""

    date = get_session_date(meta["start_time"])

    lines = []

    # 프론트매터
    lines.append("---")
    lines.append(f"project: {project_name}")
    lines.append(f"session_id: {meta['session_id']}")
    lines.append(f"date: {date}")
    lines.append(f"start: {format_timestamp(meta['start_time'])}")
    lines.append(f"end: {format_timestamp(meta['end_time'])}")

    # models as YAML list
    if meta["models_used"]:
        lines.append("models:")
        for m in meta["models_used"]:
            lines.append(f"  - {m}")
    else:
        lines.append("models: unknown")

    # tools as YAML list
    if meta["tools_used"]:
        lines.append("tools:")
        for t in meta["tools_used"]:
            lines.append(f"  - {t}")
    else:
        lines.append("tools: none")

    lines.append(f"messages: {meta['message_count']}")
    lines.append(f"input_tokens: {meta['total_input_tokens']}")
    lines.append(f"output_tokens: {meta['total_output_tokens']}")
    if meta["git_branch"]:
        lines.append(f"git_branch: {meta['git_branch']}")
    if meta["cwd"]:
        lines.append(f"working_dir: {meta['cwd']}")

    lines.append(f"schema: {SCHEMA_VERSION}")
    lines.append(f"human_turn_count: {meta['human_turn_count']}")
    lines.append(f"origin_marked: {str(meta['origin_marked']).lower()}")
    lines.append(f"automated: {str(meta['automated']).lower()}")
    lines.append(f"features_used: {', '.join(meta['features_used']) or '없음'}")
    lines.append(f"claude_code_version: {meta['claude_code_version']}")
    lines.append(f"tool_error_count: {meta['tool_error_count']}")
    lines.append(f"compact_boundaries: {meta['compact_boundaries']}")
    lines.append("---")
    lines.append("")

    # 제목
    first_msg = next((m["content"] for m in messages if m["role"] == "user"), messages[0]["content"])
    first_msg = first_msg[:80].replace("\n", " ")
    lines.append(f"# {date} | {project_name}")
    lines.append(f"> 첫 메시지: {first_msg}...")
    lines.append("")

    # 대화 내용
    for msg in messages:
        if msg["role"] == "user":
            lines.append(f"## User ({msg['time']})")
        elif msg["role"] == "auto":
            lines.append(f"## Auto ({msg['time']})")
        else:
            lines.append(f"## Assistant ({msg['time']})")

        lines.append("")
        lines.append(msg["content"])
        lines.append("")

    return "\n".join(lines)


def _has_current_schema(md_path: Path) -> bool:
    """옛 형식 변환본이면 False → 증분 모드에서도 다시 변환한다."""
    try:
        with open(md_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith(f"schema: {SCHEMA_VERSION}"):
                    return True
                if line.startswith("# "):
                    return False
    except OSError:
        pass
    return False


def _existing_outputs(output_dir: Path) -> dict:
    """이미 변환한 파일을 {세션 짧은 id: 경로}로 한 번에 모은다.
    세션마다 폴더를 다시 훑으면 대화가 수천 개일 때 바뀐 것이 없어도 몇 분씩 걸린다."""
    return {f.stem.split("_", 1)[1]: f for f in output_dir.glob("*_*.md")}


def convert_project(
    project_dir: str,
    output_base: Path,
    project_names: dict,
    project_name: str = None,
    force: bool = False,
    verbose: bool = False,
):
    """프로젝트 디렉토리의 모든 세션을 변환"""
    project_path = CLAUDE_PROJECTS_DIR / project_dir
    if not project_path.exists():
        print(f"  [SKIP] {project_dir} - 디렉토리 없음")
        return 0

    if project_name is None:
        project_name = get_project_name(project_dir, project_names)

    output_dir = output_base / project_name
    # Delay mkdir until first successful conversion
    dir_created = False

    jsonl_files = sorted(project_path.glob("*.jsonl"))
    outputs = {} if force else _existing_outputs(output_dir)
    converted = 0
    skipped = 0

    for jsonl_file in jsonl_files:
        try:
            short_id = jsonl_file.stem[:8]

            # Incremental conversion: skip if output already exists and is up-to-date
            if not force:
                existing = outputs.get(short_id)
                if (existing and existing.stat().st_mtime >= jsonl_file.stat().st_mtime
                        and _has_current_schema(existing)):
                    skipped += 1
                    continue

            session_data = convert_session(jsonl_file, verbose=verbose)
            if not session_data["messages"]:
                continue

            md_content = session_to_markdown(session_data, project_name)
            if not md_content:
                continue

            # Create directory on first successful conversion
            if not dir_created:
                output_dir.mkdir(parents=True, exist_ok=True)
                dir_created = True

            date = get_session_date(session_data["metadata"]["start_time"])
            output_file = output_dir / f"{date}_{short_id}.md"
            output_file.write_text(md_content, encoding="utf-8")
            outputs[short_id] = output_file
            converted += 1
        except Exception as e:
            print(f"  [ERROR] {jsonl_file.name}: {e}")

    # Remove directory if it exists but is empty (no conversions happened)
    if output_dir.exists() and not any(output_dir.iterdir()):
        output_dir.rmdir()

    skip_msg = f", {skipped} skipped (up-to-date)" if skipped else ""
    print(f"  [{project_name}] {converted}/{len(jsonl_files)} 세션 변환 완료{skip_msg}")
    return converted


def _project_last_active(md_files) -> str | None:
    """프로젝트 내 세션들의 frontmatter `end`(마지막 활동) 중 최대 날짜(YYYY-MM-DD)."""
    latest = None
    for md in md_files:
        try:
            with open(md, "r", encoding="utf-8") as f:
                if f.readline().strip() != "---":
                    continue
                for line in f:
                    if line.strip() == "---":
                        break
                    if line.startswith("end:"):
                        day = line.split(":", 1)[1].strip()[:10]
                        if day and (latest is None or day > latest):
                            latest = day
                        break
        except OSError:
            continue
    return latest


def generate_index(output_base: Path):
    """전체 인덱스 파일 생성"""
    if not output_base.exists():
        print("\n[INDEX] No output directory, skipping index generation.")
        return

    lines = []
    lines.append("# Claude Code 대화 회고록")
    lines.append(f"\n생성일: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    total_sessions = 0
    project_stats = []

    for project_dir in sorted(output_base.iterdir()):
        if not project_dir.is_dir():
            continue
        md_files = sorted(project_dir.glob("*.md"))
        if not md_files:
            continue
        total_sessions += len(md_files)

        # 시작일 범위(파일명) + 마지막 활동일(frontmatter end) 추출
        dates = [f.stem[:10] for f in md_files]
        last_active = _project_last_active(md_files) or max(dates)
        project_stats.append({
            "name": project_dir.name,
            "count": len(md_files),
            "first": min(dates),
            "last": max(dates),
            "last_active": last_active,
        })

    lines.append(f"**총 {total_sessions}개 세션** | {len(project_stats)}개 프로젝트\n")
    lines.append("| 프로젝트 | 세션 수 | 기간 | 최근 활동 |")
    lines.append("|----------|---------|------|----------|")

    # 최근 활동 순으로 정렬 (범위 선택 시 '최근에 이어간' 프로젝트가 위로)
    for stat in sorted(project_stats, key=lambda x: (x["last_active"], x["count"]), reverse=True):
        lines.append(
            f"| [{stat['name']}](./{stat['name']}/) | {stat['count']} | "
            f"{stat['first']} ~ {stat['last']} | {stat['last_active']} |"
        )

    lines.append("\n---\n")
    lines.append("바선생과 함께 과거 대화를 분석하고 회고할 수 있습니다.")

    index_path = output_base / "INDEX.md"
    index_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[INDEX] {index_path} 생성 완료 (총 {total_sessions}개 세션)")


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Claude Code 세션 JSONL → Markdown 변환기",
    )
    parser.add_argument(
        "projects",
        nargs="*",
        help="특정 프로젝트 디렉토리명 (미지정 시 전체 변환)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force full reconversion (ignore incremental cache)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Include full tool results (not just 200 char preview)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Custom output directory path",
    )
    parser.add_argument(
        "--names-file",
        type=Path,
        default=None,
        help="Path to project_names.json (default: ~/vibe-sunsang/config/project_names.json)",
    )
    parser.add_argument(
        "--project",
        type=str,
        default=None,
        help="Convert a specific project only (by directory name)",
    )
    parser.add_argument(
        "--projects-dir",
        type=Path,
        default=None,
        help=(
            "Claude projects 디렉토리 직접 지정 "
            "(기본 우선순위: $CLAUDE_CONFIG_DIR/projects → ~/.claude/projects → WSL fallback)"
        ),
    )
    return parser.parse_args()


def main():
    args = parse_args()

    output_dir = args.output_dir if args.output_dir else DEFAULT_OUTPUT_DIR
    names_file = args.names_file if args.names_file else DEFAULT_NAMES_FILE

    # CLI 오버라이드 / env var / WSL 폴백을 반영하여 projects 디렉토리 재결정
    global CLAUDE_PROJECTS_DIR
    CLAUDE_PROJECTS_DIR = resolve_projects_dir(args.projects_dir)

    if not CLAUDE_PROJECTS_DIR.exists():
        print(
            f"[ERROR] Claude projects 디렉토리를 찾지 못했습니다: {CLAUDE_PROJECTS_DIR}\n"
            f"  - $CLAUDE_CONFIG_DIR: {os.environ.get('CLAUDE_CONFIG_DIR', '(unset)')}\n"
            f"  - WSL 감지: {_is_wsl()}\n"
            f"  --projects-dir <경로> 로 직접 지정하세요.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Load project names at runtime (not module level)
    project_names = load_project_names(names_file)

    # Build target list: --project flag, positional args, or all projects
    if args.project:
        targets = [_resolve_target(args.project, project_names)]
    elif args.projects:
        targets = [_resolve_target(p, project_names) for p in args.projects]
    else:
        # 전체 프로젝트
        targets = [d.name for d in CLAUDE_PROJECTS_DIR.iterdir() if d.is_dir()]

    print(f"=== Claude Code 세션 → Markdown 변환 ===")
    print(f"소스: {CLAUDE_PROJECTS_DIR}")
    print(f"출력: {output_dir}")
    print(f"이름 매핑: {names_file}")
    print(f"대상: {len(targets)}개 프로젝트")
    if args.force:
        print(f"모드: --force (전체 재변환)")
    if args.verbose:
        print(f"모드: --verbose (전체 도구 결과 포함)")
    print()

    total = 0
    for target in sorted(targets):
        total += convert_project(
            target,
            output_dir,
            project_names,
            force=args.force,
            verbose=args.verbose,
        )

    generate_index(output_dir)
    print(f"\n=== 완료: 총 {total}개 세션 변환 ===")


if __name__ == "__main__":
    for _s in (sys.stdin, sys.stdout, sys.stderr):  # 윈도우의 파이프 기본 글자 방식(cp949·cp1252)은 ✓·—·이모지나 한글에서 멈춘다
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    main()
