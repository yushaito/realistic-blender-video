"""render.py <project> --mode clay|preview|final [--shots 1,2] [--frames key|all|a-b] [--samples N] [--width W] [--out name] [--masks] [--force]
The one door to Blender: one job at a time, in batches, finished frames are skipped, every frame is checked, failed batches are tried twice.
Start it again after a crash or power cut and it continues. Stop it: create the file STOP in the project (ends after the batch).
Output: renders/<mode or --out>/shotNN/fNNNN.png, log: renders/progress.log"""
import argparse, os, sys, json, time, subprocess, shutil, statistics
import common as C
def find(c):
    for p in (c.get("blender"), os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender", r"C:\Program Files\Blender Foundation\Blender\blender.exe"):
        if p and os.path.exists(p): return p
    raise SystemExit("Blender not found: put its path in project.json \"blender\" or in the BLENDER variable")
def alive(pid):
    try: os.kill(pid, 0); return True
    except (OSError, ValueError): return False
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--mode", required=True, choices=["clay", "preview", "final"]); ap.add_argument("--shots", default="all"); ap.add_argument("--frames"); ap.add_argument("--samples", type=int)
    ap.add_argument("--width", type=int); ap.add_argument("--out"); ap.add_argument("--masks", action="store_true"); ap.add_argument("--force", action="store_true"); a = ap.parse_args(); c = C.load(a.project); bl = find(c); here = os.path.dirname(os.path.abspath(__file__))
    base = os.path.join(c["dir"], "renders"); os.makedirs(os.path.join(base, "logs"), exist_ok=True); lock = os.path.join(base, "render.lock"); stop = os.path.join(c["dir"], "STOP")
    if os.path.exists(lock) and os.name != "nt" and alive(int(open(lock).read() or 0)): raise SystemExit("another render of this project is running (pid %s)" % open(lock).read())
    open(lock, "w").write(str(os.getpid())); bad = 0
    if os.path.exists(stop): os.remove(stop)
    def say(m): line = time.strftime("%Y-%m-%d %H:%M:%S ") + m; print(line, flush=True); open(os.path.join(base, "progress.log"), "a").write(line + "\n")
    try:
        todo = [(s, [f for f in C.frames(a.frames or ("all" if a.mode == "final" else "key"), s) if s["start"] <= f <= s["end"]]) for s in C.shots(c, a.shots)]; todo = [x for x in todo if x[1]]; total = done = 0; say("START %s, %d frames" % (a.out or a.mode, sum(len(f) for _, f in todo)))
        for s, fr in todo:
            out = C.sdir(c, "renders/" + (a.out or a.mode), s["id"]); total += len(fr); n = max(1, s.get("batch", 40)); fresh = set(fr) if a.force else set()
            for i in range(0, len(fr), n):
                if os.path.exists(stop): say("STOPPED"); return 0
                for t in (1, 2):
                    need = [f for f in fr[i:i + n] if f in fresh or not C.png_ok(os.path.join(out, C.fname(f)))]
                    if not need: break
                    log = os.path.join(base, "logs", "%s_shot%02d_f%d.log" % (a.out or a.mode, s["id"], need[0])); t0 = time.time()
                    job = dict(project=c["dir"], shot=s["id"], frames=need, mode=a.mode, out=out, samples=a.samples, width=a.width, masks=a.masks)
                    rc = subprocess.run([bl, "-b", "--factory-startup", "--python", os.path.join(here, "blender_run.py"), "--", json.dumps(job)], stdout=open(log, "w"), stderr=subprocess.STDOUT).returncode
                    fresh -= {f for f in need if C.png_ok(os.path.join(out, C.fname(f))) and os.path.getmtime(os.path.join(out, C.fname(f))) >= t0 - 1}
                    left = [f for f in need if f in fresh or not C.png_ok(os.path.join(out, C.fname(f)))]; say("shot %d f%d-%d: %d of %d frames, %.0f s, exit %d%s" % (s["id"], need[0], need[-1], len(need) - len(left), len(need), time.time() - t0, rc, "  LOG " + log if left else ""))
                    if left and t == 2: bad += len(left); say("PROBLEM shot %d: %d frames missing, going on" % (s["id"], len(left)))
            done += sum(C.png_ok(os.path.join(out, C.fname(f))) for f in fr)
        say("ALL DONE %d of %d frames" % (done, total)); return 1 if bad else 0
    finally: os.remove(lock)
if __name__ == "__main__": sys.exit(main())
