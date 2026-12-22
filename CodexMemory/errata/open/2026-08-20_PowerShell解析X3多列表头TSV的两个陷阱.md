# PowerShell解析X3多列表头TSV的两个陷阱

- 日期：2026-08-20
- 现象：Skin__Skin.tsv 首次统计返回0行，改后又因空列名无法转 PSCustomObject
- 根因：PowerShell 的 -split 传 limit=-1 会整行不拆；X3 TSV 尾部还有多个空表头，不能把全部表头直接作为对象属性名
- 处理：定位 ID 开头的真实字段行后使用普通 -split 制表符，并只按已核验的有效列索引构造对象；新鲜复跑得到20条主城皮肤
- 状态：已修正

- 再犯 2026-08-27：读取 PiggyBank TSV 时使用 -split tab,-1，整行未拆分并产生批量 Int32 转换错误。

- 再犯 2026-08-31：蒙特卡洛脚本解析ActvMarbleAngle时Group/ID等索引为空并刷出大量InvalidOperation

- 再犯 2026-09-10：解析event_color_guess.tsv时-split传负数上限未拆列，整数转换连续失败
