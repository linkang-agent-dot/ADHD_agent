from pathlib import Path
import subprocess,json,re,hashlib
R=Path(__file__).parent;repo=Path('C:/x3-project');sha='f6c7136e730eebc837eb6152f41d4e798a064cd2';d=json.loads((R/'dk-assets.json').read_text(encoding='utf-8'));gitdir=Path(subprocess.check_output(['git','-C',str(repo),'rev-parse','--git-common-dir']).decode().strip());gitdir=gitdir if gitdir.is_absolute()else repo/gitdir
for key in ['icon_card_image_101','Img_C_H_20_Skin04']:
 path=Path(d[key]['path']);rel=path.relative_to(repo).as_posix();blob=subprocess.check_output(['git','-C',str(repo),'show',sha+':'+rel]);oid=re.search(rb'oid sha256:([0-9a-f]{64})',blob)
 if oid:
  h=oid[1].decode();lf=gitdir/'lfs/objects'/h[:2]/h[2:4]/h;assert lf.exists(),str(lf);blob=lf.read_bytes();assert hashlib.sha256(blob).hexdigest()==h
 out=R/('native-'+key+'.png');out.write_bytes(blob);d[key]['path']=str(out);d[key]['frozenSource']=rel;print(key,len(blob),out)
(R/'dk-assets.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
