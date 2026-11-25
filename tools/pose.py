import math
from PIL import Image

W, H = 80, 72
LIGHT = (-0.55, -0.65, 0.52)
_l = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / _l for c in LIGHT)


def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


R = {  # light -> dark
    "skin": ["#fff3ea", "#ffdcc8", "#f5b99c", "#d88e78", "#9e5a52"],
    "hair": ["#fbf8ff", "#d9d2f4", "#aaa0d8", "#7a70b0", "#4a4280"],
    "coat": ["#5a5478", "#3e3a5a", "#2a2742", "#1c1a2e", "#110f1e"],
    "lining": ["#ff7a7a", "#e0404e", "#b0243a", "#7a1428", "#4a0c1c"],
    "leg": ["#4a4060", "#332c48", "#241f36", "#181426", "#0e0b18"],
    "boot": ["#7a5468", "#5a3a4e", "#402838", "#2a1826", "#180e16"],
    "glove": ["#5a4a6a", "#40344e", "#2c2238", "#1e1628", "#120c1a"],
    "gold": ["#fff2b0", "#ffd36a", "#d9a03c", "#9a6a22", "#5a3c12"],
    "steel": ["#ffffff", "#e2ecf6", "#a8b8cc", "#6a7a94", "#3a465c"],
    "glow": ["#ffffff", "#e8feff", "#9ff2ff", "#4ad0ee", "#1a8ab0"],
}
OUT = hx("#0c0812")

col = {}; own = {}; order = [0]


def put(x, y, c, tag):
    if 0 <= x < W and 0 <= y < H:
        col[(x, y)] = c; own[(x, y)] = tag


def ramp_pick(ramp, inten):
    # inten 0..1, 1 = brightest
    levels = [0.86, 0.66, 0.44, 0.22]
    for i, t in enumerate(levels):
        if inten >= t:
            return hx(R[ramp][i])
    return hx(R[ramp][4])


def shade_normal(nx, ny, bias=0.0):
    d = nx * nx + ny * ny
    nz = math.sqrt(max(0.0, 1 - d))
    v = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    return max(0.0, min(1.0, v * 0.85 + 0.2 + bias))


def capsule(a, b, ra, rb, ramp, tag, bias=0.0):
    ax, ay = a; bx, by = b
    minx = int(min(ax, bx) - max(ra, rb) - 1); maxx = int(max(ax, bx) + max(ra, rb) + 1)
    miny = int(min(ay, by) - max(ra, rb) - 1); maxy = int(max(ay, by) + max(ra, rb) + 1)
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            px, py = x + 0.5, y + 0.5
            t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
            cx, cy = ax + dx * t, ay + dy * t
            r = ra + (rb - ra) * t
            ex, ey = px - cx, py - cy
            if ex * ex + ey * ey <= r * r:
                put(x, y, ramp_pick(ramp, shade_normal(ex / r, ey / r, bias)), tag)


def ellipse(c, rx, ry, ramp, tag, bias=0.0):
    cx, cy = c
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x + 0.5 - cx) / rx; ny = (y + 0.5 - cy) / ry
            if nx * nx + ny * ny <= 1:
                put(x, y, ramp_pick(ramp, shade_normal(nx, ny, bias)), tag)


def inside(poly, x, y):
    n = len(poly); c = False
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def polygon(poly, ramp, tag, bias=0.0, centre=None):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    cx = centre[0] if centre else sum(xs) / len(xs); cy = centre[1] if centre else sum(ys) / len(ys)
    sx = (max(xs) - min(xs)) / 2 + 1; sy = (max(ys) - min(ys)) / 2 + 1
    pts = [(x, y) for y in range(int(min(ys)), int(max(ys)) + 1) for x in range(int(min(xs)), int(max(xs)) + 1)
           if inside(poly, x + 0.5, y + 0.5)]
    S = set(pts)
    for (x, y) in pts:
        nx = (x + 0.5 - cx) / sx * 0.8; ny = (y + 0.5 - cy) / sy * 0.8
        b = bias
        if (x - 1, y) not in S or (x, y - 1) not in S: b += 0.18
        if (x + 1, y) not in S or (x, y + 1) not in S: b -= 0.18
        put(x, y, ramp_pick(ramp, shade_normal(nx, ny, b)), tag)


