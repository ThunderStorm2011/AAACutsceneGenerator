import sys, importlib
sys.path.insert(0, r"C:/Users/rishi/Downloads/AAACutscene/UnrealPlugin/LocalCutsceneDirector/Content/Python")
import director_menu
importlib.reload(director_menu)
director_menu._save_then_render("1080")
