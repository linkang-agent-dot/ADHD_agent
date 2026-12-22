import requests,os,urllib.parse
def get(id,endpoint,**args):
 r=requests.get(f'https://git.tap4fun.com/api/v4/projects/{id}/repository/'+endpoint,headers={'PRIVATE-TOKEN':os.environ['GITLAB_TAP4FUN_TOKEN']},params=dict(ref='bugfix' if id==1527 else 'dev_festival',**args),timeout=20)
 r.raise_for_status();return r
def tree(i,p,page=1):
 return [x['name'] for x in get(i,'tree',path=p,per_page=100,page=page).json()]
def raw(i,p):
 return get(i,'files/'+urllib.parse.quote(p,safe='')+'/raw').content.decode('utf-8-sig')

