"""Deterministic guards, identity, transcript and non-global console transport tests."""
import unittest

from plain_console import plain_command, prompt_state
from send_plain import turn_state, matched_user, final


class Guards(unittest.TestCase):
    def test_plain_filter(self):
        for text in ['agy.exe', '"C:\\a b\\agy.exe" --dangerously-skip-permissions', 'agy.exe --resume abc']:
            self.assertTrue(plain_command(text), text)
        for text in ['agy.exe acp', 'agy.exe --acp', 'agy.exe -p hi', 'agy.exe --prompt=x', 'agy.exe -phello']:
            self.assertFalse(plain_command(text), text)

    def test_empty_and_draft_editor(self):
        self.assertTrue(prompt_state(['─'*50, '> ', '─'*50], 2, 1)['input_empty'])
        for row, x in [('> draft', 7), ('> ', 1), ('continued draft', 15)]:
            self.assertFalse(prompt_state(['─'*50, row, '─'*50], x, 1)['input_empty'])
        self.assertFalse(prompt_state(['> '], 2, 0)['input_empty'])

    def test_busy_at_empty_prompt(self):
        self.assertTrue(prompt_state(['Working...', '─'*50, '> ', '─'*50], 2, 2)['screen_busy'])

    def test_only_final_answer_is_idle(self):
        self.assertEqual(turn_state([{'type':'USER_INPUT','status':'DONE'}]), 'busy')
        self.assertEqual(turn_state([{'type':'PLANNER_RESPONSE','status':'DONE','tool_calls':[{}],'content':'planning'}]), 'busy')
        done = {'type':'PLANNER_RESPONSE','status':'DONE','content':'finished'}
        self.assertEqual(turn_state([done, {'type':'SYSTEM_MESSAGE','status':'DONE'}]), 'idle')
        self.assertEqual(turn_state([]), 'unknown')

    def test_matching_exact_dispatch_line(self):
        text = '读 C:\\隔离 测试\\task.md 并按要求执行（leader 派单）'
        self.assertEqual(matched_user([{'type':'USER_INPUT','content':'<USER_REQUEST>\n'+text+'\n</USER_REQUEST>'}],text),0)
        self.assertIsNone(matched_user([{'type':'GENERIC','content':text}],text))

    def test_escaped_path_and_repeated_prompt_do_not_match_old_turn(self):
        text = '读 C:\\test\\task.md 并按要求执行（leader 派单）'
        logged = text.replace('\\', '\\\\')
        rows = [{'step_index':0,'type':'USER_INPUT','content':logged},
                {'step_index':4,'type':'USER_INPUT','content':logged}]
        self.assertEqual(matched_user(rows,text,1),1)
        self.assertIsNone(matched_user(rows,text,5))

    def test_async_command_progress_is_not_a_terminal_turn(self):
        from send_plain import terminal_steps
        rows = [{'step_index':0,'type':'USER_INPUT','status':'DONE'},
                {'step_index':1,'type':'GENERIC','status':'RUNNING',
                 'content':'Tool is running as a background task with task id: session/task-1'},
                {'step_index':2,'type':'PLANNER_RESPONSE','status':'DONE','content':'Still waiting'}]
        self.assertEqual(terminal_steps(rows), ([], 'busy'))
        rows.append({'step_index':3,'type':'SYSTEM_MESSAGE','status':'DONE',
                     'content':'Task id "session/task-1" finished with result:\nCommand exited with code 0.'})
        self.assertEqual(turn_state(rows),'busy')
        rows.append({'step_index':4,'type':'PLANNER_RESPONSE','status':'DONE','content':'BUSY_DONE'})
        self.assertEqual([x['step_index'] for x in terminal_steps(rows)[0]],[4])
        self.assertEqual(turn_state(rows),'idle')


if __name__ == '__main__':
    unittest.main(verbosity=2)
