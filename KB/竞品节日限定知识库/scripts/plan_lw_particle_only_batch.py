"""Choose source-proven PS-only city roots; this does not mark previews qualified."""
import json,re,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1'
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
folder=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'
rows=[]
for path in folder.glob('*.json'):
    if not re.fullmatch(r'\d+',path.stem):continue
    record=json.loads(path.read_text(encoding='utf-8'));counts=record['component_counts']
    if not counts.get('ParticleSystem') or any(counts.get(k) for k in ['Animator','Animation','PlayableDirector','SkinnedMeshRenderer']):continue
    env=UnityPy.load(Path(record['source']['path']).read_bytes());scripts=[]
    for o in env.objects:
        if o.type.name!='MonoBehaviour':continue
        t=o.read_typetree();ptr=t['m_Script']
        if ptr['m_FileID']:scripts.append('UNRESOLVED_EXTERNAL_SCRIPT');continue
        scripts.append(o.assets_file.objects[ptr['m_PathID']].read_typetree()['m_ClassName'])
    if any(s!='SceneLODEffect' for s in scripts):continue
    priority=0 if any(k in record['name'] for k in ['南瓜','圣诞','雪','万圣','复活','情人','周年','龙','春节','狂欢','冬','夏','圣节']) else 1
    rows.append({'id':record['id'],'key':record['key'],'name':record['name'],'root':record['configured_root'],'source':record['source']['path'],'particle_count':counts['ParticleSystem'],'scripts':scripts,'priority':priority})
rows.sort(key=lambda r:(r['priority'],int(r['id'])))
out=BASE/'night/particle_only_candidates.json';out.write_text(json.dumps({'records':rows,'qualified':False,'scope':'source-only playback shortlist; render and cycle acceptance still pending'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'candidates':len(rows),'first20':[{k:r[k] for k in ['id','name','particle_count','scripts']} for r in rows[:20]],'output':str(out)},ensure_ascii=False))
