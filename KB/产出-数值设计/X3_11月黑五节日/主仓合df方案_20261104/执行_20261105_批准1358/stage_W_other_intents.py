"""Prepare remaining resource/local-file intents; no live or rehearsal writes."""
from pathlib import Path
import csv,io,json,hashlib,os,re,subprocess,sys
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
O=Path(__file__).parent;WT=Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358');B=Path(r'D:\X3MainInflightBackup_01a1a18e_20261105_1221\files')
I=json.loads((O/'W_H_T_inventory.json').read_text(encoding='utf-8'));S=json.loads((O/'W_source_intents_resolved.json').read_text(encoding='utf-8'));done={x['path'] for x in S['rows']}
R=Reader(['git','-C',str(WT)],dict(os.environ,GIT_OPTIONAL_LOCKS='0'));out=O/'W_other_overlay';out.mkdir(exist_ok=True);temp=O/'W_other_temp';temp.mkdir(exist_ok=True)
common=Path(subprocess.check_output(['git','-C',str(WT),'rev-parse','--path-format=absolute','--git-common-dir']).decode().strip())
def materialize(b):
 if b and b.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
  d=dict(l.split(' ',1) for l in b.decode().splitlines());oid=d['oid'][7:];b=(common/'lfs/objects'/oid[:2]/oid[2:4]/oid).read_bytes();assert hashlib.sha256(b).hexdigest()==oid
 return b
def norm(b):return (b or b'').replace(b'\r\n',b'\n').removeprefix(b'\xef\xbb\xbf')
def keys(b):
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));d={}
 for r in rs[3:]:
  if len(r)>=19:
   for k in r[0].split('|'):
    if k.strip():d[k.strip()]=tuple(r[3:19])
 return d
rows=[];conflicts=[]
for row in I['rows']:
 p=row['path']
 if p in done:continue
 x={'path':p,'inventory':row['status']};w=(B/p).read_bytes();h=materialize(R.get(I['H']+':'+p));t=materialize(R.get(':'+p))
 if row['status'] in ('baseline_equivalent','absorbed_in_T'):x['disposition']=row['status']
 elif re.search(r'SlotMachine|GiftCoupon',p,re.I):x['disposition']='patch_only_slot_coupon_feature_1358_scope2'
 elif '/Config/ProtoGen/' in p or p.endswith('.schema'):x['disposition']='regenerate_from_final_inputs_no_W_generated_file_copy'
 elif p.endswith('.tsv'):
  if p.endswith('i18n/Text__Text.tsv'):
   hd,wd,td=map(keys,(h,w,t));changed={k:v for k,v in wd.items() if hd.get(k)!=v};bad={k for k,v in changed.items() if td.get(k)!=v}
   allowed={'Text_SlotMachine_TwoSame','Text_SlotMachine_AllDifferent','Text_SlotMachine_ThreeSame','TXT_ActvOnline_ActvDesc_103912'}
   assert not bad-allowed,('W Text semantic changes not yet absorbed',list(bad-allowed)[:12]);x['semantic_changed_keys_absorbed']=len(changed)-len(bad);x['formal_T_exceptions']={k:'slot scope2 patch only' if k.startswith('Text_SlotMachine_') else 'formal reviewed $4.99 and above copy replaces obsolete any-pack W copy' for k in sorted(bad)}
  elif p.endswith('i18n/LocalLanguage__配置.tsv'):
   def local_rows(data):
    d={}
    for row in csv.reader(io.StringIO(data.decode('utf-8-sig')),delimiter='\t'):
     if row and row[0]:
      while row and not row[-1]:row.pop()
      d[row[0]]=tuple(row[1:])
    return d
   hd,wd,td=map(local_rows,(h,w,t));changed={k:v for k,v in wd.items() if hd.get(k)!=v};bad={k for k,v in changed.items() if td.get(k)!=v};assert not bad,('local language nonabsorbed',bad);x['semantic_changed_keys_absorbed']=len(changed)
  else:
   checks=json.loads((O/'W_table_changed_cells.json').read_text(encoding='utf-8'));cs=next(v['changes'] for v in checks if v['path']==p);assert all(c['W']==c['T'] for c in cs),p
  x['disposition']='all_W_business_changes_absorbed_in_formal_T'
 elif p.endswith('/video_siren_tiamat_ordinary_epic_idle.mp4'):
  x.update(disposition='formal_target_video_retained_old_W_overlay_patch_only',reason='formal ordinary epic idle resource replaces old local overlay; W preserved in patch')
 elif norm(w)==norm(h):x['disposition']='no_W_content_delta'
 elif norm(w)==norm(t):x['disposition']='W_intent_already_in_M'
 elif h is None and t is None or norm(t)==norm(h):
  d=out/p;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(w);x.update(disposition='preserve_W_unique_file',candidate_sha256=hashlib.sha256(w).hexdigest())
 else:
  # Binary nontrivial conflict has no automatic side preference.
  if any(b'\x00' in v for v in (w,h or b'',t or b'')):
   x['disposition']='manual_binary_conflict';conflicts.append(p)
  else:
   try:
    for name,data in [('M',t),('H',h),('W',w)]: (temp/name).write_text(norm(data).decode('utf-8'),encoding='utf-8')
   except UnicodeDecodeError:x['disposition']='manual_binary_conflict';conflicts.append(p);rows.append(x);continue
   proc=subprocess.run(['git','merge-file','-p',str(temp/'M'),str(temp/'H'),str(temp/'W')],capture_output=True)
   d=out/p;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(proc.stdout)
   x.update(disposition='manual_text_conflict' if proc.returncode else 'true_threeway_W_resource_or_auxiliary',candidate_sha256=hashlib.sha256(proc.stdout).hexdigest())
   if proc.returncode:conflicts.append(p)
 rows.append(x)
R.close();report={'rows':rows,'conflicts':conflicts,'overlay_root':str(out),'applied':False};(O/'W_other_intents.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'rows':len(rows),'conflicts':conflicts},ensure_ascii=False))
