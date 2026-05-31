# Architecture — relational-insight

> 通用框架的结构蓝图。PRD 见 `docs/PRD.md`。
> 形态：离线、按需、纯提示词驱动的 Markdown/YAML 知识库 + LLM 工作流。

## 1. 架构定位

- 不启动后端、不依赖数据库、无常驻进程、不封装 LLM API。
- 一段激活提示词 + 仓库文件，由任意可读写文件的 LLM（Claude Code / Cursor / Codex / 网页版上传）驱动。
- 数据以 Markdown/YAML 呈现，可读、可审计、可版本控制。
- **不依赖**任何专有任务管理器或多模型协作工具；它们至多是可选的外部便利层。

## 2. 目录结构

```text
relational-insight/
  activate.md                      # 唯一激活提示词（首次→onboarding / 老用户→resume）
  registry.yml                     # 所有人物索引 + 状态（active/closed/archived）
  README.md  ETHICS.md  LICENSE
  AGENTS.md                        # 自包含、无机器相关路径的协作规则

  shared/                          # 跨人物共享、随仓库开源
    master_workflow.md             # 无工具运行总入口（取代 skills 编排）
    onboarding.md                  # 首次问询协议
    intake_schema.yml              # onboarding 字段清单（必填/选填 + 问法 + 落点）
    signal_taxonomy.md             # 信号标签体系（person-agnostic）
    boundary_rules.md              # 载重式边界守卫
    prompts/
      analyze_new_input.md  update_model.md  reply_strategy.md
      boundary_check.md     evidence_audit.md  resume_context.md
      upgrade_knowledge.md         # 喂新论文→改卡+升版本
    knowledge/
      registry.yml                 # knowledge_base_version + 卡片索引
      references.yml               # 可增长引用库（BibTeX-like），卡按 key 引用
      literature.md
      theory_cards/                # 上游 canonical（带 frontmatter）
        attachment.md  triangular_love.md  investment_model.md
        intimacy_process.md  breakup_recovery.md  rejection_sensitivity.md
      custom/                      # 使用者本地增补；合并时本地优先（gitignore 可选）

  people/                          # 每人一个隔离目录（真实人物默认 gitignore）
    _example/                      # 唯一进开源仓库的合成示例
      profile.yml  state.md  hypotheses.yml  timeline.md  journal.md
      data/raw/{json,text,screenshots,notes}/
      data/processed/{context_packs,indexes}/
      reports/
    A/                             # 迁入的私有真实对象（gitignored）

  tools/
    prepare_context.py             # JSON/文本 → 上下文包（多人物、按需）
    validate_model_files.py        # 遍历 people/* + shared 校验
  tests/
    fixtures/                      # 合成样例
  docs/
    PRD.md  ARCHITECTURE.md  ACCEPTANCE.md
```

privacy 机制单一可靠：`.gitignore` 中 `/people/*` 全忽略，`!/people/_example/` 例外。真实对象（A、B…）全部本地。

## 3. `profile.yml` schema（每人物核心抽象）

```yaml
subject_id: A
alias: "A"                       # 匿名 handle，committed 文件中永不用真名
status: active                   # active | closed | archived
created_at: "2026-05-30"
knowledge_base_version: 3        # 该人物建模所基于的知识库版本

subject:                         # 被分析对象（属性，非角色）
  gender: female                 # female | male | nonbinary | unknown
  orientation: unknown
user:                            # 使用者自己（过去是默认假设，现显式）
  gender: male
relationship_type: ex_romantic   # romantic_interest|dating|ex|friendship|situationship|...
relationship_orientation: hetero # 决定适用哪套动力学/文献
analysis_goal: "理解处境，支持我健康沟通与恢复"   # 必须健康导向
boundary_baseline: medium        # low | medium | high
```

## 4. `registry.yml` schema

```yaml
registry_version: 1
people:
  - alias: _example
    status: active
    relationship_type: dating
    note: "合成示例，供参考与 CI"
  - alias: A
    status: closed
    relationship_type: ex_romantic
```

