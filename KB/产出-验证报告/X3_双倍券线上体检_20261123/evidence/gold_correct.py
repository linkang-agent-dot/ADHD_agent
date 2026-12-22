from common import *
import collections,itertools
raw=json.loads((ROOT/'retry_gold_before_first.json').read_text(encoding='utf-8'));ties=json.loads((ROOT/'retry_gold_latest_all_ties.json').read_text(encoding='utf-8'))['rows'];groups=collections.defaultdict(list)
for x in ties:groups[(x['server_id'],x['user_id'],x['day'])].append(x)
fixed=[];changed=[];ambiguous=[]
for g in raw['rows']:
 rows=groups[(g['server_id'],g['user_id'],g['attempt'][:10])];unique={ (r['event_id'],r['change_type'],r['change_count'],r['balance']):r for r in rows};rows=list(unique.values());ends=set()
 edges=[(r['balance']-r['change_count'] if r['change_type']=='1' else r['balance']+r['change_count'],r['balance']) for r in rows]
 if 0<len(edges)<=7:
  for seq in itertools.permutations(edges):
   if all(seq[i][1]==seq[i+1][0] for i in range(len(seq)-1)):ends.add(seq[-1][1])
 balance=next(iter(ends)) if len(ends)==1 else None
 n={**g,'gold_balance':balance,'initial_arbitrary_balance':g['gold_balance'],'same_time_rows':len(rows),'method':'unique_terminal_balance_of_all_latest_millisecond_edges' if balance is not None else 'no_prior_record' if not rows else 'ambiguous_balance_chain'};fixed.append(n)
 if balance!=g['gold_balance']:changed.append(n)
 if rows and balance is None:ambiguous.append(n)
save('retry_gold_before_first_corrected',{**raw,'method':'同一最后毫秒取所有变动，before=balance±change_count，穷举连续余额链；唯一终点才认余额。原max_by结果不用于结论。','rows':fixed});save('gold_tie_corrections',{'changed':changed,'ambiguous':ambiguous});print('corrected',len(changed),'ambiguous',len(ambiguous),flush=True)
p=ROOT/'analyze.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("read('retry_gold_before_first')['rows']","read('retry_gold_before_first_corrected')['rows']");p.write_text(s,encoding='utf-8')
