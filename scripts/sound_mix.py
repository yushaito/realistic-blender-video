"""sound_mix.py <project> [cues.json] [--out name] : builds sound/<name>.wav (+ _fx.wav, _music.wav) from a cue sheet. Default sheet: sound/cues.json
{"target_lufs": -14, "ceiling_db": -1,
 "music": {"file": "assets/song.wav", "from": 44.8, "lufs": -20, "auto": [[0,0],[20.6,-30],[23,-6]], "duck": 0.5},
 "buses": {"blast": {"lufs": -5, "window": [20.8, 21.1], "auto": [[20.8,3],[21.3,-6]], "density": 0.4, "presence": 0.5, "echo": 0.16}},
 "cues": [{"bus":"blast","frame":624,"file":"assets/boom.wav","from":3.1,"dur":2.6,"rate":0.9,"gain":4,"wide":true},
          {"bus":"blast","frame":624,"synth":"sub","f0":78,"f1":31,"dur":1.5,"decay":0.5,"gain":4},
          {"bus":"blast","frame":624,"synth":"crack","decay":0.016,"lo":1200,"hi":14000,"gain":2}]}
cue: frame (or at, seconds), from/dur in seconds, rate (<1 deeper and longer), gain dB, pan -1..1, pan_to (moves), lo/hi filters in Hz, fade_in, fade_out,
     wide (two slightly different copies left and right), align (default true: the ENERGY of the sound lands on the frame, not its quiet start; false for beds like wind).
bus: lufs + window = loudness of that bus in that window; auto = [second, dB] curve; density = saturation (small speakers), presence = extra 350-7000 Hz, echo = open-air tail.
music duck: how strongly it makes room, band by band, while effects are loud (0 off, 1 strong)."""
import argparse, json, os, sys
from fractions import Fraction
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly, fftconvolve, lfilter
from scipy.ndimage import uniform_filter1d as U, maximum_filter1d as X
import common as C
SR = 48000; D = lambda d: 10 ** (np.asarray(d) / 20)

def kweight(x):
    def bq(f, q, g=None):
        w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); co = np.cos(w)
        if g is None: b, a = [(1 + co) / 2, -(1 + co), (1 + co) / 2], [1 + al, -2 * co, 1 - al]
        else: A = 10 ** (g / 40); r = 2 * np.sqrt(A) * al; b = [A * ((A + 1) + (A - 1) * co + r), -2 * A * ((A - 1) + (A + 1) * co), A * ((A + 1) + (A - 1) * co - r)]; a = [(A + 1) - (A - 1) * co + r, 2 * ((A - 1) - (A + 1) * co), (A + 1) - (A - 1) * co - r]
        return np.array(b) / a[0], np.array(a) / a[0]
    return lfilter(*bq(38.135, .5003), lfilter(*bq(1681.97, .7072, 3.9998), x, axis=0), axis=0)
def loud(x): return -.691 + 10 * np.log10((kweight(x) ** 2).mean(0).sum() + 1e-12)
def integrated(x):
    k = kweight(x) ** 2; b, h = int(.4 * SR), int(.1 * SR)
    if len(x) < b: return loud(x)
    cs = np.vstack([[0, 0], np.cumsum(k, 0)]); i = np.arange(0, len(x) - b + 1, h); p = ((cs[i + b] - cs[i]) / b).sum(1); l = -.691 + 10 * np.log10(p + 1e-12); g = l > -70
    if not g.any(): return -70.
    g &= l > -.691 + 10 * np.log10(p[g].mean()) - 10; return -.691 + 10 * np.log10(p[g].mean())
