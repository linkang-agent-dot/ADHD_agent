from pathlib import Path
import subprocess,hashlib,json,shutil
from PIL import Image
P=Path(__file__).parent;W=Path(r'D:\X3Worktrees\adina-plate-master-20261119')
REL='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png'
APPROVED='da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a]).decode('utf-8-sig').strip()
assert git('branch','--show-current')=='feature/adina-supreme-plate-v22-master-20261119'
assert not git('status','--porcelain')
base=git('rev-parse','HEAD');assert base==git('rev-parse','origin/master')
src=P.parent/'img_heros_card_skin_title_supreme_adina_v2-2.png';assert src.is_file()
assert hashlib.sha256(src.read_bytes()).hexdigest()==APPROVED
assert Image.open(src).size==(198,72) and Image.open(src).mode=='RGBA'
meta=W/(REL+'.meta');mb=meta.read_bytes();assert b'guid: af0828c8acea41ccad32e3cbee2c76a0' in mb
oldpointer=git('show','HEAD:'+REL)
shutil.copyfile(src,W/REL)
assert hashlib.sha256((W/REL).read_bytes()).hexdigest()==APPROVED and meta.read_bytes()==mb
receipt={'master_base':base,'approved_sha256':APPROVED,'old_pointer':oldpointer,'asset':REL,'meta_sha256':hashlib.sha256(mb).hexdigest(),'guid':'af0828c8acea41ccad32e3cbee2c76a0','size':[198,72],'mode':'RGBA','png_bytes':len(src.read_bytes()),'source_df_commit':'e72133eba54ac5abba867689e20a010dd5cc77df'}
(P/'prepare_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
