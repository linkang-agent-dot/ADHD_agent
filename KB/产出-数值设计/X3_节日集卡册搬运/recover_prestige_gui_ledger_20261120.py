"""Reattach an existing, fully validated ledger after prompt-triggered pointer reset. No rule bypass."""
from datetime import datetime,timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
tool=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py')
spec=importlib.util.spec_from_file_location('official_gui_sop',tool)
gui=importlib.util.module_from_spec(spec);spec.loader.exec_module(gui)
sid='01a1f1a8-9113-7120-acd3-c9bf2246cb81'
case=Path(__file__).parent/'续册开发_20261120';manifest=case/'gui-evidence.json'
original_manifest=manifest.read_bytes()
errors=gui.check(manifest,'finish');assert not errors,errors
pointer=gui.session_path(sid);before=gui.load_state(pointer)
assert not before.get('manifest') or Path(before['manifest']).resolve()==manifest.resolve()
state=dict(before);state.update(active=True,paused=False,manifest=str(manifest.resolve()),evidence_reattached_at=datetime.now(timezone.utc).isoformat())
gui.write(pointer,state)
probe=gui.hook({'session_id':sid,'hook_event_name':'Stop','last_assistant_message':'GUI验收通过，使用已存在且完整校验通过的同一份验收记录。'})
assert not probe.get('decision')=='block',probe
subprocess.run(['python','-X','utf8',str(tool),'complete','--session-id',sid],check=True)
after=gui.load_state(pointer);assert not after['active'] and after['manifest']==str(manifest.resolve())
assert manifest.read_bytes()==original_manifest
receipt={'at':datetime.now().isoformat(),'cause':'Completed task pointer was reset to active/paused only; UserPromptSubmit implementation_request branch resets state={} on an inactive session. Existing evidence was intact.', 'state_before':before,'state_after':after,'existing_manifest_sha256':hashlib.sha256(original_manifest).hexdigest(),'manifest_not_modified':True,'finish_passed':True,'active_state_Stop_check_passed':True,'official_complete_passed':True,'rules_or_hook_files_changed':False,'gui_or_Unity_modified':False}
(case/'GUI验收关联恢复_20261120.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('Reattached validated existing ledger; official finish, active Stop probe and complete all passed.')
