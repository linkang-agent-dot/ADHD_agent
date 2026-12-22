"""本地服模拟「合服迁入玩家」（照 server/Tools/x3tool/x3tools/db_merger_server.py 的真实做法）。
apply: 备份 ServerActivity + 玩家 basic → 非 global 实例全标 isMergerServerActivity → 指定 cfg 的本服实例复制成源服副本
       (_id+100000, serverId=源服, 原样带 groupID/arkActivityId) → 玩家 basic 加 lastBeMergeServerID/lastBeMergeServerTime。
restore: 删插入的副本、unset 标记、unset 玩家两个字段。
☠ 必须先停服（stop_gs.py）再跑，跑完再起服；Mongo 连接串取 GameServer bin 下 config/env/env.local.json 的 Common.dbUrls。
用法: python x3_local_merge_sim.py apply --sid 3080 --src 3090 --uid 30978 --cfgs 102813,101839,104426
      python x3_local_merge_sim.py restore --sid 3080 --uid 30978
"""
import argparse, json, time, pathlib, pymongo
from bson import json_util
ap = argparse.ArgumentParser()
ap.add_argument('mode', choices=['apply', 'restore'])
ap.add_argument('--sid', type=int, required=True)
ap.add_argument('--uid', type=int, required=True)
ap.add_argument('--src', type=int, default=0)
ap.add_argument('--cfgs', default='')
ap.add_argument('--env', default=r'C:\x3-project\server\GameServer\bin\Debug\net8.0\config\env\env.local.json')
ap.add_argument('--state', default=None, help='状态文件目录，默认 %%TEMP%%')
a = ap.parse_args()
url = json.load(open(a.env, encoding='utf-8'))['Common']['dbUrls']
db = pymongo.MongoClient('mongodb://' + url if '://' not in url else url)['gs_game_%d' % a.sid]
st = pathlib.Path(a.state or pathlib.Path.home() / 'AppData/Local/Temp') / ('x3_merge_sim_%d.json' % a.sid)
if a.mode == 'apply':
    cfgs = {int(x) for x in a.cfgs.split(',') if x}
    acts = list(db.ServerActivity.find({}))
    basic = db.ServerPlayer.find_one({'_id': a.uid}, {'basic': 1})['basic']
    marked = [d['_id'] for d in acts if not d.get('isGlobal') and not d.get('isMergerServerActivity')]
    db.ServerActivity.update_many({'_id': {'$in': marked}}, {'$set': {'isMergerServerActivity': True}})
    new = []
    for d in acts:
        if d.get('cfgId') in cfgs and d.get('serverId') == a.sid:
            n = dict(d); n['_id'] = d['_id'] + 100000; n['serverId'] = a.src; n['isMergerServerActivity'] = True; new.append(n)
    if new: db.ServerActivity.insert_many(new)
    db.ServerPlayer.update_one({'_id': a.uid}, {'$set': {'basic.lastBeMergeServerID': a.src, 'basic.lastBeMergeServerTime': int(time.time() * 1000)}})
    st.write_text(json.dumps({'marked': marked, 'inserted': [n['_id'] for n in new],
                              'backup': json.loads(json_util.dumps({'acts': acts, 'basic': basic}))}))
    print('marked', len(marked), 'inserted', [(n['cfgId'], n['_id'], n.get('groupID')) for n in new], 'state', st)
else:
    s = json.loads(st.read_text())
    print('deleted', db.ServerActivity.delete_many({'_id': {'$in': s['inserted']}}).deleted_count)
    print('unmarked', db.ServerActivity.update_many({'_id': {'$in': s['marked']}}, {'$unset': {'isMergerServerActivity': ''}}).modified_count)
    db.ServerPlayer.update_one({'_id': a.uid}, {'$unset': {'basic.lastBeMergeServerID': '', 'basic.lastBeMergeServerTime': ''}})
    print('player restored')
