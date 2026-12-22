"""Post-acceptance source handback; do not mutate the SHA-bound formal receipt."""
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
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');dest=A/(cfg['title']+'_线上交付_20261120.json');r=read(dest);packet=read(e/'attachment.json');assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed'] and r['new_verified_static_appearances']==2 and r['production_new_assets']==0 and r['new_A_B_C']==[0,0,0]
 assert r['page_sha256']==sha(C/'demo/index.html');before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)};assert changed==set(packet['keys']);payload=load_gallery_payload(C/'demo/index.html');assert payload.get('construction_records',[])==read(e/'construction_records_before.json') and len(payload['construction_records'])==12
 sources=read(e/'approved_scope.json')['sources'];assert all(sha(s['path'])==s['sha256'] for s in sources)
 matrix=payload['core_progress'];ss=next(m for m in matrix if m['game']=='State of Survival' and m['category']=='city');assert ss['verified_appearances']==208 and ss['verified_static_appearances']==2;gif={k:sum(m['resource_gif_appearances'] for m in matrix if m['category']==k) for k in ['city','march_skin','march_fx','city_fx']};assert list(gif.values())==[528,14,0,12];assert sum(m['verified_static_appearances'] for m in matrix)==65
 reg=read(A/'LW后半154_当前封面清单_20261120.json');assert reg['last_site_receipt_sha256']==sha(dest);coverage=read(reg['coverage_receipt']);assert coverage['last_site_receipt_sha256']==sha(dest) and coverage['current_cover_registry_sha256']==sha(A/'LW后半154_当前封面清单_20261120.json');assert 'last_war-skin-16122' not in {v['key'] for v in reg['rows']}
 policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1;queue=read(A/'网页接库_待接队列_20261119.json');assert queue['approved_pending_keys']==0
 lwcount=sum(bool(v.get('original_world_proof',{}).get('lighting_media_replacement')) for k,v in after.items() if k.startswith('last_war-skin-'));assert lwcount==123
 proof=dict(result='PASS',accepted_at=r['accepted_at'],formal_receipt=str(dest),formal_receipt_sha256=sha(dest),formal_receipt_unmodified=True,publication_count=1,approved_source_versions=sources,source_flags_or_media_modified=False,changed_overlay_keys=sorted(changed),GIF_A_B_C_D=[528,14,0,12],verified_static_appearances=65,SS_verified=208,SS_total=314,first_web_static_admissions=2,production_new_assets=0,new_GIF_appearances=0,LW_same_ID_replacements=1,LW_formal_lighting_fixed=123,original_154_reopened=False,old_reference_kind='旧=有损MP4解码参照，非原PNG；不声称逐组件时钟等价',construction_count=12,construction_rows_unchanged=True,pending=0,root_AWM_jobs=0,root_renders=0,root_deletes_or_moves=0,full_regression_counter=1,next_full_due=policy['next_full_web_regression_due_at'],free_GiB={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'})
 write(e/'publication-source-handback.json',proof)
 doc=A/(cfg['title']+'_交付与接管_20261120.md');text='''

本批来源回执：[publication-source-handback.json]('''+e.name+'''/publication-source-handback.json)。SS 29200832/29200690 首次网页已验静图接入2，保 has_dynamic=是 和“日间默认形态·夜间灯效未还原；本次原生观察静止”；不重复计生产/GIF新增。SS已验208/314，资源GIF A528/B14/C0/D12，另已验静图65。16122同ID受光修复1，LW正式替换累计123，旧有损MP4及原封面/长版保留，原154不重开；不称旧PNG重核或逐组件时钟等价。12条施工中逐字保持，已批待接0。

本地/线上精确key复制/媒体SHA/来源下载/详情视频/390px/登录/默认已验收筛选、ABC和旧增量回归通过；一批发布和一份GUI收口，未重新生产、未用AWM、未删挪文件。两份生产者冻结批准文件不回写published/receipt，网页实际回执独立留档，避免破坏冻结SHA。后续按原资源动态/静态区别及精确批准继续接入。
'''
 with doc.open('a',encoding='utf-8') as f:f.write(text)
 marker=cfg['marker']+'-source-handback';note=f'**最新已验（{datetime.now():%m-%d %H:%M}）：** SS832/690日间原生PNG首次入库2（has_dynamic是、夜效未还原；生产/GIF新增0），SS208/314；LW16122同ID受光替换1（旧有损MP4参照，原154不重开），正式修复累计123。GIF A528/B14/C0/D12、另静图65；施工中12保持，已批待接0。一次发布，local/online逐key/ABC/旧增量/手机/登录及GUI PASS。[交付]({doc.name}) · [来源回执]({e.name}/publication-source-handback.json)。以下历史按本条更新。'
 for p in [A/'原资源动态还原_接管.md',A/'State of Survival_原资源接库_接管_20261120.md']:
  if '<!-- '+marker+' -->' not in p.read_text(encoding='utf-8-sig'):prepend(p,marker,note)
 method=A/'图库已批日间静图与单列受光_接管.md';method.write_text('# 已批日间静图与单列受光接库\n\n目标是忠实展示已批默认态，保留未还原分支与历史媒体。\n\n入口：['+cfg['title']+']('+doc.name+')。prepare_default_stills_lighting_release冻结精确ID和批准SHA、登记一次待接队列、先看当前页面；attach_approved_default_stills_and_lighting只投影批准，按原72帧RGB及NightUV/原bundle/原生回执核源。static_preview_review的approved_native_day_default_v1仅由精确冻结审批产生，保has_dynamic是；不通用于未获批动态主城或B/C。行军标准不变。\n\n同ID受光保全部旧媒体，旧PNG不存在时只写有损MP4参照；核旧新请求root/全部bundle SHA、220帧时长、component数量/机位/Timeline设置，不能冒称逐组件时钟等价。新APK绑定精确批准版本，不泛放其他根。\n\n构建一次后run_default_stills_lighting_acceptance跑精确key+ABC+默认已验筛选及旧增量，媒体先发布、index最后发布，GUI统一收口。close_lw_configured_batch在封面账本SHA绑定前写首次网页静图数及生产新增0；finish_default_stills_lighting_release只写独立来源回执，不改正式receipt及冻结生产者文件。\n\n原154/后半162封面登记不新增16122，12施工中映射不动。独立批准2静图首次入库与生产新增/GIF新增0分账。\n',encoding='utf-8')
 print(json.dumps(proof,ensure_ascii=False))
if __name__=='__main__':main()
