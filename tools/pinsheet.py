# Turns a pin sheet into lat/lon pins for one day and adds them to /home/user/osm/pinsheets.json.
# usage: python3 pinsheet.py YYYY-MM-DD sheet.json
# sheet.json: {"1": {"on": 12, "side": "L", "from_side": 6, "unit": "m"}, ...}
#   on        = distance in from the front edge of the green, along the line of approach
#   side/from_side = distance in from the left (L) or right (R) edge, looking from the fairway
#   unit      = "m" or "paces" (a pace counted as 0.9 m)
import sys, json, math
C = json.load(open("/home/user/osm/santander_course.json"))
date, sheet = sys.argv[1], json.load(open(sys.argv[2]))
greens = [P for k, P in C["features"] if k == "green"]
def xy(o, ll):  # metres east, north of o
    return ((ll[1]-o[1])*111320*math.cos(math.radians(o[0])), (ll[0]-o[0])*111320)
def ll_of(o, p):
    return [o[0]+p[1]/111320, o[1]+p[0]/(111320*math.cos(math.radians(o[0])))]
def inpoly(p, P):
    c = False; j = len(P)-1
    for i in range(len(P)):
        a, b = P[i], P[j]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]: c = not c
        j = i
    return c
out = json.load(open("/home/user/osm/pinsheets.json"))
day = out.setdefault(date, {})
for h in C["holes"]:
    e = sheet.get(str(h["ref"]))
    if not e: continue
    k = 0.9 if e.get("unit", "m") == "paces" else 1.0
    end = h["line"][-1]
    G = min(greens, key=lambda P: min(math.dist(xy(end, q), (0, 0)) for q in P))
    a = xy(end, h["line"][-2])  # approach comes from the previous point of the line of play
    L = math.hypot(*a); u = (-a[0]/L, -a[1]/L); v = (u[1], -u[0])  # u: into the green, v: to the right
    P = [xy(end, q) for q in G]
    U = lambda p: p[0]*u[0]+p[1]*u[1]; V = lambda p: p[0]*v[0]+p[1]*v[1]
    vs = [V(p) for p in P]; vmin, vmax = min(vs), max(vs)
    off = e["from_side"]*k
    pv = vmin+off if e["side"].upper() == "L" else vmax-off
    # front edge at that lateral position: walk along u from well short of the green until inside it
    t = min(U(p) for p in P)-5
    while not inpoly((u[0]*t+v[0]*pv, u[1]*t+v[1]*pv), P) and t < max(U(p) for p in P): t += 0.1
    pu = t+e["on"]*k
    day[str(h["ref"])] = ll_of(end, (u[0]*pu+v[0]*pv, u[1]*pu+v[1]*pv))
    print(h["ref"], day[str(h["ref"])])
json.dump(out, open("/home/user/osm/pinsheets.json", "w"))
