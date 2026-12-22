from df import api
from pathlib import Path
from urllib.parse import quote
import concurrent.futures as cf,base64,json
ref='2adecb17dfbd2c27bcefffd6cc0f2c21a6fb3b5f'
root='client/Assets/GameMainLogicEditor/Build/'
def read(path,sha=ref):
 return base64.b64decode(api(2859,'/repository/files/'+quote(path,safe=''),ref=sha)['content'])
def grab(name):
 try:
  p=Path('inspection')/name.split('/')[-1];p.parent.mkdir(exist_ok=True);p.write_bytes(read(root+name))
 except Exception as e:print(name,type(e).__name__)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(grab,['AssetBundleCollect/'+a for a in ['AssetBundleCollect.cs','AssetBundleCollect.Operation.cs','AssetBundleCollect.StaticAsset.cs','AssetBundleCollect.Auxiliary.cs','AssetInfo.cs','Context.cs']]+['FolderMark/BundleMarkConfig.cs']))
 print([x['name'] for x in api(2859,'/repository/tree',path=root,ref=ref,per_page=100) if not x['name'].endswith('.meta')])
 print([x['name'] for x in api(2859,'/repository/tree',path='client/Assets',ref=ref,per_page=100) if x['type']=='tree'])
