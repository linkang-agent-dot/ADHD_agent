"""Private local fixture: preserve main TSV values, add only approved Prestige fields/rewards/text."""
import csv,hashlib,io,json,os,shutil,subprocess,sys
from pathlib import Path
root=Path(__file__).parent
wt=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
main=Path(r'C:\x3-project')
assert subprocess.check_output(['git','-C',str(wt),'rev-parse','HEAD']).decode().strip()=='2e99c69f7f71b89e23a44f5a667db2839e0c458d'
dest=root/'fixture-tsv'
assert not dest.exists()
shutil.copytree(main/'gdconfig/tsv',dest)
def table(path):
    text=path.read_text(encoding='utf-8-sig'); reader=csv.reader(io.StringIO(text),delimiter='\t')
    headers=[];ends=[]
    for _ in range(6):headers.append(next(reader));ends.append(reader.line_num-1)
    rows=[dict(zip(headers[5],r)) for r in reader if r and r[0]]
    return text.splitlines(),headers,ends,rows
def patch(name,extra,defaults,ids,fields):
    p=dest/name;lines,heads,ends,rows=table(p)
    _,wh,_,wrows=table(wt/'gdconfig/tsv'/name)
    byid={r[wh[5][0]]:r for r in wrows}
    missing=[f for f in extra if f not in heads[5]]
    for i,end in enumerate(ends):lines[end]+='\t'+'\t'.join(wh[i][wh[5].index(f)] for f in missing) if missing else ''
    header=heads[5]+missing
    for i in range(ends[-1]+1,len(lines)):
        if not lines[i].strip():continue
        cells=lines[i].split('\t');cells+= [defaults[f] for f in missing]
        if cells[0] in ids:
            for field in fields:cells[header.index(field)]=byid[cells[0]][field]
            if name.startswith('CardGallaryBook'):cells[header.index('PrestigeOpen')]='1'
        lines[i]='\t'.join(cells)
    p.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='')
    return byid
bookrows=patch('CardGallaryBook__CardGallaryBook.tsv',['PrestigeOpen','PrestigeMaxRounds','PrestigeBookRewards'],{'PrestigeOpen':'0','PrestigeMaxRounds':'3','PrestigeBookRewards':'[]'},{'1081002'},['PrestigeOpen','PrestigeMaxRounds','PrestigeBookRewards'])
groups={str(x) for x in json.loads(bookrows['1081002']['GroupID'])}
patch('CardGallaryGroup__CardGallaryGroup.tsv',['RewardsFollowExtra'],{'RewardsFollowExtra':'[]'},groups,['RewardsFollow','RewardsFollowExtra'])
reward=dest/'Reward__Reward.tsv'
_,rh,_,rrows=table(reward);_,wh,_,wrows=table(wt/'gdconfig/tsv/Reward__Reward.tsv')
assert rh[5]==wh[5]
existing={r[rh[5][0]]:r for r in rrows};add=[]
for row in wrows:
    if 98600100<=int(row[wh[5][0]])<=98600110:
        key=row[rh[5][0]]
        if key in existing:assert existing[key]==row,key
        else:add.append([row.get(f,'') for f in rh[5]])
buf=io.StringIO();csv.writer(buf,delimiter='\t',lineterminator='\n').writerows(add)
reward.write_bytes(reward.read_bytes().rstrip(b'\r\n')+b'\n'+buf.getvalue().encode())
textfile=dest/'i18n/Text__Text.tsv'
wtext=wt/'gdconfig/tsv/i18n/Text__Text.tsv'
feature=[r for r in csv.reader(io.StringIO(wtext.read_text(encoding='utf-8')),delimiter='\t') if r and r[0].startswith('TXT_CardBook_Prestige_')]
assert len(feature)==4
original=textfile.read_text(encoding='utf-8')
assert not any(r[0] in original for r in feature),'Use new fixture adapter for already-present keys'
buf=io.StringIO();csv.writer(buf,delimiter='\t',lineterminator='\n').writerows(feature)
textfile.write_bytes(textfile.read_bytes().rstrip(b'\r\n')+b'\n'+buf.getvalue().encode())
receipt={'test_only':True,'source_commit':'2e99c69f7f71b89e23a44f5a667db2839e0c458d','book':1081002,'rounds':3,'temporary_switch':1,'formal_switch':0,'page_gids':list(range(826182,826188)),'book_gids':[826188,826188],'groups':sorted(groups),'surplus':'consume one each; retain Num-1 and vouchers','synthetic_rewards':False,'new_reward_rows':len(add)}
(root/'fixture-plan.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
tool=wt/'gdconfig/Tools/table_exporter';os.chdir(tool);os.environ['X3_CLIENT_ROOT']=str(wt/'client');sys.path.insert(0,str(tool))
import ExportTable,Const
Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(root/'fixture-CfgProtoTextEx.cs')
Const.OUTPUT_DEPEND_RES_FILE_PATH=str(root/'fixture-tableResInfo.txt')
ExportTable.export_tables(str(root/'fixture-export'),str(dest),[])
print('PRIVATE OFFICIAL-REWARD FIXTURE EXPORT COMPLETE; switch1 local only; no WT/main writes.')
