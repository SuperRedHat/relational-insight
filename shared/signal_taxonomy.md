# 心理信号标签体系（signal taxonomy）

> 本文件定义本框架所有 LLM 分析共用的心理信号标签。
> 每个事件（context pack 中的 `evt_xxxx`）应被打上 0 - N 个标签；标签可用于驱动假设更新与边界守卫。
> 配套：`people/<alias>/hypotheses.yml`、`shared/boundary_rules.md`。

## 标签格式

每个标签使用 `category:subtag` 命名（snake_case）。例如：

- `proximity:initiate_contact`
- `withdrawal:short_reply`
- `boundary:no_high_frequency`

每条事件可同时携带多个标签，例如一句倾诉可能同时是 `proximity:deep_self_disclosure` 与 `breakup_residue:mention_ex`。

> 说话人字段用中性角色枚举 `speaker: subject | user | unknown`——**不要**用 `her` / `him` / `她` / `他` 作为 speaker 值；性别记录在 `people/<alias>/profile.yml` 的显式字段，不写进角色。

## 一、靠近信号（proximity）

对方主动缩短关系距离的行为。

- `proximity:initiate_contact` — 主动发起新对话或重启沉默后的对话。
- `proximity:deep_self_disclosure` — 主动深度倾诉、暴露情绪、谈论敏感经历。
- `proximity:recall_shared_history` — 主动回忆共同经历、错过、误会、过去的好。
- `proximity:express_regret` — 表达遗憾、惋惜、"如果当时…"。
- `proximity:invite_meet` — 主动邀约见面或长通话。
- `proximity:emotional_responsiveness` — 对用户分享给出共情、追问、记得细节。

## 二、后撤信号（withdrawal）

对方拉远关系距离的行为。

- `withdrawal:decrease_frequency` — 回复频率明显降低。
- `withdrawal:short_reply` — 只用单字、表情、"嗯"等极简回复结束话题。
- `withdrawal:topic_deflection` — 把当前话题快速转移到中性领域。
- `withdrawal:past_tense_framing` — 把双方关系用过去式表达（"我们曾经"、"那时候"）。
- `withdrawal:delayed_response` — 长时间不回，恢复后不解释或简短解释。
- `withdrawal:emotional_flatness` — 对用户的情绪表达回应平淡或回避。

## 三、边界信号（boundary）

对方明确划定边界 / 表达压力 / 拒绝某种推进。本类别在 `shared/boundary_rules.md` 中享有最高权重。

- `boundary:request_independence` — 表达需要独处 / 暂时不想说话。
- `boundary:no_high_frequency` — 明确表示不希望高频回复。
- `boundary:not_friend_yet` — 表达"短期不适合做朋友 / 不够纯粹 / 现在不合适"。
- `boundary:no_emotional_wave` — 表达对用户当前没有特别波澜或兴趣。
- `boundary:reject_invite` — 婉拒或明确拒绝邀约、见面、深度互动。
- `boundary:pressure_signal` — 表达压力、亏欠感、被推进感。
- `boundary:request_pause` — 提出阶段性冷却或暂停。
- `boundary:end_contact` — 明确宣告不再主动联系 / 终止关系通道（比 `request_pause` 更具终局性；如"以后我就不联系你了"）。

## 四、前任残留（breakup_residue）

与对方上一段关系相关的残留信号（适用于近期结束过较长期关系的情境）。

- `breakup_residue:mention_ex` — 主动提及前任。
- `breakup_residue:idealize_ex` — 强调前任的好 / 陪伴 / 塑造作用。
- `breakup_residue:reactive_grief` — 出现哀伤、回闪、夜间情绪起伏。
- `breakup_residue:identity_rebuild` — 提及自我重建、生活秩序调整。
- `breakup_residue:contact_with_ex` — 与前任仍有联系或最近联系过。
- `breakup_residue:closure_seeking` — 寻找结束、解释、归因的动作。

## 五、自我修复（self_repair）

对方注重自身恢复与稳定的行为。

- `self_repair:focus_work` — 把注意力转回工作 / 学业 / 项目。
- `self_repair:focus_body` — 健身 / 睡眠 / 饮食调整。
- `self_repair:seek_solitude` — 强调独处 / 安静 / 不想社交。
- `self_repair:reorder_life` — 调整生活秩序、搬家、新作息。
- `self_repair:seek_support` — 寻求朋友 / 家人 / 心理咨询支持。

## 六、关系定位（relationship_position）

对方对用户的角色定位线索（与关系定位假设直接相关，具体假设 ID 见 `people/<alias>/hypotheses.yml`）。

- `relationship_position:past_important_person` — 把用户定位为"过去错过但重要的人"。
- `relationship_position:trusted_listener` — 把用户定位为可深度倾诉的人。
- `relationship_position:ex_compare` — 把用户与前任进行比较。
- `relationship_position:potential_partner` — 把用户表述为潜在恋爱可能性。
- `relationship_position:current_stressor` — 把用户当前互动视作压力来源。
- `relationship_position:friend_or_acquaintance` — 把用户当前定位为朋友 / 过客。

## 七、用户行为风险（user_risk）

模型对用户自身行为模式的监控。这类信号触发后，沟通策略与边界守卫应**先警示用户**，再生成对外回复建议。

- `user_risk:over_explain` — 用户对一条消息进行过度解释。
- `user_risk:over_pursue` — 用户出现快速推进 / 表白冲动 / 强结论。
- `user_risk:high_message_density` — 用户消息频率显著高于对方。
- `user_risk:emotional_extraction` — 用户出现情绪索取 / 期待对方安慰。
- `user_risk:emotion_dependent_on_reply` — 用户情绪明显被对方回复频率绑架。
- `user_risk:treat_other_as_container` — 用户把对方当成情绪容器。

## 八、自我觉察（self_awareness）

对方对自身情绪 / 认知过程的主动觉察与管理。这类信号常与边界信号同现，且**容易被希望驱动地误读**，需谨慎。

- `self_awareness:mis_attribution_risk` — 对方主动指认 / 防御自己可能产生的情绪错觉（如"和你说话会让我产生错觉"、"那些话只是替过去的我说的"）。**正确读法是"对方有自觉地避免任何错觉发展"，不是"对方有感觉但在压抑"。**

## 九、基线 / 中性（baseline）

正常、无明显推进或后撤的互动。显式标注它，是为了让"一切如常"成为可记录的**反证**（例如对"对方在后撤"假设的反证），而不是被默默忽略。

- `baseline:steady_contact` — 回复节奏、长度、温度都处于双方常态范围，无明显升降。
- `baseline:neutral_exchange` — 事务性 / 中性内容往来，不承载明显关系信号。

## 十、标签使用规则

1. 标签由 LLM 在 `shared/prompts/analyze_new_input.md` 阶段为每个事件打上。
2. 同一事件可携带多个标签；多个标签可来自不同 category。
3. 边界类标签（category=boundary）必须被 `boundary_check.md` 提示词强制扫描。
4. 用户行为风险类标签必须先给用户提示，再决定是否调整对外沟通建议。
5. 标签集需要保持稳定。新增标签时：
   - 在本文件追加并附定义。
   - 在 `shared/prompts/analyze_new_input.md` 中同步标签列表。
   - 在 `people/<alias>/state.md` §3 信号汇总表中追加对应行。
   - 在 journal 或 commit message 中记录"新增标签 <name>，原因 <...>"。
