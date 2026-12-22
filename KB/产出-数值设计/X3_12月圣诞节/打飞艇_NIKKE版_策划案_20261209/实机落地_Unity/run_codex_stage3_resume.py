import subprocess, sys, os, shutil
B = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity"
prompt = open(os.path.join(B, "codex_stage3_resume_addendum.md"), encoding="utf-8").read()
out_path = os.path.join(B, "Stage3_画面还原_报告.md")
log_path = r"E:\CodexTemp\xmas_cannon_stage3\codex_stdout_resume.log"
codex = shutil.which("codex") or shutil.which("codex.cmd")
cmd = [codex, "exec", "resume", "-m", "gpt-6.2-sol", "--dangerously-bypass-approvals-and-sandbox", "--skip-git-repo-check",
       "-o", out_path, "01a27247-b0ba-7322-9367-65d08930c64a", "-"]
env = os.environ.copy(); env["PYTHONIOENCODING"] = "utf-8"
with open(log_path, "a", encoding="utf-8") as lf:
    p = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", stdout=lf, stderr=subprocess.STDOUT, env=env)
sys.exit(p.returncode)
