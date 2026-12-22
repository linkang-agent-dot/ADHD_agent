"""Audit raw appearance type coverage without writing the shared gallery."""
import csv,json,re,hashlib
from pathlib import Path
from collections import Counter

ROOT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
OUT=ROOT/'美术资产/交付暂存/C行军特效_20261120/01a1f6a7'

def main():
    catalog=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8-sig'))['records']
    results=[]
    for game in sorted({r['game'] for r in catalog}):
        paths=sorted({r.get('source') for r in catalog if r['game']==game and r.get('source')})
        tables=[]
        for raw in paths:
            p=Path(raw)
            if p.suffix.lower()!='.csv' or not p.is_file():continue
            with p.open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.DictReader(f))
            if not rows:continue
            fields=list(rows[0]);types=[k for k in ['Type','type','skin_type','itemType'] if k in fields]
            if not types:continue
            names=[k for k in fields if k.lower() in ['name','name_zh','name__cn','skinname','desc','description','desc_zh','description_zh']]
            table={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(rows),'types':{},'possible_c_rows':[],'unmapped_types':[]}
            lang_candidates=list(p.parents[2].glob('probe_20261116/lang/*.json')) if p.parents[2].exists() else []
            language={}
            for lp in lang_candidates:
                if lp.name in ['zh_CN.json','ChineseSimplified.json']:
                    language=json.loads(lp.read_text(encoding='utf-8-sig'))
            for field in types:
                table['types'][field]=dict(Counter(r[field] for r in rows))
            for row in rows:
                semantic=' '.join(row.get(k,'') for k in names)
                type_values=' '.join(row.get(k,'') for k in types)
                if re.search(r'行军特效|拖尾|出征尾|march[_ ]?(?:tail|effect)|troop[_ ]?(?:tail|effect)',semantic+' '+type_values,re.I):
                    table['possible_c_rows'].append({k:row[k] for k in fields if k in names+types or k.lower() in ['id','internalid','para1','worldformation','model','model_world','itemchildtype']})
                if (game in ['Last War','Last Z','Dark War'] and row.get('type') in ['5','7','8','11']) or (game=='State of Survival' and row.get('Type')=='battle_effect'):
                    slim={k:row[k] for k in fields if k in names+types or k.lower() in ['id','internalid','para1','model','model_world','model_3d','image','icon']}
                    slim['localized_name']=language.get(row.get('name'),row.get('name'))
                    table['unmapped_types'].append(slim)
            tables.append(table)
        unknown=[{k:r.get(k) for k in ['key','skin_id','name','kind','source_rows','resource_keys']} for r in catalog if r['game']==game and '其他外显' in r.get('kind','')]
        results.append({'game':game,'tables':tables,'unclassified_existing':unknown})
        print(game,[(Path(t['path']).name,t['rows'],list(t['types']),len(t['possible_c_rows'])) for t in tables], 'unknown',unknown)
        for t in tables:
            if t['unmapped_types']:print('UNMAPPED',json.dumps(t['unmapped_types'],ensure_ascii=False)[:6500])
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'八家原表type核验.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
