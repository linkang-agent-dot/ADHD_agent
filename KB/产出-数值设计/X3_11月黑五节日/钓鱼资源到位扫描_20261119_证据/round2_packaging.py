"""Read-only packaging coverage, runtime literal inventory, and targeted dynamic-render search."""
import sys,re,json,yaml,fnmatch
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import ROOT,Snapshot,PINS
from audit_resources import Audit
r2=root/'第二轮_20261119';PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df'
OUT={}
for b in ['df','audit']:
 a=Audit(b);s=a.s;prev=json.loads((root/('scan_'+b+'.json')).read_text(encoding='utf-8'));dep=json.loads((root/('dependencies_'+b+'.json')).read_text(encoding='utf-8'));tools=s.text('client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs');patterns=re.findall(r'\("[^"]+",\s*"(Assets/Res/[^"]+)",\s*"([^"]+)"\)',tools);patterns += [('Assets/Res/Audio/HeroClubQte','AudioClip'),('Assets/Res/Audio/HeroClubQte','TextAsset')];single=set(re.findall(r'\("[^"]+",\s*"(Assets/Res/[^"\n]+\.[a-zA-Z0-9]+)"\)',tools));buildkeys=set(a.whitelist.splitlines())|set(re.findall(r'public const string \w+\s*=\s*"([^"]+)"',a.const));buildpaths={v['path']:k for k,vs in a.paths.items() for v in vs if k in buildkeys};depfiles=set(dep['files']);coverage={}
 for p,v in prev['direct_paths'].items():
  pp=p.removeprefix('client/');why=[]
  if p in buildpaths:why.append('DK build set: '+buildpaths[p])
  if p in depfiles:why.append('serialized dependency')
  if pp in single:why.append('PathLoadedAssetFiles exact')
  for folder,typ in patterns:
   if pp.startswith(folder+'/'):
    ext=p.rsplit('.',1)[-1].lower();expected={'VideoClip':{'mp4','mov'},'Texture2D':{'png','jpg','jpeg'},'AudioClip':{'ogg','wav','mp3'},'TextAsset':{'json'}}.get(typ,set())
    if ext in expected:why.append('PathLoadedAssetFolders '+folder+' '+typ)
  if p.startswith('client/Assets/Res/UI/Prefab/FishingGame/') and p.endswith('.prefab'):why.append('UIDescribe / UI prefab collection')
  coverage[p]={'covered':bool(why),'rules':why,'exists':p in s.tree,'blob':s.tree.get(p)}
 settings='client/ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset';raw=__import__('subprocess').check_output(['git','-C',r'C:\x3-project','show',s.sha+':'+settings]).decode();white=re.findall(r'^  - (Assets/[^\n]+)',raw,re.M)
 qtewhite={p:any(fnmatch.fnmatchcase(p.removeprefix('client/'),w) for w in white) for p in prev['direct_paths'] if '/Audio/HeroClubQte/' in p};marktext=s.text('client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset');md=yaml.safe_load(marktext[marktext.index('MonoBehaviour:'):])['MonoBehaviour']['buildAssetBundleMarkDictionary'];marks=dict(zip(md['m_keys'],[v['markType'] for v in md['m_values']]));markrows={}
 for folder in ['Assets/Res/Video/HeroClubVideo','Assets/Res/Audio/HeroClubQte','Assets/Res/Video/VideoRes/FishingGame','Assets/Res/UI/Spirits/Club/images']:
  anc=Path(folder);hit=None
  for parent in [anc]+list(anc.parents):
   path='client/'+str(parent).replace('\\','/')+'.meta';mt=s.text(path)
   if mt:
    gm=re.search(r'^guid: (\w+)',mt,re.M)
    if gm and gm.group(1) in marks:hit={'folder':str(parent).replace('\\','/'),'guid':gm.group(1),'mark':marks[gm.group(1)],'meaning':'DOWNLOAD' if marks[gm.group(1)]==1 else 'INSTALL'};break
  markrows[folder]=hit
 literals=[];dynamic=[]
 paths=[p for p in prev['code_blobs']]
 for p in paths:
  t=s.text(p)
  for i,line in enumerate(t.splitlines(),1):
   clean=line.split('//',1)[0]
   if 'TODO[i18n]' in line:literals.append({'path':p,'line':i,'kind':'TODO[i18n]','text':line.strip()})
   for m in re.finditer(r'\$?@?"(?:\\.|[^"\\])*"',clean):
    if re.search('[\u4e00-\u9fff]',m.group(0)):literals.append({'path':p,'line':i,'kind':'Chinese string','text':m.group(0)})
 # Follow only relevant effect/particle/ship runtime files; file-name scope first.
 effectpaths=[p for p in s.tree if p.endswith('.cs') and p.startswith('client/Assets/Scripts/') and any(x in p.rsplit('/',1)[-1] for x in ['Effect','Particle','ShipSkin','ShipSuit'])]
 for p in effectpaths:
  t=s.text(p)
  for i,line in enumerate(t.splitlines(),1):
   if any(x in line for x in ['.renderMode =','.SetMeshes(','_DissolutionTex','Vein_8824_rjn_1b','Fx_ui_item_flare','Bone035']):dynamic.append({'path':p,'line':i,'text':line.strip()})
 OUT[b]={'sha':s.sha,'direct_coverage':coverage,'uncovered':[p for p,c in coverage.items() if not c['covered']],'qte_validator_whitelist':qtewhite,'source_marks':markrows,'chinese_literals':literals,'targeted_dynamic_assignments':dynamic,'dynamic_file_scope_count':len(effectpaths),'whitelist_patterns':white}
 print(b,'uncovered',OUT[b]['uncovered'],'QTE whitelisted',all(qtewhite.values()),'marks',markrows,'CN strings',len(literals),'dynamic',dynamic,flush=True);s.close()
(r2/'packaging_and_literals.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2),encoding='utf-8')
