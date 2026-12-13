import subprocess, os
D = "C:/Users/rishi/Downloads/AAACutscene"
OUT = D + "/setup_venv_out.txt"
log = []
def run(cmd, cwd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, creationflags=0x08000000)
    log.append(" ".join(cmd) + "\n" + r.stdout[-800:] + r.stderr[-800:])
    open(OUT, "w").write("\n---\n".join(log))
    return r.returncode
sd = D + "/ai_director_server"
if not os.path.exists(sd + "/.venv312"):
    run(["py", "-3.12", "-m", "venv", ".venv312"], sd)
py = sd + "/.venv312/Scripts/python.exe"
run([py, "-m", "pip", "install", "-q", "-r", "requirements.txt"], sd)
log.append("DONE")
open(OUT, "w").write("\n---\n".join(log))
