"""Refresh cold-start entry after raw retirement and new captures without altering frozen manifests."""
import json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));p=D/'接管_续做.md';old=p.read_text(encoding='utf-8');archive=D/'接管_v9_1744.md';assert not archive.exists();archive.write_bytes(p.read_bytes());at=datetime.now().astimezone().isoformat();scope=read(D/'范围与进度.json');assert scope['qualified_count']==60 and scope['ready_count']==0
head=f'''# SS后半当前入口 v10

更新 {at}。**有效91，自验60／leader待批60／ready0，剩余31**。精确归属以范围账为准，原37在途与另让渡20不回收；网页只夜班写。下方v9只作历史方法，队列/设备/磁盘以本节为准。

## 立即续做与真实游标

- 当前只登记 **R52 / own_sixth_cover2_r11 / 20261120-105032-da64e0**，18:50:18预登记、18:50:32提交，最后18:53仍queued，未分配。输入 `E/原生输入/ss_back_sixth_cover2_r11`，fingerprint **59b7bb6807b7e9725b03db0d0006474bcbaf1463be6c9d400789bd15d2a3d43d**。19:05:32仍排队就取消自己并以“未分配取消”证据清自己的预登记，不能伪造卸载。仅1135/1279两封面更新、新增0，原第六批full媒体逐一SHA绑定，不用claim-post重置既有合格状态。
- 混合4实际GIF已看，尚未入账：1595完整45.3667秒，1363/1368/1378另次6秒近景。原生 **100557-abadbd** 与编码 **102110-5fbf6e**，输入/完整回执均在E原生作业/导出作业。OXF真实归还18:11:13，uninstall Success/viewer absent。本次封面3.13MB以内，背景与主体正常；另3完整详情仍绑定原083731-ed302d、085226-565569/091705-759a6d，不能把6秒称完整周期。详情主体偏小保留标签。
- 冻结新增4准备：`第七批新增4_实际GIF自验.json`；严格原freezer派生工具 `ss_back_freeze_partial_01a1f32a_20261120.py` 只允许1–9新根，原源/帧ZIP/像素/时钟/清理/非委托/非已计数检查均保留，另次封面用具体原完整区间替代旧1454专用121秒常量。首次冻结因原083731服务404中止，**目录与总账未写**。认证计划同名 `_历史404认证计划.json`：083731→105335-106a0e、085226→105336-14966a，同指纹只读快照、不录不编码。待认证passed后finalize并重跑冻结；已批或自验数不随认证增加。
- 事件4紧窗 **093147-0377dc** 已取回且实际GIF已看：1038/1247/1455/1658，封面更清楚，原第六批3种长版媒体逐字节相同，新增0。2封面完成后可合成10个变更包（4新增+6封面更新），必须分开计数；第六批冻结manifest绝不覆盖。

## 原帧清理后的保存边界

用户17:20授权磁盘专窗清理已上线旧原帧；本窗未手动删除文件。**本SS前40款原帧ZIP现已退休，后20款ZIP仍在**。60款cover/detail GIF/MP4共180份核心媒体 fresh SHA/bytes全通过，证据 `原帧清理后_60款核心媒体新鲜核验.json`；旧冻结manifest不改写，以侧车说明原帧当前可用性，不能宣称60个原ZIP仍全在，不能把清理名单当本窗leader批准。

清理专窗回执在KB/_自动流水/磁盘清理/统一入口，SSBack紧急原帧回执173020。LWFront根E联接至D:/CompetitorRender_fromE，原ZIP11根已证deleted；协查证据 `只读协查_已上线原帧清理与旧指针.json`。尚未找回旧SHA，不声称所有备份绝对不存在；可只读探原AWM工作区out，不能重同步或触碰别人活跃工作区，不能重录冒充旧PNG。

## U2D10与剩余31的下一步

U2D10 sourcefetch **102247-531290** passed，8物理包5.76MiB。原PPtr闭包已组装：117 whole bundles187.39MiB，无原脚本删除，`E/U2D10/原脚本闭包_U2D仅字段待方法.json`。20个U2D组件原父p_building_name inactive，原字体/材质/文字保留；原片段无事件/Mono绑定，但部分含GameObject绑定，**尚未证明不能激活UI**，构造/Awake方法亦未恢复，不能用空shim跳过。精确clip审计在同目录。原方法入口Assembly-CSharp-firstpass/U2DWidgetMesh.cs、U2DSpriteMesh.cs、U2DTextMesh.cs，先核ctor与激活路径再决定运行范围。

其余分家精确31列表沿用下方v9（待4款真冻结才改余27）。纯源字段准备和读取不计合格。源空网格槽3尚无SS具体准入，不能继承LW批准；URP/PlaySound/缺脚本/色布局各留原阻塞，不编造原方法。

## 磁盘与设备教训

18:46 D4.66触发停新render；授权auto在18:48释放2项0.42GiB至5.08，E最新14.77为外部释放亦有贡献不归本窗。每次新大任务fresh检查D>=5/E>=3；不足就停+auto，不能自行删别人/原资源。R52旧093749在17:50:22未分配取消、MI9的100016安装被用户限制后无安装归还、OXF100557通过并18:11归还，这三者都不是活跃借机。PS JSON日期用Python时区感知UTC算排队时长，不能再DateTime.Parse后ToUniversalTime造成+8小时。

---

## v9历史方法与当时状态（当前队列已被v10取代）

'''
p.write_text(head+old,encoding='utf-8');(D/'README.md').write_text('# SS后半01a1f32a\n\n有效91，自验60／待leader60／ready0，剩余31。[唯一续做入口v10](接管_续做.md)。4新增候选待历史索引认证；4封面更新已看、另2封面在排队，更新不计新增。前40原帧ZIP已授权退休，180份核心媒体新鲜核验通过。冻结报审文件不改写。\n',encoding='utf-8');scope.update(at=at,next_work='v10:60 self/ready0/rem31;4 new candidates pending expired job recert;event4 cover updates ready candidate;1135/1279 cover-only native105032 queued deadline19:05:32;U2D117-bundle closure assembled methods pending;first40 rawZIP retired authorized,180core media SHA good.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');print(p)
