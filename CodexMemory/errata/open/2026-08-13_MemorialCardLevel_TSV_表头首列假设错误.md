# MemorialCardLevel TSV 表头首列假设错误

- 日期：2026-08-13
- 现象：诊断脚本强制找 ID 首列导致 StopIteration
- 根因：未按 X3 多表头规则读取真实首字段，Level 表首列为 Group
- 处理：先打印前几行确认首字段，再按 Group/Level 表头解析；不把诊断后半段失败误判为配置失败
- 状态：已修正

- 再犯 2026-08-28：解析MemorialCardLevel时按ID查字段行触发StopIteration，且首次输出中文未显式UTF-8造成乱码

- 再犯 2026-11-03：误猜PackPrice__PackPrice.tsv文件不存在，随后只认大写ID表头导致StopIteration。

- 再犯 2026-11-04：父分支对照PackPrice时只按ID定位表头，遇到Id导致StopIteration

- 再犯 2026-11-04：只读审查中猜Item__ItemObtain文件名与泛Task表枚举触发StopIteration，未写配置

- 再犯 2026-11-05：读取FlashSale/PackPrice只读冻结表时StopIteration或KeyError ID。

- 再犯 2026-11-05：交付前追加三皮肤出口检查，按Group和ItemID猜头行，StopIteration。

- 再犯 2026-11-24：本地导表报MemorialCardLevel Id需要是Group*1000+Level

- 再犯 2026-11-24：独立机检和part2复核发现两个BP40行ID与Group/Level不匹配
