"""Copy this window's unapplied preflight to its authorized E scratch root.

Preserve the original physical directory and rename its KB junction as an archive;
the stable evidence path points to the byte-identical copy. No deletion.
"""
import argparse,json,shutil,subprocess
from pathlib import Path
from gallery_build_headroom import E_ROOT,E_AUTHORITY,MIN_FREE,MARGIN
from gallery_external_media import sha
from verified_gallery_filter import C,A,read,write

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');source=e.resolve();store=Path('D:/gamelab_cache/skin_gallery_storage_20261120').resolve()
    assert source==store/(cfg['title']+'_验收') and source.is_relative_to(store) and e!=source
    assert cfg['new_E_intermediate_authority']==E_AUTHORITY and not (e/'attachment.json').exists() and not (e/'deployment.json').exists()
    target=E_ROOT/(cfg['title']+'_验收');assert target.resolve().is_relative_to(E_ROOT.resolve()) and not target.exists()
    archive=e.with_name(e.name+'_D预检留档');assert not archive.exists()
    files={p.relative_to(source).as_posix():sha(p) for p in source.rglob('*') if p.is_file()};size=sum((source/p).stat().st_size for p in files);snapshots=(C/'native_appearance_overlays.json').stat().st_size+(A/'核心三类_has_dynamic_缓存扫描_20261119.json').stat().st_size
    assert shutil.disk_usage('E:/').free>MIN_FREE+MARGIN+snapshots+size
    assert shutil.disk_usage('D:/').free>MIN_FREE+MARGIN
    E_ROOT.mkdir(parents=True,exist_ok=True);shutil.copytree(source,target)
    assert all(sha(target/p)==h for p,h in files.items())
    # Both paths are resolved and scoped above; only the local junction is renamed.
    e.rename(archive);assert archive.resolve()==source and not e.exists()
    p=subprocess.run(['cmd.exe','/d','/c','mklink','/J',str(e),str(target)],capture_output=True,encoding='utf-8',errors='replace');assert p.returncode==0,p.stdout+p.stderr
    assert e.resolve()==target.resolve() and all(sha(e/p)==h and sha(source/p)==h for p,h in files.items())
    write(e/'snapshot-storage-relocation.json',{'result':'PASS','authority':E_AUTHORITY,'source_physical_preserved':str(source),'archived_junction':str(archive),'current_physical':str(target),'copied_files':len(files),'copied_bytes':size,'deleted_files':0,'moved_physical_directories':0,'new_media_storage_drive':'D','source_flags_unchanged':True})
    print(json.dumps({'result':'PASS','current_physical':str(target),'D_preflight_preserved':str(source),'deleted_files':0},ensure_ascii=False))

if __name__=='__main__':main()
