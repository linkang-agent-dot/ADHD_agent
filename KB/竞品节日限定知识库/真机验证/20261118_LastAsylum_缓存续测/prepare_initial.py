from pathlib import Path
import json
case=Path(__file__).parent
kb=case.parents[1]
source=Path(r'D:\gamelab_cache\_awm\20261117\last_asylum_smoke\input_s21_retained1800')
owner=(kb/'scripts/awm_install_identity.py').read_bytes()
compile(owner,'ownership_snapshot.py','exec')
assert not (source/'ownership_snapshot.py').exists()
(source/'ownership_snapshot.py').write_bytes(owner)
p=source/'run.sh';text=p.read_text(encoding='utf-8')
old='adb_one() { "$AWM_ADB" -s "$ANDROID_SERIAL" "$@"; }'
new='adb_one() { test "$(ps -o ppid= -p $$ | tr -d \'[:space:]\')" = "$job_parent" || return 44; "$AWM_ADB" -s "$ANDROID_SERIAL" "$@"; }'
assert text.count(old)==1
text=text.replace(old,new)
marker='adb_one shell dumpsys package "$PKG" | grep -E \'versionCode=|versionName=\' > out/package_version.txt'
addition='''adb_one shell dumpsys package "$PKG" | grep -E 'versionCode=|versionName=|firstInstallTime=|lastUpdateTime=' > out/package_identity.txt
adb_one shell date +%z > out/device_timezone.txt
python3 ownership_snapshot.py --package "$PKG" --version-code 108'''
assert text.count(marker)==1;text=text.replace(marker,marker+'\n'+addition)
text=text.replace('# One leased Android only. No account input, logcat, backend changes or app retention.',
    '# One leased Android. CLI keeps only our newly installed app for a bounded continuation; final owned cleanup required.')
p.write_bytes(text.encode('utf-8'))
old_case=case.parent/'20261118_LastAsylum_首段剧情推进'
i=json.loads((old_case/'inspection.json').read_text(encoding='utf-8'))
i['references'] += [str(kb/'scripts/awm_install_identity.py'),str(case.parent/'20261117_WOS_S21对照/README.md')]
i['targets']=[str(source/n) for n in ['run.sh','guest_probe.py','apk-inputs.sha256','ownership_snapshot.py']]
i['scope']='Bounded same-session retained install, normal startup observer; original absence/install Success/version/first and last install times recorded before launch. Next lease must verify unchanged ownership, then final scoped uninstall. No account input/data read.'
for n in i['nodes']:
    if n['path']=='com.google.android.gms.optional_games:id/signin_cancel_button':
        n['binding_review']+=' Retain no login labels; only public package install identity is recorded.'
def save(p,d):p.write_bytes((json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
save(case/'inspection.json',i)
m=json.loads((case/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(case/'inspection.json')
save(case/'gui-evidence.json',m)
print('Fresh retained input prepared; originals and earlier fingerprints unchanged')
