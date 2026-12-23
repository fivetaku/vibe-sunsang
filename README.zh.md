[English](README.md) | [한국어](README.ko.md) | 中文 | [日本語](README.ja.md) | [Español](README.es.md)

# vibe-sunsang (바선생)

<p align="center">
  <img src="assets/vibe-sunsang-hero-01.png" alt="vibe-sunsang" width="320">
</p>

> **把你的 Claude Code 对话历史变成成长引擎的 AI 导师智能体。**

vibe-sunsang 会自动收集、转换并分析你与 Claude Code 的每一次对话——让你随着时间推移成为更高效的 AI 协作者。

[快速开始](#快速开始) • [为什么选 vibe-sunsang？](#为什么选-vibe-sunsang) • [工作原理](#工作原理) • [功能模式](#功能模式) • [使用等级](#使用等级) • [环境要求](#环境要求)

---

## 快速开始

### 1. 安装

```
/plugin marketplace add https://github.com/fivetaku/gptaku_plugins.git
/plugin install vibe-sunsang
```

然后**重启 Claude Code**。

### 2. 运行引导流程

在任意项目中：

```
/vibe-sunsang 시작
```

引导流程会：

1. 创建 `~/vibe-sunsang/` 工作区（含 `CLAUDE.md`、`.gitignore` 和 `git init`）
2. 扫描 `~/.claude/projects/` 中的 Claude Code 对话历史
3. 让你为发现的每个项目指定易读的名称
4. 按工作区类型（Builder / Explorer / Designer / Operator）对每个项目分类
5. 首次将所有 JSONL 日志转换为 Markdown
6. 询问是直接进入导师辅导，还是先生成成长报告

### 3. 每周使用

```
/vibe-sunsang 변환      ← convert this week's conversations
/vibe-sunsang 멘토링    ← get coaching on your AI usage patterns
/vibe-sunsang 성장      ← generate a growth report
/vibe-sunsang 지식      ← explore the usage levels and concepts
```

---

## 为什么选 vibe-sunsang？

- **数据早已在你的对话里** —— Claude Code 把每个会话都存为 JSONL。vibe-sunsang 直接读取这些文件，无需额外记录任何东西
- **不只看"做了什么"，更看"怎么做的"** —— 看的不是产出数量，而是你如何与 Claude 合作、把哪些事交给了它
- **按"交出去多少"划分的五个等级** —— 从交代一次、给什么就收什么，到让重复的工作自己运转。没有总分，也没有排名
- **等级高不一定就是正确答案** —— 简单的事简单交代，就是做得好。如果小事用了繁重的方法，它会告诉你更简单的做法
- **跟上现在的 Claude Code** —— 辅导反映 Claude Code 目前推荐的用法，每次生成成长报告时都会检查更新
- **按工作区类型讲解** —— 等级标准对所有人都一样。你在做编码、调研、规划还是自动化，只用来决定讲解哪些反模式和概念
- **纵向追踪** —— 每份成长报告都会更新 `TIMELINE.md`，让你看到跨越数月的进步，而不只是单次会话
- **对非开发者友好** —— 用比喻讲解的平实辅导，没有术语门槛

---

## 工作原理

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

对话数据与插件代码存放在完全独立的目录中，插件更新永远不会触碰你的数据。

---

## 功能模式

### 引导 (`시작`)

创建 `~/vibe-sunsang/` 工作区，映射项目名称，分类工作区类型，并执行首次完整转换。

---

### 转换 (`변환`)

把 Claude Code 的 JSONL 日志转换为按项目组织、易于阅读的 Markdown 文件。

| 命令 | 行为 |
|------|------|
| `/vibe-sunsang 변환` | 增量转换 —— 只处理新会话 |
| `/vibe-sunsang 변환 force` | 完整重新转换 |
| `/vibe-sunsang 변환 <project name>` | 仅转换单个项目 |

每个转换后的文件都带有元数据 frontmatter：日期、token 数、所用模型、调用过的工具。`INDEX.md` 让你一眼掌握全貌。

---

### 导师辅导 (`멘토링`)

四种辅导模式：

| 模式 | 触发语 | 作用 |
|------|--------|------|
| **A —— 请求辅导** | "요청 코칭해줘" | 查看你提过的请求，给出更清楚的说法 |
| **B —— 习惯诊断** | "뭘 잘못하고 있는지" | 从你实际说过的话里找出值得改变的习惯，并告诉你可以换成怎样的做法 |
| **C —— 概念学习** | "이게 뭐야" | 用平实语言讲解你最近会话中出现的概念 |
| **D —— 全面辅导**（默认） | "멘토링해줘" | 整体查看你最近做的事，告诉你使用等级、做得好的地方和接下来可以试的事 |

模式 D 会给出三步行动计划：现在就做的一件事、本周做的一件事、一个月内完成的一件事。如果现在的做法已经适合这件工作，它会告诉你保持这样就好。

辅导结果可保存到 `~/vibe-sunsang/exports/mentor-YYYY-MM-DD.md`。

---

### 成长报告 (`성장`)

把分析委托给专用的 `growth-analyst` 子智能体，保持主上下文轻量。该智能体读取你的会话文件，从你自己说过的话里找出你把什么交给了 Claude，并写出报告。脚本会核对引用的话是否真的出自你，然后计算等级。

**时间范围选项：**

| 范围 | 覆盖 |
|------|------|
| 本周 | 最近 7 天 |
| 最近两周（推荐） | 最近 14 天 |
| 本月 | 最近 30 天 |
| 特定项目 | 项目全部历史 |

**报告内容包括：**

1. 使用等级和加分 —— 可看的工作还不多时，会标注为"暂定"
2. 接下来可以试的事（最多三件）—— 把你说过的话和可以改成的说法并排列出
3. 做得好的选择 —— 简单的事简单交代也算在内
4. 每件工作交出去了什么，以及作为证据的你的原话
5. 与以往用同一标准生成的报告对比
6. 与你的工作相关的 Claude Code 更新（有才列出）
7. 仅凭记录无法知道的事 —— 例如你用眼睛确认过的结果
8. `TIMELINE.md` 自动更新

---

### 知识 (`지식`)

回答关于 vibe-sunsang 框架本身的问题：

| 主题 | 说明 |
|------|------|
| 使用等级 | 五个等级及各自的含义 |
| 目前推荐的用法 | Claude Code 目前推荐的用法，以及什么时候不需要用 |
| 工作区类型 | Builder / Explorer / Designer / Operator 的含义，以及各类型对应的反模式和概念 |
| 反模式 | 按工作区类型校准的、需要警惕的坏习惯 |
| 请求质量 | 如何写出更好的提示词 |

---

## 使用等级

等级只看一个问题：**你能把多少事交给 Claude？**

**1** 直接交代（시키기）· **2** 看过再改（보고 고치기）· **3** 连检查也交出去（확인까지 맡기기）· **4** 整件事交到底（끝까지 맡기기）· **5** 让它自己运转（알아서 돌게 하기）

括号里是报告中实际显示的名称。只有你自己说过的话才算证据。完整标准见 [levels.md](skills/vibe-sunsang-knowledge/references/common/levels.md)（韩语）。

### 等级高不一定就是正确答案

- 等级表示你能做到的范围，并不是说每件事都该按 5 级来做
- 简单的事简单交代，就是做得好，不会因此降低等级
- 仅仅用了 `/goal` 或 `/loop` 之类的功能，等级不会因此上升
- 目标、重复与定时、多个智能体用得合适时，等级旁边会显示加分（最多 +3）。不用也不会扣分

### 跟随目前推荐的用法

辅导反映 Claude Code 目前推荐的用法。这些用法连同最后确认的日期一起收录在 [feature-map.md](skills/vibe-sunsang-knowledge/references/common/feature-map.md)（韩语）中。每次生成成长报告时，都会检查此后是否有更新，并且只告诉你与你的工作相关的部分。如果无法检查，报告会写明所用的是哪一天的说明。

### 工作区类型

Builder（编码）、Explorer（调研与学习）、Designer（规划）、Operator（自动化）不影响等级，只用来决定讲解哪些反模式和概念。

### 局限

- 这套标准用于辅导。目前还没有实验在非开发者身上直接确认过它的效果，请不要用它来评价或比较他人
- 用以前的 7 级标准生成的报告会原样保留，但不会与新等级比较

---

## 推荐例行安排

**每周五（15 分钟）**

```
1. /vibe-sunsang 변환      ← convert this week's sessions
2. 멘토링해줘               ← weekly review
3. Pick one thing to try next week
```

**每月一次（30 分钟）**

```
1. /vibe-sunsang 변환 force  ← full re-convert
2. 성장 리포트 만들어줘        ← monthly growth report
3. Compare with previous reports — trends are shown automatically
```

---

## 文件结构

所有用户数据都存放在 `~/vibe-sunsang/`，插件代码存放在别处。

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

## 环境要求

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python 3.8+

### 对话来源路径

vibe-sunsang 默认从 `~/.claude/projects/` 读取会话。解析顺序：

1. `--projects-dir <path>` 参数（传给 `convert_sessions.py`）
2. 如果设置了 `CLAUDE_CONFIG_DIR` 环境变量，则用 `$CLAUDE_CONFIG_DIR/projects`
3. `~/.claude/projects/`（默认）
4. WSL 回退：`/mnt/c/Users/$USER/.claude/projects`（仅当 1–3 都无法解析时）

跨环境运行（如 WSL ↔ Windows）或 Claude 配置不在 `~/.claude/` 时，请使用 `--projects-dir`：

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py \
  --projects-dir /custom/path/.claude/projects \
  --output-dir "$HOME/vibe-sunsang/conversations"
```

---

## 许可证

MIT

---

<div align="center">

**别再猜怎么提升了。让你自己的对话告诉你答案。**

</div>
