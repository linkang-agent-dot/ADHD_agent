"""Read original GraphicsSettings and source shaders bound to the first city root."""
import json,zipfile,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
B=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');P=Path(r'D:\CompetitorRender\LWCity_20261119');report={}
with zipfile.ZipFile(r'D:\gamelab_cache\_awm\20261117\last_war_smoke\input_live\com.fun.lastwar.gp.apk') as z:env=UnityPy.load(z.read('assets/bin/Data/globalgamemanagers'))
for o in env.objects:
    if o.type.name=='GraphicsSettings':
        t=o.read_typetree();report['graphics_pipeline_fields']={k:v for k,v in t.items() if any(x in k.lower() for x in ['pipeline','renderingpath','color','light','shader'])};report['graphics_externals']=[x.path for x in o.assets_file.externals]
adapt=json.loads((P/'outputs/source-adaptation.json').read_text(encoding='utf-8'));loaded={};cabs={}
for r in adapt['proof']:
    e=UnityPy.load(Path(r['source']).read_bytes());loaded[Path(r['source']).name]=e
    for o in e.objects:cabs[o.assets_file.name.lower()]=o.assets_file
def resolve(o,p):
    if not p['m_FileID']:return o.assets_file.objects[p['m_PathID']]
    cab=o.assets_file.externals[p['m_FileID']-1].path.rsplit('/',1)[-1].lower();return cabs[cab].objects[p['m_PathID']]
cfg=adapt['config'];root=loaded[cfg['rootBundle']];materials=[]
for o in root.objects:
    if o.type.name not in ['MeshRenderer','ParticleSystemRenderer']:continue
    for ptr in o.read_typetree()['m_Materials']:
        if not ptr['m_PathID']:continue
        mat=resolve(o,ptr);mt=mat.read_typetree();shader=resolve(mat,mt['m_Shader']);st=shader.read_typetree()['m_ParsedForm'];sub=[]
        for s in st['m_SubShaders']:sub.append({'tags':s.get('m_Tags'),'passes':[{'name':p.get('m_Name'),'state_tags':p.get('m_State',{}).get('m_Tags')} for p in s['m_Passes']]})
        materials.append({'material':mt['m_Name'],'shader':st['m_Name'],'shader_subshader_tags':sub})
report['materials']=materials;(B/'night/render_pipeline_evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
