# Master Workflow —— 无工具运行总协议

> 本文件是**在没有任何外部插件 / MCP server / 多模型协作工具的情况下**操作 relational-insight 的唯一真源。
> 任何能读写本仓库文件的 LLM，仅凭本协议 + 仓库文件即可完成完整一轮分析。
> 入口由 `activate.md` 进入；首次使用走 `shared/onboarding.md`，老用户走下方 §1 RESUME。

## 0. 始终遵守的硬约束

- **边界守卫优先且不可绕过**：见 `shared/boundary_rules.md`。任何对外沟通建议必须先过 `shared/prompts/boundary_check.md`；`risk_level >= high` 时只输出"事件+信号+证据+边界 alert"，不产出沟通建议。
- **竞争性假设**：任一议题保留 ≥2 条解释，带证据/反证/置信度；概率化语言，禁止"一定/肯定"。
- **隐私**：模型文件与报告只用 `evt_xxxx` / `T###` id 与 ≤30 字短引用；不复述大段聊天原文；原文仅留本地 `data/raw/`。
- **多人物隔离**：一次只加载**目标对象** `people/<alias>/` + `shared/`，不串其他人的数据。
- **不编造**：缺失信息标 `unknown`，需要时向使用者提问，不脑补。

## 1. RESUME（确定要分析谁，载入上下文）

1. 读 `registry.yml`，确认/询问本次分析哪位 `<alias>`。
2. 读取该对象：`people/<alias>/profile.yml`、`state.md`、`hypotheses.yml`、`timeline.md`、最近的 `reports/`、`journal.md`。
3. 读取共享层：`shared/signal_taxonomy.md`、`shared/boundary_rules.md`、与本轮议题相关的 `shared/knowledge/theory_cards/*`（按卡片 frontmatter 的 `applies_to_tags` 选取）。
4. 一句话向使用者复述当前阶段与最近结论，确认后继续。无新输入则在此停，等使用者指令。

## 2. 摄入新输入（四类）

| 类型 | 放置 | 处理 |
|------|------|------|
| 微信 JSON | `people/<alias>/data/raw/json/` | `tools/prepare_context.py --person <alias> --input <file>` 或直接读 |
| 纯文本 | `people/<alias>/data/raw/text/` 或直接粘贴 | 标说话人/时间，不确定写 `unknown`，`source_type=text` |
| 截图 | `people/<alias>/data/raw/screenshots/` 或对话上传 | LLM 视觉读取，标 `confidence`/`uncertainty` |
| 人工补充（电话/见面/朋友圈/语气/使用者情绪） | `people/<alias>/data/raw/notes/` 或口述 | 严格区分**事实/使用者推测/使用者情绪**，`source_type=note` |

生成/更新 `people/<alias>/data/processed/context_packs/<id>.yml`，事件用 `speaker: subject|user|unknown`。

## 3. 分析循环（每轮新输入执行）

按顺序套用 `shared/prompts/` 下的提示词：

1. **analyze_new_input** → 抽取事件、打信号标签（来自 taxonomy）、列证据。
2. **update_model** → 更新 `hypotheses.yml`（置信度增减带理由）、`state.md`、`timeline.md`；调整 ≤ ±0.10/轮为宜。
3. **boundary_check** → 扫描所有 `boundary:*` 标签，定风险等级；决定是否允许对外建议。**（关卡）**
4. **reply_strategy** → 仅在 boundary 通过后，给低压、尊重边界的建议/可选回复草稿；过 `boundary_rules.md` §4 五问过滤。
5. **evidence_audit** → 自审证据/反证/置信度/不确定性；检查 confidence 是否被希望或焦虑错误拉动。

> 写盘时机（化解 update_model 与本循环的张力）：**交互式**使用时，可在第 2 步后先把"更新计划"念给使用者确认再写；**连续/自动化**运行时，直接写入并在 `journal.md` 记一条变更，让 journal 成为可回溯检查点——不要因为等待确认而停在半途。

## 4. 出报告 + 回写

- 生成 `people/<alias>/reports/YYYY-MM-DD-analysis.md`（必要时再加 `-strategy.md` / `-diff.md`），结构见 `people/_example/reports/` 范例：本轮输入 / 竞争性假设(含置信度) / 关系定位 / 边界与风险 / 证据 / 反证与不确定性 / 建议行动 / 下一步观察点。
- **回写**：更新 `people/<alias>/state.md` 与 `hypotheses.yml`；在 `people/<alias>/journal.md` 追加一条日志（本轮输入摘要、关键置信度变化、风险等级、下一步）。
- 报告末尾完成 `boundary_rules.md` §7 六问自审，否则视为未完成。

## 5. 可选：第二模型求异见（取代多模型工具）

- 这是**可选**纯提示词步骤，不依赖任何工具。
- 若想要外部视角：把本轮的"竞争性假设 + 证据/反证"整理成一段，粘贴给另一个模型，问"哪条更站得住、漏看了什么"，再由你综合。
- 综合仍以边界守卫与证据为准，不因第二意见放松边界。

## 6. 知识升级（按需）

- 有新论文想纳入理论库 → 用 `shared/prompts/upgrade_knowledge.md`：改相应理论卡 + 升 `version` + 记 provenance + 升 `knowledge/registry.yml` 的 `knowledge_base_version`。
- 纪律：知识层只收录已发表文献；对具体某人的观察留在该人 `hypotheses.yml`，不污染共享卡。
