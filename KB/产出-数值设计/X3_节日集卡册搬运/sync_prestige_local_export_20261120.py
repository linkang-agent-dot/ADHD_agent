"""Copy official local config artifacts into this feature worktree only; do not touch shared Unity."""
from pathlib import Path
import shutil
import uuid
import sys

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
source = Path(r'D:\X3Export\cardbook-prestige-20261120') / ('official-' + sys.argv[1])
assert source.is_dir()
config = work / 'client/Assets/Res/Config'
assert work.resolve() != Path(r'C:\x3-project').resolve()
shutil.copyfile(source / 'Proto/CardGallaryBook.proto', config / 'Proto/CardGallaryBook.proto')
for path in (source / 'ProtoGen').rglob('*'):
    if path.is_file() and (path.suffix == '.bytes' or path.name == 'LangInfo.json'):
        target = config / 'ProtoGen' / path.relative_to(source / 'ProtoGen')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
shutil.copyfile(source / 'ProtoGen/AllTableDataMd5.txt', config / 'ProtoGen/AllTableDataMd5.txt')
for name in ['CardBookPrestigeProtocol.cs', 'CardBookPrestigeState.cs', 'CfgExtension/CCardGallaryBookPrestigeCfgEx.cs']:
    path = work / 'client/Assets/Scripts/CSShared/Game' / name
    meta = Path(str(path) + '.meta')
    if not meta.exists():
        meta.write_text('fileFormatVersion: 2\nguid: ' + uuid.uuid4().hex + '\nMonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n', encoding='utf-8')
print('Synced official config into isolated worktree; created missing source metas.')