def band(x, lo, hi, o=4): return sosfiltfilt(butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), x, axis=0)
def read(p):
    try: x, sr = sf.read(p, always_2d=True)
    except Exception as e: raise SystemExit("cannot read %s (%s). Use wav, flac, ogg or mp3." % (p, e))
    if sr != SR: f = Fraction(SR, sr); x = resample_poly(x, f.numerator, f.denominator, axis=0)
    return x[:, :2] if x.shape[1] > 1 else np.repeat(x, 2, 1)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("sheet", nargs="?"); ap.add_argument("--out", default="mix"); a = ap.parse_args(); c = C.load(a.project); q = json.load(open(a.sheet or os.path.join(c["dir"], "sound", "cues.json"))); fps = c["fps"]; n = round(c["frames"] / fps * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(5); cache = {}
    path = lambda p: p if os.path.isabs(p) else os.path.join(c["dir"], p)
    def curve(pts, sm=.006): return D(U(np.interp(tt, [p[0] for p in pts], [p[1] for p in pts]), max(1, int(sm * SR))))[:, None]
    def piece(e, rate):
        if "synth" in e:
            t = np.arange(int(e.get("dur", .5) * SR)) / SR; dec = e.get("decay", .3)
            if e["synth"] == "sub": f1 = e.get("f1", 32); s = np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f1 + (e.get("f0", 75) - f1) * np.exp(-t / .16)) / SR) * np.exp(-t / dec)); s[:90] *= np.linspace(0, 1, 90)
            elif e["synth"] == "crack": s = band(rng.standard_normal(len(t)) * (np.exp(-t / dec) + .18 * np.exp(-t / (6 * dec))), e.get("lo", 1200), e.get("hi", 13000))
            else: raise SystemExit("unknown synth " + e["synth"])
            m = min(len(s), 2000); s[-m:] *= np.linspace(1, 0, m); return s / (np.sqrt(U(s ** 2, int(.01 * SR))).max() + 1e-9)
        p = path(e["file"])
        if p not in cache: cache[p] = read(p).mean(1)
        t0, dur = e.get("from", 0), e.get("dur", 2); al = e.get("align", True); pre = .05 if al else 0; s = cache[p][max(0, int((t0 - pre) * SR)):int((t0 + dur * rate + 1) * SR)]
        if len(s) < 100: raise SystemExit("%s has no sound at %.2f s" % (e["file"], t0))
        fr = Fraction(1 / rate).limit_denominator(200); s = resample_poly(s, fr.numerator, fr.denominator)
        if al: k = np.sqrt(U(s[:int(.9 * SR)] ** 2, int(.02 * SR))); s = s[max(0, int(np.argmax(k > .6 * k.max())) - int(.004 * SR)):]
        s = s[:int(dur * SR)].copy()
        if e.get("lo"): s = sosfilt(butter(2, e["lo"], "high", fs=SR, output="sos"), s)
        if e.get("hi"): s = sosfilt(butter(2, e["hi"], "low", fs=SR, output="sos"), s)
        i, o = max(1, int(e.get("fade_in", .002) * SR)), min(len(s), max(1, int(e.get("fade_out", .3) * SR))); s[:i] *= np.linspace(0, 1, len(s[:i])); s[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2; return s / (np.sqrt(U(s ** 2, int(.05 * SR))).max() + 1e-9)
    bus = {}
    def put(b, s, t, db, p0, p1):
        i = int(t * SR)
        if i < 0: s = s[-i:]; i = 0
        s = s[:max(0, n - i)]; th = (np.linspace(p0, p1, len(s)) + 1) * np.pi / 4; b[i:i + len(s)] += np.stack([np.cos(th), np.sin(th)], 1) * s[:, None] * D(db)
    for e in q["cues"]:
        b = bus.setdefault(e.get("bus", "fx"), np.zeros((n, 2))); t = e["frame"] / fps if "frame" in e else e["at"]; r, g, p = e.get("rate", 1), e.get("gain", 0), e.get("pan", 0)
        if e.get("align", True): t -= .004
        if e.get("wide") and "file" in e: put(b, piece(e, r), t, g - 2, -.75, -.75); put(b, piece(e, r * .955), t + .009, g - 2, .75, .75)
        else: put(b, piece(e, r), t, g, p, e.get("pan_to", p))
    fx = np.zeros((n, 2))
    for k, x in bus.items():
        o = q.get("buses", {}).get(k, {}); x = x * curve(o["auto"]) if o.get("auto") else x
        if o.get("density"): m = np.abs(x).max() + 1e-9; x = (1 - o["density"]) * x / m + o["density"] * np.tanh(2.2 * x / m)
        if o.get("presence"): h = band(x, 350, 7000); h = np.tanh(4 * h / (np.abs(x).max() + 1e-9)) * np.abs(x).max(); x = x * .8 + h * o["presence"]
        if o.get("echo"):
            m = int(3 * SR); t = np.arange(m) / SR; ir = band(rng.standard_normal((m, 2)) * np.exp(-2.7 * t)[:, None] * np.clip(t / .05, 0, 1)[:, None], 70, 2600); ir /= np.sqrt((ir ** 2).sum(0)); w = np.stack([fftconvolve(x[:, i], ir[:, i])[:n] for i in (0, 1)], 1); dl = int(.09 * SR); x = x + np.vstack([np.zeros((dl, 2)), w])[:n] * o["echo"]
        if "lufs" in o: s0, s1 = o.get("window", [0, n / SR]); x = x * D(o["lufs"] - loud(x[int(s0 * SR):int(s1 * SR)]))
        fx += x
    mu = np.zeros((n, 2)); mc = q.get("music")
    if mc:
        m = read(path(mc["file"]))[int(mc.get("from", 0) * SR):][:n]; mu[:len(m)] = m; mu *= D(mc.get("lufs", -20) - integrated(mu)); e = int(.5 * SR); mu[-e:] *= np.linspace(1, 0, e)[:, None]
        if mc.get("auto"): mu *= curve(mc["auto"], .05)
        if mc.get("duck", .5) and len(q["cues"]):
            y = np.zeros_like(mu)
            for lo, hi in ((None, 160), (160, 600), (600, 2500), (2500, None)): d = 20 * np.log10(np.sqrt(U((band(fx, lo, hi) ** 2).mean(1), int(.04 * SR))) + 1e-5); g = -np.clip((X(d, int(.06 * SR)) - np.percentile(d, 50)) * mc.get("duck", .5), 0, 8); y += band(mu, lo, hi) * D(U(g, int(.12 * SR)))[:, None]
            mu = y
    x = band(fx + mu, 25, None); tgt, ceil = q.get("target_lufs", -14), float(D(q.get("ceiling_db", -1) - .1)); pre = tgt - integrated(x)
    for _ in range(6):      # look-ahead limiter on the 4x oversampled peak, repeated until the loudness is right
        y = x * D(pre); pk = np.abs(resample_poly(y, 4, 1, axis=0)).max(1)[:4 * n].reshape(-1, 4).max(1); g = np.minimum(1, ceil / np.maximum(pk, 1e-9)); w = int(.004 * SR); g = U(-X(-g, 2 * w + 1), w); y = y * g[:, None]; I = integrated(y)
        if abs(I - tgt) < .05: break
        pre += tgt - I
    out = os.path.join(c["dir"], "sound", a.out)
    for s, v in (("", y), ("_fx", fx * D(pre)), ("_music", mu * D(pre))): sf.write(out + s + ".wav", v.astype(np.float32), SR, subtype="PCM_24" if not s else "FLOAT")
    print("wrote %s.wav | loudness %.1f LUFS | peak %.1f dB | strongest limiting %.1f dB" % (out, I, 20 * np.log10(np.abs(resample_poly(y, 4, 1, axis=0)).max()), 20 * np.log10(g.min())))
if __name__ == "__main__": main()
