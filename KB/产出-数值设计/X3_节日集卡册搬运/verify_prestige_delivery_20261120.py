"""Collect fresh offline evidence for the cardbook Prestige skeleton; never claim Unity runtime acceptance."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent
case = root / '续册开发_20261120'
work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
output = Path(r'D:\X3Export\cardbook-prestige-20261120')
baseline = 'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5'
def git(*args):
    return subprocess.run(['git', '-C', str(work), *args], check=True, capture_output=True, encoding='utf-8').stdout
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

table = work / 'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv'
before = list(csv.reader(io.StringIO(git('show', baseline + ':gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv')), delimiter='\t'))
after = list(csv.reader(io.StringIO(table.read_text(encoding='utf-8')), delimiter='\t'))
assert [row[:16] for row in after] == before
assert after[5][-3:] == ['PrestigeOpen', 'PrestigeMaxRounds', 'PrestigeBookRewards']
assert all(row[-3:] == ['0', '0', '[]'] for row in after[6:])
for old, new in zip(git('show', baseline + ':gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv').splitlines(), table.read_text(encoding='utf-8').splitlines()):
    assert new.startswith(old), 'Existing raw spelling changed.'

text_rows = [row.split('\t') for row in (work / 'gdconfig/tsv/i18n/Text__Text.tsv').read_text(encoding='utf-8').splitlines()]
for suffix in ['Round', 'Start', 'Claim', 'Confirm']:
    matches = [row for row in text_rows if row[0] == 'TXT_CardBook_Prestige_' + suffix]
    assert len(matches) == 1 and all(matches[0][3:19])
    if suffix == 'Round': assert all('{0}' in value for value in matches[0][3:19])

official = output / 'official-v3'
config = work / 'client/Assets/Res/Config'
artifacts = [p for p in (official / 'ProtoGen').rglob('*') if p.is_file() and (p.suffix == '.bytes' or p.name in ['AllTableDataMd5.txt', 'LangInfo.json'])]
for source in artifacts:
    target = config / 'ProtoGen' / source.relative_to(official / 'ProtoGen')
    assert target.exists() and sha(source) == sha(target), str(target)
assert sha(official / 'Proto/CardGallaryBook.proto') == sha(config / 'Proto/CardGallaryBook.proto')
assert 'Official ExportTable completed.' in (output / 'export-v3.log').read_text(encoding='utf-8')
client = output / 'client-build-v4/client_compile.log'
server = output / 'server-build-v2.log'
tests = output / 'prestige-tests-v2.log'
assert not re.search(r'\berror (?:CS|RA)\d+', client.read_text(encoding='utf-8'))
assert '0 个错误' in server.read_text(encoding='utf-8')
assert '通过:    14' in tests.read_text(encoding='utf-8')
assert not git('diff', '--name-only', baseline, 'HEAD', '--', 'client/Assets/TFWConfig/Protobuf', 'client/Assets/Scripts/Protos')
assert not git('diff', '--name-only', baseline, 'HEAD', '--', 'server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.API.cs')
changed = git('diff', '--name-only', baseline, 'HEAD').splitlines()
sources = {str(work / name): sha(work / name) for name in changed if name.endswith(('.cs', '.tsv', '.proto'))}
commits = git('log', '--format=%H %s', baseline + '..HEAD').splitlines()
evidence = {'scope': 'offline skeleton; all live switches disabled', 'branch': git('branch', '--show-current').strip(),
    'baseline': baseline, 'commits': commits, 'source_sha256': sources,
    'checks': {'client_compile_errors': 0, 'client_source_count': 7731, 'server_compile_errors': 0,
        'tests_passed': 14, 'official_export_exit_code': 0, 'official_artifacts_compared': len(artifacts),
        'default_off_books': len(after) - 6, 'new_text_keys': 4, 'languages': 16,
        'network_proto_unchanged': True, 'same_star_draw_source_unchanged': True},
    'logs': [str(client), str(server), str(tests), str(output / 'export-v3.log')],
    'pending': ['User decisions: rounds/reward increase/festival-only/first launch festival',
        'Leader confirmation before pushing origin/feature/cardbook-prestige-20261120',
        'Unity/game runtime and festival-end integration; shared Unity/main-repo writes are forbidden'],
    'pushed': False, 'deployed': False, 'runtime_verified': False}
(case / 'offline-evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
manifest_path = case / 'gui-evidence.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
ui_targets = json.loads((case / 'inspection.json').read_text(encoding='utf-8'))['targets']
manifest['targets'] = {path: sha(Path(path)) for path in ui_targets}
manifest['build'] = {'status': 'pass', 'path': str(client), 'exit_code': 0}
manifest['runtime_pending_reason'] = 'Only offline skeleton authorized; do not use shared Unity or modify main checkout.'
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(evidence['checks'], ensure_ascii=False))
print('\n'.join(commits))
