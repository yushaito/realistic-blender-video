"""grade.py fit <project> <shot> <dir>  [--frames key] [--photo real.jpg] : finds ONE gentle tone/colour curve per shot towards the reference -> grade/shotNN.json
grade.py apply <project> <in-name> <out-name> [--shots all] : renders/<in-name>/shotNN -> graded/<out-name>/shotNN
grade/shotNN.json (edit by hand too): tone (luma change at 8 knots), tint (r,g,b change in shadows/mids/lights), sat, vignette, soft, bloom {thr,radius,strength}, grain.
Order: vignette, tone, colour, bloom, softness, grain, dither. Fix light and materials first; the grade is the last 10 %, it cannot rescue a wrong render."""
import argparse, json, os, sys, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
import common as C
KN = np.array([0, .05, .15, .3, .5, .7, .85, 1]); CK = [.08, .4, .8]; L = np.array([.299, .587, .114], np.float32)
def lum(x): return x[..., 0] * L[0] + x[..., 1] * L[1] + x[..., 2] * L[2]
def rd(p, w=None):
    im = cv2.imread(p)
    if im is None: return None
    if w: im = cv2.resize(im, (w, round(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
    return im[..., ::-1].astype(np.float32) / 255
def run(x, p, seed):
    h, w = x.shape[:2]; k = w / 1920
    if p.get("vignette"): yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x = x * (1 - p["vignette"] * (((xx + .5) / w * 2 - 1) ** 2 + ((yy + .5) / h * 2 - 1) ** 2) / 2)[..., None]
    Y = lum(x); T = np.maximum.accumulate(KN + np.array(p.get("tone", [0] * 8))); Y2 = np.interp(Y, KN, T).astype(np.float32); t = np.array(p.get("tint", [[0] * 3] * 3), np.float32)
    x = Y2[..., None] + (x - Y[..., None]) * p.get("sat", 1) + np.stack([np.interp(Y, CK, t[:, i]) for i in range(3)], -1) * (np.clip(Y / .04, 0, 1) * np.clip((1 - Y) / .15, 0, 1))[..., None]; x = np.clip(x, 0, 1).astype(np.float32)
    b = p.get("bloom")
    if b: src = x * (np.clip((lum(x) - b["thr"]) / (1 - b["thr"]), 0, 1) ** 2)[..., None]; x = 1 - (1 - x) * (1 - np.clip(cv2.GaussianBlur(src, (0, 0), b["radius"] * k) * b["strength"], 0, 1))
    if p.get("soft"): x = cv2.GaussianBlur(x, (0, 0), p["soft"] * k)
    r = np.random.default_rng(seed)
    if p.get("grain"): g = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), .6); x = x + (g / g.std() * p["grain"] * np.interp(lum(x), [0, .4, 1], [.5, 1, .3]))[..., None]
    return np.clip(x * 255 + r.random(x.shape, np.float32), 0, 255).astype(np.uint8)
def job(a): i, o, p, f = a; x = rd(i); os.makedirs(os.path.dirname(o), exist_ok=True); cv2.imwrite(o, run(x, p, f)[..., ::-1]); return 1
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("what", choices=["fit", "apply"]); ap.add_argument("project"); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--frames", default="key"); ap.add_argument("--photo"); ap.add_argument("--shots", default="all"); a = ap.parse_args(); c = C.load(a.project)
    gp = lambda n: os.path.join(c["dir"], "grade", "shot%02d.json" % n)
    if a.what == "fit":
        n = int(a.a); s = C.shot(c, n); R, O = [], []
        if not a.photo and not c.get("video"): sys.exit("give --photo: a real picture with the light you want")
        for f in C.frames(a.frames, s):
            r, o = rd(a.photo or C.ref(c, n, f), 480), rd(os.path.join(a.b, C.fname(f)), 480)
            if r is not None and o is not None: R.append(r.reshape(-1, 3)); O.append(o.reshape(-1, 3))
        if not R: sys.exit("no frames in common")
        R, O = np.concatenate(R), np.concatenate(O); q = np.linspace(.5, 99.5, 60); yr, yo = lum(R), lum(O); pr, po = np.percentile(yr, q), np.percentile(yo, q); po = po + np.arange(60) * 1e-6
        d = np.interp(KN, po, pr - po); d[0] = d[-1] = 0; d = np.clip(d, -.15, .15) * .9; T = np.maximum.accumulate(KN + d); d = T - KN      # limits: a grade that needs more means the light is wrong
        cr, co = R - yr[:, None], O - yo[:, None]; sat = float(np.clip(np.abs(cr).mean() / max(np.abs(co).mean(), 1e-4), .7, 1.3)); y2 = np.interp(yo, KN, KN + d); tint = []
        for lo, hi in ((0, .22), (.22, .6), (.6, 1.01)): i, j = (yr >= lo) & (yr < hi), (y2 >= lo) & (y2 < hi); v = np.median(cr[i], 0) - np.median(co[j], 0) * sat if i.sum() > 200 and j.sum() > 200 else np.zeros(3); tint.append([round(float(x), 4) for x in np.clip(v, -.06, .06)])
        old = json.load(open(gp(n))) if os.path.exists(gp(n)) else {}; json.dump(dict(old, tone=[round(float(x), 4) for x in d], tint=tint, sat=round(sat, 3)), open(gp(n), "w"), indent=1)
        big = np.abs(d).max() > .1; print("wrote", gp(n), "\nlargest tone change %.0f/255%s" % (np.abs(d).max() * 255, ": that is a lot, fix exposure or light in the scene instead" if big else "")); return
    jobs = []
    for s in C.shots(c, a.shots):
        i = C.sdir(c, "renders/" + a.a, s["id"]); o = C.sdir(c, "graded/" + a.b, s["id"]); p = json.load(open(gp(s["id"]))) if os.path.exists(gp(s["id"])) else {}
        jobs += [(os.path.join(i, C.fname(f)), os.path.join(o, C.fname(f)), p, f) for f in C.frames("all", s) if os.path.exists(os.path.join(i, C.fname(f)))]
    with ProcessPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 2))) as ex: print("graded", sum(ex.map(job, jobs, chunksize=4)), "frames")
if __name__ == "__main__": main()
