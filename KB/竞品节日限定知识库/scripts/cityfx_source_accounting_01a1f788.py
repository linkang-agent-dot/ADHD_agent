"""Classify the 36 original scope rows without changing shared catalog keys or counting baselines as FX."""
import collections,hashlib,json
from datetime import datetime
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(A/'scope.json');rows=[]
for r in scope['records']:
    sid=r.get('skin_id');game=r['game'];entry={k:r.get(k) for k in ['key','game','skin_id','name','source','resource_keys']}
    if (game,sid) in [('Last War','40000'),('Last Asylum','2001'),('Top Force','4001')]:
        entry.update(status='source_no_effect_baseline',new_appearances=0,reason='原表默认/无特效且资源字段空；不是缺1款待补的实际FX。')
    elif game=='Last War':
        files=list(A.glob(sid+'_*_交付候选.json'));assert len(files)==1;d=read(files[0]);assert d['qualified'] and d['visual_reviewed'];entry.update(status='new_self_qualified_pending_leader',new_appearances=1,candidate=str(files[0]),candidate_sha256=sha(files[0]),ready_for_gallery=False)
    elif game=='Last Asylum':entry.update(status='existing_original_client_reference',new_appearances=0,reason='2004~2009既有约20秒原客户端连续实拍，保留LA原接管入口；本窗未重复产出，未冒称相位零完整周期。')
    elif game=='Top Force' and sid=='4004':entry.update(status='source_disabled_empty',new_appearances=0,reason='原表IfShow=False，Name/Model/ModelWorld空、ModelWorldHigh=0，不补图标冒充。')
    elif game=='Top Force':entry.update(status='blocked_original_package_and_default_host',new_appearances=0,reason='精确Model已定位且既有孤立GIF；已核两处本地TopForce缓存未找到对应unitypackage/默认城体。gamelab /api/me于15:53仍502，未取到原包；不拿孤立FX或静图代组合动态。')
    else:
        assert game=='WOS';entry.update(status='blocked_original_dynamic_source',new_appearances=0,reason='原gamelab项目404未恢复，本轮平台/api/me502；按派单不绕源、不装游戏。原表6ID与公开128px FrostSphere6参考分账，不强绑/不计12独立外观。',source_record_type='config_id' if sid else 'unbound_public_reference')
    rows.append(entry)
totals=dict(collections.Counter(r['status'] for r in rows));assert len(rows)==36 and sum(r['new_appearances'] for r in rows)==12
result=dict(at=datetime.now().astimezone().isoformat(),scope_sha256=sha(A/'scope.json'),source_records=36,new_self_qualified=12,leader_approved=0,ready_for_gallery=0,totals=totals,records=rows)
(A/'来源分账_36条.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False))
