import subprocess, sys, os, shutil

B = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity"
prompt = open(os.path.join(B, "codex_agy_r2_prompt.md"), encoding="utf-8").read()
out_path = os.path.join(B, "Stage4_AgyR2_报告.md")
log_path = r"E:\CodexTemp\xmas_cannon_stage4\codex_stdout_agy_r2.log"
codex = shutil.which("codex") or shutil.which("codex.cmd")
cmd = [
    codex, "exec", "resume",
    "-m", "gpt-6.2-sol",
    "--dangerously-bypass-approvals-and-sandbox",
    "--skip-git-repo-check",
    "-o", out_path,
    "01a2736a-6bd2-7c52-9ccf-78cc9d7379bc",
    "-"
]
env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"
with open(log_path, "w", encoding="utf-8") as lf:
    p = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", stdout=lf, stderr=subprocess.STDOUT, env=env)
sys.exit(p.returncode)
