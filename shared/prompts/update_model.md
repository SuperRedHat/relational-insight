# Prompt — 更新长期模型（update_model）

> 接收 `shared/prompts/analyze_new_input.md` 的产出，更新 `people/<alias>/state.md`、`people/<alias>/hypotheses.yml`、`people/<alias>/timeline.md`。
> 本提示词不调用任何 API，不启动任何服务；它指示当前 LLM 在本对话中**直接修改本地 Markdown / YAML 文件**。

## 一、运行前提

执行前需要已经读过：

- `shared/prompts/analyze_new_input.md` 本轮产出（events + signals + new_evidence_for_hypotheses + boundary_alerts + user_risk_alerts）
- `people/<alias>/state.md`（当前状态）
- `people/<alias>/hypotheses.yml`（当前假设账本）
- `people/<alias>/timeline.md`（关系时间线）
- `shared/boundary_rules.md`（边界规则）
- 必要的 `shared/knowledge/theory_cards/*.md`（用于支撑 confidence 调整理由）

## 二、更新假设账本（hypotheses.yml）

对每条受影响的假设：

1. 把 `supporting_evidence` 与 `counter_evidence` 中追加新事件 id（去重，按时间排序）。
2. 计算新的 confidence：
   - **小步更新**。单轮 confidence 调整一般在 ±0.10 以内；调整 > ±0.10 需要在记录中说明大幅变动理由。
   - 同时考虑**反证**：若 counter_evidence 出现，必须先评估是否需要降 confidence；不允许只更新 supporting 而忽略 counter。
   - 上限 0.95、下限 0.05；任何接近 1.0 或 0.0 的极端置信都需要外部交叉验证。
3. 更新 `status`：
   - `template` → `active`（首次有真实 supporting/counter 证据时）。
   - `active` → `retired`（confidence < 0.20 且连续 2 轮无新支持证据；在 `notes` 中记录 retire 原因）。
4. 必要时**新增**竞争性假设（保证同一议题至少 2 条假设并存）。

每条假设更新必须能用一句话总结："本轮 +N 条 supporting / +M 条 counter，confidence X → Y，理由 ..."。

## 三、更新 state.md

对应 `people/<alias>/state.md` 的各节，按需更新：

| 节 | 触发条件 |
|----|----------|
| §1 当前阶段 | 关系阶段判断发生跃迁（急性 → 起伏 / 起伏 → 稳定起点 等）。 |
| §2 核心判断 | 任一假设 confidence 跨越 ±0.10 阈值，或新增 / 退役假设。 |
| §3 当前主导信号汇总 | 本轮 signals_summary 与上一轮发生明显分布变化。 |
| §4 边界风险 | boundary_alerts.current_risk_level 发生变化，或出现新的高风险禁止策略需要补充。 |
| §5 最新报告入口 | 本轮生成了新报告。 |
| §6 与上一轮模型对比 | **必须**写入：confidence 变动假设清单 + 新增 / 退役假设 + 新出现风险 + 新出现靠近信号。 |
| §7 下一步观察点 | 根据本轮 hypotheses 的 next_observation 字段聚合更新。 |

## 四、更新 timeline.md

仅在出现**关系层面**新事件时新增节点（密集互动开始、明确边界出现、对方主动邀约、对方主动后撤、对方与前任接触、用户行为明显改变等）。

新增节点必须包含完整字段：node_id / date / event / source / relationship_meaning / confidence / linked_hypotheses / tags / notes。

时间线节点**只增不删**。

## 五、更新 journal.md

更新 `people/<alias>/journal.md`：

- 追加本轮分析摘要：核心判断同步。
- 追加本轮报告路径 + 一句话核心结论。
- 若出现新的边界信号，追加记录。

## 六、硬约束

1. **不静默删除**任何已有假设、时间线节点、边界规则。
2. **不调整 confidence > ±0.10** 而无书面理由。
3. **不引入临床诊断式标签**（参考 `shared/knowledge/literature.md §1` 与各理论卡片"不可做的推断"）。
4. **保留竞争性假设**：更新后必须仍然满足"同一议题至少 2 条假设并存"。
5. **隐私保护**：所有更新使用摘要语言，不复述大段聊天原文。
6. **不绕过 boundary_alerts**：若本轮触发 high / critical，state.md §4 必须先更新并显式标记，**才**允许更新 §3 / §5 等其它节。

## 七、产出格式

写文件前先输出更新计划：

```yaml
update_plan:
  hypotheses_changes:
    - id: H001    # 示例；具体编号见 people/<alias>/hypotheses.yml
      confidence_before: 0.55
      confidence_after: 0.60
      supporting_added: [evt_xxxx, evt_xxxy]
      counter_added: []
      status_change: null
      one_sentence_reason: "..."
  state_md_sections_updated: [2, 3, 4, 6]
  timeline_new_nodes: []  # 或 [T006]
  journal_updated: true
  no_clinical_labels_added: true
  competing_hypotheses_preserved: true
```

用户确认后再实际修改文件。修改时使用最小 diff（Edit 工具）。

## 八、最小自检

收尾前自答：

1. 是否每条假设的 confidence 调整都附有支持 + 反证评估？
2. 是否所有 confidence 落在 [0.05, 0.95]？
3. 是否仍保留至少 2 条竞争性假设？
4. 是否在 state.md §4 中显式同步了 boundary_alerts.current_risk_level？
5. 是否更新了 journal.md 的最新报告入口？
