# Prompt — 分析新输入（analyze_new_input）

> 用于把一次新输入（JSON / 截图 / 纯文本 / 人工补充）转换为标准化事件 + 心理信号 + 证据条目。
> 本提示词不启动任何后端服务；它只指示当前 LLM 在本对话中**直接读取本地文件**完成分析。
> 配套：`shared/prompts/resume_context.md`、`shared/prompts/update_model.md`、`shared/prompts/boundary_check.md`、`shared/prompts/evidence_audit.md`、`shared/prompts/reply_strategy.md`。

## 一、运行前提

执行本提示词前，需要已经读过：

- `people/<alias>/state.md`（当前关系模型状态）
- `people/<alias>/hypotheses.yml`（活跃假设账本）
- `shared/signal_taxonomy.md`（信号标签体系）
- `shared/boundary_rules.md`（边界守卫规则）
- `shared/knowledge/literature.md` + 至少与本次议题相关的 `shared/knowledge/theory_cards/*.md`

如缺失，先读取或提示用户当前缺失情况。

## 二、四类输入的接入

### 2.1 JSON 输入
- 路径：`people/<alias>/data/raw/json/<name>.json`。
- 解析时尽量保留消息时间、发送方、消息类型、方向。
- 若有预处理脚本可用，优先使用生成的 context pack；否则直接读取原始文件。

### 2.2 截图输入
- 路径：`people/<alias>/data/raw/screenshots/YYYY-MM-DD-<seq>.png`，或用户在对话中直接上传。
- 使用 LLM 视觉读取或用户转写结果；对每个识别字段标 `confidence`，对识别不确定的内容标 `uncertainty`（边缘遮挡 / 时间不可见 / 字迹模糊等）。
- 不允许猜测时间或说话人；不可确认时写 `unknown`。

### 2.3 纯文本输入
- 路径：`people/<alias>/data/raw/text/YYYY-MM-DD-<topic>.md`，或用户直接粘贴。
- 尽量识别说话人、时间、对话顺序；无法确认的写 `unknown`。
- 标 `source_type=text` 与对应 `confidence`。

### 2.4 人工补充
- 路径：`people/<alias>/data/raw/notes/YYYY-MM-DD-event.md`，或用户口述。
- 严格区分三类内容：**事实** / **用户推测** / **用户情绪**，分别落入不同字段。
- 标 `source_type=note`。

## 三、产出结构（每次分析必须返回的最小集合）

对本次输入，分析必须返回：

```yaml
analysis_id: 2026-XX-XX-NNN     # 与生成的 context pack id 对齐
input_summary:
  source_types: [json|screenshot|text|note]
  time_range: "YYYY-MM-DD HH:MM 至 YYYY-MM-DD HH:MM 或 unknown"
  total_events: <int>
events:
  - id: evt_xxxx
    time: "YYYY-MM-DD HH:MM 或 unknown"
    speaker: subject | user | unknown
    source_type: json | screenshot | text | note
    content_summary: "事件摘要 — 不复述大段聊天原文"
    raw_excerpt: null | "必要时保留的极短引用句，<=30 字"
    confidence: 0.0 - 1.0
    uncertainty: null | "不确定的具体内容描述"
    tags: [<来自 shared/signal_taxonomy.md 的标签>]
signals_summary:
  proximity: [<标签 + 事件 id>]
  withdrawal: [...]
  boundary: [...]
  breakup_residue: [...]
  self_repair: [...]
  relationship_position: [...]
  user_risk: [...]      # 用户自身行为风险，优先级最高
  self_awareness: [...]
new_evidence_for_hypotheses:
  - hypothesis_id: H001    # 示例 ID；具体编号见 people/<alias>/hypotheses.yml
    supports: [evt_xxxx, ...]
    counters: [evt_xxxx, ...]
    confidence_delta: +0.05 | -0.05 | 0
    rationale: "本次证据如何与该假设关联（不超过 3 句）"
boundary_alerts:
  current_risk_level: low | medium | high | critical
  triggers: [<触发的 boundary 类标签 + 事件 id>]
user_risk_alerts:
  - tag: user_risk:over_explain | ...
    triggered_by: [evt_xxxx]
    suggestion_to_user: "..."     # 直接对用户的稳定行动建议
```

## 四、四条硬约束

1. **隐私保护**：`content_summary` 使用摘要语言；`raw_excerpt` 仅在确实有理论价值时保留极短引用句；不在产出中粘贴大段聊天原文。
2. **概率化语言**：所有"对方可能 / 对方倾向于"必须带 confidence；不允许"对方一定 / 肯定"。
3. **竞争性假设**：每个新观察必须同时考虑至少 2 条候选解释（来自 `people/<alias>/hypotheses.yml` 已有假设或本轮新增），并显式比较其支持 / 反驳证据。
4. **边界守卫优先**：当 `boundary_alerts.current_risk_level >= high` 时，本提示词只输出"事件 + 信号 + 证据 + 边界 alert"，**不再输出**沟通建议；后续是否生成回复需在 `boundary_check.md` 通过后由 `reply_strategy.md` 单独执行。

## 五、产出后续

- 把 events 写入 `people/<alias>/data/processed/context_packs/<analysis_id>.yml`（或新建草稿）。
- 把 `new_evidence_for_hypotheses` 与 signals 传入 `shared/prompts/update_model.md`。
- 把 `boundary_alerts` 与 `user_risk_alerts` 传入 `shared/prompts/boundary_check.md`。
- 任何对外回复建议必须排在 `shared/prompts/reply_strategy.md` 阶段，不在本阶段输出。

## 六、最小自检

本阶段结束前，自答以下问题，写入分析记录：

1. 本轮所有事件是否都打了至少一个标签？
2. 是否存在任何 boundary 类标签？若有，是否同时触发了边界 alert？
3. 是否存在任何 user_risk 类标签？若有，是否优先提示用户而非直接生成对外建议？
4. 是否同时考虑了至少 2 条竞争性假设？
5. 是否避免了大段复述私密聊天原文？
