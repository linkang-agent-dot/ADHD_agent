"""Resume only the staging attempt that stopped before writing encode.py or submitting a job."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_nullslot_candidate_encode_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
changes={"assert not pr.exists();pr.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')":"pr.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8') if not pr.exists() else None;assert read(pr)==proof", "assert not out.exists();shutil.copytree(src,out,copy_function=os.link)":"shutil.copytree(src,out,copy_function=os.link) if not out.exists() else None;assert not (out/'candidate_scope.json').exists() and sha(out/'encode.py')==sha(src/'encode.py')"}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
