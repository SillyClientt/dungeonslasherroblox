from PIL import Image

W, H = 40, 52
P = {
    "o": "#120c18",
    "A": "#fbf7ff", "B": "#d6d0f0", "C": "#a59ed0", "D": "#6e66a0", "E": "#433d6e",
    "s": "#ffe6d6", "t": "#f6c2a6", "u": "#d08c76",
    "i": "#e0405e", "j": "#6e1430", "w": "#ffffff",
    "r": "#ff5a5a", "R": "#c22a3a", "q": "#6e1424",
    "k": "#4a4366", "K": "#2e2945", "L": "#1b182c",
    "m": "#e04a5a", "M": "#9a2638",
    "g": "#ffd36a", "G": "#b8862b",
    "n": "#2a2438",
    "b": "#6a4458", "v": "#45293a", "V": "#2a1622",
    "W": "#ffffff", "x": "#d8e6f2", "X": "#8ea2bc", "Y": "#4e5c78",
    "h": "#6a3a2a",
}
grid = [["." for _ in range(W)] for _ in range(H)]


def put(y, x, s):
    for i, c in enumerate(s):
        if c != " ":
            grid[y][x + i] = c


def px(y, pairs):
    for x, c in pairs:
        grid[y][x] = c


# ---- ponytail (behind) ----
for y, (x, seg) in {
    5: (8, "DCB"), 6: (7, "DCBC"), 7: (6, "DCBCD"), 8: (5, "DCBCD"), 9: (5, "DCBCD"),
    10: (4, "DCBCD"), 11: (4, "DCBCD"), 12: (4, "DCACD"), 13: (4, "DCBCD"), 14: (4, "EDCCD"),
    15: (5, "DCCD"), 16: (5, "EDCD"), 17: (6, "DCD"), 18: (6, "EDCD"), 19: (7, "DCD"),
    20: (7, "EDC"), 21: (6, "EDD"), 22: (5, "EDD"), 23: (4, "ED"), 24: (3, "E"),
}.items():
    put(y, x, seg)
# long back hair behind shoulders
for y, segs in {15: [(14, "ED")], 16: [(14, "EDE")], 17: [(14, "EDE")], 18: [(14, "ED")], 19: [(14, "E")]}.items():
    for x, s in segs:
        put(y, x, s)

# ---- head ----
put(2, 15, "DCCCD")
put(3, 14, "DCBBBBCCD")
put(4, 12, "rRDCBAAABBCCD")
put(5, 11, "rRqDCBAABBBCCD")
put(6, 11, "RqEDCBBBBBCCCD")
put(7, 12, "EEDDCCBCCDCCDD")
put(8, 12, "EDDCCCDCsCssCD")
put(9, 12, "EDCCDDCDsssssC")
put(10, 13, "EDCDCCDsooo")
grid[10][24] = "s"; grid[10][25] = "o"
put(11, 13, "EDDDCCDswio")
grid[11][24] = "s"; grid[11][25] = "i"
put(12, 13, "EEDDCDDsiij")
grid[12][24] = "s"; grid[12][25] = "j"
put(13, 14, "EDDDDEtssst")
grid[13][25] = "s"
put(14, 15, "EDEDEsssus")
put(15, 16, "EEEEtst")

# ---- neck / torso ----
put(16, 16, "EE tst")
put(17, 16, "Kk ut kK")
grid[17][18] = "K"
put(18, 15, "KkkmmmkkK")
put(19, 14, "KkkkMmMkkkK")
put(20, 14, "LKkkgkkKkKL")
put(21, 14, "LKkkkkKLkKL")
put(22, 15, "LKkgkKLkKL")
put(23, 16, "LKkkKLkKL")
put(24, 16, "MmmgmMkKL")
put(25, 16, "LKkkKLK")
put(25, 23, "tst")
put(26, 15, "LKkkkkKL")
put(26, 23, "utu")
put(27, 14, "LKkkmkkkKL")
put(28, 13, "LKkkkmkkkKKL")
put(29, 13, "LKkkkmkkkkKL")
put(30, 12, "LKKkkKmKkkKKLL")
put(31, 12, "MMmmmmmmmmmmMM")

# ---- legs ----
for y in range(32, 40):
    shift = 1 if y >= 36 else 0
    put(y, 15, "nnL")
    put(y, 19 + shift, "knL")
    if y in (34, 35):
        grid[y][15] = "k"
# boots
put(40, 15, "ggG"); put(40, 20, "ggG")
for y in range(41, 48):
    put(y, 15, "bvV"); put(y, 20, "bvV")
put(48, 14, "bvvV"); put(48, 20, "bvvV")
put(49, 14, "VVVV"); put(49, 20, "VVVVV")

# ---- greatsword (in front) ----
for y in range(28, 47):
    cx = 25 + (y - 28) // 2
    put(y, cx - 1, "WxXY")
put(47, 34, "xX"); put(48, 35, "Y")
put(27, 23, "GgggG")
grid[24][25] = "h"; grid[23][25] = "G"
# hand over hilt
put(25, 23, "tst"); put(26, 23, "utu")

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
filled = {(x, y) for y in range(H) for x in range(W) if grid[y][x] != "."}
for (x, y) in filled:
    h = P[grid[y][x]].lstrip("#")
    img.putpixel((x, y), tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,))
o = tuple(int(P["o"][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
for y in range(H):
    for x in range(W):
        if (x, y) in filled:
            continue
        if any((x + dx, y + dy) in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            img.putpixel((x, y), o)
img.save("heroine_raw.png")
img.resize((W * 10, H * 10), Image.NEAREST).save("heroine_x10.png")
print("ok")
