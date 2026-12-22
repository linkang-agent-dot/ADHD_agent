"""Keep default marching examples visible without counting them as restored cosmetic skins."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
from core_appearance_scope import GAMES,category,compliant,default_example,identity,verified_motion,is_default_reference
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
ap=argparse.ArgumentParser();ap.add_argument('--online-proof',type=Path);a=ap.parse_args()
if a.online_proof:
    proof=json.loads(a.online_proof.read_text(encoding='utf-8'));assert proof['result']=='PASS' and proof['online']
    target=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');sha=hashlib.sha256(target.read_bytes()).hexdigest()
    assert all(v['tested_targets'][str(target)]==sha for v in proof['views'])
index=ART/'八款游戏皮肤索引.json'
records=json.loads(index.read_text(encoding='utf-8'))['records']
march=[r for r in records if category(r)=='march_skin']
rows=[]
for game in GAMES:
    source=[r for r in march if r['game']==game]
    skins=[r for r in source if not is_default_reference(r)]
    defaults=[r for r in source if is_default_reference(r)]
    ready=[r for r in skins if compliant(r)]
    produced=[r for r in skins if verified_motion(r)]
    examples=[r for r in defaults if default_example(r)]
    rows.append({'game':game,'source_configurations_including_default':len(source),'skin_source_configurations':len(skins),'default_source_configurations':len(defaults),'skin_gif_produced_configurations':len(produced),'skin_gif_produced_appearances':len({identity(r) for r in produced}),'skin_verified_configurations':len(ready),'skin_verified_appearances':len({identity(r) for r in ready}),'default_verified_examples':[{'key':r['key'],'name':r['name']} for r in examples]})
total={key:sum(r[key] for r in rows) for key in ['source_configurations_including_default','skin_source_configurations','default_source_configurations','skin_gif_produced_configurations','skin_gif_produced_appearances','skin_verified_configurations','skin_verified_appearances']}
total['default_verified_examples']=sum(len(r['default_verified_examples']) for r in rows)
assert total['source_configurations_including_default']==total['skin_source_configurations']+total['default_source_configurations']
assert total['skin_verified_configurations']<=total['skin_gif_produced_configurations']<=total['skin_source_configurations']
assert all(r['key']!='puzzles_and_survival-skin-march-1' for r in march if not r.get('is_default') and compliant(r))
out=ART/'行军皮肤与默认样例_分账_20261119.json'
data={'updated_at':datetime.now().astimezone().isoformat(),'source_index':str(index),'source_index_sha256':hashlib.sha256(index.read_bytes()).hexdigest(),'definition':'原is_default、原表默认获取或同一默认world根的参考记录另计，不计非默认皮肤完成；原is_default字段不改写，资格依据保留独立证据。','total':total,'games':rows,'website_limits':'线上默认样例与皮肤进度已分列并通过新鲜证明。' if a.online_proof else '当前批分账尚待统一网页验收。','online_proof':str(a.online_proof) if a.online_proof else None}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
matrix_path=ART/'核心三类_进度矩阵_20261119.json'
raw=matrix_path.read_text(encoding='utf-8');matrix=json.loads(raw)
assert matrix['scope']==['主城皮肤','行军皮肤','行军特效']
matrix['march_skin_only_accounting']={'source':str(out),'updated_at':data['updated_at'],'totals':total,'website_pending':not bool(a.online_proof),'note':data['definition']}
assert matrix_path.read_text(encoding='utf-8')==raw
matrix_path.write_text(json.dumps(matrix,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'totals':total,'matrix_updated':True,'website_changed':False},ensure_ascii=False))
