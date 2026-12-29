"""get_asset.py <project> <id> [<id> ...] [--res 2k] : free CC0 skies, ground textures and models from Poly Haven -> assets/<id>/, and a line in CREDITS.md.
get_asset.py --find "desert sunset" [--type hdris|textures|models] : search (then LOOK at polyhaven.com/a/<id> before choosing)"""
import argparse, hashlib, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
API = "https://api.polyhaven.com"
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "realistic-blender-video/1.0"}), timeout=120).read()
def fetch(j):
    u, p, md5 = j
    if os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == md5: return
    os.makedirs(os.path.dirname(p), exist_ok=True); b = get(u)
    if md5 and hashlib.md5(b).hexdigest() != md5: raise SystemExit("damaged download: " + u)
    open(p + ".part", "wb").write(b); os.replace(p + ".part", p)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project", nargs="?"); ap.add_argument("ids", nargs="*"); ap.add_argument("--res", default="2k"); ap.add_argument("--find"); ap.add_argument("--type", default="all"); a = ap.parse_args()
    if a.find:
        d = json.loads(get(API + "/assets?type=" + a.type)); w = a.find.lower().split(); r = [(v.get("download_count", 0), k, v) for k, v in d.items() if all(x in " ".join([k, v["name"]] + v.get("tags", []) + v.get("categories", [])).lower() for x in w)]
        for n, k, v in sorted(r, key=lambda x: -x[0])[:25]: print("%-34s %s  %s" % (k, ["hdri", "texture", "model"][v["type"]], ("%.1f x %.1f m" % (v["dimensions"][0] / 1000, v["dimensions"][1] / 1000)) if v.get("dimensions") else ""))
        return
    if not a.project or not a.ids: ap.error("give a project and at least one id, or --find")
    jobs, cr = [], []
    for i in a.ids:
        f = json.loads(get("%s/files/%s" % (API, i))); info = json.loads(get("%s/info/%s" % (API, i))); d = os.path.join(a.project, "assets", i); pick = lambda x: x.get(a.res) or x[sorted(x, key=lambda k: int(k[:-1]))[0]]
        if "hdri" in f: e = pick(f["hdri"]); e = e.get("hdr") or e["exr"]; jobs.append((e["url"], os.path.join(d, i + os.path.splitext(e["url"])[1]), e["md5"]))
        elif info["type"] == 2: e = pick(f["gltf"])["gltf"]; jobs.append((e["url"], os.path.join(d, i + ".gltf"), e["md5"])); jobs += [(x["url"], os.path.join(d, k), x["md5"]) for k, x in e.get("include", {}).items()]
        else:
            for k, n in (("Diffuse", "color"), ("nor_gl", "normal"), ("Rough", "rough"), ("Displacement", "height")):
                if k in f: e = pick(f[k]); e = e.get("jpg") or e.get("png"); jobs.append((e["url"], os.path.join(d, n + os.path.splitext(e["url"])[1]), e["md5"]))
        cr.append("- %s, by %s, https://polyhaven.com/a/%s, CC0\n" % (info["name"], ", ".join(info["authors"]), i))
    with ThreadPoolExecutor(6) as ex: list(ex.map(fetch, jobs))
    p = os.path.join(a.project, "CREDITS.md"); old = open(p).read() if os.path.exists(p) else ""; open(p, "a").write("".join(x for x in cr if x not in old))
    print("%d files, %.0f MB in assets/: %s" % (len(jobs), sum(os.path.getsize(j[1]) for j in jobs) / 1e6, ", ".join(a.ids)))
if __name__ == "__main__": main()