def bezier(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def strand(pts, r0, r1, ramp, tag, bias=0.0):
    for i in range(len(pts) - 1):
        t0 = i / (len(pts) - 1); t1 = (i + 1) / (len(pts) - 1)
        capsule(pts[i], pts[i + 1], r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1, ramp, tag, bias)


# ================= POSE (facing right, sword-ready lunge) =================
head = (44, 15)
neck = (42, 23)
chest = (40, 30)
pelvis = (37, 42)
sh_f, el_f, ha_f = (45, 27), (51, 33), (57, 30)   # front arm: sword hand forward
sh_b, el_b, ha_b = (36, 28), (30, 34), (25, 38)   # back arm out for balance
hip_f, kn_f, an_f = (40, 44), (49, 53), (50, 66)  # front leg bent forward
hip_b, kn_b, an_b = (34, 44), (27, 55), (17, 65)  # back leg extended

# --- back layers ---
# coat tails flowing behind
polygon([(34, 36), (30, 40), (20, 46), (10, 52), (6, 50), (12, 56), (20, 55), (14, 60), (24, 58), (33, 50), (38, 44)],
        "coat", "coat_tail", bias=-0.15)
polygon([(32, 42), (22, 48), (14, 54), (20, 54), (30, 48)], "lining", "lining", bias=-0.1)
# ponytail flowing back
pt = bezier((38, 7), (28, 4), (20, 14), (8, 22), 40)
strand(pt, 4.6, 1.4, "hair", "pony")
pt2 = bezier((38, 9), (29, 8), (22, 17), (11, 25), 40)
strand(pt2, 3.6, 1.0, "hair", "pony", bias=-0.15)
strand(bezier((30, 9), (22, 12), (16, 20), (6, 27), 30), 1.6, 0.6, "hair", "pony", bias=-0.25)

# back arm
capsule(sh_b, el_b, 3.0, 2.4, "coat", "arm_b", -0.12)
capsule(el_b, ha_b, 2.4, 1.8, "coat", "arm_b", -0.12)
ellipse(ha_b, 2.2, 2.2, "glove", "glove_b", -0.1)

# back leg
capsule(hip_b, kn_b, 4.0, 3.0, "leg", "leg_b", -0.15)
capsule(kn_b, an_b, 3.0, 2.3, "boot", "boot_b", -0.1)
polygon([(13, 63), (19, 62), (20, 67), (11, 67)], "boot", "boot_b", -0.1)
capsule((25.5, 54.5), (28.5, 55.5), 1.1, 1.1, "gold", "cuff_b", -0.1)

# --- torso ---
polygon([(35, 25), (46, 25), (47, 30), (44, 35), (44, 41), (34, 41), (35.5, 35), (34, 30)], "coat", "torso", centre=(38, 29))
capsule((41, 27), (44, 32), 0.6, 0.6, "lining", "trim")
# skirt / coat front flap
polygon([(32, 40), (44, 40), (48, 47), (44, 49), (39, 47), (33, 49), (30, 46)], "coat", "skirt", centre=(39, 42))
polygon([(33, 46), (39, 46.5), (44, 48.5), (43, 50), (39, 48.5), (33, 50.5)], "lining", "hem")
# belt
capsule((33, 40), (44, 40), 1.0, 1.0, "lining", "belt")
put(40, 40, hx(R["gold"][1]), "belt"); put(41, 40, hx(R["gold"][2]), "belt")

# --- front leg ---
capsule(hip_f, kn_f, 4.2, 3.2, "leg", "leg_f")
capsule(kn_f, an_f, 3.2, 2.5, "boot", "boot_f")
polygon([(47, 64), (53, 64), (57, 67), (47, 68)], "boot", "boot_f")
capsule((47.5, 54.5), (52, 54), 1.1, 1.1, "gold", "cuff_f")

# --- neck, scarf, head ---
capsule(neck, (42, 26), 2.2, 2.2, "skin", "neck", -0.1)
scarf_tail = bezier((39, 26), (32, 23), (27, 27), (21, 21), 30)
strand(scarf_tail, 2.2, 1.0, "lining", "scarf")
capsule((38, 26), (46, 26), 2.6, 2.6, "lining", "scarf")

ellipse((41, 12), 8.0, 7.5, "hair", "hair")
ellipse((46.5, 15.5), 5.2, 6.0, "skin", "face", 0.38)
strand(bezier((40, 5), (46, 3), (52, 6), (53, 11), 16), 2.6, 1.6, "hair", "hair", 0.05)
# side & back hair hanging
strand(bezier((38, 12), (36, 18), (37, 22), (35, 27), 20), 3.5, 1.5, "hair", "hair", -0.08)
# bangs (sweeping toward face)
strand(bezier((46, 6), (49, 9), (50, 13), (49, 17), 16), 2.0, 0.6, "hair", "hair", 0.05)
strand(bezier((42, 6), (45, 10), (45, 14), (44, 18), 16), 2.0, 0.6, "hair", "hair", 0.05)
strand(bezier((49, 7), (51, 10), (52, 12), (52, 15), 12), 1.6, 0.5, "hair", "hair", 0.05)
# ribbon
ellipse((37, 6), 2.0, 1.6, "lining", "ribbon"); ellipse((34, 5), 1.6, 1.2, "lining", "ribbon")
strand([(36, 7), (33, 10), (31, 12)], 0.9, 0.5, "lining", "ribbon")

# --- front arm + sword ---
capsule(sh_f, el_f, 3.0, 2.5, "coat", "arm_f")
capsule(el_f, ha_f, 2.5, 2.0, "coat", "arm_f")
capsule((53, 32), (55, 31), 2.4, 2.4, "lining", "cuff")
# sword: blade raised forward-up
blade_a = (59, 28); blade_b = (78, 7)
capsule(blade_a, blade_b, 2.4, 0.7, "steel", "blade")
# glowing edge line
for i in range(40):
    t = i / 39
    x = round(blade_a[0] + (blade_b[0] - blade_a[0]) * t + 0.6)
    y = round(blade_a[1] + (blade_b[1] - blade_a[1]) * t + 0.6)
    put(x, y, hx(R["glow"][2]), "blade_glow")
capsule((54.5, 25), (61.5, 32), 1.2, 1.2, "gold", "guard")
capsule((57, 30), (54, 33), 1.0, 1.0, "boot", "grip")
ellipse((53, 34), 1.2, 1.2, "gold", "pommel")
ellipse(ha_f, 2.3, 2.3, "glove", "glove_f")

# ================= face details (hand placed) =================
FD = {
    # near eye (big anime eye) around x 46-49, y 13-17
    (46, 13): "#1a1020", (47, 13): "#1a1020", (48, 13): "#1a1020", (49, 13): "#1a1020",
    (46, 14): "#1a1020", (47, 14): "#ffffff", (48, 14): "#e0405e", (49, 14): "#6e1430",
    (46, 15): "#6e1430", (47, 15): "#e0405e", (48, 15): "#ff8aa0", (49, 15): "#e0405e",
    (47, 16): "#b02a48", (48, 16): "#e0405e",
    # far eye (partial)
    (51, 13): "#1a1020", (52, 13): "#1a1020",
    (51, 14): "#e0405e", (52, 14): "#1a1020",
    (51, 15): "#b02a48",
    # brows
    (46, 11): R["hair"][4], (47, 11): R["hair"][4], (48, 11): R["hair"][3],
    # blush, nose, mouth
    (46, 17): "#ffb0a8", (47, 17): "#ffb0a8",
    (51, 17): R["skin"][3],
    (49, 20): "#a0484e", (50, 20): "#c06a6a",
}
for k, v in FD.items():
    put(k[0], k[1], hx(v) if isinstance(v, str) else v, "eye")

# ================= outline (selective) =================
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for (x, y), c in col.items():
    img.putpixel((x, y), c + (255,))
filled = set(col)
for y in range(H):
    for x in range(W):
        if (x, y) in filled:
            continue
        if any((x + dx, y + dy) in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            img.putpixel((x, y), OUT + (255,))
# internal part separation lines: darken a pixel when the part above/left differs (not for small details)
skip = {"eye", "blade_glow", "belt", "ribbon", "face"}
groups = {"arm_f": "arm", "cuff": "arm", "glove_f": "arm"}
for (x, y), t in own.items():
    if t in skip:
        continue
    for nx, ny in ((x, y - 1), (x - 1, y)):
        o = own.get((nx, ny))
        if o and o != t and o not in skip and groups.get(o, o) != groups.get(t, t):
            c = col[(x, y)]
            img.putpixel((x, y), tuple(int(v * 0.45) for v in c) + (255,))
            break
img.save("pose_raw.png")
img.resize((W * 8, H * 8), Image.NEAREST).save("pose_x8.png")
print("ok")
