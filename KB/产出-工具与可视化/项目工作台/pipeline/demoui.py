"""Demo UI 验收岗的取数：盘点往期所有 demo（本地源目录 + 已部署记录）和原生 UI 经验文档。只读。用法：python demoui.py <输出目录>"""
import sys,json,re,subprocess,datetime as dt
from pathlib import Path
KB=Path(r'C:\ADHD_agent\KB');out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def text(p):
 b=Path(p).read_bytes()
 for e in ('utf-8-sig','gbk'):
  try:return b.decode(e)
  except UnicodeDecodeError:pass
 return b.decode('utf-8','replace')
SIDE=re.compile(r'(原话台账|用户原话|_目录说明|原件对照|验收|反馈|盲测|三栏|对照表|错题|改动说明|report|review)',re.I)
SKIP=re.compile(r'(node_modules|[\\/]assets[\\/]|[\\/]shots|[\\/]_生成源|[\\/]isolated|[\\/]\.git[\\/]|bak)',re.I)
demos={}
for root in ('产出-数值设计','产出-交互原型','产出-数据分析','产出-工具与可视化'):
 for f in (KB/root).rglob('index.html'):
  s=str(f)
  if SKIP.search(s) or not re.search(r'(demo|原型|Demo|交互原型)',s):continue
  d=f.parent;case=d
  while case.parent!=KB/root and not re.search(r'_20\d{6}|_C\d{3}',case.name):case=case.parent
  side=sorted({str(x) for base in {d,d.parent,case} for x in base.glob('*.md') if SIDE.search(x.name)})
  demos[str(d)]=dict(dir=str(d),case=str(case),mtime=dt.datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d'),side_docs=side[:12])
# 不在 KB 下、但是重要往期 demo 的源目录（记忆里有）
for d in (r'E:\KB_录屏过程稿_fromD\异族大富翁实机录屏_R3_20261202\demo_v9_playable',):
 if Path(d,'index.html').exists():demos[d]=dict(dir=d,case=str(Path(d).parent),mtime=dt.datetime.fromtimestamp(Path(d,'index.html').stat().st_mtime).strftime('%Y-%m-%d'),side_docs=sorted(str(x) for x in Path(d).parent.glob('*.md') if SIDE.search(x.name))[:12],note='大富翁 7c84 线上真实源')
# 名字里带 demo/原型 的单文件页面（交互原型多是单 html）
pages=[f for root in ('产出-交互原型','产出-数值设计') for pat in ('*demo*.html','*Demo*.html','*原型*.html') for f in (KB/root).rglob(pat) if not SKIP.search(str(f)) and f.name!='index.html']
pages=sorted({str(f):f for f in pages}.values(),key=lambda f:f.stat().st_mtime,reverse=True)[:60]
deployed=[]
h=Path.home()/'.demo-tap4fun-history.json'
if h.exists():
 try:
  for x in json.loads(text(h)):
   if isinstance(x,dict):deployed.append({k:x.get(k) for k in ('name','url','time','source','title') if x.get(k)})
 except Exception as e:deployed=[{'error':type(e).__name__}]
seen={};[seen.__setitem__(x.get('name') or x.get('url'),x) for x in deployed]
ref=dict(
 错题本=r'C:\ADHD_agent\KB\方法论\活动程序开发\X3活动UI复刻换皮错题本.md',
 换皮检查清单=r'C:\ADHD_agent\.claude\quality-gate\ui-reskin-checklist.md',
 GUI知识=r'C:\ADHD_agent\KB\方法论\活动程序开发\X3客户端GUI知识.md',
 X3标准件说明=r'C:\ADHD_agent\KB\方法论\活动程序开发\X3_X2按钮换成X3标准件_操作说明书.md',
 可用UI图与组件=r'C:\ADHD_agent\KB\方法论\活动程序开发\可用UI图与组件_出图方法教学.html',
 界面设计前检查=r'C:\x3-project\AIDocs\common-rules\ui-design-precheck.md',
 五步换皮法=r'C:\x3-project\docs\UI_Reskin_Workflow\01_method_five_step_reskin.md',
 记忆_换皮错题=r'C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-ui-reskin-mistake-book.md',
 记忆_agy复刻跑偏=r'C:\Users\linkang\.claude\projects\C--Windows-System32\memory\agy-reskin-relay-failure.md',
 记忆_大富翁demo=r'C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-monopoly-demo.md',
 记忆_打飞艇=r'C:\Users\linkang\.claude\projects\C--Windows-System32\memory\x3-xmas-cannon-nikke.md')
# X3 仓库（只读 git ls-files，不切分支不改文件）：仓内 demo、本人对 UI 的逐屏评论、各功能踩坑文档
X3=Path(r'C:\x3-project')
try:files=subprocess.run(['git','-C',str(X3),'ls-files','AIDocs','docs','.agents/skills'],capture_output=True,timeout=60,creationflags=0x08000000).stdout.decode('utf8','replace').splitlines()
except Exception:files=[]
pick=lambda rx:[str(X3/f) for f in files if re.search(rx,f,re.I) and not re.search(r'(_tmp|_clean|bak|/assets/|/screenshots/|grfal-materials)',f,re.I)]
repo=dict(
 仓内demo=pick(r'(demo|mockup|ui-gallery/[^/]+/index|UI-Screens|UI-Report)[^/]*\.html$')[:60],
 本人UI评论=pick(r'(^|/)comments(-snapshot)?\.json$|ui-gallery/.*/audit\.md$|acceptance/.*README\.md$')[:80],
 踩坑文档=pick(r'(pitfall|lesson|错题)[^/]*\.md$')[:40],
 UI规范=pick(r'^AIDocs/common-rules/(ui-ux-review|ui-design-precheck|popup|text-decoration|top-resource|canvas-sorting|localization|activity/ui)\.md$|^docs/UI_Reskin_Workflow/.*\.md$|^\.agents/skills/(client-ui-common-rules|ui-prefab-headless|x3-video-ui)/.*\.md$'))
facts=dict(at=dt.datetime.now().isoformat(sep=' ',timespec='seconds'),
 local_demos=sorted(demos.values(),key=lambda x:x['mtime'],reverse=True),
 single_page_demos=[dict(path=str(f),mtime=dt.datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d')) for f in pages],
 deployed=list(seen.values())[-80:],
 x3_repo=repo,
 references={k:v for k,v in ref.items() if Path(v).exists()},
 missing_refs=[k for k,v in ref.items() if not Path(v).exists()])
(out/'facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=1),encoding='utf8')
print('local',len(demos),'deployed',len(seen),'refs',len(facts['references']))
