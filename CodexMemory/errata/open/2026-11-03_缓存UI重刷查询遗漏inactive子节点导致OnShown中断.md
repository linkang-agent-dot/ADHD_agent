# 缓存UI重刷查询遗漏inactive子节点导致OnShown中断

- 日期：2026-11-03
- 现象：R5主界面初开视频正常但宿主关闭重进持续空白，实际Editor.log显示RefreshSymbols空引用提前中断OnShown
- 根因：首轮图文互斥SetActive关闭备用节点，重进GetComponentInChildren默认不含inactive，返回null；此前仅验证视频源码契约漏查OnShown前置链
- 处理：两处符号图文查询加includeInactive=true，沿真实宿主关闭重进验证视频与符号；保留首帧海报修复，不加延时，不改共享生命周期
- 状态：已修正
