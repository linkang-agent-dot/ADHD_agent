"""Read original day/night hierarchy and bounded catalog-name evidence; no asset writes."""
import collections,json,sys
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
audit=read(E/'来源证据/Night20_原序列化字段.json')
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
rows=[]
for row in audit['records']:
    env=UnityPy.load(row['source_path']);objects={o.path_id:o for o in env.objects}
    trees={o.path_id:o.read_typetree() for o in objects.values() if o.type.name in ('GameObject','Transform','SpriteRenderer')}
    night_go={s['original_tree']['m_GameObject']['m_PathID'] for s in row['scripts']}
    go_transform={t['m_GameObject']['m_PathID']:t for p,t in trees.items() if objects[p].type.name=='Transform'}
    def lineage(gid):
        chain=[];seen=set()
        while gid and gid not in seen:
            seen.add(gid);g=trees[gid];chain.append({'path_id':gid,'name':g['m_Name'],'active':bool(g['m_IsActive']),'has_night':gid in night_go})
            tr=go_transform[gid];parent=tr['m_Father']
            if parent['m_FileID'] or not parent['m_PathID']:break
            gid=trees[parent['m_PathID']]['m_GameObject']['m_PathID']
        return chain
    sprites=[]
    for pid,t in trees.items():
        if objects[pid].type.name!='SpriteRenderer':continue
        chain=lineage(t['m_GameObject']['m_PathID'])
        sprites.append({'path_id':pid,'hierarchy':chain,'night_ancestry':any(g['has_night'] for g in chain),'active_self_and_ancestors':all(g['active'] for g in chain),'enabled':t['m_Enabled'],'sprite':t['m_Sprite']})
    night=[]
    for s in row['scripts']:
        t=s['original_tree'];night.append({'path_id':s['identity']['path_id'],'hierarchy':lineage(t['m_GameObject']['m_PathID']),'sprite_name':t['SpriteName'],'renderer':t['SpriteRenderer']})
    rows.append({'id':row['id'],'name':row['name'],'resource_key':row['resource_key'],'sprites':sprites,'night':night,'non_night_sprite_count':sum(not s['night_ancestry'] for s in sprites),'non_night_nonnull_sprite_count':sum(not s['night_ancestry'] and bool(s['sprite']['m_PathID']) for s in sprites)})
    print(row['id'],'sprites',len(sprites),'main_nonnull',rows[-1]['non_night_nonnull_sprite_count'],'night',len(night),flush=True)
assets=read(Path('E:/CompetitorRender/SSCity_01a1f316_20261120/官方DLC_0554/asset_rows_GR.json'))
names=sorted({n['sprite_name'] for r in rows for n in r['night'] if n['sprite_name']})
catalog_evidence={}
for term in ('2024earth_lv1','2024earth','night','regionart','artreplace'):
    matches=[a for a in assets if term in a['name'].lower()]
    catalog_evidence[term]={'total':len(matches),'first40':matches[:40]}
out=E/'来源证据/Night20_主体与夜景层级.json'
out.write_text(json.dumps({'source_assets_mutated':False,'records':rows,'night_names_count':len(names),'catalog_probe':catalog_evidence},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'out':str(out),'all20_main_nonnull':all(r['non_night_nonnull_sprite_count'] for r in rows),'catalog_probe':catalog_evidence},ensure_ascii=False))
