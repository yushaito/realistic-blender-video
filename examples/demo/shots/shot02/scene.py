"""Demo shot 2: the same craft from close behind, reusing shot 1's model."""
import math, os, sys, importlib.util
def build(ctx):
    sp = importlib.util.spec_from_file_location("s1", os.path.join(ctx.dir, "..", "shot01", "scene.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    K, sc, s = ctx.kit, ctx.scene, ctx.shot; r = m.craft(ctx); ctx.hero.append(r); a, b = s["start"], s["end"]; cam = K.camera(sc, (-9, -3.2, 2.2), (0, 0, 0), 32, 5.6)
    for f in range(a, b + 1): t = (f - a) / (b - a); r.location = (3 * t * t, 0, .3 * t); r.rotation_euler = (math.radians(18 - 30 * t), math.radians(-4), 0); K.key(r, f, "location", "rotation_euler"); K.aim(cam, (-9 + t, -3.2 + t, 2.2), (r.location.x, 0, r.location.z)); K.key(cam, f)
    K.shake(cam, range(a, b + 1), .2, fps=ctx.project["fps"], seed=4); m.sky_and_clouds(ctx, (.55, -.65, .30))
    for o in ctx.role("cloud"): x, y, z = o.location; o.location = (y, -x, z)      # turn the cloud sea in front of this camera
