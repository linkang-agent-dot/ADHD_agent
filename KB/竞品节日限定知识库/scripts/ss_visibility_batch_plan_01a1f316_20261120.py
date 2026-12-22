"""Claim ten unfinished front-half pure Visibility roots, then reuse the exact official-DLC planner."""
import json,hashlib
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope,validate_ids
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=current_scope();audit=read(E/'来源证据/本窗Night120_Visibility字段适用性.json');candidates={r['id']:r for r in audit['records'] if r['id'] in scope['active']&scope['first'] and r['matches_peer_Visibility_type0_field_scope'] and not r['other_classes'] and r['has_native_PS_or_Animator'] and r['id'] not in {'29200668','29200712'}}
order=[r['id'] for r in read(A/'加载映射总账.json')['records']];ids=[sid for sid in order if sid in candidates][:10];assert len(ids)==10;validate_ids(ids);receipt={'at':datetime.now().astimezone().isoformat(),'ids':ids,'scope':'own unfinished original1~157 only; no approved or delegated ID','records':[candidates[sid] for sid in ids],'original_type0_null_fields_only':True,'new_A_B_C':[0,0,0],'source_and_host_qualification_pending':True};out=A/'认领_前段Visibility10_1338.json';assert not out.exists();out.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'分工_SS_20261120.md';s=p.read_text(encoding='utf-8-sig');prefix='<!-- CLAIM_FRONT_VISIBILITY10_01a1f316_1338 -->\n认领：01a1f316仅做原前157未批纯Night.type0动态十根 '+','.join(ids)+'；原字段null范围已审，先全PPtr闭合/原生/实际GIF，未验不计。精确原序与字段证据见[认领](认领_前段Visibility10_1338.json)。已批30、其他窗在途、两次20释放均不动。\n\n';assert 'CLAIM_FRONT_VISIBILITY10_01a1f316_1338' not in s;p.write_text(prefix+s,encoding='utf-8')
p=R/'scripts/ss_extra_native2_plan_01a1f316_20261120.py';code=p.read_text(encoding='utf-8-sig')
for old,new in [("['29201111','29201112']",repr(ids)),("assert r['native_only_dynamic_candidate']","assert r['scripts'] and all(s['class']=='NightElement' and s['source_fields']['type']==0 for s in r['scripts'])"),('新定位原生2_取源计划.json','前段Visibility10_取源计划.json'),('ss_extra_native2_0942','ss_visibility10_1338')]:assert code.count(old)==1,(old,code.count(old));code=code.replace(old,new)
anchor="pending=[b for bid,b in physical.items() if bid not in known]";assert code.count(anchor)==1;code=code.replace(anchor,"known.update({r['catalog']['id']:r for r in read(B/'Visibility2/必要物理源定位.json')['records']});"+anchor)
old='code=code.replace("len(plan[\'selected_ids\'])==10","len(plan[\'selected_ids\'])==2")';assert code.count(old)==1;code=code.replace(old,"code=code.replace(\"len(plan['selected_ids'])==10\",\"len(plan['selected_ids'])==10\")")
exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
print(json.dumps({'claimed_ids':ids,'count':len(ids),'authority':'leader09:32 continue unapproved front157 +09:21 claim before work'},ensure_ascii=False))
