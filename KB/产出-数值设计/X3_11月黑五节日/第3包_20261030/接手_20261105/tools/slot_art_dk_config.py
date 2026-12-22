"""Five authorized DK cells; preserve every other byte and keep resources with ed."""
from pathlib import Path
import csv,io,json,hashlib,subprocess,sys,datetime
R=Path(__file__).resolve().parents[1];O=R/'图标背景DK_2120';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='f005f073b23d3ca072503f3a48b070d2a89648e7'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105'
assert git('rev-parse','HEAD').decode().strip()==BASE
changes={
 'gdconfig/tsv/Item__Item.tsv':[
 ('3791001','DK_Icon','DK_icon_global_luckycoin','DK_icon_global_bf_celeste_slotcoin'),
 ('3791002','DK_Icon','DK_icon_global_bf_medal','DK_icon_global_bf_celeste_medal'),
 ('3791003','DK_Icon','DK_icon_item_growthbox_select','DK_icon_item_bf_celeste_medalbox'),
 ('3791004','DK_Icon','DK_icon_global_luckycoin','DK_icon_global_bf_celeste_winecoupon')],
 'gdconfig/tsv/ActvOnline__ActvOnline.tsv':[
 ('103791','ActvImg','DK_img_Activity_halloween_marble_bg','DK_img_Activity_slot_bg_celeste')]
}
pending=[];records=[]
for path,edits in changes.items():
 raw=git('show',BASE+':'+path);assert (W/path).read_bytes()==raw
 lines=raw.decode('utf-8-sig').splitlines(keepends=True);reader=csv.reader(lines,delimiter='\t');rows=[];physical=[];last=0
 for row in reader:
  rows.append(row);physical.append(''.join(lines[last:reader.line_num]));last=reader.line_num
 h=rows[5];assert len(h)==len(set(x for x in h if x))+h.count('')
 expected=[x.copy() for x in rows]
 for ident,field,old,new in edits:
  ci=h.index(field);matches=[i for i,row in enumerate(rows[6:],6) if row and row[0]==ident];assert len(matches)==1
  ri=matches[0];assert rows[ri][ci]==old
  needle='\t'+old+'\t';assert physical[ri].count(needle)==1
  physical[ri]=physical[ri].replace(needle,'\t'+new+'\t',1);expected[ri][ci]=new
  records.append({'table':path,'id':ident,'field':field,'column_zero_based':ci,'column_one_based':ci+1,'old':old,'new':new,'schema_header':[row[ci] for row in rows[:6]]})
 result=(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(physical).encode('utf-8')
 assert list(csv.reader(io.StringIO(result.decode('utf-8-sig')),delimiter='\t'))==expected
 assert result.count(b'\r\n')==raw.count(b'\r\n')
 pending.append((path,raw,result))

# Upstream usage -> Item resource field -> Display/Path registrations.
def table(path):
 a=list(csv.reader(io.StringIO(git('show',BASE+':'+path).decode('utf-8-sig')),delimiter='\t'))
 return [dict(zip(a[5],r)) for r in a[6:] if r and r[0]]
reward=table('gdconfig/tsv/Reward__Reward.tsv')
usage={ident:[r for r in reward if r.get('ItemID')==ident] for ident in ['3791001','3791002','3791003','3791004']}
assert all(usage.values())
resource_paths=git('ls-tree','-r','--name-only',BASE,'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey').decode().splitlines()
texts={p:git('show',BASE+':'+p).decode('utf-8-sig') for p in resource_paths if p.endswith('.asset') and any(Path(p).name.startswith(x) for x in ['Display_','Path_'])}
registration={x['new']:[p for p,text in texts.items() if ('- key: '+x['new']+'\n') in text or ('- key: '+x['new'].removeprefix('DK_')+'\n') in text] for x in records}
receipt={'checked_at':datetime.datetime.now().astimezone().isoformat(),'parent':BASE,'branch':git('branch','--show-current').decode().strip(),'changes':records,'upstream_Reward_usage':usage,'new_DK_registered_in_base':registration,'resource_owner':'Claude linkang-ed；资源须与基座配置配套合入和同批交付，不能单独发布','untouched_Item_fields':['DK_MiniIcon','DK_Prefab','DK_Background'],'untouched_AO_fields':['ActvIcon','DK_Video','LoginPanelImg','LoginChestImg'],'files':{p:{'before_sha256':hashlib.sha256(b).hexdigest(),'after_sha256':hashlib.sha256(n).hexdigest()} for p,b,n in pending},'applied':'--apply' in sys.argv}
if '--apply' in sys.argv:
 assert not git('status','--porcelain'),'WT must be clean before applying'
 for p,b,n in pending:(W/p).write_bytes(n)
 (O/'五单元格修改与引用证据.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
else:(O/'修改前计划.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied':receipt['applied'],'changes':records,'base_registration':registration},ensure_ascii=False))
