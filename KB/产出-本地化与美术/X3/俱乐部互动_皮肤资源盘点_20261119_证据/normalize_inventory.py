"""Normalize existing legal fallback, publication evidence and two-branch comparison."""
import sys,json,re,collections
from pathlib import Path
ROOT=Path(__file__).parent;sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9'
D={b:json.loads((ROOT/('scan_'+b+'.json')).read_text(encoding='utf-8')) for b in ['df','audit']}
for b,j in D.items():
 s=Snapshot(b);aos=s.table('ActvOnline__ActvOnline');cache={}
 def load(n):
  if n not in cache:cache[n]={r['_id']:r for r in s.table(n)}
  return cache[n]
 byid={r['id']:r for r in j['skins']}
 for row in j['skins']:
  row['missing']=[t for t in row['missing'] if not t.startswith('皮肤专属互动行无')]
  if not row['effective_interact']:row['missing'].append('该英雄没有可用互动配置行')
  row['legacy_two_layers_ready']=(row['basic_count']==9 and row['mask']['exists'] and row['layers']['drink']['video']['exists'] and (row['legacy_whisper_available'] or row['layers']['whisper']['qte']['complete']) and row['layers']['drink']['locked_ok'] and row['layers']['whisper']['locked_ok'] and row['frame_ok'] and not row['talk_missing'] and bool(row['own_interact'] or row['skin_row'].get('AdvanceFromSkinID')))
  row['layers_enabled_by_skin_route']=bool(row['own_interact'] or row['skin_row'].get('AdvanceFromSkinID'))
  pub=row['publication_refs']
  for ref in pub['activity_table_refs']:
   rr=load(ref['table']).get(ref['id'],{});is_task=ref['table']=='ActvTask__ActvTask';is_slot=ref['table']=='ActvSlotMachine__ActvSlotMachine';target=rr.get('ContentID') if is_task else rr.get('ID') if is_slot else None
   ref['usage']='展示引用' if all(re.search(r'Preview|Show|Skin',f,re.I) for f in ref['fields']) else '奖励/道具引用'
   if not target:continue
   for ao in aos:
    if ao.get('ContentID')==target and (not is_task or ao.get('ActvType')=='5'):
     rec={'id':ao['ID'],'name':ao.get('ActvName',''),'notes':ao.get('ActvDesc',''),'is_on':ao.get('IsOn',''),'line':ao['_line'],'via':ref['table']+'#'+ref['id']+' '+ref['usage']}
     if rec not in pub['activities']:pub['activities'].append(rec)
  if row['skin_row'].get('AdvanceFromSkinID'):
   parent=byid.get(row['skin_row']['AdvanceFromSkinID']);pub['advance_from']={'id':parent['id'],'name':parent['name']} if parent else None
  if row['id'] in ['104704','104405']:row['recent_tags'].append('圣诞返场候选·未定稿')
  if row['id']=='101705':row['recent_tags'].append('猜酒杯奖励·排期待核')
  if row['id']=='103001':row['recent_tags']=['2025圣诞存量（非2026定稿）']
  txt=' '.join(a['name']+' '+a.get('notes','') for a in pub['activities'])
  if '黑五' in txt and '黑五' not in row['recent_tags']:row['recent_tags'].append('黑五')
 for row in j['skins']:
  p=row['publication_refs'];parent=byid.get(row['skin_row'].get('AdvanceFromSkinID'));row['inherited_publication']=parent['publication_refs'] if parent else None
  p['evidence_level']='活动链' if p['activities'] else '礼包奖励链' if any(x['is_on']!='0' for x in p['packs']) else '活动表引用' if p['activity_table_refs'] else '仅道具/进阶配置'
  if parent and parent['publication_refs']['activities']:p['evidence_level']='进阶关联活动链'
 # Read fresh collection source bytes / record blob identities at both refs.
 ps=['client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs','client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.cs','client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/AssetBundleCollect.HeroClubQte.cs','client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset']
 j['pack_source_blobs']={p:s.tree[p] for p in ps};j['used_dks_build_ready']=all(v['const'] or v['whitelist'] for v in j['used_dks'].values())
 for p in ps:
  dst=ROOT/'source'/b/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(s.get(p))
 # Persist refined interpretation, preserving the measured strict 1/141/2 status.
 (ROOT/('scan_'+b+'.json')).write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');s.close()
idx={b:{r['id']:r for r in j['skins']} for b,j in D.items()};assert set(idx['df'])==set(idx['audit']);rows=[]
for sid,r in idx['df'].items():
 ar=idx['audit'][sid];x=dict(r);x['audit']=ar;x['branch_differences']=[]
 for k in ['status','basic_count','frame_ok','quality','legacy_whisper_available','legacy_two_layers_ready']:
  if r[k]!=ar[k]:x['branch_differences'].append(k)
 x['basic_file_same_across_branches']=all(v['blob']==ar['basic'][k]['blob'] for k,v in r['basic'].items());x['status']='full' if r['status']==ar['status']=='full' else 'none' if r['status']==ar['status']=='none' else 'partial';rows.append(x)
outfits=[r for r in rows if not r['is_base']];base=[r for r in rows if r['is_base']];priority={'活动链':0,'进阶关联活动链':0,'礼包奖励链':1,'活动表引用':2,'仅道具/进阶配置':3}
def sortkey(r):return (priority[r['publication_refs']['evidence_level']],not bool(r['recent_tags']),{'none':0,'partial':1,'full':2}[r['status']],int(r['id']))
outfits.sort(key=sortkey);base.sort(key=lambda r:int(r['id']));out={'pins':{b:j['sha'] for b,j in D.items()},'hero_skin_rows':len(rows),'outfits':outfits,'base':base,'counts_outfits':dict(collections.Counter(r['status'] for r in outfits)),'counts_all':dict(collections.Counter(r['status'] for r in rows)),'basic_complete_outfits':sum(r['basic_count']==9 and r['audit']['basic_count']==9 for r in outfits),'legacy_two_layers_ready':[r['id'] for r in outfits if r['legacy_two_layers_ready'] and r['audit']['legacy_two_layers_ready']],'strict_parity_definition':'9专用动作+遮罩；共饮视频/首帧；耳语QTE JSON/5语成片/语音；第2层首帧；边框；可用配置和16语对白；DK/收集。旧视频可用但不等于新QTE满配。','publication_definition':'仅仓内道具/奖励/礼包/活动引用证据；不冒称iGame已部署或真实上服。','christmas_definition':'11-17人设草案中104704/104405是返场候选未拍板；新做圣诞皮肤尚无已确认ID，不纳入现有表数量。','differences':[r['id'] for r in rows if r['branch_differences'] or not r['basic_file_same_across_branches']]}
(ROOT/'inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('outfits',len(outfits),out['counts_outfits'],'base',len(base),'basic',out['basic_complete_outfits'],'legacy',len(out['legacy_two_layers_ready']),'diff',out['differences'])
# Keep producer consistent with the legal base-config fallback interpretation.
p=ROOT/'scan_club_skins.py';t=p.read_text(encoding='utf-8-sig');t=t.replace("  if not own and not base:missing.append('皮肤专属互动行无（'+('回退原皮行'+effective['ID'] if effective else '英雄基础行也无')+'）')", "  if not effective:missing.append('该英雄没有可用互动配置行')");p.write_text(t,encoding='utf-8')
