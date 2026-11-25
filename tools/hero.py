from PIL import Image, ImageDraw, ImageFilter, ImageChops
import random, math

W, H = 48, 64

PAL = {
    "hair": ["#ffffff", "#dfe4f2", "#a9b0cc", "#6c7296"],
    "skin": ["#fff0e2", "#ffd9c0", "#f0b394", "#c47f68"],
    "coat": ["#5a67aa", "#3a4479", "#262d58", "#171b3a"],
    "scarf": ["#ff8a66", "#e3452f", "#a32822", "#5e1418"],
    "gold": ["#fff0a8", "#f0c050", "#b07a28", "#6a4416"],
    "pants": ["#4a4260", "#332d45", "#221e30", "#15121f"],
    "boot": ["#8a5e42", "#634030", "#432a20", "#2a1913"],
    "glove": ["#5a4a6a", "#3e3350", "#2a2238", "#1a1424"],
    "blade": ["#ffffff", "#c8f8ff", "#6ad9ee", "#2a8fb0"],
    "hilt": ["#6a4a3a", "#4a3026", "#2e1c16", "#1a100c"],
}
OUT = "#160f1e"


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Part:
    def __init__(self, name, ramp):
        self.name = name
        self.ramp = ramp
        self.mask = Image.new("L", (W, H), 0)
        self.d = ImageDraw.Draw(self.mask)

    def poly(self, pts):
        self.d.polygon(pts, fill=255)
        return self

    def ell(self, box):
        self.d.ellipse(box, fill=255)
        return self

    def rect(self, box):
        self.d.rectangle(box, fill=255)
        return self

    def line(self, pts, w=1):
        self.d.line(pts, fill=255, width=w)
        return self

    def erase_poly(self, pts):
        self.d.polygon(pts, fill=0)
        return self

    def has(self, x, y):
        return 0 <= x < W and 0 <= y < H and self.mask.getpixel((x, y)) > 0


def shade(part):
    """Return dict (x,y)->color index 0..3 with top-left light."""
    out = {}
    for y in range(H):
        for x in range(W):
            if not part.has(x, y):
                continue
            idx = 1
            if not part.has(x + 1, y + 1) or not part.has(x, y + 1) and not part.has(x + 1, y):
                idx = 3
            elif not part.has(x + 2, y + 2) or not part.has(x + 2, y):
                idx = 2
            if (not part.has(x - 1, y) or not part.has(x, y - 1)) and idx < 3:
                idx = 0
            out[(x, y)] = idx
    return out


# ---------- build parts, back to front ----------
parts = []

# scarf tail (behind body), flowing back-left
scarf_tail = Part("scarf_tail", PAL["scarf"])
scarf_tail.poly([(20, 22), (14, 23), (9, 25), (5, 24), (2, 27), (6, 29), (10, 28), (13, 30), (8, 33), (12, 34), (17, 30), (21, 26)])
parts.append(scarf_tail)

# back hair strands
hair_back = Part("hair_back", PAL["hair"])
hair_back.poly([(13, 10), (11, 16), (10, 22), (12, 27), (15, 24), (16, 29), (19, 24), (20, 14)])
parts.append(hair_back)

# back leg
leg_b = Part("leg_b", PAL["pants"])
leg_b.poly([(18, 43), (23, 43), (22, 52), (20, 56), (16, 56), (17, 50)])
parts.append(leg_b)
boot_b = Part("boot_b", PAL["boot"])
boot_b.poly([(15, 54), (21, 54), (21, 59), (22, 61), (13, 61), (14, 58)])
parts.append(boot_b)

# back arm
arm_b = Part("arm_b", PAL["coat"])
arm_b.poly([(17, 27), (20, 27), (19, 36), (16, 38), (15, 35)])
parts.append(arm_b)

# coat tails (long coat)
coat_t = Part("coat_t", PAL["coat"])
coat_t.poly([(17, 36), (31, 36), (34, 44), (33, 49), (29, 46), (25, 47), (20, 46), (14, 50), (13, 45)])
parts.append(coat_t)

# front leg
leg_f = Part("leg_f", PAL["pants"])
leg_f.poly([(24, 43), (30, 43), (31, 50), (30, 55), (26, 55), (25, 50)])
parts.append(leg_f)
boot_f = Part("boot_f", PAL["boot"])
boot_f.poly([(25, 53), (31, 53), (31, 57), (35, 59), (35, 61), (25, 61)])
parts.append(boot_f)

# torso coat
torso = Part("torso", PAL["coat"])
torso.poly([(19, 24), (29, 24), (31, 30), (31, 38), (17, 38), (17, 30)])
parts.append(torso)

# belt
belt = Part("belt", PAL["hilt"])
belt.rect((17, 36, 31, 37))
parts.append(belt)

# gold trim down coat front
trim = Part("trim", PAL["gold"])
trim.line([(27, 26), (28, 36)], 1)
trim.line([(28, 38), (30, 46)], 1)
parts.append(trim)

# sword (held low, pointing down-forward)
blade = Part("blade", PAL["blade"])
blade.poly([(33, 40), (35, 39), (46, 58), (47, 62), (44, 60)])
parts.append(blade)
guard = Part("guard", PAL["gold"])
guard.poly([(30, 40), (31, 38), (36, 37), (37, 39), (33, 41)])
parts.append(guard)

# front arm
arm_f = Part("arm_f", PAL["coat"])
arm_f.poly([(27, 25), (31, 26), (33, 33), (33, 37), (30, 37), (29, 32)])
parts.append(arm_f)
glove = Part("glove", PAL["glove"])
glove.ell((29, 35, 34, 40))
parts.append(glove)

