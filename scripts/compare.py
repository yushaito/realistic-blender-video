"""compare.py <project> <shot> <dir> [<dir2> ...] [--frames key|a-b|a,b] [--out sheet.jpg] [--size 640] [--photo real.jpg]
Side by side: reference | dir | dir2, labelled, one row per frame, plus the numbers and what to change.
The reference is the frame of the studied clip, or --photo, or the first picture in reference/look/shotNN/ (a real photo of the same kind of light).
The numbers cannot see a wrong shape or an ugly cloud: always open the sheet and look."""
import argparse, os, cv2, numpy as np
import common as C
from measure import look
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("shot", type=int); ap.add_argument("dirs", nargs="+"); ap.add_argument("--frames", default="key"); ap.add_argument("--out"); ap.add_argument("--size", type=int, default=640); ap.add_argument("--photo"); a = ap.parse_args()
c = C.load(a.project); s = C.shot(c, a.shot); W = a.size; H = round(W * c["height"] / c["width"]); rows = []; ld = os.path.join(c["dir"], "reference", "look", "shot%02d" % a.shot)
if not a.photo and not c.get("video") and os.path.isdir(ld): a.photo = next((os.path.join(ld, x) for x in sorted(os.listdir(ld)) if x.lower().endswith((".jpg", ".jpeg", ".png"))), None)
if not a.photo and not c.get("video"): raise SystemExit("no real picture to compare with: put one in %s or give --photo" % ld)
stat = {d: [] for d in a.dirs}
def get(p, lab):
    im = cv2.imread(p); miss = im is None; im = np.zeros((H, W, 3), np.uint8) if miss else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA); t = im.copy()
    cv2.putText(t, lab + ("  MISSING" if miss else ""), (10, 28), 0, .8, (0, 0, 0), 5); cv2.putText(t, lab + ("  MISSING" if miss else ""), (10, 28), 0, .8, (0, 255, 255), 2); return (None if miss else im), t
for f in C.frames(a.frames, s):
    r, t = get(a.photo or C.ref(c, a.shot, f), "SHOT %02d f%d REFERENCE" % (a.shot, f)); cells = [t]
    for d in a.dirs:
        o, t = get(os.path.join(d, C.fname(f)), os.path.basename(os.path.dirname(os.path.abspath(d))) + "/" + os.path.basename(os.path.abspath(d))); cells.append(t)
        if o is not None and r is not None: stat[d].append((f, look(r), look(o), float(cv2.absdiff(cv2.GaussianBlur(r, (0, 0), 4), cv2.GaussianBlur(o, (0, 0), 4)).mean())))
    rows.append(cv2.hconcat(cells))
out = a.out or os.path.join(c["dir"], "sheets", "shot%02d.jpg" % a.shot); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); cv2.imwrite(out, cv2.vconcat(rows), [1, 90]); print("sheet:", out)
for d, L in stat.items():
    if not L: print(d, ": no frames found"); continue
    print("==", d)
    for f, r, o, e in L: print(" f%d picture diff %.1f | luma p5/50/95 ref %s ours %s | rgb ref %s ours %s | detail %.1f / %.1f" % (f, e, *["/".join("%.0f" % x[k] for k in (1, 3, 5)) for x in (r["luma"], o["luma"])], *["/".join("%.0f" % v for v in x["rgb"]) for x in (r, o)], r["detail"], o["detail"]))
    dl = np.mean([np.subtract(o["luma"], r["luma"]) for _, r, o, _ in L], 0); dc = np.mean([np.subtract(o["rgb"], r["rgb"]) for _, r, o, _ in L], 0); dg = np.mean([np.subtract(o["grid"], r["grid"]) for _, r, o, _ in L], 0); tip = []
    if abs(dl[1]) > 5: tip.append("blacks %.0f too %s" % (abs(dl[1]), "light" if dl[1] > 0 else "dark"))
    if abs(dl[3]) > 6: tip.append("midtones %.0f too %s" % (abs(dl[3]), "bright" if dl[3] > 0 else "dark"))
    if abs(dl[5]) > 8: tip.append("highlights %.0f too %s" % (abs(dl[5]), "bright" if dl[5] > 0 else "dark"))
    k = dc - dc.mean()
    if np.ptp(k) > 6: tip.append("colour too " + ["red", "green", "blue"][int(k.argmax())])
    y, x = np.unravel_index(np.abs(dg).argmax(), dg.shape)
    if abs(dg[y, x]) > 12: tip.append("largest local error: row %d of 4, column %d of 8 is %.0f too %s" % (y + 1, x + 1, abs(dg[y, x]), "bright" if dg[y, x] > 0 else "dark"))
    print(" change:", "; ".join(tip) or "global light and colour are close; now judge shape, texture and motion by eye")
