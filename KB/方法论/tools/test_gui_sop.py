"""Isolated behavioral regression tests; preserves fixtures on D: for review."""
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from PIL import Image

import gui_sop as gate


class GateTests(unittest.TestCase):
    def setUp(self):
        parent = Path('D:/gui-sop-verification_20261030')
        parent.mkdir(exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix='case_', dir=parent))
        gate.STORE = self.root / 'sessions'
        gate.ENABLED = self.root / 'enabled.json'
        self.sid = 'isolated-test-session'
        self.manifest = self.root / 'evidence.json'
        self.source = self.root / 'screen.css'
        self.source.write_text('body { display: grid; }')
        self.inspection = self.root / 'inspection.json'
        gate.write(self.inspection, {'references': [str(self.source)],
            'targets': [str(self.source), str(self.root / 'page.prefab')], 'nodes': [{
            'path': 'screen/button', 'parent_chain': ['screen'], 'layout_owner': 'CSS grid',
            'layout': {'display': 'grid', 'justify-items': 'center'},
            'binding_review': 'static label; no dynamic binding'}]})
        shot = self.root / 'runtime.png'
        Image.new('RGB', (4, 4), 'white').save(shot)
        targets = {str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()}
        self.data = {'started_at': (datetime.now(timezone.utc) - timedelta(seconds=2)).isoformat(),
            'views': ['main', 'empty'], 'inspection': str(self.inspection), 'targets': targets,
            'build': {'status': 'not_applicable', 'reason': 'static CSS fixture'},
            'runtime': [{'view': v, 'screenshot': str(shot), 'tested_targets': targets,
                'checks': dict.fromkeys(['bounds', 'text', 'resources', 'interaction_states'], True)}
                for v in ['main', 'empty']], 'recording_required': False}
        gate.write(self.manifest, self.data)
        gate.write(gate.session_path(self.sid), {'active': True, 'manifest': str(self.manifest)})

    def event(self, kind, **kwargs):
        return gate.hook(dict(hook_event_name=kind, session_id=self.sid, **kwargs))

    def save(self):
        gate.write(self.manifest, self.data)

    def test_valid_evidence(self):
        self.assertEqual([], gate.check(self.manifest))

    def test_missing_page_blocks_completion(self):
        self.data['runtime'].pop()
        self.save()
        out = self.event('Stop', last_assistant_message='界面已完成，验收通过。')
        self.assertEqual('block', out['decision'])

    def test_changed_source_invalidates_evidence(self):
        self.source.write_text('body { display: flex; }')
        self.assertTrue(any('target changed' in x for x in gate.check(self.manifest)))

    def test_tested_version_mismatch(self):
        self.data['runtime'][0]['tested_targets'] = {'wrong.css': 'old'}
        self.save()
        self.assertTrue(any('version mismatch' in x for x in gate.check(self.manifest)))

    def test_old_screenshot_rejected(self):
        p = Path(self.data['runtime'][0]['screenshot'])
        os.utime(p, (1, 1))
        self.assertTrue(any('stale' in x for x in gate.check(self.manifest)))

    def test_fake_screenshot_rejected(self):
        Path(self.data['runtime'][0]['screenshot']).write_text('not an image')
        self.assertTrue(any('not a decodable' in x for x in gate.check(self.manifest)))

    def test_build_failure_rejected(self):
        self.data['build'] = {'status': 'pass', 'path': str(self.source), 'exit_code': 1}
        self.save()
        self.assertTrue(any('exit code' in x for x in gate.check(self.manifest)))

    def test_required_recording_missing_rejected(self):
        self.data['recording_required'] = True
        self.save()
        self.assertTrue(any('recording' in x for x in gate.check(self.manifest)))

    def test_readonly_probe_is_allowed(self):
        gate.write(gate.session_path(self.sid), {'active': True})
        self.assertEqual({}, self.event('PreToolUse', tool_name='exec_command',
            tool_input={'cmd': 'rg anchoredPosition page.prefab'}))

    def test_layout_write_requires_inspection(self):
        self.data['inspection'] = ''
        self.save()
        out = self.event('PreToolUse', tool_name='apply_patch',
            tool_input={'patch': '*** Update File: screen.css\n+display:grid;'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_inspected_layout_write_allowed(self):
        self.assertEqual({}, self.event('PreToolUse', tool_name='apply_patch',
            tool_input={'patch': '*** Update File: page.prefab\n+m_AnchoredPosition: {x: 0, y: 0}'}))

    def test_direct_write_cannot_bypass_auto_detection(self):
        gate.write(gate.session_path(self.sid), {})
        out = self.event('PreToolUse', tool_name='execute_code',
            tool_input={'code': 'rect.anchoredPosition = new Vector2(0, 20);'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_patch_examples_do_not_activate_gui_task(self):
        gate.write(gate.session_path(self.sid), {})
        self.assertEqual({}, self.event('PreToolUse', tool_name='apply_patch',
            tool_input={'patch': '*** Add File: test_gate.py\n+example = "page.prefab"'}))

    def test_status_is_not_false_completion(self):
        self.data['runtime'] = []
        self.save()
        self.assertEqual({}, self.event('Stop', last_assistant_message='编译已完成，界面尚未验收。'))
        self.assertEqual({}, self.event('Stop', last_assistant_message='代码实现已完成，实机待主对话验收。'))
        self.assertEqual({}, self.event('Stop', last_assistant_message='还没修好，正在继续检查。'))

    def test_pause_honored_and_resume_preserves_task(self):
        self.event('UserPromptSubmit', prompt='先别做了，暂停')
        self.assertEqual({}, self.event('Stop', last_assistant_message='已暂停。'))
        out = self.event('UserPromptSubmit', prompt='继续')
        self.assertIn(gate.MARK, out['hookSpecificOutput']['additionalContext'])
        self.assertEqual(str(self.manifest), gate.read(gate.session_path(self.sid))['manifest'])

    def test_meta_discussion_does_not_activate(self):
        gate.write(gate.session_path(self.sid), {})
        self.assertEqual({}, self.event('UserPromptSubmit', prompt='所有GUI怎么确保每次都有SOP规范？'))

    def test_chinese_ui_prompt_activates(self):
        gate.write(gate.session_path(self.sid), {})
        out = self.event('UserPromptSubmit', prompt='这个UI有问题，修一下')
        self.assertIn(gate.MARK, out['hookSpecificOutput']['additionalContext'])

    def test_completed_task_cannot_be_reused(self):
        gate.write(gate.session_path(self.sid), {'active': False, 'manifest': str(self.manifest)})
        self.event('UserPromptSubmit', prompt='再做一个商店界面')
        self.assertNotIn('manifest', gate.read(gate.session_path(self.sid)))

    def test_direct_write_after_completion_needs_new_inspection(self):
        gate.write(gate.session_path(self.sid), {'active': False, 'manifest': str(self.manifest)})
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'C:/another/page.prefab', 'content': 'layout'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])
        self.assertNotIn('manifest', gate.read(gate.session_path(self.sid)))

    def test_html_report_without_gui_task_is_not_forced_into_gui_workflow(self):
        gate.write(gate.session_path(self.sid), {})
        self.assertEqual({}, self.event('PreToolUse', tool_name='Write',
            tool_input={'file_path': 'C:/reports/weekly.html', 'content': '<html>report</html>'}))

    def test_broken_manifest_blocks_instead_of_false_pass(self):
        self.manifest.write_text('{broken')
        out = self.event('Stop', last_assistant_message='界面已修复。')
        self.assertEqual('block', out['decision'])

    def test_readonly_gui_requests_do_not_activate_implementation(self):
        for prompt in ['讨论一下登录页面有哪些交互，不改代码', '只读审查这个UI，不要修改文件',
                       '解释一下这个按钮的作用', '帮我写GUI验收文档模板']:
            gate.write(gate.session_path(self.sid), {})
            self.assertEqual({}, self.event('UserPromptSubmit', prompt=prompt))
            self.assertEqual({}, self.event('Stop', last_assistant_message='评审已完成，以上是建议。'))

    def test_gui_milestones_are_not_whole_delivery(self):
        self.data['runtime'] = []
        self.save()
        for text in ['GUI排查已完成，下一步修改布局。', '界面代码已完成，下一步进入实机验收。',
                     '验收记录文档已完成，尚未操作界面。', '已完成GUI排查，下一步实现。',
                     'UI代码已全部完成，实机验收还没做。']:
            self.assertEqual({}, self.event('Stop', last_assistant_message=text), text)

    def test_pause_modification_continue_discussion_is_still_paused(self):
        self.event('UserPromptSubmit', prompt='暂停界面修改，继续讨论方案')
        self.assertTrue(gate.read(gate.session_path(self.sid))['paused'])
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'page.prefab'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_pause_recording_does_not_pause_gui_fixes(self):
        for prompt in ['先别录屏，继续修界面', '先暂停录屏，继续修界面', '停止录屏，继续调整布局']:
            self.event('UserPromptSubmit', prompt=prompt)
            self.assertFalse(gate.read(gate.session_path(self.sid)).get('paused', False), prompt)

    def test_malformed_schema_is_checked_failure(self):
        for field, value in [('targets', ['x']), ('runtime', None), ('build', 'pass'),
                             ('views', [['nested']]), ('runtime', ['invalid'])]:
            with self.subTest(field=field):
                original = self.data[field]
                self.data[field] = value
                self.save()
                self.assertTrue(gate.check(self.manifest))
                self.assertEqual('block', self.event('Stop', last_assistant_message='界面已完成。')['decision'])
                self.data[field] = original

    def test_positive_completion_with_no_problem_is_blocked(self):
        self.data['runtime'] = []
        self.save()
        for text in ['界面已完成且没有问题。', '界面已完成（没有遗漏）。', '界面已修好。',
                     '界面完成了。', '界面已经修复。', '界面已完成，尚未提交。', '界面已完成并提交。']:
            self.assertEqual('block', self.event('Stop', last_assistant_message=text)['decision'], text)

    def test_recomputed_hash_does_not_revalidate_old_capture(self):
        shot = Path(self.data['runtime'][0]['screenshot'])
        past = datetime.now(timezone.utc).timestamp() - 1
        os.utime(shot, (past, past))
        self.source.write_text('body { color: red; }')
        targets = {str(self.source): hashlib.sha256(self.source.read_bytes()).hexdigest()}
        self.data['targets'] = targets
        for row in self.data['runtime']:
            row['tested_targets'] = targets
        self.save()
        self.assertTrue(any('predates latest source' in x for x in gate.check(self.manifest)))

    def test_truncated_image_rejected(self):
        Path(self.data['runtime'][0]['screenshot']).write_bytes(b'\x89PNG\r\n\x1a\nJUNK')
        self.assertTrue(any('not a decodable' in x for x in gate.check(self.manifest)))

    def test_uninspected_target_denied(self):
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'D:/other/page.prefab'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_shell_example_does_not_arm_unrelated_task(self):
        gate.write(gate.session_path(self.sid), {})
        self.assertEqual({}, self.event('PreToolUse', tool_name='exec_command', tool_input={
            'cmd': 'print("unity_bridge execute_code rect.anchoredPosition = example")'}))

    def test_unvalidated_gate_revision_does_not_enforce(self):
        prior = os.environ.pop('GUI_SOP_ENFORCE', None)
        try:
            gate.write(gate.ENABLED, {'enabled': True, 'validated_script_sha256': 'old-version'})
            self.assertFalse(gate.enforcement_enabled())
            gate.write(gate.ENABLED, {'enabled': True, 'validated_script_sha256': hashlib.sha256(Path(gate.__file__).read_bytes()).hexdigest()})
            self.assertTrue(gate.enforcement_enabled())
        finally:
            if prior is not None:
                os.environ['GUI_SOP_ENFORCE'] = prior

    def test_pause_duration_is_a_real_pause(self):
        for prompt in ['暂停一下，我先看看。', '暂停片刻。', '暂停3分钟。']:
            gate.write(gate.session_path(self.sid), {'active': True, 'manifest': str(self.manifest)})
            self.event('UserPromptSubmit', prompt=prompt)
            self.assertTrue(gate.read(gate.session_path(self.sid))['paused'], prompt)
            out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'page.prefab'})
            self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_codex_canonical_patch_command_payload(self):
        gate.write(gate.session_path(self.sid), {})
        out = self.event('PreToolUse', tool_name='apply_patch', tool_input={
            'command': '*** Begin Patch\n*** Add File: D:/test/page.prefab\n+synthetic\n*** End Patch'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])
        self.assertTrue(gate.read(gate.session_path(self.sid))['active'])

    # ---- 2026-11-04: dispatcher role / missing-manifest hints / report HTML exemption ----
    def state(self):
        return gate.read(gate.session_path(self.sid))

    def declare(self, role='dispatcher'):
        return gate.declare_role(self.sid, role, 'leader: dispatch and acceptance only')

    def cli(self, *args):
        import subprocess, sys
        env = dict(os.environ, GUI_SOP_STATE_ROOT=str(gate.STORE), PYTHONIOENCODING='utf-8')
        r = subprocess.run([sys.executable, gate.__file__, *args], capture_output=True, env=env)
        return r.returncode, r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')

    def test_dispatcher_prompt_does_not_activate(self):
        gate.write(gate.session_path(self.sid), {})
        self.assertEqual(0, self.declare())
        self.assertEqual({}, self.event('UserPromptSubmit', prompt='宝箱界面效果图不对，转给海妖窗口去修一下'))
        self.assertFalse(self.state().get('active'))
        self.assertEqual({}, self.event('Stop', last_assistant_message='界面已修复，验收通过。'))

    def test_role_clears_false_activation_without_manifest(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        self.assertEqual(0, self.declare())
        st = self.state()
        self.assertFalse(st['active'])
        self.assertEqual('dispatcher', st['role'])
        self.assertIn('cleared_activation_at', st)

    def test_role_cannot_dodge_task_with_ledger(self):
        self.assertEqual(1, self.declare())
        st = self.state()
        self.assertTrue(st['active'])
        self.assertNotIn('role', st)

    def test_dispatcher_real_prefab_write_falls_back_to_rules(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'D:/x/page.prefab'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])
        st = self.state()
        self.assertTrue(st['active'])
        self.assertNotIn('role', st)
        self.assertIn('role_revoked', st)

    def test_dispatcher_css_write_also_falls_back(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        out = self.event('PreToolUse', tool_name='Edit', tool_input={'file_path': 'C:/site/src/main.css'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_dispatcher_report_html_allowed(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        self.assertEqual({}, self.event('PreToolUse', tool_name='Write', tool_input={
            'file_path': 'C:\\ADHD_agent\\KB\\产出-本地化与美术\\X3\\审查\\index.html', 'content': '<html/>'}))
        self.assertFalse(self.state().get('active'))

    def test_report_html_exempt_when_falsely_activated(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        for path in ['C:/ADHD_agent/KB/_自动流水/周提交审查/x.html', 'C:/ADHD_agent/KB/产出-数据分析/a/index.html',
                     'D:/tmp/配置审查汇总.html', 'D:/tmp/万圣_对比报告.html', 'D:/tmp/weekly_report.html']:
            self.assertEqual({}, self.event('PreToolUse', tool_name='Write', tool_input={'file_path': path}), path)

    def test_non_report_html_still_denied_with_hint(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'C:/web/index.html'})
        reason = out['hookSpecificOutput']['permissionDecisionReason']
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])
        self.assertIn('begin --session-id', reason)
        self.assertIn('--role dispatcher', reason)

    def test_report_name_does_not_cover_strong_or_mixed_writes(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        out = self.event('PreToolUse', tool_name='apply_patch', tool_input={'command':
            '*** Begin Patch\n*** Update File: D:/r/汇总报告.html\n+x\n*** Update File: D:/r/page.prefab\n+y\n*** End Patch'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'D:/r/报告.css'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_shell_report_write_exempt_but_css_denied(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        self.assertEqual({}, self.event('PreToolUse', tool_name='Bash', tool_input={'command':
            "python -c \"open(r'C:\\ADHD_agent\\KB\\产出-数值设计\\X3\\对比.html','w').write(s)\" # write_text"}))
        out = self.event('PreToolUse', tool_name='Bash', tool_input={'command': "Set-Content D:/site/app.css 'a{}'"})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_stop_without_manifest_gives_actionable_hint(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        out = self.event('Stop', last_assistant_message='界面已完成。')
        self.assertEqual('block', out['decision'])
        self.assertIn('begin --session-id', out['reason'])
        self.assertIn('--role dispatcher', out['reason'])

    def test_complete_without_manifest_is_clear_not_keyerror(self):
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        code, out = self.cli('complete', '--session-id', self.sid)
        self.assertEqual(1, code)
        self.assertNotIn('KeyError', out)
        self.assertIn('--role dispatcher', out)
        code, out = self.cli('complete', '--session-id', 'never-seen-session')
        self.assertEqual(1, code)
        self.assertNotIn('Traceback', out)

    def test_role_cli_and_implementer_revert(self):
        gate.write(gate.session_path(self.sid), {})
        code, out = self.cli('role', '--session-id', self.sid, '--role', 'dispatcher', '--reason', 'leader')
        self.assertEqual(0, code, out)
        self.assertEqual('dispatcher', self.state()['role'])
        code, out = self.cli('role', '--session-id', self.sid, '--role', 'implementer', '--reason', 'now builds UI')
        self.assertEqual(0, code, out)
        self.assertNotIn('role', self.state())
        out = self.event('UserPromptSubmit', prompt='这个UI有问题，修一下')
        self.assertIn(gate.MARK, out['hookSpecificOutput']['additionalContext'])

    def test_begin_drops_dispatcher_role(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        m = self.root / 'new' / 'gui-evidence.json'
        code, out = self.cli('begin', '--session-id', self.sid, '--manifest', str(m), '--name', 't', '--view', 'main')
        self.assertEqual(0, code, out)
        self.assertNotIn('role', self.state())
        self.assertTrue(self.state()['active'])

    # ---- independent review round 1 findings ----
    def test_report_exemption_never_covers_task_with_ledger(self):
        for path in ['C:/web/app/reports.html', 'C:/proj/KB/产出-数据分析/dash/index.html', 'D:/w/汇总.html']:
            out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': path})
            self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'], path)

    def test_report_name_needs_word_boundary(self):
        self.assertFalse(gate.report_html('C:/web/app/preview.html'))
        self.assertFalse(gate.report_html('C:/web/app/summarycard.html'))
        self.assertTrue(gate.report_html('C:/web/app/summary-card.html'))
        self.assertTrue(gate.report_html('D:/x/weekly_reports.html'))
        self.assertTrue(gate.report_html('--out=KB/产出-x/index.html'))
        gate.write(gate.session_path(self.sid), {'active': True, 'paused': False})
        out = self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'C:/web/app/preview.html'})
        self.assertEqual('deny', out['hookSpecificOutput']['permissionDecision'])

    def test_no_redeclare_after_revocation(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        self.event('PreToolUse', tool_name='Write', tool_input={'file_path': 'D:/x/page.prefab'})
        self.assertEqual(1, self.declare())
        self.assertTrue(self.state()['active'])
        self.assertNotIn('role', self.state())

    def test_dispatcher_bash_heuristic_does_not_revoke(self):
        gate.write(gate.session_path(self.sid), {})
        self.declare()
        self.assertEqual({}, self.event('PreToolUse', tool_name='Bash',
            tool_input={'command': 'python -c "r = requests.get(u); r.text = \'x\'"'}))
        self.assertEqual('dispatcher', self.state()['role'])

    def test_corrupt_state_and_audit_log(self):
        gate.session_path(self.sid).write_text('[]')
        self.assertEqual({}, self.event('Stop', last_assistant_message='界面已完成。'))
        self.assertEqual(0, self.declare())
        rows = (gate.STORE / gate.AUDIT).read_text(encoding='utf-8').strip().splitlines()
        self.assertEqual('dispatcher', json.loads(rows[-1])['role'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
