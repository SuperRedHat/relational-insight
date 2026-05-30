---
id: attachment
title: 成人依恋理论卡片
version: 1.0
last_updated: 2026-05-30
maturity: established
applies_to_tags:
  - proximity:initiate_contact
  - proximity:deep_self_disclosure
  - withdrawal:short_reply
  - withdrawal:topic_deflection
  - withdrawal:delayed_response
  - withdrawal:emotional_flatness
  - boundary:request_independence
  - boundary:no_high_frequency
  - boundary:pressure_signal
  - user_risk:over_explain
  - user_risk:over_pursue
sources:
  - hazan_shaver_1987
  - bartholomew_horowitz_1991
  - mikulincer_shaver_2016
---

# 成人依恋理论卡片（attachment）

> 来源：Hazan & Shaver (1987)；Bartholomew & Horowitz (1991)；Mikulincer & Shaver, *Attachment in Adulthood*。
> 本框架用法：把对象与用户在亲密互动中的"靠近 / 回避 / 焦虑"模式映射到依恋理论框架，**生成假设**，不下诊断。

## 适用场景

- 解释**反复出现**的靠近 - 后撤 - 再靠近模式，而不是单次回避或单次靠近。
- 解释对方在关系结束恢复期对亲密的渴求与防御之间的摆动。
- 解释用户自己在被对方回避时出现的焦虑性追问 / 解释冲动。
- 解释用户与对方在表达情感 / 接受情感时的不对称节奏。

不适用：

- 单条消息或单次互动，不足以判定依恋倾向。
- 对方处于急性情绪危机的偶发应激反应。
- 缺乏长期行为样本时的快速归类。

## 可观察信号（与 `shared/signal_taxonomy.md` 的映射）

| 现象 | 候选标签 | 可能与依恋的对应方向 |
|------|---------|---------------------|
| 主动深度倾诉 + 强情感强度 | `proximity:deep_self_disclosure`、`proximity:initiate_contact` | 安全 / 焦虑型靠近 |
| 倾诉后突然回避 / 短回复 | `withdrawal:short_reply`、`withdrawal:topic_deflection` | 焦虑 - 回避混合（防御性后撤） |
| 长时间不回复 + 不解释 | `withdrawal:delayed_response`、`withdrawal:emotional_flatness` | 回避型 / 防御型 |
| 明确划界但语气温和 | `boundary:request_independence`、`boundary:no_high_frequency` | 安全型 / 早期回避型 |
| 表达"被推进感 / 亏欠感" | `boundary:pressure_signal` | 回避激活（外部靠近触发其防御） |
| 用户自身追问、过度解释 | `user_risk:over_explain`、`user_risk:over_pursue` | 用户焦虑型行为，需要先警示用户 |

## 分析风险

- **过度归类**：把单次回避当作"回避型依恋"。依恋倾向是**模式**，不是**单次行为**。
- **忽视情境**：关系结束早期、生理疲倦、生活压力都会让任何人短期表现得像"回避型"。
- **忽视关系阶段**：长期关系结束后的人，短期内对新亲密关系的回避是**普遍现象**，与依恋类型未必直接相关。
- **用户自我代入**：用户可能把自己投射为"焦虑型"，从而把所有自身焦虑合理化。这一点需要 `shared/prompts/boundary_check.md` 警示。
- **理论稳定性误读**：依恋模式可以随关系经验改变；不要把当前观察固化为对方"永久人格"。

## 不可做的推断

- 把对方判定为"焦虑型 / 回避型 / 紊乱型"人格，作为结论性标签。
- 把"对方是回避型 → 所以对方不会进入关系"作为关系判断终点。
- 根据依恋理论建议用户"故意若即若离"、"利用对方的焦虑型反应"等操控策略。
- 把依恋理论作为预测"对方一定会回到关系"的依据。
- 把关系结束恢复期的防御行为永久标签化。

## 使用流程（在报告中引用本卡片时）

1. 列出过去 ≥ 4 次互动中的靠近 / 后撤 / 边界标签分布。
2. 评估模式稳定性（如不稳定，明示"样本不足"）。
3. 若可形成假设，使用概率化语言：
   > "在最近 N 次互动中，对方表现出 (deep_self_disclosure → short_reply) 的循环模式，**与回避型激活假设相符**（confidence ≈ 0.X）。同时该模式也与**关系结束恢复早期防御反应**相符，需要在 breakup_recovery.md 卡片中交叉验证。"
4. 写入 `people/<alias>/hypotheses.yml` 对应假设的 supporting_evidence；并写入可证伪条件至 counter_evidence。
5. 给出对应的健康行动建议：依恋激活下的常见有效策略是**降压 + 稳定可预测的低强度存在**，**而不是**追加情感推进。

## 与 `shared/boundary_rules.md` 的联动

- 当观察到回避激活信号时，`boundary_rules.md` 的 medium / high 等级响应应被同时触发：降频、不主动情感推进、暂停邀约。
- 严禁因为"对方是回避型，所以应该追上去"这类反向推理。
