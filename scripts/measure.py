"""measure.py <project> [--shots 1,2] : (projects that study a clip) numbers for every reference frame -> targets/shotNN.json, plus a one-line summary per shot.
Light and colour per frame (luma percentiles, mean RGB, shadow tint, 4x8 brightness grid) and the camera move between frames
(dx, dy in % of the width, zoom %, roll deg; conf = share of tracked points that agree: below 0.5 do not trust it)."""
import argparse, json, os, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
import common as C

def look(im):
    s = cv2.resize(im, (640, round(640 * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32); Y = s @ np.array([.114, .587, .299], np.float32)
    p = np.percentile(Y, [1, 5, 25, 50, 75, 95, 99]); dark = Y <= np.percentile(Y, 15); hs = cv2.cvtColor(s.astype(np.uint8), cv2.COLOR_BGR2HSV)
    g = cv2.resize(Y, (8, 4), interpolation=cv2.INTER_AREA)
    return dict(luma=[round(float(x), 1) for x in p], rgb=[round(float(x), 1) for x in s.reshape(-1, 3).mean(0)[::-1]], shadow_rgb=[round(float(x), 1) for x in s[dark].mean(0)[::-1]],
                sat=round(float(hs[..., 1].mean() / 2.55), 1), detail=round(float(cv2.Laplacian(Y, cv2.CV_32F).std()), 2), grid=[[round(float(x)) for x in r] for r in g])

def move(a, b):
    a, b = [cv2.cvtColor(cv2.resize(x, (960, 540)), cv2.COLOR_BGR2GRAY) for x in (a, b)]
    p = cv2.goodFeaturesToTrack(a, 600, .005, 10)
    if p is None or len(p) < 12: return None
    q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(31, 31), maxLevel=4); r, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, q, None, winSize=(31, 31), maxLevel=4)
    ok = (st[:, 0] & st2[:, 0]).astype(bool) & (np.linalg.norm((p - r)[:, 0], axis=1) < 1)
    if ok.sum() < 12: return None
    M, inl = cv2.estimateAffinePartial2D(p[ok] - [480, 270], q[ok] - [480, 270], ransacReprojThreshold=1.5)
    if M is None: return None
    return dict(dx=round(M[0, 2] / 9.6, 3), dy=round(M[1, 2] / 9.6, 3), zoom=round((float(np.hypot(M[0, 0], M[1, 0])) - 1) * 100, 3), roll=round(float(np.degrees(np.arctan2(M[1, 0], M[0, 0]))), 3), conf=round(float(inl.mean() * ok.mean()), 2))

def one(job):
    d, s = job; out = {}; prev = None
    for f in range(s["start"], s["end"] + 1):
        im = cv2.imread(os.path.join(d, C.fname(f)))
        if im is None: prev = None; continue
        out[f] = look(im); out[f]["move"] = move(prev, im) if prev is not None else None; prev = im
    return s, out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--shots", default="all"); a = ap.parse_args(); c = C.load(a.project)
    if not c.get("video"): raise SystemExit("this project has no clip to measure; compare.py measures against your real photos")
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as ex:
        for s, o in ex.map(one, [(C.sdir(c, "reference/frames", s["id"]), s) for s in C.shots(c, a.shots)]):
            json.dump(o, open(os.path.join(c["dir"], "targets", "shot%02d.json" % s["id"]), "w")); mv = [x["move"] for x in o.values() if x["move"]]; L = np.array([x["luma"] for x in o.values()])
            g = [m for m in mv if m["conf"] >= .5]; still = sum(1 for m in mv if abs(m["dx"]) + abs(m["dy"]) < .01 and m["conf"] > .9)
            print("shot %d f%d-%d | luma p5/50/95 %s | rgb %s | camera/frame dx %+.2f%% dy %+.2f%% zoom %+.2f%% roll %+.2f (trusted %d%% of frames)%s" % (s["id"], s["start"], s["end"], "/".join("%.0f" % x for x in np.median(L, 0)[[1, 3, 5]]),
                  "/".join("%.0f" % x for x in np.mean([x["rgb"] for x in o.values()], 0)), *([np.median([m[k] for m in g]) for k in ("dx", "dy", "zoom", "roll")] if g else [0] * 4), 100 * len(g) / max(1, len(mv)), ", %d near-still frames" % still if still else ""))
