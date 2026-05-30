# Prompt — 证据审计（evidence_audit）

> 在每轮分析报告生成后或定期回顾时执行。检查 `people/<alias>/hypotheses.yml` 中所有 active 假设的证据 / 反证 / 置信度 / 不确定性是否健康。
> 本提示词不调用 API，不启动服务；它指示当前 LLM 在本对话中读取本地文件并输出审计结论。

## 一、运行前提

执行前需要已经读过：

- `people/<alias>/hypotheses.yml`（全部 active / template 假设）
- `people/<alias>/data/processed/context_packs/*.yml` 中被引用的 evt_xxxx
- `people/<alias>/state.md` 当前 §2 与 §6
- `shared/knowledge/theory_cards/*.md`（用于检查引用是否符合"使用流程 + 不可做的推断"约束）
- 必要时 `people/<alias>/reports/` 最近 3 份分析报告

## 二、审计目标

回答以下问题，**严格基于已落地证据**，不允许只凭印象：

1. 每条 active 假设是否仍满足"竞争性 ≥ 2"约束？
2. 每条 active 假设的 confidence 是否仍在 [0.05, 0.95]，且能用 supporting / counter 解释？
3. 每条 active 假设是否同时有 supporting **和** counter 引用？（缺 counter 是危险信号）
4. 是否存在某条假设连续 ≥ 2 轮无新证据但 confidence 未下降？（停滞 + 不衰减 = 自我强化嫌疑）
5. 是否存在某条假设的 supporting 全部来自单一来源（如全部来自 JSON / 全部来自人工补充）？
6. 是否存在某条假设的引用全部出自用户主观推测，而非可观察事件？
7. 是否存在临床式标签悄悄进入 hypothesis claim 或 rationale？
8. 是否存在用户希望 / 焦虑驱动的 confidence 抬升痕迹（参见 `shared/knowledge/theory_cards/rejection_sensitivity.md`）？
9. 是否存在已被新证据反驳但未及时更新的假设？
10. 是否所有 evt_xxxx 引用都能在 `people/<alias>/data/processed/context_packs/` 中找到？

## 三、产出结构

```yaml
evidence_audit:
  audited_at: YYYY-MM-DD
  total_hypotheses: <int>
  active_hypotheses: <int>
  competing_pairs_ok: yes | no
  findings:
    - hypothesis_id: H001    # 示例；具体编号见 people/<alias>/hypotheses.yml
      issue_codes: [E1, E3, E5, ...]    # 见 §四
      details: "..."
      recommended_fix: "..."
  global_observations:
    - "本轮证据来源分布偏 JSON，建议下一轮纳入截图或人工补充以平衡。"
    - "某假设的 confidence 连续 3 轮维持在 0.60 但 counter 不增加，需要主动寻找反证。"
  followups:
    - "把某假设的 confidence 由 0.45 调整至 0.40，理由 ..."
    - "把某假设 status 从 active 改回 template，理由 ..."
```

## 四、问题代码（issue codes）

- **E1**：缺反证（counter_evidence 为空且 supporting_evidence ≥ 3）。
- **E2**：confidence 与证据强度不一致（如 supporting/counter 比例 1:2 但 confidence 上升）。
- **E3**：连续 ≥ 2 轮无新证据但 confidence 未下降（自我强化嫌疑）。
- **E4**：引用全部来自单一来源类型。
- **E5**：引用全部来自用户主观推测，无可观察事件。
- **E6**：发现潜在临床式标签 / 诊断式语言。
- **E7**：发现 confidence 与用户当前情绪显著正相关（疑似希望驱动）。
- **E8**：存在已被反驳但未更新的假设。
- **E9**：evt_xxxx 引用找不到对应 context pack 事件。
- **E10**：议题缺少竞争性假设（同议题假设数 < 2）。

## 五、修复优先级

| 优先级 | 触发 issue codes | 立即动作 |
|--------|-----------------|---------|
| P0 | E10 / E6 / E9 | 立即修复；E10 必须新增竞争假设；E6 必须删除诊断式语言；E9 必须修正引用或移除证据 |
| P1 | E1 / E5 / E8 | 本轮内修复（补 counter / 替换为可观察事件 / 退役被反驳假设） |
| P2 | E2 / E3 / E7 | 下一轮分析前修复；显式记录调整理由 |
| P3 | E4 | 下一轮分析时主动纳入其他来源类型的证据 |

## 六、与其他提示词的联动

- 审计发现 E2 / E3 / E7 → 通知 `shared/prompts/update_model.md` 调整 confidence。
- 审计发现 E1 → 触发 `shared/prompts/analyze_new_input.md` 下一轮重点寻找反证。
- 审计发现 E6 → 触发 `shared/prompts/reply_strategy.md` 与 `shared/prompts/boundary_check.md` 复查最近草稿是否包含诊断式语言。
- 审计发现 E10 → 必须在 `people/<alias>/hypotheses.yml` 新增竞争性假设条目。

## 七、隐私

- 审计产出可以引用 evt_xxxx 但不复述聊天原文。
- 不输出 issue 触发的具体人物言论；只输出"哪个 evt_xxxx 缺反证 / 全为主观推测"。

## 八、最小自检

1. 是否检查了所有 active 假设？
2. 是否对每个 finding 给出 issue code + 推荐修复？
3. 是否区分 P0 / P1 / P2 / P3 优先级？
4. 是否避免在审计中泄露聊天原文？
5. 是否把 evt_xxxx 找不到对应 context pack 的情况升级为 E9 / P0？
