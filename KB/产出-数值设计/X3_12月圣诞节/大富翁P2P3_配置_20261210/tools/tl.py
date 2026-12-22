import csv,sys,io,os
csv.field_size_limit(10**9)
TSV=os.environ.get('TSV','D:/X3Worktrees/xmas-monopoly-p2p3-20261210/gdconfig/tsv')
_cache={}
def load(t):
    if t in _cache: return _cache[t]
    p=f'{TSV}/{t}.tsv'
    with open(p,encoding='utf-8',newline='') as f:
        rows=list(csv.reader(f,delimiter='\t'))
    # find name row: first row where col0 is 'ID' or something; heuristics: header rows count until first numeric col0 after row 3
    h=0
    for i,r in enumerate(rows):
        if r and r[0].strip().lstrip('-').isdigit() and i>=3: h=i;break
    _cache[t]=(rows[:h],rows[h:])
    return _cache[t]
def names(t):
    hdr,_=load(t)
    # pick the row that looks like field names: last header row
    return hdr[-1]
def find(t,col,val):
    _,d=load(t); return [r for r in d if len(r)>col and r[col]==str(val)]
def rew(rid):
    _,d=load('Reward__Reward'); return [r for r in d if r[1]==str(rid)]
def rewstr(rid):
    return ' ; '.join(f'{r[2]}:{r[3]}x{r[5] if len(r)>5 else "?"}' for r in rew(rid))
def rewstr(rid):
    return ' ; '.join(f'{r[3]}x{r[5]}@{r[8]}' + (f'(T{r[2]},D{r[7]})' if r[2]!='1' or r[7]!='1' else '') for r in rew(rid))
