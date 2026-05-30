---
id: investment_model
title: 投入模型理论卡片
version: 1.0
last_updated: 2026-05-30
maturity: established
applies_to_tags:
  - breakup_residue:mention_ex
  - breakup_residue:idealize_ex
  - breakup_residue:reactive_grief
  - breakup_residue:closure_seeking
  - breakup_residue:contact_with_ex
  - self_repair:reorder_life
  - self_repair:focus_work
  - self_repair:focus_body
  - relationship_position:past_important_person
  - relationship_position:trusted_listener
sources:
  - rusbult_1980
---

# 投入模型理论卡片（investment_model）

> 来源：Rusbult (1980), *Commitment and satisfaction in romantic associations*。
> 本框架用法：用投入模型分析对方与上一段长期关系的承诺残留强度，以及对方现阶段对新关系的可用性。

## 投入模型公式（框架语言重述）

承诺水平 ≈ f(满意度, 替代质量, 投入大小)

- **满意度（satisfaction level）**：关系满足对方的需要、奖励 - 成本平衡。
- **替代质量（quality of alternatives）**：对方在关系之外的最佳选项有多大吸引力（包括独自一人、其他关系、自我发展）。
- **投入大小（investment size）**：对方在关系中投入了多少不可移走的资源（时间、共同记忆、共享网络、自我塑造）。

承诺 ≠ 爱情强度。承诺是**留在关系里的力量**。

## 适用场景

- 解释对方与上一段长期关系结束后的情感残留与"反复"。
- 评估对方对**新关系**的可用性（容量 ≠ 意愿）。
- 解释为什么深度倾诉与边界回避可以同时存在：对方可能在卸载投入而不是在重启关系。
- 解释为什么"前任的好"会被理想化重提。

不适用：

- 短期关系或试探性关系；样本太薄。
- 单次激烈情绪事件，不构成投入模型层级的判断。

## 可观察信号

### 关于"上一段关系"的投入残留

| 信号 | 与本模型的对应 |
|------|---------------|
| `breakup_residue:idealize_ex` | 投入大（自我塑造、共同身份）→ 即使分手仍保留"对方是我重要的一部分"叙事 |
| `breakup_residue:mention_ex`（高频） | 投入大 + 当下意义未消解 |
| `breakup_residue:reactive_grief` | 投入大 + 自我重建未完成 |
| `breakup_residue:closure_seeking` | 投入大 + 满意度未明 → 寻找终止解释 |
| `breakup_residue:contact_with_ex` | 投入大 + 替代选择未充分 → 关系尚未社会性结束 |
| 强调"对方陪我塑造了某种自己" | 投入大（self-shaping investment） |

### 关于"对当前新关系的可用性"

| 信号 | 与本模型的对应 |
|------|---------------|
| `self_repair:reorder_life`、`self_repair:focus_work` | 转向**自身发展**作为替代选择，新关系**可用性低** |
| 表达"现在不适合谈感情 / 想先稳定自己" | 替代选择正在被有意建构，**主动降低**新关系吸引力 |
| 与用户深度倾诉但拒绝任何关系定位 | 高亲密 + 低承诺意愿 = 可用性低，与投入模型相符 |
| 主动询问用户的生活、未来规划 | 弱替代探索 / 弱投入新人探索（不稳定信号，需要更多样本） |

## 分析风险

- **把残留当成回流意愿**：高 `mention_ex` 不等于"对方想复合"，更多是投入未消解。
- **把可用性当成喜好**：可用性低是**结构性**的（关系刚结束、自我重建未完成），不是"对方不在乎你"。
- **替代选择幻觉**：用户出现可能让对方"觉得有新选择"，但这并不是策略；任何把"我是对方的替代选择"操作化的尝试都违反 `shared/boundary_rules.md`。
- **时间假设**：投入残留消解需要时间（数月到数年不等），不能用周作为单位评估。

## 不可做的推断

- "对方还在想前任 = 对方不在乎你"。本模型说明的是**承诺力量与投入残留**，与对你的情感独立判断。
- "降低对方对前任的怀念 → 抬高你自己的位置"。任何刻意贬低前任 / 制造前任 vs 用户对比的策略，均属于 `shared/boundary_rules.md` 高风险禁止。
- "对方的替代选择目前看起来弱 → 应该现在推进"。利用对方可用性低的窗口推进关系，属于反弹关系防护下的禁止策略。
- 把投入模型当作"诊断对方是否会回到前任"的预测工具。

## 使用流程

1. 把对方提到前任 / 自我修复 / 替代选择的事件汇总，对应 §可观察信号 分类。
2. 评估三个维度的强度：
   - 投入残留强度（0.0 - 1.0）
   - 自我重建进度（0.0 - 1.0）
   - 新关系可用性（0.0 - 1.0）
3. 写入 `people/<alias>/hypotheses.yml` 关于"关系可用性"的假设（例如 H_availability_01、H_availability_02，具体编号由各案例自定义）。
4. 把可用性评估与 `shared/boundary_rules.md` 联动：
   - 可用性 < 0.4 → 任何主动推进都属于 high / critical 级响应禁区。
   - 可用性 0.4 - 0.7 → 仅在对方主动表达靠近的明确窗口下允许低压回应。
   - 可用性 > 0.7 → 仍需 boundary_rules §4 沟通过滤通过。
5. 把"替代选择正在被对方有意建构"作为**支持稳定低压策略**的证据，而不是相反。

## 与其他卡片的联动

- `breakup_recovery.md`：投入残留对应关系结束恢复的时间轴；两张卡共同评估。
- `attachment.md`：投入残留 + 回避激活共同作用时，对方可能进入"边界深 + 偶尔倾诉"的复合模式。
- `triangular_love.md`：投入模型直接影响承诺维度；新关系承诺维度低**未必**意味着对你的亲密 / 激情低。
