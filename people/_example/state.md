# State — _example

> SYNTHETIC DATA: fictional example for framework demonstration only.
> 当前状态反映 2026-05-20 首轮分析结论。

---

## §1 基本信息

| 字段 | 值 |
|------|----|
| alias | _example |
| status | active |
| relationship_type | dating |
| analysis_goal | 理解最近的降温，健康回应而不施压 |
| boundary_baseline | medium |
| 当前边界风险等级 | **medium** |
| 最近分析日期 | 2026-05-20 |
| 最新报告 | `reports/2026-05-20-analysis.md` |

---

## §2 核心判断（含置信度）

| 判断 | 置信度 | 核心证据 | 主要反证 |
|------|--------|----------|----------|
| 对方约会后回复频率和长度明显下降（可观察事实） | 0.90 | evt_0002, evt_0003, evt_0004, evt_0005 | — |
| 降温原因：轻微情感退缩 / early ambivalence（H001） | 0.40 | evt_0002（约会次日即短回复） | evt_0001（暖约会当晚靠近信号强） |
| 降温原因：情境性忙碌 / 非关系信号（H002） | 0.45 | evt_0004（对方自述"比较忙"） | evt_0002, evt_0003（降温早于自述） |
| 未出现明确边界表达 | 0.85 | 无 boundary 类标签触发 | — |

> 注：H001 与 H002 置信度均较低且相近，当前无充分证据区分。需要更多观察点。

---

## §3 信号汇总表

| 标签 | 出现次数 | 关联事件 | 趋势 |
|------|---------|---------|------|
| `proximity:invite_meet` | 1 | evt_0001 | — |
| `proximity:emotional_responsiveness` | 1 | evt_0001 | — |
| `withdrawal:short_reply` | 3 | evt_0002, evt_0003, evt_0004 | 持续 |
| `withdrawal:decrease_frequency` | 2 | evt_0003, evt_0005 | 持续 |
| `withdrawal:topic_deflection` | 1 | evt_0004 | — |
| `withdrawal:delayed_response` | 1 | evt_0005 | 待观察 |
| `self_repair:focus_work` | 1 | evt_0004 | — |

---

## §4 当前边界风险

**等级：medium**

触发原因：withdrawal 类标签 ≥2 条（符合 `shared/boundary_rules.md` §3 medium 触发条件）。

强制响应：降频 30–50%；不主动发起情感话题；不邀约；观察对方是否主动回暖。

---

## §5 下一步行动建议（低压）

1. 用户在 3–5 天内可发送一条轻松无期待的消息（小事分享），不催问计划。
2. 若对方在 7 天内无主动联系，更新假设权重（H001 上升，H002 下降）。
3. 持续监控 `user_risk:emotion_dependent_on_reply` 是否触发。

---

## §6 模型自审（bound to `shared/boundary_rules.md` §7）

1. 本轮是否出现 boundary 类标签？**否**。
2. 当前风险等级是否需要调整？**medium（已在 §4 标注）**。
3. 本轮回复草稿是否通过 §4 过滤？**是（低压建议，无推进动作）**。
4. user_risk 标签触发？**否**。
5. 是否需触发体面后撤建议？**否（当前无持续明确拒绝）**。
6. confidence 是否被用户焦虑错误拉高？**否（H001/H002 均保持 0.40–0.45）**。
