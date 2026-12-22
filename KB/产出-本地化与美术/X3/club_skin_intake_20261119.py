import sys,json,re
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据');ROOT.mkdir(exist_ok=True)
sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';out={}
def tidy(r):return {k:v for k,v in r.items() if v and not k.startswith('列')}
for b in ['df','audit']:
 s=Snapshot(b);skins=[tidy(r) for r in s.table('Hero__HeroSkin')];inter=[tidy(r) for r in s.table('HeroClubInteract__HeroClubInteract')];heroes=[tidy(r) for r in s.table('Hero__Hero')];items=[tidy(r) for r in s.table('Item__Item') if r.get('UseEffect')=='22' or r['_id'] in {x.get('ObtainItem') for x in skins}];out[b]={'sha':s.sha,'skins':skins,'interact':inter,'heroes':heroes,'skin_items':items}
 print(b,'skins',len(skins),'heroRows',len(heroes),'interact',len(inter),'skinItems',len(items),'columns',list(skins[0]),flush=True)
 for r in skins[:3]+[r for r in skins if r['_id'] in ['1020','102004','4712','104406']]:print(json.dumps(r,ensure_ascii=False)[:2300])
 print('INTERACT cols',list(inter[0]),'rows',json.dumps(inter[-2:],ensure_ascii=False)[:2000])
 print('club source files',[p for p in s.tree if p.startswith('client/Assets/Scripts/UI/Club/') and any(x in p.rsplit('/',1)[-1] for x in ['Source','Interact','Qte','Video','HeroClub.cs']) and p.endswith('.cs')][:20]);s.close()
(ROOT/'intake.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
