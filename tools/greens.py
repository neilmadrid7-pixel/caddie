# Crops each Golf Santander green out of IGN's 50 cm terrain model (MDT50cm, PNOA LiDAR 3rd coverage)
# and writes /home/user/osm/greens.json for build.py: a north-up grid per hole, 0.5 m cells, heights in mm.
# usage: python3 greens.py tile1.tif tile2.tif ...
import sys, json, math, base64
import numpy as np, rasterio
from rasterio.merge import merge
from pyproj import Transformer
from scipy.ndimage import gaussian_filter, map_coordinates

C = json.load(open("/home/user/osm/santander_course.json"))
srcs = [rasterio.open(p) for p in sys.argv[1:]]
mosaic, tr = merge(srcs)
Z = mosaic[0].astype("float64")
nod = srcs[0].nodata
if nod is not None:
    Z[Z == nod] = np.nan
crs = srcs[0].crs
to_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
print("mosaic", Z.shape, crs, file=sys.stderr)

def inpoly(p, P):
    c = False
    j = len(P) - 1
    for i in range(len(P)):
        a, b = P[i], P[j]
        if (a[0] > p[0]) != (b[0] > p[0]) and p[1] < (b[1] - a[1]) * (p[0] - a[0]) / (b[0] - a[0]) + a[1]:
            c = not c
        j = i
    return c

greens = [P for k, P in C["features"] if k == "green"]
out = {}
for h in C["holes"]:
    end = h["line"][-1]
    # the green the hole's line ends in (or nearest to its end)
    best = min(greens, key=lambda P: 0 if inpoly(end, P) else min(math.hypot((q[0]-end[0])*111320, (q[1]-end[1])*111320*math.cos(math.radians(end[0]))) for q in P))
    la = [q[0] for q in best]; lo = [q[1] for q in best]
    m = 6.0  # metres of margin around the green
    cl = math.cos(math.radians(sum(la) / len(la)))
    dlat = 0.5 / 111320; dlon = 0.5 / (111320 * cl)
    n = max(la) + m / 111320; s = min(la) - m / 111320
    w = min(lo) - m / (111320 * cl); e = max(lo) + m / (111320 * cl)
    ny = int(round((n - s) / dlat)); nx = int(round((e - w) / dlon))
    lats = n - (np.arange(ny) + 0.5) * dlat
    lons = w + (np.arange(nx) + 0.5) * dlon
    LO, LA = np.meshgrid(lons, lats)
    X, Y = to_utm.transform(LO, LA)
    col = (X - tr.c) / tr.a - 0.5
    row = (Y - tr.f) / tr.e - 0.5
    v = map_coordinates(Z, [row, col], order=1, mode="nearest")
    if np.isnan(v).any() or (row < 0).any() or (col < 0).any() or (row > Z.shape[0]-1).any() or (col > Z.shape[1]-1).any():
        print("hole", h["ref"], "not fully covered", file=sys.stderr)
        continue
    v = gaussian_filter(v, 3.0)  # take out LiDAR noise and grass texture: keeps contours 2 m and wider
    base = float(np.floor(v.min() * 1000) / 1000)
    q = np.round((v - base) * 1000).astype("<u2")
    out[h["ref"]] = {"n": n, "w": w, "dlat": dlat, "dlon": dlon, "nx": nx, "ny": ny, "base": base,
                     "d": base64.b64encode(q.tobytes()).decode()}
    print("hole", h["ref"], nx, ny, "relief %.2f m" % (v.max() - v.min()), file=sys.stderr)
json.dump(out, open("/home/user/osm/greens.json", "w"))
print("greens", len(out), file=sys.stderr)
