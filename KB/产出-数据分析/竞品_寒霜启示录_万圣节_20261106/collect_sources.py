"""Archive public research sources; no credentials or internal data are sent."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json, sys, requests
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).parent / 'sources'
ROOT.mkdir(exist_ok=True)
URLS = {
 'official_preview':'https://www.whiteoutsurvival.wiki/sneak-peek/102514638en/',
 'outofgames':'https://outof.games/news/10205-new-halloween-season-coming-to-whiteout-survival-next-week/',
 'treabar':'https://treabar.com/en/blog/10724',
 'mone_event':'https://www.mone.gg/blog/whiteout-survival/wos-halloween-event.html',
 'mone_skin':'https://www.mone.gg/blog/whiteout-survival/halloween-free-city-skin-2026.html',
 'wostools_candy':'https://wostools.net/halloween-candy-planner',
 'old_bluestacks':'https://www.bluestacks.com/blog/updates/white-out-survival/wos-halloween-event-update-en.html',
 'wrong_wishful_link':'https://heaven-guardian.com/whiteout-survival-wishful-emporium-guide-tips/',
 'name_18183':'https://m.18183.com/news/ztlm/yxpt/4828900.html',
}
if len(sys.argv)>2:
 URLS={sys.argv[1]:sys.argv[2]}

def fetch(pair):
 key,url=pair
 info={'id':key,'url':url,'fetched_at':datetime.now(timezone.utc).isoformat()}
 try:
  r=requests.get(url,timeout=35,headers={'User-Agent':'Mozilla/5.0','Accept':'text/html'})
  info.update(status=r.status_code,final_url=r.url)
  r.raise_for_status()
  r.encoding=r.apparent_encoding if not r.encoding or r.encoding=='ISO-8859-1' else r.encoding
  soup=BeautifulSoup(r.text,'html.parser')
  info['title']=soup.title.get_text(' ',strip=True) if soup.title else key
  info['images']=[{'url':requests.compat.urljoin(r.url,x.get('src') or x.get('data-src') or ''),'alt':x.get('alt','')} for x in soup.find_all('img')]
  info['links']=[{'text':a.get_text(' ',strip=True),'url':requests.compat.urljoin(r.url,a['href'])} for a in soup.find_all('a',href=True)]
  for x in soup(['script','style','nav','footer','header']): x.decompose()
  content=soup.find('article') or soup.find('main') or soup.body or soup
  text=content.get_text('\n',strip=True)
  (ROOT/(key+'.txt')).write_text(text,encoding='utf-8')
  info['text_length']=len(text)
 except Exception as exc: info['error']=str(exc)
 (ROOT/(key+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
 return {k:v for k,v in info.items() if k not in ('images','links')}

with ThreadPoolExecutor(max_workers=6) as executor:
 for result in executor.map(fetch,URLS.items()): print(json.dumps(result,ensure_ascii=False))
