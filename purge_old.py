"""Run inside Unreal: removes old generated films, part imports and garment meshes from the CutsceneTest project.
Only /Game/GeneratedCutscenes and the garment meshes are touched. Set KEEP_FILM to the film name you still need."""
import re
import unreal
EAL = unreal.EditorAssetLibrary
KEEP_FILM = "nf13"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.new_level("/Game/GeneratedCutscenes/Maps/Empty_Level")        # leave any film map first, so its assets can be deleted
for base in ("/Game/GeneratedCutscenes", "/Game/GeneratedCutscenes/Maps"):
    for path in EAL.list_assets(base, recursive=False, include_folder=False):
        leaf = path.split("/")[-1]
        if re.match(r"(LS_)?(film_[sv]\d+|nf\d+)_", leaf) and not re.match(r"(LS_)?" + re.escape(KEEP_FILM) + "_", leaf):
            EAL.delete_asset(path.split(".")[0])
if EAL.does_directory_exist("/Game/GeneratedCutscenes/Parts"):
    EAL.delete_directory("/Game/GeneratedCutscenes/Parts")
