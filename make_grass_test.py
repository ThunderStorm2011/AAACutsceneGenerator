"""Makes film_grass.json: scene 1 of film_out.json moved to a daytime park, to check grass, ground and trees."""
import json, random, sys
sys.path.insert(0, "ai_director_server")
import ai_director as ad
import film, film_schema as FS
film.AD = ad
f = json.load(open("film_out.json"))
req = film.FilmRequest(**json.load(open("film_request.json")))
film.set_wear(req)
plan = FS.FilmPlan.model_validate(f["plan"])
sc = plan.scenes[0]
sc.env, sc.time_of_day = "park", "day"
data = f["scenes"][0]
cs = data["cutscene"]
data["environment"] = film.environment_look(sc, random.Random(3))
outline = {"name": sc.name, "env": "park", "time_of_day": "day", "entities": [e.model_dump() for e in sc.entities], "events": []}
world, _ = film.WP.plan_world(0, outline, cs, req.fps, cs["duration_frames"], seed=req.seed)
for k in ("movers", "events", "lights"):
    world[k] = []
data["world"] = world
f["scenes"] = [data]
f["plan"]["scenes"][0]["env"] = "park"
text = json.dumps(f)
open("film_grass.json", "w").write(text.replace("/sessions/rcw-01na5zsxxxfrpxtz6zbtxbdb/mnt/Downloads", "C:/Users/rishi/Downloads"))
import collections
print(collections.Counter(s["style"] for s in world["statics"]), data["environment"].get("ground"))
