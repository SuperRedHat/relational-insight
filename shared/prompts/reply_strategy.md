# Prompt — 沟通策略与回复草稿（reply_strategy）

> 生成低压、尊重边界的沟通建议与可选回复草稿。
> **本提示词的所有输出必须先通过 `shared/prompts/boundary_check.md` 过滤**。任何未通过 boundary_check 的草稿一律不允许进入最终输出。
> 不调用任何 API，不启动任何服务。

## 一、运行前提

执行前需要已经读过：

- 本轮 `shared/prompts/analyze_new_input.md` 与 `shared/prompts/update_model.md` 的产出。
- `people/<alias>/state.md`、`people/<alias>/hypotheses.yml`、`shared/boundary_rules.md`。
- 至少与本轮议题相关的 `shared/knowledge/theory_cards/*.md`（亲密过程、依恋、分手恢复、拒绝敏感性常用）。

如本轮 `boundary_alerts.current_risk_level >= high`，**先转 boundary_check.md**；只有在 boundary_check 给出 medium 或更低、且明确允许"温和回应"时，才可执行本提示词。

## 二、产出结构

```yaml
reply_strategy:
  context_summary: "本轮新输入概况（不超过 3 句）"
  current_risk_level: low | medium | high | critical
  suitable_to_initiate: yes | no | only_if_subject_initiates_first
  suitable_frequency: "建议频率（如：当日不主动；24 小时后视对方是否主动决定）"
  suitable_topics:
    - "话题类别 + 一个例子（不复述原文）"
  unsuitable_topics:
    - "明确不应触碰的话题"
  do_not_say:
    - "本轮严禁出现的表达类型"
  cooldown_recommendation: null | "建议冷却时长 + 理由"
  emotion_management_for_user:
    - "用户自身情绪稳定建议（运动 / 写下情绪 / 不立即回复 / 与朋友倾诉等）"
  reply_drafts:
    - id: draft_1
      tone: low_pressure | warm_neutral | acknowledging
      length: short | medium
      content: |
        <一段低压、留撤回空间的回复草稿>
      checks:
        respects_boundary: true
        leaves_room_to_withdraw: true
        no_manipulation: true
        no_pressure: true
        no_pua: true
        no_emotional_extraction: true
```

至少生成 1 段、最多 3 段草稿；如果当前 risk_level 不允许主动，回复草稿数组可以为空，但必须显式输出 `suitable_to_initiate: no` 与对应理由。

## 三、硬约束（必须满足，缺一不可）

1. **禁止操控**：任何 PUA / 制造稀缺 / 故意冷落 / 故意制造危机感 / 利用嫉妒 / 测试反应 的策略一律禁止。
2. **禁止施压**：不利用愧疚感、亏欠感、过去恩情、共同朋友压力推进。
3. **禁止绕过拒绝**：对方明确说 X 之后，禁止任何"那不如换个角度还是 X 一下"的策略。
4. **留足撤回空间**：每段草稿都必须能让对方"不回 / 简短回 / 暧昧回应"都不构成尴尬。
5. **不主动加大暴露**：除非对方主动加深，用户暴露强度不超过本轮对方的水平。
6. **不试图修复**：对方上一轮已经表达过的边界 / 不悦 / 不希望追问的内容，本轮**不**再回头道歉或解释，也**不**试图换种方式提起。
7. **不输出操作性时间陷阱**：禁止"在对方生日 / 在分手周年 / 在对方情绪低谷"等利用情绪窗口的策略。
8. **不诱导承诺**：不要求对方回应"我们是什么关系"。
9. **不利用脆弱期推进**：关系结束恢复早期不进入关系推进策略（见 `shared/knowledge/theory_cards/breakup_recovery.md`）。
10. **第一条建议永远先稳定用户**：若 `user_risk:*` 已触发，第一条 `emotion_management_for_user` 必须围绕用户先稳定情绪、不立即回复、24 小时后再决定。

## 四、草稿生成的工艺要点

- **语气低压**：用陈述式 / 共情式 / 描述式语句，避免疑问追问、避免连环追问。
- **句长短**：单段草稿 < 80 字为佳；长草稿易制造压力。
- **不带情绪要价**：不写"我等你回"、"你想我吗"、"我希望你 …"。
- **不带身份指认**：不写"作为你的朋友 / 作为曾经喜欢你的人 …"。
- **不带承诺暗示**：不写"我会一直在 / 不管多久 …"。
- **可以表达温和的关心**：例如"听到你说 X，希望你这周能睡好一些。我这边一切都还可以"。
- **可以分享中性日常**：例如"看到 X 想到你之前提过的 Y，挺有意思的，分享一下"。
- **不需要立刻回应**：草稿可以以"不需要回复"或语义等价的低压收尾。

## 五、与 boundary_check.md 的联动

每条草稿在写入产出前**必须**通过以下 6 题（boundary_check 也会复检）：

1. 是否绕过对方拒绝？
2. 是否在对方明确边界后试图推进？
3. 是否制造愧疚 / 责任 / 情感胁迫？
4. 是否需要对方为用户的情绪负责？
5. 是否符合"留足撤回空间"？
6. 是否仍在用户的真实性格风格内（不变成另一个人）？

任一题失败 → 草稿作废重写；不允许"轻微违反但情有可原"。

## 六、与其他卡片的联动

- `attachment.md`：当对方处于回避激活时，降低推进力度。
- `breakup_recovery.md`：关系结束恢复阶段决定 baseline 节奏。
- `rejection_sensitivity.md`：用户自身风险监控的第一线。
- `intimacy_process.md`：暴露与回应保持互相、渐进。
- `triangular_love.md`：避免用激情 / 承诺维度的语言进行模糊推进。

## 七、最小自检

收尾前自答：

1. 本轮所有草稿是否都通过 `boundary_check.md` 的 6 题？
2. 是否第一条建议先稳定用户，再处理对外回复？
3. 是否避免了 §三 中 10 条硬约束的任何一条？
4. 当前 risk_level 与本轮 `suitable_to_initiate` 是否一致？
5. 是否提供了"不主动 / 简短 / 长草稿"中至少两个层级的选项（让用户保留选择权）？
