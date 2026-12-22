from pathlib import Path
import hashlib,json,os,re,subprocess,sys
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
O=Path(__file__).parent;W=Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358');B=Path(r'D:\X3MainInflightBackup_01a1a18e_20261105_1221\files');out=O/'W_protocol_overlay';R=Reader(['git','-C',str(W)],os.environ.copy())
p='client/Assets/TFWConfig/Protobuf/gift.proto';t=R.get('HEAD:'+p).decode('utf-8-sig').replace('\r\n','\n');w=(B/p).read_text(encoding='utf-8-sig')
def message(text,name):
 m=re.search(r'\bmessage\s+'+re.escape(name)+r'\s*\{',text);assert m,name
 depth=1;i=m.end()
 while depth:
  if text[i]=='{':depth+=1
  if text[i]=='}':depth-=1
  i+=1
 return m.start(),i,text[m.start():i]
names=['BuyGiftCouponExtraInfo','PrepareGiftCouponReq','PrepareGiftCouponAck','CancelGiftCouponReq','CancelGiftCouponAck']
s,e,body=message(t,'BuyGiftExtraInfo');field='  BuyGiftCouponExtraInfo couponExtraInfo = 15; // approved collision-free W protocol preservation\n';assert not re.search(r'=\s*15\s*;',body),'tag15 collides';assert 'couponExtraInfo' not in body;t=t[:e-1]+field+t[e-1:]
for name in names:
 assert not re.search(r'\bmessage\s+'+name+r'\b',t),'formal target already defines '+name
 t+='\n\n'+message(w,name)[2]+'\n'
rows=[]
dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(t,encoding='utf-8');rows.append({'path':p,'candidate_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'disposition':'preserve_only_collision_free_coupon_protocol_exception_1358'})
p='client/Assets/TFWConfig/Protobuf/msgid.def';t=R.get('HEAD:'+p).decode('utf-8-sig').replace('\r\n','\n');w=(B/p).read_text(encoding='utf-8-sig');parse=lambda text:dict((m[1],int(m[0])) for line in text.splitlines() if (m:=line.split()) and len(m)==2 and m[0].isdigit());td,wd=map(parse,(t,w))
for name in names:
 number=wd[name];assert name not in td and number not in td.values(),('msgid collision',name,number);t+=str(number)+' '+name+'\n';td[name]=number
dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(t,encoding='utf-8');rows.append({'path':p,'candidate_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'disposition':'preserve_five_coupon_ids_no_slot_ids_added'})
R.close();report={'rows':rows,'overlay_root':str(out),'messages':{n:td[n] for n in names},'new_field':'BuyGiftExtraInfo.couponExtraInfo tag15','slot_messages_added':False,'applied':False};(O/'W_protocol_intents.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
