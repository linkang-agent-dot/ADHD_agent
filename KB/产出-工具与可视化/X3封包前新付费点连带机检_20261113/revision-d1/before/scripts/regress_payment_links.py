"""Replay real pre-fix refs; require each incident's own BLOCK, not exit 1 alone."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from payment_links import GitSource, query_igame, enabled


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',required=True)
    p.add_argument('--igame-snapshot',default='')
    p.add_argument('--out-dir',required=True)
    p.add_argument('--cases',default=str(Path(__file__).parent.parent/'references/payment_link_incidents.json'))
    a=p.parse_args();out=Path(a.out_dir);out.mkdir(parents=True,exist_ok=True)
    if a.igame_snapshot:
        snap=Path(a.igame_snapshot).resolve()
    else:
        snap=out/'igame-complete.json'
        snap.write_text(json.dumps(query_igame(),ensure_ascii=False,indent=2),encoding='utf-8')
    cases=json.loads(Path(a.cases).read_text(encoding='utf-8-sig'))['cases'];results=[]
    script=Path(__file__).with_name('precheck.py')
    for case in cases:
        source=GitSource(a.repo,case['ref'])
        as_of=case.get('as_of')or source.git('show','-s','--format=%cI',source.commit).strip()
        report=out/(case['id']+'.md');structured=out/(case['id']+'.json')
        cmd=[sys.executable,'-X','utf8',str(script),'--repo',a.repo,
             '--group' if case.get('group') else '--ao',case.get('group')or case['ao'],
             '--ref',source.commit,'--prev-group','147,148','--payment-links-only',
             '--igame-snapshot',str(snap),'--as-of',as_of,'--out',str(report),'--json-out',str(structured)]
        run=subprocess.run(cmd,capture_output=True);(out/(case['id']+'.run.log')).write_bytes(run.stdout+run.stderr)
        data=json.loads(structured.read_text(encoding='utf-8')) if structured.exists() else {'checks':[]}
        hits=[x for x in data['checks']if x['level']=='BLOCK' and x['check'].startswith(case['check']) and case['needle']in x['message']]
        ok=run.returncode==1 and bool(hits)
        record={'case':case['id'],'name':case['name'],'ref':source.commit,'commit_metadata':source.git('show','-s','--format=%H %cI %s',source.commit).strip(),
                'as_of':as_of,'command':subprocess.list2cmdline(cmd),'exit':run.returncode,'own_check_blocked':ok,'target_hits':hits,
                'report':str(report.resolve()),'json':str(structured.resolve()),'evidence':case['evidence']}
        if case.get('affected_ao_ids'):
            active={i for i in case['affected_ao_ids'] if any(enabled(r)for r in source.rows('ActvOnline',value=i))}
            actual={x['ao']for x in data.get('details',{}).get('recharge',[]) if x['kind']=='cumulative' and case['needle']in x['missing']}
            record['active_affected']=sorted(active,key=int);record['inactive_affected']=sorted(set(case['affected_ao_ids'])-active,key=int)
            record['all_active_affected_blocked']=active<=actual
            ok=ok and active<=actual;record['own_check_blocked']=ok
        results.append(record)
        (out/'regression-results.json').write_text(json.dumps({'cases':results,'all_six_blocked':len(results)==6 and all(x['own_check_blocked']for x in results)},ensure_ascii=False,indent=2),encoding='utf-8')
        print(case['id']+': '+('PASS own BLOCK'if ok else 'FAIL missing target BLOCK'),flush=True)
    complete=len(results)==6 and all(x['own_check_blocked']for x in results)
    lines=['# ['+('完成'if complete else '已改未验')+'] 新付费点六例历史回归','',
           '判据：每例必须命中自身对应检查的BLOCK；不把别的故障或退出1当该例通过。工具未修改配置、服务、Unity或iGame。','',
           '| 事故 | 历史ref | 对应检查 | 是否阻断 | 输出 |','|---|---|---|---|---|']
    for x,c in zip(results,cases):
        lines.append('|%s|%s|%s|%s|[%s](%s)|'%(x['name'],x['ref'][:12],c['check'],'是'if x['own_check_blocked']else'否',c['id'],Path(x['report']).as_posix()))
    lines+=['','## 证据边界','',
            '- 3985修复涉及10条，其中100662在此ref已IsOn0，9个开启消费者全部需要独立命中820029漏包；停用行不伪报在售。',
            '- 100651按本轮派单的“应提单”期望集合运行；旧10-22排期存在不上决定，本回归不裁定责任。iGame按当前完整留存列表createdAt截断，不还原删单和历史状态。',
            '- 101352当时100钻被拦；后续曾改25钻也不符合本轮统一1分钟加速规则，不能拿止损修复当新规则通过。',
            '- 当前tip需另跑；这些历史报告不是当前封包通过证明。','', '## 实际命令','']
    for x in results:lines+=['```powershell',x['command'],'```','']
    (out/'历史回归总表.md').write_text('\n'.join(lines),encoding='utf-8')
    return 0 if complete else 1


if __name__=='__main__':sys.exit(main())
