# AAACutscene - local AI cutscene director (no cloud)

Dialogue script + mood -> local LLM -> cinematography + animation JSON -> Level Sequence in Unreal.

```
AAACutscene/
├── start_server.bat                     # double-click: sets everything up once, then starts the AI Director
├── ai_director_server/                  # runs outside Unreal
│   ├── schema.py                        # the strict JSON format
│   ├── ai_director.py                   # server + LLM call + camera and animation maths + VRAM unload
│   ├── set_planner.py                   # the AI picks the room's parts, code places them with no collisions
│   ├── voice.py                         # offline voice (Piper): line timing and when each sound happens (no audio is played)
│   ├── lipsync.py                       # words -> mouth shapes, emotion face, blinks, eye movement
│   ├── test_offline.py                  # tests that need no GPU / Ollama / Unreal
│   └── requirements.txt
├── UnrealPlugin/LocalCutsceneDirector/Content/Python/
│   ├── my_scene.py                      # <- YOU EDIT THIS: script, mood, positions, entrances, camera moves, voices
│   ├── director_menu.py / init_unreal.py# the "Cutscene Director" menu in Unreal's top bar
│   ├── render_movie.py                  # renders the frames (and the speech as a .wav)
│   └── ue5_cutscene_builder.py          # builds the sequence inside Unreal
└── examples/sample_cutscene.json        # ready-made timeline to test the Unreal side alone
```

