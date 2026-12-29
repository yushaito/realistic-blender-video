"""Demo shot 1: a small craft crosses a cloud field, low sun, long lens. Only built-in shapes, so it runs without any download."""
import bpy, math
from mathutils import Vector
def craft(ctx):
    K = ctx.kit; root = K.add(bpy.data.objects.new("Craft", None)); hull = K.paint("hull", (.30, .32, .34), .35, .6, scale=1.5); dark = K.paint("dark", (.03, .03, .035), .15)
    def part(o, m, role="hero"): o.data.materials.append(m); o.parent = root; ctx.tag(o, role); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); o = part(bpy.context.object, hull); o.scale = (3.2, .55, .5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(1.2, 0, .32)); o = part(bpy.context.object, dark); o.scale = (.9, .33, .32)
    for s in (-1, 1):
        me = bpy.data.meshes.new("wing"); z = .04; v = [(.9, .3 * s), (-.6, 3.1 * s), (-1.3, 3.1 * s), (-1.7, .3 * s)]; me.from_pydata([(x, y, z) for x, y in v] + [(x, y, -z) for x, y in v], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); w = K.add(bpy.data.objects.new("Wing", me)); part(w, hull); [setattr(p, "use_smooth", False) for p in me.polygons]
        bpy.ops.mesh.primitive_cylinder_add(radius=.12, depth=.5, location=(-2.72, .17 * s, .02), rotation=(0, math.pi / 2, 0)); part(bpy.context.object, K.glow("engine%d" % s, (1, .45, .15), 25), "fx_engine")
    return root
def sky_and_clouds(ctx, sun_from, seed=1):
    """three modelled clouds, copied into a sea of clouds; blue-grey air below the horizon so nothing ends in a hard line"""
    import random
    K, sc, rnd = ctx.kit, ctx.scene, random.Random(seed); K.sky(sc, top=(.05, .13, .30), horizon=(.46, .56, .68), ground=(.24, .33, .44), strength=.75); K.sun(sc, sun_from, 7, color=(1, .80, .58))
    base = [K.cloud(sc, p, z, 1.2, seed=k + seed, lobes=26) for k, (p, z) in enumerate([((-25, 85, -14), (90, 55, 34)), ((60, 120, -10), (120, 70, 46)), ((15, 190, -22), (150, 90, 40))])]
    for k in range(16): K.cloud_copy(sc, base[k % 3], (rnd.uniform(-330, 330), rnd.uniform(170, 520), rnd.uniform(-58, -34)), rnd.random() * 6.28, rnd.uniform(1.1, 2.2))
def build(ctx):
    K, sc, s = ctx.kit, ctx.scene, ctx.shot; r = craft(ctx); ctx.hero.append(r); a, b = s["start"], s["end"]
    for f in range(a, b + 1):
        t = (f - a) / (b - a); r.location = (-14 + 26 * t, 6 * t, 1.5 * math.sin(t * 2)); r.rotation_euler = (math.radians(-10 - 25 * t), math.radians(-3), math.radians(13)); K.key(r, f, "location", "rotation_euler")
    cam = K.camera(sc, (3, -34, 3), (0, 0, 0), 62)
    for f in range(a, b + 1): sc.frame_set(f); p = r.matrix_world.translation; K.aim(cam, (3, -34, 3), p * .82 + Vector((0, 0, .4))); K.key(cam, f)
    K.shake(cam, range(a, b + 1), .10, fps=ctx.project["fps"]); sky_and_clouds(ctx, (-.75, -.35, .32))
