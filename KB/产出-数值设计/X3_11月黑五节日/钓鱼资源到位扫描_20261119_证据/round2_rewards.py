import sys,re,json
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';OUT={}
for b in ['df','audit']:
 s=Snapshot(b);j=json.loads((root/('scan_'+b+'.json')).read_text(encoding='utf-8'));keys=[k for k in j['dks'] if k in {'DK_np_331','DK_np_332','DK_np_333','DK_Img_Player_AvatarFrame_bf_elina_supreme'} or 'icon_global_fishing_' in k or 'whale2025' in k or 'Ship_JuneSuit2025' in k];rows=[]
 for k in keys:
  for q in j['dks'][k]['paths']:
   if '/iOS/' in q['asset']:continue
   p=q['path'];meta=s.text(p+'.meta') or '';typ=re.search(r'^  textureType: (\d+)',meta,re.M);mode=re.search(r'^  spriteMode: (\d+)',meta,re.M);rows.append({'dk':k,'path':p,'exists':p in s.tree,'blob':s.tree.get(p),'textureType':typ.group(1) if typ else None,'spriteMode':mode.group(1) if mode else None,'build_key':j['dks'][k]['const'] or j['dks'][k]['whitelist']})
 ps=[p for p in s.tree if p.endswith('.cs') and p.startswith('client/Assets/Scripts/') and (p.rsplit('/',1)[-1] in ['UIShipPersonalization.SkinSuit.cs','UIShipSkinUnit.cs'] or any(x in p.rsplit('/',1)[-1] for x in ['ShipSuit','ShipSkin']))]
 sourcehits=[]
 for p in ps:
  t=s.text(p);dst=r2/'source'/b/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8')
  for i,l in enumerate(t.splitlines(),1):
   if any(x in l for x in ['FinalSkinID','WingNodes','CannonNodes','EffectNodes','DKPrefab','UnitTroopID','DKIcon']):sourcehits.append({'path':p,'line':i,'text':l.strip()})
 OUT[b]={'rows':rows,'preview_source_hits':sourcehits};print(b,'rewards',len(rows),'badfiles',[r['path'] for r in rows if not r['exists']],'nonSprite',[r['dk'] for r in rows if r['path'].endswith('.png') and r['textureType']!='8'],'preview source',sourcehits[:5]);s.close()
(r2/'reward_appearance_check.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2),encoding='utf-8')
