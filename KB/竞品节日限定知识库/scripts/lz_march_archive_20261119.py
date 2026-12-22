"""Freeze the LastZ staging tranche and write its single takeover entry."""
import json,hashlib,subprocess,sys
from pathlib import Path
from datetime import datetime
from lz_march_delivery_20261119 import C,OUT,ART,ROOT,sha,write
def main():
 p=OUT/'交付清单.json';d=json.loads(p.read_text(encoding='utf-8'));rows=d['records'];assert len(rows)==15 and all(r['body_original_run_accepted'] for r in rows)
 first=json.loads((OUT/'首批10款_交接.json').read_text(encoding='utf-8'));first.update(body_original_run_accepted_count=10,full_effects_gap_count=sum(not r['source_initial_visible_component_set_complete'] for r in first['records']));write(OUT/'首批10款_交接.json',first)
 files=json.loads((C/'source_files.json').read_text(encoding='utf-8'))
 for source in files.values():assert sha(Path(source['path']))==source['sha256']
 physical=[]
 for r in rows:
  assert sha(Path(r['gif']))==r['gif_sha256'];physical.append({'id':r['id'],'path':r['gif'],'sha256':r['gif_sha256'],'bytes':Path(r['gif']).stat().st_size})
 write(OUT/'交付冻结.json',{'at':datetime.now().astimezone().isoformat(),'records':physical,'source_bundle_files':files,'staging_manifest_sha256':sha(p),'web_modified':False,'no_source_download':True,'scope':'15常规车原本体run GIF；已知缺失的地面Trail/41PS不算完整表现通过'})
 md=['# Last Z 15款常规战车：离线原行进 GIF 交接','',
 '接手人最需要知道：哪些 GIF 可用于展示原本体行进、哪些仍缺效果，以及如何按原表 ID 接库。',
 '', '当前交付：15款/1,248帧，512×512，源30fps，周期1.2～4秒；每款都有GIF、JSON、首帧、中帧及全周期接触表。15款本体原run经逐款目视和机器检查；完整游戏表现仍有下述缺口，leader待复核。',
 '', '3款征服者（50001/50005/50009）：已知初始可见组件齐全。11款：本体原run通过、轮胎地面尾迹未渲染。50016毁灭者-ex Up2：另缺41个原初始激活、Emission及Renderer开启的粒子节点，仅作本体候选。全部原type_gain=1，应列默认获取；不是15款节日/付费皮肤。同名升级款依model与ID分别绑定，不能因名称相同共用GIF。',
 '', '入口：[总清单](交付清单.json) · [首批10款](首批10款_交接.json) · [验收结果](验收结果.json) · [冻结SHA](交付冻结.json)。首中帧表在美术资产/审查接触表/20261119/LastZ_15款_首中帧_20261119.png。',
 '', '| ID | 原名 / 精确world根 | 周期 | 帧数 | 资格与缺口 |','|---|---|---:|---:|---|']
 for r in rows:md.append(f"| {r['id']} | {r['name']} / `{r['model']}` | {r['duration_seconds']}秒 | {r['gif_frames']} | {r['qualification']} |")
 md+=['','## 决策与复用','',
 '固定链：decoration.csv原ID/model_world → APK内main_prefabs_march原GameObject → 原SimpleAnimation.m_States.run → 原AnimationClip/Avatar → 原Mesh顶点/UV/索引/骨索引与权重/bindpose → 原Texture2D与材质参数 → 原祖先TRS逐帧离线蒙皮 → 全周期固定斜俯视镜头 → GIF。直接从原包取网格，避开成品GLB丢蒙皮/丢履带与统一猜旋转的问题。',
 '', '原包未改、没有下载新APK/模型、没有AI补帧。原run按30fps取样，GIF用累计百分秒舍入成30/40ms；每个解码后的10ms时间片与源量化帧逐项一致。原材质OffsetX/OffsetY/SheetAnimation开关保留；未编造履带UV速度，原骨骼/车轮动作来自原run，宿主运行时额外UV设置仍未证。',
 '', '全部初始可见网格保留；原PlaneShadowOnly投影pass、原shadow/low_shadow及地图UI标记单列场景辅助项，不当作主体。源码链每根使用真实原祖先TRS与Avatar路径hash，不用全局+90°补丁或skins[0]。原静态/蒙皮两类Mesh及多mesh原位置分别处理。',
 '', '材质修复：004车系原SrcBlend=5、DstBlend=10（SrcAlpha/OneMinusSrcAlpha），初版漏Alpha产生黑底；r2接源Alpha但DITHERED有颗粒，最终r3用BLENDED。交付只引用r3；修前帧留在D盘作历史，不能接库。透明图必须先合成纯色再看，直接RGB显示会露出透明像素残色。当前为原albedo离线还原，不宣称原Unity Shader、场景光照和原客户端相机等价。',
 '', '验收已重新读取15份GIF/逐款源证据SHA；检查1,248原帧Alpha边界无裁切、全部解码帧四角纯底、动态帧变化与总周期；全部15份全周期接触表均已亲眼查看。leader尚未审，不填leader_verdict通过。',
 '', '## 冷启动与换款','',
 f'原源与中间结果：`{C}`。原APK出处、zip member、bundle依赖及逐文件SHA见inventory.json / cab_to_member.json / source_files.json。源目录只从本地APK挑出所需bundle；无整包解压。',
 '', '脚本同在KB/竞品节日限定知识库/scripts：lz_march_native_20261119.py（inventory/index/prepare）；lz_march_blender_20261119.py（Blender batch；参数为精确model）；lz_march_delivery_20261119.py（编码）；lz_march_review_20261119.py（人工逐款看过后才运行）；lz_march_archive_20261119.py（冻结）。审查脚本会写人工结论，不能用机器跑通代替目视。',
 '', '换款只换原表ID、model_world、原run/Avatar/Mesh/Material/Texture引用；骨架求值、源TRS、全帧取景、原帧时间轴和审查方法复用。新原包先核版本/引用，不复用旧CAB映射。',
 '', '## 未决与主窗口下一步','',
 '夜班是网页唯一写入方；本窗口未改网页、overlay、索引，也未操作Dark War/AWM/共享Unity。由leader通知夜班按逐款key接库，保留默认获取与缺口标签。不能把15款本体GIF计为15款完整表现完成。需要完整表现时补12款地面Trail与50016粒子，当前离线脚本没有Unity粒子宿主，不伪造替代；原资源与源节点证据均已留齐。',
 '', 'S4恐龙40005/40006/40007依当前分工另列后做，本批未计数。',
 '', '目录状态：本目录15份GIF为本体原run的当前交付；D盘frames_alpha_r3为004车系最终原帧，frames_alpha_r2与004的旧frames为废弃修前证据（保留，不删除）；其余frames仍为当前源帧。Blender已退出，未建立后台自动续跑。']
 (OUT/'README.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
 print(json.dumps({'entry':str(OUT/'README.md'),'source_bundles_verified':len(files),'gif_count':len(rows),'frozen':str(OUT/'交付冻结.json')},ensure_ascii=False))
if __name__=='__main__':main()
