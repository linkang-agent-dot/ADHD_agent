"""Read-only verification of the authorized four-item configuration patch."""
from pathlib import Path
import csv, io, json, subprocess, os, sys, hashlib, datetime

ROOT = Path(__file__).resolve().parent
WT = Path(r'C:\x3p-wt-bf-four-items-20261104')
ENV = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}
BASE = json.loads((ROOT / '改动对账.json').read_text(encoding='utf-8'))['base']

def git(*args):
    return subprocess.check_output(['git', '-C', str(WT), *args], env=ENV)

def raw_table(name, revision=None):
    rel = 'gdconfig/tsv/' + name + '.tsv'
    raw = git('show', revision + ':' + rel) if revision else (WT / rel).read_bytes()
    rows = csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t')
    for row in rows:
        if row and row[0] == 'ID' and ('ItemRecycle' in row or 'IsOn' in row or 'HeroCfgID' in row or 'Group' in row):
            header = row
            break
    data = {line.split(b'\t', 1)[0].decode(): line for line in raw.splitlines() if line.split(b'\t', 1)[0].isdigit()}
    return header, data

def values(name, key):
    h, d = raw_table(name)
    return dict(zip(h, d[str(key)].decode().split('\t')))

checks = {}
for name, key, edits in [
    ('ActvOnline__ActvOnline', '101357', {'ItemRecycle': ('1243,2102', '1243,82062012')}),
    ('HeroClubInteract__HeroClubInteract', '44', {'WhisperUnlockItem': ('0', '1230'), 'IntimateUnlockItem': ('0', '1230')}),
]:
    h, old = raw_table(name, BASE)
    _, new = raw_table(name)
    assert old.keys() == new.keys()
    expect = old[key].decode().split('\t')
    for field, (before, after) in edits.items():
        i = h.index(field)
        assert expect[i] == before
        expect[i] = after
    assert new[key].decode() == '\t'.join(expect)
    assert all(old[k] == new[k] for k in old if k != key)
    checks[name + '_only_authorized_cells'] = True

h, old = raw_table('Pack__PackTypeInfo', BASE)
_, new = raw_table('Pack__PackTypeInfo')
assert new.keys() - old.keys() == {'2081001'} and not old.keys() - new.keys()
assert all(old[k] == new[k] for k in old)
assert values('Pack__PackTypeInfo', 2081001)['Content'] == '2081001'
checks['mall_one_new_row_no_existing_row_changes'] = True
for ref in ['origin/dev_festival', 'origin/dev_festival_11', 'origin/dev', 'origin/qa']:
    assert '2081001' not in raw_table('Pack__PackTypeInfo', ref)[1], ref
checks['new_mall_id_free_in_four_fetched_refs'] = True
assert values('Hero__HeroSkin', 104405)['IsHide'] == '1'
assert values('HeroClubInteract__HeroClubInteract', 44)['DressCfgID'] == '0'
checks['private_hidden_and_hero_base_preserved'] = True

text_rel = 'gdconfig/tsv/i18n/Text__Text.tsv'
old_text = git('show', BASE + ':' + text_rel)
new_text = (WT / text_rel).read_bytes()
alias = b'|TXT_PackTypeInfo_Name_2081001\t'
assert new_text.count(alias) == 1 and alias not in old_text
assert new_text.replace(alias, b'\t', 1) == old_text
checks['text_only_one_alias_old_keys_and_all_columns_byte_preserved'] = True

pb = WT / 'gdconfig/temp_dev'
sys.path.insert(0, str(pb / 'python_pb'))
from ActvOnline_pb2 import CActvOnline
from HeroClubInteract_pb2 import CHeroClubInteract
from PackTypeInfo_pb2 import CPackTypeInfo
from Item_pb2 import CItem
from HeroSkin_pb2 import CHeroSkin
from CustomMessage_pb2 import CDictStringStringInnerMessage

def load(cls, name):
    msg = cls()
    msg.ParseFromString((pb / 'ProtoGen' / (name + '.bytes')).read_bytes())
    return msg

ao = load(CActvOnline, 'ActvOnline'); club = load(CHeroClubInteract, 'HeroClubInteract')
mall = load(CPackTypeInfo, 'PackTypeInfo'); item = load(CItem, 'Item'); skin = load(CHeroSkin, 'HeroSkin')
assert 101357 in ao.Configs and list(ao.Configs[101357].ItemRecycle) == [1243, 82062012]
assert 44 in club.Configs and club.Configs[44].WhisperUnlockItem == club.Configs[44].IntimateUnlockItem == 1230
assert 1230 in item.Configs
assert 104405 in skin.Configs and skin.Configs[104405].IsHide
assert 2081001 in mall.Configs and mall.Configs[2081001].MallType == 9 and list(mall.Configs[2081001].Content) == [2081001]
checks['five_bytes_containers_values_and_item_reference'] = True

lang_rows = list(csv.reader((WT/'gdconfig/tsv/i18n/Text__Text.tsv').open(encoding='utf-8-sig', newline=''), delimiter='\t'))
source_key = 'TXT_Pack_Name_2081001'; key = 'TXT_PackTypeInfo_Name_2081001'
src = [r for r in lang_rows[4:] if r and source_key in r[0].split('|')]
assert len(src) == 1 and key in src[0][0].split('|') and all(src[0][3:19])
for col, lang in enumerate(lang_rows[0][3:19], 3):
    msg = CDictStringStringInnerMessage()
    msg.ParseFromString((pb/'ProtoGen/i18n'/(lang+'.bytes')).read_bytes())
    assert key in msg.Vals and source_key in msg.Vals
    assert msg.Vals[key] == msg.Vals[source_key] == src[0][col], lang
checks['sixteen_language_bytes_reuse_exactly'] = True

result = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'base': BASE,
          'worktree': str(WT), 'checks': checks, 'scope': 'configuration and bytes only; no UI/runtime claims',
          'source_sha256': {p: hashlib.sha256((WT/p).read_bytes()).hexdigest() for p in git('diff', '--name-only', BASE).decode().splitlines()}}
(ROOT/'bytes与非目标保真.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
