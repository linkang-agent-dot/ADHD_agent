"""Synchronize the leader-designated frozen host, adapting only our namespace/class."""
import argparse,hashlib,json,shutil
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);args=ap.parse_args();assert args.revision.replace('-','').isalnum()
ROOT=Path(__file__).resolve().parent.parent;TL=ROOT/'scripts/lw_timeline_front_01a1f32a';PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
archive=ROOT/'美术资产/交付暂存/A主城_20261119'/('原宿主_'+args.revision+'_之前');assert not archive.exists();archive.mkdir()
for source in (PROJECT/'Assets/OriginalPreview').glob('*.cs'):shutil.copyfile(source,archive/source.name)
source=ROOT/'scripts/lw_city_half_01a1f316/LwCityPlayer.cs';raw=source.read_bytes();snapshot=TL/('upstream_'+args.revision);assert not snapshot.exists();snapshot.mkdir();(snapshot/source.name).write_bytes(raw);assert source.read_bytes()==raw
text=raw.decode('utf-8-sig');assert text.count('namespace LwCityOriginal {')==1 and text.count('public class LwCityPlayer : MonoBehaviour')==1
text='using LwCityOriginal;\n'+text.replace('namespace LwCityOriginal {','namespace LwTimelineFront {').replace('public class LwCityPlayer : MonoBehaviour','public class LwTimelinePlayer : MonoBehaviour')
for p in [TL/'LwTimelinePlayer.cs',PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs']:p.write_text(text,encoding='utf-8',newline='')
proofpath=TL/'source_origins.json';proof=json.loads(proofpath.read_text(encoding='utf-8-sig'))
proof.setdefault('upstream_revisions',[]).append({'revision':args.revision,'source':str(source),'source_sha256':hashlib.sha256(raw).hexdigest(),'our_timeline_sha256':hashlib.sha256((TL/'LwTimelinePlayer.cs').read_bytes()).hexdigest(),'only_adaptations':['own namespace','own component class','import own native frame request type'],'authority':'leader00:52 direct reuse'})
proof['current_revision']=args.revision;proof['current_revision_render_verified']=False
proofpath.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof['upstream_revisions'][-1],ensure_ascii=False))
