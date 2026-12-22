"""Derive particle observation lengths and inspect the original Easter Animator graph."""
import hashlib,json,sys,warnings
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
stage=read(A/'stage_R1-40004.json');scope=read(A/'scope.json');closure={b['name'] for r in scope['records'] if r.get('skin_id')=='40004' for b in r['closure']}
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
loaded={};cabmap={};cabsource={}
for s in stage['source_bundles']:
    if s['name'] not in closure:continue
    p=Path(s['source']);assert hashlib.sha256(p.read_bytes()).hexdigest()==s['original_sha256'];env=UnityPy.load(p.read_bytes());loaded[s['name']]=env
    for o in env.objects:cabmap[o.assets_file.name.lower()]=o.assets_file;cabsource[o.assets_file.name.lower()]=s['source']
def resolve(owner,ptr):
    if not ptr['m_PathID']:return None
    sf=owner.assets_file
    if ptr['m_FileID']:sf=cabmap[sf.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower()]
    return sf.objects[ptr['m_PathID']]
audit=read(A/'LW原根审计.json');plans=[]
for row in audit['records']:
    sid=row['id']
    if sid not in ['40001','40002','40003','40005']:continue
    mapping=next(r for r in scope['records'] if r.get('skin_id')==sid);env=loaded[mapping['root_bundles'][0]['name']];objects=next(o for o in env.objects if o.type.name=='AssetBundle').assets_file.objects
    if sid=='40003':
        info=next(c for c in row['components'] if c['type']=='Animator');anim=objects[int(info['path_id'])];controller=resolve(anim,info['fields']['m_Controller']);ct=controller.read_typetree();clips=[]
        for ptr in ct['m_AnimationClips']:
            c=resolve(controller,ptr);t=c.read_typetree();clips.append(dict(name=t['m_Name'],source=cabsource[c.assets_file.name.lower()],path_id=str(c.path_id),duration=t.get('m_MuscleClip',{}),events=t.get('m_Events',[]),settings=t.get('m_AnimationClipSettings'),wrap=t.get('m_WrapMode')))
        plans.append(dict(id=sid,kind='animator',controller=ct,controller_source=cabsource[controller.assets_file.name.lower()],clips=clips,animator_fields=info['fields']));continue
    particles=[];unsupported=[]
    for c in row['components']:
        if c['type']!='ParticleSystem':continue
        t=objects[int(c['path_id'])].read_typetree();life=t['InitialModule']['startLifetime'];delay=t.get('startDelay',0)
        def upper(v):
            if isinstance(v,(int,float)):return float(v)
            if v['minMaxState'] in [0,3]:return max(v['scalar'],v.get('minScalar',v['scalar'])) if v['minMaxState']==3 else v['scalar']
            raise ValueError(('Curve upper bound requires exact curve evaluation',v['minMaxState']))
        try:life_max=upper(life);delay_max=upper(delay)
        except ValueError as ex:unsupported.append(dict(path=c['path'],error=str(ex)));continue
        particles.append(dict(path=c['path'],name=c['name'],duration=t['lengthInSec'],loop=t['looping'],playOnAwake=t['playOnAwake'],emission=t['EmissionModule']['enabled'],delay=delay,delay_upper=delay_max,lifetime=life,lifetime_upper=life_max,complete_finite_bound=delay_max+t['lengthInSec']+life_max))
    assert particles
    eligible=[p for p in particles if p['loop'] and p['playOnAwake'] and p['emission']];primary=max(eligible,key=lambda p:p['duration'])
    plans.append(dict(id=sid,kind='particles',unsupported=unsupported,seconds=max(p['complete_finite_bound'] for p in particles),primary=primary,particles=particles,strict_combined_phase_return_claimed=False,scope='All original finite emitter intervals plus their declared lifetime upper bounds; continuous random emitters shown unchanged, no strict whole-system LCM/phase-return claim.'))
(A/'LW非Timeline_原周期方案.json').write_text(json.dumps(dict(records=plans),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([dict(id=p['id'],kind=p['kind'],seconds=p.get('seconds'),unsupported=p.get('unsupported'),controller_keys=list(p['controller']) if 'controller' in p else None,clip_names=[c['name'] for c in p.get('clips',[])],graph=p.get('controller',{}).get('m_Controller')) for p in plans],ensure_ascii=False,indent=2))
