# 普通版核对中继续夹带未验证的World和Display_Common等路径

- 日期：2026-10-30
- 现象：只读核对时rg加入不存在的Scripts/World、local.json.temp和Display_Common.asset，真实需要的文件均在其他已定位目录。
- 根因：参考了记忆和概念名推测可选路径，没有先Test-Path或rg --files确认。
- 处理：已改用真实候选MechaComp.Client.cs和全表已有紫背景模板；后续可选路径必须先定位，不把不存在路径当执行失败。
- 状态：已修正

- 再犯 2026-11-02：配置指纹快照正常，但提取gameDB安全字段为空导致保护断言失败

- 再犯 2026-11-09：本次只读追踪猜测ConfigProtos路径、env.json及TableData.py位置，遇不存在报错。
