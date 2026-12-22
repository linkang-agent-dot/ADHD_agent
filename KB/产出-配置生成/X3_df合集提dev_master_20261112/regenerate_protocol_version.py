"""Use the repository's canonical protocol generator on a retained snapshot.
Only copy its VersionControl output when the official full comparison finds
exactly that one mismatch; preserve all unrelated version constants.
"""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);ap.add_argument('--apply',action='store_true');ap.add_argument('--round',default='r1');a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
assert re.fullmatch(r'[A-Za-z0-9_-]+',a.round)
OUT=Path(fr'D:\X3Export\protocol-regen-{a.target}-20261112-{a.round}')
assert not OUT.exists(),'retain old evidence; use a new round'
OUT.mkdir(parents=True)
os.chdir(WT)
spec=importlib.util.spec_from_file_location('canonical_proto_check',WT/'.githooks/check_proto_gen.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class BatchSource(mod.Source):
    def __init__(self):
        super().__init__(None)
        self.proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def read(self,path):
        self.proc.stdin.write((':'+path+'\n').encode());self.proc.stdin.flush()
        line=self.proc.stdout.readline();assert not line.endswith(b' missing\n'),line
        oid,kind,size=line.split();assert kind==b'blob'
        data=self.proc.stdout.read(int(size));assert self.proc.stdout.read(1)==b'\n'
        return data
    def close(self):self.proc.stdin.close();self.proc.wait(timeout=10)
src=BatchSource();paths=mod.resolve_paths(src)
version=paths['version'];before=src.read(version)
assert (WT/version).read_bytes()==before,'do not overwrite working/index divergence'
mod.regenerate(src,paths,str(WT),str(OUT))
problems=mod.compare(src,paths,str(OUT))
src.close()
generated=OUT/version[len('client/'):]
after=generated.read_bytes()
strip=lambda b:re.sub(rb'^\s*public const (?:string|int) MESSAGE_\w+ = .*?;\s*$',b'',mod.normalize(b),flags=re.M)
assert strip(before)==strip(after),'generator changed non-MESSAGE version state'
constants=lambda b:{k:v for k,v in re.findall(r'public const (?:string|int) (\w+) = (.*?);',b.decode('utf-8-sig'))}
report={'target':a.target,'generator':'canonical .githooks.check_proto_gen.regenerate -> server/Tools/ProtogenCli','snapshot':str(OUT),'before_mismatches':problems,'before':constants(before),'generated':constants(after),'only_message_constants_changed':True,'applied':False}
assert problems in ([('不一致',version)],[]),problems
if a.apply:
    (WT/version).write_bytes(after)
    subprocess.run(['git','add','--',version],check=True)
    fresh=BatchSource();remaining=mod.compare(fresh,paths,str(OUT));fresh.close()
    assert not remaining,remaining
    # Canonical generation is idempotent after the message digest has caught up.
    first_hash=hashlib.sha256(generated.read_bytes()).hexdigest()
    subprocess.run(['dotnet','run','--project',str(WT/'server/Tools/ProtogenCli/ProtogenCli.csproj'),'-v','q','--',str(OUT)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True)
    assert hashlib.sha256(generated.read_bytes()).hexdigest()==first_hash
    report.update(applied=True,official_compare_after=remaining,canonical_idempotent=True,version_sha256=first_hash)
latest=HERE/f'{a.target}_protocol_regeneration.json'
if latest.exists() and not (HERE/f'{a.target}_protocol_regeneration_r1.json').exists():shutil.copyfile(latest,HERE/f'{a.target}_protocol_regeneration_r1.json')
(HERE/f'{a.target}_protocol_regeneration_{a.round}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
latest.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False),flush=True)
