"""校验定稿原图、同族导入参数、DK双向映射、图集及仅目标道具换图。"""
from pathlib import Path
import csv, hashlib, io, json, re, subprocess
from PIL import Image

ROOT=Path(r'C:\x3p-wt-memorial-chest-art-20261111')
HERE=Path(__file__).resolve().parent
DK='DK_icon_memorial_card_choice_chest'
OBJ='Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png'
def baseline(path):
    return subprocess.check_output(['git','-C',str(ROOT),'show','HEAD:'+path]).decode('utf-8-sig')
def current(path):
    return (ROOT/path).read_text(encoding='utf-8-sig')
source=HERE/'美术/纪念卡自选宝箱_20261111/FINAL_用户定稿/icon_item_memorial_card_choice_chest_256.png'
image=ROOT/'client'/OBJ
assert image.read_bytes()==source.read_bytes()
im=Image.open(image)
assert im.size==(256,256) and im.mode=='RGBA' and im.getextrema()[3][0]==0
meta=Path(str(image)+'.meta').read_text(encoding='utf-8')
guid=re.search(r'^guid: (\w+)',meta,re.M).group(1)
template=(image.parent/'icon_Chest_4.png.meta').read_text(encoding='utf-8')
normalize=lambda text:re.sub(r'(guid:|spriteID:) [0-9a-f]{32}',r'\1 <new>',text)
assert normalize(meta)==normalize(template)
assert subprocess.run(['git','-C',str(ROOT),'grep','-l','-F',guid,'HEAD','--','*.meta'],capture_output=True).returncode==1
dp='client/Assets/Editor/Config/DisplayKey/Display_Chest&Key.asset'
newblock=f'  - key: {DK[3:]}\n    type: Chest&Key\n    desc: \n    guid: {guid}\n    exportCode: 0\n'
assert current(dp).count(newblock)==1
assert current(dp).replace(newblock,'').rstrip()==baseline(dp).rstrip()
pp='client/Assets/Res/Config/DisplayKey/Path_Chest&Key.asset'
keyline=f'    - {DK}\n'
valueblock=f'    - key: {DK}\n      objPath: {OBJ}\n'
assert current(pp).count(keyline)==1 and current(pp).count(valueblock)==1
assert current(pp).replace(keyline,'').replace(valueblock,'')==baseline(pp)
keysection=current(pp).split('    keys:\n')[1].split('    values:\n')[0]
keys=re.findall(r'^    - (.+)$',keysection,re.M)
values=re.findall(r'^    - key: (.+)$',current(pp),re.M)
assert keys==values and keys==sorted(keys,key=str.lower)
atlas='client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P6.spriteatlas'
added=json.loads((HERE/'美术_spriteatlas_插入项_20261111.json').read_text(encoding='utf-8'))
clean=current(atlas)
for entry in added:
    line=entry['insert']+'\n'
    assert clean.count(line)==1
    clean=clean.replace(line,'')
assert clean==baseline(atlas)
item='gdconfig/tsv/Item__Item.tsv'
before=list(csv.reader(io.StringIO(baseline(item)),delimiter='\t'))
after=list(csv.reader(io.StringIO(current(item)),delimiter='\t'))
assert len(before)==len(after)
header=next(row for row in before if row and row[0]=='ID')
column=header.index('DK_Icon')
changes=[]
for old,new in zip(before,after):
    if old!=new:
        assert old[0]==new[0]=='180200' and old[column]=='DK_icon_Chest_4' and new[column]==DK
        newcopy=new.copy();newcopy[column]=old[column]
        assert newcopy==old
        changes.append('180200.DK_Icon')
assert changes==['180200.DK_Icon']
result={'passed':True,'worktree':str(ROOT),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'dk':DK,'guid':guid,'image_size':im.size,'image_mode':im.mode,'alpha_bbox':im.getchannel('A').getbbox(),'pixel_identical_to_approved_source':True,'same_family_import_settings':True,'all_old_dk_entries_preserved':True,'path_keys_values_parallel_and_sorted':True,'atlas_added_entries':len(added),'only_config_change':changes,'art_spec_tool_bbox_ratio_warning':'主体轮廓241x253不是画布比例错误；保留已定稿256x256原图。','unity_runtime_tested':False}
(HERE/'美术_链路验证_20261111.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
