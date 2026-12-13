"""Builds (and renders) a film JSON in the open Unreal editor. Settings in film_args.json:
{"film": "C:/.../film.json", "render": true, "quality": "1080" | "best", "only": [0, 2], "ranges": {"1": [100, 140]}}"""
import sys, os, json, importlib, traceback
sys.path.insert(0, "C:/Users/rishi/Downloads/AAACutscene/UnrealPlugin/LocalCutsceneDirector/Content/Python")
ROOT = "C:/Users/rishi/Downloads/AAACutscene/"
out = []
def P(*a):
    out.append(" ".join(str(x) for x in a))
    open(ROOT + "run_film_out.txt", "w").write("\n".join(out))
try:
    import subprocess
    subprocess.run([ROOT + "ai_director_server/.venv312/Scripts/python.exe", "ground_textures.py"], cwd=ROOT + "ai_director_server",
                   creationflags=0x08000000)               # ground textures, made once
    for name in ("ue5_film_builder", "ue5_cutscene_builder", "ue5_world_builder", "metahuman_clothes", "metahuman_cast",
                 "body_performance", "face_anim", "gait", "export_package", "render_movie"):
        sys.modules.pop(name, None)                  # Unreal keeps modules between runs: reload them so code changes take effect
    import ue5_film_builder as fb
    args = json.load(open(ROOT + "film_args.json"))
    fb.run(args, P)
    P("done")
except Exception:
    P(traceback.format_exc())
