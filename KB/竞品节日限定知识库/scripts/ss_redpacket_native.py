"""Validate selected SS ARM64 reading paths without treating defaults as live activation."""
import csv
import hashlib
import json
import struct
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/State_of_Survival/source_trace_20261117')
OUT=Path(__file__).resolve().parent.parent/'StateOfSurvival'
SCHEMA=BASE/'cpp2il_address/DiffableCs/Assembly-CSharp'
raw=[]
for name in ['global-metadata.dat','data.unity3d','libil2cpp.so']:
    path=BASE/name; origin=json.loads(path.with_name(name+'.origin.json').read_text(encoding='utf-8'))
    assert path.stat().st_size==origin['bytes']
    raw.append({'file':str(path),'origin':origin,'inner_crc_verified_by':'remote_nested_zip extraction',
                'parent_crc_sha_verified':False})
with (BASE/'global-metadata.dat').open('rb') as f:
    assert struct.unpack('<II',f.read(8))==(0xfab11baf,31)
with (BASE/'data.unity3d').open('rb') as f:
    assert b'2022.3.62f2\0' in f.read(96)
with (BASE/'libil2cpp.so').open('rb') as f:
    header=f.read(64);assert header[:6]==b'\x7fELF\x02\x01'
    off=struct.unpack_from('<Q',header,32)[0]
    size,count=struct.unpack_from('<HH',header,54)
    segments=[]
    for i in range(count):
        f.seek(off+i*size);entry=struct.unpack('<IIQQQQQQ',f.read(56))
        if entry[0]==1:segments.append(entry)
native={}
for method in ['get_GroupConfigCell','HasReachedClaimedLimit','GetClaimedCount']:
    path=BASE/'native'/('RedPacketModule_'+method+'.txt')
    text=path.read_text(encoding='utf-8'); row=json.loads(text.splitlines()[0])
    seg=next(s for s in segments if s[2]<=row['offset']<s[2]+s[5])
    assert row['va']==seg[3]+row['offset']-seg[2]
    native[method]={'file':str(path),'method':row,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
getter=Path(native['get_GroupConfigCell']['file']).read_text(encoding='utf-8')
limit=Path(native['HasReachedClaimedLimit']['file']).read_text(encoding='utf-8')
claimed=Path(native['GetClaimedCount']['file']).read_text(encoding='utf-8')
assert 'get_ActivityFestivalChristmasLotteryGroupConfig()' in getter
assert 'get_ActivityRedPacketGroupConfig()' in getter and 'Find(string key)' in getter
assert 'get_PlutoModule()' in getter and 'get_FormationModule()' in getter
assert '#0x2cea' in getter and 'IsPatched(int id)' in getter
assert '#0x89fe' in limit and 'IsPatched(int id)' in limit
assert 'ldr w20, [x0, #0x40]' in limit and 'cset w0, le' in limit
assert 'GetClaimedCount()' in limit
assert 'get_inChristmasLottery2020()' in claimed and 'ldr w0, [x8, #0x28]' in claimed
assert '#0x89ff' in claimed and 'IsPatched(int id)' in claimed
group_cell=(SCHEMA/'ActivityRedPacketGroupConfigCell.cs').read_text(encoding='utf-8')
wish_cell=(SCHEMA/'ChristmasGachaWish.cs').read_text(encoding='utf-8')
assert 'public int DailyLimitNum; //Field offset: 0x40' in group_cell
assert 'public int get_num; //Field offset: 0x28' in wish_cell
tables=BASE.parent/'probe_20261116/tables'
with (tables/'activity_red_packet_group.csv').open(encoding='utf-8-sig',newline='') as f:
    groups=list(csv.DictReader(f))
assert not [r for r in groups if r['Id']=='activity_2025christmas_lottery_group']
log=(BASE/'cpp2il.log').read_text(encoding='utf-8')
assert 'Processed 347034 OK' in log and 'Total execution time:' in log
ranges=sum(p.stat().st_size for p in (BASE/'remote_xapk/ranges').glob('*.bin'))
manifest={'at':datetime.now().astimezone().isoformat(timespec='seconds'),
          'parent_archive_bytes':985046476,'cached_range_bytes':ranges,
          'selected_inner_bytes':sum(r['origin']['bytes'] for r in raw),'selected_originals':raw,
          'native_outputs':list(native.values()),'schema_paths':[str(SCHEMA/n) for n in ['RedPacketModule.cs','ActivityRedPacketGroupConfigCell.cs','ChristmasGachaWish.cs']],
          'cpp2il_log':str(BASE/'cpp2il.log'),
          'scope':'selected inner-member CRC checked; partial parent archive not fully hashed; no game executable invoked'}
(OUT/'source_trace_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'at':manifest['at'],'result':'PASS_WITH_GAPS','version':'gamelab 1.27.200 / Unity2022.3.62f2 / metadata31',
       'native':native,'checks':['ELF VA mapped independently from file offsets',
          'default HasReachedClaimedLimit reads generic ActivityRedPacketGroupConfigCell.DailyLimitNum offset0x40',
          'default Christmas claimed counter reads ChristmasGachaWish.get_num offset0x28',
          'GroupConfig getter has Christmas lookup and later Pluto/Formation branches',
          'both group getter and limit check have iFix gates',
          'exported generic red-packet table has no activity_2025christmas_lottery_group row'],
       'interpretation':'Christmas getter virtual call appears to convert group integer ID to string before generic lookup; virtual slot not independently mapped, so conversion name remains inference',
       'limits':['no live iFix/AB/active group/config cache inspected',
                 'default static path does not establish 20 or30 as live limit',
                 'third table routing and missing 2025 generic row prevent selecting one raw cap',
                 'no claim that table70300002 is globally unused; dynamic Lua/hotfix/server may refer to it',
                 'partial XAPK not independently matched to export parent SHA256',
                 'no live count reset, actual claim or server grant checked']}
(OUT/'source_trace_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'range_bytes':ranges,'selected_inner_bytes':manifest['selected_inner_bytes'],'checks':proof['checks'],'live_cap_resolved':False},ensure_ascii=False))
