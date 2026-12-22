import hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;S=R/'离线核查_1612';sys.path.insert(0,str(R.parent))
from mr_ops import request
proof=json.loads((S/'symbol-references.json').read_text(encoding='utf-8'))
for tag,d in proof.items():
    wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120');assert len(d['references'])==26 and len(d['festival_explicit_open_calls'])==3
    for rel in ['client/Assets/Scripts/Entity/Player/ShopCardGalleryMeta.cs','client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs']:
        raw=subprocess.check_output(['git','-C',str(wt),'show',d['sha']+':'+rel]);p=S/tag/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);d['snapshot_sha256'][rel]=hashlib.sha256(p.read_bytes()).hexdigest()
(S/'symbol-references.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
section='''## 16:12离线结论：大奖、互赠及本地选册全部读者

按leader最新要求，仅核代码、不占Unity、不补录、不合MR。核查版本：master `c24fd61b3bbd3f6b9362662112458d5763386f68` / df `86482982f7dbfb9934203508e90cc29006ef80c9`。以下行号按这两份已提交快照，不引用B当前临时叠加源码。

### 1. 黑五原主书架大奖位

`UI/CardBook/UICardBookEntrance.cs:250–270`从当前册的Rewards解析大奖，首项作为spotlight；其实际点击在`:320`调用`UIBubbleTip.ShowItemTips(cfg.ID,0,ArrowDir.Auto,...)`。`UI/Common/UIBubbleTip/UIBubbleTip.cs:231–240`先分派特殊道具，`:307–315`检查ShowSkinList，`:597`包含铭牌/头衔的EffectTypeTitle，皮肤/头像框等也在同一列表；`:416–431`最终Show UISkinPreview并传实际cfgId。普通道具走气泡，既有英雄/海妖等专属类型保留专用预览。**该大奖点击链不调用UIItemInfo，不会走数量＋使用的道具窗口。**这是代码路由结论，没有宣称新增实点或拍到UISkinPreview。

### 2. 黑五原页底部互赠

`UICardBookEntrance.cs:560–563`打开原`UICardMakeWish`。主窗是全联盟心愿/捐赠历史，不带固定BookId：`UICardMakeWish.cs:173/261/269`读取当前心愿和联盟成员实际cardID。它的**新增/更换心愿子页会用本地选册**：`:431–449`构造`UICardBookRecycleData{BookFunction=Wish,BookStage=Book}`，`UICardBookRecycle.cs:43`默认BookId=GetCardBookIdAuto，`:94/175–197`据该册取真实章节/卡。原页切黑五会由`UICardBookSwitch.cs:337–340`先写本地黑五，故此时选牌子页也是黑五；从海域默认常驻进入时则默认常驻，可按原切册逻辑再选。不能把“互赠主窗不带册号”误写成“互赠子链完全不读本地选册”。

`UICardMakeWish.cs:350–356`展示捐赠荣誉用`ResID.UNION_GOLD=1009`，不是回收币。`CardMgr.cs:993–1008/1085–1093`的设置心愿/捐赠请求按真实cardCfgID及目标玩家发送，不把230007/230015当互赠币。**黑五互赠仍用联盟币是原业务，不能因当前册黑五而替换成230015。**本轮未赠卡、未发许愿或聊天。

### 3. 共享本地选册：全部读取点与行为变化

按精确符号及原始key后缀检索两份commit的全部client/Assets/Scripts/**/*.cs，每支26处命中、9个文件（含声明/注释，不把注释算调用）；完整清单/源文件SHA在symbol-references.json。`LocalSaveSelectCardBook`定义于`CardMgr.cs:60`，唯一PlayerPrefs读取是`CardMgr.cs:1702`，写入是`CardMgr.cs:1714`。Getter `GetSelectCardBookID`的真实消费者只有`CardMgr.cs:301`、`CardMgr.cs:1861`及`UICardBookEntrance.cs:119`。

|读取处（两分支同号，手册例外另注）|海域进入后的实际行为|
|---|---|
|CardMgr.cs:301，GetCardBookIdAuto|有效本地选册优先；海域将其写为当前常驻册后返回常驻。仅无效时才按新册/时间排序，不是每次都强选新册。|
|CardMgr.cs:1861，CheckLocalSelectCardBookIsValid|校验当前本地册是否已解锁且在展示期；不清新册标记/提示key。|
|UICardBookEntrance.cs:119/124，OnShown|海域上下文且本地册号与可见册不同时写回；以m_ResolvingAutoBook抑制本窗口事件重入。写的是共享本地选择，不是仅记视频标记。|
|UICardBookEntrance.cs:505，ResolveAutoBookId|无有效输入时读GetAuto再按既有普通册筛选；海域仍常驻，有意不记住此前黑五默认。|
|UIPlayerInfo.cs:422；新册提示:431–449|前半读取GetAuto，但海域再经普通册过滤。后半“新册且当前非新册”独立读GetTopNewCardBookId和当期HasPrompted；不靠本地选册当“已提示”标记。|
|UICardBookCardHolder.cs:79/293|原卡包列表和卡包子红点跟随有效本地选册；海域默认后是常驻包，原页主动切黑五后是黑五包。这是为使卡包与可见册一致的预期变化，不能说它完全不变。|
|UICardBookRecycle.cs:43/404（含UICardBookRecycleData定义）|心愿/回收选牌页的无参初始册及当前册失效时兜底跟随本地；从原黑五页进入前已选黑五，故默认黑五。只改变泛用选牌默认，不改心愿奖励币。|
|UICardBookFestival.cs:77/161|仅Data缺失/无效或当前册失效时读GetAuto；有效显式BookId优先。当前三个实际直接Show调用都传显式BookId，见下文，因此106113独立入口默认仍节日册。|
|UICardBookHandbook.cs master:144（叠!5944删3行后141）/df:141|Data有有效BookId则用显式值，否则GetAuto；Festival点章/导航都显式传当前节日册，海域写常驻不会改它。|
|UICardPackFestival.cs:62；UICardBookDailyPack.cs:63|无参兜底跟本地；实际节日导航分别显式传BookId（FestivalAlbumNavigation.cs:151/139），故节日开包/每日礼保留节日册。|
|CardMgr.cs:111/225/236/250/1050|初始化、卡变化、领奖/心愿事件、已读捐赠历史等调用GetAuto后进入SetRedPoint；SetRedPoint:270–284忽略该册参数，只让红点树重算。具体“卡包”子项按上述本地包库存，其余收藏项遍历全部有效册、心愿项按心愿/历史；回收按可回收卡与回收币，不是全部红点都改成只看常驻。|

**为何同一期不会每次弹切新册：**`CardMgr.cs:1753–1794`的提示key=`角色+建号时间+册号+"_"+期末时间`，`HasPrompted`读取，`MarkPrompted`写1；`UIPlayerInfo.cs:446–447`先Mark再Show。`SetCanPlayVideoSign:1708–1715`只改选册并Fire SelectNewCard，不清该key。期末时间来自`CardMgr.cs:1992 → ShopCardGalleryMeta.cs:55 → Data.unlockBooks`的服务端同期数据，不是每次用当前时间重算。即使首次关闭提示而未选黑五，新册仍为新，下一次HasPrompted也已为true；主动选黑五还会另清新册标记。换期提示一次属于设计，不是每次海域重弹。

**为何独立节日入口不被改成常驻：**两commit全部直接Show UICardBookFestival调用只有三处：`UI/Actv/UIActvCardBookFestivalEntry.cs:81`传ResolveFestivalBookId()、`FestivalAlbumNavigation.cs:133`传targetBook、`UICardBookEntrance.cs:544`传明确bookId。独立106113经UIHelper.Activity的UIOverride分流进入第一条，ResolveFestivalBookId:51–75按带节日回收币且已开放的册解析，不读本地选择。因此在有效活动/册前提下，海域写回常驻不会改变现役独立节日入口默认册。

边界明确：这些节日UI的无参数/失效兜底确会随本地值变化；未发现现役独立节日入口直接无参Show。不能声称所有理论无参调用都不变；本次三个明确业务入口均传参，未触发“独立入口变默认常驻”的真问题判据。**本轮未发现需新增修复的重复提示或独立入口回归，不改代码。**若后续引入无参的独立节日入口，应在该入口显式解析并传节日BookId，不能删掉原页卡包所需的选册同步来掩盖。

以上均为16:12要求的离线代码结论。原74.9秒a/b/c/d已获leader接触表验收；本轮不新增实机，不把静态结论写成点过大奖/互赠。之前15:24/15:54补录排队计划由本条替代，已通知B取消本窗排队，不接共享Unity。源码快照/全部引用：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/离线核查_1612/symbol-references.json
'''
(S/'离线核查结论.md').write_text(section,encoding='utf-8')
posts=[]
for iid in [5953,5954]:
    route=f'/projects/2859/merge_requests/{iid}';m=request('GET',route);sha=proof['master' if iid==5953 else 'df']['sha'];assert m['sha']==sha
    desc=m['description']
    for heading in ['## 15:24补充：本地选册副作用与追加验收边界','## 16:12离线结论：大奖、互赠及本地选册全部读者']:
        if heading in desc:
            start=desc.index(heading);end=desc.find('\n## ',start+len(heading));desc=desc[:start]+(desc[end:] if end>=0 else '')
    desc=desc.rstrip()+'\n\n'+section
    updated=request('PUT',route,{'description':desc});assert '16:12离线结论' in updated['description'] and 'CardMgr.cs:1702' in updated['description'] and 'UNION_GOLD=1009' in updated['description']
    note=request('POST',route+'/notes',{'body':'16:12离线核查已写入描述：大奖Entrance:320→UIBubbleTip:231/307→铭牌Title:597→UISkinPreview:431，不走UIItemInfo；互赠主窗全联盟心愿，新增/更换的选牌子页默认本地册（黑五页切册已写黑五），荣誉币固定1009而非230015。两commit全部选册符号每支26命中/9文件；同期提示key独立且先Mark再弹，3处直接Show Festival都显式传册，未发现重复提示或独立节日默认被改常驻的真回归。列明无参兜底/通用卡包会跟随本地的预期变化。不占Unity、不改代码、不合MR；已通知B取消补录排队。详见描述最终一节及本案离线核查_1612/离线核查结论.md。'})
    posts.append({'iid':iid,'sha':sha,'state':updated['state'],'note_id':note['id'],'description_contains_full_offline_findings':True})
(S/'delivery.json').write_text(json.dumps({'at':datetime.now().isoformat(),'source_only':True,'no_unity_calls':True,'shared_source_unchanged_by_this_turn':True,'new_code_changes':False,'merges_performed':False,'posts':posts},ensure_ascii=False,indent=2),encoding='utf-8')
header='> **16:12最新范围已按离线核查收口**：leader已接受74.9秒a/b/c/d；剩三点只读核查已写入!5953/!5954描述。大奖走预览、互赠选牌册号/联盟币1009及全部选册读者已给文件:行；未发现同一期重复提示或现役独立节日入口默认改常驻的真回归。通用无参卡包/选牌确随共享本地选择变化，已明确列出。[完整离线结论]('+str(S/'离线核查结论.md')+')。不占Unity、不新增代码、不合MR；此前补录等待由本条替代。\n\n'
for p in [R/'README.md',R/'FINAL_接管说明.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:p.write_text(header+p.read_text(encoding='utf-8'),encoding='utf-8')
ledger=R/'补充验收_1524/gui-evidence.json';m=json.loads(ledger.read_text(encoding='utf-8'));m.update(recording_required=False,runtime_status='16:12用户明确改为离线只读，取消本轮实机/补录；本轮未修改GUI，未伪造finish/complete',superseded_by={'instruction':'leader16:12','scope':'code-only audit, do not occupy Unity','evidence':str(S/'离线核查结论.md'),'recording_queue_canceled':True});ledger.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(posts,ensure_ascii=False))
