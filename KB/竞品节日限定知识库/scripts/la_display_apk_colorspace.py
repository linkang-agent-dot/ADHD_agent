"""Read the actual 1.0.108 APK global managers; do not infer color space from a directory name."""
import json,sys,zipfile,hashlib
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_display_chain_20261117')
APK=Path(r'D:\gamelab_cache\la_device_presentation_20261117\apk108\base.apk')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
def find(v,path=''):
    if isinstance(v,dict):
        for k,x in v.items():
            if 'colorspace' in k.lower() or 'graphicsapi' in k.lower() or k in ['bundleVersion','productName','m_Version','m_CompanyName','m_ProductName']:yield {'path':path+'/'+k,'value':x}
            elif isinstance(x,(list,dict)):yield from find(x,path+'/'+k)
    elif isinstance(v,list):
        for i,x in enumerate(v):yield from find(x,path+'/'+str(i))
def main():
    assert APK.is_file()
    results=[]
    with zipfile.ZipFile(APK) as z:
        names=[n for n in z.namelist() if n.endswith(('/globalgamemanagers','/globalgamemanagers.assets'))]
        for name in names:
            raw=z.read(name);out=P/'apk108'/Path(name).name;out.parent.mkdir(exist_ok=True);out.write_bytes(raw);env=UnityPy.load(raw);rows=[];errors=[]
            for o in env.objects:
                try:t=o.read_typetree()
                except Exception as e:errors.append({'type':o.type.name,'id':str(o.path_id),'error':str(e)[:150]});continue
                matches=list(find(t))
                if matches or o.type.name in ['PlayerSettings','BuildSettings','GraphicsSettings']:
                    rows.append({'type':o.type.name,'id':str(o.path_id),'keys':list(t),'matches':matches});(out.parent/(o.type.name+'_'+str(o.path_id)+'.json')).write_text(json.dumps(t,ensure_ascii=False,indent=2),encoding='utf-8')
            results.append({'apk':str(APK),'zip_member':name,'bytes':len(raw),'member_sha256':hashlib.sha256(raw).hexdigest(),'objects':len(list(env.objects)),'settings':rows,'errors':errors})
    (P/'apk108_colorspace_evidence.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(results,ensure_ascii=False)[:5000])
if __name__=='__main__':main()
