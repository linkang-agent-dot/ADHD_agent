from pathlib import Path
import re
R=Path(__file__).parent;P=R.parents[1];old=P/'reports/web-runtime-audit/网页vs实机差异_只读盘点.md';s=old.read_text(encoding='utf-8');keep=set(range(1,9))|set(range(13,18));rows=[]
for line in s.splitlines():
 m=re.match(r'\| D(\d+) ',line)
 if m and int(m[1]) in keep:
  if int(m[1])==4:
   line='| D04 补饵礼包 | 顶部＋和缺饵已留在大师内，打开现有50/100饵的简化礼包弹窗；不再误跳每日补给。数据/价签/限购仍未按原生礼包对齐 | 正式礼包筛选当期4903076–4903084范围，UIPackCommonPop多页礼包，按gift实例/配置显示价格、内容和状态 | 当前native.js的baitPacks／supply；master-baitpacks.png、scope-results.json；冻结实机基线FishingGameNavigation.cs:124–145、ActvOnline表:936 | 1–2小时；本次仅纠正活动归属 |'
  if int(m[1])==17:
   line='| D17 大师内日榜／礼包／猪的时间状态 | 日榜仍与总榜同读累计S.score，无活动日模型；猪购买每档永久一次。主界面时间字仍来自既有静态素材，未引入实际时间绑定 | 日榜按活动自然日选榜；礼包按实例结束时间；猪日切与旧客户端版本冲突需核实际包。具体运行日切表现实机未核 | 当前ranking/piggy；master-main.png；冻结基线FishingWeightRank.cs:48–56、90–98、UICombinationPack.cs:130–138；其余同D16 | 时间模型约1–2小时，运行表现另核；不计隐藏活动 |'
  rows.append(line)
assert len(rows)==13
header='| ID／项 | 网页现在是什么 | 实机基线是什么 | 证据 | 改要多久 |\n|---|---|---|---|---|\n'
body='''# 钓鱼大师范围 · 网页 vs 实机差异

用户15:45已收窄为只展示钓鱼大师。**当前差异表只保留大师内13项；鱼币兑换、钓鱼战令、每日补给、钓鱼拼图不再计入本轮待对齐范围。** 源码/素材隐藏保留，并非删除或已经修好这些活动。

大师内世界/每日排行、鱼竿/成就/补饵礼包、额外目标及刷新、鱼篓、图鉴/纪录、储蓄罐和结算均保留。每日排名属于大师内排行，不等于已隐藏的每日补给活动。顶部＋和缺饵原来误跳每日补给，此次已转大师补饵弹窗；没有因此把简化礼包数据宣称为原生对齐。

实机真源仍是指定提交f6c7136e730eebc837eb6152f41d4e798a064cd2的31份代码配置＋4份prefab结构证据，不是他窗脏工作树；完整原路径、物理行号和源指纹见[原始取证JSON](../web-runtime-audit/audit-evidence.json)。当时W行号属于旧审计快照，当前源增加范围开关/补饵函数，不冒称当前行号。当前设备加载包、逐像素画面和未观察的日切表现仍为实机未核。

'''+header+'\n'.join(rows)+'''

## 下一步与估时

先统一额外目标／等级／积分模型，再排行、鱼竿礼包；目标刷新＋排行＋竿包及联合回归仍粗估10–15小时，其他大师内页面按优先级另排，不能把分项共享工时相加。已隐藏四活动不再纳入本窗口收尾工时。旧3–5小时全包估算无效。

保留用户批准的after结算样式与A渔夫猪，当前天气修复/V7d/落板鱼篓均已完成；D15说的是额外结果分支，不推翻普通/传奇/个人NEW已接。D16有版本冲突，先核实际运行包，不擅自退回旧单档或换掉A。钓竿倍率1/1.2/1.6/2、次数1/5/10本来正确；已定稿约0.17秒咬钩→收线短溶解不列缺口。

历史全活动表留档在[此前审计](../web-runtime-audit/网页vs实机差异_只读盘点.md)，仅历史范围，不能把已隐藏四活动又作为当前未完成项。此表为只读盘点，此次没有实施上述13项业务/模板修复。
'''
(R/'大师范围差异.md').write_text(body,encoding='utf-8');(R/'大师范围差异表.md').write_text(header+'\n'.join(rows),encoding='utf-8')
prefix='> **范围已更新：本文件是全活动历史快照。** 用户15:45要求仅展示钓鱼大师，当前有效差异请看[大师内13项](../master-only/大师范围差异.md)；兑换/战令/每日补给/拼图已隐藏，不再作为当前待对齐范围。历史原始证据保留。\n\n'
if prefix not in s:old.write_text(prefix+s,encoding='utf-8')
print('Current audit narrowed to13 Master findings; four other activities archived, not counted as remaining')
