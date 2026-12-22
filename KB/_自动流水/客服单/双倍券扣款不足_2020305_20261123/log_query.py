"""Bounded read-only Loki query: one player, one prod server, <=24h and <=1000 lines."""
from pathlib import Path
import sys,subprocess,json,datetime
ROOT=Path(__file__).parent
OUT=Path('D:/CodexEvidence/X3_Coupon_2020305_20261123')
def run(name,start,end,selector=None,limit=500):
    assert datetime.datetime.fromisoformat(end.replace('Z','+00:00'))-datetime.datetime.fromisoformat(start.replace('Z','+00:00'))<=datetime.timedelta(hours=24)
    assert 0<limit<=1000
    query=selector or '{env="prod",type="app/v1",serverid="2240"} |= "2020305"'
    assert 'env="prod"' in query and '2020305' in query
    args=['logcli','--addr=http://47.254.84.111:3100','--org-id=1090-x3-9a0d24f0','--timezone=UTC','--output=jsonl','--quiet','query','--from='+start,'--to='+end,'--limit='+str(limit),'--forward',query]
    result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    (OUT/(name+'.jsonl')).write_bytes(result.stdout);(OUT/(name+'.stderr.txt')).write_bytes(result.stderr)
    receipt={'args':args,'exit_code':result.returncode,'stdout_bytes':len(result.stdout),'stderr':result.stderr.decode('utf-8',errors='replace'),'line_count':len(result.stdout.splitlines()),'path':str(OUT/(name+'.jsonl'))}
    (ROOT/(name+'.receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False));return result
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3])
