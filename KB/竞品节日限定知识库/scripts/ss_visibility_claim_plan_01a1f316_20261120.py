"""Claim the next ten source-audited front157 roots; reuse exact cached physical bundles."""
import argparse,json,hashlib,shutil
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';O=E/'官方DLC_0554';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);ap.add_argument('--count',type=int,default=10);ap.add_argument('--family',choices=['visibility','sorting','effects','probe'],default='visibility');args=ap.parse_args();assert 1<=args.count<=10 and args.revision.isascii() and args.revision.replace('_','').isalnum();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage('E:/').free>=1*2**30
scope=current_scope();excluded={r['id'] for r in read(A/'manifest.json')['records'] if r.get('qualified')}
for p in A.glob('认领_前段Visibility*.json'):excluded.update(read(p)['ids'])
audit=read(E/'来源证据/本窗Night120_Visibility字段适用性.json');candidates={r['id']:r for r in audit['records'] if r['id'] in scope['active']&scope['first'] and r['matches_peer_Visibility_type0_field_scope'] and not r['other_classes'] and r['has_native_PS_or_Animator'] and r['id'] not in excluded}
if args.family in ['sorting','effects','probe']:
 candidates={}
 allowed={'RendererSortingLayerModifier'}|({'ParticleVisualEffect','SimpleVisualEffect'} if args.family=='effects' else set())
 for r in read(E/'来源证据/余项Night原字段候选_1512.json')['records']:
  if r['id'] not in scope['active']&scope['first'] or r['id'] in excluded or not r['all_original_Night_nullable_Visibility_scope'] or bool(r['has_PS_or_Animator'])!=(args.family!='probe') or not set(r['other_classes'])<=allowed:continue
  effects=[s for s in r['other_scripts'] if s['class'] in ['ParticleVisualEffect','SimpleVisualEffect']]
  if args.family=='effects' and not effects:continue
  sorters=[s for s in r['other_scripts'] if s['class']=='RendererSortingLayerModifier'];layers={s['source_fields']['m_SortingLayerName'] for s in sorters}
  if sorters and (len(layers)!=1 or not next(iter(layers))):continue
  candidates[r['id']]=dict(r,sorter_count=len(sorters),sorter_layer=next(iter(layers)) if layers else None,effect_count=len(effects),night_count=sum(r['night_types'].values()),original_Night_types=sorted(int(k) for k,v in r['night_types'].items() for _ in range(v)))
ids=[r['id'] for r in read(A/'加载映射总账.json')['records'] if r['id'] in candidates][:args.count];assert len(ids)==args.count,('fewer eligible unclaimed source-audited roots than requested',ids);validate_ids(ids)
claim=A/('认领_前段Visibility_'+args.revision+'.json');planpath=B/('前段Visibility_'+args.revision+'_取源计划.json');D=E/'下载输入'/('ss_visibility_'+args.revision);assert not claim.exists() and not planpath.exists() and not D.exists()
bundles={r['id']:r for r in read(O/'bundle_rows_GR.json')};names={(r['group'],r['name']):r for r in bundles.values()};deps=read(O/'bundle_dependencies_GR.json');assets={r['name']:r for r in read(O/'asset_rows_GR.json')};roots=[]
for sid in ids:
 r=read(B/'其余219原根'/(sid+'.json'))
 if args.family=='visibility':assert r['scripts'] and all(s['class']=='NightElement' and s['source_fields']['type']==0 for s in r['scripts'])
 else:assert r['scripts'] and {s['class'] for s in r['scripts']}<={'NightElement','RendererSortingLayerModifier'}|({'ParticleVisualEffect','SimpleVisualEffect'} if args.family=='effects' else set()) and candidates[sid]['all_original_Night_nullable_Visibility_scope']
 roots.append({'id':sid,'name':r['name'],'resource_key':r['resource_key'],'bundle':r['source_bundle'],'asset_entry':assets[r['resource_key']]})
seen=set();todo=[r['bundle']['id'] for r in roots]
while todo:
 bid=todo.pop()
 if bid in seen:continue
 seen.add(bid);todo.extend(deps.get(bundles[bid]['name'],[]))
physical={};logical=[]
for bid in sorted(seen):
 b=bundles[bid];p=names[(b['group'],b['vfs'])] if b['vfs'] else b;physical[p['id']]=p;logical.append(dict(b,physical_bundle_id=p['id']))
known={}
for p in [O/'全部必要物理源已验.json',B/'必要物理源定位.json',B/'Visibility2/必要物理源定位.json',*B.glob('前段Visibility*/必要物理源定位.json')]:
 for r in read(p)['records']:
  if Path(r['path']).is_file():known[r['catalog']['id']]=r
pending=[b for bid,b in physical.items() if bid not in known];reuse=[known[bid] for bid in physical if bid in known];at=datetime.now().astimezone().isoformat();plan={'at':at,'authority':'leader09:32 continue unapproved original front157; exact source-scope audited and locally claimed','version':'1.27.200.5155','selected_ids':ids,'selected_roots':roots,'logical_bundles':logical,'physical_downloads':list(physical.values()),'reuse':reuse,'downloads':pending,'logical_count':len(logical),'physical_count':len(physical),'pending_count':len(pending),'pending_bytes':sum(b['size'] for b in pending),'qualified_count':0}
assert plan['pending_bytes']+512*2**20<shutil.disk_usage('E:/').free
claim.write_text(json.dumps({'at':at,'ids':ids,'records':[candidates[sid] for sid in ids],'family':args.family,'scope':'own unfinished original front157 only, no approved/delegated/in-flight ID','new_A_B_C':[0,0,0],'source_and_host_qualification_pending':True,'plan':str(planpath)},ensure_ascii=False,indent=2),encoding='utf-8');planpath.write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');D.mkdir();(D/'download_plan.json').write_bytes(planpath.read_bytes());s=(R/'scripts/ss_city_dlc_source_fetch_01a1f316_20261120.py').read_text(encoding='utf-8-sig');assert s.count("len(plan['selected_ids'])==10")==1;s=s.replace("len(plan['selected_ids'])==10","len(plan['selected_ids'])=="+str(args.count));(D/'download.py').write_text(s,encoding='utf-8')
p=A/'分工_SS_20261120.md';s=p.read_text(encoding='utf-8-sig');label={'visibility':'纯type0原空引用','sorting':'原0/int.MaxValue空功能引用Night＋原非空层排序','effects':'原空引用Night＋原VisualEffect逐字段绑定','probe':'原空引用Night/排序·无PS或Animator，先观测原Shader动态（不预计合格）'}[args.family];p.write_text('<!-- CLAIM_FRONT_VISIBILITY_'+args.revision+' -->\n01a1f316认领后续'+label+'前段'+str(args.count)+'根：'+','.join(ids)+'。排除所有已批/让渡及已认领在途，先闭包与源审计，未验不计。见['+claim.stem+']('+claim.name+')。\n\n'+s,encoding='utf-8')
print(json.dumps({'ids':ids,'claim':str(claim),'plan':str(planpath),'input':str(D),'logical':len(logical),'physical':len(physical),'downloads':len(pending),'download_MiB':round(plan['pending_bytes']/2**20,2),'candidate_roots_left_after_claim':len(candidates)-args.count},ensure_ascii=False))
