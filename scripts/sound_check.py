"""sound_check.py <project> [--mix mix] [--at 624,643] : you may not be able to hear, so measure what a listener would notice.
Per shot: loudness, effects minus music over everything, and the same above 150 Hz (all a phone or laptop plays). For --at frames: does the hit start on the picture? For --pass frames (something drives or flies by): is it loudest at that moment?"""
import argparse, os, numpy as np, soundfile as sf
import common as C
from sound_mix import SR, loud, band, integrated
ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--mix", default="mix"); ap.add_argument("--at", default=""); ap.add_argument("--pass", dest="passes", default=""); a = ap.parse_args(); c = C.load(a.project); F = {k: sf.read(os.path.join(c["dir"], "sound", a.mix + s + ".wav"), always_2d=True)[0] for k, s in (("mix", ""), ("fx", "_fx"), ("mu", "_music"))}; H = {k: band(v, 150, None) for k, v in F.items()}; db = lambda x: 10 * np.log10((x ** 2).mean() + 1e-9)
def line(n, t0, t1):
    s = slice(int(t0 * SR), int(t1 * SR)); d = db(H["fx"][s]) - db(H["mu"][s]); print("%-12s %6.2f-%-6.2f s | loudness %6.1f | effects-music %+6.1f dB, above 150 Hz %+6.1f dB%s" % (n, t0, t1, loud(F["mix"][s]), db(F["fx"][s]) - db(F["mu"][s]), d, "  <- small speakers hear mostly music" if d < -8 else ""))
for s in c["shots"]: line("shot %d" % s["id"], s["start"] / c["fps"], (s["end"] + 1) / c["fps"])
for f in [int(x) for x in a.at.split(",") if x]:
    t = f / c["fps"]; line("hit f%d" % f, t, t + .4); e = np.array([db(F["fx"][int((t + k * .01) * SR):int((t + (k + 1) * .01) * SR)]) if t + k * .01 >= 0 else -90 for k in range(-20, 41)]); k = int(np.argmax(np.diff(e))) + 1 - 20; before = db(F["mix"][max(0, int((t - .1) * SR)):max(1, int(t * SR))]); print("   steepest rise %+d ms from the picture | jumps %.0f dB out of what came before%s" % (k * 10, e[20:30].max() - before, "  <- OUT OF SYNC" if abs(k) > 4 else ""))
for f in [int(x) for x in a.passes.split(",") if x]:
    t = f / c["fps"]; e = np.array([db(F["fx"][int((t + k * .05 - .1) * SR):int((t + k * .05 + .1) * SR)]) if t + k * .05 >= .1 else -90 for k in range(-20, 21)]); near = np.where(e > e.max() - 3)[0]; k = near.mean() - 20; print("pass f%d: loudest part centred %+.2f s from the picture%s" % (f, k * .05, "  <- MOVE IT" if abs(k) > 3 else ""))
m = F["mix"]; print("whole film %.1f LUFS, peak %.1f dB, lost in mono %.1f dB" % (integrated(m), 20 * np.log10(np.abs(m).max()), db(m) - db(m.mean(1, keepdims=True))))
