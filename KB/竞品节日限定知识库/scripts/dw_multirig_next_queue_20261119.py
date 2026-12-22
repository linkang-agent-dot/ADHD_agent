"""Freeze small next-batch metadata and verify immutable first-three receipts."""
from datetime import datetime
import shutil
from dw_multirig_batch_20261119 import ROOT,OUT,read,write,sha

prepared=read(OUT/'prepared.json')['records']
diagnostics={r['model']:r for r in read(OUT/'basis_diagnostics.json')}
cpu={r['model']:r for r in read(OUT/'cpu_skinning_diagnostic.json')['records']}
first=read(OUT/'candidate_batch_3_review_20261119.json')
verified=[]
for r in first['records']:
    for path,expected in r['frozen_files_sha256'].items():
        actual=sha(path);assert actual==expected,(path,expected,actual)
        verified.append({'path':path,'sha256':actual})
queue=[]
for r in prepared:
    if r['model'] not in ['WorldTroopSkin_Dog','WorldTroopSkin_ChristmasAct']:continue
    fits=diagnostics[r['model']]['skins'];skin_nodes=[{j['node'] for j in s['joint_map']} for s in r['skins']]
    assert all(not(a&b) for i,a in enumerate(skin_nodes) for b in skin_nodes[i+1:])
    assert all(s['native']['relative_max_error']<1e-4 for s in fits)
    checks=cpu[r['model']]['skins'];assert all(len(s['comparison_to_exported_glb'])==4 for s in checks)
    assert max(v['relative_max'] for s in checks for v in s['comparison_to_exported_glb'])<1e-5
    queue.append({'key':r['key'],'name':r['name'],'model':r['model'],'source_glb':r['source_glb'],'source_clip_id':r['source_clip_id'],'original_duration_seconds':r['source_duration_seconds'],'source_avatar_id':r['source_avatar_id'],'source_actor_path':r['actor_path'],'per_skin_world_basis':[{k:v for k,v in s.items() if k!='nodes'} for s in fits],'rig_node_sets_are_disjoint':True,'rigid_fit_scope':'Each source skin separately, no common holder and no affine correction. Preserve original mesh/armature association.','cpu_validation':checks,'status':'staged_rig_basis_and_CPU_samples_only_no_blender_no_new_preview','complete_game_presentation_accepted':False})
