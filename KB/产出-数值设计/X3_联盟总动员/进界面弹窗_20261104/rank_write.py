# -*- coding: utf-8 -*-
"""给（离线）玩家往指定个人榜写分：服务端 REPL 反射调热更程序集里的 RankMeta.DeltaUpdateTotalScore。
主仓旧版没有 GMGuildRegattaRankPersonal，玩家侧 AddPersonalScore 对离线成员拿不到组号。
用法：python rank_write.py <uid> <rankType> <rankId> <score>"""
import subprocess
import sys

uid, rtype, rid, score = sys.argv[1:5]
code = ('var p=ModuleHelper.GetModule<EntityModule>().GetEntity<Play.ServerPlayer>(%sL);'
        'System.Type t=null;foreach(var a in System.AppDomain.CurrentDomain.GetAssemblies()){var x=a.GetType("Play.RankMeta");if(x!=null)t=x;}'
        'var gm=System.Linq.Enumerable.First(p.GetType().GetMethods(),mm=>mm.Name=="GetMeta"&&mm.IsGenericMethodDefinition&&mm.GetParameters().Length==0).MakeGenericMethod(t);'
        'var meta=gm.Invoke(p,null);'
        'var dm=System.Linq.Enumerable.First(t.GetMethods(),mm=>mm.Name=="DeltaUpdateTotalScore");'
        'dm.Invoke(meta,new object[]{%s,%sL,%sL,null,0});'
        '"ok "+p.ID') % (uid, rtype, rid, score)
r = subprocess.run(['python', r'C:\ADHD_agent\KB\方法论\tools\x3_gm.py', '--sid', '3080', '--wait', '12', code],
                   capture_output=True, timeout=180)
print('\n'.join(l for l in r.stdout.decode('utf-8', 'replace').splitlines() if l.strip() and not l.startswith('>'))[-400:])
