"""Shared by all shots: the desert road, the car, the light. The car drives towards -Y, away from the low sun."""
import bpy, math, os, random
from mathutils import Vector, noise
HALF = 3.6; LANE = -1.8
def build(ctx, y_at, dust=True, area=(-130, 130, -160, 330)):
    """y_at(f) = position of the car along the road at frame f"""
    K, sc = ctx.kit, ctx.scene; A = lambda *p: os.path.join(ctx.project["dir"], "assets", *p); fps = ctx.project["fps"]; sky = A("goegap_road", "goegap_road.hdr")
    road_angle = math.degrees(math.atan2(*K.hdri_dir(.475, .5).yx)); turn = 90 - road_angle; K.sky(sc, hdri=sky, turn=turn, strength=1); ctx.sun = K.hdri_dir(*K.hdri_sun(sky), turn); print("SUN from", [round(v, 3) for v in ctx.sun])
    land, H = K.road_land(sc, A("asphalt_02"), A("gravelly_sand"), half=HALF, hills=5, seed=3); ctx.height = H
    if ctx.mode != "clay":
        g = lambda i: A(i, i + ".gltf"); bush = K.sources(g("searsia_burchellii"), .45, 2.2); low = K.sources(g("othonna_cerarioides"), .4, 1.5); tall = K.sources(g("searsia_lucida"), .4, 1.5); twig = K.sources(g("dry_branches_medium_01")); rock = K.sources(g("namaqualand_boulder_03")) + K.sources(g("namaqualand_boulder_02")); q = K.sources(g("quiver_tree_01")) + K.sources(g("quiver_tree_02"))
        K.scatter(sc, bush, K.clumps(420, area, HALF, 1, 7, 3), H, seed=1, scale=(.25, .7)); K.scatter(sc, low, K.clumps(1100, area, HALF, 2, 5, 1.0), H, seed=2, scale=(.2, .6)); K.scatter(sc, tall, K.clumps(260, area, HALF, 3, 4, 4), H, seed=3, scale=(.35, .8))
        near = (-22, 22, area[2], area[3] * .6); K.scatter(sc, twig, K.clumps(420, near, HALF, 4, 3, .4), H, seed=4, scale=(.4, .9), sink=.01); K.scatter(sc, rock, K.clumps(200, area, HALF, 5, 4, 2.2), H, role="rocks", seed=5, scale=(.08, .42), sink=.35, tilt=25); K.scatter(sc, rock, K.clumps(900, near, HALF, 6, 2.5, .2), H, role="rocks", seed=6, scale=(.015, .06), sink=.3, tilt=30)
        K.scatter(sc, q, [(-17, 38), (24, 61), (-38, 92), (43, 25), (-29, -31), (52, 130), (-60, 150), (21, -58)], H, role="trees", seed=7, scale=(.9, 1.3))
    root = K.add(bpy.data.objects.new("Car", None)); new = K.model(A("car", "car.glb")); body = next(o for o in new if o.name.startswith("BodyUnderside")); ride = K.add(bpy.data.objects.new("Ride", None)); ride.parent = root; body.parent = ride; bpy.context.view_layer.update(); allm = [o for o in body.children_recursive if o.type == "MESH"] + [body]
    for o in allm:
        ctx.tag(o, "hero")
        if o.name.startswith(("License", "InteriorSteeringEmblem")): o.hide_render = True
    fr = range(ctx.shot["start"] - 2, ctx.shot["end"] + 3); drive = lambda f: y_at(ctx.shot["start"]) - y_at(f)
    for w in ("FrontL", "FrontR", "RearL", "RearR"):
        e = bpy.data.objects["Wheel" + w]; parts = [o for o in e.children if "BrakePad" not in o.name]; h = K.wheel(parts, root, sc, fr, drive); print("WHEEL", w, "radius %.3f" % h["radius"], [round(v, 2) for v in h.location])
    ctx.radius = h["radius"]; dz = h["radius"] - h.location.z
    for m in bpy.data.materials:
        b = m.use_nodes and next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if b and m.name.startswith("Glass"): b.inputs["Base Color"].default_value = (.02, .025, .03, 1); b.inputs["Transmission Weight"].default_value = .55; b.inputs["Roughness"].default_value = .03      # tinted: nobody is modelled inside
    K.dusty([body] + allm, amount=.62)
    for f in fr:
        t = f / fps; v = abs(y_at(f + 1) - y_at(f)) * fps; k = min(1, v / 20); y = y_at(f); root.location = (LANE + .10 * noise.noise(Vector((t * .5, 0, 9))), y, dz + .010 + H(LANE, y)); root.rotation_euler = (0, -.02,  .006 * noise.noise(Vector((t * .6, 4, 0)))); K.key(root, f, "location", "rotation_euler")
        ride.location.z = k * (.012 * noise.noise(Vector((t * 5, 1, 1))) + .006 * noise.noise(Vector((t * 13, 7, 1)))); ride.rotation_euler = (k * .006 * noise.noise(Vector((t * 4, 0, 2))), k * .007 * noise.noise(Vector((t * 3.3, 0, 5))), 0); K.key(ride, f, "location", "rotation_euler")
    sc.frame_set(ctx.shot["start"] + 7)
    for o in allm:
        if o.name.startswith("Mesh_"): z = min((o.matrix_world @ v.co).z for v in o.data.vertices); print("TYRE", o.name, "gap to the road %.1f mm" % (1000 * (z - H(o.matrix_world.translation.x, o.matrix_world.translation.y))))
    ctx.hero.append(root); ctx.car = root
    if dust: K.dust_trail(sc, root, lambda f: (LANE, y_at(f) + 1.5, 0), fps, ctx.shot["start"] - 75, ctx.shot["end"] + 1)
    sc.cycles.volume_step_rate = 2 if ctx.mode == "preview" else 1
    return root, H
