"""Keep official full reference sheets intact; never assign their collage to one skin."""
import hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
from PIL import Image
from collect_eight_game_assets import CACHE
URL='https://ss-community.kingsgroupgames.com/api/community/share/666?params=eyJnYW1laWQiOiIzMDAwMSIsImNoYW5uZWwiOiJzc19nb29nbGVwbGF5Iiwic3lzdGVtIjoiY29tbXVuaXR5X3Zlcl9wbGF0ZSIsImxhbmciOiJlbiIsImF1dGhvcl9mcGlkIjotNTd9'
def main():
    doc=BeautifulSoup((CACHE/'State_of_Survival/official_skin_guide.html').read_text(encoding='utf-8'),'html.parser')
    urls=list(dict.fromkeys(i['src'] for i in doc.select('img[src]') if '/ss_global/images/' in i['src']))
    def one(pair):
        n,url=pair;p=CACHE/'State_of_Survival/official_visuals'/(hashlib.sha256(url.encode()).hexdigest()[:20]+'.'+urlsplit(url).path.rsplit('.',1)[-1]);p.parent.mkdir(exist_ok=True)
        if not p.is_file():
            run=subprocess.run(['curl.exe','--ssl-revoke-best-effort','-fLsS','--connect-timeout','8','--max-time','35','-o',str(p),url],capture_output=True)
            if run.returncode:return None
        with Image.open(p) as im:size=im.size;im.verify()
        if min(size)<150:return None
        return {'key':'SS-OFFICIAL-VISUAL-'+str(n),'game':'SS','project':'State_of_Survival','kind':'官方外显图鉴','name':'SS官方外显图鉴 · 原图 '+str(n),
            'version':'官方社区历史图解；未与本包逐款绑定','resource_keys':{},'image_keys':[],'model_assets':[],
            'source_rows':['Official community / Stats: Frames/HQ Skins/March Skins! (2) / image '+str(n)],
            'asset_status':'官方整张图解参考，含多款外观；不是单款模型或当前售卖截图。','source_level':'官方图解参考','reference_url':URL,
            'preview_image':{'path':str(p),'label':'官方外显图解原图','source_url':URL,'image_url':url,'width':size[0],'height':size[1],
                'binding':'保留官方原图全幅，不把多款合集冒充单款预览'},'is_default':False}
    with ThreadPoolExecutor(max_workers=6) as pool:result=[r for r in pool.map(one,enumerate(urls,1)) if r]
    path=CACHE/'public_visual_references.json';records=json.loads(path.read_text(encoding='utf-8'))
    records=[r for r in records if not r['key'].startswith('SS-OFFICIAL-VISUAL-')]+result
    path.write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'SS_official_full_images':len(result),'sizes':[(r['preview_image']['width'],r['preview_image']['height']) for r in result]},ensure_ascii=False))
if __name__=='__main__':main()
