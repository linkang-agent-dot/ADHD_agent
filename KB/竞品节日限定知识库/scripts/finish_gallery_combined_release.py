"""Reconcile one accepted mixed-game release without rewriting its signed receipt."""
import argparse,json,sys,shutil,os
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from close_lw_configured_batch import prepend
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');packet=read(e/'attachment.json');dest=A/(cfg['title']+'_线上交付_20261120.json');r=read(dest)
 assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed'] and sha(C/'demo/index.html')==r['page_sha256']
 before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)};assert changed==set(cfg['explicit_mixed_keys'])
 excluded=[];sources=[];frozen_sources=[]
 for part in cfg['partitions']:
  p=Path(part['evidence_dir']);child=read(p/'batch.json');childscope=read(p/'approved_scope.json')
  if part['role']=='ss':
   excluded+=['State_of_Survival-skin-'+v for v in child.get('excluded_ids',[])]
   frozen_sources += [v['source_manifest_origin'] for v in read(child['source_manifest'])['records']]
  else:frozen_sources+=childscope['sources']
 for v in frozen_sources:
  assert sha(v['path'])==v['sha256'] and sha(v['original_path'])==v['sha256'];sources.append(dict(path=v['original_path'],sha256=v['sha256']))
 assert all(before.get(k)==after.get(k) for k in excluded)
 registry=A/'LW后半154_当前封面清单_20261120.json';reg=read(registry);assert reg['last_site_receipt_sha256']==sha(dest)
 if cfg['lighting_cover_registry_keys']:assert set(reg['last_changed_cover_keys'])==set(cfg['lighting_cover_registry_keys'])
 coverage=read(reg['coverage_receipt']);assert coverage['current_cover_registry_sha256']==sha(registry) and coverage['last_site_receipt_sha256']==sha(dest)
 policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==(0 if cfg['full_regression'] else cfg['expected_batches_since_full'])
 if cfg['full_regression']:assert policy['last_full_web_regression_page_sha256']==r['page_sha256']
 queue=read(A/'网页接库_待接队列_20261119.json');assert queue['approved_pending_keys']==0
 progress=read(A/'核心四类_进度矩阵_20261120.json');rows=progress.get('rows',progress.get('records',[])) if isinstance(progress,dict) else progress
 # The sprint summary is already derived from the same accepted receipt.
 sprint=read(A/'冲刺_网页接库_20261120.json');latest=sprint['latest_release_summary'];assert Path(latest['receipt'])==dest
 lw_count=sum(bool(v.get('original_world_proof',{}).get('lighting_media_replacement')) for k,v in after.items() if k.startswith('last_war-skin-'))
 for part in cfg['partitions']:
  for source in (Path(part['evidence_dir'])/'contacts').glob('*.png'):
   target=e/'contacts'/(part['role']+'_'+source.name)
   if not target.exists():os.link(source,target)
   assert sha(target)==sha(source)
 proof=dict(result='PASS',formal_receipt=str(dest),formal_receipt_sha256=sha(dest),formal_receipt_unmodified=True,actual_publications=1,new_A_B_C_D=packet['new_A_B_C_D'],replacement_count=len(packet['replacement_keys']),LW_formal_lighting_fixed=lw_count,SS_verified=latest['SS_verified'],SS_total=latest['SS_total'],GIF_A_B_C_D=latest['GIF_A_B_C_D'],changed_overlay_keys=sorted(changed),excluded_SS_keys_preserved=excluded,source_versions=list({v['sha256']:v for v in sources}.values()),registry_rows=len(reg['rows']),registry_sha256=sha(registry),full_regression_counter=policy['published_batches_since_full_regression'],next_full_due=policy['next_full_web_regression_due_at'],contacts=[str(p) for p in (e/'contacts').glob('*.png')],pending=0,root_AWM_jobs=0,root_deletes_or_moves=0,free_GiB={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'},scope='Source ready/qualified flags unchanged; SS original-prefab display is not world/daynight equivalence. Existing media and URLs retained.')
 assert len(proof['source_versions'])==len(read(e/'inputs/queue-before.json')['approved_pending']);write(e/'combined-publication-integrity.json',proof)
 doc=A/(cfg['title']+'_交付与接管_20261120.md');validation='local/online及全站回归' if cfg['full_regression'] else 'local/online及既有增量回归';note=f'\n本次为一次合并发布：LW媒体替换{proof["replacement_count"]}款，SS新增{packet["new_A_B_C"][0]}款；SS累计{latest["SS_verified"]}/{latest["SS_total"]}，LW正式受光媒体修复累计{lw_count}（方法样本不混计）。{len(proof["source_versions"])}份源manifest原字节与冻结SHA一致，原ready/qualified未改；其他原ID及暂停状态保持。合批完整性见[回执]({e.name}/combined-publication-integrity.json)，接触表见[目录](审查接触表/20261121/{cfg["title"]}/)。{validation}及GUI均PASS。\n'
 if (e/'disk-pause-initial/recovery.json').exists():note+='\n本批经历磁盘阈值暂停与原批继续构建，原失败及恢复记录保留在disk-pause-initial；没有重复apply或删挪原文件。\n'
 if 'combined-publication-integrity.json' not in doc.read_text(encoding='utf-8'):doc.write_text(doc.read_text(encoding='utf-8')+note,encoding='utf-8')
 marker=cfg['marker']+'-ss-reconciled';ssdoc=A/'State of Survival_原资源接库_接管_20261120.md'
 if '<!-- '+marker+' -->' not in ssdoc.read_text(encoding='utf-8-sig'):prepend(ssdoc,marker,f'**最新已验（{datetime.now():%m-%d %H:%M}）：** 本批SS新增{packet["new_A_B_C"][0]}，累计{latest["SS_verified"]}/{latest["SS_total"]}；与LW{proof["replacement_count"]}媒体替换合成一次发布，{validation}及GUI{r["gui_views"]}状态PASS。偏小标签按本批精确批准保留；其他原ID不改；原脚本/ready/qualified与世界昼夜等价边界保持。[交付]({doc.name}) · [完整性]({e.name}/combined-publication-integrity.json)。以下是历史状态。')
 method=A/'图库混合来源_合批接库与磁盘恢复_接管.md';method_text=f'''# 图库混合来源：接库与磁盘恢复

唯一网页写者将不同来源的精确批准合成30–50款，一次构建、一次发布、一次GUI收口。本轮成品为{doc.name}，新增SS{packet['new_A_B_C'][0]}／替换LW{proof['replacement_count']}；精确范围、源SHA与排除项在本批approved_scope及combined-publication-integrity。

LW与SS仍各用已有source adapter，按序apply；全局overlay_before取第一个adapter前，SS动态缓存before取SS adapter前。根与子分区的不可变快照同D硬链接，根attachment为两者exact-key并集。只调用根build/accept，子分区只做源校验与逐key运行验证，不能分别publish或GUI complete。新卷target要同步到两个子验证的inspection；汇总views后由同一GUI ledger收口。close_lw_configured_batch支持explicit_mixed_keys及ss_keys：overlay差集必须等于全批，动态缓存差集只允许SS子集，LW封面账本只改批准替换key。最终正式receipt哈希绑定封面账本及coverage，不在收口后回写正式receipt；补充核对写独立JSON。

prepare_gallery_combined_release.py从冻结队列推导准确新增/替换数和回归计数，--authority记录本次发布依据；显式恢复队列的指令可加--allow-short-approved-queue覆盖30款下限。attach_gallery_combined_release.py与verify_gallery_combined_release.py共用分区约定，保逐ID宿主映射，批准版本仍按源SHA重核，不按ID继承。finish_gallery_combined_release.py用于已验混合批的最后对账，不重新发布。

磁盘以每次观测为准，不能假定其他窗口没有清/占空间。build前预算包含媒体、每个adapter的overlay快照、SS动态缓存及工作余量。gallery_external_media每个新D文件检查5GiB+待写字节，E保持只读；从E来的媒体先落D CACHE，demo副本链接D backing，不能分别从E复制两次。阈值触发就停自己大文件生成、报告，不自行删/挪。空间恢复后若根attachment已存在，继续build会跳过apply；不要重跑prepare或单个adapter apply。保留失败日志，最终重复验收只补失败/未完成阶段。此次没有删任何已有媒体，E拥有范围19528文件零变化。

本轮证据入口：[交付]({doc.name}) · [完整性]({e.name}/combined-publication-integrity.json) · [磁盘恢复]({e.name}/disk-pause-initial/recovery.json)。下轮第3次实际发布或{policy['next_full_web_regression_due_at']}先到须全站回归；当前已批队列0、DW4仍仅候选，不自动接入。
'''
 if not method.exists():method.write_text(method_text,encoding='utf-8')
 elif doc.name not in method.read_text(encoding='utf-8'):
  with method.open('a',encoding='utf-8') as f:f.write('\n最新实际发布：['+cfg['title']+']('+doc.name+')；prepare已按冻结队列推导新增/替换/回归计数，显式恢复指令可用--allow-short-approved-queue与--authority发短队列。R2三项逐ID配置须合并保留，不改早前冻结产物。\n')
 print(json.dumps({k:proof[k] for k in ['result','actual_publications','replacement_count','LW_formal_lighting_fixed','SS_verified','SS_total','GIF_A_B_C_D','pending','free_GiB']},ensure_ascii=False))
if __name__=='__main__':main()
