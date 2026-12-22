# 原SimpleAnimation源码恢复须连同CustomPlayableExtensions

- 日期：2026-11-19
- 现象：原两播放类和对象池已克隆，但独立Unity编译报ResetTime缺失
- 根因：漏带原Assembly-CSharp内CustomPlayableExtensions，而非Unity API移除
- 处理：元数据定位原owner并反编译原类，原ResetTime(float)只转Playable.SetTime(time)，按原源码补齐，不猜替代动作
- 状态：已修正
