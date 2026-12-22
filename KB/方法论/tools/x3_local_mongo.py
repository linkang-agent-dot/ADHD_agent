# -*- coding: utf-8 -*-
"""X3 本地服 Mongo 小工具：读 GameServer 的 env.local.json 拿连接串（不打印密码），连本地服自己的 gs_game_<sid> 库。

为什么：本地复现线上 BUG 常要直接造数据（复制 ServerActivity 造合服迁入副本、改玩家 basic 字段、核道具是否落库），
每次现查连接串、现写 pymongo 太慢。2026-10-20 合服双实例修复验证固化。
用法（库）：  import x3_local_mongo as mg; d = mg.db(3080); d.ServerActivity.find_one({...})
命令行：      python x3_local_mongo.py [--sid 3080]     # 列库与集合
☠ 本地服 Mongo 在共享开发机 172.20.90.151（不是本机），只动自己服号的库；改玩家数据前先停服或确认玩家离线；
☠ 玩家实体约 5 分钟 PERIOD 存盘、优雅停服不补存 ⇒ 刚 GM 加的东西要先确认落库再停服。
"""
import json, sys, io
import pymongo

ENV = r"C:\x3-project\server\GameServer\bin\Debug\net8.0\config\env\env.local.json"
cfg = json.load(io.open(ENV, encoding='utf-8'))
cli = pymongo.MongoClient("mongodb://" + cfg["Common"]["dbUrls"], serverSelectionTimeoutMS=8000)


def dbs(sid=3080):
    return [d for d in cli.list_database_names() if str(sid) in d]


def db(sid=3080):
    name = 'gs_game_%d' % sid
    if name not in cli.list_database_names():
        raise SystemExit('没有库 %s（服号对吗？）' % name)
    return cli[name]


if __name__ == '__main__':
    sid = int(sys.argv[sys.argv.index('--sid') + 1]) if '--sid' in sys.argv else 3080
    print('dbs with %d:' % sid, dbs(sid))
    d = db(sid)
    print('use db:', d.name, 'collections:', [c for c in d.list_collection_names()][:40])
