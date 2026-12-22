"""Last Z offline original-source march inventory and rendering preparation.
Owns only LastZ staging; never writes gallery/index or other worker artifacts.
"""
import argparse,csv,hashlib,json,sys,zipfile,io
from collections import Counter
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产'
OUT=ART/'交付暂存/LastZ_20261119'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119')
APK=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input\split_install_time_pack.apk')
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def load(raw):
 return UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
def inventory():
 assert APK.is_file()
 records=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
 rows=[r for r in records if r.get('project')=='lastz' and r.get('kind')=='行军外观']
 with zipfile.ZipFile(APK) as z:
  members=[n for n in z.namelist() if n.endswith('.bundle')]
  n=next(n for n in members if '/main_prefabs_march_' in n);raw=z.read(n)
 env=load(raw);objects={o.path_id:o for o in env.objects};af=next(iter(objects.values())).assets_file
 gos={i:o.read_typetree() for i,o in objects.items() if o.type.name=='GameObject'}
 trs={i:o.read_typetree() for i,o in objects.items() if o.type.name in ['Transform','RectTransform']}
 bygo={t['m_GameObject']['m_PathID']:i for i,t in trs.items()}
 source=CACHE/'source'/Path(n).name
 source.parent.mkdir(parents=True,exist_ok=True);source.write_bytes(raw)
 result=[]
 for r in rows:
  model=r['resource_keys']['model_world'];roots=[i for i,t in gos.items() if t['m_Name']==model]
  assert len(roots)==1,(model,roots)
  todo=[(bygo[roots[0]],'',True)];components=[];trans=[]
  while todo:
   tid,parent,pa=todo.pop();t=trs[tid];go=gos[t['m_GameObject']['m_PathID']];path=(parent+'/'+go['m_Name']).lstrip('/');active=pa and bool(go['m_IsActive'])
   trans.append({'id':str(tid),'path':path,'data':t,'active_in_hierarchy':active})
   for cp in go['m_Component']:
    ptr=cp.get('component',cp);o=objects[ptr['m_PathID']];kind=o.type.name
    if kind in ['Transform','RectTransform']:continue
    c={'id':str(o.path_id),'path':path,'type':kind,'active_in_hierarchy':active}
    try:c['data']=o.read_typetree()
    except ValueError:
     b=o.read(check_read=False);c.update(script_id=str(b.m_Script.m_PathID),raw_hex=o.get_raw_data().hex())
    components.append(c)
   for cp in t['m_Children']:todo.append((cp['m_PathID'],path,active))
  table=list(csv.DictReader((Path(r['source'])).open(encoding='utf-8-sig',newline='')))
  original=next(x for x in table if str(x.get('id'))==r['skin_id'])
  result.append({'key':r['key'],'id':r['skin_id'],'name':r['name'],'model':model,'root_id':str(roots[0]),'source_row':original,'has_dynamic':True,'transforms':trans,'components':components,'s4_deferred':r['skin_id'].startswith('4')})
 data={'source_apk':str(APK),'source_bundle':str(source),'source_bundle_sha256':hashlib.sha256(raw).hexdigest(),'apk_member':n,'apk_bundle_members':members,'externals':[str(x.path) for x in af.externals],'records':result}
 write(CACHE/'inventory.json',data)
 compact=[{k:r[k] for k in ['id','name','model','has_dynamic','s4_deferred']}|{'components':dict(Counter(c['type'] for c in r['components'])),'type_gain':r['source_row'].get('type_gain')} for r in result]
 write(OUT/'开工清单.json',compact)
 print(json.dumps({'out':str(CACHE/'inventory.json'),'externals':data['externals'],'rows':compact,'first_components':result[3]['components']},ensure_ascii=False)[:18000])
