"""Joins the rendered scenes of a film into one mp4 (needs ffmpeg).
   python make_film_video.py <renders folder of the film> <out.mp4> [fps=24] [crf=16]
Each scene is a sub-folder S00, S01... of numbered png frames; if a scene was rendered more than once, the newest render is used.
Frames are read one at a time and piped to ffmpeg, which is gentle on network and synced folders."""
import glob, os, re, subprocess, sys, time
import cv2, numpy as np


def newest_sequence(folder):
    """frames of the newest render in one scene folder: files are NAME[_NN].FRAME.png, NAME[_NN] identifies a render."""
    groups = {}
    for f in glob.glob(os.path.join(folder, "*.png")):
        m = re.match(r"(.+)\.(\d+)\.png$", os.path.basename(f))
        if m:
            groups.setdefault(m.group(1), []).append((int(m.group(2)), f))
    if not groups:
        return []
    best = max(groups.values(), key=lambda fr: max(os.path.getmtime(f) for _, f in fr))
    return [f for _, f in sorted(best)]


def read_frame(path):
    """A frame as a BGR array, read again if it comes back cut short (synced folders can do that for a moment after a render)."""
    for _ in range(40):
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is not None:
            return im
        time.sleep(0.75)
    print("could not read cleanly, using previous frame:", path, flush=True)
    return None


def main():
    root, out = sys.argv[1], sys.argv[2]
    fps = sys.argv[3] if len(sys.argv) > 3 else "24"
    crf = sys.argv[4] if len(sys.argv) > 4 else "16"
    scenes = sorted(d for d in glob.glob(os.path.join(root, "S[0-9][0-9]")) if os.path.isdir(d))
    parts = []
    tmp = os.path.join(os.path.expanduser('~'), 'film_parts_' + os.path.basename(os.path.normpath(root)))
    os.makedirs(tmp, exist_ok=True)
    for i, d in enumerate(scenes):
        frames = newest_sequence(d)
        if not frames:
            continue
        part = os.path.join(tmp, f"s{i:02d}.mp4")
        if os.path.exists(part + ".done"):
            parts.append(part)
            print(f"scene {os.path.basename(d)}: already encoded", flush=True)
            continue
        h, w = read_frame(frames[0]).shape[:2]
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-framerate", fps, "-i", "-",
                                 "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", crf, "-movflags", "+faststart", part],
                                stdin=subprocess.PIPE)
        last = None
        for f in frames:
            data = read_frame(f)
            last = data if data is not None else last
            if last is not None:
                proc.stdin.write(np.ascontiguousarray(last).tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise SystemExit(f"ffmpeg failed on {d}")
        open(part + ".done", "w").close()
        parts.append(part)
        print(f"scene {os.path.basename(d)}: {len(frames)} frames", flush=True)
    allst = os.path.join(tmp, "all.txt")
    with open(allst, "w") as fh:
        for p in parts:
            fh.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", allst, "-c", "copy", out], check=True)
    print("wrote", out, flush=True)


main()
