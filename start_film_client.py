"""Run inside Unreal: starts film_client.py in the background with the server's python (so the editor is not blocked while the model writes the film)."""
import subprocess
ROOT = "C:/Users/rishi/Downloads/AAACutscene/"
subprocess.Popen([ROOT + "ai_director_server/.venv312/Scripts/python.exe", ROOT + "film_client.py", ROOT + "film_request.json", ROOT + "film_out.json"],
                 cwd=ROOT, creationflags=0x08000000 | 0x00000008)
open(ROOT + "start_film_client_out.txt", "w").write("started")
