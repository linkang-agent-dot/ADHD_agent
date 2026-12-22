"""Use the Editor's real response file, redirecting all build outputs away from the live project."""
from pathlib import Path
import subprocess,json,re,hashlib
R=Path(__file__).resolve().parent
MAIN=Path('C:/x3-project/client')
WT=Path('C:/x3p-wt-blackgold-skinpack-20261031/client')
OUT=Path('E:/BlackGoldSkinPackCode_20261031');OUT.mkdir(parents=True,exist_ok=True)
original=MAIN/'Library/Bee/artifacts/1900b0aE.dag/GameMainLogic.rsp'
sources=['Assets/Scripts/CSShared/Game/Const/GiftConst.cs',
 'Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs']
activity=sources[-1]
# The remote branch's unrelated ActivityMeta partials/protos differ from this Editor baseline.
# Compile our exact small guard on the current baseline, without importing those unrelated changes.
working=(MAIN/activity).read_text(encoding='utf8')
isolated=(WT/activity).read_text(encoding='utf8')
start=isolated.index('                // 直购礼包位没有玩法Condition')
end=isolated.index('                return null;',start)
guard=isolated[start:end]
method=working.index('        public Type GetActivityUIType(')
point=working.index('                return null;',working.index('            if (!mTriggerConditions.ContainsKey(cfg.ActvType))',method))
overlay=OUT/'ActivityMeta.BlackGoldOverlay.cs'
overlay.write_text(working[:point]+guard+working[point:],encoding='utf8')
lines=original.read_text(encoding='utf-8-sig').splitlines()
for i,line in enumerate(lines):
    if line.startswith('-out:'):lines[i]=f'-out:"{OUT}/GameMainLogic.dll"'
    elif line.startswith('-refout:'):lines[i]=f'-refout:"{OUT}/GameMainLogic.ref.dll"'
    elif line.strip('"') in sources:
        src=overlay if line.strip('"')==activity else WT/line.strip('"')
        lines[i]='"'+src.as_posix()+'"'
lines.append('"'+str(WT/'Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs').replace('\\','/')+'"')
rsp=OUT/'GameMainLogic.rsp';rsp.write_text('\n'.join(lines),encoding='utf8')
unity=Path('C:/Program Files/Unity/Hub/Editor/2022.3.61f1c1/Editor/Data')
cmd=[str(unity/'NetCoreRuntime/dotnet.exe'),str(unity/'DotNetSdkRoslyn/csc.dll'),'@'+str(rsp)]
p=subprocess.run(cmd,cwd=MAIN,capture_output=True,encoding='utf8',errors='replace')
log=p.stdout+p.stderr;(R/'代码编译.log').write_text(log,encoding='utf8')
report={'exit_code':p.returncode,'log':str(R/'代码编译.log'),'output_dir':str(OUT),
 'source_rsp':str(original),'source_rsp_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),
 'errors':[line for line in log.splitlines() if 'error ' in line],
 'changed_source_sha256':{str(WT/s):hashlib.sha256((WT/s).read_bytes()).hexdigest() for s in sources+['Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs']},
 'activity_guard_overlay':{'working_source_sha256':hashlib.sha256((MAIN/activity).read_bytes()).hexdigest(),'compiled_source':str(overlay),'compiled_sha256':hashlib.sha256(overlay.read_bytes()).hexdigest(),'guard_text':guard},
 'scope':'full current Editor baseline plus new UI/constant and exact ActivityMeta guard overlay; not a full remote-branch build; shared Editor not reloaded'}
(R/'代码编译.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'exit_code':p.returncode,'errors':report['errors'][:15],'log':report['log']},ensure_ascii=False))
raise SystemExit(p.returncode)
