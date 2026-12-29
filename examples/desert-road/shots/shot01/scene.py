"""Long lens, low by the road: the car comes out of the sunset with its dust behind it."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import world
from mathutils import Vector
def build(ctx):
    a, b, fps = ctx.shot["start"], ctx.shot["end"], ctx.project["fps"]; Y = lambda f: 54 - 26 * (f - a) / fps; car, H = world.build(ctx, Y); K = ctx.kit; cam = K.camera(ctx.scene, (1.2, -26, 1.0), (0, 40, 1), 110, 2.8)
    for f in range(a - 1, b + 2): p = Vector((world.LANE * .7, Y(f) + .6, .95)); K.aim(cam, (1.2, -26, 1.0), p); cam.data.dof.focus_distance = (p - cam.location).length - 2; K.key(cam, f); cam.data.dof.keyframe_insert("focus_distance", frame=f)
    K.shake(cam, range(a - 1, b + 2), .07, 2.0, fps, 2)