def index_apk():
 from ufs_extract import cstr,unpack,decompress
 d=json.loads((CACHE/'inventory.json').read_text(encoding='utf-8'));cabmap={}
 with zipfile.ZipFile(APK) as z:
  for n in d['apk_bundle_members']:
   with z.open(n) as f:
    prefix=f.read(8)
    if prefix==b'UnityRaw':offset=8
    else:offset=0
    f.seek(offset);assert cstr(f)=='UnityFS'
    version,=unpack(f,'>I');cstr(f);engine=cstr(f);size,compressed,uncompressed,flags=unpack(f,'>QIII')
    if version>=7:f.seek(offset+((f.tell()-offset+15)//16*16))
    if flags&128:f.seek(z.getinfo(n).file_size-compressed)
    info=io.BytesIO(decompress(f.read(compressed),uncompressed,flags));info.read(16);blocks,=unpack(info,'>I');info.read(10*blocks);count,=unpack(info,'>I')
    for _ in range(count):
     unpack(info,'>QQI');cab=cstr(info)
     if not cab.endswith('.resS') and not cab.endswith('.resource'):cabmap[cab.lower()]=n
 write(CACHE/'cab_to_member.json',cabmap);print('INDEX',len(cabmap),'bundles',len(d['apk_bundle_members']))
class Source:
 def __init__(self):
  self.index=json.loads((CACHE/'cab_to_member.json').read_text(encoding='utf-8'));self.loaded={};self.z=zipfile.ZipFile(APK);self.files={}
 def cab(self,cab):
  if cab not in self.loaded:
   member=self.index[cab];p=CACHE/'source'/Path(member).name
   if not p.is_file():p.write_bytes(self.z.read(member))
   raw=p.read_bytes();env=load(raw);objs={o.path_id:o for o in env.objects};af=next(iter(objs.values())).assets_file
   self.loaded[cab]=(objs,[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],env)
   self.files[cab]={'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'apk_member':member}
  return self.loaded[cab]
 def resolve(self,cab,ptr):
  assert int(ptr['m_PathID'])
  objs,ext,env=self.cab(cab);target=cab if not ptr['m_FileID'] else ext[ptr['m_FileID']-1]
  return target,self.cab(target)[0][int(ptr['m_PathID'])]
def prepare(s4=False):
 from UnityPy.helpers.MeshHelper import MeshHandler
 from sample_original_march_clips import sample_clip
 d=json.loads((CACHE/'inventory.json').read_text(encoding='utf-8'));s=Source();rootcab=next(k for k,v in s.index.items() if v==d['apk_member'])
 prepared=[];mats={}
 def material(cab,ptr):
  mc,mo=s.resolve(cab,ptr);key=mc+'_'+str(mo.path_id)
  if key in mats:return mats[key]
  mt=mo.read_typetree();shadercab,shader=s.resolve(mc,mt['m_Shader']);st=shader.read_typetree()
  textures={}
  for name,te in mt['m_SavedProperties']['m_TexEnvs']:
   if not te['m_Texture']['m_PathID']:continue
   tc,to=s.resolve(mc,te['m_Texture']);p=CACHE/'textures'/(tc+'_'+str(to.path_id)+'.png');p.parent.mkdir(parents=True,exist_ok=True)
   if not p.is_file():to.read().image.save(p)
   textures[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'transform':te,'texture_id':str(to.path_id)}
  mats[key]={'key':key,'name':mt['m_Name'],'data':mt,'textures':textures,'shader':{'cab':shadercab,'id':str(shader.path_id),'name':st.get('m_ParsedForm',{}).get('m_Name'),'platforms':st.get('platforms')}}
  return mats[key]
 for r in d['records']:
  if r['s4_deferred']!=s4:continue
  folder=CACHE/('s4_models' if s4 else 'models')/r['model'];folder.mkdir(parents=True,exist_ok=True)
  anim=next(c for c in r['components'] if c['type']=='Animator');animpath=anim['path']
  states=next(c['data']['m_States'] for c in r['components'] if c['type']=='MonoBehaviour' and c.get('data',{}).get('m_States') and c['path']==animpath)
  run=next(st for st in states if st['name']=='run');cc,co=s.resolve(rootcab,run['clip']);clip=co.read_typetree()
  ac,ao=s.resolve(rootcab,anim['data']['m_Avatar']);avatar=ao.read_typetree();samples=sample_clip(clip,avatar)
  samples.update(source_clip_id=str(co.path_id),source_bundle=s.files[cc]['path'])
  transforms={t['path']:t for t in r['transforms']}
  def chain(path):return [transforms['/'.join(path.split('/')[:i])]['data'] for i in range(1,len(path.split('/'))+1)]
  meshes=[]
  for c in r['components']:
   if c['type'] not in ['SkinnedMeshRenderer','MeshRenderer'] or not c['active_in_hierarchy'] or not c['data']['m_Enabled']:continue
   # UI markers/shadow are separate scene affordances, not appearance meshes.
   if '/shadow/' in c['path'] or c['path'].endswith('/low_shadow'):continue
   rd=c['data'];mp=rd.get('m_Mesh')
   if mp is None:mp=next(x['data']['m_Mesh'] for x in r['components'] if x['path']==c['path'] and x['type']=='MeshFilter')
   mc,mo=s.resolve(rootcab,mp);mesh=mo.read();handler=MeshHandler(mesh);handler.process();mt=mo.read_typetree()
   meshes.append({'path':c['path'],'type':c['type'],'renderer_id':c['id'],'mesh_id':str(mo.path_id),'mesh_cab':mc,'mesh_name':mesh.m_Name,'chain':chain(c['path']),'vertices':handler.m_Vertices,'normals':handler.m_Normals,'uv0':handler.m_UV0,'triangles_by_submesh':handler.get_triangles(),'bone_indices':handler.m_BoneIndices,'bone_weights':handler.m_BoneWeights,'bone_name_hashes':mesh.m_BoneNameHashes,'bindposes':mt['m_BindPose'],'materials':[material(rootcab,p) for p in rd['m_Materials']]})
  ps=[{'path':c['path'],'id':c['id'],'type':c['type'],'data':c['data']} for c in r['components'] if c['type'] in ['ParticleSystem','TrailRenderer'] and c['active_in_hierarchy']]
  record={k:r[k] for k in ['key','id','name','model','root_id','source_row']}
  record.update(source_prefab=d['source_bundle'],source_prefab_sha256=d['source_bundle_sha256'],animator_path=animpath,animator_chain=chain(animpath),source_run=run,source_avatar_id=str(ao.path_id),source_avatar_cab=ac,avatar=avatar,samples=samples,meshes=meshes,source_visible_ps_or_trails=ps,source_components_summary=dict(Counter(c['type'] for c in r['components'])))
  write(folder/'prepared.json',record);prepared.append({k:record[k] for k in ['key','id','name','model']}|{'prepared':str(folder/'prepared.json'),'source_clip':samples['name'],'duration':samples['duration'],'loop':samples['source_loop_time'],'meshes':len(meshes),'ps_trails':len(ps),'materials':[{'name':m['name'],'shader':m['shader']['name'],'props':m['data']['m_SavedProperties']} for me in meshes for m in me['materials']]})
  suffix='_s4' if s4 else ''
  write(CACHE/('prepared_manifest'+suffix+'.json'),prepared);write(CACHE/('source_files'+suffix+'.json'),s.files)
  print('PREPARED',r['id'],r['model'],samples['name'],samples['duration'],'meshes',len(meshes),'PS/trails',len(ps),flush=True)
 print(json.dumps(prepared[:1],ensure_ascii=False)[:10000])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['inventory','index','prepare']);p.add_argument('--s4',action='store_true');a=p.parse_args()
 if a.mode=='inventory':inventory()
 elif a.mode=='index':index_apk()
 else:prepare(a.s4)
