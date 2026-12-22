from pathlib import Path
import json,subprocess,sys
R=Path(__file__).parent;P=R.parents[1]
s='''# 存钱罐：客户端依据与网页差异

用户最关心的是网页存钱罐能按实机界面还原。当前网页是通用木框、A猪底座＋三条解锁卡，与指定提交prefab的单罐大面板、进度和单个价格按钮不同；不能只改图标就报已对齐。

## 并排图与证据边界

[客户端prefab还原 vs 当前网页](native-vs-web-before.jpg)。左侧是**按prefab布局／原生Sprite还原，并非Unity截图**；右侧是当前网页实际渲染。两者同720×1280画布，左侧用客户端BlackBG的0.74压暗，网页现用0.6＋模糊。没有找到对应钓鱼存钱罐真实入口的已落盘实机截图；当前设备加载版本、动画最终画面和单/三档业务冲突均标**实机未核**。

指定真源：f6c7136e730eebc837eb6152f41d4e798a064cd2。完整prefab和代码只读存为native-UiFishingPiggyBank.txt、native-UIFishPiggyBank.txt；54节点的rect／父链／组件见prefab-nodes.json，21张引用Sprite与冻结Git/LFS内容指纹全部一致，见native-sprites.json。没有修改共享Unity或客户端。

## 差异表

| 项 | 当前网页 | 指定客户端／配置 | 证据 | 处理 |
|---|---|---|---|---|
| 主布局 | 通用木框modal，三条奖励卡；图形和进度挤在一起 | Layout950×1230，Bg900×1080，中央B2Jar500×590；单罐单进度单按钮，不是三行领取列表 | prefab:1584、3156、4650；prefab-nodes.json；web-piggy-before.png | 按源父链/rect还原，业务档位待确认 |
| 底图／标题 | Fishing B2木边装饰，标题“钓鱼存钱罐” | CommonNew/img_cm_bg_tanchu九宫格；NativePopupTitle646×86.13，标题Text_FishingGame_IAP_fishing_piggy_bank_pkg=鱼饵存钱罐 | prefab:3、2249、4744；guid-map.json；Text__Text.tsv:53965 | 使用确证原生背景／标题，不猜样式 |
| 中央罐子图 | A渔夫猪＋正式底座，但显示很小 | 冻结prefab B2Jar指向FishingX3Refresh20261019/chests/piggy-jar.png，是蓝绿玻璃罐 | prefab:3156；guid dd0e51310ebbf2d47961a1ec946fd214；native-sprites-contact.jpg | A渔夫猪为用户已选资产，保留；作为明确的用户批准替换，不冒称冻结prefab本来就是金猪 |
| 描述文案 | “已储存进度0/180”和三条“消耗N饵解锁” | 未满取LC_EVENT_fishing_piggy_bank_desc；满时“存钱罐存满了，快去砸开吧！”；标题对应文本键 | UIFishPiggyBank.cs:95–97；Text__Text.tsv:53948、53953、53965 | 取现役文本键；未满文字如何适配新消耗饵规则与三档仍待业务基准 |
| 进度 | S.spent直接显示至180，无原生滑条 | mProgress=Clamp(piggyProgress,0,target)/target，target=60，Slider0..1；底部Use/Cont1宽820高122 | UIFishPiggyBank.cs:88–94；cfg表:7；prefab:1768、4350附近（准确路径看nodes） | 恢复独立进度条与真实状态；单60/三档门槛冲突不擅选 |
| 购买按钮 | 三行“未解锁／开启存钱罐／已领取”，无售价，点即加129/323/643饵 | 单BtnGold/BtnGray620×160，价格由PackPrice取；full且gift存在且未买才有购买按钮，未满为锁态 | UIFishPiggyBank.cs:28–36、101–106、112–139；prefab:2517、3528 | 价格与已领取不可混同免费领取；网页仅本地模拟，不发起支付 |
| 满罐／已领 | 只改三行按钮文本；无统一状态视觉 | 满罐显示FullEffect及砸罐动画；购买成功关闭；已买不再显示购买／锁态按钮 | UIFishPiggyBank.cs:70–72、98–103、131–139 | 覆盖未满、已满可购、已购重开状态；粒子动态无实机画面则标未核 |
| 档位／内容冲突 | 三档60/120/180，129/323/643饵，永久一次；无钻/VIP内容 | 入口真实走UIFishPiggyBank固定4903076；同提交OrderRule三档4903120/21/22，$19.99/$49.99/$99.99、24h冷却。不能把旧入口和新配置拼成一套已实机核验的规则 | Navigation.cs:149、171–185；UIFishPiggyBank.cs:16、88；Pack表:7144、7158–7160；OrderRule:65–67；business-source.json | 已向leader回报并请求业务基准；不把旧$2.99单档或三档大富翁稿私自认定为当前包 |

## 实机资料检索结果

- 检索KB、D盘录屏和E:/X3FishingIncr_20261110；清单在C/D/E-candidate-files.json。
- 发现E:/X3FishingIncr_20261110/b4/piggy_mock.py：明确通过反射打开UIMonopolyPigBanck，替换钓鱼图片、文案、三档数值后截图；不是钓鱼主入口真实打开链。其目标D:/KB_录屏过程稿/产出-数值设计/X3_11月黑五节日/钓鱼集成实测_20261110/30_存钱罐效果图_档N.png未落盘，不将脚本当成截图已存在。
- 上述录屏目录有主界面、图鉴、排行、成就等截图，没有对应存钱罐截图。其它“挖孔/大富翁存钱罐”图片属于别的活动或设计稿，不冒充本功能实机。
- 当前单/三档的实际入口、当前包的gift实例以及已买日切表现**实机未核**；已报告leader，请其核用户当前希望复刻的画面/规则。

本轮先完成这些可确认的结构／资源证据；下一步在确定业务基准后接网页状态，并录含打开存钱罐的干净连续流程。此前天气修复及只留大师均已完成，不因迟到优先级指令回退。
'''
(R/'差异清单_待基准确认.md').write_text(s,encoding='utf-8');msg='存钱罐第1/2步证据已出：'+str(R/'native-vs-web-before.jpg')+'（左为f6 prefab还原，明确非实机截图；右当前网页）。差异清单 '+str(R/'差异清单_待基准确认.md')+'，54节点/21张Sprite全与冻结提交匹配。核心差异木框三卡vs原生单罐面板/进度/价格按钮。当前没有真实入口存钱罐截图，piggy_mock.py反射三档效果稿目标图未落盘；实际包/单4903076和三档4903120~122的冲突实机未核。已发业务基准确认，继续做共用组件还原；确认前不私改成单档或三档。A猪保留。'
p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','已提交','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr);assert p.returncode==0
