"""Inspect or copy exactly the leader-approved PNG into two clean sparse WTs."""
from pathlib import Path
import argparse,json,hashlib,subprocess,shutil,re
from PIL import Image
P=Path(__file__).parent
SRC=P/'img_heros_card_skin_title_supreme_adina_v2-2.png'
REL='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png'
APPROVED='da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950'
TASKS=[('df',Path(r'D:\X3Worktrees\adina-plate-df-20261119'),'fix/adina-supreme-plate-v22-df-20261119'),
       ('dev',Path(r'D:\X3Worktrees\adina-plate-dev-20261119'),'fix/adina-supreme-plate-v22-dev-20261119')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(p,*a):
 r=subprocess.run(['git','-C',str(p),*a],capture_output=True,encoding='utf-8',errors='replace',timeout=120)
 if r.returncode:raise RuntimeError(r.stderr)
 return r.stdout.strip()
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--apply',action='store_true');args=ap.parse_args()
assert sha(SRC)==APPROVED and Image.open(SRC).size==(198,72)
prior=P/'publish_precheck.json'
old=json.loads(prior.read_text(encoding='utf-8')) if prior.exists() else None
records=[]
for label,root,branch in TASKS:
 assert root.resolve()==root.absolute() and root.parent==Path(r'D:\X3Worktrees')
 assert git(root,'branch','--show-current')==branch
 assert git(root,'status','--porcelain=v1','--untracked-files=all')==''
 dst=root/REL; meta=Path(str(dst)+'.meta')
 assert dst.is_file() and meta.is_file()
 guid=re.search(r'^guid: (\w+)$',meta.read_text(encoding='utf-8'),re.M).group(1)
 assert guid=='af0828c8acea41ccad32e3cbee2c76a0'
 rec={'label':label,'root':str(root),'branch':branch,'base':git(root,'rev-parse','HEAD'),
      'target':str(dst),'meta_sha256':sha(meta),'guid':guid,
      'base_png_pointer':git(root,'show','HEAD:'+REL)}
 if args.apply:
  baseline=next(r for r in old if r['label']==label)
  assert rec==baseline
  shutil.copyfile(SRC,dst)
  assert sha(dst)==APPROVED and sha(meta)==rec['meta_sha256']
  changed=git(root,'diff','--name-only').splitlines()
  assert changed==[REL],changed
  rec['png_sha256']=sha(dst)
 records.append(rec)
if args.apply:
 (P/'publish_copy_receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 m=json.loads((P/'gui-evidence.json').read_text(encoding='utf-8'))
 m['targets'].update({r['target']:APPROVED for r in records})
 m['publish_scope']='只落库并提MR，未接管共享Unity；实机仍pending'
 (P/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
else:
 prior.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 ins=json.loads((P/'inspection.json').read_text(encoding='utf-8'))
 for r in records:
  if r['target'] not in ins['targets']:ins['targets'].append(r['target'])
  ins['nodes'].append({'path':r['target'],'parent_chain':[r['root'],'client/Assets/Res/UI/Spirits/Skin'],
    'layout_owner':'已有PNG的198x72画布与原.meta导入设置；尺寸和GUID均不变',
    'layout':{'source_approved_size':[198,72],'existing_guid':r['guid'],'meta_sha256':r['meta_sha256'],'base':r['base']},
    'binding_review':'原名覆盖既有asset，GUID af0828c8acea41ccad32e3cbee2c76a0；使用当前DisplayKey引用，不改prefab/代码/注册。仅PNG入库，未做Unity实机。'})
 (P/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{k:v for k,v in r.items() if k!='base_png_pointer'} for r in records],ensure_ascii=False,indent=2))
