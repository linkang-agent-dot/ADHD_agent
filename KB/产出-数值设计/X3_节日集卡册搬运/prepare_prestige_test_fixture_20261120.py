"""PRIVATE test-only fixture: synthetic 1h/2h speed rewards, never a proposed live budget."""
import csv
import io
import json
import os
from pathlib import Path
import shutil
import sys
root=Path(r'D:\X3PrestigeRuntime_20261120');src=Path(r'C:\x3-project\gdconfig\tsv');wt=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
dest=root/'fixture-tsv';assert not dest.exists()
shutil.copytree(src,dest)
def parse(path):
    text=path.read_text(encoding='utf-8');reader=csv.reader(io.StringIO(text),delimiter='\t');heads=[];ends=[]
    for _ in range(6):heads.append(next(reader));ends.append(reader.line_num-1)
    return text.splitlines(),heads,ends
def load(name):
    rows=list(csv.reader(io.StringIO((dest/name).read_text(encoding='utf-8')),delimiter='\t'))
    return rows[:6],[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
headers,rewards=load('Reward__Reward.tsv')
gid=max(int(r['RewardID']) for r in rewards)+1
rowid=max(int(next(iter(r.values()))) for r in rewards)+1
assert gid+1<2147483647
template=next(r for r in rewards if r['ItemType']=='1' and r['ItemID']=='11004' and r['DropType']=='1' and r['DropPara']=='10000' and r['MaxNum']=='')
new=[]
for i in range(2):
    row=dict(template);row[headers[5][0]]=str(rowid+i);row.update(RewardID=str(gid+i),ItemID='11004',MinNum=str(i+1),MaxNum='',DropType='1',DropPara='10000')
    stream=io.StringIO();csv.writer(stream,delimiter='\t',lineterminator='\n').writerow([row.get(k,'') for k in headers[5]]);new.append(stream.getvalue())
rewardfile=dest/'Reward__Reward.tsv';rewardfile.write_bytes(rewardfile.read_bytes().rstrip(b'\r\n')+b'\n'+''.join(new).encode())
bookgroups=None
for name,fields,defaults in [('CardGallaryBook__CardGallaryBook.tsv',['PrestigeOpen','PrestigeMaxRounds','PrestigeBookRewards'],['0','3','[]']),('CardGallaryGroup__CardGallaryGroup.tsv',['RewardsFollowExtra'],['[]'])]:
    lines,heads,ends=parse(dest/name);_,sh,_=parse(wt/'gdconfig/tsv'/name)
    assert not any(f in heads[5] for f in fields)
    for i,end in enumerate(ends):lines[end]+='\t'+'\t'.join(sh[i][sh[5].index(f)] for f in fields)
    for i in range(ends[-1]+1,len(lines)):
        if lines[i].strip():lines[i]+='\t'+'\t'.join(defaults)
    headers2=heads[5]+fields
    if name.startswith('CardGallaryBook'):
        for i in range(ends[-1]+1,len(lines)):
            cells=lines[i].split('\t')
            if cells[0]=='1081002':
                bookgroups=json.loads(cells[headers2.index('GroupID')]);cells[headers2.index('PrestigeOpen')]='1';cells[headers2.index('PrestigeBookRewards')]=json.dumps([gid,gid+1],separators=(',',':'));lines[i]='\t'.join(cells)
    else:
        assert bookgroups
        for i in range(ends[-1]+1,len(lines)):
            cells=lines[i].split('\t')
            if cells[0] and int(cells[0]) in bookgroups:
                cells[headers2.index('RewardsFollow')]=str(gid);cells[headers2.index('RewardsFollowExtra')]='['+str(gid+1)+']';lines[i]='\t'.join(cells)
    (dest/name).write_bytes(('\n'.join(lines)+'\n').encode())
manifest={'test_only':True,'book':1081002,'rounds':3,'synthetic_reward_gids':[gid,gid+1],'item':11004,'page_and_book_amounts':[1,2],'groups':bookgroups,'formal_numbers_approved':False}
(root/'fixture-plan.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
tool=wt/'gdconfig/Tools/table_exporter';os.chdir(tool);os.environ['X3_CLIENT_ROOT']=str(wt/'client');sys.path.insert(0,str(tool))
import ExportTable
import Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(root/'fixture-CfgProtoTextEx.cs');Const.OUTPUT_DEPEND_RES_FILE_PATH=str(root/'fixture-tableResInfo.txt')
ExportTable.export_tables(str(root/'fixture-export'),str(dest),[])
print('TEST ONLY fixture export completed; synthetic GIDs:',gid,gid+1)
