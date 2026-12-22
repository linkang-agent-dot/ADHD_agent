"""Freeze existing DW delivery pointers for the producer; never render or attach."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
OUT=ART/'交付暂存/DW_移交_20261119';OUT.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
registry={};missing=[]
def freeze(p,role,expected=None,required=True):
    p=Path(p)
    if not p.is_file():
        missing.append({'path':str(p),'role':role,'status':'未取到'})
        if required:raise AssertionError('Required handoff input missing: '+str(p))
        return None
    digest=sha(p);assert not expected or digest==expected,('SHA changed',str(p))
    if str(p) not in registry:registry[str(p)]={'path':str(p),'sha256':digest,'bytes':p.stat().st_size,'roles':[]}
    if role not in registry[str(p)]['roles']:registry[str(p)]['roles'].append(role)
    return registry[str(p)]
coverage_path=ART/'DW_35配置原动作GIF_覆盖与余项_20261119.json';coverage=load(coverage_path)
assert coverage['world_roots']==coverage['online_roots']==33 and coverage['source_configurations']==35
freeze(coverage_path,'已上线33根覆盖入口')
index_path=ART/'八款游戏皮肤索引.json';index_data=load(index_path);index={r['key']:r for r in index_data['records']}
dw=[r for r in index.values() if r['game']=='Dark War' and r['kind']=='行军外观'];assert len(dw)==35
freeze(index_path,'本次只读索引快照；活跃文件，不可据旧SHA直接apply')
roots=[]
for c in coverage['records']:
    rows=[r for r in dw if r['resource_keys'].get('model_world')==c['model']];assert rows
    candidate=freeze(c['gif'],'已上线原run GIF，禁止覆盖',c['gif_sha256'])
    for row in rows:assert sha(row['preview_image']['path'])==candidate['sha256']
    source_manifest=freeze(c['source_manifest'],'原候选/批次来源JSON')
    reviews=[r['march_motion_review'] for r in rows]
    roots.append({'model':c['model'],'records':[{'key':r['key'],'name':r['name'],'is_default':r.get('is_default'),'default_reference_only':r.get('default_reference_only',False)} for r in rows],
        'gif':candidate,'frames':c['frames'],'source_manifest':source_manifest,'already_online':True,'needs_reattachment':False,
        'default_reference':c['default_reference'],'complete_visible_appearance':all(r['complete_visible_appearance'] for r in reviews),
        'pending_effects':list(dict.fromkeys(e for r in reviews for e in (r.get('pending_effects') or []))),
        'particle_branches_unrestored':max((r['active_visible_particle_branches_unrestored'] for r in reviews if isinstance(r.get('active_visible_particle_branches_unrestored'),int)),default=None),
        'trails_unrestored':max((r['initial_enabled_trails_unrestored'] for r in reviews if isinstance(r.get('initial_enabled_trails_unrestored'),int)),default=None),
        'source_pending_fields_raw':[{'key':row['key'],**{k:review.get(k) for k in ['active_visible_particle_branches_unrestored','initial_enabled_trails_unrestored','extra_animators_unrestored','material_features_pending']}} for row,review in zip(rows,reviews)],
        'null_semantics':'原字段null为未取到，保留null，不转换成零缺口。'})
assert len(roots)==33 and sum(r['frames'] for r in roots)==2197
complete=sum(r['complete_visible_appearance'] for r in roots);assert complete==11
producer=ART/'交付暂存/DW_20261119/01a1f316_夜班';r2_path=producer/'补网格_r2_清单.json';r2=load(r2_path);assert isinstance(r2,list) and len(r2)==4
freeze(r2_path,'接手窗口当前r2候选唯一入口，不代表leader完整验收')
r2_rows=[]
for r in r2:
    assert r['revision']=='r2' and not r['complete_visible_appearance'] and not r['ready_for_full_appearance']
    asset=freeze(r['gif'],'接手窗口r2补件候选GIF',r['gif_sha256']);evidence=freeze(r['source_evidence'],'r2原网格/Shader/时间轴证据')
    r2_rows.append({'model':r['model'],'name':r['name'],'gif':asset,'source_evidence':evidence,'remaining_particle_systems':r['remaining_particle_systems'],'restored_independent_meshes':len(r['restored_fx_meshes']),'ready_for_partial_review':r['ready_for_partial_review'],'ready_for_full_appearance':False,'qualification':r['qualification']})
methods=[ART/'DW_单rig离线候选_方法与接管_20261119.md',ART/'DW_两根原生蒙皮与童话接管_20261119.md',ART/'行军动作还原/DW_多rig_20261119_离线接管.md',ART/'DW_原行军GIF_批2_交付与接管_20261119.md',producer/'夜班接管.md']
for p in methods:freeze(p,'方法与接管入口；以最新生产者文档为准')
for p in [ART/'DW_两根原生蒙皮与童话候选_20261119.json',CACHE/'dark_war_survival/march_motion/batch_20261119_multirig/source_r2/candidate_batch_source_r2_next5_frozen_20261119.json',ART/'行军动作还原/混合附件器_apply_26根_20261119.json']:
    freeze(p,'原8根/GPU/多rig冻结候选与原附件回执')
publication=ART/'已批增量4_线上交付_20261119.json';pub=load(publication);assert pub['published'];freeze(publication,'当前网页通过回执')
freeze(ART/'AWM特效补录/DW当前版_取包阻塞与接管_20261119.md','当前原包403及未安装回执')
freeze(ART/'AWM特效补录/DW当前包_2039_job_verify.json','原包前置job源码匹配回执')
now=datetime.now().astimezone().isoformat();snapshot={'at':now,'goal':'01a1f316接DW余项及AWM特效线；01a1ef08仅网页接库批验，已上线主体不重做','producer':'01a1f316','sole_web_writer':'01a1ef08-691e-78f2-a20e-5c4421016f27','counts':{'configurations':35,'online_world_roots':33,'frames':2197,'complete_initial_appearance_roots':complete,'partial_effect_roots':33-complete,'unattached_old_roots':0,'new_r2_candidates':4,'new_r2_complete_A_B_C':[0,0,0]},'current_page_sha256':pub['page_sha256'],'roots':roots,'incoming_r2_partial_candidates':r2_rows,'source_cache_roots':[str(CACHE/'dark_war_survival/march_motion/batch_20261119_single_rig'),str(CACHE/'dark_war_survival/march_motion/batch_20261119_multirig/source_r2')],'methods':list(map(str,methods)),'AWM':{'DW_current_package':'1.250.672/code1636 not fully obtained; public source HTTP403','current_install_attempts_by_this_window':0,'current_version_retry_consumed_by_this_window':False,'our_devices_held':0,'S21_released':True,'lease_does_not_transfer_automatically':True,'producer_must_recheck_own_prior_attempts':True},'web_or_media_modified':False,'missing':missing}
(OUT/'交接快照.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
freeze(OUT/'交接快照.json','本轮交接快照')
(OUT/'冻结SHA_20261119.json').write_text(json.dumps({'at':now,'scope':'本轮明确列出的已上线GIF/原候选JSON/方法及r2候选；不扫描或复制整包','files':list(registry.values()),'missing':missing},ensure_ascii=False,indent=2),encoding='utf-8')
table=['| world根 / 名称 | 原帧 | 当前状态 | 已上线GIF冻结SHA |','|---|---:|---|---|']
for r in roots:table.append(f"| `{r['model']}` / {'、'.join(x['name'] for x in r['records'])} | {r['frames']} | {'默认参考' if r['default_reference'] else '已知初始可见表现通过' if r['complete_visible_appearance'] else '随附效果待补'} | `{r['gif']['sha256']}` |")
text=f'''# DW余项移交：01a1f316制作，01a1ef08仅接库

{now}。目标：接手后直接补真实缺口，保留已经上线的原动作与冻结字节，不重复渲染。

**当前33个world根／35配置／2197帧已全部上线。** 18:15派单里的“批2十根先上、另8根未接”均已在后续批次收口，当前未接旧根0。11根已知初始可见表现通过，22根随附效果仍缺；不是33根完整原客户端效果全部通过。夜班01a1ef08从本次指令起只做网页＋接库＋批验收，DW剩余制作及AWM补特效交01a1f316。

## 先拿这三份

- [逐根路径、原源JSON、缺口快照](交接快照.json)：33根媒体位置、35原ID及别名、默认标志、PS／Trail／额外Animator／材质分支缺口。
- [本轮fresh冻结SHA](冻结SHA_20261119.json)：{len(registry)}个明确文件逐个核SHA；GIF和源清单只引用，不搬动、不删除、不覆盖。索引、方法文档属于活跃文件，旧SHA用于审计，不能当作以后apply口令。
- [接手窗口当前夜班入口](../DW_20261119/01a1f316_夜班/夜班接管.md)：19:56重新授权后已有4款r2补网格候选；唯一当前候选清单为`../DW_20261119/01a1f316_夜班/补网格_r2_清单.json`。旧r1颜色／尺度错误已自验退回，别接旧版。

## 制作方法与禁止返工点

原表ID／model_world → 原world prefab → 精确SimpleAnimation.run PPtr → 原Clip／Avatar或真实Transform层级 → 原顶点／UV／骨权重／bindpose＋每款祖先TRS → 原采样率完整周期GIF。不能全局猜+90°、不能所有款硬套skins[0]，PathID用字符串。原clip周期与UV组合展示时长分字段，不能倍速凑周期。

单rig、四Transform、原履带及缺蒙皮修复见`../../DW_单rig离线候选_方法与接管_20261119.md`；GPU默认／PurpleBoss／童话见`../../DW_两根原生蒙皮与童话接管_20261119.md`；多rig见`../../行军动作还原/DW_多rig_20261119_离线接管.md`。原8根冻结JSON的精确位置及SHA已列冻结清单；它们均已上线，无需重渲或再接。

原GPU资产5007906507482085190是GPUSkinningAnimation，run内嵌index4/6，不伪装AnimationClip。默认WorldTroop两原表别名及is_default原值保留，默认参考不计新皮肤。其他共享根也保留原表别名，不按同名乱绑图。

## 实际余项与候选状态

原PS须匹配宿主；2022.3.61f1c1播放器对2021.3.58f1源包已证loaded0/18，别重复同一路，不恢复AWM Editor或共享Unity。先按原层级激活、Emission、Renderer等实际状态判缺口，不拿PS总数当可见缺失数。

接手窗已完成r2独立网格候选：荣耀蒸汽号4、汉堡餐车2、探索者潜艇1、童话速递4，共11网格；仍分别缺3／7／5／10原PS，四款均不计完整合格B，尚非新的已审完整批次。源网格颜色UNorm8(format2)除255、浮点format0保持；原GLES按keyword精确选程序，不能拿大blob正则位置猜分支；Blender运算移植不宣称Unity光栅／混合等价。原33根封面冻结字节不覆盖。

## AWM补特效线一起交接

DW当前672/code1636完整包源403，原客户端本窗未安装／启动，唯一当前版试机额度本窗未消耗；S21已归还，设备占用0。此前job20261119-123902-ba269e仅取包前置，passed不等于进游戏。详情见`../../AWM特效补录/DW当前版_取包阻塞与接管_20261119.md`。

本机partial含随机分段，已验598638592字节，禁止curl -C；源恢复后按`.parallel-ranges.json`续，完整ZIP CRC／版本／SHA过后才可用。登记不自动转移；接手先查自己历史试机额度及空闲设备，再登记，仅正常免费流程，不碰真实账号／购买／网络，不抢job／镜像。Last Z已经用过其唯一原客户端重试，停Loading后卸包还机，别借本次DW移交重置LZ次数。LA随队UAV不是独立C，城上Aura不是行军特效，不能拿别家相似效果冒补DW。

## 交给网页写者的包

继续放`交付暂存/DW_<日期>/`，逐key JSON给名称、原源路径／SHA、完整周期／帧数、恢复内容、未完PS／Trail等、默认或别名分账和接触表。完整合格、主体通过待效果、近似／节选参考必须分开，待审候选不能报合格。已审后由leader通知01a1ef08接库，不写网页／overlay／索引。

网页每批只对新增／改动key跑online check-copy＋GUI；全站回归每3批或2小时一次。D<5GiB停大图／渲染并按已批auto只清直接档，需确认档不删；Blender按全机内存余量，余RAM≥3GiB。

## 已上线逐根冻结表

'''+ '\n'.join(table)+'\n'
(OUT/'README.md').write_text(text,encoding='utf-8')
print(json.dumps({'handoff':str(OUT/'README.md'),'roots':len(roots),'frames':2197,'complete':complete,'partial':33-complete,'frozen_files':len(registry),'missing':missing,'web_or_media_modified':False},ensure_ascii=False))
