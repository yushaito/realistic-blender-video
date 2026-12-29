"""Standing at the roadside: the car rushes past, the camera whips after it."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import world
from mathutils import Vector
def build(ctx):
    a, b, fps = ctx.shot["start"], ctx.shot["end"], ctx.project["fps"]; Y = lambda f: 27 - 28 * (f - a) / fps; car, H = world.build(ctx, Y); K = ctx.kit; c = (-7.6, 0, .85 + H(-7.6, 0)); cam = K.camera(ctx.scene, c, (0, 40, 1), 30, 5.6); hist = []
    for f in range(a - 1, b + 2):      # the operator follows about two frames late and never quite centres the car
        p = Vector((world.LANE, Y(max(a - 1, f - .7)) - .9, .75)); K.aim(cam, c, p); cam.data.dof.focus_distance = max(3, (Vector((world.LANE, Y(f), .7)) - cam.location).length); K.key(cam, f); cam.data.dof.keyframe_insert("focus_distance", frame=f)
    K.shake(cam, range(a - 1, b + 2), .22, 2.6, fps, 8)
