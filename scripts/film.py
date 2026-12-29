"""film.py <project> <frames folder, e.g. graded/final> [--audio sound/mix.wav] [--out film/film.mp4]
Joins all shots in order with the sound (Blender makes the mp4, no ffmpeg needed) and checks the result against the frames."""
import argparse, json, os, subprocess, sys, tempfile
def inside():
    import bpy
    a = json.loads(sys.argv[sys.argv.index("--") + 1]); sc = bpy.context.scene; r = sc.render; r.fps = max(1, round(a["fps"])); r.fps_base = r.fps / a["fps"]; r.resolution_x, r.resolution_y, r.resolution_percentage = *a["size"], 100
    se = sc.sequence_editor_create(); st = se.strips if hasattr(se, "strips") else se.sequences; n = 1
    for i, d in enumerate(a["parts"]):
        v = st.new_image("p%d" % i, d[0], 1, n)
        for p in d[1:]: v.elements.append(os.path.basename(p))
        n += len(d)
    if a["audio"]: st.new_sound("sound", a["audio"], 2, 1)
    sc.frame_start, sc.frame_end = 1, n - 1; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"      # any other transform changes the graded picture a second time
    sc.view_settings.exposure, sc.view_settings.gamma = 0, 1; sc.sequencer_colorspace_settings.name = "sRGB"
    if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"; f = r.ffmpeg; f.format, f.codec, f.constant_rate_factor, f.ffmpeg_preset = "MPEG4", "H264", "HIGH", "GOOD"
    if a["audio"]: f.audio_codec, f.audio_bitrate, f.audio_channels, f.audio_mixrate = "AAC", 320, "STEREO", 48000
    r.filepath = a["out"]; r.use_sequencer = True; bpy.ops.render.render(animation=True)
def main():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common as C, render, cv2, numpy as np
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("folder"); ap.add_argument("--audio"); ap.add_argument("--out", default="film/film.mp4"); a = ap.parse_args(); c = C.load(a.project); full = lambda p: p if os.path.isabs(p) else os.path.join(c["dir"], p); parts = []
    for s in c["shots"]:
        d = [os.path.join(C.sdir(c, a.folder, s["id"]), C.fname(f)) for f in C.frames("all", s)]; miss = [p for p in d if not C.png_ok(p)]
        if miss: sys.exit("%d frames missing or damaged, first: %s" % (len(miss), miss[0]))
        parts.append(d)
    h, w = cv2.imread(parts[0][0]).shape[:2]; out = full(a.out); os.makedirs(os.path.dirname(out), exist_ok=True)
    if a.audio and not os.path.exists(full(a.audio)): sys.exit("no such sound file: " + full(a.audio))
    p = subprocess.run([render.find(c), "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", json.dumps(dict(parts=parts, audio=full(a.audio) if a.audio else None, out=out, fps=c["fps"], size=[w, h]))], capture_output=True, text=True)
    if p.returncode or not os.path.exists(out): sys.exit("Blender failed:\n" + (p.stdout + p.stderr)[-1500:])
    v = cv2.VideoCapture(out); al = [q for d in parts for q in d]; n = 0; worst = (0, 0)
    while True:
        ok, im = v.read()
        if not ok: break
        if n % 10 == 0 and n < len(al): worst = max(worst, (float(np.abs(cv2.resize(im, (320, 180)).astype(int) - cv2.resize(cv2.imread(al[n]), (320, 180))).mean()), n))
        n += 1
    print("wrote %s | %d of %d frames, %.3f fps, %dx%d | largest difference to the pictures %.1f/255 at f%d%s" % (out, n, len(al), v.get(5), w, h, *worst, "  <- colours changed, check the view transform" if worst[0] > 6 else "")); sys.exit(n != len(al))
if __name__ == "__main__":
    try: import bpy
    except ImportError: main()
    else: inside()
