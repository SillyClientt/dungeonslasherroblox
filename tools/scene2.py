from PIL import Image, ImageDraw, ImageFilter, ImageChops
import random, math

random.seed(7)
BW, BH = 200, 112
S = 6
bg = Image.new("RGBA", (BW, BH), (14, 11, 22, 255))
d = ImageDraw.Draw(bg)

stone = [(46, 42, 62), (36, 33, 50), (27, 24, 39), (20, 17, 30)]
# back wall bricks with depth fade
for row in range(0, 84, 6):
    off = 0 if (row // 6) % 2 == 0 else 7
    for x in range(-14, BW, 14):
        bx = x + off
        c = random.choice(stone[1:3])
        d.rectangle((bx, row, bx + 12, row + 4), fill=c)
        d.line((bx, row, bx + 12, row), fill=stone[0])
        d.line((bx, row + 4, bx + 12, row + 4), fill=stone[3])
        if random.random() < 0.25:
            cx = bx + random.randint(2, 10)
            d.point((cx, row + random.randint(1, 3)), fill=stone[3])

# pillars
for px in (22, 160):
    d.rectangle((px, 0, px + 18, 86), fill=(52, 47, 70))
    d.rectangle((px + 13, 0, px + 18, 86), fill=(35, 31, 50))
    d.rectangle((px, 0, px + 2, 86), fill=(70, 64, 92))
    for yy in range(8, 86, 12):
        d.line((px, yy, px + 18, yy), fill=(30, 27, 44))
    d.rectangle((px - 3, 80, px + 21, 86), fill=(60, 55, 80))
    d.line((px - 3, 80, px + 21, 80), fill=(84, 78, 108))
    # hanging moss
    for k in range(5):
        mx = px + random.randint(0, 18)
        ln = random.randint(4, 14)
        d.line((mx, 0, mx, ln), fill=(40, 70, 52))
        d.point((mx, ln), fill=(70, 110, 70))

# torches on pillars
torches = [(31, 40), (169, 40)]
for tx, ty in torches:
    d.rectangle((tx - 1, ty, tx + 1, ty + 6), fill=(80, 55, 40))
    d.polygon([(tx - 2, ty), (tx, ty - 6), (tx + 2, ty)], fill=(255, 170, 60))
    d.point((tx, ty - 2), fill=(255, 240, 180))
    d.point((tx, ty - 3), fill=(255, 220, 120))

# floor
floor = [(58, 50, 72), (44, 38, 58), (32, 28, 44), (22, 19, 32)]
d.rectangle((0, 86, BW, BH), fill=floor[2])
d.line((0, 86, BW, 86), fill=floor[0])
d.line((0, 87, BW, 87), fill=floor[1])
for x in range(0, BW, 16):
    off = 8 if (x // 16) % 2 else 0
    d.line((x + off, 88, x + off - 6, BH), fill=floor[3])
for y in (95, 104):
    d.line((0, y, BW, y), fill=floor[3])
# grass tufts & pebbles
for i in range(40):
    gx = random.randint(0, BW)
    h = random.randint(1, 3)
    d.line((gx, 86, gx, 86 - h), fill=random.choice([(52, 92, 60), (70, 120, 72), (38, 70, 48)]))
for i in range(18):
    d.point((random.randint(0, BW), random.randint(89, BH - 1)), fill=floor[0])

# bones/skull prop
d.ellipse((128, 82, 133, 86), fill=(200, 196, 180))
d.point((129, 84), fill=(30, 25, 30)); d.point((131, 84), fill=(30, 25, 30))
d.line((134, 86, 140, 85), fill=(190, 186, 170))

# place sprite
hero = Image.open("heroine_raw.png").convert("RGBA")
_src = hero.copy(); _p = _src.load(); _hp = hero.load()
def _edge(x, y):
    if not (0 <= x < _src.width and 0 <= y < _src.height): return True
    r, g, b, a = _p[x, y]
    return a == 0 or (r, g, b) == (18, 12, 24)
def _mix(c, t, k): return tuple(int(c[i]*(1-k)+t[i]*k) for i in range(3)) + (255,)
for y in range(_src.height):
    for x in range(_src.width):
        r, g, b, a = _p[x, y]
        if a == 0 or (r, g, b) == (18, 12, 24): continue
        if _edge(x + 1, y):
            _hp[x, y] = _mix((r, g, b), (140, 225, 255), 0.35)
        elif _edge(x - 1, y):
            _hp[x, y] = _mix((r, g, b), (255, 170, 110), 0.2)
hx, hy = 82, 86 - 50
# drop shadow
sh = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse((hx + 8, 84, hx + 38, 89), fill=(0, 0, 0, 120))
bg = Image.alpha_composite(bg, sh)
bg.alpha_composite(hero, (hx, hy))

# ---------- upscale (pixel layer done) ----------
big = bg.resize((BW * S, BH * S), Image.NEAREST).convert("RGB")
Wb, Hb = big.size

def radial(cx, cy, r, color, strength):
    layer = Image.new("RGB", (Wb, Hb), (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    steps = 40
    for i in range(steps, 0, -1):
        t = i / steps
        a = (1 - t) ** 2 * strength
        col = tuple(int(c * a) for c in color)
        rr = r * t
        ld.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col)
    return layer.filter(ImageFilter.GaussianBlur(r / 10))

# darkness / vignette
vig = Image.new("L", (Wb, Hb), 0)
vd = ImageDraw.Draw(vig)
for i in range(60):
    t = i / 60
    vd.ellipse((Wb * (0.5 - 0.75 * (1 - t)), Hb * (0.55 - 0.95 * (1 - t)),
                Wb * (0.5 + 0.75 * (1 - t)), Hb * (0.55 + 0.95 * (1 - t))), fill=int(255 * t))
vig = vig.filter(ImageFilter.GaussianBlur(40))
dark = Image.new("RGB", (Wb, Hb), (6, 4, 12))
big = Image.composite(big, Image.blend(big, dark, 0.75), vig)

# lights: torches (warm), character rim light, blade glow (cyan)
lights = [
    (torches[0][0] * S, (torches[0][1] - 3) * S, 230, (255, 150, 60), 0.9),
    (torches[1][0] * S, (torches[1][1] - 3) * S, 230, (255, 150, 60), 0.9),
    ((hx + 19) * S, (hy + 24) * S, 330, (120, 110, 200), 0.18),
    ((hx + 31) * S, (hy + 40) * S, 170, (80, 220, 255), 0.85),
    ((hx + 25) * S, (hy + 14) * S, 110, (80, 220, 255), 0.0),
]
for (cx, cy, r, col, st) in lights:
    big = ImageChops.add(big, radial(cx, cy, r, col, st))

# blade bloom: blur the bright blade pixels and add
mask = Image.new("RGB", (Wb, Hb), (0, 0, 0))
bl = hero.resize((40 * S, 52 * S), Image.NEAREST)
px = bl.load()
glow = Image.new("RGB", bl.size, (0, 0, 0))
gp = glow.load()
for y in range(bl.size[1]):
    for x in range(bl.size[0]):
        r, g, b, a = px[x, y]
        if a and x >= 23 * S and y >= 28 * S and b > 180:
            gp[x, y] = (90, 230, 255)
glow = glow.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v*0.8))
mask.paste(glow, (hx * S, hy * S))
big = ImageChops.add(big, mask)
big = ImageChops.add(big, mask.filter(ImageFilter.GaussianBlur(25)))

# floating particles (embers + magic motes), soft art layer
part = Image.new("RGB", (Wb, Hb), (0, 0, 0))
pd = ImageDraw.Draw(part)
for i in range(70):
    x = random.randint(0, Wb); y = random.randint(0, int(Hb * 0.85))
    if (hx - 2) * S < x < (hx + 42) * S and hy * S < y < (hy + 52) * S: continue
    r = random.choice([2, 3, 3, 4, 6])
    col = random.choice([(255, 170, 80), (255, 200, 120), (110, 230, 255), (160, 240, 255)])
    pd.ellipse((x - r, y - r, x + r, y + r), fill=col)
big = ImageChops.add(big, part.filter(ImageFilter.GaussianBlur(3)))
big = ImageChops.add(big, part.filter(ImageFilter.GaussianBlur(1)).point(lambda v: v // 2))

# god-ray from top
ray = Image.new("RGB", (Wb, Hb), (0, 0, 0))
ImageDraw.Draw(ray).polygon([(Wb * 0.42, 0), (Wb * 0.58, 0), (Wb * 0.66, Hb), (Wb * 0.34, Hb)], fill=(40, 45, 70))
big = ImageChops.add(big, ray.filter(ImageFilter.GaussianBlur(60)))

spr_big = hero.resize((40 * S, 52 * S), Image.NEAREST)
layer = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0)); layer.paste(spr_big, (hx * S, hy * S))
alpha = layer.split()[3].point(lambda v: int(v * 0.82))
big = Image.composite(layer.convert("RGB"), big, alpha)
big = ImageChops.add(big, mask.point(lambda v: v // 2))
big.save("heroine_scene.png")
print(big.size)

cx, cy = (hx + 20) * S, (hy + 24) * S
crop = big.crop((cx - 330, cy - 200, cx + 330, cy + 172))
crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST).save("heroine_closeup.png")
