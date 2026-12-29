"""Start from an idea:
init_project.py <project-dir> --shots 60,48,90 [--fps 30]     (length of every shot in frames; put real photos in reference/look/shotNN/)

Or start from a clip whose shots, timing and camera you want to study (your own footage, or material you may use):
init_project.py <project-dir> --video ref.mp4 [--fps N] [--width 1920] [--height 1080]
Creates the folders and project.json, finds the real frame rate (many files repeat every frame) and proposes the cuts.
Then look at sheets/cuts.jpg, correct the list and run:
init_project.py <project-dir> --cuts 81,128,168      (first frame of every new shot) -> writes shots + reference frames
"""
import argparse, os, json, sys, cv2, numpy as np
import common as C

def small(im): return cv2.resize(im, (160, 90), interpolation=cv2.INTER_AREA)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--video"); ap.add_argument("--fps", type=float)
    ap.add_argument("--width", type=int, default=1920); ap.add_argument("--height", type=int, default=1080); ap.add_argument("--cuts"); ap.add_argument("--shots"); a = ap.parse_args()
    d = os.path.abspath(a.project)
    if a.video or a.shots:
        if os.path.exists(os.path.join(d, "project.json")): sys.exit("project.json already exists; nothing changed")
        for k in ("reference/frames", "targets", "shots", "renders", "grade", "graded", "film", "sound", "sheets", "assets"): os.makedirs(os.path.join(d, k), exist_ok=True)
        base = {"name": os.path.basename(d), "video": None, "fps": a.fps or 30, "frames": 0, "width": a.width, "height": a.height, "preview_width": 640,
                "samples": {"preview": 12, "final": 128}, "blender": "", "device": "auto", "shots": []}
        if a.shots:
            f = 0
            for i, n in enumerate(int(x) for x in a.shots.split(",")):
                base["shots"].append({"what": "", "batch": 40, "id": i + 1, "start": f, "end": f + n - 1}); f += n
                for k in ("shots", "reference/look"): os.makedirs(os.path.join(d, k, "shot%02d" % (i + 1)), exist_ok=True)
            base["frames"] = f; json.dump(base, open(os.path.join(d, "project.json"), "w"), indent=1)
            print("%d shots, %d frames, %.1f s. Fill in \"what\" for every shot and collect real photos in reference/look/shotNN/" % (len(base["shots"]), f, f / base["fps"])); return
        v = cv2.VideoCapture(a.video); src = v.get(cv2.CAP_PROP_FPS); th = []
        if not v.isOpened(): sys.exit("cannot read " + a.video)
        while True:
            ok, im = v.read()
            if not ok: break
            th.append(small(im))
        same = np.array([np.abs(th[i].astype(int) - th[i - 1]).mean() for i in range(1, len(th))])
        step = 1
        if not a.fps and src > 45 and len(same) > 20:                      # 60 fps file with every picture doubled = really 30
            odd, even = np.median(same[0::2]), np.median(same[1::2])
            if min(odd, even) < 0.25 * max(odd, even): step = 2
        fps = a.fps or src / step
        if a.fps: step = max(1, round(src / a.fps))
        pick = list(range(step - 1 if step > 1 else 0, len(th), step)); t = [th[i] for i in pick]
        json.dump(dict(base, video=os.path.abspath(a.video), source_fps=src, fps=round(fps, 3), pick=[pick[0], step], frames=len(t)), open(os.path.join(d, "project.json"), "w"), indent=1)
        dif = [0.0]
        for i in range(1, len(t)):
            h = [cv2.calcHist([cv2.cvtColor(x, cv2.COLOR_BGR2HSV)], [0, 2], None, [16, 16], [0, 180, 0, 256]) for x in (t[i - 1], t[i])]
            for x in h: cv2.normalize(x, x, 1, 0, cv2.NORM_L1)
            dif.append(float(np.abs(t[i].astype(int) - t[i - 1]).mean() / 255 + cv2.compareHist(h[0], h[1], cv2.HISTCMP_BHATTACHARYYA)))
        dif = np.array(dif); cuts = []
        for i in range(1, len(t)):
            w = np.r_[dif[max(1, i - 6):i], dif[i + 1:i + 7]]
            if dif[i] > 0.25 and dif[i] > 3 * np.median(w) and dif[i] >= dif[max(0, i - 3):i + 4].max(): cuts.append(i)
        rows = []
        for c in cuts:
            cells = []
            for f in range(c - 2, c + 2):
                im = cv2.resize(t[min(max(f, 0), len(t) - 1)], (320, 180)); cv2.putText(im, "f%d%s" % (f, "  NEW SHOT?" if f == c else ""), (8, 22), 0, .6, (0, 255, 255), 2); cells.append(im)
            rows.append(cv2.hconcat(cells))
        if rows: cv2.imwrite(os.path.join(d, "sheets", "cuts.jpg"), cv2.vconcat(rows))
        print("source %.3f fps, %d frames; working at %.3f fps, frames 0-%d" % (src, len(th), fps, len(t) - 1))
        print("proposed cuts:", ",".join(map(str, cuts)) or "none", "\ncheck sheets/cuts.jpg by eye (flashes look like cuts, dissolves are missed), then run --cuts")
        return
    if a.cuts is None: sys.exit("give --shots (from an idea), or --video and then --cuts (from a clip)")
    c = C.load(d); st = [0] + sorted({int(x) for x in a.cuts.split(",") if x.strip() and int(x) > 0}); old = {s["start"]: s for s in c["shots"]}
    if not c.get("video"): sys.exit("this project has no clip; edit the shots in project.json instead")
    if any(x >= c["frames"] for x in st): sys.exit("a cut lies after the last frame (%d)" % (c["frames"] - 1))
    c["shots"] = [dict(old.get(s, {"what": "", "batch": 40}), id=i + 1, start=s, end=(st[i + 1] if i + 1 < len(st) else c["frames"]) - 1) for i, s in enumerate(st)]
    C.save(c); v = cv2.VideoCapture(c["video"]); p0, step = c["pick"]; i = -1; f = 0
    it = iter(c["shots"]); s = next(it)
    while f < c["frames"]:
        ok = v.grab(); i += 1
        if not ok: break
        if i < p0 or (i - p0) % step: continue
        while f > s["end"]: s = next(it)
        os.makedirs(C.sdir(c, "reference/frames", s["id"]), exist_ok=True); os.makedirs(C.sdir(c, "shots", s["id"]), exist_ok=True)
        ok, im = v.retrieve(); cv2.imwrite(C.ref(c, s["id"], f), cv2.resize(im, (c["width"], c["height"]), interpolation=cv2.INTER_AREA) if im.shape[1] != c["width"] else im); f += 1
    for s in c["shots"]: print("shot %d: f%d-%d (%d frames, %.2f s)" % (s["id"], s["start"], s["end"], s["end"] - s["start"] + 1, (s["end"] - s["start"] + 1) / c["fps"]))
    print("reference frames written. Next: fill in \"what\" for every shot, then measure.py")
main()
