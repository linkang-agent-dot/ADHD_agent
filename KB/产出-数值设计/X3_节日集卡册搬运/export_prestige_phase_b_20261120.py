"""Official export from the isolated WT, followed by official C# generation. No upload or Jenkins."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

work = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(r'D:\X3Export\cardbook-prestige-20261120')
out.mkdir(parents=True, exist_ok=True)
version = sys.argv[1]
target = out / ('official-' + version)
assert not target.exists(), 'Choose a fresh output directory; never clear an existing evidence version.'
tool = work / 'gdconfig/Tools/table_exporter'
os.chdir(tool)
os.environ['X3_CLIENT_ROOT'] = str(work / 'client')
sys.path.insert(0, str(tool))
import ExportTable
import Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL = str(out / ('CfgProtoTextEx-' + version + '.cs'))
Const.OUTPUT_DEPEND_RES_FILE_PATH = str(out / ('tableResInfo-' + version + '.txt'))
ExportTable.export_tables(str(target), str(work / 'gdconfig/tsv'), [])
config = work / 'client/Assets/Res/Config'
for name in ['CardGallaryBook', 'CardGallaryGroup']:
    shutil.copyfile(target / 'Proto' / (name + '.proto'), config / 'Proto' / (name + '.proto'))
for source in (target / 'ProtoGen').rglob('*'):
    if source.is_file() and (source.suffix == '.bytes' or source.name in ['LangInfo.json', 'AllTableDataMd5.txt']):
        dest = config / 'ProtoGen' / source.relative_to(target / 'ProtoGen')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
subprocess.run([str(Path(Const.PROTO_CSHARP_PATH)), '--only_gen', 'True', '--client_path', str(work / 'client')], check=True)
from GenCSharp import normalize_line_endings
normalize_line_endings(str(work / 'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos'))
print('Official phase-B export + C# generation completed.')
