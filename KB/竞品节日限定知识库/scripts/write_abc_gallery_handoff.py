"""Keep the merged ABC instruction authoritative; archive stale scope without deleting media."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
from core_appearance_scope import category,verified_motion
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证'
ap=argparse.ArgumentParser();ap.add_argument('--pending',action='store_true');ap.add_argument('--native-dir',type=Path,default=CACHE/'abc_native_regression_final_20261119');ap.add_argument('--scope-dir',type=Path,default=CACHE/'abc_scope_verification_20261119');ap.add_argument('--gui-manifest',type=Path,default=ROOT/'美术资产/网页验收_ABC三类_20261119/gui-evidence.json');ap.add_argument('--motion-proof',type=Path);ap.add_argument('--motion-batch',type=Path,default=ROOT/'美术资产/DW_行军原动作_批1_20261119.json');a=ap.parse_args()
now=datetime.now().astimezone();stamp=now.strftime('%m月%d日%H:%M');target=CACHE/'demo/index.html'
fx_policy=ROOT/'美术资产/AWM特效补录_口径与接管_20261119.md'
device_policy='本窗专职网页接库批验，不渲染或租机制作；DW与AWM制作交01a1f316，制作窗按ABC标准及各自历史一次额度执行，原MP4/原图留证'
sha=hashlib.sha256(target.read_bytes()).hexdigest()
matrix_path=ROOT/'美术资产/核心三类_进度矩阵_20261119.json';matrix=json.loads(matrix_path.read_text(encoding='utf-8'))
assert matrix['scope']==['主城皮肤','行军皮肤','行军特效']
native_path=a.native_dir/'online-verification.json';abc_path=a.scope_dir/'online-verification.json'
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
motion_path=a.motion_batch;motion=json.loads(motion_path.read_text(encoding='utf-8')) if motion_path.is_file() else None
if not a.pending:
    for folder in [a.native_dir,a.scope_dir]:
        for prefix in ['', 'online-']:
            p=folder/(prefix+'verification.json');d=json.loads(p.read_text(encoding='utf-8'))
            assert d['result']=='PASS' and d['online']==bool(prefix)
            assert all(v['tested_targets'][str(target)]==sha for v in d['views'])
    proof=json.loads(native_path.read_text(encoding='utf-8'));assert len(proof['original_client_previews'])==36 and proof['copy_binding_checked']
    if motion:
        assert a.motion_proof,'DW media needs a fresh motion proof, not just a scope regression'
        mp=json.loads(a.motion_proof.read_text(encoding='utf-8'));assert mp['result']=='PASS' and mp['online'] and mp['page_source_sha256']==sha and mp['configurations']==motion['configurations']
        # Frozen receipts can be included in GUI fingerprints. Publish a companion
        # instead of mutating the exact artifact just exercised by the browser.
        ledger=json.loads(a.gui_manifest.read_text(encoding='utf-8'))
        if str(motion_path) in ledger['targets']:
            motion_path=motion_path.with_name(motion_path.stem+'_线上交付'+motion_path.suffix)
        motion.update(published=True,status='published_online_verified_with_explicit_partial_effects',published_at=now.isoformat(),web_verification=str(a.motion_proof),page_source_sha256=sha,gui_evidence=str(a.gui_manifest));motion_path.write_text(json.dumps(motion,ensure_ascii=False,indent=2),encoding='utf-8')
    matrix.update(online_verified_at=now.isoformat(),web_verification=str(abc_path),page_source_sha256=sha)
    matrix_path.write_text(json.dumps(matrix,ensure_ascii=False,indent=2),encoding='utf-8')
    # Fresh references only; these videos do not count as resource GIF acceptance.
    lookup={r['key']:r for r in records}
    rows=['# LA 已验原客户端参考清单','',f'更新：{now.isoformat()}。本批既有36段原客户端MP4仅作附加参考，不计ABC原资源还原完成。已有4款截图保留；{device_policy}。','', '| ID | 名称 | 原类型 | 秒数 | 凭据 |','|---|---|---|---:|---|']
    for key,duration in sorted(proof['original_client_previews'].items()):
        r=lookup[key];ident=key.rsplit('-',1)[-1];rows.append(f'| {ident} | {r["name"]} | {r["kind"]} | {duration:.3f} | [原屏、原片与来源](原客户端实拍_{ident}.json) |')
    rows+=['',f'本轮线上：`{native_path}`。约20秒观察段不证明已拥有或完整原周期；资源GIF、静图和MP4分栏。']
    (CASE/'已验实拍清单_20261119.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
by_cat={cat:{'source':sum(r['source_configurations'] for r in matrix['matrix'] if r['category']==cat),'gif':sum(r['resource_gif_configurations'] for r in matrix['matrix'] if r['category']==cat),'static':sum(r['verified_static_configurations'] for r in matrix['matrix'] if r['category']==cat)} for cat in ['city','march_skin','march_fx']}
for cat,counts in by_cat.items():counts['produced']=sum(r.get('produced_gif_configurations',r['resource_gif_configurations']) for r in matrix['matrix'] if r['category']==cat)
by_cat['march_skin']['source']=sum(r.get('eligible_source_configurations',r['source_configurations']) for r in matrix['matrix'] if r['category']=='march_skin')
default_examples=sum(r.get('default_example_appearances',0) for r in matrix['matrix'] if r['category']=='march_skin')
dw_produced=len({r['native_resource_key'] for r in records if r['game']=='Dark War' and verified_motion(r) and category(r)=='march_skin'})
cleanup_done=(ROOT/'美术资产/清盘_授权执行回执与待确认_20261119.json').is_file()
gif_files={str(Path(r['preview_image']['path']).resolve()):{'frames':r['preview_image']['frames'],'core':bool(category(r))} for r in records if verified_motion(r)}
gif_total=len(gif_files);gif_frames=sum(r['frames'] for r in gif_files.values());core_gifs=sum(r['core'] for r in gif_files.values());archived_gifs=gif_total-core_gifs
motion_note=f"本批已产{motion['root_gifs']}根/{motion['configurations']}条配置原行进GIF，主体与已知初始可见表现可验{motion['complete_roots']}根、随附效果待补{motion['partial_roots']}根；默认获取/共享默认根另计，不是全部完整游戏特效。" if motion else 'DW离线批正在准备。'
motion_relative=motion_path.relative_to(ROOT/'美术资产').as_posix()
state='本地已改，当前批仍待线上复验，尚不报完成' if a.pending else '本地与线上全回归/复制、8款×3类筛选、390px与登录正反PASS，GUI finish/complete已过'
disk=' / '.join(f'{drive}余{shutil.disk_usage(drive+chr(92)).free/2**30:.2f}GiB' for drive in ['C:','D:'])
def body(prefix):
    link=lambda name,label:f'[{label}]({prefix}{name})'
    return f'''- **最新执行口径：A主城皮肤 / B行军皮肤 / C行军特效**，来自用户手动载入的`CodexDispatch/drafts/20261119_01a1ef08_合并口径_请手动贴.md`。后到的10:00排队旧指令不覆盖本合并口径。{link('外显预览_审查合格标准.md','审查标准')}。
- 网页：{state}；[公司登录图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)。已有11款地图表情保留“已有其他外显”，不再新做；仅本窗口写网页数据。
- **已验资源GIF配置数/来源配置数**：A {by_cat['city']['gif']}/{by_cat['city']['source']}；B {by_cat['march_skin']['gif']}/{by_cat['march_skin']['source']}；C {by_cat['march_fx']['gif']}/{by_cat['march_fx']['source']}；GIF已产配置数分别{by_cat['city']['produced']}/{by_cat['march_skin']['produced']}/{by_cat['march_fx']['produced']}，效果待补不算完整通过。已验静图分别{by_cat['city']['static']}/{by_cat['march_skin']['static']}/{by_cat['march_fx']['static']}。{link('核心三类_进度矩阵_20261119.json','8款×3类矩阵')}。现有源GIF总{gif_total}款/{gif_frames}帧，其中{archived_gifs}款表情为归档；36段MP4仅详情参考。
- {motion_note} {link(motion_relative,'当前批逐根来源、原周期与缺口')}；DW累计已产{dw_produced}/33个world根，首中帧与完整周期见`审查接触表/20261119/`。源clip周期与组合展示时长分别记录。
- 默认行军方法样例{default_examples}款单列，未计入B皮肤完成。{link('行军皮肤与默认样例_分账_20261119.json','默认/皮肤分账')}；{link('核心三类_has_dynamic_缓存扫描_20261119.md','has_dynamic原源清单与缺口')}；{link('分类样例_B2_B3_C1_交接_20261119.md','分类样例与待补')}。
- 主城按原prefab/粒子/Animator/Timeline/Spine/UV序列证据判动态，有动态才出GIF；静图须玩家视角、干净背景和无动态证据。行军皮肤一律原行进GIF，2D用原world序列。行军特效必须挂默认单位、移动中展示，不能拿城上光圈或图标顶替。
- {device_policy}；用前登记，只用空闲设备，归还/占用以最新AWM回执为准，后台他人任务不动。现有实拍保留：{link('LA_真机展示/原客户端续取证/已验实拍清单_20261119.md','36段参考清单')}。
- 生产分工按11-19用户17:35～17:36派送：本窗口只做网页、接库与批验，DW及AWM制作交01a1f316；Last Z及各游戏主城由专门窗口生产，分别交到交付暂存/LastZ_日期与A主城_日期，再由本窗口统一接库和批验。Last Z窗最多1个Blender；已上线交付不重复渲染。{link('DW_35配置原动作GIF_覆盖与余项_20261119.md','DW33world根原动作覆盖及效果余项')}；原Shader/附属FX及宿主语义缺口仍分栏，不恢复AWM Editor。
- 接触表按批≥10款放`审查接触表/20261119/`，首帧+中帧标名称；看完整主体/原表现后再接库。完整周期首帧空或偏侧不直接判不合格；惊魂号和用户已认可的四张原图不再返工。{link('网页展示与原资源还原_决策接管_20261119.md','模块决策与复用清单')}。
- 旧表情批证据仍见{link('LA_行军表情_还原批次_20261119.json','11款原Spine结果')}；是原资源还原，非实拍。其纯Spine路线不代替DW骨骼/粒子或行军特效原宿主组合。
- {disk}；<5GiB停大图/批渲染，<1GiB停取屏；{'896授权副本已清、42原件保留，auto26项成功，需确认档未删。'+link('清盘_授权执行回执与待确认_20261119.md','清盘回执与前十待确认') if cleanup_done else '896副本未授权不删。'}保护主仓、共享Unity、活跃worktree。整点按ABC写真实本小时新增/累计；候选不算已验。
- 本批证据：`{abc_path}`、`{native_path}`、`{a.gui_manifest}`。配置/有图/资源GIF产出/完整性验收/MP4参考分栏；不是全库完成声明。
'''
p=ROOT/'美术资产/原资源动态还原_接管.md';s=p.read_text(encoding='utf-8')
old=re.search(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',s,re.S);assert old
archive=ROOT/'美术资产/执行状态_旧表情口径_20261119_1424.md'
if not archive.exists():archive.write_text('# 历史状态：已被14:30合并口径覆盖\n\n'+old.group(0),encoding='utf-8')
lines=s.splitlines();ids=[i for i,l in enumerate(lines) if l.startswith('> **当前范围') or l.startswith('> **验收口径')];assert len(ids)==1
lines[ids[0]]='> **当前范围：14:30核心ABC，另按新收到17:11派送新增有限AWM特效线**。核心三类只有 **A主城皮肤 / B行军皮肤 / C行军特效**；行军表情已做11款保留、不再新做。'+device_policy+'。主城有动态才需GIF；行军皮肤须原行进GIF；行军特效须默认单位移动完整表现GIF。[验收标准](外显预览_审查合格标准.md)；[三类进度](核心三类_进度矩阵_20261119.json)。'
s='\n'.join(lines)+'\n';s,n=re.subn(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',lambda _m:f'## 当前执行状态（{stamp}）\n\n'+body(''),s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
for p,pattern,prefix in [(CASE/'handoff.md',r'## 当前执行状态[^\n]*\n.*?(?=\n## )','../../'),(ROOT/'进度.md',r'## 2026-11-19 外显夜班主线[^\n]*\n.*?(?=\n## )','美术资产/')]:
    s=p.read_text(encoding='utf-8');s,n=re.subn(pattern,lambda _m:f'## '+('当前执行状态' if p.name=='handoff.md' else '2026-11-19 外显夜班主线')+f'（{stamp}）\n\n'+body(prefix),s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
p=ROOT/'README.md';s=p.read_text(encoding='utf-8');line=f'**动态外显最新（{stamp}）：** 核心ABC=主城皮肤/行军皮肤/行军特效；{state}。{motion_note}现有{core_gifs}款核心源GIF、归档{archived_gifs}款表情GIF，36段旧实拍仅参考；{device_policy}。[最新状态与缺口](美术资产/原资源动态还原_接管.md)。';s,n=re.subn(r'\*\*动态外显最新[^\n]*',lambda _m:line,s,count=1);assert n==1;p.write_text(s,encoding='utf-8')
p=ROOT/'美术资产/动态外显_分工进度.json';raw=p.read_text(encoding='utf-8');d=json.loads(raw);scope={**d.get('user_acceptance_scope',{}),'core':matrix['scope'],'acceptance':matrix['acceptance'],'mp4_supplement_only':True,'stop_device_line':False,'root_stop_device_line':True,'root_device_production_allowed':False,'root_role':'web_only','root_render_allowed':False,'DW_remaining_and_AWM_owner':'01a1f316','native_to_gif_exception':'制作窗口按最新ABC标准验真机图/GIF；本窗口不借机制作' if fx_policy.is_file() else None,'archived_emotes':11,'batch_order':['DW批2（已接）','LastZ18（已接）','P&S主城61（已接）','新批已审暂存'],'sole_web_writer':'01a1ef08-691e-78f2-a20e-5c4421016f27','external_producers':{'Last Z':'另一个Codex窗口制作；最多1个Blender，leader通知后接库'}};d.update(updated_at=now.isoformat(),user_acceptance_scope=scope,abc_core_counts=by_cat,abc_web_status='pending' if a.pending else 'published_online_verified',abc_scope_online_verification=None if a.pending else str(abc_path))
scope['external_producers']['A主城']='专门窗口判has_dynamic，已证静态优先静图，有动态出GIF；交付暂存/A主城_日期，由root统一接库和批验'
for stream in d.get('streams',[]):
    if stream.get('owner')=='root':stream.update(status='abc_scope_pending' if a.pending else 'abc_scope_published_online_passed',scope='唯一网页写者；仅网页、接库、批验；DW与AWM制作交01a1f316',confirmed='本窗口仅做网页、接库和批验；DW及AWM制作交01a1f316；Last Z和A主城分别由专门窗口生产后交暂存，本窗口统一接库/批验；已上线交付不重复渲染，C及同类缺口正常行进转GIF的有限例外另记。')
assert p.read_text(encoding='utf-8')==raw;p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
d.update(source_gif_total=gif_total,source_gif_frames=gif_frames,core_source_gif_produced=core_gifs,dw_march_batch1=str(motion_path) if motion else None);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pending':a.pending,'core_counts':by_cat,'status':state,'handoff_updated':True},ensure_ascii=False))
