"""Extend current half coverage by only16199 while preserving frozen154 history."""
import copy,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW后半救回16199_20261120';key='last_war-skin-16199'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def record_key(row):
 if row.get('key'):return row['key']
 assert row.get('id') is not None,row
 return 'last_war-skin-'+str(row['id'])
def prepend(p,marker,body):
 text=p.read_text(encoding='utf-8-sig');assert '<!-- '+marker+' -->' not in text
 heading,rest=text.split('\n',1);p.write_text(heading+'\n\n<!-- '+marker+' -->\n'+body+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
def main():
 receipt=A/'LW后半救回16199_线上交付_20261120.json';r=read(receipt);assert r['result']=='PASS' and r['keys']==[key] and r['new_A_B_C']==[1,0,0]
 for mode in ['local','online']:assert read(E/mode/'verification.json')['native_signal_binding_and_guard_proof_downloaded']
 baseline=A/'LW后半154_总收口_20261120.json';old=read(baseline);assert len(old['approved_keys'])==154 and key not in old['approved_keys'] and len(old['blocked_records'])==18
 assert sum(record_key(v)==key for v in old['blocked_records'])==1
 blocked=[v for v in old['blocked_records'] if record_key(v)!=key];approved=sorted(set(old['approved_keys'])|{key});assert len(approved)==155 and len(blocked)==17
 assert not set(approved)&{record_key(v) for v in blocked} and len(set(approved)|{record_key(v) for v in blocked})==172
 index={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']};row=index[key];assert row['source_level']=='原主城Timeline还原 GIF'
 packet=read(E/'attachment.json');action=packet['actions'][0];assert row['preview_image']['sha256']==action['cover']['sha256']
 registry_path=A/'LW后半154_当前封面清单_20261120.json';registry=read(registry_path);assert len(registry['rows'])==154 and {v['key'] for v in registry['rows']}==set(old['approved_keys'])
 assert all(index[v['key']]['preview_image']['sha256']==v['cover_sha256'] for v in registry['rows'])
 assert len(registry['cumulative_revised_cover_keys'])==14
 before=E/'current154_registry_before16199_append.json';assert not before.exists();before.write_bytes(registry_path.read_bytes())
 new_row={'key':key,'name':row['name'],'root':action['root'],'cover_sha256':action['cover']['sha256'],'source_manifest_sha256':read(E/'approved_scope.json')['source_manifest_snapshot_SHA'],'quality_warning':'','source_visual_warnings':row['original_world_proof'].get('source_display_warnings',[]),'approval_receipt':str(receipt),'approval_receipt_sha256':sha(receipt),'original_native_empty_signal_receiver':row['original_world_proof']['original_native_empty_signal_receiver']}
 registry['rows'].append(new_row);coverage=A/'LW后半155_当前覆盖_20261120.json'
 registry.update(accepted=155,blocked=17,coverage_updated_at=datetime.now().astimezone().isoformat(),coverage_receipt=str(coverage),legacy_filename_note='154 in this filename is retained for existing writers/readers. Current rows155, blocked17; frozen154 baseline remains immutable.')
 write(registry_path,registry)
 summary={'result':'PASS','at':datetime.now().astimezone().isoformat(),'accepted_configurations':155,'accepted_appearances':155,'source_universe':172,'excluded_blocked':17,'approved_keys':approved,'blocked_records':blocked,'logical_approval_batch_counts':old['logical_approval_batch_counts']+[1],'previous_frozen154_summary':str(baseline),'previous_frozen154_sha256':sha(baseline),'previous154_current_covers_preserved':True,'already_published37_not_reapplied':True,'newly_accepted_keys':[key],'last_delivery':str(receipt),'last_delivery_sha256':sha(receipt),'current_cover_registry':str(registry_path),'current_cover_registry_sha256':sha(registry_path),'retained_cover_revision_keys':registry['cumulative_revised_cover_keys'],'page_sha256':r['page_sha256'],'resource_gif_appearance_totals':r['resource_gif_appearance_totals'],'native_signal_proof_download_checked':True,'original_source_audit_bytes_unchanged':True,'unsafe_integer_web_encoding':'Exact decimal strings; original source audits/snapshots retain raw numeric bytes and SHA.','notes':'Only16199 removed from blocked18. Other37 and every prior approved current cover preserved; no new capture/render.'}
 write(coverage,summary)
 fix=read(E/'proof_precision_fix.json');fix.update(result='PASS',local_proof=str(E/'local/verification.json'),online_proof=str(E/'online/verification.json'),actual_download_roundtrip_equal=True);write(E/'proof_precision_fix.json',fix)
 perf=r['performance'];body=f'**LW后半当前覆盖：155/172，剩17阻塞。** 仅新增16199 Gold & Red Kingdom，原37及154当前封面保持，14项封面更新仍在。新增A1/B0/C0，累计GIF A222/B14/C0；静图63配置/62外观。local/online复制/凭据下载/详情/手机/登录、性能及GUI14状态通过；线上主体2.65MB，隔离冷首屏桌面{perf[0]["cold_first_screen_seconds"]}s、390px{perf[1]["cold_first_screen_seconds"]}s，均<2秒。来源原注“主体相对偏小”保留详情，原SignalReceiver绑定及空事件证据随凭据下载。已批待接0；本轮为全站基线后第2批，下次第3批或05:53先到回归。[覆盖与缺口](美术资产/LW后半155_当前覆盖_20261120.json) · [交付与接管](美术资产/LW后半救回16199_交付与接管_20261120.md)。以下154/18为历史状态。'
 for p in [R/'README.md',R/'进度.md',A/'原资源动态还原_接管.md',A/'LW后半154_总收口与接管_20261120.md']:
  prepend(p,'lw-half155-current',body.replace('(美术资产/','(') if p.parent==A else body)
 appendix='''
## 16199补充接管与原生凭据

来自最终报审38清单，本批只接其中16199，其余37已上线；源清单本身的pending/ready=false是冻结时历史标记，由03:52仅单key批准覆盖。来源原注“主体相对偏小”保留在详情说明和source_display_warnings；没有把它伪装成新增的leader待审批项。当前后半155/172，剩17；[155覆盖与缺口](LW后半155_当前覆盖_20261120.json)，原154总回执保留历史。当前封面登记继续使用旧`LW后半154_当前封面清单_20261120.json`路径以兼容现有接库脚本，内部已155行，accepted155/blocked17；原14项封面更新不变。

原生SignalReceiver=1，原组件保留、绑定1、原注册事件为空；原Unity.Timeline.dll/构建门禁/原绑定审计已冻结进来源凭据。原审计中的64位m_PathID必须保精度：原JSON/快照及SHA不动，网页投影将超出JavaScript安全范围的整数转十进制字符串并标注编码。首轮下载不等的失败回执和未发布overlay在本批E证据中保留；修正后实际local/online下载对象与本地完全一致，`native_signal_binding_and_guard_proof_downloaded=true`。后续同类走`attach_lw_half_explicit_subset.web_safe_integers`，不可忽略不等断言。

本批证据目录为E盘`E:\\KB_归档\\竞品图库_元数据分片_20261120\\recovered16199_evidence`目录连接。原媒体和原件不删；本窗设备/渲染/删除均0。单key为leader明确补发，不为凑10款重复接原37。
'''
 doc=A/'LW后半救回16199_交付与接管_20261120.md';doc.write_text(doc.read_text(encoding='utf-8')+appendix,encoding='utf-8')
 print(json.dumps({'result':'PASS','half_accepted':155,'blocked':17,'added':[key],'prior37_untouched':True,'current_registry_rows':len(registry['rows']),'coverage':str(coverage)},ensure_ascii=False))
if __name__=='__main__':main()
