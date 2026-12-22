"""Plan exact first-ten root dependencies and source periods without pretending to render."""
import json,sys,warnings
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
d=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));index=d['bundle_index'];selected=d['records'][:10];rows=[];all_ids=set()
for r in selected:
    todo=[b['id'] for b in r['bundles']];ids=set()
    while todo:
        bid=todo.pop()
        if bid in ids:continue
        ids.add(bid);todo.extend(index[str(bid)]['dependencies'])
    all_ids.update(ids);b=r['bundles'][0];env=UnityPy.load((BASE/'original_cdn'/b['name']).read_bytes());particles=[];animators=[];directors=[];monos=[]
    for o in env.objects:
        if o.type.name not in ['ParticleSystem','Animator','PlayableDirector','MonoBehaviour']:continue
        t=o.read_typetree()
        if o.type.name=='ParticleSystem':
            em=t.get('EmissionModule',{});particles.append({'path_id':str(o.path_id),'duration':t.get('lengthInSec'),'loop':t.get('looping'),'play_on_awake':t.get('playOnAwake'),'emission_enabled':em.get('enabled')})
        elif o.type.name=='Animator':animators.append({'path_id':str(o.path_id),'controller':t.get('m_Controller'),'avatar':t.get('m_Avatar')})
        elif o.type.name=='PlayableDirector':directors.append({'path_id':str(o.path_id),'playable_asset':t.get('m_PlayableAsset'),'wrap_mode':t.get('m_ExtrapolationMode')})
        else:monos.append({'path_id':str(o.path_id),'script':t.get('m_Script')})
    rows.append({'id':r['id'],'name':r['name'],'configured_root':r['configured_root'],'root_path':r['manifest_paths'][0],
        'required_bundle_ids':sorted(ids),'required_bytes':sum(index[str(i)]['size'] for i in ids),'particles':particles,'animators':animators,'directors':directors,'monobehaviours':monos,
        'cycle_status':'粒子lengthInSec不自动等于整套完整周期；需controller/Timeline与子发射器/寿命/原运行入口共同核定。'})
report={'records':rows,'unique_bundles':len(all_ids),'required_bytes':sum(index[str(i)]['size'] for i in all_ids),'new_gifs':0,'no_apk_download_or_install':True,
        'blocker':'尚无完整周期运行证据；当前不装包，不能将LA原资源播放器安装路线直接扩展到LW。'}
out=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/前10款完整周期取源计划.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'unique_bundles':report['unique_bundles'],'required_bytes':report['required_bytes'],'rows':[{'id':r['id'],'PS':len(r['particles']),'Animator':len(r['animators']),'Director':len(r['directors']),'source_PS_lengths':dict(Counter(p['duration'] for p in r['particles']))} for r in rows]},ensure_ascii=False))
