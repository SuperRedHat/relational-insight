# Resume Context Prompt — 新会话恢复后的操作指引

> 文件路径：`shared/prompts/resume_context.md`。
> 在新会话开始、读取 `people/<alias>/journal.md` 完成上下文恢复后，本文作为"接下来如何继续工作"的总操作指引。
> 覆盖四类输入：JSON、截图、纯文本（复制粘贴文本）、人工补充。

## 1. 恢复后应已读入的关键文件

- `people/<alias>/state.md`（当前关系模型状态）
- `people/<alias>/hypotheses.yml`（活跃假设账本）
- `people/<alias>/journal.md`（项目日志与恢复摘要）
- 最近一次 `people/<alias>/reports/YYYY-MM-DD-*.md`（如存在）

如缺失上述任一文件，先告知用户当前状态与缺失情况，再继续。

## 2. 处理四类新输入

### 2.1 结构化数据（JSON / 导出文件）

- 优先放入 `people/<alias>/data/raw/json/<name>.json`。
- 若有预处理工具可用，生成 context pack 后进入标准分析流程；否则让 LLM 直接读取原始文件。

### 2.2 纯文本（复制粘贴文本）

- 放入 `people/<alias>/data/raw/text/YYYY-MM-DD-<topic>.md`，或直接粘贴给 LLM。
- 尽量标注说话人、时间、上下文；无法确认的写 `unknown`。
- 生成事件时附 `source_type=text` 与 `confidence`。

### 2.3 聊天截图

- 放入 `people/<alias>/data/raw/screenshots/YYYY-MM-DD-<seq>.png`，或在对话中直接上传。
- 由 LLM 视觉读取，标注 `confidence` 与 `uncertainty`（边缘遮挡 / 时间不可见 / 字迹模糊等情形必须显式记录）。
- 配套人工说明可放入 `people/<alias>/data/raw/notes/YYYY-MM-DD-screenshot-note.md`。

### 2.4 人工补充（电话 / 见面 / 社交媒体 / 语气 / 用户自己的情绪与行为）

- 放入 `people/<alias>/data/raw/notes/YYYY-MM-DD-event.md`。
- 严格区分三类内容：**事实** / **用户推测** / **用户情绪**。
- 进入与 JSON、文本相同的分析流程；标注 `source_type=note`。

## 3. 标准分析流程

1. 读取新输入（JSON / 文本 / 截图 / 人工补充）。
2. 读取 `people/<alias>/state.md`、`people/<alias>/hypotheses.yml`、`shared/signal_taxonomy.md`、`shared/boundary_rules.md`。
3. 读取 `shared/knowledge/theory_cards/*` 与 `shared/knowledge/literature.md`。
4. 应用 `shared/prompts/analyze_new_input.md` 抽取事件、心理信号、证据。
5. 应用 `shared/prompts/update_model.md` 更新长期假设与状态。
6. 应用 `shared/prompts/boundary_check.md` 审查所有沟通建议是否违反边界守卫。
7. 应用 `shared/prompts/reply_strategy.md` 生成沟通策略与可选回复草稿。
8. 应用 `shared/prompts/evidence_audit.md` 自审证据 / 反证 / 置信度 / 不确定性。
9. 输出 `people/<alias>/reports/YYYY-MM-DD-analysis.md` 与 `people/<alias>/reports/YYYY-MM-DD-strategy.md`（必要时附 `YYYY-MM-DD-diff.md`）。
10. **回写**：更新 `people/<alias>/state.md`、`people/<alias>/hypotheses.yml`，并把最新报告路径与一句话核心结论追加到 `people/<alias>/journal.md`。

## 4. 边界与健康沟通原则（硬约束）

- **边界信号最高权重**。明确边界表达出现 → 立刻提升风险等级、建议降频、减少解释、减少情绪推进。
- 严禁输出操控、施压、制造依赖、绕过拒绝、PUA、利用愧疚感推进的策略。
- 用户自身行为也是模型监控对象：过度解释、过度推进、回复密度过高、情绪索取、把对方当成情绪容器。
- 概率化语言：使用"可能 / 倾向于 / 置信度 0.X"，禁止"对方一定 / 对方肯定"。
- 必须同时给出至少两个竞争性解释，并比较其证据与反证。

## 5. 隐私保护

- 报告与模型文件不大段复述聊天原文；引用仅保留必要短句或摘要。
- 真实人物数据默认 gitignore，仅用于用户自我理解与健康沟通，不用于公开传播。
- 在共享或外发前，主动审查是否包含敏感原文或可识别个人信息。

## 6. 当某项资源缺失时如何回退

| 缺失资源 | 回退方式 |
|---------|---------|
| `people/<alias>/state.md` | 用 journal.md 最后一次摘要临时合成初始状态；提醒用户重建该文件。 |
| `people/<alias>/hypotheses.yml` 为空或只含占位 | 在分析前按初始关系假设框架建立至少四条竞争性假设；提醒用户确认。 |
| 历史报告不存在 | 视为第一次正式分析，生成第一版并写入 reports/。 |
| `shared/prompts/analyze_new_input.md` 等具体提示词缺失 | 直接按各模块职责临时合成提示，并提醒用户补充缺失文件。 |
| 预处理脚本不可用 | 让 LLM 直接读取原始 JSON / 文本 / 截图，跳过预处理。 |

## 7. 触发新一轮分析的最短指令示例

恢复上下文后，用户可以直接说：

- "这是新聊天文本，更新模型。"
- "这些截图是新聊天记录，转上下文包并更新模型。"
- "今天对方来说了 X，请记录并更新模型。"
- "现在适合发消息吗？"
- "把最近三轮报告的边界风险变化整理一下。"

本提示词不要求用户重复项目背景；上下文已通过 `people/<alias>/journal.md` 与 `people/<alias>/state.md` 恢复。
