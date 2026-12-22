"""在已通过row_sync的df工作区补四期白名单、复用!5444原始资源与GUID。"""
from pathlib import Path
import csv,hashlib,io,json,os,subprocess

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
ART='bb296a052b0a49a892cdf394df1ed72406cff10e'
DK='DK_icon_memorial_card_choice_chest'
EXTRA=set(map(str,list(range(3791101,3791107))+[3791201,3791202]))
def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args])
assert git('branch','--show-current').decode().strip()=='feature/daily-recharge-slot-whitelist-df-20261112'
base=git('rev-parse','HEAD').decode().strip()
assert base=='892730d087aa2f88c06da8e631cf0bbef1e44673'
def table(name):
    path=ROOT/'gdconfig/tsv'/name
    raw=path.read_bytes()
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    header=next(row for row in rows if row and row[0]=='ID')
    return path,raw,header,{r[0]:dict(zip(header,r)) for r in rows if r and r[0].isdigit()}
def cells(path,raw,header,edits):
    lines=raw.splitlines(keepends=True);seen=set()
    for index,line in enumerate(lines):
        body=line.rstrip(b'\r\n');fields=body.split(b'\t')
        key=fields[0].decode('utf-8-sig')
        if key in edits:
            for field,value in edits[key].items():
                fields[header.index(field)]=value.encode('utf-8')
            lines[index]=b'\t'.join(fields)+line[len(body):];seen.add(key)
    assert seen==set(edits)
    path.write_bytes(b''.join(lines))
path,raw,header,ao=table('ActvOnline__ActvOnline.tsv')
field='RechargePointPackWhitelist'
main=ao['100652'][field];packs=set(main.split('|'))
assert len(packs)==234 and EXTRA<=packs
for key in map(str,range(100653,100657)):
    old=set(ao[key][field].split('|'))
    assert len(old)==226 and packs-old==EXTRA and not old-packs
for key in ('103911','103912'):
    assert set(ao[key][field].split('|'))==packs
cells(path,raw,header,{str(i):{field:main} for i in range(100653,100657)})
path,raw,header,item=table('Item__Item.tsv')
assert item['180200']['DK_Icon']=='DK_icon_Chest_4'
cells(path,raw,header,{'180200':{'DK_Icon':DK}})
objdir='Assets/Res/UI/Spirits/ItemIcons'
obj=ROOT/'client'/objdir/'icon_memorial_card_choice_chest.png'
assert not obj.exists() and not Path(str(obj)+'.meta').exists()
src=HERE.parent/'美术/纪念卡自选宝箱_20261111/FINAL_用户定稿/icon_item_memorial_card_choice_chest_256.png'
png=src.read_bytes()
assert hashlib.sha256(png).hexdigest()=='b791f02b4532619a9b850d5537be51e15b93128fbdb634b6661d3a46a02de706'
obj.write_bytes(png)
Path(str(obj)+'.meta').write_bytes(git('show',ART+':client/'+objdir+'/icon_memorial_card_choice_chest.png.meta'))
env=os.environ.copy();env['PYTHONUTF8']='1'
subprocess.run(['python',r'C:\ADHD_agent\KB\方法论\tools\x3_dk_register.py','--repo',str(ROOT),'--ns','Chest&Key','--objdir',objdir,'--add',DK+'='+str(obj),'--anchor',DK+'=DK_icon_key_4'],env=env,check=True)
atlas=ROOT/'client'/objdir/'AtlasItmeIcons_P6.spriteatlas'
spec=HERE.parent/'美术_spriteatlas_插入项_20261111.json'
subprocess.run(['python',r'C:\ADHD_agent\KB\方法论\tools\x3_spriteatlas_insert.py',str(atlas),str(atlas),str(spec)],env=env,check=True)
result={'target_base':base,'source_config':'225630ebb9c1e6a2cec1d9e73481fa1ddc8cbabf','source_art':ART,'compass_whitelist_rows':list(range(100653,100657)),'packs_added_per_row':sorted(map(int,EXTRA)),'whitelist_count_after':234,'dk':DK,'runtime_tested':False}
(HERE/'apply_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
