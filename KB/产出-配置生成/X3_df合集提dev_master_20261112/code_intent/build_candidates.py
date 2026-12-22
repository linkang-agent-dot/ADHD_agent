"""Read fixed git objects; write analysis/candidates only, never touch repository WT."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).parent
REPO = r'C:\x3-project'
TIPS = {'dev': 'cfa0eaae67c9b7629a3357da9498cfcfff724062', 'master': 'c7ea55679ef42e4babd00f97695219899432ed84'}
FISH_BASE = '1454e79a95b8bfdb7fd1311e6615ade6bd2c1b07'
FISH_HEAD = 'f6c7136e730eebc837eb6152f41d4e798a064cd2'
QTE_BASE = 'a757240a199037f2ad1a89150838725d840db41a'
QTE_HEAD = '0ec9b18a501fba45e87899f78e3f9a5360f2950b'
INSET_BASE = '3c85f25acd8181cf0c5ed845346c0b96fb671c82'
INSET_HEAD = 'e10b38bce06915abc682a3f6aca35ccf8a413fcf'
FILES = [
 ('activity_meta', 'client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs', FISH_BASE, FISH_HEAD),
 ('storage_item', 'server/GameServer.Hotfix/PlayerMeta/Storage/StorageMeta.Item.cs', FISH_BASE, FISH_HEAD),
 ('bundle_tools', 'client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs', QTE_BASE, QTE_HEAD),
 ('club_interact_layer', 'client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs', QTE_BASE, QTE_HEAD),
]

def git(*args):
    p = subprocess.run(['git', '-C', REPO, *args], capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.decode('utf-8', 'replace'))
    return p.stdout

def blob(rev, path):
    return git('show', f'{rev}:{path}')

def merge(label, current, base, incoming):
    folder = ROOT / 'evidence' / label
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, data in [('target.cs', current), ('base.cs', base), ('source.cs', incoming)]:
        p = folder / name
        p.write_bytes(data)
        paths.append(str(p))
    p = subprocess.run(['git', 'merge-file', '-p', *paths], capture_output=True)
    if p.returncode:
        raise RuntimeError(f'Conflict {label}: exit {p.returncode}')
    return p.stdout

manifest = []
for branch, tip in TIPS.items():
    for key, path, base, head in FILES:
        target = blob(tip, path)
        # master includes !5441 in authorized bundle before !5478.
        if branch == 'master' and key == 'club_interact_layer':
            target = merge(branch+'_5441', target, blob(INSET_BASE,path), blob(INSET_HEAD,path))
        result = merge(branch+'_'+key, target, blob(base,path), blob(head,path))
        out = ROOT / 'candidates' / branch / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(result)
        diff_target = git('diff', '--no-ext-diff', '--unified=3', tip, '--', path)
        (ROOT/'evidence'/f'{branch}_{key}'/'base_to_target.diff').write_bytes(git('diff', '--no-ext-diff', '--unified=3', base, tip, '--', path))
        (ROOT/'evidence'/f'{branch}_{key}'/'base_to_source.diff').write_bytes(git('diff', '--no-ext-diff', '--unified=3', base, head, '--', path))
        p = subprocess.run(['git','diff','--no-index','--no-ext-diff','--unified=3', str(ROOT/'evidence'/f'{branch}_{key}'/'target.cs'), str(out)], capture_output=True)
        (ROOT/'evidence'/f'{branch}_{key}'/'target_to_candidate.diff').write_bytes(p.stdout)
        manifest.append({'branch':branch,'key':key,'repo_path':path,'fixed_target':tip,'source_base':base,'source_merge':head,'candidate':str(out),'sha256':hashlib.sha256(result).hexdigest(),'merge_exit':0,'prerequisite':'!5441 applied before !5478' if branch=='master' and key=='club_interact_layer' else ('!5443 must merge separately for HeroClubInteractFrameInset dependency' if branch=='dev' and key=='club_interact_layer' else None)})
# Explicit post-!5443 candidate, kept separate from authorized dev-only snapshot.
path = FILES[3][1]
target = blob('2020e89b1ec9b109952f51360b54086c4eab5d7f', path)
result = merge('dev_after_5443_club_interact_layer', target, blob(QTE_BASE,path), blob(QTE_HEAD,path))
out=ROOT/'candidates'/'dev_after_5443'/path
out.parent.mkdir(parents=True,exist_ok=True)
out.write_bytes(result)
manifest.append({'branch':'dev_after_5443','key':'club_interact_layer','repo_path':path,'candidate':str(out),'sha256':hashlib.sha256(result).hexdigest(),'merge_exit':0,'prerequisite':'existing !5443 merged first; regenerate other candidates against new actual tip'})
(ROOT/'candidate_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
for row in manifest:
 print(row['branch'],row['key'],row['sha256'])