# neck
neck = Part("neck", PAL["skin"])
neck.rect((23, 19, 26, 23))
parts.append(neck)

# scarf wrap
scarf = Part("scarf", PAL["scarf"])
scarf.poly([(18, 21), (24, 20), (30, 21), (31, 24), (28, 26), (22, 26), (18, 25)])
parts.append(scarf)

# face
face = Part("face", PAL["skin"])
face.poly([(18, 9), (31, 9), (32, 14), (31, 18), (28, 21), (24, 21), (19, 18)])
parts.append(face)

# front hair (bangs + top)
hair = Part("hair", PAL["hair"])
hair.ell((13, 1, 34, 18))
hair.erase_poly([(21, 11), (24, 9), (27, 12), (29, 9), (32, 13), (34, 18), (34, 22), (20, 22), (20, 14)])
# spiky bangs falling over face
hair.poly([(24, 8), (26, 15), (27, 9)])
hair.poly([(28, 8), (31, 14), (32, 9)])
hair.poly([(20, 9), (21, 16), (23, 10)])
# side lock in front of ear
hair.poly([(18, 10), (21, 10), (21, 20), (19, 22), (18, 17)])
# spikes on top/back
hair.poly([(17, 3), (6, 4), (10, 7), (8, 9), (15, 12)])
hair.poly([(15, 9), (6, 13), (10, 15), (14, 16)])
hair.poly([(18, 5), (17, 0), (22, 1), (25, 4)])
hair.poly([(26, 4), (29, 0), (33, 1), (33, 7)])
hair.poly([(32, 5), (36, 8), (33, 11)])
parts.append(hair)

# ---------- composite ----------
canvas = {}
owner = {}
for p in parts:
    sh = shade(p)
    for (x, y), i in sh.items():
        canvas[(x, y)] = p.ramp[i]
        owner[(x, y)] = p.name

# hair strand lines
for (x0, y0, x1, y1) in [(17, 4, 20, 12), (24, 2, 22, 8), (29, 3, 28, 8), (14, 8, 16, 15)]:
    n = max(abs(x1 - x0), abs(y1 - y0))
    for t in range(n + 1):
        x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
        if owner.get((x, y)) in ("hair",):
            canvas[(x, y)] = PAL["hair"][2]
# hair shine band
for (x, y) in [(20, 4), (21, 4), (22, 4), (23, 3), (24, 3), (25, 3), (19, 5)]:
    if owner.get((x, y)) == "hair":
        canvas[(x, y)] = PAL["hair"][0]

# eyes (near eye large, far eye small) - anime style
eye = {
    (24, 13): "#1b1424", (25, 13): "#1b1424", (26, 13): "#1b1424", (27, 13): "#1b1424",
    (24, 14): "#1a5f8a", (25, 14): "#ffffff", (26, 14): "#39c6e8", (27, 14): "#1b1424",
    (24, 15): "#39c6e8", (25, 15): "#39c6e8", (26, 15): "#8ff0ff", (27, 15): "#1b1424",
    (24, 16): "#1a5f8a", (25, 16): "#39c6e8", (26, 16): "#39c6e8",
    (30, 13): "#1b1424", (31, 13): "#1b1424",
    (30, 14): "#39c6e8", (31, 14): "#1b1424",
    (30, 15): "#1a5f8a",
    # brows
    (24, 11): PAL["hair"][3], (25, 11): PAL["hair"][3], (26, 11): PAL["hair"][3],
    (30, 11): PAL["hair"][3], (31, 11): PAL["hair"][3],
    # mouth & blush
    (28, 19): "#b0605a",
    (23, 17): "#ffb3a6", (24, 17): "#ffb3a6",
    # nose hint
    (30, 17): PAL["skin"][2],
}
for k, v in eye.items():
    canvas[k] = v

# scarf folds
for (x, y) in [(22, 22), (23, 23), (26, 22), (27, 23), (10, 27), (11, 27)]:
    if (x, y) in canvas:
        canvas[(x, y)] = PAL["scarf"][2]
# belt buckle
canvas[(26, 36)] = PAL["gold"][1]; canvas[(26, 37)] = PAL["gold"][2]
# blade core shine line
for t in range(0, 20):
    x = 34 + t * 12 // 20; y = 40 + t
    if owner.get((x, y)) == "blade":
        canvas[(x, y)] = PAL["blade"][0]

# ---------- selective outline ----------
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for (x, y), c in canvas.items():
    img.putpixel((x, y), hexrgb(c))

outline_px = []
for y in range(H):
    for x in range(W):
        if (x, y) in canvas:
            continue
        nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(n in canvas for n in nb):
            outline_px.append((x, y))
for (x, y) in outline_px:
    img.putpixel((x, y), hexrgb(OUT))

# internal boundaries between parts: darken the pixel on the lower/back side
for (x, y), c in list(canvas.items()):
    o = owner.get((x, y))
    if o is None or (x, y) in eye:
        continue
    up = owner.get((x, y - 1)); lf = owner.get((x - 1, y))
    if (up and up != o and up not in ("trim",) and o not in ("trim", "belt")) or (lf and lf != o and o not in ("trim", "belt") and lf not in ("trim",)):
        for p in parts:
            if p.name == o:
                img.putpixel((x, y), hexrgb(p.ramp[3]))
                break

img.save("hero_raw.png")
img.resize((W * 8, H * 8), Image.NEAREST).save("hero_x8.png")
print("ok")
