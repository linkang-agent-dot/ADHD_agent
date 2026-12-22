"""Write a reviewable v2-only diff and provenance; never change v1/APK inputs."""
import difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
V1=HERE.parent/'OriginalBundlePlayer.cs'
V2=HERE/'OriginalBundlePlayer.cs'
def main():
    before=V1.read_bytes();after=V2.read_bytes()
    patch=''.join(difflib.unified_diff(before.decode('utf-8-sig').splitlines(True),after.decode('utf-8-sig').splitlines(True),fromfile='a/OriginalBundlePlayer.cs',tofile='b/OriginalBundlePlayer.cs'))
    (HERE/'OriginalBundlePlayer.patch').write_text(patch,encoding='utf-8',newline='')
    report={'status':'review candidate; full Unity compilation and device capture not executed by this subtask',
        'v1_read_only_baseline':str(V1),'v1_sha256':hashlib.sha256(before).hexdigest(),
        'v2_candidate':str(V2),'v2_sha256':hashlib.sha256(after).hexdigest(),
        'patch':str(HERE/'OriginalBundlePlayer.patch'),'v1_changed_by_this_script':False,
        'defaults':{'captureMode':'single','fps':12,'resolution':2048},'cycle_completion_mode':'full_original_timeline'}
    kb=HERE.parents[2]/'美术资产/Android原资源播放器/v2'
    # Resolve the existing project root explicitly rather than write to a neighboring tree.
    kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\Android原资源播放器\v2')
    kb.mkdir(parents=True,exist_ok=True)
    (kb/'源码与补丁状态.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
