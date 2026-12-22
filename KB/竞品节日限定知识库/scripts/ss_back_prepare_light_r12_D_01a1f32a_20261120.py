"""Cold private D host for exact original inactive light-data branches; no old E project writes."""
import shutil,json,hashlib
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');source=E/'UnityProjectNightR6';P=D/'UnityProjectLightR12';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not P.exists() and shutil.disk_usage('D:/').free>=7*2**30
P.mkdir()
for sub in ['Assets','Packages','ProjectSettings']:shutil.copytree(source/sub,P/sub)
(P/'outputs').mkdir();(P/'outputs/android-prepared.json').write_text(json.dumps(dict(runtime_version='v12',scope='Original six inactive light-data components only; no active additional-light pipeline claim')),encoding='utf-8')
U=P/'Assets/OriginalUniversalData';U.mkdir();shutil.copyfile(S/'ss_back_light_data_original_01a1f32a.cs',U/'UniversalAdditionalLightData.cs');(U/'Unity.RenderPipelines.Universal.Runtime.asmdef').write_text(json.dumps(dict(name='Unity.RenderPipelines.Universal.Runtime',rootNamespace='UnityEngine.Rendering.Universal',autoReferenced=True)),encoding='utf-8')
p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8');changes={
 'public bool fxManagerInitialized;':'public string lightScope="Original constructor/serialized fields/deserialization; source additional Light objects remain inactive at every checked frame; active additional-light pipeline not restored";public int lightConstruct,lightDeserialize,lightSerialize,originalAdditionalLightCount;public string[] originalAdditionalLightStates;public bool fxManagerInitialized;',
 'if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent)':'bool lightData=t.Assembly.GetName().Name=="Unity.RenderPipelines.Universal.Runtime"&&t.FullName=="UnityEngine.Rendering.Universal.UniversalAdditionalLightData";if(lightData)((UnityEngine.Rendering.Universal.UniversalAdditionalLightData)s).ValidateAuditedInactive();if(!wrapper&&!sorting&&!night&&!fx&&!gameEvent&&!lightData)',
 'void CheckMaterials(){':'void CheckMaterials(){if(actor!=null)foreach(var d in actor.GetComponentsInChildren<UnityEngine.Rendering.Universal.UniversalAdditionalLightData>(true))d.ValidateAuditedInactive();',
 'void Save(){':'void Save(){ev.lightConstruct=UnityEngine.Rendering.Universal.UniversalAdditionalLightData.ConstructorCalls;ev.lightDeserialize=UnityEngine.Rendering.Universal.UniversalAdditionalLightData.DeserializeCalls;ev.lightSerialize=UnityEngine.Rendering.Universal.UniversalAdditionalLightData.SerializeCalls;if(actor!=null){var lights=actor.GetComponentsInChildren<UnityEngine.Rendering.Universal.UniversalAdditionalLightData>(true);ev.originalAdditionalLightCount=lights.Length;ev.originalAdditionalLightStates=lights.Select(l=>PathOf(l.transform)+" | "+l.OriginalState()).ToArray();}'
}
for old,new in changes.items():assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8');p=P/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');old=str(source);assert s.count(old)==1;s=s.replace(old,str(P));p.write_text(s,encoding='utf-8')
assert sha(P/'Assets/Preview/SsNativePipelineAsset.cs')==sha(source/'Assets/Preview/SsNativePipelineAsset.cs')
proofs=[]
for name in ['附加灯与声音_原ARM64.txt','附加灯与声音_原调用链.json']:
 src=E/'原脚本证据'/name;dst=D/'灯与声音'/name;shutil.copyfile(src,dst);proofs.append(dict(path=str(dst),sha256=sha(dst)))
for name in ['原组件字段.json','原组件激活状态.json','附加灯原静态常量.json','精确引用片段事件与绑定审计.json']:
 q=D/'灯与声音'/name;proofs.append(dict(path=str(q),sha256=sha(q)))
semantic=dict(at=datetime.now().astimezone().isoformat(),variant='R12_original_inactive_additional_light_data',ids=['29201327','29201328','29201386'],original_light_component_count=6,parent_R11_project=str(source),parent_R11_APK_sha256=sha(source/'outputs/SsOriginalCapture.apk'),method_evidence=proofs,scope='Original light-data constructors and version3 deserialization preserved, original six serialized components/Light objects remain inactive; reject any active original additional Light. No point-light contribution or full URP lighting equivalence is claimed. Source resources/scripts/active states not removed or changed.',original_pipeline_unchanged_sha256=sha(P/'Assets/Preview/SsNativePipelineAsset.cs'),source_files={str(f.relative_to(P)):sha(f) for f in (P/'Assets').rglob('*') if f.is_file() and f.suffix in ['.cs','.asmdef','.xml']})
(P/'outputs/semantic-source.json').write_text(json.dumps(semantic,ensure_ascii=False,indent=2),encoding='utf-8')
s=(E/'build_ss_night_r6.ps1').read_text(encoding='utf-8-sig');assert s.count(str(source))==1;s=s.replace(str(source),str(P));s=s.replace("StartsWith('E:\\CompetitorRender\\SSBack_01a1f32a_20261120\\'","StartsWith('D:\\CompetitorRender\\SSBack_01a1f32a_20261120\\'")
anchor="$os = Get-CimInstance Win32_OperatingSystem";assert s.count(anchor)==1;s=s.replace(anchor,"if ((Get-PSDrive -Name D).Free -lt 7GB) { throw 'Cold build budget requires7GiB D free to retain5GiB' }\n"+anchor)
launcher=D/'build_ss_light_r12.ps1';launcher.write_text(s,encoding='utf-8-sig');assert '-nographics' in s and 'WindowStyle Hidden' in s and not (P/'Library').exists();print(json.dumps(dict(project=str(P),launcher=str(launcher),new_writes_D_only=True,Library_copied=False,prepared_only=True),ensure_ascii=False))
