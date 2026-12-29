"""Shared helpers. A project is a folder with project.json; every script takes that folder as its first argument."""
import json, os, zlib, struct

def load(project):
    project = os.path.abspath(project)
    p = os.path.join(project, "project.json")
    if not os.path.exists(p):
        raise SystemExit("no project.json in %s (run init_project.py first)" % project)
    c = json.load(open(p)); c["dir"] = project
    return c

def save(c):
    json.dump({k: v for k, v in c.items() if k != "dir"}, open(os.path.join(c["dir"], "project.json"), "w"), indent=1)

def shot(c, n):
    for s in c["shots"]:
        if s["id"] == int(n):
            return s
    raise SystemExit("shot %s is not in project.json" % n)

def shots(c, spec="all"):
    return c["shots"] if spec in (None, "all") else [shot(c, x) for x in str(spec).split(",")]

def frames(spec, s=None):
    """'10-20', '10,12,30-40:5', 'all' (needs the shot) or 'key' (5 frames spread over the shot, first and last included)"""
    if spec in (None, "all"):
        return list(range(s["start"], s["end"] + 1))
    if spec == "key":
        a, b = s["start"], s["end"]; return sorted({round(a + (b - a) * k / 4) for k in range(5)})
    out = []
    for part in str(spec).split(","):
        step = 1
        if ":" in part:
            part, st = part.split(":"); step = int(st)
        if "-" in part:
            a, b = part.split("-"); out += range(int(a), int(b) + 1, step)
        else:
            out.append(int(part))
    return sorted(set(out))

def fname(f): return "f%04d.png" % f
def sdir(c, kind, n): return os.path.join(c["dir"], kind, "shot%02d" % int(n))   # kind: reference/frames, renders/preview, graded ...
def ref(c, n, f): return os.path.join(sdir(c, "reference/frames", n), fname(f))

def png_ok(path, full=False):
    """complete PNG? quick = signature and end marker; full = every checksum and all pixel data (finds damage after a power cut)"""
    try:
        with open(path, "rb") as fh:
            if not full:
                if fh.read(8) != b"\x89PNG\r\n\x1a\n": return False
                fh.seek(-8, 2); return fh.read(4) == b"IEND"
            b = fh.read()
        if b[:8] != b"\x89PNG\r\n\x1a\n": return False
        i, data = 8, []
        while i < len(b):
            n, t = struct.unpack(">I4s", b[i:i + 8]); d = b[i + 8:i + 8 + n]
            if zlib.crc32(t + d) != struct.unpack(">I", b[i + 8 + n:i + 12 + n])[0]: return False
            if t == b"IDAT": data.append(d)
            if t == b"IEND":
                zlib.decompress(b"".join(data)); return True
            i += 12 + n
    except Exception:
        pass
    return False
