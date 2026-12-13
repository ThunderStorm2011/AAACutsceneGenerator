"""Run inside Unreal: re-plans the world and re-applies the lighting look of film_out.json (no model call)."""
import subprocess
ROOT = "C:/Users/rishi/Downloads/AAACutscene/"
PY = ROOT + "ai_director_server/.venv312/Scripts/python.exe"
out = ""
for script, args in (("refresh_world.py", [ROOT + "film_out.json", ROOT + "film_request.json"]), ("refresh_look.py", [ROOT + "film_out.json"])):
    r = subprocess.run([PY, script] + args, cwd=ROOT + "ai_director_server", capture_output=True, text=True, creationflags=0x08000000)
    out += r.stdout + "\n" + r.stderr + "\n"
open(ROOT + "run_look_out.txt", "w").write(out)
