"""Extract an exact original type for source audit; never install it in the runtime implicitly."""
import argparse,hashlib,json,subprocess
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--assembly',required=True);ap.add_argument('--type',required=True);args=ap.parse_args()
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night');src=BASE/'original_managed';assembly=(src/args.assembly).resolve();assert assembly.parent==src.resolve() and assembly.is_file()
assert all(c.isalnum() or c in '._`' for c in args.type)
out=BASE/'decompiled_retained';out.mkdir(exist_ok=True);target=out/(args.type.replace('.','_')+'.cs');assert not target.exists()
cmd=[r'D:\tools\ilspycmd\ilspycmd.exe','--disable-updatecheck','--type',args.type,'--languageversion','CSharp7_3','--referencepath',str(src),str(assembly)]
result=subprocess.run(cmd,capture_output=True,check=True);target.write_bytes(result.stdout)
row={'at':datetime.now().astimezone().isoformat(),'assembly':str(assembly),'assembly_sha256':hashlib.sha256(assembly.read_bytes()).hexdigest(),'type':args.type,'command':cmd,'source':str(target),'source_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'semantic_edits':False,'runtime_installed':False}
target.with_suffix('.provenance.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(row,ensure_ascii=False))
