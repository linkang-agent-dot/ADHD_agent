"""Small staged queue and current handoff; never launches a renderer."""
from datetime import datetime
from pathlib import Path
from dw_multirig_batch_20261119 import ROOT,OUT,read,write,sha
from dw_multirig_source_revision_20261119 import REV
from dw_multirig_r2_batch_20261119 import visibility

assert not (REV/'candidate_batch_source_r2_next5_frozen_20261119.json').exists(),'This CPU staging queue is historical; second five are frozen. Read frozen manifest/current handoff instead.'
models=['WorldTroopSkin_KongLong','WorldTroopSkin_Vip','WorldTroopSkin_EasterRocket','WorldTroopSkin_HaiLiXingJunChe','WorldTroopSkin_ShuiShangMoTuoMao'];records=[]
for model in models:
    folder=REV/model;manifest=folder/'source_r2_manifest.json';m=read(manifest);assert sha(m['glb'])==m['glb_sha256'];assert max(v['cpu_four_pose_coordinate_roundtrip_max_error'] for v in m['mesh_sources'])<1e-10
    records.append({**m,'stage':'source_mesh_bindpose_absolute_run_rebuilt_CPU_only_not_imported_not_rendered','candidate_GIF_exists':False,'source_visibility':visibility(model),'staged_files_sha256':{str(manifest):sha(manifest),m['glb']:sha(m['glb'])},'render_go_required':True})
target=REV/'next_five_source_mesh_queue_20261119.json';write(target,{'at':datetime.now().astimezone().isoformat(),'records':records,'count':len(records),'skins':sum(len(r['mesh_sources']) for r in records),'GPU_used':False,'awaiting':'Parent explicit render-go after single worker releases GPU; do not replace frozen five models','next_command_after_render_go':'python -X utf8 scripts/dw_multirig_r2_batch_20261119.py --models '+' '.join(models),'freeze_next_batch':'Use a NEW frozen filename and NEW C contact-sheet filename. Existing first-five frozen manifest and files must never be overwritten.'})
note=ROOT/'美术资产/行军动作还原/DW_多rig_20261119_离线接管.md'
note.write_text('''# DW 多骨架原行进：唯一接管入口

目标：完整原 world 主体、所有对应 skin、原 run、玩家斜俯视整周期可辨；源 FX/Shader 缺口按对象列出，不宣称完整客户端表现。只由主窗口写网页。

## 当前执行状态

- **可交第一批**：`D:\\gamelab_cache\\skin_catalog_8games_20261117\\dark_war_survival\\march_motion\\batch_20261119_multirig\\source_r2\\candidate_batch_source_r2_frozen_20261119.json`。5 款、14 个原 Mesh skin（含恢复的 NanGua 履带）。TuZi 30 帧/1 秒、NanGua 450 帧/15 秒展示（原 run 18 帧/0.6 秒）、Dog 18 帧/0.6 秒、ChristmasAct 39 帧/1.3 秒、ChristmasMoto 90 帧/3 秒。
- 中文首中帧：`美术资产/审查接触表/20261119/DW_多rig_source_r2_5款冻结_首中帧_20261119.png`。原 3 款旧 source_basis 清单保留，TuZi/NanGua 已由新 revision 替代；Mermaid 旧冻结仍供主窗口保留。
- **下一批仅 CPU 备齐**：同目录 `next_five_source_mesh_queue_20261119.json`。KongLong 2 skin/30 帧、Vip 3 skin/30 帧、EasterRocket 2 skin/80 帧、HaiLi 2 skin/18 帧、ShuiMao 2 skin/60 帧；新源 GLB、manifest、SHA 和缺口已备，尚未 Blender 导入/未出 GIF，不计完成。
- 当前 worker GPU 已释放给 single；不自行再起 Blender。下一轮由主窗口明确 render-go；每根前 D≥5GiB、空闲 RAM≥3GiB，只有一个 batch。

## 已验证的做法

1. 从原缓存/APK 单独小成员读取原 Mesh、UV、法线、原骨索引/权重、原 bindpose。骨索引必须按原 `m_BoneNameHashes` 经 CRC32 对回原 Avatar/Transform 路径，不能按 GLB joint 数组次序套源索引。
2. 按原 Prefab Animator 祖先 TRS 与原 Avatar/Transform 完整层级，直接建立源骨架；原 run 使用原绝对局部 TRS。没有 Avatar 的 Mermaid/EasterRocket 只用真实源层级适配，不虚构 Avatar 资产。原 GLB 只复用已有材质/贴图。
3. 源刚性单骨：只有明确 channel13 每顶点唯一索引、无 weight 流时采用隐式单位权重；保留每个源顶点的真实骨索引，不能把所有点分给第一个骨骼。
4. Unity→glTF 使用明确 mirrorX，Blender importer 的 +90X 由代数 holder 补偿为原世界玩家方向；不是目测 +90、也不是以仿射/宽阈值修错骨架。
5. 原绝对 CPU 蒙皮 `sum(weight * boneWorld(t) * bindpose * vertex)` 与坐标变换四姿态回归误差<1e-10；Blender 导入后 t0/中/末的全部主体世界 bounds 再与源 CPU 严格核对。随后全原动作周期、原 fps、固定玩家斜俯视出帧，保留首中/全帧表，GIF 按 10ms 时间轴逐段解码对原量化帧比对。

已解决：TuZi 静态蛋旧 GLB 位置偏差改为 118 个原顶点/原 bindpose 的源位置；NanGua 原履带 176 顶点恢复，源 Shader ID+bundle SHA 与已验证 track_r2 GLES 程序一致，UV 速度只用本款 `(0,-0.20000000298)`，Repeat、无关键词、原 One/Zero blend，15 秒组合与 0.6 秒原动作分字段。其他多骨架不再对整款强套单一刚体拟合。

## 完整性边界

冻结5款 `source_visibility` 已将 `remaining_omissions.source_targets`、额外 Animator、legacy Animation 按原作用路径/启用状态/Model3D、Model2D、light 分栏。初始有效发射且 Renderer 启用 PS：TuZi5、NanGua0、Dog0、ChristmasAct9、ChristmasMoto8；各有 legacy1。PS0不等于完整表现。原粒子、额外 Shader、默认 idle/legacy 尚未还原，不宣称原 Unity 渲染等价；主体材质沿原 GLB 的既有近似（含圣诞老人原导出顶点色造成的暗色表现），不要据主体齐全推成完整特效。

## 脚本与冻结边界

- `scripts/dw_multirig_source_readonly_20261119.py`：只读缓存/APK 源对象。
- `scripts/dw_multirig_source_revision_20261119.py`：精确原 Mesh/骨架/绝对 run 构建，资源闸门。
- `scripts/dw_multirig_render_source_r2_20261119.py`：Blender 导入原 CPU 对照、完整周期渲染。
- `scripts/dw_multirig_r2_batch_20261119.py --models ...`：单 batch 顺序渲染、GIF 时间轴验收、接触表。
- `scripts/dw_multirig_r2_freeze_20261119.py`：第一批已冻结；再次调用会拦截，不可重跑覆盖。下一批另取冻结文件名及中文接触表名。

第一批 source_r2 的 GIF、GLB、manifest、evidence、全帧表、首中帧和原履带 PNG 均已列 SHA，任何改动须另 revision。原3款的15个冻结文件 SHA 本轮重新通过。渲染/构建入口已加冻结款防写断言；主网页、overlay、全局索引、设备、项目仓均未动。
''',encoding='utf-8')
print('NEXT5_STAGED',len(records),sum(len(r['mesh_sources']) for r in records),str(target))
