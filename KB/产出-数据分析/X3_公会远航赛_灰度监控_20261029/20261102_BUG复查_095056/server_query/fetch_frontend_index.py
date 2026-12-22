import pathlib,requests,re,json,urllib.parse,sys
sys.stdout.reconfigure(encoding='utf-8');requests.packages.urllib3.disable_warnings();R=pathlib.Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_公会远航赛_灰度监控_20261029\20261102_BUG复查_095056\server_query');F=R/'frontend';F.mkdir(exist_ok=True)
u='https://igame.tap4fun.com/';res=requests.get(u,timeout=45,verify=False);res.raise_for_status();(F/'index.html').write_bytes(res.content)
refs=re.findall(r'(?:src|href)=[\'\"]([^\'\"]+\.(?:js|css)(?:\?[^\'\"]*)?)[\'\"]',res.text);scripts=[urllib.parse.urljoin(u,x) for x in refs if '.js' in x]
(F/'script_index.json').write_text(json.dumps({'url':u,'http_status':res.status_code,'scripts':scripts},ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'html_bytes':len(res.content),'scripts':scripts},ensure_ascii=False))
