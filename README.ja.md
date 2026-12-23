[English](README.md) | [한국어](README.ko.md) | [中文](README.zh.md) | 日本語 | [Español](README.es.md)

# vibe-sunsang (바선생)

<p align="center">
  <img src="assets/vibe-sunsang-hero-01.png" alt="vibe-sunsang" width="320">
</p>

> **Claude Code の会話履歴を成長エンジンに変える AI メンターエージェント。**

vibe-sunsang は、あなたが Claude Code と交わしたすべての会話を自動で収集・変換・分析します。時間をかけて、より効果的な AI コラボレーターになるために。

[クイックスタート](#クイックスタート) • [なぜ vibe-sunsang？](#なぜ-vibe-sunsang) • [仕組み](#仕組み) • [モード](#モード) • [使い方のレベル](#使い方のレベル) • [動作要件](#動作要件)

---

## クイックスタート

### 1. インストール

```
/plugin marketplace add https://github.com/fivetaku/gptaku_plugins.git
/plugin install vibe-sunsang
```

その後、**Claude Code を再起動**してください。

### 2. オンボーディングを実行

任意のプロジェクトで：

```
/vibe-sunsang 시작
```

オンボーディングが行うこと：

1. `~/vibe-sunsang/` ワークスペースを作成（`CLAUDE.md`、`.gitignore`、`git init` 込み）
2. `~/.claude/projects/` にある Claude Code の会話履歴をスキャン
3. 見つかったプロジェクトに読みやすい名前を付与
4. 各プロジェクトをワークスペースタイプ（Builder / Explorer / Designer / Operator）で分類
5. すべての JSONL ログを初回 Markdown 変換
6. そのままメンタリングに進むか、成長レポートを作るかを選択

### 3. 毎週使う

```
/vibe-sunsang 변환      ← convert this week's conversations
/vibe-sunsang 멘토링    ← get coaching on your AI usage patterns
/vibe-sunsang 성장      ← generate a growth report
/vibe-sunsang 지식      ← explore the usage levels and concepts
```

---

## なぜ vibe-sunsang？

- **データはすでに会話の中にある** —— Claude Code はすべてのセッションを JSONL で保存しています。vibe-sunsang はそのファイルを読むので、新たに記録するものは何もありません
- **「何を作ったか」ではなく「どう作ったか」** —— 成果物の量ではなく、Claude とどう進め、何をどこまで任せたかを見ます
- **何を任せるかで分ける 5 つのレベル** —— 一度頼んで出てきたものをそのまま受け取るところから、繰り返しの仕事が自動で回るようにするところまで。総合点も順位もありません
- **高いレベルがいつも正解とは限らない** —— 簡単な仕事を簡単に頼むのは良い選択です。小さな仕事に重いやり方を使っていたら、もっと簡単な方法を伝えます
- **今の Claude Code に合わせた案内** —— Claude Code が今すすめている使い方を反映し、成長レポートを作るたびにアップデートを確認します
- **ワークスペースタイプに合わせた説明** —— レベルの基準は誰でも同じです。コーディング、リサーチ、企画、自動化のどれをしているかは、どのアンチパターンと概念を説明するかを選ぶためだけに使います
- **縦断トラッキング** —— 成長レポートのたびに `TIMELINE.md` が更新され、単一セッションではなく数か月単位の進歩が見えます
- **非開発者にもやさしい** —— たとえ話を交えた平易な言葉のコーチング。専門用語の壁はありません

---

## 仕組み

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

会話データとプラグインコードは別々のディレクトリに置かれるため、プラグインを更新してもデータには一切触れません。

---

## モード

### オンボード (`시작`)

`~/vibe-sunsang/` ワークスペースをセットアップし、プロジェクト名をマッピングし、ワークスペースタイプを分類し、初回のフル変換を実行します。

---

### 変換 (`변환`)

Claude Code の JSONL ログを、プロジェクトごとに整理された読みやすい Markdown ファイルに変換します。

| コマンド | 動作 |
|---------|------|
| `/vibe-sunsang 변환` | 増分変換 —— 新しいセッションのみ |
| `/vibe-sunsang 변환 force` | フル再変換 |
| `/vibe-sunsang 변환 <project name>` | 単一プロジェクトのみ |

変換された各ファイルにはメタデータの frontmatter が付きます：日付、トークン数、使用モデル、呼び出したツール。`INDEX.md` で全体像を一目で把握できます。

---

### メンター (`멘토링`)

4 つのコーチングモード：

| モード | トリガー | 内容 |
|------|---------|------|
| **A —— リクエストのコーチング** | "요청 코칭해줘" | あなたのリクエストを見て、もっとはっきり伝わる言い方を示す |
| **B —— 習慣の診断** | "뭘 잘못하고 있는지" | 変えると楽になる習慣を実際の発言から見つけ、代わりにどうすればよいかを示す |
| **C —— 概念学習** | "이게 뭐야" | 最近のセッションに登場した概念を平易な言葉で解説 |
| **D —— フルコーチング**（デフォルト） | "멘토링해줘" | 最近の仕事全体を見て、使い方のレベル、良かった点、次に試すことを伝える |

モード D は、3 段階の行動計画を出力します：今すぐやること 1 つ、今週やること 1 つ、1 か月以内にやること 1 つ。今のやり方が仕事に合っていれば、そのままで良いと伝えます。

コーチング結果は `~/vibe-sunsang/exports/mentor-YYYY-MM-DD.md` に保存できます。

---

### 成長レポート (`성장`)

メインコンテキストを軽く保つため、分析を専用の `growth-analyst` サブエージェントに委任します。エージェントはセッションファイルを読み、何を Claude に任せたかをあなた自身の言葉から探してレポートを書きます。引用が本当にあなたの言葉かどうかはスクリプトが照合し、そのうえでレベルを計算します。

**期間オプション：**

| 期間 | 対象 |
|------|------|
| 今週 | 直近 7 日 |
| 直近 2 週間（推奨） | 直近 14 日 |
| 今月 | 直近 30 日 |
| 特定プロジェクト | プロジェクトの全履歴 |

**レポートに含まれるもの：**

1. 使い方のレベルと加点 —— 見られる仕事がまだ少ないときは「暫定」と表示
2. 次に試すこと（最大 3 つ）—— 実際に言った言葉と、こう言い換えられるという例を並べて表示
3. 良かった選択 —— 簡単な仕事を簡単に頼んだことも含む
4. 仕事ごとに何を任せたかと、その証拠になったあなたの言葉
5. 同じ基準で作った過去のレポートとの比較
6. あなたの仕事に関係する Claude Code のアップデート（ある場合のみ）
7. 記録だけではわからなかったこと —— 目で確認した結果など
8. `TIMELINE.md` の自動更新

---

### 知識 (`지식`)

vibe-sunsang のフレームワーク自体に関する質問に答えます：

| トピック | 説明 |
|---------|------|
| 使い方のレベル | 5 つのレベルとそれぞれの意味 |
| 今すすめられている使い方 | Claude Code が今すすめている使い方と、使わなくてよい場合 |
| ワークスペースタイプ | Builder / Explorer / Designer / Operator の意味と、タイプごとに見るアンチパターン・概念 |
| アンチパターン | ワークスペースタイプ別に注意すべき悪い習慣 |
| リクエスト品質 | より良いプロンプトの書き方 |

---

## 使い方のレベル

レベルは 1 つの問いで分けます。**Claude にどこまで任せられるか？**

**1** 頼む（시키기）· **2** 見て直す（보고 고치기）· **3** 確認まで任せる（확인까지 맡기기）· **4** 最後まで任せる（끝까지 맡기기）· **5** 自動で回るようにする（알아서 돌게 하기）

かっこ内は、レポートに実際に表示される名前です。証拠になるのは、あなた自身が言った言葉だけです。詳しい基準は [levels.md](skills/vibe-sunsang-knowledge/references/common/levels.md)（韓国語）にあります。

### 高いレベルがいつも正解とは限らない

- レベルが示すのは、できることの幅です。すべての仕事をレベル 5 でやるべきという意味ではありません
- 簡単な仕事を簡単に頼むのは良い選択で、レベルは下がりません
- `/goal` や `/loop` などの機能を使っただけでは、レベルは上がりません
- ゴール、繰り返し・予約、複数のエージェントを仕事に合わせて使うと、レベルの横に加点が付きます（最大 +3）。使わなくても減点はありません

### 今すすめられている使い方に合わせる

コーチングには、Claude Code が今すすめている使い方を反映しています。その使い方は、最後に確認した日付とともに [feature-map.md](skills/vibe-sunsang-knowledge/references/common/feature-map.md)（韓国語）にまとめてあります。成長レポートを作るたびに、その後のアップデートがないかを確認し、あなたの仕事に関係するものだけを伝えます。確認できなかったときは、いつ時点の案内かをレポートに書きます。

### ワークスペースタイプ

Builder（コーディング）、Explorer（リサーチ・学習）、Designer（企画）、Operator（自動化）は、レベルに影響しません。どのアンチパターンと概念を説明するかを選ぶためだけに使います。

### 限界

- この基準はコーチング用です。非開発者で効果を直接確かめた実験はまだないため、人を評価したり比べたりする目的には使わないでください
- 以前の 7 段階の基準で作ったレポートはそのまま残りますが、新しいレベルとは比較しません

---

## おすすめルーティン

**毎週金曜（15 分）**

```
1. /vibe-sunsang 변환      ← convert this week's sessions
2. 멘토링해줘               ← weekly review
3. Pick one thing to try next week
```

**毎月（30 分）**

```
1. /vibe-sunsang 변환 force  ← full re-convert
2. 성장 리포트 만들어줘        ← monthly growth report
3. Compare with previous reports — trends are shown automatically
```

---

## ファイル構成

ユーザーデータはすべて `~/vibe-sunsang/` に置かれます。プラグインコードは別の場所にあります。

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

## 動作要件

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI
- Python 3.8+

### 会話ソースのパス

デフォルトでは vibe-sunsang は `~/.claude/projects/` からセッションを読み込みます。解決順序：

1. `--projects-dir <path>` フラグ（`convert_sessions.py` に渡す）
2. `CLAUDE_CONFIG_DIR` 環境変数が設定されていれば `$CLAUDE_CONFIG_DIR/projects`
3. `~/.claude/projects/`（デフォルト）
4. WSL フォールバック：`/mnt/c/Users/$USER/.claude/projects`（1–3 で解決しない場合のみ）

クロス環境（WSL ↔ Windows など）で実行する場合や、Claude の設定が `~/.claude/` の外にある場合は `--projects-dir` を使ってください：

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/convert_sessions.py \
  --projects-dir /custom/path/.claude/projects \
  --output-dir "$HOME/vibe-sunsang/conversations"
```

---

## ライセンス

MIT

---

<div align="center">

**どう成長すべきか、もう推測しない。あなた自身の会話が教えてくれる。**

</div>
