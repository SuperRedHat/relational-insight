# relational-insight

> An offline, prompt-driven framework for understanding interpersonal dynamics —
> built for **self-insight and healthy communication**, never for manipulation,
> pressure, surveillance, or bypassing someone's boundaries.
>
> 离线、纯提示词驱动的关系心理分析框架 —— 服务于**自我理解与健康沟通**，
> 绝不用于操控、施压、监视或绕过他人的边界。

---

## English

### What it is

relational-insight helps you make sense of a relationship — a crush, a situationship,
an ex, a friendship — using your own chat history and offline observations, with the
discipline of psychology research. Every conclusion is a **hypothesis** with evidence,
counter-evidence, and a confidence level — never a verdict. A non-removable
**boundary guard** sits above every suggestion.

It is **offline and file-based**: no backend, no database, no daemon, no proprietary
tooling. One activation prompt + the files in this repo, run by any file-capable LLM
(Claude Code, Cursor, Codex, or a web chat with file upload).

### Quick start

1. Clone the repo.
2. Paste **`activate.md`** into a file-capable AI.
3. On first run it interviews you — your goal, who's involved, the backstory, any chat
   logs — and builds your first subject under `people/<alias>/`. Missing info is **asked
   for, never invented**.
4. Later, just say: *"here's new chat, update the model"* or *"is now a good time to message?"*

See **`people/_example/`** for a complete worked example.

### Highlights

- **Multi-person.** Each subject is an isolated `people/<alias>/` folder. Real people are
  **git-ignored** — only the synthetic `_example` ships publicly.
- **Shared brain.** Psychology theory cards, signal taxonomy, boundary rules, and prompts
  live once in `shared/` and serve every subject.
- **Prompt-only.** A single activation prompt boots the whole workflow — no CLI, no MCP
  server, no background services.
- **Upgradeable knowledge.** Theory cards carry versioned provenance and cite a growable
  bibliography; upgrade over time without losing your local additions (`knowledge/custom/`).
- **Boundary-first.** `shared/boundary_rules.md` is load-bearing and cannot be bypassed.

### Ethics — please read

This is a **dual-use** tool. It will help you understand someone and respond healthily.
It will **not** help you chase, pressure, surveil, guilt-trip, or bypass anyone's boundary.
If a boundary is set, this framework's job is to help you **respect it and take care of
yourself**. See **`ETHICS.md`**.

### Layout

```text
activate.md            # paste-to-start entry
registry.yml           # index of subjects
shared/                # master_workflow, onboarding, taxonomy, boundary_rules, prompts/, knowledge/
people/<alias>/        # one isolated folder per subject (real ones git-ignored)
tools/                 # optional Python: prepare_context.py, validate_model_files.py
docs/                  # PRD.md, ARCHITECTURE.md
```

### License

Apache-2.0 (see `LICENSE`). Please use it within the bounds described in `ETHICS.md`.

---

## 中文

### 这是什么

relational-insight 帮你基于自己的聊天记录与线下观察，用心理学研究的纪律，理清一段关系
（心动对象 / 暧昧 / 前任 / 朋友）。每个结论都是带证据、反证、置信度的**假设**，而不是定论；
一个不可移除的**边界守卫**凌驾于所有建议之上。

它**离线、纯文件**：无后端、无数据库、无常驻进程、无专有工具。一段激活提示词 + 本仓库文件，
任意能读写文件的 LLM（Claude Code / Cursor / Codex / 能上传文件的网页版）即可运行。

### 快速开始

1. 克隆仓库。
2. 把 **`activate.md`** 整段粘贴给能读写文件的 AI。
3. 首次使用会问询你——目标、涉及的人、来龙去脉、聊天记录——并在 `people/<alias>/`
   建立第一个对象。缺失的信息会**问你，绝不编造**。
4. 之后直接说：*"有新聊天记录，更新模型"* 或 *"现在适合发消息吗？"*

完整范例见 **`people/_example/`**。

### 特性

- **多人物**：每个对象一个隔离的 `people/<alias>/` 目录；真实人物**默认 git-ignore**，
  只有合成的 `_example` 进入公开仓库。
- **共享大脑**：理论卡、信号体系、边界规则、提示词集中在 `shared/`，服务所有对象。
- **纯提示词**：一段激活提示词驱动整个流程，无需 CLI / MCP / 常驻服务。
- **知识可升级**：理论卡带版本与出处、引用可增长的文献库；可持续升级且不覆盖本地自定义。
- **边界优先**：`shared/boundary_rules.md` 是承重的、不可绕过的安全层。

### 伦理 —— 请务必阅读

这是**双刃**工具。它能帮你理解一个人、并健康地回应；它**不会**帮你追逐、施压、监视、
制造愧疚或绕过任何人的边界。对方设了边界，本框架的职责是帮你**尊重它、并照顾好自己**。
详见 **`ETHICS.md`**。

### 许可证

Apache-2.0（见 `LICENSE`）。请在 `ETHICS.md` 描述的范围内使用。
