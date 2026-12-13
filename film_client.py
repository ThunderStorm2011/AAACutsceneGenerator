"""Asks the running server for a film and saves it. Run with the server's python:  python film_client.py film_request.json film_out.json
Writes progress to <out>.log so it can be watched from anywhere."""
import json, sys, time, urllib.request
req_path, out_path = sys.argv[1], sys.argv[2]
URL = "http://127.0.0.1:8765"
def call(path, data=None):
    r = urllib.request.Request(URL + path, data=None if data is None else json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=120).read().decode())
log = open(out_path + ".log", "w")
def L(t):
    log.write(time.strftime("%H:%M:%S ") + t + "\n"); log.flush()
job = call("/film", json.load(open(req_path)))
L("job " + job["id"])
last = ""
while True:
    time.sleep(10)
    s = call(f"/film/{job['id']}")
    if s["message"] != last:
        last = s["message"]; L(f"{s['state']} {s['progress']:.0%} {last}")
    if s["state"] in ("done", "failed"):
        break
if s["state"] == "done":
    film = call(f"/film/{job['id']}?result=true")["film"]
    json.dump(film, open(out_path, "w"))
    L(f"saved {out_path}: {film['seconds']} s, {len(film['scenes'])} scenes")
else:
    L("FAILED " + str(s.get("error")))
