import csv,sys,subprocess,io
def load(table, ref='origin/dev_festival'):
    raw=subprocess.run(['git','-C','C:/x3-project','show',f'{ref}:gdconfig/tsv/{table}.tsv'],capture_output=True).stdout
    try: txt=raw.decode('utf-8')
    except: txt=raw.decode('gbk',errors='replace')
    rows=list(csv.reader(io.StringIO(txt),delimiter='\t'))
    # find header row: row where first cell looks like an english name e.g. 'ID' or 'Id'
    hi=None
    for i,r in enumerate(rows[:12]):
        if r and r[0] and r[0].isascii() and r[0][0].isalpha() and r[0] not in ('cs','c','s','int','string') and len([x for x in r if x.isidentifier()])>len(r)*0.5:
            hi=i;break
    return rows,hi
if __name__=='__main__':
    t=sys.argv[1]; keys=sys.argv[2:]
    rows,hi=load(t)
    h=rows[hi]
    print('header idx',hi)
    for r in rows[hi+1:]:
        if r and r[0] in keys:
            print('-----',r[0])
            for k,v in zip(h,r):
                if v!='': print(f'  {k}={v[:200]}')
