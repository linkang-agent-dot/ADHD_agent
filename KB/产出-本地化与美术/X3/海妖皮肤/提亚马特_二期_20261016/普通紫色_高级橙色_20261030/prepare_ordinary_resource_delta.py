"""Offline ordinary-video resource delta. Does not write a repository or live data."""
from pathlib import Path
import csv,hashlib,json,re,shutil,uuid,subprocess
p=Path(__file__).resolve().parent
bundle=p/'普通视频资源增量_候选';assert not bundle.exists();bundle.mkdir()
main=Path(r'C:\x3-project');donor=Path(r'C:\x3p-wt-bf-week3-gifts-20261030')
source=p/'普通待机_v1'/'siren_tiamat_ordinary_epic_idle_v1_noaudio.mp4'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='cc3536d24f641afc1c03ebb104698c8a637e863fa32c26d18bf6b13de260fff5'
rows=list(csv.reader((donor/'gdconfig/tsv/Mecha__MechaSkin.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
header=next(r for r in rows if r and r[0]=='ID' and 'DK_SirenVideo' in r)
row=next(r for r in rows if r and r[0]=='40020204');row+=['']*(len(header)-len(row));values=dict(zip(header,row))
assert values['Quality']=='3' and values['DK_SirenVideo']=='DK_video_siren_gold_tiamat_coronation_1'
assert not values['DK_Model'] and not values['DK_BeastVideo'] and not values['DK_SirenActivateVideo']
key='video_siren_tiamat_ordinary_epic_idle';dk='DK_'+key
display=main/'client/Assets/Editor/Config/DisplayKey/Display_Video.asset';paths=main/'client/Assets/Res/Config/DisplayKey/Path_Video.asset'
assert key not in display.read_text(encoding='utf-8-sig') and dk not in paths.read_text(encoding='utf-8-sig')
target=bundle/(key+'.mp4');shutil.copy2(source,target)
template=main/'client/Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_1.mp4.meta'
guid=uuid.uuid4().hex;meta=template.read_text(encoding='utf-8-sig');meta=re.sub(r'(?m)^guid: [a-f0-9]{32}$','guid: '+guid,meta);meta=meta.replace('  importAudio: 1','  importAudio: 0');target.with_suffix('.mp4.meta').write_text(meta,encoding='utf-8')
rel='Assets/Res/Video/VideoRes/'+target.name
(bundle/'Display_Video.entry.yaml').write_text('  - key: '+key+'\n    type: Video\n    desc: 海妖普通紫色独立待机\n    guid: '+guid+'\n    exportCode: 0\n',encoding='utf-8')
plan={'status':'OFFLINE_CANDIDATE_NOT_APPLIED','goal':'普通版独立人形待机资源，保持紫色与无行军特效分工','source_video':str(source),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'target_relative_path':rel,'guid':guid,'display_key':key,'path_key':dk,'path_mapping':{'key':dk,'objPath':rel},'row_change':{'table':'MechaSkin','id':40020204,'field':'DK_SirenVideo','expected_old':values['DK_SirenVideo'],'new':dk},'existing_ordinary_row':values,'required_checks':['合并时核当前源行旧值和最新分支','Display/Path keys与values逐下标成对','官方全量导表tableResInfo资源白名单','客户端/服务端bytes一致','真实窗口全幅与原生4:5视频适配，不直接假设default ScaleAndCrop合适'],'not_changed':['普通/高级品质3/4','Item框3/4','主仓及任意TSV/DK/live','高级视频','头像/图标'],'runtime_acceptance':False}
(bundle/'integration_delta.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(str(bundle))
