"""Driving beside the car, low at the front wheel, looking towards the sun."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import world
from mathutils import Vector
def build(ctx):
    a, b, fps = ctx.shot["start"], ctx.shot["end"], ctx.project["fps"]; Y = lambda f: 30 - 26 * (f - a) / fps; car, H = world.build(ctx, Y); K = ctx.kit; cam = K.camera(ctx.scene, (-5, 0, .6), (0, 0, .6), 32, 5.6, 3)
    for f in range(a - 1, b + 2): t = (f - a) / (b - a); y = Y(f); K.aim(cam, (-5.6 + .4 * t, y - 3.6 + 1.5 * t, .52 + .12 * t), (world.LANE, y - .35 + .3 * t, .62)); K.key(cam, f)
    K.shake(cam, range(a - 1, b + 2), .28, 3.2, fps, 5)
