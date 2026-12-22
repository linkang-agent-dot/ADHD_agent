"""Read an APK's manifest locally without running a game or importing probe side effects."""
import argparse
import ast
import json
import struct
import zipfile
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('apk',type=Path)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.apk.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
assert not args.out.exists(), 'Refusing to overwrite a saved inspection'
# Reuse the already exercised binary AXML decoder. wos_probe also runs work at
# import time, so compile only its function definition, with struct supplied.
source=Path(__file__).with_name('wos_probe.py').read_text(encoding='utf-8')
node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='manifest_attributes')
scope={'struct':struct}
exec(compile(ast.Module(body=[node],type_ignores=[]),'<reused AXML decoder>','exec'),scope)
with zipfile.ZipFile(args.apk) as archive:
    data=archive.read('AndroidManifest.xml')
    attrs=scope['manifest_attributes'](data)
    result={'apk':str(args.apk.resolve()),'bytes':args.apk.stat().st_size,'zip_members':len(archive.namelist()),'manifest':attrs,'verification':'ZIP central directory and manifest CRC read; no game execution'}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
