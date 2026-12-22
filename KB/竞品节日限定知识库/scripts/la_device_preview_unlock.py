"""Read the source-defined appearance entry gate before attempting tutorial progression."""
import csv,json,subprocess,sys,tarfile
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
def main():
    archive=tarfile.open(r'D:\gamelab_cache\last_asylum\probe_20261116\lua_src.tgz')
    for member in archive.getmembers():
        if member.isfile() and '/._' not in member.name and member.name.endswith(('/functionunlockdefines.lua','/functionunlock.lua')):
            out=P/'source_gate'/member.name;out.parent.mkdir(parents=True,exist_ok=True);data=archive.extractfile(member).read();out.write_bytes(data)
            lines=data.decode('utf-8','replace').splitlines();print(member.name,[(i+1,s.strip()) for i,s in enumerate(lines) if any(x in s for x in ['CastleSkin','HeadFrame','Appearance','AuraSkin','MarchSkin'])][:15])
    listing=json.loads(Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation\package_tables_entries.json').read_text(encoding='utf-8'))
    row=next(x for x in listing['items'] if x['name']=='functionunlock.csv');out=P/'source_gate/functionunlock.csv'
    if not out.exists():
        helper=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\scripts\gamelab_ui_read.py');r=subprocess.run([sys.executable,'-X','utf8',str(helper),'download','--project','last_asylum','--url',row['url'],'--out',str(out),'--quiet'],capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,(r.stdout,r.stderr)
    rows=list(csv.DictReader(out.open(encoding='utf-8-sig',newline='')));print('headers',list(rows[0]));print('keyword rows',[r for r in rows if any(x in json.dumps(r,ensure_ascii=False).lower() for x in ['skin','appearance','外观','皮肤'])][:15])
if __name__=='__main__':main()
