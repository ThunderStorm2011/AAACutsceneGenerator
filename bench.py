"""Benchmark: send several different stories to the running server and time + check each film.
Run with the server's python:  python bench.py   -> bench/results.json and bench/<id>.json"""
import json, time, urllib.request
URL = "http://127.0.0.1:8765"
ROOT = "C:/Users/rishi/Downloads/AAACutscene/bench/"
def call(path, data=None):
    r = urllib.request.Request(URL + path, data=None if data is None else json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=120).read().decode())
def check(film, want_sec):
    """Simple automatic checks on a finished film."""
    cast = {c["name"] if isinstance(c, dict) else c for c in film.get("cast", [])}
    sec = film.get("total_frames", 0) / max(1, film.get("fps", 24))
    out = {"scenes": len(film["scenes"]), "seconds": round(sec, 1), "length_ok": abs(sec - want_sec) <= 0.15 * want_sec,
           "shots": 0, "lines": 0, "props": 0, "moving": 0, "events": 0, "unknown_actors": []}
    for s in film["scenes"]:
        cs, w = s.get("cutscene", {}), s.get("world") or {}
        out["shots"] += len(cs.get("shots", []))
        out["lines"] += len(cs.get("dialogue", []) or [])
        out["props"] += len(w.get("statics", []))
        out["moving"] += len(w.get("movers", []))
        out["events"] += len(w.get("events", []))
        for ch in cs.get("characters", []):
            n = ch["name"] if isinstance(ch, dict) else ch
            if cast and n not in cast:
                out["unknown_actors"].append(n)
    out["pass"] = out["length_ok"] and out["shots"] > 0 and not out["unknown_actors"] and out["scenes"] > 0
    return out
results = []
for st in json.load(open(ROOT + "stories.json")):
    req = {k: st[k] for k in ("logline", "minutes", "mood", "seed")}
    t0 = time.time(); row = {"id": st["id"]}
    try:
        job = call("/film", req)
        while True:
            time.sleep(10)
            s = call(f"/film/{job['id']}")
            if s["state"] in ("done", "failed"):
                break
        row["minutes"] = round((time.time() - t0) / 60, 1)
        row["state"] = s["state"]
        if s["state"] == "done":
            film = call(f"/film/{job['id']}?result=true")["film"]
            json.dump(film, open(ROOT + st["id"] + ".json", "w"))
            row.update(check(film, st["minutes"] * 60))
        else:
            row["error"] = str(s.get("error"))[:300]; row["pass"] = False
    except Exception as exc:  # noqa: BLE001
        row.update(state="error", error=str(exc)[:300], minutes=round((time.time() - t0) / 60, 1), **{"pass": False})
    results.append(row)
    json.dump(results, open(ROOT + "results.json", "w"), indent=1)
open(ROOT + "done.txt", "w").write("done")
