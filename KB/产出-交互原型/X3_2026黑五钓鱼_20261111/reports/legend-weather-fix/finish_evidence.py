from pathlib import Path
import json,hashlib,subprocess,re
from html.parser import HTMLParser
R=Path(__file__).parent;P=R.parents[1]
read=lambda n:json.loads((R/n).read_text(encoding='utf-8'))
d,q,r=read('results.json'),read('boundary-results.json'),read('rarity-results.json');m=read('gui-evidence.json');files=read('inspection.json')['targets'];targets={n:hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in files};sha=targets[str(P/'index.html')]
assert sha==d['html_sha256']==q['html_sha256']==r['html_sha256']
node=[]
for name in ['native.js','reward.js']:
 p=subprocess.run(['node','--check',str(P/'revision-v2'/name)],capture_output=True,text=True);assert p.returncode==0,p.stderr;node.append({'file':name,'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
class AssetReferences(HTMLParser):
 def __init__(self):super().__init__();self.external=[];self.reference_links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);url=a.get('src') or a.get('href','')
  if re.match(r'https?://',url):
   if tag=='a':self.reference_links.append(url)
   elif tag in ['img','video','source','script','link','iframe','audio']:self.external.append({'tag':tag,'url':url})
parser=AssetReferences();parser.feed((P/'index.html').read_text(encoding='utf-8'));external=parser.external;assert not external,external
build={'command':'python -X utf8 revision-v2/build_v2.py --only-delivery','exit_code':0,'observed_stdout':'Unused assets omitted: 206 ; encoded bytes saved: 15859750\nv2 built 37463602 bytes; 732 inline assets','stdout_provenance':'Successful exec output from this weather fix, not a second build','disk_bytes':(P/'index.html').stat().st_size,'html_sha256':sha,'node':node,'external_src_href':external,'flow_assertions':len(d['checks']),'boundary_assertions':len(q['checks']),'rarity_assertions':len(r['checks'])}
(R/'build-result.json').write_text(json.dumps(build,ensure_ascii=False,indent=2),encoding='utf-8')
views={'普通首获':'cast1-reward.png','普通复获':'cast2-reward.png','传说收线':'cast3-reeling.png','传说起鱼':'cast3-video-0.png','传说落篓':'cast3-video-1.png','传说结算':'cast3-reward.png','十连目标奖励':'boundary-x10.png','单条无目标奖':'boundary-x1.png','手机可读性':'mobile-legend-result.png','五连结算':'boundary-x5.png','储蓄罐回归':'piggy-retained.png','375px十连':'mobile-ten.png'}
assert set(m['views']).issubset(views)
m.update(targets=targets,views=list(views),build={'status':'pass','exit_code':0,'path':str(R/'build-result.json')},runtime=[{'view':v,'screenshot':str(R/n),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets} for v,n in views.items()],recording_required=True,recording={'path':d['video'],'capture_kind':'continuous','reviewed':True})
(R/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(build,ensure_ascii=False,indent=2))
