"""Inspect serialized presentation transforms/cameras on the real appearance screen."""
import hashlib,json,sys
from pathlib import Path
from collect_eight_game_assets import CACHE,get
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
P=CACHE/'last_asylum/city_presentation'
def main():
    cs=json.loads((P/'original_index/containers.json').read_text(encoding='utf-8'))
    key='assets/resourcesdata/ui/uimodules/appearance/castleskinmainpanel.prefab'
    source=cs[key];bundle=source['bundle'];parent=Path(bundle).parent.as_posix()
    listing=get('last_asylum','entries','city_presentation/main_ui_directory.json',path='raw/bundles/'+parent)
    f=next(x for x in listing['items'] if x['name']==Path(bundle).name)
    path=get('last_asylum','download','city_presentation/raw_source/'+f['name'],parse=False,url=f['url'])
    b=path.read_bytes();env=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b);objects={o.path_id:o for o in env.objects};rows=[];errors=[]
    for o in objects.values():
        if o.type.name not in ['GameObject','Transform','RectTransform','Camera','Light','MonoBehaviour']:continue
        try:tree=o.read_typetree()
        except Exception as ex:errors.append({'id':o.path_id,'type':o.type.name,'error':str(ex)[:180]});continue
        rows.append({'id':o.path_id,'type':o.type.name,'data':tree})
    result={'source':{'path':key,**source},'bundle_url':'https://gamelab.tap4fun.com'+f['url'],'local_bundle':str(path),'components':rows,'parse_errors':errors}
    (P/'main_appearance_components.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'objects':len(rows),'errors':len(errors),'cameras':[r for r in rows if r['type']=='Camera'],'named_nodes':[(r['id'],r['data']['m_Name']) for r in rows if r['type']=='GameObject' and any(s in r['data']['m_Name'].lower() for s in ['model','camera','skin','floor'])]},ensure_ascii=False)[:2500])
if __name__=='__main__':main()
