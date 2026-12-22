"""Match explicit CastleSurface frame declarations to exact city records and existing sprite names."""
import csv,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
code=CACHE/'puzzles_and_survival/march_motion/lua/castleappearanceconfig.lua'
text=code.read_text(encoding='utf-8');part=text.split('CastleAppearanceConfig.CastleSurface=',1)[1].split('CastleAppearanceConfig.MarchModel=',1)[0]
declared={ident:{'frame_count':int(frames),'world_atlases':int(atlases)} for ident,frames,atlases in re.findall(r'\["(\d+)"\]\s*=\s*\{frameNum=(\d+),worldAtlaNum=(\d+)',part)}
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
images=json.loads((CACHE/'puzzles_and_survival/art_index/images.json').read_text(encoding='utf-8'))
containers=json.loads(Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json').read_text(encoding='utf-8'))
rows=[]
tables={}
for r in records:
    if r.get('project')!='puzzles_and_survival' or r['kind']!='主城外观':continue
    ident=r['key'].rsplit('-',1)[-1]
    if ident not in declared:continue
    keys=list(r.get('resource_keys',{}).values())
    table=Path(r['source']);assert table.is_file()
    if str(table) not in tables:
        with table.open(encoding='utf-8-sig',newline='') as f:tables[str(table)]={row['id']:row for row in csv.DictReader(f)}
    source_row=tables[str(table)][ident]
    matches=[x for x in images if x.get('type')=='Sprite' and any(x.get('name','')==k or x.get('name','').startswith(k+'_') for k in keys if k)]
    row={'record':r['key'],'name':r['name'],'version':r['version'],'source_table':r.get('source'),'resource_keys':r.get('resource_keys'),'explicit_sequence':declared[ident],'source_lua':str(code),'lua_sha256':hashlib.sha256(code.read_bytes()).hexdigest(),'existing_sprites':len(matches),'sprite_names':[x['name'] for x in matches],'sprite_containers':sorted(set(x['container'] for x in matches if x.get('container'))),'gap':'这是原Lua明确的帧数声明；还须核世界地图调用、精确序列名、原播放间隔/宿主/附属层，不能用UI单图或任意帧率补齐。'}
    row['source_mulFrame']=source_row.get('mulFrame');row['source_icon']=source_row.get('icon')
    row['dynamic_branch_enabled']=int(source_row.get('mulFrame') or 0)>0
    row['expected_world_sequence_names']=[source_row['icon']+'_'+str(i) for i in range(1,declared[ident]['frame_count']+1)]
    names=set(x['name'] for x in images)
    row['exact_frames_found']=[n for n in row['expected_world_sequence_names'] if n in names]
    atlas='castle_'+source_row['icon']
    row['sequence_atlas_containers']=[k for k in containers if Path(k).stem==atlas or Path(k).stem.startswith(atlas+'_')]
    rows.append(row)
p=ROOT/'美术资产/P&S_主城序列帧候选核查_20261119.json'
p.write_text(json.dumps({'scope':'Exact ID match to CastleSurface declarations only; not global dynamic verdict, not runtime acceptance','rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'explicit_declared_ids':len(declared),'matched_city_records':len(rows),'dynamic_branch_enabled':sum(r['dynamic_branch_enabled'] for r in rows),'complete_frame_sets':sum(len(r['exact_frames_found'])==r['explicit_sequence']['frame_count'] for r in rows),'with_sequence_atlas':sum(bool(r['sequence_atlas_containers']) for r in rows),'sample_atlas_search':{'name':rows[0]['name'],'expected':'castle_'+rows[0]['source_icon'],'found':rows[0]['sequence_atlas_containers']},'output':str(p)},ensure_ascii=False))
