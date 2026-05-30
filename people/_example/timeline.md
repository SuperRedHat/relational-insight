# Timeline — _example

> SYNTHETIC DATA: fictional example for framework demonstration only.
> T-nodes represent synthesized relationship milestones, not real events.

---

## T001 — 初次见面（约 2026-04-05，约 6 周前）

**摘要：** 双方首次约会，气氛良好，有共同话题。

**信号：** 约会后双方均有主动跟进消息，频率正常。

**假设权重：** 暂无——基线期，无充分数据。

---

## T002 — 多次约会阶段（2026-04-05 至 2026-05-13）

**摘要：** 约 6 周内进行了数次约会，整体互动频率稳定，双方均有主动联系。

**信号：** `proximity:initiate_contact`（双向），`proximity:invite_meet`（双向互动）。

**假设权重：** 关系处于自然推进阶段，无退缩信号。

---

## T003 — 暖约会（2026-05-13）

**摘要：** 本轮分析起点。约会气氛温暖，对方（subject）主动提议下次日料、表示帮订座。是迄今为止靠近信号最密集的一次约会。

**信号：** `proximity:invite_meet`（evt_0001），`proximity:emotional_responsiveness`（evt_0001）。

**假设权重：** H001 和 H002 基线均偏低；暖约会本身不支持退缩假设。

---

## T004 — 降温期开始（2026-05-14 至 2026-05-20）

**摘要：** 暖约会后约 1 周内，对方回复频率和长度明显下降。未出现明确边界表达，但后撤信号积累。

**信号：**
- `withdrawal:short_reply`（evt_0002, evt_0003, evt_0004）
- `withdrawal:decrease_frequency`（evt_0003, evt_0005）
- `withdrawal:topic_deflection`（evt_0004）
- `withdrawal:delayed_response`（evt_0005）
- `self_repair:focus_work`（evt_0004，对方自述）

**边界风险：** medium（2 条以上后撤信号，无边界类标签）

**假设权重：**
- H001（轻微情感退缩）: 0.40 — 约会次日即出现短回复使此假设有一定支撑
- H002（情境性忙碌）: 0.45 — 对方自述"比较忙"提供情境解释，但早于自述的降温削弱其说服力

---

*下一个节点将在收到新数据后添加。*
