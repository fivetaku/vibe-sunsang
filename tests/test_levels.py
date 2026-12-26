"""사용 수준 v3 시험: python3 -m unittest discover -s tests"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_updates  # noqa: E402
import convert_codex_rollout  # noqa: E402
import convert_sessions  # noqa: E402
import ensure_workspace  # noqa: E402
import human_text  # noqa: E402
import pack_records  # noqa: E402
import usage_level  # noqa: E402

COMMON = ROOT / "skills" / "vibe-sunsang-knowledge" / "references" / "common"


def user(text, **extra):
    return {"type": "user", "message": {"role": "user", "content": text}, **extra}


class HumanText(unittest.TestCase):
    def test_marked_human(self):
        self.assertEqual(human_text.classify(user("표 만들어줘", origin={"kind": "human"})), ("human", "표 만들어줘"))

    def test_unmarked_is_likely(self):
        self.assertEqual(human_text.classify(user("표 만들어줘")), ("likely", "표 만들어줘"))

    def test_automatic_text_is_not_human(self):
        for e in (
            user("완료 기준을 지켜라", isMeta=True),
            user("요약", isCompactSummary=True),
            user("알림", origin={"kind": "task-notification"}),
            user("제안한 문장", origin={"kind": "human"}, promptSource="suggestion_accepted"),
            user("Base directory for this skill: /x\n완료 기준"),
            user("Stop hook feedback: 완료 기준 미달"),
            user("<system-reminder>완료 기준</system-reminder>"),
            user("# /loop — schedule a recurring prompt"),
            user([{"type": "tool_result", "content": "완료 기준"}]),
            {**user("완료 기준을 지켜줘"), "type": "api-request-blob", "hash": "x"},
        ):
            self.assertEqual(human_text.classify(e)[1], "", e)

    def test_reminder_is_stripped_but_words_stay(self):
        said = human_text.classify(user("고쳐줘<system-reminder>완료 기준</system-reminder>"))[1]
        self.assertEqual(said, "고쳐줘")

    def test_slash_command_keeps_typed_words(self):
        raw = "<command-message>goal</command-message><command-name>/goal</command-name><command-args>빈칸 0개면 끝</command-args>"
        self.assertEqual(human_text.classify(user(raw))[1], "/goal 빈칸 0개면 끝")

    def test_card_answer_counts_only_typed_words(self):
        def card(answer, **extra):
            return user([{"type": "tool_result", "content": "Your questions have been answered"}], toolUseResult={
                "questions": [{"question": "끝은?", "options": [{"label": "10곳 다 차면 끝 (추천)"}, {"label": "초안까지"}]}],
                "answers": {"끝은?": answer}, **extra})
        self.assertEqual(human_text.classify(card("10곳 다 차면 끝 (추천)"))[1], "")
        self.assertEqual(human_text.classify(card("10곳 다 차면 끝 (추천), 초안까지"))[1], "")
        self.assertEqual(human_text.classify(card("12곳까지만 봐줘")), ("human", "12곳까지만 봐줘"))
        self.assertEqual(human_text.classify(card("초안까지", annotations={"끝은?": {"notes": "보내지는 마"}}))[1], "보내지는 마")

    def test_words_from_other_agents_are_not_human(self):
        note = 'Agent 0cfa97d8 finished.\n<paseo-message kind="agent-notification" source-agent-id="0cfa97d8" event="finished"/>'
        self.assertEqual(human_text.classify(user(note)), ("auto", ""))
        # 사람이 그 글을 붙여 넣고 말을 보탠 것은 사람 말이다
        self.assertEqual(human_text.classify(user("이거 왜 이래? " + note, origin={"kind": "human"}))[0], "human")

    def test_voice_call_words_lose_the_preamble(self):
        said = "Spoken on a voice call, by a caller who may not know of the latest messages above: 매출 정리해줘"
        self.assertEqual(human_text.classify(user(said, origin={"kind": "human"})), ("human", "매출 정리해줘"))

    def test_midturn_words_are_found(self):
        e = {"type": "attachment", "attachment": {"type": "queued_command", "commandMode": "prompt",
                                                  "origin": {"kind": "human"}, "prompt": "광고는 빼줘"}}
        self.assertEqual(human_text.classify(e), ("human", "광고는 빼줘"))


class Converter(unittest.TestCase):
    def convert(self, entries):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.jsonl"
            p.write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in entries), encoding="utf-8")
            return convert_sessions.convert_session(p)

    def test_midturn_word_is_counted_once(self):
        ts = {"timestamp": "2026-12-01T00:00:00Z"}
        words = "광고 글은 전부 빼고 정리해줘"
        out = self.convert([
            {"type": "attachment", **ts, "attachment": {"type": "queued_command", "commandMode": "prompt",
                                                        "origin": {"kind": "human"}, "prompt": words}},
            user("The user sent a new message while you were working:\n" + words, **ts),
        ])
        self.assertEqual(out["metadata"]["human_turn_count"], 1)

    def test_request_copies_are_not_conversation(self):
        ts = {"timestamp": "2026-12-01T00:00:00Z"}
        blob = {"type": "api-request-blob", "hash": "x", "sessionId": "s"}
        out = self.convert([
            user("표 만들어줘", **ts), {**blob, "message": {"role": "user", "content": "표 만들어줘"}},
            {**blob, "message": {"role": "user", "content": "Tool loaded."}},
        ])
        self.assertEqual([(m["role"], m["content"]) for m in out["messages"]], [("user", "표 만들어줘")])

    def test_program_run_is_marked(self):
        out = self.convert([user("요약해", entrypoint="sdk-cli", timestamp="2026-12-01T00:00:00Z")])
        self.assertTrue(out["metadata"]["automated"])

    def test_desktop_person_is_not_program(self):
        out = self.convert([user("요약해", entrypoint="claude-desktop", timestamp="2026-12-01T00:00:00Z")])
        self.assertFalse(out["metadata"]["automated"])


class CodexConverter(unittest.TestCase):
    def convert(self, blocks, source="cli"):
        def message(texts):
            return {"type": "response_item", "timestamp": "2026-12-01T00:00:00Z", "payload": {
                "type": "message", "role": "user", "content": [{"type": "input_text", "text": t} for t in texts]}}
        rows = [{"type": "session_meta", "payload": {"id": "s", "source": source}}, *map(message, blocks)]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "rollout.jsonl"
            p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
            return convert_codex_rollout.convert_session(p)

    def test_only_typed_words_are_kept(self):
        out = self.convert([
            ["# AGENTS.md instructions\n\n<INSTRUCTIONS>완료 기준</INSTRUCTIONS>", "<environment_context>x</environment_context>"],
            ['<image name=[Image #1] path="/x.png">', "</image>", "이 사진처럼 만들어줘"],
        ])
        self.assertEqual([m["content"] for m in out["messages"]], ["이 사진처럼 만들어줘"])
        self.assertFalse(out["metadata"]["automated"])

    def test_program_runs_are_marked(self):
        for source in ("exec", {"subagent": {"thread_spawn": {}}}):
            self.assertTrue(self.convert([["요약해"]], source)["metadata"]["automated"])


class Incremental(unittest.TestCase):
    """바뀐 대화만 다시 변환하고, 결과 폴더는 프로젝트마다 한 번만 훑는다."""

    def check(self, module, names, row, run):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "src" / "p", Path(d) / "out"
            src.mkdir(parents=True)
            files = [src / f"{n}.jsonl" for n in names]
            for f in files:
                f.write_text(row(f.stem, "표 만들어줘"), encoding="utf-8")
            with mock.patch.object(module, "_existing_outputs", wraps=module._existing_outputs) as scan, \
                    contextlib.redirect_stdout(io.StringIO()):
                counts = [run(src, files, out), run(src, files, out)]
                files[1].write_text(row(files[1].stem, "합계도 넣어줘"), encoding="utf-8")
                later = files[1].stat().st_mtime + 60
                os.utime(files[1], (later, later))
                counts.append(run(src, files, out))
            made = sorted(out.rglob("*.md"))
            self.assertEqual((counts, scan.call_count, len(made)), ([3, 0, 1], 3, 3))
            self.assertEqual(sum("합계도 넣어줘" in m.read_text(encoding="utf-8") for m in made), 1)

    def test_claude_records(self):
        def run(src, files, out):
            with mock.patch.object(convert_sessions, "CLAUDE_PROJECTS_DIR", src.parent):
                return convert_sessions.convert_project("p", out, {}, "p")
        self.check(convert_sessions, ("aaaaaaaa-1", "bbbbbbbb-2", "cccccccc-3"),
                   lambda _, t: json.dumps(user(t, timestamp="2026-12-01T00:00:00Z")), run)

    def test_codex_records(self):
        def row(name, text):
            return "\n".join(json.dumps(r) for r in (
                {"type": "session_meta", "payload": {"id": name, "source": "cli"}},
                {"type": "response_item", "timestamp": "2026-12-01T00:00:00Z", "payload": {
                    "type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}}))
        self.check(convert_codex_rollout, ("019b0000aaaaaaaaaaaa", "019b0000bbbbbbbbbbbb", "019b0000cccccccccccc"), row,
                   lambda src, files, out: convert_codex_rollout.convert_project("p", files, out))


class Level(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def record(self, name, *blocks, at="2026-12-01 09:00"):
        p = Path(self.dir.name) / f"{name}.md"
        p.write_text("---\nschema: 4\n---\n\n" + "\n".join(f"## {r} ({at})\n\n{t}\n" for r, t in blocks),
                     encoding="utf-8")
        return str(p)

    def work(self, i, pairs, **extra):
        path = self.record(i, *[("User", q) for _, q in pairs] or [("User", "해줘")])
        return {"id": i, "sessions": [path], "way": "맞음",
                "evidence": [{"kind": k, "session": path, "quote": q} for k, q in pairs], **extra}

    def test_rules_per_work(self):
        for kinds, want in (
            (set(), 1), ({"context"}, 2), ({"specific_fix"}, 2), ({"check_handed"}, 3),
            ({"done_state"}, 2), ({"done_state", "context"}, 2), ({"done_state", "limit"}, 4),
            ({"done_state", "boundary"}, 4), ({"done_state", "check_handed"}, 4),
            ({"check_handed", "boundary", "limit"}, 3), ({"trigger"}, 2), ({"trigger", "loop_review"}, 5),
        ):
            self.assertEqual(usage_level.work_level(kinds), want, kinds)

    def test_two_works_confirm_and_one_is_seen_once(self):
        out = usage_level.compute({"works": [
            self.work("a", [("context", "사장님이 볼 자료야 하나")]),
            self.work("b", [("context", "사장님이 볼 자료야 둘")]),
            self.work("c", [("done_state", "열두 곳이 다 차면 끝"), ("boundary", "원본은 건드리지 마")]),
        ]})
        self.assertEqual((out["level"], out["seen_once"]["level"], out["provisional"]), (2, 4, False))

    def test_end_and_check_in_one_sentence_are_both_counted(self):
        words = "합계가 원본 엑셀과 같아질 때까지 고쳐줘"
        path = self.record("a", ("User", words))
        out = usage_level.compute({"works": [{"id": "a", "evidence": [
            {"kind": k, "session": path, "quote": words} for k in ("done_state", "check_handed")]}]})
        self.assertEqual((out["works"][0]["level"], out["dropped_evidence"]), (4, []))

    def test_few_works_are_provisional(self):
        two = usage_level.compute({"works": [self.work("a", []), self.work("b", [])]})
        self.assertEqual((two["level"], two["provisional"]), (1, True))

    def test_one_work_shows_what_was_seen_but_no_level(self):
        out = usage_level.compute({"works": [self.work("a", [("check_handed", "엑셀 합계랑 맞춰 봐줘")])]})
        self.assertEqual((out["level"], out["seen_once"]["level"]), (0, 3))

    def test_easy_period_does_not_lower_level_so_far(self):
        works = [self.work("a", []), self.work("b", [])]
        out = usage_level.compute({"works": works, "previous_level": 4})
        self.assertEqual((out["level"], out["so_far"]["level"]), (1, 4))
        seen = usage_level.compute({"works": [*works, self.work("c", [("check_handed", "엑셀 합계랑 맞춰 봐줘")])],
                                    "previous_level": 4})
        self.assertIsNone(seen["seen_once"])  # 이미 해 본 수준은 "한 번 해 봤어요"라고 하지 않는다
        with self.assertRaises(ValueError):
            usage_level.compute({"works": works, "previous_level": 7})

    def test_no_work(self):
        out = usage_level.compute({"works": []})
        self.assertEqual((out["level"], out["name"]), (0, "기록 부족"))

    def test_quote_must_be_human_words(self):
        path = self.record("x", ("User", "응 진행해줘"), ("Assistant", "열두 곳이 다 차면 끝으로 볼게요"),
                           ("Auto", "원본은 건드리지 마세요"))
        ev = [{"kind": "done_state", "session": path, "quote": "열두 곳이 다 차면 끝"},
              {"kind": "boundary", "session": path, "quote": "원본은 건드리지 마"}]
        out = usage_level.compute({"works": [{"id": "x", "evidence": ev}]})
        self.assertEqual((out["works"][0]["level"], len(out["dropped_evidence"])), (1, 2))

    def test_short_but_clear_words_count(self):
        out = usage_level.compute({"works": [
            self.work("a", [("trigger", "6시로 해"), ("boundary", "수정하지마"), ("limit", "3번만")]),
            self.work("b", [("context", "진행해"), ("check_handed", "확인해")])]})
        self.assertEqual([w["shown"] for w in out["works"]], [["boundary", "limit", "trigger"], []])
        self.assertEqual({d["reason"] for d in out["dropped_evidence"]}, {"인용이 너무 짧음"})

    def test_repeated_words_from_continued_talk_count_once(self):
        q = [("check_handed", "엑셀 합계랑 맞춰 봐줘")]
        out = usage_level.compute({"works": [self.work("a", q), self.work("b", q)]})
        self.assertEqual([w["level"] for w in out["works"]], [3, 1])

    def test_same_words_said_again_count_for_each_work(self):
        words = "엑셀 합계랑 맞춰 봐줘"
        paths = [self.record("a", ("User", words)), self.record("b", ("User", words), at="2026-12-02 10:00"),
                 self.record("c", ("User", "이번 주 것부터 " + words))]
        out = usage_level.compute({"works": [
            {"id": p, "evidence": [{"kind": "check_handed", "session": p, "quote": words}]} for p in paths]})
        self.assertEqual([w["level"] for w in out["works"]], [3, 3, 3])

    def test_bonus_needs_a_fitting_job_and_never_moves_the_level(self):
        goal = [("goal_used", "/goal 상품 설명 30개가 다 차면 끝"), ("done_state", "상품 설명 30개가 다 차면 끝")]
        fit = usage_level.compute({"works": [self.work("a", goal), self.work("b", [("trigger", "매주 월요일에 이대로 돌려줘")]),
                                             self.work("c", [("agents_used", "여러 명이 나눠서 찾아줘")])]})
        self.assertEqual((fit["bonus"]["points"], [x["name"] for x in fit["bonus"]["items"]]),
                         (3, ["골", "반복·예약", "여러 에이전트"]))
        self.assertEqual([w["level"] for w in fit["works"]], [2, 2, 1])  # 에이전트를 쓴 것만으로는 수준이 오르지 않는다
        self.assertEqual(fit["works"][0]["shown"], ["done_state"])
        for way in ("과함", "판단 불가"):
            self.assertEqual(usage_level.compute({"works": [self.work("d", goal, way=way)]})["bonus"]["points"], 0)

    def test_goal_by_name_only_or_repeated_gets_no_extra(self):
        name_only = usage_level.compute({"works": [self.work("a", [("goal_used", "골로 해줘")])]})
        self.assertEqual((name_only["bonus"]["points"], name_only["dropped_evidence"]), (0, []))
        twice = [self.work(f"t{i}", [("trigger", f"매주 월요일에 돌려줘 {i}")]) for i in range(3)]
        self.assertEqual(usage_level.compute({"works": twice})["bonus"]["points"], 1)

    def test_simple_work_does_not_lower_level(self):
        hard = [self.work(f"h{i}", [("check_handed", f"엑셀 합계랑 맞춰 봐줘 {i}")]) for i in range(2)]
        easy = [self.work(f"e{i}", []) for i in range(20)]
        self.assertEqual(usage_level.compute({"works": hard + easy})["level"], 3)

    def test_standing_rules_help_only_when_end_is_said(self):
        rules = Path(self.dir.name) / "CLAUDE.md"
        rules.write_text("- 돈이 드는 일은 먼저 물어본다\n- 결과는 원본과 맞춰 본다\n", encoding="utf-8")
        std = [{"kind": "boundary", "file": str(rules), "quote": "돈이 드는 일은 먼저 물어본다"},
               {"kind": "check_handed", "file": str(rules), "quote": "결과는 원본과 맞춰 본다"},
               {"kind": "limit", "file": str(rules), "quote": "세 번 해도 안 되면 멈춘다"}]
        out = usage_level.compute({"standing": std, "works": [
            self.work("a", [("done_state", "열두 곳이 다 차면 끝이야")]), self.work("b", [])]})
        self.assertEqual([w["level"] for w in out["works"]], [4, 1])
        self.assertEqual((sorted(out["standing"]), len(out["dropped_evidence"])), (["boundary", "check_handed"], 1))
        only_check = usage_level.compute({"standing": std[1:2], "works": [
            self.work("c", [("done_state", "열두 곳이 다 차면 끝이야")])]})
        self.assertEqual(only_check["works"][0]["level"], 2)  # 적어 둔 확인 방법만으로는 4수준이 되지 않는다
        with self.assertRaises(ValueError):
            usage_level.compute({"works": [], "standing": [{"kind": "done_state", "quote": "x"}]})

    def test_unknown_names_are_rejected(self):
        for bad in ({"works": [{"id": "a", "evidence": [{"kind": "goal", "quote": "x", "session": "y"}]}]},
                    {"works": [{"id": "a", "way": "좋음"}]}, {}):
            with self.assertRaises(ValueError):
                usage_level.compute(bad)


class Packs(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.conv = Path(self.dir.name) / "conversations"

    def md(self, name, blocks, project="p", schema=convert_sessions.SCHEMA_VERSION, automated="false"):
        path = self.conv / project / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        times = [at for _, at, _ in blocks]
        said = sum(r == "User" for r, _, _ in blocks)
        path.write_text(f"---\nproject: {project}\nstart: {times[0]}\nend: {times[-1]}\nschema: {schema}\n"
                        f"human_turn_count: {said}\norigin_marked: true\nautomated: {automated}\n---\n\n"
                        + "\n".join(f"## {r} ({at})\n\n{t}\n" for r, at, t in blocks), encoding="utf-8")
        return path

    def run_pack(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pack_records.main([*args, "--conversations-dir", str(self.conv),
                                      "--state-file", str(Path(self.dir.name) / "state.json")])
        self.assertEqual(code, 0)
        words = out.getvalue().split()
        got = dict(zip(words[::2], words[1::2]))
        folder = Path(got["DIR"])
        self.addCleanup(lambda: folder.exists() and pack_records.shutil.rmtree(folder))
        return got, folder, "\n".join(p.read_text(encoding="utf-8") for p in sorted(folder.glob("pack-*.txt")))

    def test_only_what_people_said_once_and_masked(self):
        first = [("Assistant", "2026-12-01 09:00", "견적을 볼까요?"), ("User", "2026-12-01 09:01", "사장님이 볼 거야")]
        self.md("a", first)
        self.md("b", [*first, ("User", "2026-12-02 09:00", "010-1234-5678로 보내지는 마. 키는 sk-" + "a1" * 12)])
        self.md("c", [("User", "2026-12-01 09:00", "프로그램이 돌린 것")], automated="true")
        self.md("d", [("User", "2026-12-01 09:00", "옛 형식")], schema=2)
        got, folder, text = self.run_pack("--all")
        self.assertEqual((got["PACKS"], got["RECORDS"], got["SAID"], got["OLD"]), ("1", "2", "2", "1"))
        self.assertEqual(text.count("사장님이 볼 거야"), 1)
        self.assertIn("[가림]로 보내지는 마. 키는 [가림]", text)
        self.assertNotIn("1234", text)
        for word in ("프로그램이 돌린 것", "옛 형식"):
            self.assertNotIn(word, text)
        if os.name != "nt":  # 윈도우에는 이 권한 비트가 없다
            self.assertEqual(folder.stat().st_mode & 0o077, 0)

    def test_mask_works_next_to_korean_and_leaves_plain_words(self):
        for secret in ("01012345678", "+82 10-1234-5678", "a.b@site.co.kr", "ghp_" + "a1" * 12, "f0" * 20, "Ab1" * 13):
            self.assertEqual(pack_records.mask(f"이거{secret}로 해줘"), "이거[가림]로 해줘", secret)
        plain = "2026-12-24 견적 1,200,000원, /goal 상품 30개, 3f2a9c1 커밋, 파일 2026-12-01_a1b2c3d4.md"
        self.assertEqual(pack_records.mask(plain), plain)

    def test_new_takes_only_words_after_last_review(self):
        (Path(self.dir.name) / "state.json").write_text('{"last_analyzed_at": "2026-12-01 12:00"}', encoding="utf-8")
        self.md("a", [("User", "2026-12-01 09:00", "지난번에 본 말"), ("User", "2026-12-02 09:00", "새로 한 말")])
        got, _, text = self.run_pack("--new")
        self.assertEqual(got["SAID"], "1")
        self.assertNotIn("지난번에 본 말", text)

    def test_large_history_is_split_without_losing_words(self):
        for i in range(6):
            self.md(f"s{i}", [("User", f"2026-12-0{i + 1} 09:{m:02d}", f"말{i}-{m} " + "가" * 900) for m in range(30)],
                    project=f"p{i % 2}")
        got, folder, text = self.run_pack("--all")
        sizes = [len(p.read_text(encoding="utf-8")) for p in folder.glob("pack-*.txt")]
        self.assertGreater(len(sizes), 2)
        self.assertLess(max(sizes), pack_records.LIMIT * 1.1)
        self.assertEqual(len(set(re.findall(r"말\d-\d+", text))), 180)

    def test_record_number_works_in_level_input(self):
        self.md("a", [("User", "2026-12-01 09:00", "내가 준 엑셀 합계랑 맞춰 봐줘")])
        _, folder, text = self.run_pack("--all")
        self.assertIn("######## 기록 R001", text)
        out = usage_level.compute({"records": str(folder / "manifest.json"), "works": [{"id": "w", "evidence": [
            {"kind": "check_handed", "session": "R001", "quote": "엑셀 합계랑 맞춰 봐줘"}]}]})
        self.assertEqual((out["works"][0]["level"], out["dropped_evidence"]), (3, []))

    def test_clean_removes_only_its_own_folder(self):
        self.md("a", [("User", "2026-12-01 09:00", "안녕하세요 반가워요")])
        _, folder, _ = self.run_pack("--all")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(pack_records.main(["--clean", self.dir.name]), 2)
            self.assertEqual(pack_records.main(["--clean", str(folder)]), 0)
        self.assertTrue(self.conv.exists())
        self.assertFalse(folder.exists())


class PrivateFolders(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.base = Path(self.dir.name)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.base), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              capture_output=True, text=True, check=True).stdout

    def write(self, rel, text="x"):
        p = self.base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_moved_conversations_stay_out_of_git(self):
        self.git("init", "-q")
        self.write(".gitignore", "40-conversations/*\n90-exports/*")
        for rel in ("40-conversations/p/a.md", "90-exports/r.md", "30-growth-log/TIMELINE.md", "10-scripts/project_names.json"):
            self.write(rel)
        self.assertEqual(ensure_workspace.ensure(self.base)["status"], "v1_migrated")
        self.assertTrue((self.base / "conversations/p/a.md").exists())
        seen = self.git("status", "--porcelain", "-uall")
        for d in ensure_workspace.PRIVATE_DIRS:
            self.assertNotIn(f"?? {d}/", seen)
        before = (self.base / ".gitignore").read_text(encoding="utf-8")
        self.assertTrue(before.startswith("40-conversations/*\n90-exports/*\n"))
        ensure_workspace.ensure(self.base)
        self.assertEqual((self.base / ".gitignore").read_text(encoding="utf-8"), before)  # 두 번 넣지 않는다

    def test_folders_already_kept_in_git_are_left_alone(self):
        self.git("init", "-q")
        self.write("exports/r.md")
        self.write(".gitignore", "conversations/**/*.md\n!conversations/INDEX.md\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "x")
        out = ensure_workspace.ensure(self.base)
        lines = (self.base / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertEqual(out["git_tracked"], ["exports"])
        self.assertNotIn("exports/", lines)
        self.assertEqual(lines[:2], ["conversations/**/*.md", "!conversations/INDEX.md"])

    def test_tracked_conversations_are_reported(self):
        self.git("init", "-q")
        self.write("conversations/p/a.md")
        self.git("add", "-A")
        self.git("commit", "-qm", "x")
        self.assertEqual(ensure_workspace.ensure(self.base)["git_tracked"], ["conversations"])
        self.assertTrue((self.base / "conversations/p/a.md").exists())


class Documents(unittest.TestCase):
    def test_levels_doc_matches_script(self):
        text = (COMMON / "levels.md").read_text(encoding="utf-8")
        for name in list(usage_level.BONUS_KINDS) + list(usage_level.BONUS.values()) + list(usage_level.KINDS) + list(usage_level.NAMES.values()) + list(usage_level.WAYS):
            self.assertIn(name, text)

    def test_update_check(self):
        since = check_updates.verified_version(COMMON / "feature-map.md")
        self.assertTrue(re.fullmatch(r"\d+\.\d+\.\d+", since))
        log = "# Changelog\n\n## 9.0.0\n\n- Changed `/goal` to do more\n- Fixed `/goal` crash\n- Added a color\n\n## 1.0.0\n\n- Added `/goal`\n"
        self.assertEqual([e["version"] for e in check_updates.new_entries(log, since)], ["9.0.0"])

    def test_old_rubric_is_gone(self):
        old = re.compile(r"DECOMP|Fit Score|fit_score|weights\.md|growth-metrics|80%의 벽")
        hits = [str(p.relative_to(ROOT)) for p in [*ROOT.rglob("*.md"), *ROOT.rglob("*.json")]
                if p.name != "CHANGELOG.md" and old.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(hits, [])

    def test_old_folder_rules_are_backed_up_and_replaced(self):
        with tempfile.TemporaryDirectory() as d:
            base, rules = Path(d), Path(d) / "CLAUDE.md"
            old = "## 6축 기술 차원\n| DECOMP | 작업 분해 |\n내가 적은 메모\n"
            rules.write_text(old, encoding="utf-8")
            self.assertTrue(ensure_workspace.ensure(base)["rules_old"])
            self.assertEqual(rules.read_text(encoding="utf-8"), old)
            self.assertFalse(ensure_workspace.ensure(base, refresh=True)["rules_old"])
            self.assertEqual((base / "CLAUDE.md.bak").read_text(encoding="utf-8"), old)
            ensure_workspace.ensure(base, refresh=True)
            self.assertFalse((base / "CLAUDE.md.bak2").exists())


if __name__ == "__main__":
    unittest.main()
