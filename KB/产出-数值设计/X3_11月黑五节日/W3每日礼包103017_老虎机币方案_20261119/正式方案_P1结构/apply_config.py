"""Apply the approved P1-shaped W3 slot bundle in the isolated df worktree."""
from pathlib import Path
import subprocess,csv,io,json
P=Path(__file__).parent
W=Path(r'D:\X3Worktrees\w3-daily-slot-df-20261119')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a]).decode('utf-8-sig')
def parse(b):
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
 h=next(r for r in rs if r and r[0].lower()=='id')
 return h,[r for r in rs if r and r[0].isdigit()]
def load(name):
 p=W/'gdconfig/tsv'/f'{name}.tsv';b=p.read_bytes();h,rows=parse(b)
 return p,b,h,rows
def replace_rows(name,newrows):
 p,b,h,rows=load(name);lines=b.splitlines(keepends=True);count=0
 for i,line in enumerate(lines):
  cells=line.rstrip(b'\r\n').split(b'\t');key=cells[0].decode('utf-8-sig')
  if key not in newrows:continue
  end=line[len(line.rstrip(b'\r\n')):]
  lines[i]='\t'.join(newrows[key]).encode('utf-8')+end;count+=1
 assert count==len(newrows);p.write_bytes(b''.join(lines))
assert git('branch','--show-current').strip()=='feature/w3-daily-slots-df-20261119'
assert not git('status','--porcelain').strip()
base=git('rev-parse','HEAD').strip()
p,b,h,rows=load('Reward__Reward');ri=h.index('RewardID')
assert not any(r[0] in {str(n) for n in range(10301701,10301706)} or r[ri] in {'10301701','10301702'} for r in rows)
source=[r for r in rows if r[ri]=='40528'];assert len(source)==4
byitem={r[h.index('ItemID')]:r for r in source};assert set(byitem)=={'1057','1242','1002','2022'}
new=[]
for i,(olditem,item,qty,note) in enumerate([('1057','1057','10','航海罗盘'),('1242','3791001','25','星璃老虎机币'),('1002','1002','2500','钻石'),('2022','2022','25','100 VIP点数')],1):
 row=byitem[olditem].copy();row[0]=str(10301700+i);row[ri]='10301701';row[h.index('ItemID')]=item;row[4]=note;row[h.index('MinNum')]=qty;row[h.index('DisplayOrder')]=str(i);row[11]='26黑五节-每日礼包(P3)-老虎机-日包'
 assert row[h.index('ItemType')]=='1' and row[h.index('DropPara')]=='10000'
 new.append(row)
sourcefinal=[r for r in rows if r[ri]=='40628'];assert len(sourcefinal)==1 and sourcefinal[0][h.index('ItemID')]=='1242'
row=sourcefinal[0].copy();row[0]='10301705';row[ri]='10301702';row[h.index('ItemID')]='3791001';row[4]='星璃老虎机币';row[h.index('MinNum')]='125';row[h.index('DisplayOrder')]='1';row[11]='26黑五节-每日礼包(P3)-老虎机-买齐大奖';new.append(row)
assert b.endswith(b'\n');p.write_bytes(b+b'\n'.join('\t'.join(r).encode('utf-8') for r in new)+b'\n')

p,b,h,rows=load('Pack__Pack');updates={}
for day,pid in enumerate(range(800060,800065),1):
 matches=[r for r in rows if r[0]==str(pid)];assert len(matches)==1
 r=matches[0].copy();assert r[h.index('Content')]=='40530' and r[h.index('Price')]=='105' and r[h.index('BuyCount')]=='1'
 r[h.index('Content')]='10301701';r[2]=f'26黑五节-每日礼包(P3)-老虎机-第{day}日';r[h.index('Name')]='黑五老虎机每日礼包';r[h.index('Tag')]='2300%';updates[r[0]]=r
assert next(r for r in rows if r[0]=='800050')[h.index('Tag')]=='2300%'
replace_rows('Pack__Pack',updates)
p,b,h,rows=load('ActvPack__ActvPack');r=next(r for r in rows if r[0]=='3013').copy();assert r[h.index('FinalReward')]=='40630';r[h.index('FinalReward')]='10301702';replace_rows('ActvPack__ActvPack',{'3013':r})
p,b,h,rows=load('ActvOnline__ActvOnline');r=next(r for r in rows if r[0]=='103017').copy();p1=next(r for r in rows if r[0]=='103015')
assert r[h.index('ContentID')]=='3013' and r[h.index('ActvImg')]=='DK_img_Activity_bf_daily_hero_bg_1'
r[1]='26黑五节-每日礼包(P3)-老虎机(同P1结构;11-30开期)';r[h.index('ActvImg')]=p1[h.index('ActvImg')];replace_rows('ActvOnline__ActvOnline',{'103017':r})

# Existing packed row contains only AO103017 plus these five Pack.Name aliases.
# Retain the AO name verbatim; split the five pack names and translate all 16 active languages.
path=W/'gdconfig/tsv/i18n/Text__Text.tsv';b=path.read_bytes();lines=b.splitlines(keepends=True)
keys={f'TXT_Pack_Name_{n}' for n in range(800060,800065)};hit=0
translations=['黑五老虎机每日礼包','Black Friday Slots Daily Pack','Paquete diario de tragamonedas del Black Friday','Pack quotidien de machines à sous du Black Friday','Paket Harian Slot Black Friday','Tägliches Black-Friday-Slotpaket','블랙 프라이데이 슬롯 일일 패키지','黑五老虎機每日禮包','Ежедневный набор слотов Чёрной пятницы',"Щоденний набір слотів Чорної п'ятниці",'ブラックフライデースロットデイリーパック','Pacchetto giornaliero slot del Black Friday','Dzienny pakiet automatów Black Friday','Pacote diário de caça-níqueis da Black Friday','Kara Cuma Günlük Slot Paketi','แพ็กรายวันแบล็กฟรายเดย์สล็อต']
for i,line in enumerate(lines):
 cells=line.rstrip(b'\r\n').decode('utf-8').split('\t');aliases=cells[0].split('|')
 if not (set(aliases)&keys):continue
 assert set(aliases)&keys==keys and len(cells)==28
 remaining=[k for k in aliases if k not in keys];assert remaining==['TXT_ActvOnline_ActvName_103017']
 old=cells.copy();old[0]='|'.join(remaining)
 fresh=cells.copy();fresh[0]='|'.join(f'TXT_Pack_Name_{n}' for n in range(800060,800065));fresh[1]='AI';fresh[3:19]=translations
 end=line[len(line.rstrip(b'\r\n')):]
 lines[i]='\t'.join(old).encode('utf-8')+end+'\t'.join(fresh).encode('utf-8')+end;hit+=1
assert hit==1;path.write_bytes(b''.join(lines))
manifest={'base':base,'approved':'leader11-19 15:05, supersedes earlier W3 interpretations','daily_group':'10301701','daily_seq':[10301701,10301702,10301703,10301704],'final_group':'10301702','final_seq':10301705,'daily':{'1057':10,'3791001':25,'1002':2500,'2022':25},'final':{'3791001':125},'pack_ids':list(range(800060,800065)),'old_groups_untouched':['40528','40628','40530','40630'],'tag':'2300%','ao_background':r[h.index('ActvImg')],'name':'黑五老虎机每日礼包','i18n_keys':sorted(keys),'translations16':translations}
(P/'change_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False))
