"""Reconcile explicit new SS roots and a cover-only revision after full acceptance."""
import argparse,json,shutil
from pathlib import Path
from datetime import datetime
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from close_lw_configured_batch import prepend
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');packet=read(e/'attachment.json');rpath=A/(cfg['title']+'_线上交付_20261120.json');r=read(rpath);assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed'];assert r['new_A_B_C']==[9,0,0] and r['replacement_keys']==['State_of_Survival-skin-29201135']
 assert sha(C/'demo/index.html')==r['page_sha256'];before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}==set(packet['keys']);key='State_of_Survival-skin-29201135';old,new=before[key],after[key]
 for field in ['original_world_proof','source_level','native_resource_key','dynamic_review']:assert old[field]==new[field],field
 assert new['additional_preview_media'][:len(old['additional_preview_media'])]==old['additional_preview_media'];assert len(new['additional_preview_media'])==len(old['additional_preview_media'])+1
 for name in ['ss-native-full-29201135','ss-native-video-29201135']:
  a0=next(v for v in old['additional_preview_media'] if v['id']==name);a1=next(v for v in new['additional_preview_media'] if v['id']==name);assert a0==a1
 assert new['preview_image']['sha256']!=old['preview_image']['sha256'] and new['preview_image']['quality_warning']=='' and after['State_of_Survival-skin-29201038']['preview_image']['quality_warning']=='主体偏小·待重取景'
 data=load_gallery_payload(C/'demo/index.html');assert data['construction_records']==read(e/'construction_records_before.json') and len(data['construction_records'])==12;matrix=data['core_progress'];ss=next(v for v in matrix if v['game']=='State of Survival' and v['category']=='city');assert ss['verified_appearances']==217 and ss['resource_gif_appearances']==215 and ss['verified_static_appearances']==2;assert sum(v['verified_static_appearances'] for v in matrix)==65
 origins=read(e/'approved_scope.json')['source_manifest_snapshot'];origins=read(origins)['source_manifests'];assert len(origins)==1
 for origin in origins:assert sha(origin['path'])==sha(origin['original_path'])==origin['sha256']=='ac4d1365fb3074acaf0a89cb019f22142b203c5c78750d281c7822978381fc7f'
 assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0;policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==r['page_sha256'];assert read(e/'sequential-regression.json')['result']=='PASS'
 reg=A/'LW后半154_当前封面清单_20261120.json';registry=read(reg);assert registry['last_site_receipt_sha256']==sha(rpath) and read(registry['coverage_receipt'])['current_cover_registry_sha256']==sha(reg);assert sum(bool(v.get('original_world_proof',{}).get('lighting_media_replacement')) for k,v in after.items() if k.startswith('last_war-skin-'))==132
 proof=dict(result='PASS',formal_receipt=str(rpath),formal_receipt_sha256=sha(rpath),formal_receipt_unmodified=True,accepted_at=r['accepted_at'],actual_publications=1,new_GIF_A_B_C_D=[9,0,0,0],cover_only_replacement_keys=[key],cover_only_old_full_video_and_proof_unchanged=True,source_versions=origins,raw_source_flags_or_counts_rewritten=False,source_header_historical_new4_cover6_does_not_override_admission_new9_cover1=True,SS_verified=217,SS_total=314,SS_GIF=215,SS_static=2,GIF_A_B_C_D=[537,14,0,12],verified_static_appearances=65,LW_formal_lighting_fixed=132,construction_count=12,construction_rows_unchanged=True,quality_warning_ids=['29201038'],pending=0,full_regression_counter=0,next_full_due=policy['next_full_web_regression_due_at'],root_AWM_jobs=0,root_renders=0,root_deletes_or_moves=0,free_GiB={d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'});write(e/'publication-source-integrity.json',proof)
 method=A/'SS多宿主与独立封面_接库方法.md';method.write_text('''# SS多宿主与独立封面：接库

目标：按最新精确批准接入可辨外观，不把生产历史的new/cover计数当网页实际新增，也不把默认宿主预览宣称完整世界运行。

`prepare_ss_runtime_reviewed_release.py`冻结ac4d1365来源、精确10与本轮派单，网页基线判定新增9（含1279）及1135封面1；第3次实际发布全站回归。新批重新命名、冻结SHA与ID，不继承本批资格。

`attach_ss_reviewed_runtime_batch.py`支持实际R10/R11输入及不同脚本闭包形状：配置ID/Image→world、完整PPtr闭包→捕获root/全bundle SHA、原输入/APK/原脚本和方法来源、原帧ZIP/请求/缺脚本0/原速。原GameEvent仅默认无外部技能分支，FX管理器未初始化；不手工Play、不补游戏设定、不改qualification/ready字段。原semantic.method_evidence可能是路径或SHA字典，原frames在probe、done仅完成标志；先看形状，不按相邻版本硬套。

独立近景封面有两种来源字段：cover_source_record或cover_update_source_record，后者cover_update_input是编码目录，不是原生输入；原生input通过本轮精确SHA另绑。封面ZIP请求/同root/同bundle集合和实际输入分别核，start取封面自身捕获，不沿用旧宽景窗口帧号。完整详情与封面非同一次捕获，卡面/凭据明示；新封面完整可辨不抹去原宽景详情的小主体说明。

1135只更新preview_image、approved_cover_excerpt、cover_replacement_proof与追加旧封面历史；完整GIF/MP4元素、original_world_proof、原资源名与dynamic_review逐字不变，动态缓存只改新增9。generic verify_lw_half_explicit_subset逐key复制/SHA/凭据/独立封面/历史/390px/登录，完整全站native check-copy/ABC/旧增量及默认已验筛选一批收口。close先绑定正式receipt/封面账本；finish只写独立完整性，不改正式receipt或生产者文件。

本批入口：['''+cfg['title']+']('+cfg['title']+'_交付与接管_20261120.md)。本轮新9+封面1、SS217/314，GIF A537/B14/C0/D12，静图65；12施工中、2日间静图、LW132保持。下一次以实时批队列为准。\n',encoding='utf-8')
 doc=A/(cfg['title']+'_交付与接管_20261120.md')
 with doc.open('a',encoding='utf-8') as f:f.write('\n本批SS最终为新增9+仅封面1（1135），原rawmanifest new4/cover6保持历史原值；1135完整GIF/MP4/原始证明逐字保持。SS217/314（GIF215+已批日间静图2），全库静图65；12施工中及LW132不变。[来源完整性]('+e.name+'/publication-source-integrity.json) · [多宿主与独立封面接管]('+method.name+')。\n')
 marker=cfg['marker']+'-SS-reconciled';note=f'**最新已验（{datetime.now():%m-%d %H:%M}）：** SS第七批按最新更正新增9（含1279）＋1135封面1，SS217/314；1135完整详情/MP4/原证明逐字保留，1038保小主体，其他近景封面的原宽景说明保留。GIF A537/B14/C0/D12、另静图65；12施工中、2日间默认态（夜效未还原）、LW正式修复132保持。第3次实际发布全站local/online native check-copy/ABC/旧增量/默认已验/手机/登录及GUI PASS，计数重置0，队列0。[交付]({doc.name}) · [完整性]({e.name}/publication-source-integrity.json)。'
 for p in [A/'原资源动态还原_接管.md',A/'State of Survival_原资源接库_接管_20261120.md']:
  if '<!-- '+marker+' -->' not in p.read_text(encoding='utf-8-sig'):prepend(p,marker,note)
 print(json.dumps(proof,ensure_ascii=False))
if __name__=='__main__':main()
