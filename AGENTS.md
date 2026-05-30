# AGENTS.md —— relational-insight 协作规则

> 给在本仓库工作的 AI / 协作者。本文件**自包含**：不依赖任何机器特定路径、外部插件、MCP server 或专有工作流工具。

## 这是什么

relational-insight 是一个**离线、纯文件驱动**的关系心理分析框架。运行只有一个依赖：一个能读写本仓库文件的 LLM。入口是根目录的 `activate.md`。

## 运行框架（使用者视角）

把 `activate.md` **整段**粘贴给任意能读写文件的 AI 即可启动。

- 首次使用 → 自动走 `shared/onboarding.md`（对话式问询补全，建立第一个对象）。
- 之后每轮 → 走 `shared/master_workflow.md`（摄入→标签→假设→边界→建议→自审→报告→回写）。
- 完整范例见 `people/_example/`。
- 任务/进度日志写在每个对象的 `people/<alias>/journal.md`（**这取代了任何外部任务管理器 / MCP 日志**——框架自身不需要它们）。

## 在本仓库改动时（贡献者视角）

- **隐私是第一约束**：真实人物数据只存在于 `people/<alias>/`（除 `_example` 外全部 `.gitignore`）。提交前务必确认未引入真实姓名 / 真实聊天 / 真实报告。
- **边界守卫不可削弱**：`shared/boundary_rules.md` 是最高优先级安全层；任何改动不得弱化其禁止项，也不得把它变成可绕过。
- **竞争性假设 + 概率化语言**是硬规范，勿改成单一确定结论。
- **去工具自包含**：框架的运行路径**不得**重新引入对外部插件 / MCP server / 多模型协作工具的硬依赖；这类东西只能作为可选增强。
- **知识层纪律**：理论卡只收录已发表文献；对具体某人的观察留在 `people/<alias>/hypotheses.yml`，不写进共享卡。

## 目录速览

- `activate.md` —— 激活入口（粘贴即用）
- `shared/` —— 共享层：`master_workflow.md`、`onboarding.md`、`intake_schema.yml`、`signal_taxonomy.md`、`boundary_rules.md`、`prompts/`、`knowledge/`
- `people/<alias>/` —— 每个对象的隔离档案（真实对象 gitignored；`_example` 为合成示例）
- `tools/` —— 可选 Python：`prepare_context.py`、`validate_model_files.py`
- `docs/` —— `PRD.md`、`ARCHITECTURE.md`

## 验证

```bash
python tools/validate_model_files.py
python -m pytest tests
```

## Commit 规范

Conventional Commits（`type(scope): description`）；每个改动单独 commit。**绝不提交真实人物数据。**
