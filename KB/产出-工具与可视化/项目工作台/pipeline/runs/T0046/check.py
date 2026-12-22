from helper import *
sys.path.insert(0,str(p.parents[1]/'方法论/tools'))
import gitlab_mr as gl,datetime as dt,concurrent.futures as cf
base=gl.API+'/projects/2859/merge_requests'
get=lambda s:gl._req('GET',base+s)
mr=get('/7930')
print(mr['state'],mr['sha'],mr['source_branch'],mr['web_url'],(mr.get('head_pipeline') or {}).get('web_url'),flush=True)
rows=get('?state=opened&per_page=100')+get('?state=merged&per_page=100&updated_after='+(dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M:%SZ'))
def match(row):
 i=row['iid']
 paths=[v['new_path'] for v in get('/%s/changes'%i)['changes'] if v['new_path'].endswith(('UIModule.BackKey.cs','UICollectCardHost.cs','UICollectCardHost.Festival.cs','UIActvMonsterMonopoly.Pass6.cs','UIActvMainPanel.cs','UIActvMainPanel.prefab'))]
 if paths or re.search('圣夜猎雪|纪念册|大富翁|血条|返回键',row['title']):print(i,row['title'],paths,flush=True)
print(len(rows))
list(cf.ThreadPoolExecutor(4).map(match,rows))
