"""Concrete first10 handoff and measured low-space blocker. No deletes or frozen review rewrites."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;C=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7';D=C/'冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第一10');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat();s=read(D/'状态.json');free=shutil.disk_usage(E).free
assert s['LW_color_approval']['status']=='approved' and len(s['LW_bulk_review_events'])==10
jobs=read(E/'jobs.json')['jobs'];enc=read(E/'encode_jobs.json');assert len(jobs)==len(enc)==10 and all(r['released'] and r['matches'] and r['native_captured'] for r in jobs.values()) and all(x['verified'] for x in enc.values())
m=read(C/'报审_修复第一10/manifest.json');assert sha(C/'报审_修复第一10/manifest.json')=='26a1d772001d4ed76acd564c2c9c9b3f1f91a1911374fdcecb4acad4bbbe17cb';assert read(C/'报审_修复第一10/逐款视觉复核.json')['self_visual_review']=='passed'
s.update(checkpoint_at=now,current_phase='LW first10 media submitted to leader, pending batch approval; storage blocked for second10 and last PNG ZIP recovery',LW_character_scope_count=280,tool_install_blocked_serials=['31464965400001O'],storage_blocker={'active':True,'at':now,'E_free_bytes':free,'resume_free_bytes':3*2**30,'reason':'Measured E storage insufficient; no D-low stop assumption; no deletion permission inferred','first_recover_ID':'16100','original_encoder_job':'20261120-073900-ce4a6b','original_native_job':'20261120-073150-b13d7f'},first10_submission=str(C/'报审_修复第一10/manifest.json'),second10_ids=read(D/'下一20_离线兼容计划.json')['selected_ids'])
(D/'状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
entry='''# 当前交付与续做：LW首10已报，E空间阻塞

14:04最新派单已明确批准V28三款修法；不再等颜色。首10已原生、编码、逐款目视并报leader，ID为10008、16010、16016、16019、16060、16100、16128、16062、16065、16139。[报审入口](../报审_修复第一10/README.md)；manifest SHA 26a1d772001d4ed76acd564c2c9c9b3f1f91a1911374fdcecb4acad4bbbe17cb。每款同旧机位/周期，2073帧时序对齐，6秒封面≤3MiB，全GIF/MP4已在E；批量批准pending，正式替换0，不重计新增。

当前真正卡点是E空间：最近不足0.15GiB。第一批只缺16100新完整PNG ZIP本地回收，原件在编码作业20261120-073900-ce4a6b（已通过/verify匹配），原散帧在原生作业20261120-073150-b13d7f；不是缺媒体。已通过只取媒体作业20261120-074510-9d2f98让10款可审，映射不含该AWM路径，禁止发布临时AWM URI。原PNG已本地9款，不可写成10款全部归档。AWM输出按服务保留期限，不应无限拖延补取。

恢复步骤：
1. 实测E可用≥3GiB；leader清理/扩容，任何删除另批。本窗未删文件。
2. 从16100原编码作业另取到新目录；cwd用encode_inputs/16100跑awm verify；核新PNG ZIP与冻结首10manifest中的SHA一致，另出PNG补取回执/夜班补充映射。保旧冻结manifest及媒体SHA，不回写旧稿。首10批量批准后夜班只换媒体、保ID/其他标签，原版留历史。
3. 第二10已选16106、16096、16103、16136、16104、16137、16048、16053、16102、16142，详下一20_离线兼容计划.json；尚未取源/租机。新源估26.4MB，原默认请求已准备，空间恢复再stage与attach已冻结97ef21d2 APK，不重建硬链接APK。
4. 批驱动现支持环境变量LW_LIGHT_BATCH_ROOT；第二批设E:/CompetitorRender/LWLight_01a1f6a7_20261120/冲刺准备_第二10，各jobs/encode_jobs独立。first10旧stage和prepare非幂等，不盲重跑。原加载/播放/源bundle/camera沿第一批，不伪放Nova/多Timeline/额外脚本；24类不兼容路线另列待续。每满10报旧新表。Vivo安装超时在本工具scope排除，勿再派；OXF/R52/TET本轮已成功。
5. 280角色Shader精确ID及来源见全部角色Shader精确ID_1404.json；98优先风险已录3样本+首10，余85；另外182低亮筛外角色保留续核范围。280旧probe均未记光照旗标，不能把“无字段”说成“无灯”。

本轮node27编码前7快；后3队列已只取消本人未启动作业并迁node16，同cp310已实测，node16有D:/BuildAgent/node.lock，约3分钟/款且外部锁串行。监控15分钟排队上限要含waiting-lock，不能改/删外部锁；其他job不动。全部本窗设备已卸工具归还，未留在途原生、编码或媒体取回作业。当前无租机。SS40此前已按13:50标签交齐，不重录。

整点任务仍按原注册16:00起至11-22 24:00，读状态.json实数与E实测；仅报告不自动渲染。空间未恢复时报告阻塞/ETA待定，恢复则报告待接续，勿声称持续工作。旧pending颜色/SS未齐/第一10只离线的正文为历史。

'''
p=D/'README.md';text=p.read_text(encoding='utf-8-sig');p.write_text(entry+'---\n\n'+text,encoding='utf-8')
header='> 当前14:04执行：V28修法已批；LW首10原生与成片已报审、批量批准pending/正式替换0。首批2073帧同旧时序，10款可视媒体已落E；16100新PNG ZIP尚在原AWM作业待空间恢复补取。E不足0.15GiB，第二10尚未租机。当前完整接管见[冲刺入口](冲刺_1356/README.md)，首批见[报审入口](报审_修复第一10/README.md)。SS40已齐。下方颜色pending等旧口径失效。\n\n';p=C/'README.md';p.write_text(header+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
p=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md');p.write_text('# 当前：LW V28首10已报审，E空间阻塞；SS40已齐\n\n'+now+'：首10精确ID10008/16010/16016/16019/16060/16100/16128/16062/16065/16139，报审_修复第一10/manifest.json SHA26a1d772001d4ed76acd564c2c9c9b3f1f91a1911374fdcecb4acad4bbbe17cb，已逐款看旧新/实际GIF。3样本修法获14:04批准；本批新媒体仍pending、正式替换0。当前E可用'+str(round(free/2**30,3))+'GiB，第二批暂不租机，16100 PNG ZIP待补取，其GIF/MP4及对照已本地；9款PNG已归档，剩余在已校验AWM作业。设备0、作业无在途。优先98余85，完整角色Shader280清单已报、其余182保留续核。续做入口LW角色发黑_01a1f6a7/冲刺_1356/README.md。以下为历史。\n\n---\n\n'+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
recipe='- **LW角色V28通用受光修法已批** → leader11-20 14:04看16166/16216/16054同机位同帧通过：原黑恢复原色，源Shader/材质/贴图不改，仅原URP每对象LightData|OcclusionProbe+Cull前中性白方向光。固定旧机位、原周期逐帧对时；源bundle native SHA原样。修法批准不等于后续每10新媒体批准，仍旧新表报审后夜班保ID换媒体，旧版留历史不删。源APK97ef21d2硬链接不可覆盖；冷工程不复制Library。入口=C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/README.md。（2026-11-20）\n'
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');text=p.read_text(encoding='utf-8-sig')
if 'LW角色V28通用受光修法已批' not in text:p.write_text(text+'\n'+recipe,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');text=p.read_text(encoding='utf-8-sig');text+='\n- [LW14:04已批修法与首10新媒体报审](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/README.md)：解除旧颜色pending；3样本已批方法，首10新版本逐款自验报leader但未正式替换。2073帧原机位/周期，完整GIF/MP4本地；9 PNG ZIP本地、16100新ZIP仍在已验AWM待空间恢复补取，映射禁发AWM路径。E跌至不足0.15GiB已报leader，第二10仅选源未租机；280角色全清单与98优先风险分清，余85优先+182续核，SS40已齐。node16实测cp310但外部锁串行；15分钟队列计waiting-lock，不动外部锁。\n';p.write_text(text,encoding='utf-8');print(json.dumps({'at':now,'E_free_GiB':round(free/2**30,3),'bulk_self_reviewed':10,'risk_remaining':85,'official_replacement':0,'all_own_native_returned':True,'first10_manifest_SHA':sha(C/'报审_修复第一10/manifest.json')},ensure_ascii=False))
