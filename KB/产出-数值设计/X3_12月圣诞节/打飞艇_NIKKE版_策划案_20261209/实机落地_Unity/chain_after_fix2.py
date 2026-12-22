import subprocess, time, os
B = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity"
def alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
    return "python" in out.lower()
while alive(205316): time.sleep(30)
import shutil
r = os.path.join(B, "Stage4_优化_报告.md")
if os.path.exists(r): shutil.copy2(r, os.path.join(B, "Stage4_优化_报告_返工6条.md"))
subprocess.run(["python", os.path.join(B, "run_codex_stage4_combo.py")])
