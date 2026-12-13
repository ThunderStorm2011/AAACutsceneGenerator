"""Run inside Unreal (py "...start_server_bg.py"): starts the AI Director server in the background (no console window).
An already running server is stopped first, so every run uses the current code."""
import subprocess, urllib.request, os, time, json, re
ROOT = "C:/Users/rishi/Downloads/AAACutscene/"
log = open(ROOT + "server_log.txt", "a")
def get(path):
    try:
        return urllib.request.urlopen("http://127.0.0.1:8765" + path, timeout=3).read().decode()
    except Exception:
        return None
def stop_old():
    out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True, creationflags=0x08000000).stdout
    for line in out.splitlines():
        if ":8765 " in line and "LISTENING" in line:
            subprocess.run(["taskkill", "/F", "/PID", line.split()[-1]], capture_output=True, creationflags=0x08000000)
msg = "restarted"
api = get("/openapi.json")
if True:                                          # always a fresh start, so code changes are picked up
    if api is not None:
        stop_old(); time.sleep(3)
    py = ROOT + "ai_director_server/.venv312/Scripts/python.exe"
    subprocess.Popen([py, "ai_director.py"], cwd=ROOT + "ai_director_server", stdout=log, stderr=log,
                     creationflags=0x08000000 | 0x00000008)
    msg = "did not come up (see server_log.txt)"
    for _ in range(60):
        time.sleep(1)
        api = get("/openapi.json")
        if api and "/film" in api:
            msg = "started with /film"
            break
open(ROOT + "start_server_out.txt", "w").write(msg)
