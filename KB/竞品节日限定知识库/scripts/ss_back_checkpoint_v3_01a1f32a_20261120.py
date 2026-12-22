"""Persist the current SS source/rendering phase; old delivery manifests remain immutable."""
import json,subprocess
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));jobs=read(D/'作业.json')['jobs'];awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');active=jobs['own_material3_full'];status=json.loads(subprocess.check_output([awm,'status',active['native_job'],'--json'],encoding='utf-8'));now=datetime.now().astimezone().isoformat()
text=f'''# SS后半当前续做（v3，以本节为准）

更新 {now}。有效91（原111让渡20），自验30、ready0、leader待批30、未交61；没有新增合格。原37归LZ，Night20归01a1f6a7，不能抢回。交付第三批10仍报审_当前91第三批10款_1152/manifest.json，SHA829438c5f9ff9e2bfea7c8d2ebe49076703c3487f40db8d4cc28f3136491c2cc，冻结不改。

## 现在先做什么

当前3根完整区间作业 **{active['native_job']}**，最新state={status['state']}，R52N91BQZ0X于12:55:27借入、预计13:20:27归还，最多1台、0镜像。输入E/原生输入/ss_back_material3_r4_full；精确29201231丧尸危机20.5667s、29201497绿茵狂潮26.2333s、29201158赤血魔龙30s。均原0脚本、原资源/时钟不改，R4原空粒子槽检查与全区间pixelFit固定取景，逐帧查活PS/越边。先collect/卸载回执/归还，再编码并看实际GIF；不能把作业绿或诊断3张计新增。计划[三根完整区间](原空粒子槽已过诊断3根_完整区间计划.json)。若13:20仍活跃，只按本窗renew工具核自己的job后续登记。

先前5PNG小量诊断045137-d01fe3已passed/verify/取回/卸工具，R52于12:54:29归还；1231/1497主体大且可辨、原地影保留，1158红龙可辨，3张原PNG均已看。1292/1053实际为原SkinnedMeshRenderer空材质槽而非PS，未过诊断，不放行。只读证明[两根原槽](SS两根原网格空材质槽_只读证据.json)：1292 Box_025 slot0、1053 dizuo/xuebei slot0，原PPtr都file0/path0、启用，不补材质、不删对象；尚未扩宿主允许这两个原槽，后续若按原样展示需绑定精确槽证明并注明缺口。

## Night保留5已备好，尚未真机

10保留Night/Particle/Sorting候选静态字段审计在E/Night保留10/原Night与排序字段审计.json。835/688/26/182/178（完整ID见下）符合type0/null。86/87/25/44/45的type=2147483647，仍保待核；原ARM64 CorrectElementType72c3514→IsTypeValid72c3e50(unsigned<6)→FigureOutType72c3ea4依inAnim/inSprite/inLight/ambient/bloom推断，全空则0，但未擅自强播世界Show/Hide，也未改源type。原typed字段保持原样。

可运行5精确：29200835,29200688,29200026,29200182,29200178。15官方小包共5440485B下载job044745-be3a11/node16 passed/verify/取回，E/下载作业/该job。依赖目录E/Night字段合格5，原PPtr闭合65whole bundles124.023MiB；原Mono/PS/Animator/Sprite均未删。目录取源计划的2803逻辑catalog依赖只是候选检索，**真正原生输入只65个PPtr闭包包**，不传3.6GiB全候选。

独立工程E/UnityProjectNightR6，编译12:52:25 Succeeded/0errors/exit0/NDK偏好还原；冻结输入E/原生输入/ss_back_night5_r6，APK572e9aab91b219b75d729036487d13639a1a55d2c06ba233136a1176003b1f6f；原区间42/60/13.6667/6/6s，诊断仅3s，pixelFit全区间留实际cycle。计划[Night5](Night5_R6待运行.json)。**尚未租机或提交这批**。

R6复用对方冻结VisibilityR1的NightElement原type0/null、高细节OnEnable→Refresh/GetComponent/SpriteName、playing OnDisable→Unload。原IsRuntimeLoad明确true中性预览配置，不声称原世界运行态；不调用世界昼夜Show/Hide，保原prefab激活。未知Night分支或AssetManager请求均使捕帧失败，每帧检查、probe记录计数。原R4 Particle/Simple与SortingLayer原程序集保留，4个排序实例仍原BuildingLightCustom。对方冻结manifest及NightElement源码SHA在R6 semantic-source，未改对方工程或拿其锁20的APK直接录本窗根。每个新根仍待原生+实际GIF自验，宿主编译不等于验收。

## 资源约束与两条未解线

mac13刚发生输出归档写满（对方Night20 artifact失败），freeDisk12:42约0.90GiB→12:55约1.56GiB→12:57约0.95GiB。当前仅跑上述3短根，**暂不开Night5或其它大PNG批**；盯freeDisk/最终artifact并向leader报告，不能只有job passed就假称文件已回收。不清对方workspace/文件。下一次开机前fresh devices+worker普通空槽+lease，队列>15min仅取消自己。

R5同机位昼夜A042517-581901/B043311-e6d5af均passed/verify、卸载归还12:35:42，原PNG已看，单切_IsDayTime0→1仍未救1564黑轮廓/1387分离影，**不是修好方案**。完整[方法与负结果](R5昼夜原Shader_续做.md)、[同机位证据](R5昼夜同机位原PNG对照.json)。追加原GLSL只读提取：E/原Shader诊断/MeshBlack_R5/proof.json与DistortionBlack_R5/proof.json；原GlobalPlanarShadow依_MainLightPosition和根高度等原材质参数，尚未定位哪个具体输入缺失；原Distort_2Layer只取_MainTex/_DistTex/_Mask，不应凭名字猜需要抓屏RT。没有替Shader、涂色、删影或改源。

未知5仍保原理由，不猜静态；LW前半122已收口。当前续做生成器用本v3，旧v2/day_phase会写历史设备态，不要无脑运行。jobs/范围与进度持续用，所有报审manifest冻结；网页只夜班写。

## 历史方法链（以下当下计数/设备时刻均为历史）

'''
p=D/'接管_续做.md';old=p.read_text(encoding='utf-8');marker='# SS后半唯一续做入口';assert marker in old;p.write_text(text+old[old.index(marker):],encoding='utf-8');scope=read(D/'范围与进度.json');scope.update(at=now,next_work='Collect own_material3_full045533-e4b398/R52 due13:20; confirm artifact/uninstall/return then encode/review. Night5R6 built/frozen but NOT submitted, Mac disk low. Count30 self/ready0;61 remain. Source-null mesh2 unresolved; R5 day input negative.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'handoff':str(p),'native_job':active['native_job'],'state':status['state'],'qualified':scope['qualified_count']},ensure_ascii=False))
