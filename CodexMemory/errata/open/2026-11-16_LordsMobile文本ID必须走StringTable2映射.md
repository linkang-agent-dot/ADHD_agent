# LordsMobile文本ID必须走StringTable2映射

- 日期：2026-11-16
- 现象：初探FestivalActivity.ActName16157直查StringTable得到天等无关文本
- 根因：把配置引用的TextID误当StringTable内部序号，漏过meta明确的两层解析
- 处理：改读text_by_id_en.csv映射，不把错误标签写入报告
- 状态：已修正
