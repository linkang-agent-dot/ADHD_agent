"""Source-root shortlist within front172; does not qualify media or infer animation."""
import json,sys,warnings,argparse
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1'
warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(STAGE/'LW_前半_范围与进度.json');candidates=[];blocked=[];families={}
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='*');ap.add_argument('--allow-shadow-legacy',action='store_true');args=ap.parse_args()
for row in scope['records']:
    if args.ids and row['id'] not in args.ids:continue
    if row['id'] in scope.get('delegation',{}).get('ids',[]):continue
    if row['done'] or row['id'] in ['10011','10013']:continue
    audit=read(ROOT/('美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/'+row['id']+'.json'))
    counts=audit['component_counts']
    env=UnityPy.load(Path(audit['source']['path']).read_bytes())
    root=next(o for o in env.objects if str(o.path_id)==str(audit['root_path_id']))
    objects=root.assets_file.objects
    transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'}
    todo=[next(pid for pid,t in transforms.items() if t['m_GameObject']['m_PathID']==root.path_id)];gos=set()
    while todo:
        t=transforms[todo.pop()];gos.add(t['m_GameObject']['m_PathID']);todo.extend(c['m_PathID'] for c in t['m_Children'])
    scripts=[];simple_gos=set();animators=[]
    for o in objects.values():
        if o.type.name not in ['MonoBehaviour','Animator']:continue
        t=o.read_typetree();gid=t['m_GameObject']['m_PathID']
        if gid not in gos:continue
        if o.type.name=='Animator':animators.append(t);continue
        ptr=t['m_Script'];name=objects[ptr['m_PathID']].read_typetree()['m_ClassName'] if not ptr['m_FileID'] else 'UNRESOLVED_EXTERNAL'
        scripts.append(name)
        if name=='SimpleAnimation':simple_gos.add(gid)
    family=json.dumps({'scripts':sorted(scripts),'directors':counts.get('PlayableDirector',0),'animators':len(animators),'legacy_animation':counts.get('Animation',0)},sort_keys=True)
    families.setdefault(family,[]).append({'id':row['id'],'name':row['name'],'ordinal':row['ordinal']})
    if counts.get('PlayableDirector') or (counts.get('Animation') and not args.allow_shadow_legacy) or not counts.get('ParticleSystem'):continue
    aux=[t for t in animators if t['m_GameObject']['m_PathID'] not in simple_gos and t['m_Controller']['m_PathID']]
    allowed=['SceneLODEffect','SimpleAnimation','WorldBuildingAniEffect','WorldBuildingAniEffectAni','TrailRenderAdjuster','ParticleRenderAdjuster']+(['ShadowLODComponent'] if args.allow_shadow_legacy else [])
    if not simple_gos or any(s not in allowed for s in scripts):continue
    entry={**row,'source':audit['source'],'scripts':scripts,'original_animator_count':len(animators),'simple_count':len(simple_gos),'aux_controller_count':len(aux),'no_aux_controllers_proven':not aux}
    if aux:blocked.append(entry);continue
    entry['priority']=0 if any(s in row['name'] for s in ['圣诞','春节','南瓜','圣节','雪','龙','情人','周年','夏','冬','庆','狂欢','复活','火鸡']) else 1
    candidates.append(entry)
candidates.sort(key=lambda r:(r['priority'],r['ordinal']))
target=BASE/('night/front_simple_extension_candidates.json' if args.ids or args.allow_shadow_legacy else 'night/front_simple_candidates.json')
target.write_text(json.dumps({'scope':'front172 only; source proof, not playback approval','records':candidates,'aux_controller_pending':blocked,'remaining_source_families':[{'family':json.loads(k),'count':len(v),'records':v} for k,v in sorted(families.items(),key=lambda x:-len(x[1]))]},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'eligible':len(candidates),'aux_pending':len(blocked),'first20':[{'id':r['id'],'name':r['name'],'ordinal':r['ordinal'],'simple':r['simple_count'],'animators':r['original_animator_count']} for r in candidates[:20]],'output':str(target)},ensure_ascii=False))
