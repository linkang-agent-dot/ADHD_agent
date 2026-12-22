import hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;S=R/'补充验收_1524';S.mkdir(exist_ok=True);sys.path.insert(0,str(R.parent))
from mr_ops import request
paths=['C:/x3-project/client/Assets/Scripts/CardBook/CardMgr.cs','C:/x3-project/client/Assets/Scripts/RedPoint/Config/RedPointEventConfig.CardBook.cs','C:/x3-project/client/Assets/Scripts/UI/CardBook/UICardBookCardHolder.cs','C:/x3-project/client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs','C:/x3-project/client/Assets/Scripts/UI/Actv/UIActvCardBookFestivalEntry.cs','C:/x3-project/client/Assets/Scripts/UI/Common/UIBubbleTip/UIBubbleTip.cs']
sources={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}
owner=json.loads(Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json').read_text(encoding='utf-8'))
snapshot={'at':datetime.now().isoformat(),'source_sha256':sources,'main_head':subprocess.check_output(['git','-C','C:/x3-project','rev-parse','HEAD']).decode('utf-8').strip(),'current_owner':owner['current_owner'],'state':owner.get('state'),'status':'read-only complete; extra runtime pending; no shared modifications'}
(S/'chain-sources.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
section='''## 15:24补充：本地选册副作用与追加验收边界

`UICardBookEntrance:119`在海域上下文且本地册号不同于可见册时，调用`SetCanPlayVideoSign`。这不是只记视频状态：`CardMgr:1747`写共享的角色PlayerPrefs选册key，并Fire SelectNewCard；m_ResolvingAutoBook仅防本窗口初始化重入。海域默认常驻，故此前黑五选择会被改为常驻；原切册列表选黑五后又写为黑五。

- 读者：`CardMgr.GetCardBookIdAuto:297`先用有效本地选册，仅无效时排序新册；通用`UICardBookCardHolder:79/293`列表与卡包子红点随该值。这个变化是让卡包与可见原书架一致的预期副作用，不能写“全部入口保存上次黑五选择”。新册/收藏总红点遍历全部有效册；互赠取心愿/历史，回收取可回收卡/回收币/商店状态，不直接读该选册key。
- 新册提示：`UIPlayerInfo:431–449`使用`HasPrompted/MarkPrompted`，key为角色+建号时间+册号+期末时间；先标记再弹。同一期选册重置不清此key，因此静态判断不会每次弹。主动在切册列表选黑五另会清“新”标记，两类标记不要混淆。首次关闭提示但不选新册、之后重复进入是否仍只弹一次，待实机补证。
- 独立入口：`UIActvCardBookFestivalEntry.ResolveFestivalBookId/OpenFestivalAlbum`显式解析并传节日册；`FestivalAlbumNavigation`向开包/手册/每日礼/回收显式传同册，故不依赖海域写回的常驻选择。上述UI的无参数兜底仍读GetAuto，不能把显式入口结论扩大为所有无参调用都不受影响。
- 已有75秒实录证明黑五原页标题单行、章节字可读、原详情六章/首二卡、原卡包黑五包列表、回收币230015、独立106113页签→Festival→手册首卡及重进。**未录：实际大奖UISkinPreview、互赠按钮、首次提示关闭后同一期重复进入、独立节日开包导航在本地常驻时的列表、原详情领奖按钮字段状态。不能把旧片当这些追加项已通过。**

追加实录安排：同QA/同一期先备份后临时准备新册未提示的PlayerPrefs；实际海域点击→首次提示关闭→常驻卡包→重复海域两次不再提示→原页选黑五→大奖预览→三个底部按钮→原详情0/9对应领奖不可用→海域再重置常驻→实际独立活动页签→节日开包/手册首卡。只浏览不交易、不捐赠、不发许愿；结束文件/偏好/MVID逐字节还原。

当前Unity由B占用，owner=01a1f1a8-9113-7120-acd3-c9bf2246cb81、state=cardbook_prestige_runtime_verification；已报leader等其还原交回，不抢占。此轮只补说明和只读链路，尚无新增代码提交。

完整追链与步骤：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/补充验收_1524指令.md
'''
posted=[]
for iid in [5953,5954]:
    route=f'/projects/2859/merge_requests/{iid}';m=request('GET',route);description=m['description'];heading='## 15:24补充：本地选册副作用与追加验收边界'
    if heading in description:description=description[:description.index(heading)].rstrip()
    m=request('PUT',route,{'description':description+'\n\n'+section});note=request('POST',route+'/notes',{'body':'收到15:24追加验收，已把本地选册的真实副作用及读者/红点/新册提示期次key写入MR描述。明确区分：75秒a/b/c/d组合实机通过，但大奖预览、互赠、同一期首次提示关闭后重复进入、节日开包显式册号及领奖按钮字段状态尚缺补录。Unity现B占用，已申请交回后补录；当前无新增代码、未占B现场。详见MR描述最后一节与本案补充验收_1524指令.md。'})
    posted.append({'iid':iid,'state':m['state'],'sha':m['sha'],'note_id':note['id']})
(S/'mr-description-updated.json').write_text(json.dumps(posted,ensure_ascii=False,indent=2),encoding='utf-8')
header='> **15:24追加项待验（晚到派送）**：75秒组合a/b/c/d实机通过与还原结果有效；新增大奖预览、互赠、同一期提示重复性、独立节日开包及明确领奖按钮状态仍待补录。本地选册副作用和完整读者链已写回两入口MR描述。当前Unity由B占用，未抢占。[追加核查与步骤]('+str(R/'补充验收_1524指令.md')+')。\n\n'
for p in [R/'README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:p.write_text(header+p.read_text(encoding='utf-8'),encoding='utf-8')
print(json.dumps({'posted':posted,'owner':snapshot['current_owner'],'shared_main_untouched':True},ensure_ascii=False))
