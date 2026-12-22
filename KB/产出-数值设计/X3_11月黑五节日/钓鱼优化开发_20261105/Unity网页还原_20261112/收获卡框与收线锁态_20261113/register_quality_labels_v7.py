from pathlib import Path
import uuid,re,json,shutil,hashlib
case=Path(__file__).parent;wt=Path('E:/x3p-wt-fishing-review-fixes-20261113');media=case/'quality-label-media'
choices={'Green':'FishingAtlas_frame_quality_normal_green.png','Blue':'FishingAtlas_frame_quality_normal_bbox_candidate2.png','Purple':'FishingAtlas_frame_quality_rare.png','Orange':'FishingAtlas_frame_quality_legendary_orange.png'}
meta_template=Path('C:/x3-project/client/Assets/Res/UI/Spirits/CommonNew/img_bm_anniu_jianding_2.png.meta').read_text(encoding='utf-8')
display=wt/'client/Assets/Editor/Config/DisplayKey/Display_FishingGame.asset';path=wt/'client/Assets/Res/Config/DisplayKey/Path_FishingGame.asset';code=wt/'client/Assets/Scripts/Config/DisplayKeyConfig.cs';table=wt/'client/Assets/Editor/Config/tableResInfo.txt'
ds=display.read_text(encoding='utf-8');ps=path.read_text(encoding='utf-8');cs=code.read_text(encoding='utf-8');ts=table.read_text(encoding='utf-8').splitlines();receipt=[]
for color,srcname in choices.items():
 key='FishingGame_AtlasQuality'+color+'20261113';dk='DK_'+key;src=media/srcname;assert src.is_file();rel='client/Assets/Res/UI/Spirits/FishingHarvest20261112/'+key+'.png';dst=wt/rel;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();shutil.copy2(src,dst)
 guid=uuid.uuid4().hex;meta=re.sub(r'(?m)^guid: [0-9a-f]+$','guid: '+guid,meta_template,count=1);Path(str(dst)+'.meta').write_text(meta,encoding='utf-8',newline='')
 assert '  - key: '+key+'\n'not in ds
 ds+='  - key: '+key+'\n    type: FishingGame\n    desc: GRFal fishing atlas quality label '+color+' 20261113\n    guid: '+guid+'\n    exportCode: 1\n'
 assert dk not in ps
 ps=ps.replace('    values:\n','    - '+dk+'\n    values:\n',1)+'    - key: '+dk+'\n      objPath: '+rel.removeprefix('client/')+'\n'
 cs=cs.replace('    public class DisplayKeyConfig\n    {','    public class DisplayKeyConfig\n    {\n        public const string '+dk+' = "'+dk+'";',1)
 assert dk not in ts;ts.append(dk)
 receipt.append({'quality':color,'dk':dk,'path':rel,'guid':guid,'source':str(src),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
for p,v in [(display,ds),(path,ps),(code,cs),(table,'\n'.join(sorted(ts))+'\n')]:p.write_text(v,encoding='utf-8',newline='')
(case/'quality-label-registration.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('Registered4 quality labels with source/meta/Display/Path/tableRes/const')
