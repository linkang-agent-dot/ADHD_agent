"""Compile final frozen client and updated lower Framework, without shared Unity writes."""
from pathlib import Path
import json,subprocess,re,os,hashlib
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=Path('C:/ADHD_agent/KB/方法论/tools/x3_frozen_rsp_compile.py');F=Path('D:/X3Export/mr5230_final_20261109');assert not F.exists();F.mkdir()
m=json.loads((O/'最终候选.json').read_text(encoding='utf-8'));tree=m['tree'];compiler=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data/DotNetSdkRoslyn/csc.dll');assert compiler.is_file()
templates=[('Framework','client/Assets/TFWCore/Script',Path('D:/X3DF11DevFinalFramework_20261104/Framework.rsp')),('LoopScrollRect.Runtime','client/Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime',Path('D:/X3DF11DevLoopScroll_20261104/LoopScrollRect.Runtime.rsp')),('GameMainLogic','client/Assets/Scripts',Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/df11单独合入dev_20261104/GameMainLogic.final.template.rsp'))]
receipts=[];built={}
for assembly,source,template in templates:
 lines=[];roots=set()
 for line in template.read_text(encoding='utf-8-sig').splitlines():
  ref=re.fullmatch(r'([-/](?:r|reference|analyzer|additionalfile):)"(.*)"',line)
  if ref:
   p=Path(ref[2]);stem=p.name.removesuffix('.ref.dll').removesuffix('.dll')
   if stem in built:p=built[stem];line=ref[1]+'"'+str(p)+'"'
   assert p.is_file(),str(p);assert not p.resolve().is_relative_to(Path('C:/x3-project')),'Live DLL inputs forbidden';roots.add(p.parent)
  lines.append(line)
 tpl=F/(assembly+'.template.rsp');tpl.write_text('\n'.join(lines),encoding='utf-8');out=F/assembly
 cmd=['python','-X','utf8',str(T),'--repo',str(W),'--ref',tree,'--template-rsp',str(tpl),'--out',str(out),'--source-root',source,'--assembly',assembly,'--compiler',str(compiler)]
 for root in sorted(roots):cmd+=['--allow-reference-root',str(root)]
 with (O/('最终客户端_'+assembly+'.log')).open('wb') as stream:p=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
 receipts.append({'assembly':assembly,'exit':p.returncode,'result':str(out/'result.json'),'command':cmd});(O/'最终客户端编译回执.json').write_text(json.dumps({'tree':tree,'phases':receipts,'Unity_used':False,'shared_main_written':False},ensure_ascii=False,indent=2),encoding='utf-8');print(assembly,p.returncode,flush=True);assert p.returncode==0,'Read phase log'
 built[assembly]=out/(assembly+'.ref.dll')
# The editor builder is outside runtime Scripts; compile it explicitly as well.
managed=compiler.parents[1]/'Managed';assert managed.is_dir();flags=[]
for line in (F/'GameMainLogic/GameMainLogic.rsp').read_text(encoding='utf-8').splitlines():
 if line.endswith('.cs"') or line.startswith(('-out:','-refout:','-analyzer:','/analyzer:','-additionalfile:','/additionalfile:')):continue
 flags.append(line)
for p in managed.rglob('UnityEditor*.dll'):
 if p.parent==managed and p.name=='UnityEditor.dll':continue
 flags.append('-r:"'+str(p)+'"')
source=W/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs';frozen=F/'SlotMachinePrefabBuilder.cs';frozen.write_bytes(source.read_bytes());flags+=['-r:"'+str(F/'GameMainLogic/GameMainLogic.dll')+'"','-out:"'+str(F/'SlotMachineBuilderCheck.dll')+'"','"'+str(frozen)+'"'];rsp=F/'Builder.rsp';rsp.write_text('\n'.join(flags),encoding='utf-8')
with (O/'最终客户端_Builder.log').open('wb') as stream:p=subprocess.run(['dotnet','exec',str(compiler),'@'+str(rsp)],stdout=stream,stderr=subprocess.STDOUT,cwd=F)
receipts.append({'assembly':'SlotMachineBuilder','exit':p.returncode,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()});(O/'最终客户端编译回执.json').write_text(json.dumps({'tree':tree,'phases':receipts,'Unity_used':False,'shared_main_written':False},ensure_ascii=False,indent=2),encoding='utf-8');print('Builder',p.returncode,flush=True);assert p.returncode==0
