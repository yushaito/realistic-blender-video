"""check_frames.py <project> <folder, e.g. renders/final or graded/final> [--against renders/preview] : before you build the film.
Fully decodes every picture, lists missing and damaged ones, finds black or frozen frames and single-frame flicker, and (with --against) frames that changed from an approved version."""
import argparse, os, sys, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
import common as C
def one(a):
    f, p, q = a
    if not os.path.exists(p): return f, "missing", None, None
    if not C.png_ok(p, True): return f, "damaged", None, None
    g = lambda x: cv2.resize(cv2.imread(x), (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32); s = g(p); return f, "ok", s.mean(2), float(np.abs(s - g(q)).mean()) if q and os.path.exists(q) else None
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("folder"); ap.add_argument("--against"); a = ap.parse_args(); c = C.load(a.project); bad = 0
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 1))) as ex:
        for s in c["shots"]:
            r = list(ex.map(one, [(f, os.path.join(C.sdir(c, a.folder, s["id"]), C.fname(f)), os.path.join(C.sdir(c, a.against, s["id"]), C.fname(f)) if a.against else None) for f in C.frames("all", s)], chunksize=8)); no = [(f, k) for f, k, *_ in r if k != "ok"]; bad += len(no); im = {f: x for f, k, x, _ in r if k == "ok"}; note = []
            if no: note.append("BAD " + ", ".join("f%d %s" % x for x in no[:12]) + (" ..." if len(no) > 12 else ""))
            bl = [f for f, x in im.items() if x.max() < 6]; fz = [f for f in im if f - 1 in im and np.abs(im[f] - im[f - 1]).max() < .5]; m = {f: x.mean() for f, x in im.items()}; fl = [f for f in im if f - 1 in m and f + 1 in m and (m[f] - m[f - 1]) * (m[f] - m[f + 1]) > 0 and min(abs(m[f] - m[f - 1]), abs(m[f] - m[f + 1])) > 3]
            for n, x in (("black", bl), ("same as the frame before", fz), ("brightness jumps for one frame", fl)):
                if x: note.append("%s: %s" % (n, ",".join("f%d" % f for f in x[:12]) + ("..." if len(x) > 12 else "")))
            d = [(e, f) for f, k, _, e in r if e is not None]
            if d: note.append("against %s: mean %.1f, largest %.1f at f%d" % (a.against, np.mean([e for e, _ in d]), *max(d)))
            print("shot %d: %d frames ok%s" % (s["id"], len(im), " | " + " | ".join(note) if note else ""))
    print("EVERYTHING THERE" if not bad else "%d FRAMES MISSING OR DAMAGED" % bad); sys.exit(bad > 0)
