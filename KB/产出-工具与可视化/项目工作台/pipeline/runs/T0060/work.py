from pathlib import Path
s=(Path(__file__).parents[1]/'T0057/check.py').read_text('utf-8-sig').split("x=get('merge_requests/7966')")[0]
exec(s.replace("y['new_path']==p","y['new_path'] in paths or 'FurnitureSuitPreview40' in y['new_path'] or 'FurnitureSuitPreview40' in y.get('diff','')"))
D='client/Assets/Editor/Config/DisplayKey/Display_FurnitureIcon.asset'
P='client/Assets/Res/Config/DisplayKey/Path_FurnitureIcon.asset'
I='client/Assets/Res/UI/Spirits/Furniture/SuitPreview/FurnitureSuitPreview40.png'
paths=[D,P,I,I+'.meta']
def remote():
 x=get('merge_requests/7966')
 print(x['sha'],x['state'],x['draft'],x['target_branch'],x['source_branch'],flush=True)
 assert x['state']=='opened' and x['source_branch']==branch and x['target_branch']=='dev_festival'
 return x
if __name__=='__main__':
 x=remote()
 dedupe()
 fetch()
 print(wg('log','--oneline','1aefb40b..origin/dev_festival','--',*paths,p))
 print(wg('rev-parse','origin/dev_festival','origin/master'))
