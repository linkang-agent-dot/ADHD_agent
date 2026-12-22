"""Add attributed, unbound public appearance references; never invent a package ID mapping."""
import hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor,as_completed
from urllib.parse import urljoin
from PIL import Image
from bs4 import BeautifulSoup
from collect_eight_game_assets import CACHE
URL='https://whiteout-survival.gamerdex.app/wiki/skins'
KINDS={'Avatar Frame':'头像框','City Skin':'主城外观','March Skin':'行军外观','Nameplate':'铭牌','Teleport Skin':'迁城特效','Chat':'聊天气泡','Chief Profile':'领主档案','Name Card':'名片'}

def main():
    soup=BeautifulSoup((CACHE/'wos/public_skin_tracker.html').read_text(encoding='utf-8'),'html.parser')
    references=[]
    for tr in soup.select('tbody tr'):
        cells=tr.select('td');img=tr.select_one('img')
        if len(cells)!=5 or not img:continue
        name=cells[0].get_text(' ',strip=True);kind=KINDS.get(cells[1].get_text(' ',strip=True))
        if not kind:continue
        references.append({'key':'WOS-REFERENCE-'+hashlib.sha256((kind+'|'+name).encode()).hexdigest()[:12],'name':name,'game':'WOS','project':'wos','kind':kind,
            'version':'公开图鉴；未与本包ID/版本独立绑定','resource_keys':{},'image_keys':[],'model_assets':[],'source_rows':['public gallery / '+name],
            'asset_status':'公开外观参考图；不代表包内原模型或当前在售。','reference_url':URL,
            'public_acquisition':cells[4].get_text(' ',strip=True),'public_duration':cells[3].get_text(' ',strip=True),'source_level':'公开图鉴参考',
            'preview_url':urljoin(URL,img['src']),'is_default':False})
    def one(r):
        url=r.pop('preview_url');p=CACHE/'wos/public_pictures'/(hashlib.sha256(url.encode()).hexdigest()[:20]+'.png');p.parent.mkdir(exist_ok=True)
        if not p.is_file():
            run=subprocess.run(['curl.exe','--ssl-revoke-best-effort','-fLsS','--connect-timeout','8','--max-time','35','-o',str(p),url],capture_output=True,encoding='utf-8',errors='replace')
            if run.returncode:return None
        try:
            with Image.open(p) as im:size=im.size;im.verify()
        except Exception:return None
        r['preview_image']={'path':str(p),'label':'公开外观参考图','source_url':URL,'image_url':url,'width':size[0],'height':size[1],
            'binding':'图鉴名称与原图直接对应；未反填游戏包实体ID'}
        return r
    result=[]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for n,future in enumerate(as_completed([pool.submit(one,r) for r in references]),1):
            r=future.result()
            if r:result.append(r)
            if n%40==0:print(json.dumps({'processed':n,'images':len(result),'total':len(references)}),flush=True)
    path=CACHE/'public_visual_references.json'
    others=[r for r in json.loads(path.read_text(encoding='utf-8')) if r['project']!='wos'] if path.is_file() else []
    path.write_text(json.dumps(others+result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'public_wos_appearance_images':len(result),'source':URL},ensure_ascii=False))

if __name__=='__main__':main()
