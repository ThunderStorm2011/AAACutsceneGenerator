"""Run inside Unreal: starts bench.py in the background with the server's python."""
import subprocess
ROOT = "C:/Users/rishi/Downloads/AAACutscene/"
subprocess.Popen([ROOT + "ai_director_server/.venv312/Scripts/python.exe", ROOT + "bench.py"], cwd=ROOT,
                 stdout=open(ROOT + "bench/bench_log.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000 | 0x00000008)
