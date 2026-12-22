"""Attach a reviewed native screenshot without claiming animation or a continuous recording."""
import argparse,csv,hashlib,json,time
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--skin',required=True,choices=[str(i) for i in range(5005,5010)]+['5024','5025','5027','5028','5029']);ap.add_argument('--screen',type=Path,required=True);ap.add_argument('--job',required=True);ap.add_argument('--observed-name',required=True);ap.add_argument('--reviewed',action='store_true');a=ap.parse_args()
assert a.reviewed and a.screen.is_file() and time.time()-a.screen.stat().st_mtime<300
assert a.job in a.screen.parts
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
key='last_asylum-skin-'+a.skin;r=next(r for r in index if r['key']==key)
assert r['kind']=='头像框' and r['name']==a.observed_name and not r.get('original_client_presentation')
source=Path(r['source']);assert source.is_file()
with source.open(encoding='utf-8-sig',newline='') as f:row=next(row for row in csv.DictReader(f) if row['id']==a.skin)
assert row['name']==a.observed_name and row['model'] and row['UIPic']
with Image.open(a.screen) as im:width,height=im.size;im.verify()
assert width>=390 and height>=844
proof={'skin_id':a.skin,'name':a.observed_name,'appearance_kind':'头像框','screenshot':str(a.screen),'screenshot_job':a.job,'image_sha256':hashlib.sha256(a.screen.read_bytes()).hexdigest(),'package':'com.phs.global / 1.0.108 / code108','serial':'5a6cd7d3','reviewed':True,'accepted_as_screenshot':True,'accepted_as_video':False,'motion_verified':False,'capture_context':'原访客 → 资料 → 姓名羽毛 → 头像框；未拥有预览，原访客头像宿主；未激活或装备','gap':'连续录屏未取得：AWM mac13镜像通道达到3路上限；原资源GIF未取得，不以静图或拼片替代。','source_chain':{'mapskininfo':str(source),'skin_id':a.skin,'ui_fields':{k:row[k] for k in ['name','model','UIPic','mapModel','pic']},'ui_resource_key':row['model'],'live_bundle_byte_binding_verified':False}}
p=CACHE/'native_appearance_overlays.json';d=json.loads(p.read_text(encoding='utf-8'));overlay=d.setdefault(key,{})
assert not overlay.get('original_client_presentation')
old=r.get('preview_image') or {}
if old and not overlay.get('prior_resource_preview'):overlay['prior_resource_preview']=old
overlay.update(preview_image={'path':str(a.screen),'width':width,'height':height,'label':'原客户端截图 · 头像框未拥有预览','binding':'MapSkinInfo '+a.skin+' / '+row['model']+'；截图job '+a.job,'description':'原客户端当前截图，未拥有预览。'+proof['gap'],**({'download_url':old['download_url']} if old.get('download_url') else {})},source_level='原客户端截图',native_resource_key=row['model'],asset_status='当前截图与配置名已核；连续MP4和原资源GIF未取得。',original_client_still=proof,source_rows=list(r.get('source_rows',[]))+['原客户端截图job='+a.job])
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
out=ROOT/'美术资产/LA_真机展示/原客户端续取证'/('原客户端截图_'+a.skin+'.json');out.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'skin':a.skin,'name':a.observed_name,'kind':'screenshot_only','evidence':str(out)},ensure_ascii=False))