result={'created_at':datetime.now().astimezone().isoformat(),'records':queue,'frozen_first_three_manifest':str(OUT/'candidate_batch_3_review_20261119.json'),'frozen_files_verified':verified,'D_free_GiB':shutil.disk_usage('D:/').free/2**30,'render_authorized':False,'stop_reason':'D below 5GiB and parent reclaimed render queue; new explicit render-go and disk clearance required','images_written':False,'gallery_modified':False,'remaining_issues':{'WorldTroopSkin_TuZi':'static egg skin1 position disagrees with absolute original Mesh bindpose CPU skinning by 0.310464 of egg extent; source native and Avatar bone matrices agree. Keep frozen original candidate unchanged; do not mark geometry exact.','WorldTroopSkin_ShuiShangMoTuoMao':'Cat has per-skin joint fit but CPU mesh disagreement about 0.00114 extent; not promoted to stable queue.','other_five':'ChristmasMoto, KongLong, Vip, EasterRocket, HaiLi: at least one rig rest fit is unverified/underdetermined. Do not use affine or relaxed thresholds.'}}
write(OUT/'next_two_per_rig_queue_20261119.json',result)
write(OUT/'frozen_three_hash_verification_20261119.json',{'at':result['created_at'],'verified':verified,'count':len(verified),'all_pass':True})
note=ROOT/'美术资产/行军动作还原/DW_多rig_20261119_离线接管.md'
note.write_text('''# DW 多骨架原行进还原：离线接管

目标：原 world 主体、所有对应 skin、原 run、玩家斜俯视整周期可辨；原资源候选由主窗口审查后入库。本 worker 不改网页。

## 当前可审查产物

- 11 款精确源输入已备齐，排除已有 GLB 无绑定网格的 40003 炼狱巨人。
- 3 款候选已冻结：萝卜麦昆 TuZi（4 skin，30 帧/1 秒）、小美人鱼 Mermaid（6 skin，90 帧/3 秒）、南瓜装甲车 NanGua（2 skin，18 帧/0.6 秒）。原时间轴 10ms 解码校验、全帧表和中文首中帧表已完成；此次重新核对冻结文件 SHA 全通过。
- 冻结清单：`D:\\gamelab_cache\\skin_catalog_8games_20261117\\dark_war_survival\\march_motion\\batch_20261119_multirig\\candidate_batch_3_review_20261119.json`。同目录 `frozen_three_hash_verification_20261119.json` 是本轮重新校验。
- 原 Shader/额外 FX 尚未完整恢复：TuZi 初始有效发射且 Renderer 启用 PS=5；Mermaid PS=16，额外 FX Animator=1；NanGua PS=0。每款均有源 legacy Animation，具体原引用见 `visible_parts_audit.json`。PS 总数不作为缺失可见 FX 数；主窗口判断候选完整度。

## 数学基准与明确缺口

`scripts/dw_multirig_cpu_skinning_20261119.py` 从缓存/APK 的单独小成员读取原 Mesh，原 m_BoneNameHashes 经 CRC32 找到原路径，按原骨索引顺序使用 bindpose。绝对蒙皮为 `sum(weight * bone_world(t) * bindpose * vertex)`；绝不按 GLB joint 数组次序套源索引。无权重流且 channel13 是每顶点唯一骨索引时，只采用源刚性单影响的隐式单位权重。所有计算在内存，只有 `cpu_skinning_diagnostic.json` 小 JSON。

- Mermaid 六 skin、NanGua 两 skin 在静态原姿态、t0、中点、末点与源 Mesh CPU 对照约 2e-6 以内；这是几何诊断，不宣称 Shader/FX 还原。
- TuZi 三 skin 约 5.5e-5 以内，但原静态蛋 skin1 的保留 GLB 位置与源 Mesh 绝对蒙皮相差 0.310464 个蛋包围尺度。原完整网格和静态事实保持；该位置疑点未解决，不把此款算作源几何完全等价，不改已有冻结文件。
- Dog 两 skin、ChristmasAct 三 skin 各自刚体关节拟合通过，CPU 四时点抽样均约 2e-6 以内，各 skin 的 GLB 关节节点互不重叠。`next_two_per_rig_queue_20261119.json` 已备源输入、各 skin 精确矩阵和诊断，尚未改渲染器/未出图。不能把各 skin 强套共同 holder。
- ShuiShangMoTuoMao 猫的关节拟合虽过，但 Mesh CPU 对照约 0.00114，未进入稳定队列。
- ChristmasMoto、KongLong、Vip、EasterRocket、HaiLi 各有 rest 基准未过或单点欠定，不用仿射/宽阈值凑数。

## 下一轮做法

1. 先解决 D 盘空间条件并取得主窗口明确 render-go；不删缓存。D<5GiB 停大图、批渲染、资源获取。当前 Blender 已退出，无真机/Unity/AWM。
2. 优先把 Dog、ChristmasAct 的各独立 rig 分别接原世界基准，保留所有 Mesh 与原 run；逐帧、全周期、中文接触表复核后交主窗口。
3. 剩余 rest/bind 不一致项可考虑从原 Mesh/原骨架/原 bindpose 重建 GLB，复用既有原材质贴图。先用 Mermaid/NanGua 的 CPU 几何误差作回归基准；这只是后续推荐，尚未写大 GLB、未渲染，禁止把方案当作已解决。

## 冻结与写入边界

`candidate_batch_3_review_20261119.json` 及其 GIF、原 GLB、samples、evidence、全帧表、冻结首中帧表保持不可变。`world_basis_fit.json`、`visible_parts_audit.json` 被冻结清单引用，不原地覆盖；新批用新文件名。主网页、主索引、overlay 只由主窗口写。
''',encoding='utf-8')
print({'staged_models':len(prepared),'staged_skins':sum(len(r['skins']) for r in prepared),'candidate_models':len(first['records']),'frozen_files_checked':len(verified),'next_queue_models':len(queue),'handoff':str(note),'D_free_GiB':result['D_free_GiB']})