## 5. 角色 / 属性 / 散文 三层

| 层 | 用什么 | 例 |
|----|--------|-----|
| Schema / 字段名 | 中性角色 | `speaker: subject` / `gender: female` |
| 数据值 | 显式性别取向 | `subject.gender: female` |
| 报告散文 | 真实人称代词 | 报告里写“她…”（从 profile 读到真实性别） |

事件里 `speaker ∈ {subject, user, unknown}`，**不再用 her/him 承担角色**。

## 6. 每人物数据流

```text
raw 输入 (json/text/screenshot/note)
  → prepare_context.py --person <alias>  (或 LLM 直读)
  → people/<alias>/data/processed/context_packs/*.yml
  → analyze_new_input  → signals + evidence
  → update_model       → people/<alias>/{state.md, hypotheses.yml, timeline.md}
  → boundary_check     → 风险等级 / 是否允许对外建议   ← 载重，必过
  → reply_strategy     → 低压建议（仅在 boundary 通过后）
  → evidence_audit     → 证据/反证/置信度自审
  → people/<alias>/reports/YYYY-MM-DD-*.md
  → 回写 journal.md（取代外部任务管理器的日志）
```

假设条目必备 9 字段：`id / claim / confidence / status / supporting_evidence / counter_evidence / risk_if_wrong / next_observation / recommended_action`，任一议题 ≥2 竞争性假设。可选补充字段：`notes`（用于记录退休原因、人工备注等；不在必备 9 字段内，validator 不强制）。

## 7. 知识层升级机制

- 卡片 frontmatter：`id / title / version / last_updated / maturity / applies_to_tags / sources`。
- `knowledge/registry.yml`：`knowledge_base_version` + 卡片索引（id/file/version/maturity）。
- `references.yml`：citation key → 文献条目；卡片 `sources: [key,...]`。
- 上游/本地：`theory_cards/`（升级）与 `custom/`（本地，优先合并）分离。
- 升级路径：① `git pull` + CHANGELOG；② `prompts/upgrade_knowledge.md` 喂论文自动改卡+升版本+记 provenance。
- `profile.knowledge_base_version` 记录每人物建模所基于版本，便于判断是否需按新框架重跑。

## 8. 激活 / onboarding 状态机

```text
activate.md:
  读取 registry.yml / people/
    若为空或无 active 人物  → ONBOARDING
        伦理+隐私开场 → 目标优先(+重定向) → 渐进问询(intake_schema)
        → 缺失标 unknown，不编造 → 回放确认 → 搭建 people/<alias>/ + ≥2 低置信度竞争假设
    否则                    → RESUME（读 profile/state/hypotheses/最近报告，续上）
```

## 9. 无工具运行协议（master_workflow.md）

- 是 skills 编排逻辑的下沉版：声明“读哪些文件→按什么协议→产出写哪里”。
- 不引用任何 skill / MCP / council 命令。
- 多模型仅为可选纯提示词步骤。
- 验收：无插件全新 LLM 会话仅凭仓库即可在 `_example` 跑通完整一轮。

## 10. 边界守卫与隐私（贯穿）

- boundary_check 是数据流中不可绕过的关卡；`risk_level >= high` 时只输出“事件+信号+证据+边界 alert”，不产出对外建议。
- 隐私：报告/模型文件只用 evt/T id 与 ≤30 字短引用；原文仅本地 raw；真实人物目录 gitignored。

## 11. 验证策略

```bash
python tools/validate_model_files.py     # 遍历 people/* + shared 结构与 schema
python -m pytest tests                    # 工具单元测试（合成 fixtures）
```

校验内容：每人物必备文件存在；hypotheses 9 字段且 confidence∈[0,1]；profile/registry schema；knowledge registry 与卡片 frontmatter 一致；报告含必要章节。CI 仅对 `people/_example/` 运行，绝不触碰真实数据。
