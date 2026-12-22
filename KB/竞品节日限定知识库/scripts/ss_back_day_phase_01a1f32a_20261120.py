"""Persist current R5 experiment without changing frozen delivery manifests."""
import json
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
jobs=read(D/'作业.json')['jobs'];plan=read(D/'日间Shader三根同机位校准计划_R5.json')
for r in plan['records']:
 r['job']=jobs.get('own_daycal_'+r['mode'],{}).get('native_job')
(D/'日间Shader三根同机位校准计划_R5.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
phase='''# R5 原Shader昼夜校准：当前入口

更新时间 AT。自验30、ready0、待leader30；当前有效91，未交61。校准不计新增。

1564原Sprite蓝绿粉色、Renderer初色白、原clip无SpriteRenderer颜色绑定；不是直接把黑色贴图误当缺材质。原Shader Universal Render Pipeline/SS/2D/TimeCycle Sprite 使用 _IsDayTime 与 _NightBeginTime；旧宿主默认全局0会进入夜间混合。原 DayAndNightModule.SetGlobalDayAndNightParams(direct=true) 的ARM64证据表明原直接设置 beginTime=0，日间值1；不采用猜测的Time-1.2。不修改Shader、贴图、材质或原动画。

证据在 E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/昼夜全局_原ARM64.txt、昼夜全局_原调用链.json；原Shader诊断/TimeCycleSprite/platform9_segment0_glsl0.glsl。GLSL只是从原m_PlayerSubPrograms压缩段提取用于阅读，未作为替换Shader。1564原Sprite证据在原Sprite颜色诊断/29201564/原Sprite与颜色_证据.json；别重跑覆盖已绑定SHA。

隔离工程 E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectDayR5，12:24编译Succeeded/0 errors/exit0，APK SHA b281c2a6b8746ce5528ee1406fe4d6ac0b0c9cbc8a355de78f5daf2957ccc6d5。R5沿用R4原脚本链，只增加可核查的原昼夜全局输入与固定旧机位/原速预演选项。无GUI改动。

两组严格同APK/同原bundle/同机位/同预演：1564预演155帧，1387预演87帧，1145参考预演0；原速12fps再录6秒。requests只差neutralDayPreview。A legacy0原生20261120-042517-581901与B day1原生20261120-043311-e6d5af均passed/verify/取回、卸工具Success，R52分别12:32:44和12:35:42归还，当前无设备占用。

**实际对照未救回黑轮廓/分离黑影，不能将R5称为修好。** 已看同机位原PNG四区间接触表与1564原768px帧36。[对照证明](R5昼夜同机位原PNG对照.json)、[原PNG接触表](R5昼夜同机位原PNG接触表.png)。色彩略有差异但上述缺口仍在，停止重复昼夜试录。下一步查原网格/阴影Shader而非继续只盯Sprite：1564另有原anim/fbx_2026anniversary_music_3.0_girl/body使用NexgenDragon/Exploration/Matcap Simple；1387多个网格第二材质使用NexgenDragon/GlobalPlanarShadow。原GLSL已只读提取到E/原Shader诊断/MeshBlack_R5/proof.json，未改运行时。GlobalPlanarShadow原公式依_MainLightPosition、原材质_Direction/_CustomShadowDirection及_ShadowHeightFollowRoot/_ShadowRootHeight/_ShadowRootScaleY；尚未确认具体缺失输入，不能猜参数、删影或改源材质。

计划与输入SHA见[校准计划](日间Shader三根同机位校准计划_R5.json)，作业登记见[作业](作业.json)。6秒明确仅校准，freeze禁止将其当完整周期。若日间确实恢复原Sprite颜色，再另录1564完整60秒与1387完整13.333秒；新环境字段写入卡片/详情。旧30份冻结报审不改写，未知5条不凭昼夜假说草率改判，Night20让渡仍有效。

注意：checkpoint_v2的历史当下段在12:00；本节时间更新，优先本节。下次运行旧生成器前需集成本节或立即重新运行ss_back_day_phase，避免把设备状态回退成无活跃。后续实时状态以AWM和本地lease为准。

'''.replace('AT',datetime.now().astimezone().isoformat())
(D/'R5昼夜原Shader_续做.md').write_text(phase,encoding='utf-8')
p=D/'接管_续做.md';text=p.read_text(encoding='utf-8');marker='# SS后半唯一续做入口';assert marker in text;p.write_text(phase+text[text.index(marker):],encoding='utf-8')
scope=read(D/'范围与进度.json');scope['next_work']='R5 A/B both passed/verify/collected/uninstalled and R52 returned12:35:42. Actual PNG confirms day input alone does not resolve black silhouette or detached shadow. Audit mesh MatcapSimple and GlobalPlanarShadow original inputs; no guessed source edits. Diagnostic6s not full delivery. Count30 self/ready0; remaining61, Night20 delegated.';scope['at']=datetime.now().astimezone().isoformat();(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
print(str(D/'R5昼夜原Shader_续做.md'))
