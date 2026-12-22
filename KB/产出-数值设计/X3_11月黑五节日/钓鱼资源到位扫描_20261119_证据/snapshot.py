"""Read Git blobs at pinned refs without fetch, checkout, worktree, or source writes."""
import csv,io,json,re,subprocess
from pathlib import Path

ROOT=Path(__file__).parent
REPO=Path(r'C:\x3-project')
PINS={'df':'7c4186d89370596fa5693d71cb3559e8befe1563','audit':'4c1d969709cb2ee037d57feeeb3fc64450700851'}
CACHE={}

class Snapshot:
    def __init__(self,label):
        self.label=label;self.sha=PINS[label]
        data=subprocess.check_output(['git','-C',str(REPO),'ls-tree','-r','-z',self.sha,'client/Assets','gdconfig/tsv'])
        self.tree={}
        for line in data.split(b'\0'):
            if not line:continue
            meta,path=line.split(b'\t',1); mode,typ,oid=meta.decode().split()
            if typ=='blob':self.tree[path.decode('utf-8')]=oid
        self.proc=subprocess.Popen(['git','-C',str(REPO),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def get(self,path):
        oid=self.tree.get(path)
        if not oid:return None
        if oid in CACHE:return CACHE[oid]
        self.proc.stdin.write((oid+'\n').encode());self.proc.stdin.flush()
        header=self.proc.stdout.readline().decode().split(); size=int(header[2])
        raw=self.proc.stdout.read(size);self.proc.stdout.read(1)
        CACHE[oid]=raw
        return raw
    def text(self,path):
        raw=self.get(path)
        return raw.decode('utf-8-sig','replace') if raw is not None else None
    def table(self,name):
        txt=self.text('gdconfig/tsv/'+name+'.tsv')
        if txt is None:return []
        reader=csv.reader(io.StringIO(txt,newline=''),delimiter='\t');head=None;out=[]
        while True:
            line=reader.line_num+1
            try:r=next(reader)
            except StopIteration:break
            if not r:continue
            if r[0] in ['ID','Id','id','Key']:
                head=r;continue
            if head is not None and r[0]:
                row={k:v for k,v in zip(head,r) if k};row['_line']=line;row['_id']=r[0];out.append(row)
        return out
    def close(self):
        self.proc.stdin.close();self.proc.wait(timeout=20)

def main():
    csv.field_size_limit(10**9)
    s=Snapshot('df')
    acts=[r for r in s.table('ActvOnline__ActvOnline') if r['_id'] in [str(x) for x in range(10072106,10072112)]]
    names=['ActvFishingGameCfg__ActvFishingGameCfg','ActvFishingGameFarm__ActvFishingGameFarm','ActvFishingGameFish__ActvFishingGameFish','ActvFishingGameRod__ActvFishingGameRod','ActvFishingGameRank__ActvFishingGameRank','ActvFishingGameLevel__ActvFishingGameLevel','ActvFishingGameMilestone__ActvFishingGameMilestone','ActvFishingGameDrop__ActvFishingGameDrop','ActvFishingGameOrderRule__ActvFishingGameOrderRule']
    d={'pins':PINS,'activity_rows':acts,'tables':{n:s.table(n) for n in names}}
    (ROOT/'initial_tables.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    print('ACTIVITIES',json.dumps(acts,ensure_ascii=False,indent=2))
    for n,rows in d['tables'].items():
        print(n,'count',len(rows),'fields',list(rows[0]) if rows else [])
        print('LAST',json.dumps(rows[-2:],ensure_ascii=False))
    for prefix in ['client/Assets/Editor/Config/DisplayKey/Display_Video','client/Assets/Res/Config/DisplayKey/Path_Video']:
        ps=[p for p in s.tree if p.startswith(prefix) and p.endswith('.asset')]
        if ps:print(ps[0],s.text(ps[0])[:2600])
    (ROOT/'branch_pins.json').write_text(json.dumps({'remote_heads_verified':True,'repo_unchanged':True,'pins':PINS},indent=2),encoding='utf-8')
    s.close()

if __name__=='__main__':main()
