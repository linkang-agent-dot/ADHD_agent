# 外显源Unity64位PathID写网页JSON必须用十进制字符串

- 日期：2026-11-17
- 现象：行军动作交付JSON的source_clip_id仍为超过JS安全整数范围的number，网页读入会丢精度
- 根因：Python可精确保留int64，未在网页数据出口转换Unity64位ID类型
- 处理：仅在本子任务生成出口把clip/root PathID写十进制字符串，保留源原件和SHA，严格reload并与原Python整数逐字核对；小于2^32的绑定CRC32仍可保持数值
- 状态：已修正

- 再犯 2026-11-19：主城候选规范首次以Sprite.id建单值映射，1045和1071误报绑定不一致。