Nothing outside this folder is touched. (The server's Python environment is created inside it, in `ai_director_server\.venv312`. It uses Python 3.12 because the voice engine has no builds for newer Python yet. Voices download into `voices\`, speech files into `cache\voice\`.)

## Starting from a fresh clone

The repo holds the code, the Unreal project settings, the final film and the benchmark. Everything else is rebuilt on the first run.

1. Clone to `C:\Users\rishi\Downloads\AAACutscene`. The scripts use that path (about 30 places). To clone somewhere else, search and replace `C:/Users/rishi/Downloads/AAACutscene` in the `.py`, `.bat` and `film_args.json` files.
2. Install Ollama and run `ollama pull qwen3.5:122b-a10b-q4_K_M` (about 81 GB).
3. Double-click `start_server.bat`. It makes the Python 3.12 environment (`ai_director_server\.venv312`), installs the packages and starts the server on 127.0.0.1:8765. The Piper voices download into `voices\` the first time they are needed.
4. Unreal 5.9: in the Epic Games Launcher, open the 5.9 options, choose "Manage modules and plugins", and turn on "MetaHuman Creator core data". Without it, characters stand in an A-pose.
5. Make a new Unreal 5.9 project folder and copy `unreal_project\CutsceneTest.uproject` and `unreal_project\Config\` into it. These hold the plugins and render settings (Lumen, ray tracing, Substrate, skin cache). Open the project. The MetaHuman cast, clothes, sets and textures are generated on the first run.
6. Make a film: send a story with `film_client.py film_request.json film_out.json` (or the Cutscene Director menu), then run `py "C:/Users/rishi/Downloads/AAACutscene/run_film.py"` in Unreal's Cmd box. Settings are in `film_args.json`. Renders go to the project's `Saved\MovieRenders`, and `make_film_video.py` joins them into an mp4.

Not in the repo (rebuilt automatically): `.venv*`, `cache\`, `Exports\`, the voice models, logs and the old 5.8 backup. See `.gitignore`.

Final results: `BENCHMARK.md`. Final film: `video/Nightfall_Justice_1080p.mp4`. `film_out.json` is the film file that made it.

## The one-click way (use this)

1. Start Unreal with your project. In the Output Log (Cmd box) run once per editor start:
   `py "C:/Users/rishi/Downloads/AAACutscene/UnrealPlugin/LocalCutsceneDirector/Content/Python/director_menu.py"`
   A **Cutscene Director** menu appears in the top bar.
2. **Edit scene (script, mood...)** opens `my_scene.py`. Change the script, mood, positions, voices, then save.
3. **Generate + render (1080p preview)** does everything: starts the AI server if needed (and restarts it after an update), plans the
   scene and the room, builds it, saves, and renders. **4K film look** uses the path tracer (slower, best quality).
   **Generate cutscene** builds without rendering. **Render current cutscene** only renders what is open.
4. Frames land in `CutsceneTest\Saved\MovieRenders\<sequence name>\`. To make a movie:
   `ffmpeg -framerate 24 -i NAME.%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4`

**The model.** The director uses Qwen3.5-122B (4-bit, 81 GB) through Ollama, on CPU and RAM only so Unreal keeps all the GPU memory.
A plan takes about 5 minutes. For a faster, smaller model set `DIRECTOR_MODEL` (for example `qwen3:30b-a3b-instruct-2507-q8_0`).

**Speech timing and lips.** A local Piper voice works out how long each line takes to say (matched to the emotion), so the scene is timed to
real speech and the lips can follow the words. The cutscene has **no voice audio**; set `PLAY_SPEECH = True` in `my_scene.py` only if
you want the spoken audio too. Pick timing voices in `VOICE_PER_CHARACTER`, or `VOICE = False` for plain word-count timing.

**Faces and lip-sync.** For every line the server works out the mouth shape at each moment from the words themselves (and from the
voice's sound timing, when available), then adds the emotion on the face (brows, eyes, cheeks), blinks and small eye movements.
This is written into the cutscene file as standard face curves. In Unreal, `face_anim.py` turns them into a face animation that plays on
each character's face. It needs MetaHuman characters (a mannequin has no face, so it is skipped and the cutscene still builds):
1. Menu **Cutscene Director > Turn on MetaHuman faces (one time)** (backs up your `.uproject` first), then restart the editor.
2. Sign in to Epic in the editor and make or download your MetaHumans (MetaHuman Creator). Put them in `/Game/MetaHumans/<Name>/BP_<Name>`.
3. Generate as usual. Characters use the MetaHumans found there, one each. Or set `METAHUMANS = {"DETECTIVE": "/Game/MetaHumans/Ada/BP_Ada"}` in `my_scene.py`.
Set `FACES = False` to skip face animation.

## What you get

- **Character animation.** Characters can walk in (footsteps, turning to face the other person), then hold a posture and gesture by emotion: angry leans in and nods hard, afraid leans back and trembles, sad slumps, happy bounces, surprised jumps. Listeners idle and breathe. With the Third Person mannequin (or your own skeletal meshes) you can also play real idle / walk / talk clips.
- **Dynamic camera.** Every shot can move: `push_in`, `pull_out`, `dolly_left`, `dolly_right`, `orbit`, `crane_up`, `handheld`, or `static`. The camera keeps aiming at the subject and focus follows their face. The AI picks moves to match the emotion, and you can force any move on any shot.
- **Your variables.** Set where characters stand, where they enter from, who they look at, and the camera move for each shot in `my_scene.py`. Anything you set wins over the AI, and cameras and lights adapt to your positions.
- VRAM: the model is unloaded from the GPU as soon as the plan is made, so Unreal gets all 16 GB.

## Run it

1. Double-click `start_server.bat`. First time only: it downloads the model (Qwen3.5-122B, about 81 GB; set `DIRECTOR_MODEL` to use another one) and installs Python packages. Leave the window open.
   (Needs Ollama from https://ollama.com/download and Python 3.10+.)
2. Open your Unreal project (5.5+). Enable the plugins **Python Editor Script Plugin**, **Sequencer Scripting** and **Editor Scripting Utilities** if they aren't on, and restart. Then **File > New Level > Empty Level**.
3. **Window > Output Log**. Make sure the box at the bottom-left says `Cmd`, then run:

```
py "C:/Users/rishi/Downloads/AAACutscene/UnrealPlugin/LocalCutsceneDirector/Content/Python/my_scene.py"
```

The editor stays usable while the AI thinks. When it finishes, the sequence opens in Sequencer. Press Space to play. The asset is saved in `Content/GeneratedCutscenes/`, the actors are in the Outliner folder `CutsceneDirector/<name>`. Save the level (Ctrl+S) so the sequence keeps its actors.

To change the scene: edit `my_scene.py`, save, run the same command again.

No plugin install is needed, so none of your project files change. (Only exception: to render a movie with `render_movie.py` you must tick **Movie Render Queue** in Edit > Plugins and restart.) (Optional: copying `UnrealPlugin\LocalCutsceneDirector` into `<YourProject>\Plugins\` makes the scripts importable everywhere.)

## Try these in my_scene.py

```python
CHARACTER_POSITIONS = {"DETECTIVE": (0, -150), "SUSPECT": (0, 150)}
ENTER_FROM = {"SUSPECT": (0, 900)}            # suspect walks in through the door
CAMERA_MOVES = {1: "crane_up", 3: "orbit"}    # shot 1 rises, shot 3 circles the speaker
```

## Test pieces alone

- Server logic, no GPU needed: `ai_director_server\.venv312\Scripts\python -m pytest -q` (after step 1 has run once).
- Unreal side without the server, in the Output Log (Python mode):
  `import ue5_cutscene_builder as cb; cb.build_from_file(r"C:/Users/rishi/Downloads/AAACutscene/examples/sample_cutscene.json")`
  (run `import sys; sys.path.append(r"C:/Users/rishi/Downloads/AAACutscene/UnrealPlugin/LocalCutsceneDirector/Content/Python")` first)
- Check the server: open http://127.0.0.1:8765/health in a browser. `loaded_in_vram` should be empty when idle. `ollama ps` shows the same.

## Troubleshooting

| Message in Unreal's Output Log | Fix |
|---|---|
| `Cannot reach the AI Director server` | Run `start_server.bat` and leave it open. |
| `Ollama is not running` | Start the Ollama app. |
| `could not set '<property>'` warning | An engine property name differs in your version. The build continues; tell me the property name and I'll fix it. |
| Real character doesn't animate | Check the asset paths in `my_scene.py` (right-click asset > Copy Reference). The animation must match the mesh's skeleton. |

## Tuning

Server settings are environment variables (`DIRECTOR_MODEL`, `DIRECTOR_PORT`, `OLLAMA_URL`). Lens ranges, framing and light colours are tables at the top of `ai_director.py` (`SHOT_RULES`, `ALLOWED_MOVES`, `LIGHT_PRESETS`). Body language per emotion is `EMOTION_POSE`.


## Quality upgrades (added after the first working run)

- **Real characters**: the Third Person mannequins (Manny and Quinn) are found and animated (idle, walk) automatically.
- **A set**: `SET_STYLE` in `my_scene.py`. A room is built around the cameras with a door, table, lamp and mirror.
- **Haze and film look**: `HAZE`, `EXPOSURE_BIAS` in `my_scene.py`. Volumetric fog, grain, vignette, bloom.
- **Press the big Play button**: the scene now has an auto-playing Level Sequence actor, and an unsaved level is saved as a map.
- **Render it**: after building, run `render_movie.py` (same folder). 4K path-traced frames go to the project's `Saved/MovieRenders`.
  Quick test: set `WIDTH, HEIGHT = 1920, 1080` and `SAMPLES = 16` in that file first.
- Each build deletes the previous build's actors (everything in the `CutsceneDirector` outliner folder). Ctrl+Z brings them back.
- **The set is now detailed**: floor with tile grout, dark panelling and rail, skirting, crown trim, a ceiling tile grid with light panels,
  vent, conduit, a door with frame and handle behind whoever walks in, clock, one-way mirror, steel table with props, hanging lamp.
  Surfaces use procedural materials (colour and roughness vary across them). Walls are one-sided, so a camera can sit outside a wall.
  For a hand-made environment from Fab, set `SET_STYLE = "none"` in `my_scene.py` and build your scene around the origin.

## The AI now builds the room (generated set)

The room is no longer hand-built. With `SET_STYLE = "generated"` (the default in `my_scene.py`) the pipeline is:

1. The local model makes the cutscene as before.
2. Right after, the server's `/set` call asks the same model what the room should contain, choosing only from the parts your 3D generator
   already made (`AAAGAME\gen3d_parts`, read only). Code places them with no overlaps and keeps the characters, the walk-in path and
   the camera sightlines clear.
3. Unreal imports each part's `.glb` the first time (into `/Game/GeneratedCutscenes/Parts`) and places it. Sizes come from the plan.
   Floor and walls use your `AAAGAME\refs` textures.
4. Anything the model wanted that you don't have yet is written to `set_requests.txt` as ready-to-run `gen_part.py` lines.

If the glb import fails, turn on the glTF Importer plugin (Edit > Plugins). If furniture faces the wrong way, change `PART_FRONT_YAW` (90, 180, 270).
The old hand-built rooms are still there with `SET_STYLE = "interrogation_room"`. This part has not been run in Unreal yet.

## Natural walking (footstep gait)
Characters no longer play a looped walk clip. `gait.py` plans real footsteps along the path the AI chose: a foot stays planted until the body has
moved far enough, then swings to its next spot, so feet never slide. Speed sets the step length and cadence, turns are taken as steps on the spot,
and the hips, spine, head and arms follow the steps. `body_performance.py` solves the legs with IK and bakes the result into `BODY_<name>`.
Nothing is specific to one scene: whatever path the model writes gets its own footsteps.

## Export to Unreal, Unity, Blender, Maya and Cinema 4D
Menu: **Cutscene Director -> Export for Unity / Blender / Maya / Cinema 4D** (or run `export_package.py` in the Output Log Cmd box).
It exports the cutscene you built last to `Exports/<cutscene name>/`:
- `<name>.fbx`: all cameras (focal length, film back, focus distance), every character's full skeleton including the face joints, clothes; baked at the sequence frame rate
- `set/<name>_set.fbx`: the room and props with their lights
- `characters/<NAME>/`: rigged mesh FBX, body animation FBX, ARKit face weights (csv + json)
- `timeline/`: `cutscene.json`, `shots.csv`, `dialogue.csv`, `markers.csv`, `lights.json`
- `scripts/`: `blender_setup.py` and `maya_setup.py` build the camera cuts after import
- `interchange/`: the same cutscene as glTF (`.glb`) and USD (`.usd`), made automatically when Blender is installed (else run `scripts/blender_convert.py`)
- `README.md`: the exact import steps for each program
The export now runs by itself after every build (set `AUTO_EXPORT = False` in `director_menu.py` to turn that off).
Not carried by FBX: hair and cloth simulation, Unreal material graphs (meshes keep their base colour textures).

## Feet stay planted (body mesh offsets)
Unreal plays every bone except the pelvis with the character's own mesh proportions, so the walk is now planned with the real leg lengths
of each MetaHuman (read from its body mesh when the cutscene is built). Checked by importing the export in Blender and measuring:
a planted foot slides about 1 cm per step (it was about 5 cm). `scripts/analyze_export.py <file.fbx>` (needs `pip install bpy`) repeats that check on any export.

## Long films (up to 5 minutes) with trees, cars, crashes and pets
Say what the film is about and how long it should be. The model writes an outline of scenes, then each scene gets its own cutscene
and its own outdoor world. Nothing is merged into one giant timeline: every scene is a normal Level Sequence in its own level, rendered
on its own, and the scenes are joined at the end (this keeps Unreal fast and every scene editable).

How it works (the same plain steps every time):
1. `POST /film` with `{"logline": "...", "minutes": 5, "mood": "..."}` (see `film_request.json`). The server answers with a job id; poll `GET /film/<id>` and add `?result=true` when it says done.
2. The model writes the outline: who is in it, and for each scene where it happens, the time of day, the weather, and what is in it (trees, cars, a dog, a crash).
3. Talking scenes get their dialogue and camera work from the normal director. Action scenes (a drive, a crash) are planned by code.
4. `world_planner.py` places the road, pavement, houses, trees, lamp posts, parked cars, driving cars and pets, keeps trees out of the cameras' way, and moves cars and pets along real paths. A crash is a small physics step (impact, spin, dented body, debris, camera shake).
5. `ue5_film_builder.py` builds one level and one Level Sequence per scene, with its own sun, sky, fog and a fixed exposure for the time of day, and can start the renders.
6. `make_film_video.py` joins the rendered scenes into one mp4.

Files:
- `ai_director_server/film.py`, `film_schema.py` - outline + scene generation and the `/film` job API
- `ai_director_server/world_planner.py` - world layout, car/pet motion, crash
- `ai_director_server/assets_proc.py` - makes the car, tree, house, lamp post, dog, cat and debris meshes (.glb) with no downloads
- `UnrealPlugin/.../ue5_world_builder.py`, `ue5_film_builder.py` - build the world and the scenes in Unreal
- `start_server_bg.py` (run in Unreal) starts the server in the background, `film_client.py` asks it for a film and saves `film_out.json`, `run_film.py` + `film_args.json` build and render a film file in Unreal, `make_film_video.py` joins the renders

Details that are handled for you: pets (a dog or cat named in the story) are animals that follow their owner, never speaking characters; a person who drives is out of sight while the car moves and steps out beside it when it stops; the lighting rig on faces scales with the scene's exposure so faces stay readable in bright sun; the camera never frames a person who is inside a car.

Notes: the film has no voice audio (lips only), like every other cutscene. Exposure values for dawn, day, dusk and night are fixed per scene so brightness never pumps between cuts; they are set in `TOD_LOOK` in `film.py`.

## Realistic procedural assets (trees, cars, pets, houses)
Everything is still made by code with no downloads. Each asset is now a proper textured model:
- Textures are drawn by code (`ai_director_server/proc_textures.py`): bark, leaves, pine needles, siding, brick, shingles, concrete, tyre rubber, fur and wood. Each has a colour, roughness/occlusion and normal map, so it works in Unreal, Blender and Cinema 4D without edits.
- Leaves and needles are cut-out cards. In Unreal the builder re-parents their materials to the glTF "Mask" material so the cut-out works (`_fix_masked_materials`).
- Cars have glass, door seams, lights, plates, mirrors, clear-coat paint, spoked wheels and brake discs. Pets have a body, head, tail and four legs that swing. Houses have framed windows, a porch, chimney and overhanging roof.
- Bump `VERSION` in `assets_proc.py` whenever a generator changes so cached files rebuild.
- `python refresh_assets.py film_out.json` rebuilds every asset of a saved film with the newest generators, no model call needed.
- `python sheet.py out.jpg tree:pine:x car:sedan:red` makes a quick preview image of assets.
- `make_film_video.py` reads frames one by one and keeps finished scenes, so it can be re-run if it stops half way.

## World quality pass (lighting, ground, scenery, clothes)
- **Sun direction:** `film.py` `aim_sun` puts the sun to the side of the opening camera (50 degrees by day, 68 at dawn/dusk), so faces and fronts of buildings catch light. Dawn and dusk are much brighter than before (`TOD_LOOK`).
- **Ground:** `ai_director_server/ground_textures.py` makes colour, normal and roughness maps for grass, road, pavement, dirt, gravel, sand and kerb (cache/ground, made once). `ue5_world_builder.py` turns them into one material per surface with a finer normal layer and big soft colour patches.
- **Scenery:** `world_planner.py` `DEFAULT_SCENERY` and `TUFTS` give every place a sensible amount of trees, bushes, rocks and small clumps, even when the outline says little.
- **Clothes:** Epic's shorts are hidden when the long trousers go on, and the trousers start under the shirt (`metahuman_clothes.py`, `HIP_LINE`, `GARMENT_VERSION`).
- **Fixing a finished film without the model:** `run_look.py` (run it in Unreal) re-plans the world (`refresh_world.py`) and re-applies lighting (`refresh_look.py`) on `film_out.json`; dialogue, cameras and acting stay.
- **Cleaning old assets:** `purge_old.py` (run in Unreal) deletes old film maps, part imports and old garment meshes from the CutsceneTest project.


## Clothes: waist fix (film_v11)
The MetaHuman body mesh has no skin between the thigh tops (about 77 cm) and the shirt hem (about 94 cm); Epic's shorts cover that area.
Hiding the shorts therefore left a see-through waist. `metahuman_clothes.py` now copies Epic's shorts into the trousers garment
(`_waist_piece`, same fabric, `GARMENT_VERSION = "_v7"`), so the trousers run from the shirt hem to the shoes.
`run_film.py` now reloads the builder modules on every run, so code changes take effect without restarting Unreal.
`make_film_video.py` decodes frames with OpenCV (needs `cv2`, `numpy`) and pipes raw pixels to ffmpeg. A frame that is cut short on disk
is replaced by the previous one.


## Story films: talk, car hit, shootout (violence stays non-graphic)
- **Story scenes** (`ai_director_server/action_story.py`): the model's outline can ask for a `hit` (two people talk, one steps into the road, a car hits them, they fall and stay down) and a `shootout` (one survivor against up to three gunmen, with aiming, muzzle flashes and falls). The code builds the acting, the car, the guns and the cameras; the model only writes the story and the talk.
- **Limbs and bodies:** arms are kept clear of the torso (`clear_arms` in `body_performance.py`), and falls, aiming and gun holds are posed by code in `body_performance.py`. Guns attach to the hand bone (`attach_to_character` in `ue5_world_builder.py`).
- **Muzzle flash:** a small emissive flare mesh and a short point light per shot. They are hidden between shots by scaling the flare to nothing, not by moving it away (a far-away jump showed as a motion-blur streak).
- **Lighting:** dusk and night were too dark to read. `TOD_LOOK` in `film.py` has brighter values, street lamps are boosted to match the exposure (`boost_lamps`), and the night face rig is stronger (`finish_lighting`). Dusk uses a softer sun and a fuller sky so walls do not blow out to orange.
- **Clothes:** the trousers copy Epic's body corrective animation (`post_process_anim_blueprint`) so skin does not bulge through; the hip piece from Epic's shorts and the trousers use the same plain cloth (`M_CutsceneFabricFlat`) so they match. `GARMENT_VERSION` is bumped when the shape changes.
- **Fixing a saved film without the model:** `python refresh_look.py film_out.json` (lighting), `python refresh_shots.py film_out.json` (re-aims the car impact camera), `python refresh_assets.py film_out.json` (rebuilds assets).
- **Testing a short piece:** put `"only": [scene index]` and `"ranges": {"scene index": [first frame, last frame]}` in `film_args.json`, then run `run_film.py` in Unreal.

## No camera shake, lived-in places (defaults)

**Camera shake is off.** The cameras are steady unless the request says shake, shaky, handheld, found footage, earthquake or
documentary style. Crashes and gunfire do not shake the camera by default either. `film.py` (`set_shake`) turns it on, and
`refresh_shots.py film_out.json --calm` removes baked shake from a saved film.

**Places look used.** Walls, roofs, trim and ground get dirt, rain streaks, scuffs and chips (`proc_textures.py`, `ground_textures.py`).
Buildings get a dirty foot, drip stains under windows, cracks, posters, tags, downpipes, window air-conditioners, shop windows
and awnings. The ground gets oil stains, cracks, puddles, litter and manholes. Against the buildings there are dumpsters,
bags, crates, boxes and pallets; kerbs get bins and hydrants; streets and car parks get parked cars (`world_planner.py`, `wear_world`).
Say clean, pristine, spotless, immaculate, minimal, sterile, untouched or showroom in the request to turn all of this off.
To add the wear to an already saved film: `python refresh_wear.py film_out.json film_request.json` (cars, crashes and acting stay as they are).

## 3D ground, grass and facades

- Ground textures (`ground_textures.py`) are drawn from real parts: stones in asphalt, pavement slabs with joints and cracks, pebbles, soil clods, grass blades, sand ripples. Each also gets a height map.
- Grass and weeds are real geometry (`grass` and `weed` props, 34-56 curved blades per clump), scattered densely on grass scenes and along kerbs and building feet in streets.
- Buildings have raised pilasters, floor bands, shop cornice, window lintels and frames, and a wider mix of wall materials (brick, dark brick, yellow brick, concrete, grey panels, stucco colours).
- Clean/pristine requests still switch the wear off.

## Trousers and night light

- Trousers are pushed out 3.2 cm from the body (was 1.8), so skin no longer shows through at bent thighs in falling poses.
- Night scenes get a bit more moon and sky light (sun 2.4 lux, sky 0.55), so faces stay readable.

## Unreal 5.9, windows, skyline and the path tracer
- The CutsceneTest project now runs on Unreal Engine 5.9 (converted in place; a copy of the old project file and Config is in `backup_ue58_project`). The build and render scripts ran unchanged.
- Windows are now dark glass with panes, frames and a mix of lit rooms (warm, TV blue, strip light, dim lamp, orange bulb). Each scene also gets a far skyline of lit towers behind the street.
- Ground textures are version 7: stone aggregate in the asphalt, slab-by-slab pavement with joints and cracks, softer worn patches.
- `quality: "path"` in `film_args.json` renders with the path tracer (`spp` sets samples). It works in 5.9 and lights more softly, but it smears thin window frames and shop-front bars, so the normal renderer is used for the film.
- Render settings: `"1080"` = 1920x1080, `"best"` = 3840x2160 with 12 temporal samples. A full 4K film of all three scenes takes about 20 minutes.

## Round notes: MetaHuman data on 5.9, ground v8, cars, trees

- Unreal 5.9 needs the Launcher module "MetaHuman Creator core data" installed (UE 5.9.0 > Manage modules and plugins). Without it the MetaHuman animations, presets, grooms and clothing are missing and characters stand in a stiff A-pose. The editor log shows "MetaHuman Optional Content folder not found" when it is missing.
- Pavement (ground v8, `GROUND_V = "_w8"`): slabs are different lengths, joints are staggered row to row, and each slab has its own tone and height.
- Parked cars now use mostly white, silver, black and gray paint with a few muted colours. Window glass is dark dielectric glass.
- Trees use many small leaves for a fuller, less blobby crown.
- Latest full render: `MovieRenders/nf10` (4K, quality "best", about 25 minutes). `purge_old.py` keeps nf10.

## Round notes: night look, manholes, shop interiors, trees (render nf11)

- Night (`TOD_LOOK["night"]` in film.py): moon 7 lux, sky 1.0, exposure EV100 3.4, so faces, clothes and cars read in the dark. `refresh_wear.py` now also refreshes the sun, sky, fog, exposure and character light rig from this table, so saved films pick up look changes.
- Manhole covers: rusty frame, dark gap, cast-iron lid with raised ribs and a centre boss, nearly flush with the road.
- Shop windows: shelves and goods behind the glass, a ceiling strip and a darker floor strip when the shop is lit.
- Trees: more branches, one more branch level, and the crown blobs are spread over all branch tips (before, only the first branches got leaves).
- `assets_proc.py` VERSION 21. `purge_old.py` keeps nf11.

## Round notes: trouser seam fix (render nf12)

- The trouser tops stood out like boot cuffs with a strip of skin above them. The hip piece (from Epic's shorts) is now scaled 6% wider and 20% longer around its own centre and top edge, so it sits over the trouser tops for every character, men and women. (A mesh offset was tried first; it ballooned women's shorts into a box.) Settings: `WAIST_WIDEN`, `WAIST_STRETCH` in `metahuman_clothes.py`, garments `_v17`.
- `purge_old.py` keeps nf13.

## Server port 8765 and the benchmark

- Unreal 5.9 now listens on port 8000 itself (a built-in plugin), so the AI Director server moved to 127.0.0.1:8765. Every script and the plugin use the new port. Set `DIRECTOR_PORT` to change it.
- `bench.py` sends the stories in `bench/stories.json` to the running server, times each film and checks it (valid cast, shots, length within 15%). Start it from Unreal with `py ".../start_bench.py"`. Results go to `bench/results.json`, one film per story in `bench/<id>.json`.
- Final numbers (13 Dec 2026): 4 of 4 new stories passed, 8.3 min average planning, story to 4K film about 65 min, 0 hand edits. Full write-up: the "Local Cutscene Director: final benchmark" doc.
