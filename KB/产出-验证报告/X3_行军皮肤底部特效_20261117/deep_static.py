from pathlib import Path
import re,json,sys
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent;root=Path('C:/x3-project/client/Assets/Res/Effect/JuneSkin2025/Common');s=(root/'Fx_zhucheng_haitun_waigua.prefab').read_text(encoding='utf-8')
docs={m[2]:(int(m[1]),m[3])for m in re.finditer(r'^--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=^---|\Z)',s,re.M|re.S)}
def field(b,n):
 m=re.search(r'^  '+re.escape(n)+r': (.*)$',b,re.M);return m[1]if m else None
gos={k:{'name':field(b,'m_Name'),'active':field(b,'m_IsActive'),'components':re.findall(r'component: \{fileID: (\d+)\}',b)}for k,(t,b)in docs.items()if t==1}
trs={};gotr={}
for k,(t,b)in docs.items():
 if t!=4:continue
 go=field(b,'m_GameObject');father=field(b,'m_Father')
 if not go:continue
 goid=re.search(r'\d+',go)[0];parent=re.search(r'\d+',father)[0]if father else '0';trs[k]={'go':goid,'parent':parent,'position':field(b,'m_LocalPosition'),'scale':field(b,'m_LocalScale')};gotr[goid]=k
out=[]
for go in ['1664920181237732525','2869808208404251385','5844492784595895039']:
 node=gos[go];path=[];cur=gotr.get(go)
 while cur in trs:
  path.append(gos.get(trs[cur]['go'],{}).get('name','?'));cur=trs[cur]['parent']
 components=[]
 for c in node['components']:
  typ,b=docs[c];components.append({'type':typ,'id':c,'enabled':field(b,'m_Enabled'),'material_guids':re.findall(r'guid: ([a-f0-9]+)',b) if typ in [23,25,137,199]else[],'transform':trs.get(c),'particle_start':dict(re.findall(r'^  (looping|playOnAwake|prewarm|cullingMode): (.+)$',b,re.M))if typ==198 else None})
 out.append({'id':go,'node':node['name'],'source_active':node['active'],'path':'/'.join(reversed(path)),'components':components})
anim=[]
for p in sorted((root/'Anim').glob('*.anim')):
 txt=p.read_text(encoding='utf-8');paths=re.findall(r'^\s*path: (.*)$',txt,re.M);activecurves=[]
 for m in re.finditer(r'attribute: m_IsActive\s*path: ([^\n]*)',txt):activecurves.append(m[1])
 anim.append({'path':str(p),'water_node_paths':[x for x in paths if any(n in x.split('/')for n in ['water_a','water_a (1)','shuipo'])],'active_curve_paths':activecurves})
result={'water_nodes':out,'animation_scan':anim,'root_animator_controllers':[field(b,'m_Controller')for t,b in docs.values()if t==95]}
(r/'deep-static.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))
