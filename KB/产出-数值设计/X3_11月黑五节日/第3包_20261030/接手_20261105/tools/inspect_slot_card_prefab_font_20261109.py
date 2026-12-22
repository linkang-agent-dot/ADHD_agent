from pathlib import Path
import re,json,subprocess,sys
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');M=Path('C:/x3-project');rel='client/Assets/Res/UI/Prefab/Memory/UIMemoryList.prefab'
scriptguid=re.search(r'^guid: (\w+)',(M/'client/Assets/TFWCore/Script/UIExtensions/Component/TFWText.cs.meta').read_text(),re.M).group(1)
def locate(data):
 text=data.decode('utf-8-sig');parts=list(re.finditer(r'^--- !u!(\d+) &(-?\d+).*?\n',text,re.M));blocks={}
 for i,m in enumerate(parts):blocks[m.group(2)]={'kind':m.group(1),'start':m.start(),'text':text[m.start():parts[i+1].start() if i+1<len(parts) else len(text)]}
 names={k:re.search(r'^  m_Name: (.*)$',v['text'],re.M).group(1).rstrip('\r') for k,v in blocks.items() if v['kind']=='1'}
 transforms={k:v for k,v in blocks.items() if v['kind'] in ['4','224'] and re.search(r'm_GameObject: \{fileID: (-?\d+)\}',v['text'])};go_to_rt={re.search(r'm_GameObject: \{fileID: (-?\d+)\}',v['text']).group(1):k for k,v in transforms.items()}
 matches=[]
 for go,name in names.items():
  if name!='Txtdesc':continue
  rid=go_to_rt[go];chain=[]
  while rid!='0':
   b=transforms[rid]['text'];gid=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b).group(1);chain.append(names[gid]);rid=re.search(r'm_Father: \{fileID: (-?\d+)\}',b).group(1)
  path='/'.join(reversed(chain))
  if not path.endswith('Root/Animation/Page_card/List/Viewport/CardItem/Txtdesc'):continue
  for bid,b in blocks.items():
   if b['kind']=='114' and ('m_GameObject: {fileID: '+go+'}') in b['text'] and ('guid: '+scriptguid) in b['text']:
    matches.append({'componentID':bid,'path':path,'minimum':int(re.search(r'm_MinSize: (\d+)',b['text']).group(1)),'component':b['text']})
 assert len(matches)==1,matches;return matches[0]
wtdata=(W/rel).read_bytes() if (W/rel).is_file() else subprocess.check_output(['git','-C',str(W),'show',':'+rel]);(D/'卡册Prefab_本分支原像.prefab').write_bytes(wtdata)
result={'relative_path':rel,'main':locate((M/rel).read_bytes()),'WT':locate(wtdata),'runtime':str(D/'纪念卡长文本_运行排查.json')};assert result['main']['minimum']==result['WT']['minimum']==2
(D/'卡册字体_精确排查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
p=R/'界面接手实现_20261106/inspection.json';j=json.loads(p.read_text(encoding='utf-8'));target=str(W/rel)
if target not in j['targets']:j['targets'].append(target)
for n in j['nodes']:
 if n.get('path')==result['main']['path'] and isinstance(n.get('layout'),list):n['layout']={'per_language':n['layout']}
j['nodes'].append({'path':result['main']['path'],'parent_chain':result['main']['path'].split('/')[:-1],'layout_owner':'Native prefab TFWText best-fit; no position change','layout':{'per_language':json.loads((D/'纪念卡长文本_运行排查.json').read_text(encoding='utf-8'))},'binding_review':'UIMemoryList.UIMemorialCardItem.BindData -> CMemorialCard.GetTips; 306x426 source text region, font30/min2. Japanese renders8 and Thai11 despite large free height; resource policy will prevent illegible shrink. Existing reference labels unchanged.'});p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(R/'界面接手实现_20261106/gui-evidence.json'),'--phase','inspect'],check=True)
print('CARD_FONT_PREFAB_INSPECTED',result['main']['componentID'],result['WT']['componentID'],flush=True)
