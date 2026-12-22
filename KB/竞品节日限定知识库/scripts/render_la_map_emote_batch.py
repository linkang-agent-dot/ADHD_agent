"""Render each finite LA MapEmoji binding once, preserving every source-result file for review."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum/map_emote_original')
manifest=json.loads((ROOT/'美术资产/LA_行军表情_原链与候选_20261119.json').read_text(encoding='utf-8'));results=[]
for row in manifest['rows']:
    prefab=Path(row['spine_prefab']).stem.lower();tag='zan' if prefab=='w_emo_xiliya_zan' else prefab
    inspection=BASE/(tag+'_dependency_inspection.json');source=json.loads(inspection.read_text(encoding='utf-8'))
    command=[sys.executable,'-u','-X','utf8',str(Path(__file__).with_name('render_la_original_spine_emote.py')),'--inputs',source['render_inputs'],'--stem',Path(source['skeleton_file']).stem,'--inspection',str(inspection),'--animation',row['animation']]
    run=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if run.returncode:
        results.append({'key':row['key'],'name':row['name'],'status':'render_failed','error':(run.stdout+run.stderr)[-2500:]});print(json.dumps(results[-1],ensure_ascii=False),flush=True)
    else:
        status=json.loads(run.stdout.strip().splitlines()[-1]);result=json.loads(Path(status['candidate']).read_text(encoding='utf-8'))
        assert result['animation']==row['animation'];results.append({'key':row['key'],'name':row['name'],'status':'candidate_not_reviewed','result':status['candidate'],'frames':result['frames'],'duration_seconds':result['duration_seconds'],'contact_sheet':result['contact_sheet']})
        print(json.dumps(results[-1],ensure_ascii=False),flush=True)
    (ROOT/'美术资产/LA_行军表情_还原批次_20261119.json').write_text(json.dumps({'rows':results,'reviewed':False,'published':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'rendered':sum(r['status']=='candidate_not_reviewed' for r in results),'failed':sum(r['status']=='render_failed' for r in results),'manifest':str(ROOT/'美术资产/LA_行军表情_还原批次_20261119.json')},ensure_ascii=False))
