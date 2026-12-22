from pathlib import Path
import csv,io,json,subprocess,os,sys,hashlib,datetime
ROOT=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-bf-four-items-20261104')
BASE='82fa53e7a13fa47a05e708de0998131263ef8d6d'
ENV={**os.environ,'GIT_OPTIONAL_LOCKS':'0'}
def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args],env=ENV)
checks={}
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
from Reward_pb2 import CReward
rw=load(CReward,'Reward')
group=[x for x in rw.Configs.values() if x.RewardID==82062012]
assert len(group)==1
one=group[0]
assert (one.ItemType,one.ItemID,list(one.NumList),one.DropType,one.DropParaVal)==(1,11001,[1],1,10000)
assert list(item.Configs[11001].UseParameter)==[60] and item.Configs[11001].SubType==1
checks['six_bytes_containers_recycle_complete_chain_and_original_items']=True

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
