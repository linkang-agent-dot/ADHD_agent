"""Reconcile an accepted mixed batch: new roots, revised covers, current gaps."""
import copy,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW主体回补5_20261120'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def key_for(r):return r.get('key') or 'last_war-skin-'+str(r['id'])
def prepend(p,marker,body):
 t=p.read_text(encoding='utf-8-sig');assert '<!-- '+marker+' -->' not in t
 head,rest=t.split('\n',1);p.write_text(head+'\n\n<!-- '+marker+' -->\n'+body+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
def main():
 cfg=read(E/'batch.json');receipt=A/(cfg['title']+'_线上交付_20261120.json');r=read(receipt);packet=read(E/'attachment.json')
 assert r['result']=='PASS' and r['gui']['complete']['passed'] and r['new_A_B_C']==[3,0,0]
 before=read(E/'overlay_before.json');after=read(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json'));records={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']}
 newkeys=set(packet['new_keys']);coverkeys=set(packet['cover_keys']);actions={v['key']:v for v in packet['actions']}
 assert len(newkeys)==3 and len(coverkeys)==2 and set(actions)==newkeys|coverkeys
 assert {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}==newkeys|coverkeys
 regpath=A/'LW后半154_当前封面清单_20261120.json';reg=read(regpath);current={v['key']:v for v in reg['rows']};assert len(current)==reg['accepted']==155
 assert coverkeys<=set(current) and not newkeys&set(current)
 oldcovpath=Path(reg['coverage_receipt']);oldcov=read(oldcovpath);assert len(oldcov['approved_keys'])==155 and len(oldcov['blocked_records'])==17
 assert newkeys<={key_for(v) for v in oldcov['blocked_records']}
 (E/'inputs/current155_registry_before_mixed.json').write_bytes(regpath.read_bytes());(E/'inputs/coverage155_before_mixed.json').write_bytes(oldcovpath.read_bytes())
 for key in coverkeys:
  old=before[key];new=after[key];action=actions[key];prior=old['additional_preview_media']
  assert new['additional_preview_media'][:len(prior)]==prior and len(new['additional_preview_media'])==len(prior)+1
  assert new['original_world_proof']==old['original_world_proof'] and current[key]['cover_sha256']==old['preview_image']['sha256']
  proof=new['cover_replacement_proof'];assert proof['retained_full_sha256']==action['detail']['sha256'] and proof['retained_video_sha256']==action['video']['sha256']
  current[key].update(prior_cover_sha256=old['preview_image']['sha256'],cover_sha256=action['cover']['sha256'],quality_warning=action['quality_warning'],cover_replacement_receipt=str(receipt),cover_replacement_source=proof)
 for key in newkeys:
  action=actions[key];row=records[key];assert not action['quality_warning'] and not row['preview_image'].get('quality_warning')
  current[key]={'key':key,'name':row['name'],'root':action['root'],'cover_sha256':action['cover']['sha256'],'source_manifest_sha256':read(E/'approved_scope.json')['source_manifest_snapshot_SHA'],'quality_warning':'','approval_receipt':str(receipt),'approval_receipt_sha256':sha(receipt)}
 for key,entry in current.items():
  assert records[key]['preview_image']['sha256']==entry['cover_sha256'] and records[key]['native_resource_key']==entry['root']
 assert current['last_war-skin-16255']['quality_warning']=='' and current['last_war-skin-16309']['quality_warning']=='主体偏小·待重取景'
 approved=sorted(set(oldcov['approved_keys'])|newkeys);blocked=[v for v in oldcov['blocked_records'] if key_for(v) not in newkeys]
 assert len(current)==len(approved)==158 and len(blocked)==14 and len(set(approved)|{key_for(v) for v in blocked})==172
 revised=[k for k,v in current.items() if v.get('cover_replacement_source')];assert len(revised)==16
 variants=[k for k in revised if not current[k]['cover_replacement_source']['same_render_as_retained_full']]
 covpath=A/'LW后半158_当前覆盖_20261120.json';now=datetime.now().astimezone().isoformat()
 reg.update(result='PASS',rows=list(current.values()),accepted=158,blocked=14,source_universe=172,current_page_sha256=r['page_sha256'],resource_gif_appearance_totals=r['resource_gif_appearance_totals'],last_site_receipt=str(receipt),last_site_receipt_sha256=sha(receipt),last_site_update_at=now,coverage_receipt=str(covpath),coverage_updated_at=now,cumulative_revised_cover_keys=revised,cover_source_differs_from_retained_full=variants,last_cover_revision_receipt=str(receipt),last_changed_cover_keys=sorted(coverkeys),cleared_warning_keys=['last_war-skin-16255'],retained_original_full_video_pairs=2,retained_historical_covers=2,legacy_filename_note='Filename154 retained for writer compatibility; current rows158/blocked14. See coverage_receipt for current gap list.')
 reg['revision_receipts'].append({'path':str(receipt),'sha256':sha(receipt),'changed_cover_count':2,'new_appearances':3});write(regpath,reg)
 cov={'result':'PASS','at':now,'accepted_configurations':158,'accepted_appearances':158,'source_universe':172,'excluded_blocked':14,'approved_keys':approved,'blocked_records':blocked,'newly_accepted_keys':sorted(newkeys),'changed_cover_keys':sorted(coverkeys),'cleared_warning_keys':['last_war-skin-16255'],'retained_warning_keys':['last_war-skin-16309'],'prior_coverage_snapshot':str(E/'inputs/coverage155_before_mixed.json'),'prior_coverage_snapshot_sha256':sha(E/'inputs/coverage155_before_mixed.json'),'current_cover_registry':str(regpath),'current_cover_registry_sha256':sha(regpath),'last_delivery':str(receipt),'last_delivery_sha256':sha(receipt),'last_site_receipt':str(receipt),'last_site_receipt_sha256':sha(receipt),'page_sha256':r['page_sha256'],'resource_gif_appearance_totals':r['resource_gif_appearance_totals'],'retained_cover_revision_keys':revised,'only_five_overlay_keys_changed':True,'both_existing_full_and_video_pairs_unchanged':True,'historical_covers_added':2}
 write(covpath,cov)
 note=f'**LW后半当前158/172，剩14阻塞。** 主体回补：16176/16203/16274新增，不加偏小标签；16255/16309只换封面，16255去标、16309保留。旧2组全长GIF/MP4不变，旧封面入历史、不同渲染来源分证。新增A3，累计资源GIF A245/B14/C0，静图63配置/62外观；累计16款封面更新。local/online增量、警告清除/保留、2秒性能和GUI14态PASS；已批待接0。本轮为04:28全站基线后第2批，下次第3批或06:28先到回归。[覆盖与14缺口](美术资产/LW后半158_当前覆盖_20261120.json) · [本批交付](美术资产/{cfg["title"]}_交付与接管_20261120.md)。以下旧155/17、154/18为历史。'
 for path in [R/'README.md',R/'进度.md',A/'原资源动态还原_接管.md']:
  prepend(path,'lw-half158-current',note.replace('(美术资产/','(') if path.parent==A else note)
 doc=A/(cfg['title']+'_交付与接管_20261120.md')
 text='''
## 合批分账与版本

本次只新增3款，另2款只换封面；覆盖158/172、剩14，详见[LW后半158当前覆盖](LW后半158_当前覆盖_20261120.json)。最新派单明确覆盖原清单旧偏小标记：新3款不加标、16255去标、16309保留。16255旧全长及原出处里的小主体备注属于历史版本，不当成当前封面状态。

原2组fullGIF/MP4及原世界证据对象保持原样，每款另加1条旧封面历史；新封面和旧全长不同渲染时，由cover_replacement_proof分别记录原root/源文件/SHA/节选时点，不能把新清单的长版直接覆盖旧详情。当前累计16个不同key有封面更新。旧155覆盖及旧登记已快照到本批inputs，当前登记仍沿用历史文件名LW后半154_当前封面清单_20261120.json，内部已158行；后续写者读其coverage_receipt指针。

实现复用原新增/换封面适配器：在E盘私有overlay上依次处理3+2，再校对精确5key差集、旧2组详情恒等、警告和数字ID精度，仅一次原子写共享overlay。私有计划不是网页写入；仅主进程写共享网页数据，一次发布/一次批验，计一个逻辑批。当前挂载中性原资源预览，非原客户端全场景等价。
'''
 doc.write_text(doc.read_text(encoding='utf-8')+text,encoding='utf-8')
 print(json.dumps({'result':'PASS','new_A':3,'cover_replacements':2,'accepted':158,'blocked':14,'cover_revision_keys':len(revised),'coverage':str(covpath)},ensure_ascii=False))
if __name__=='__main__':main()
