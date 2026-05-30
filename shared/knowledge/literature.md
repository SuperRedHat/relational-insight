# 心理学文献基线总览（literature）

> 本框架所采用的心理学理论与研究的引用入口。所有 LLM 分析在引用某一理论前，**必须**先打开对应的 `theory_cards/*.md`，按卡片中的"适用场景 / 可观察信号 / 分析风险 / 不可做的推断"四个维度评估再使用。
> 配套：`shared/signal_taxonomy.md`、`people/<alias>/hypotheses.yml`、`shared/boundary_rules.md`。

## 1. 使用边界（meta-constraint）

- **理论是分析框架，不是临床诊断工具。** 任何理论的应用都需要使用概率化语言（"可能 / 倾向于 / 与 X 模型相符"），不输出诊断式断言。
- **不贴标签**。不把对方贴上"焦虑型依恋人格 / 拒绝敏感型人格 / 边缘型 / 自恋型"等标签。理论给出"信号 - 假设"的桥梁，**不**给出"人格判断"。
- **保留竞争性解释**。同一现象至少由两条不同理论 / 不同假设共同评估，避免单一理论自我强化。
- **理论之间不互斥**。例如依恋理论与投入模型可以同时被引用：前者解释靠近 / 回避机制，后者解释承诺残留。
- **可被证伪**。每次引用理论时，应同时写出"哪些观察会反驳本次应用"，写入对应假设的 `counter_evidence`。

## 2. 理论卡片索引

| 卡片 | 主用途 | 与信号标签的主要映射 |
|------|-------|---------------------|
| [`attachment.md`](theory_cards/attachment.md) | 成人依恋（靠近 / 回避 / 焦虑） | proximity:* 与 withdrawal:* 的解释框架 |
| [`triangular_love.md`](theory_cards/triangular_love.md) | 区分亲密 / 激情 / 承诺三维 | relationship_position:* 的多维评估 |
| [`investment_model.md`](theory_cards/investment_model.md) | 上一段关系的满意度 / 投入 / 替代选择 / 承诺残留 | breakup_residue:* |
| [`intimacy_process.md`](theory_cards/intimacy_process.md) | 自我暴露 - 回应 - 亲密生成 | proximity:deep_self_disclosure / proximity:emotional_responsiveness |
| [`breakup_recovery.md`](theory_cards/breakup_recovery.md) | 关系结束后情绪轨迹 / 反弹风险 | breakup_residue:reactive_grief / self_repair:* |
| [`rejection_sensitivity.md`](theory_cards/rejection_sensitivity.md) | 被拒绝预期 / 风险调节 / 自我保护 | boundary:* / user_risk:* |

## 3. 主要文献来源

引用时使用 `(Author, Year)` 格式。

- **成人依恋**：Hazan & Shaver (1987)；Bartholomew & Horowitz (1991)；Mikulincer & Shaver, *Attachment in Adulthood*。
- **三角爱情**：Sternberg (1986)。
- **投入模型**：Rusbult (1980)。
- **亲密过程**：Reis & Shaver (1988)；Laurenceau, Barrett & Pietromonaco (1998)。
- **亲密生成实验**：Aron, Melinat, Aron, Vallone & Bator (1997)。
- **分手恢复**：Sbarra (2006)；Brumbaugh & Fraley (2015)。
- **拒绝敏感性 / 风险调节**：Downey & Feldman (1996)；Murray, Holmes & Collins (2006)。

## 4. 使用流程

1. LLM 在分析新输入时，先按 `shared/signal_taxonomy.md` 给事件打信号标签。
2. 信号与候选理论卡片之间通过 §2 索引建立映射。
3. 打开对应理论卡，按"适用场景"检查本次场景是否真的落在该理论的应用边界内。
4. 若适用，使用卡片"可观察信号"反向核对证据强度。
5. 检查卡片"分析风险"与"不可做的推断"，排除误用。
6. 把理论应用结果写入 `people/<alias>/hypotheses.yml` 对应假设的 supporting_evidence / counter_evidence；并在 `people/<alias>/reports/YYYY-MM-DD-analysis.md` 中显式引用 `(理论名, 卡片路径)`。
7. 任何一次报告都必须包含至少两张不同卡片的引用（保证多视角评估）。

## 5. 卡片维护

- 卡片需要随着新文献或新观察迭代。
- 修改卡片时，在 journal 或 commit message 中记录"卡片 X，变更原因，引用文献 Y"。
- 卡片之间冲突时，在 commit message 与本文件中追加冲突说明，不删除任一卡片。
