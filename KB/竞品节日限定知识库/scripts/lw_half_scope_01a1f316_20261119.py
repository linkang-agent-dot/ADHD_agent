"""Read the frozen ledger in its original order; partition only its 344 DLC dynamics."""
import json,hashlib
from datetime import datetime
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119'
d=json.loads((A/'主城判定总账_第4轮.json').read_text(encoding='utf-8'))
lw=[r for r in d['records'] if r['game']=='Last War' and r['has_dynamic']=='是' and 'source_audit_round4' in r]
assert len(lw)==344,len(lw)
out=A/'LW_后半_01a1f316';out.mkdir(exist_ok=True)
def slim(row,i):
 a=row['source_audit_round4'];return {'ordinal':i+1,'key':row['key'],'id':a['id'],'name':row['name'],'configured_root':a['configured_root'],'component_counts':a['component_counts'],'root_path_id':a['root_path_id'],'source':a['source'],'source_audit':row['evidence_manifest']}
first=[slim(r,i) for i,r in enumerate(lw[:172])];ours=[slim(r,i+172) for i,r in enumerate(lw[172:])]
foreign={r['configured_root'] for r in first};overlap=[r for r in ours if r['configured_root'] in foreign]
assert not overlap,overlap
report={'at':datetime.now().astimezone().isoformat(),'goal':'原源、原机位和原配套效果完整可认的LW后半动态主城GIF，满10配置报leader','authority':'leader22:15分工，DW原PS暂停不安装新Unity','owner':'01a1f316','source_ledger':str(A/'主城判定总账_第4轮.json'),'source_ledger_sha256':hashlib.sha256((A/'主城判定总账_第4轮.json').read_bytes()).hexdigest(),'selection':'ledger records insertion order, game Last War + has_dynamic 是 + source_audit_round4; exclude prior16002 outside344','full_count':344,'start_ordinal':173,'end_ordinal':344,'count':len(ours),'previous_boundary':first[-1],'records':ours,'distinct_roots':len({r['configured_root'] for r in ours}),'overlap_with_first_half':[],'already_rendering_roots':[],'last_main_window_report':'22:05纯底修订已交；22:11会话正适配SimpleAnimation，前10范围10007/10010/15005/6/7/8/12/13/14/15，不在后半','ready_for_gallery':False,'website_modified':False}
(out/'范围与避撞.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
shape=Counter(tuple((k,r['component_counts'].get(k,0)) for k in ['Animator','Animation','PlayableDirector','MonoBehaviour']) for r in ours)
print(json.dumps({'count':len(ours),'distinct_roots':report['distinct_roots'],'first':ours[0],'last':ours[-1],'previous_key':first[-1]['key'],'component_patterns':[{'pattern':dict(k),'count':v} for k,v in shape.items()],'out':str(out)},ensure_ascii=False)[:3000])
