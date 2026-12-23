English | [한국어](README.ko.md) | [中文](README.zh.md) | [日本語](README.ja.md) | [Español](README.es.md)

# vibe-sunsang (바선생)

<p align="center">
  <img src="assets/vibe-sunsang-hero-01.png" alt="vibe-sunsang" width="320">
</p>

> **An AI mentor agent that turns your Claude Code conversation history into a growth engine.**

vibe-sunsang automatically collects, converts, and analyzes every conversation you have with Claude Code — so you can become a more effective AI collaborator over time.

[Quick Start](#quick-start) • [Why vibe-sunsang?](#why-vibe-sunsang) • [How it works](#how-it-works) • [Modes](#modes) • [Usage levels](#usage-levels) • [Requirements](#requirements)

---

## Quick Start

### 1. Install

```
/plugin marketplace add https://github.com/fivetaku/gptaku_plugins.git
/plugin install vibe-sunsang
```

Then **restart Claude Code**.

Codex: `codex plugin marketplace add fivetaku/gptaku_plugins` then `codex plugin add vibe-sunsang@gptaku-plugins`.

### 2. Run onboarding

In any project:

```
/vibe-sunsang 시작
```

Onboarding will:

1. Create `~/vibe-sunsang/` workspace (with `CLAUDE.md`, `.gitignore`, and `git init`)
2. Scan your Claude Code conversation history at `~/.claude/projects/`
3. Let you assign readable names to each discovered project
4. Classify each project by workspace type (Builder / Explorer / Designer / Operator)
5. Convert all JSONL logs to Markdown for the first time
6. Ask whether to jump straight into mentoring or a growth report

### 3. Use it weekly

```
/vibe-sunsang 변환      ← convert this week's conversations
/vibe-sunsang 멘토링    ← get coaching on your AI usage patterns
/vibe-sunsang 성장      ← generate a growth report
/vibe-sunsang 지식      ← explore the usage levels and concepts
```

---

## Why vibe-sunsang?

- **Your conversations already hold the data** — Claude Code stores every session as JSONL. vibe-sunsang reads those files so nothing new needs to be logged
- **Not just "what did I build" — "how did I build it"** — it looks at how you worked with Claude and what you handed over, not how much you produced
- **Five levels, based on what you hand over** — from asking once and taking what comes back, to letting repeat work run on its own. There is no total score and no ranking
- **A higher level isn't always the right answer** — asking simply for a simple task is good work. If a small task got a heavy method, vibe-sunsang points you to a simpler one
- **Keeps up with Claude Code** — coaching reflects how Claude Code recommends working now, and each growth report checks for updates
- **Workspace-type-aware** — the levels are the same for everyone. What you are doing (coding, researching, planning, or automating) only decides which antipatterns and concepts are explained
- **Longitudinal tracking** — each growth report updates `TIMELINE.md` so you can see progress across months, not just a single session
- **Non-developer friendly** — plain-language coaching with analogies, no jargon wall

---

## How it works

```
Claude Code conversation logs (~/.claude/projects/)
                    |
                    | /vibe-sunsang 변환
                    v
     Readable Markdown files (~/vibe-sunsang/conversations/)
                    |
                    | group conversations into pieces of work,
                    | find what you handed over in your own words
                    v
     Mentoring session  ←→  Growth report  ←→  Concept learning
                    |
                    | a script checks the quotes are really yours
                    | and works out the level
                    v
     Usage level: 1 – 5
                    |
                    v
     TIMELINE.md (longitudinal growth tracking)
```

Conversation data and plugin code live in separate directories, so plugin updates never touch your data.

---

## Modes

### Onboard (`시작`)

Sets up the `~/vibe-sunsang/` workspace, maps project names, classifies workspace types, and runs the first full conversion.

---

### Convert (`변환`)

Converts Claude Code JSONL logs to readable Markdown files organized by project.

| Command | Behavior |
|---------|----------|
| `/vibe-sunsang 변환` | Incremental — only new sessions |
| `/vibe-sunsang 변환 force` | Full re-convert |
| `/vibe-sunsang 변환 <project name>` | Single project only |

Each converted file includes metadata frontmatter: date, token counts, model used, and tools called. An `INDEX.md` gives you the full overview at a glance.

---

### Mentor (`멘토링`)

Four coaching modes:

| Mode | Trigger | What it does |
|------|---------|--------------|
| **A — Request coaching** | "요청 코칭해줘" | Looks at your requests and shows clearer ways to say them |
| **B — Habit check** | "뭘 잘못하고 있는지" | Finds habits worth changing, using what you actually said, and shows what to do instead |
| **C — Concept learning** | "이게 뭐야" | Explains concepts from your recent sessions in plain language |
| **D — Full coaching** (default) | "멘토링해줘" | Looks at your recent work as a whole: your usage level, what went well, and what to try next |

Mode D ends with a three-step action plan: one thing to do right now, one this week, one within a month. Where the way you work already suits the task, it tells you to keep going.

Coaching results can be saved to `~/vibe-sunsang/exports/mentor-YYYY-MM-DD.md`.

---

### Growth report (`성장`)

Delegates analysis to a dedicated `growth-analyst` subagent to keep the main context lean. The agent reads your session files, finds what you handed over to Claude in your own words, and writes the report. A script checks that each quote is really something you said, then works out the level.

**Time range options:**

| Range | Coverage |
|-------|----------|
| This week | Last 7 days |
| Last 2 weeks (recommended) | Last 14 days |
| This month | Last 30 days |
| Specific project | Full project history |

**Report includes:**

1. Your usage level, plus any bonus points — marked as tentative when there isn't much work to look at yet
2. Up to three things to try next — what you said, next to how you could say it
3. Good choices — including simple tasks asked simply
4. What you handed over in each piece of work, with your own words as evidence
5. Comparison with earlier reports made with the same criteria
6. Claude Code updates related to your work, if there are any
7. What the records can't show — such as results you checked by eye
8. `TIMELINE.md` auto-update

---

### Knowledge (`지식`)

Answers questions about the vibe-sunsang framework itself:

| Topic | Description |
|-------|-------------|
| Usage levels | The five levels and what each one means |
| Current recommendations | How Claude Code recommends working now, and when a method isn't needed |
| Workspace types | What Builder / Explorer / Designer / Operator mean, and which antipatterns and concepts go with each |
| Antipatterns | Bad habits to watch for, calibrated to your workspace type |
| Request quality | How to write better prompts |

---

## Usage levels

The levels come from one question: **how much of the work can you hand over to Claude?**

**1** Ask (시키기) · **2** Review and fix (보고 고치기) · **3** Hand over the checking (확인까지 맡기기) · **4** Hand over the whole job (끝까지 맡기기) · **5** Let it run on its own (알아서 돌게 하기)

The names in parentheses are the ones you will see in your report. Only what you said yourself counts as evidence. The full criteria are in [levels.md](skills/vibe-sunsang-knowledge/references/common/levels.md) (in Korean).

### A higher level isn't always the right answer

- The level shows the range of what you can do. It does not mean every task should be done at level 5
- Asking simply for a simple task is good work, and it does not lower your level
- Using a feature such as `/goal` or `/loop` does not raise your level by itself
- Goals, repeats and schedules, and multiple agents earn bonus points when they fit the task, shown next to your level (up to +3). Not using them costs you nothing

### Follows current Claude Code guidance

Coaching reflects how Claude Code recommends working now. Those recommendations are collected in [feature-map.md](skills/vibe-sunsang-knowledge/references/common/feature-map.md) (in Korean), along with the date they were last checked. Each growth report checks for updates since then and tells you only about the ones related to your work. If it can't check, the report says which date the guidance is from.

### Workspace types

Builder (coding), Explorer (research and learning), Designer (planning), and Operator (automation) do not change your level. They only decide which antipatterns and concepts are explained.

### Limits

- These criteria are for coaching. No experiment has yet directly confirmed their effect with people who don't code, so don't use them to evaluate or compare people
- Reports made with the older 7-level scale are kept as they are, but their levels are not compared with the new ones

---

## Suggested routine

**Every Friday (15 min)**

```
1. /vibe-sunsang 변환      ← convert this week's sessions
2. 멘토링해줘               ← weekly review
3. Pick one thing to try next week
```

**Monthly (30 min)**

```
1. /vibe-sunsang 변환 force  ← full re-convert
2. 성장 리포트 만들어줘        ← monthly growth report
3. Compare with previous reports — trends are shown automatically
```

---

## File structure

All user data lives in `~/vibe-sunsang/`. Plugin code lives separately.

```
~/vibe-sunsang/
├── CLAUDE.md                 ← workspace description (created by onboarding)
├── .gitignore
├── config/                   ← project name map, workspace type classifications
├── conversations/            ← converted Markdown sessions
│   └── INDEX.md              ← full project index
├── exports/                  ← growth reports, mentor session saves
└── growth-log/
    ├── TIMELINE.md           ← usage level history across all reports
    └── weekly/               ← weekly retrospective notes
```

---

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python 3.8+

### Conversation source path

By default vibe-sunsang reads sessions from `~/.claude/projects/`. The resolution order:

1. `--projects-dir <path>` flag (passed to `convert_sessions.py`)
2. `$CLAUDE_CONFIG_DIR/projects` if `CLAUDE_CONFIG_DIR` env var is set
3. `~/.claude/projects/` (default)
4. WSL fallback: `/mnt/c/Users/$USER/.claude/projects` (only if 1–3 don't resolve)

Use `--projects-dir` when running across environments (e.g., WSL ↔ Windows) or when your Claude config lives outside `~/.claude/`:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py \
  --projects-dir /custom/path/.claude/projects \
  --output-dir "$HOME/vibe-sunsang/conversations"
```

---

## License

MIT

---

<div align="center">

**Stop guessing how to improve. Let your own conversations show you.**

</div>
