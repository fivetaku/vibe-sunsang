"""대화 기록에서 '사람이 직접 한 말'만 골라낸다.

Claude Code 기록의 user 줄에는 스킬 본문, 시스템 알림, 훅 메시지, 압축 요약이 섞인다.
이것을 사용자의 말로 세면 수준이 틀리게 나온다(2026-12-24 실측: 옛 '완료 기준' 신호 309건 중 사람 말은 7건).

판정은 세 가지다.
  human  : 기록에 사람이 보냈다는 표시(origin.kind=human)가 있다
  likely : 표시는 없지만 자동 문구의 흔적도 없다 (옛 버전, 앱·SDK를 거친 기록)
  auto   : 사람이 쓴 말이 아니다
"""

import re

# 태그째로 자동 삽입되는 블록. 떼어 내고 남은 글만 사람 말로 본다.
_AUTO_BLOCK = re.compile(
    r"<(system-reminder|task-notification|skill-format|command-message|command-contents|"
    r"local-command-stdout|local-command-stderr|local-command-caveat)\b[^>]*>.*?(?:</\1[^>]*>|\Z)",
    re.S,
)
_PASTED = re.compile(r"<pasted_content\b[^>]*>.*?(?:</pasted_content[^>]*>|\Z)", re.S)
_CMD = re.compile(
    r"<command-name>\s*/?([\w:.-]+)\s*</command-name>|<command-args>(.*?)</command-args>", re.S
)
# 작업 중에 보낸 말을 Claude에게 전할 때 붙는 안내문. 벗기고 사람 말만 남긴다.
_MIDTURN = re.compile(
    r"^\s*The user sent a new message while you were working:\s*(.*?)"
    r"(?:\n\s*This is how Claude Code surfaces messages.*|\n\s*IMPORTANT: .*)?\Z",
    re.S,
)
# Paseo에서 다른 에이전트가 보낸 지시와 완료 알림. 사람 표시 없이 user 줄로 들어온다.
_FROM_AGENT = re.compile(r"<paseo-message\b[^>]*\bsource-agent-id=")
# 음성 통화로 한 말 앞에 붙는 안내문. 벗기고 사람 말만 남긴다.
_VOICE = re.compile(r"^\s*Spoken on a voice call\b[^:\n]{0,120}:\s*")
_AUTO_PREFIX = (
    "[SYSTEM", "[Request interrupted", "Caveat:", "Base directory for this skill",
    "Stop hook feedback", "This session is being continued from a previous conversation",
    "<teammate-message", "<cross-session-message", "<channel ",
)


def text_of(content) -> str:
    """message.content에서 글만 뽑는다(도구 결과 제외)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def clean(text: str) -> str:
    """자동 블록을 떼고 사람 말만 남긴다. 슬래시 명령은 '/이름 인자' 한 줄로 되돌린다."""
    mid = _MIDTURN.match(text)
    if mid:
        text = mid.group(1)
    text = _VOICE.sub("", text)
    if text.lstrip().startswith(_AUTO_PREFIX):
        return ""
    name = args = ""
    for m in _CMD.finditer(text):
        name = m.group(1) or name
        args = m.group(2) if m.group(2) is not None else args
    if name:
        return f"/{name} {args.strip()}".strip()
    rest = _PASTED.sub("[붙여넣은 자료]", _AUTO_BLOCK.sub("", text)).strip()
    return "" if rest.startswith(_AUTO_PREFIX) else rest


def typed_answers(entry: dict) -> str:
    """선택지 카드에 사람이 직접 써넣은 답과 메모. 보기를 누르기만 한 답은 Claude가 쓴 말이라 뺀다."""
    result = entry.get("toolUseResult")
    if not isinstance(result, dict) or not isinstance(result.get("answers"), dict):
        return ""
    labels = {
        q.get("question"): [o.get("label", "") for o in q.get("options") or [] if isinstance(o, dict)]
        for q in result.get("questions") or [] if isinstance(q, dict)
    }
    typed = []
    for question, answer in result["answers"].items():
        if not isinstance(answer, str):
            continue
        for label in sorted(filter(None, labels.get(question, [])), key=len, reverse=True):
            answer = answer.replace(label, "")
        typed.append(answer.strip(" ,\n"))
    notes = result.get("annotations")
    for note in (notes.values() if isinstance(notes, dict) else []):
        typed.append(str(note.get("notes") or "").strip() if isinstance(note, dict) else "")
    return "\n".join(filter(None, typed))


def classify(entry: dict):
    """기록 한 줄을 (판정, 사람 말)로 돌려준다. 사람 말이 없으면 ('auto', '')."""
    if entry.get("isMeta") or entry.get("isSidechain") or entry.get("isCompactSummary"):
        return "auto", ""

    att = entry.get("attachment")
    if isinstance(att, dict):
        # AI가 일하는 도중 사람이 끼어든 말은 user 줄이 아니라 여기에만 남는다.
        if att.get("type") != "queued_command" or att.get("commandMode") != "prompt":
            return "auto", ""
        origin, source, raw = att.get("origin"), None, text_of(att.get("prompt"))
    else:
        msg = entry.get("message")
        # user 줄만 본다. api-request-blob처럼 보낸 내용을 사본으로 남긴 줄에도 role=user가 들어 있다.
        if not isinstance(msg, dict) or entry.get("type", "user") not in ("user", "human"):
            return "auto", ""
        typed = typed_answers(entry)
        if typed:
            return "human", typed
        if msg.get("role", entry.get("type")) not in ("user", "human"):
            return "auto", ""
        origin, source, raw = entry.get("origin"), entry.get("promptSource"), text_of(msg.get("content"))

    kind = origin.get("kind") if isinstance(origin, dict) else origin
    if kind and kind != "human":
        return "auto", ""
    if source == "suggestion_accepted":  # AI가 제안한 다음 문장을 고른 것
        return "auto", ""
    if kind != "human" and _FROM_AGENT.search(raw):
        return "auto", ""
    said = clean(raw)
    if not said:
        return "auto", ""
    if kind != "human" and re.match(r"<[a-z][\w-]*[ >]|# /[a-z]", said):
        return "auto", ""  # 표시가 없는 기록에서는 태그나 스킬 본문으로 시작하면 자동 문구로 본다
    return ("human" if kind == "human" else "likely"), said


def is_automated(entrypoint, human_turns: int, marked_human: int) -> bool:
    """사람이 대화한 기록이 아니라 프로그램이 한 번 돌린 기록인가."""
    return str(entrypoint or "").startswith("sdk") and human_turns <= 1 and marked_human == 0
