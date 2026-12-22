"""记录固定配置预期与人工逐图观察；不操控游戏、不改仓库。"""
from pathlib import Path
import csv, hashlib, json

HERE=Path(__file__).resolve().parent
SHOTS=Path(r'D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\B补图_20261112\shots')
PEER=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\功能总览_20261111\每日充值_宿主实机核对_Codex_20261112.md')
snapshot=json.loads((HERE/'配置与显示预期快照.json').read_text(encoding='utf-8'))
rows=[
 ['入口/宿主','100653→103911；100652→103912，子任务置于累充宿主顶部','图A为航海累充，图B为黑五累充；两页顶部各含两条每日任务','对（这两个宿主）','配置映射与已有UIActvTaskTemplate嵌入代码一致；旧独立弹窗作废'],
 ['103911原任务122','购买1个$4.99及以上价位的礼包；0/1；航海罗盘×2','图A首行逐字吻合，0/1，罗盘×2','对','TaskType901+PackPrice105+Reward15720004'],
 ['103911新任务123文案','通过节日礼包获取充值积分200','图A第二行：通过节日礼包获取充值积分200','对','TaskType902模板格式化Count=200'],
 ['103911新任务123进度','新角色未付费时0/200，0为红色','图A第二行0/200，0为红色','对（初始态）','ActvTaskTemplate.ShowScore绑定Progress/TotalProgress'],
 ['103911新任务123奖励','Reward67131：Item180200×1','图A第二行紫金纪念卡宝箱×1','对（图形/数量）','Item180200配置DK_icon_memorial_card_choice_chest；peer运行记录对应同一任务'],
 ['Item180200图标','使用已选紫金宝箱图标，不回落旧DK_icon_Chest_4','图A可见紫金宝箱，箱内多张卡，无问号占位','对','DK/资源：本轮运行额外同步bb296a图标；不等于完整MR树验收'],
 ['103912原任务119','购买1个$4.99及以上价位的礼包；0/1；黑五钥匙×4','图B首行逐字吻合，0/1，钥匙×4','对','TaskType901+PackPrice105+Reward67121'],
 ['103912新任务121文案','通过节日礼包获取充值积分500','图B第二行：通过节日礼包获取充值积分500','对','TaskType902模板格式化Count=500'],
 ['103912新任务121进度','新角色未付费时0/500，0为红色','图B第二行0/500，0为红色','对（初始态）','ActvTaskTemplate.ShowScore绑定Progress/TotalProgress'],
 ['103912新任务121奖励','Reward67130：Item1243黑五纪念勋章×1500','图B第二行蓝金勋章图标，数量×1,500','对（图形/数量）','配置实际道具是黑五纪念勋章；不能把兑换币泛称当作另一个道具名'],
 ['进度条','真实宿主使用ActvTaskTemplate，只显示数字，无独立进度条','图A、B均只有右上角进度数字，无条形控件','对（按现模板）','代码模板；独立UIExpdTask的TaskItem滑条不是本宿主验收标准'],
 ['初始排序','同一子活动内未完成任务按ID升序；两条子任务整体先于宿主累计档','A：122→123→累计100→400；B：119→121→累计100→400','对','UIHelper.CompareSubActivityData按状态再ID，子任务InsertRange(0)；200/500排在累计100前是现有分组插入结果'],
 ['旧任务未完成按钮','TaskType901有ItemObtain644，应显示前往','图A/B首行均为蓝色前往','对（可见状态）','配置跳转来源+代码ShowState；实际点击行为未核'],
 ['新任务未完成按钮','TaskType902没有ItemObtain/JumpType，显示灰色领取','图A/B第二行均为灰色领取','对（可见状态）','配置未配跳转，代码使用btn_locked；没有实际点击验证提示'],
 ['可领取/已领取状态','达标显示可领取；领取后显示已领取；需对应运行状态','两图均0进度；没有可领取或已领取截图','未核','代码存在Available/Claimed分支，截图不能代验'],
 ['每日辨识与刷新提示','子活动103911/103912描述均含每日/次日刷新；应让玩家能识别每日与累计的区别（表现检查目标）','图A/B任务行没有每日或次日刷新；顶部只显示宿主累计描述及倒计时','表现缺口；不等同配置数值错误','代码/文案呈现：宿主只绑定自己的ActvDesc，嵌入行只绑定任务类型文案；子活动描述不随任务嵌入。待leader判断改法，本轮不改'],
 ['顶部倒计时','模板显示宿主活动endTime剩余时间，不能当成每日任务重置倒计时','图A 21:49:44；图B 01:56:46；都未标每日刷新','符合现代码；每日刷新时间未核','UIHelper.SetActivityBaseInfo使用宿主activityId/endTime'],
 ['103912删句后描述','每日购买任意$4.99及以上价位的礼包可领取钥匙；次日刷新。','图B只见宿主描述“累计充值领取黑五节珍稀奖励！”；运行版本未含6a611b删句提交','未核','配置版本差异+宿主未显示子活动描述；不能据该图判最新删句成功或失败'],
 ['103911描述','每日购买任意$4.99及以上价位的礼包可领取罗盘；每日购买节日礼包累计达到200充值积分，还可领取1个返场纪念卡自选宝箱。次日刷新。','图A只见宿主描述“累计充值领取黑五狂欢珍稀奖励！”','子活动描述未展示','同上：宿主绑定自己的ActvDesc，无子活动描述展示'],
 ['非中文16语言描述','!5466沿用原key，16种语言删除奖励句；本轮预期取固定源提交','只有中文宿主截图；没有删句版本或其他语言界面','未核（界面）','配置离线改动不替代语言实机显示'],
 ['跨日/积分增长/领取交互','每日子活动日刷重置；有效礼包增加对应积分；领取奖励正确且不可重领','本轮无付费、无领奖、无跨日截图或操作','未核','代码静态支持日刷不等于运行验证；不自行扩大操作范围'],
 ['100654/100655/100656宿主','配置均映射103911，表现应同其真实宿主','仅100653有图，其余三期无图','未核','不能用同模板推断三页实机均通过'],
 ['罗盘/老虎机白名单支付效果','100653~656白名单234包，含老虎机3791101~106及3791201/202','本轮图为0进度，无实际包支付证据','未核（实际计分）','配置层修改已交付，本轮只读截图不证明支付计分'],
]
headers=['项','配置应为','界面实际','对不对','原因（配置、代码还是DK）']
with (HERE/'表现对照表.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(headers);writer.writerows(rows)
fingerprints=[]
for name in ['daily5442_card.png','daily5442.png']:
 p=SHOTS/name
 fingerprints.append({'path':str(p),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(HERE/'截图来源与指纹.json').write_text(json.dumps({'source_report':str(PEER),'config_ref':snapshot['ref'],'screenshots':fingerprints},ensure_ascii=False,indent=2),encoding='utf-8')
text='''# !5466 每日累充表现核对（2026-11-12）

本报告供leader判断哪里表现有问题、是否需要修改。**!5466继续暂不合；本轮仅核对，未改配置/代码，未操作Unity。**

正确宿主图证明：两条新增任务已经嵌入，中文文案、200/500进度目标、紫金宝箱×1、黑五纪念勋章×1500和未完成按钮符合配置。需先反馈的表现缺口是：**每日任务与累计任务同列且没有可见“每日/次日刷新”标识**，容易混淆。这个观察不是积分/奖励配置错误，也不据此直接修改。先前“缺UIActvCumRecharge接入”的初判撤回：实际宿主UIOverride为空，走既有UIActvTaskTemplate，旧图是子入口拍错。

配置预期固定于!5466源 `562d44faf8fe7492c557b483498656f1fc27d8e8`（尚未合入）。实际图由01a1ca6a窗口提供，本窗已逐图查看，角色 `32627@3080`，未付费、未领奖。运行叠加包含225630每日奖励配置、bb296a宝箱图标及!5417闭包，**不含6a611b删句文本，也不是!5466完整源树运行验收**。因此删句后的实际显示、可领/已领、跨日、其他宿主等仍未核。

图A：[罗盘航海累充](D:/KB_录屏过程稿/产出-数值设计/X3_11月黑五节日/B补图_20261112/shots/daily5442_card.png)，100653实例 `7707089316196909060` → 103911实例 `7707089316196909061`。

图B：[福箱黑五累充](D:/KB_录屏过程稿/产出-数值设计/X3_11月黑五节日/B补图_20261112/shots/daily5442.png)，100652实例 `7707122816941817856` → 103912实例 `7707115047345979415`。

'''
text+='| '+' | '.join(headers)+' |\n|'+ '|'.join(['---']*5)+'|\n'
for row in rows:text+='| '+' | '.join(v.replace('|','／').replace('\n',' ') for v in row)+' |\n'
text+='''
代码证据（只读主仓当前实际模板，与截图peer叠加相对应）：

- `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityTaskCondition.cs:189`：默认UIActvTaskTemplate；AO宿主UIOverride为空见配置快照。
- `client/Assets/Scripts/UI/Actv/UIActvTaskTemplate.cs:87`：宿主标题/描述/时间绑定宿主ID；103起读子活动映射，128行整体插入顶部；子任务保留自己的ActivityId和领奖链。
- `client/Assets/Scripts/UI/Actv/ActvTaskTemplate.cs:47`：未完成/可领/已领按钮分支；70起任务文案和数值；96起奖励预览；没有该widget的进度条逻辑。
- `client/Assets/Scripts/UI/Tools/UIHelper.Task.cs:23`：任务描述由TaskType模板及Count构造；400起判跳转。
- `client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs:258`：描述取当前宿主cfg.ActvDesc；其后倒计时取宿主endTime；1157起排序按可领/未完成/已领，再按SubActivityId。
- `client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs:28`：OnDayUpdate调用刷新、清进度并重建任务，只是静态证据。

接手入口：本目录`配置与显示预期快照.json`（只读git show生成）、`表现对照表.csv`、`截图来源与指纹.json`；截图窗口完整版本与还原说明见 [宿主实机核对](C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/功能总览_20261111/每日充值_宿主实机核对_Codex_20261112.md)。不要据此报告接管共享Unity。

下一步由leader处理：确认是否要求每日分区/刷新提示的表现调整；若安排验收，先加载包含6a611b的!5466完整配置，再补删句显示及缺少的状态/页面。当前没有给开发发修复指令，未合MR。
'''
(HERE/'每日累充表现核对.md').write_text(text,encoding='utf-8')
print(json.dumps({'report':str(HERE/'每日累充表现核对.md'),'rows':len(rows),'images_verified':len(fingerprints)},ensure_ascii=False))
