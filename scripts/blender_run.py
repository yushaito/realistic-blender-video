"""Runs INSIDE Blender (render.py starts it): build one shot, render the asked frames safely.
shots/shotNN/scene.py must define build(ctx). Optional shared departments: departments/<NN-name>.py with apply(ctx), run in name order after build.
ctx: scene, shot, frames, mode, project (dict), dir, params (shots/shotNN/params.json), targets, ref(frame), tag(obj, role), role(name), hero (objects re-keyed for correct motion blur)."""
import bpy, sys, os, json, time, random, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C, scenekit as K

class Ctx: pass

def mod(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.path.insert(0, os.path.dirname(path)); sp.loader.exec_module(m); return m

def main():
    a = json.loads(sys.argv[sys.argv.index("--") + 1]); c = C.load(a["project"]); s = C.shot(c, a["shot"]); random.seed(1234)
    try:
        import numpy as np; np.random.seed(1234)
    except ImportError: pass
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.fps = max(1, round(c["fps"])); sc.render.fps_base = sc.render.fps / c["fps"]; sc.frame_start, sc.frame_end = s["start"], s["end"]
    x = Ctx(); x.scene, x.shot, x.frames, x.mode, x.project, x.dir, x.hero, x.kit = sc, s, a["frames"], a["mode"], c, C.sdir(c, "shots", s["id"]), [], K
    pj = lambda p: json.load(open(p)) if os.path.exists(p) else {}
    x.params = pj(os.path.join(x.dir, "params.json")); x.targets = pj(os.path.join(c["dir"], "targets", "shot%02d.json" % s["id"])); x.ref = lambda f: C.ref(c, s["id"], f); x.shutter = x.params.get("shutter", .08)
    def tag(o, role): o["role"] = role; return o
    x.tag = tag; x.role = lambda r: [o for o in sc.objects if o.get("role") == r]
    K.setup(sc, c, a["mode"], a.get("samples") or s.get("samples"), a.get("width"))
    mod(os.path.join(x.dir, "scene.py"), "scene_script").build(x)
    dd = os.path.join(c["dir"], "departments")
    for n in sorted(os.listdir(dd)) if os.path.isdir(dd) else []:
        if n.endswith(".py"): mod(os.path.join(dd, n), "dept_" + n[:-3].replace("-", "_")).apply(x); print("DEPARTMENT", n, "ok", flush=True)
    if not sc.camera: raise SystemExit("scene.py made no camera (ctx.scene.camera)")
    K.fix_seeds(sc)
    if a["mode"] != "clay" and x.shutter:
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = x.shutter
        for o in [sc.camera] + list(x.hero): K.rekey(sc, o, x.frames, x.shutter)
    if a["mode"] == "clay": K.clay(sc)
    os.makedirs(a["out"], exist_ok=True); last = None; t = {}
    for f in x.frames:
        if any(m.type == "PARTICLE_SYSTEM" for o in sc.objects for m in o.modifiers):          # simulated things need every frame in order
            for k in range(sc.frame_start if last is None else last + 1, f): sc.frame_set(k)
        sc.frame_set(f); last = f; t0 = time.time(); p = os.path.join(a["out"], C.fname(f)); tmp = os.path.join(a["out"], ".part_" + C.fname(f))
        sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, p)       # a power cut can never leave a half picture under the real name
        t[f] = round(time.time() - t0, 1); print("FRAME", f, t[f], "s", flush=True)
        if a.get("masks"): K.masks(sc, a["out"] + "_mask", f, C.fname)
    print("SHOT DONE", s["id"], len(t), "frames, median", sorted(t.values())[len(t) // 2], "s", flush=True)

try: main()
except BaseException:
    import traceback; traceback.print_exc(); sys.stdout.flush(); sys.stderr.flush(); os._exit(1)      # Blender would otherwise report success
