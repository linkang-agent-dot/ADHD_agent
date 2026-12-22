# 玩法事件sourceCfgId不能用数组序号替代正式行ID

- 日期：2026-11-25
- 现象：抗性平面数组映射时用i+1填Resistance.ID，事件无法跨BOSS稳定回放
- 根因：缺独立抗性schema时自行合成配置身份
- 处理：由根补正式Resistance表及Monster.ResistanceIDs，reader typed查真实行并使用row.ID；不再衍生ID
- 状态：已修正
