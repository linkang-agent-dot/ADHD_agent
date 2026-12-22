# 照 agy 的后台起 codex 做法（12-01 Stage2B 范本）：无头 codex exec，prompt 从 stdin 喂，stdout 落 log
import subprocess, sys, os, shutil
B = r"C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity"
prompt_path = os.path.join(B, "codex_stage2_resume_prompt.md")
out_path = os.path.join(B, "Stage2_报告.md")
log_path = r"E:\CodexTemp\xmas_cannon_stage2\codex_stdout_resume.log"
prompt = open(prompt_path, encoding="utf-8").read()
codex = shutil.which("codex") or shutil.which("codex.cmd")
if not codex:
    print("ERROR: codex not found", file=sys.stderr); sys.exit(2)
cmd = [codex, "exec", "-m", "gpt-6.2-sol", "-s", "danger-full-access", "--skip-git-repo-check",
       "-C", r"E:\CodexTemp\xmas_cannon_stage2", "-o", out_path, "-"]
env = os.environ.copy(); env["PYTHONIOENCODING"] = "utf-8"; env["GIT_LFS_SKIP_SMUDGE"] = "1"
print("Launching:", " ".join(cmd), flush=True)
with open(log_path, "a", encoding="utf-8") as lf:
    p = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", stdout=lf, stderr=subprocess.STDOUT, env=env)
print("Exit code:", p.returncode, flush=True)
if os.path.exists(out_path): print("Report bytes:", os.path.getsize(out_path), flush=True)
sys.exit(p.returncode)
