"""Follow numeric AudioConst -> AudioList -> DK, which is not visible as a direct DK literal in UI code."""
import json,re
from audit_resources import Audit,tidy
from snapshot import ROOT
for b in ['df','audit']:
 a=Audit(b);p=ROOT/('scan_'+b+'.json');j=json.loads(p.read_text(encoding='utf-8'));rs=a.one('Audio__AudioList',range(100144,100169));j['selected_tables']['Audio__AudioList']={r['_id']:r for r in rs};j['audio_const_source']='client/Assets/Scripts/CSShared/Game/Const/AudioConst.cs'
 for r in rs:
  k=r['Asset'];j['dks'][k]=a.checkdk(k);j['dk_references'][k]=['Audio__AudioList:'+str(r['_line'])+'#'+r['_id']+':Asset']
 j['counts']['dks']=len(j['dks']);j['counts']['bad_dks']=sum(not d['ok'] for d in j['dks'].values());p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print(b,'Audio rows',len(rs),'totaldks',j['counts']['dks'],'bad',j['counts']['bad_dks'],'names',[r['Asset'] for r in rs][:4]);a.s.close()
p=ROOT/'audit_resources.py';src=p.read_text(encoding='utf-8');needle="  for n,rs in self.selected.items():\n";src=src.replace(needle,"  self.one('Audio__AudioList',range(100144,100169))\n"+needle,1);p.write_text(src,encoding='utf-8')
