#!/usr/bin/env python3
"""render.py -- news-image-20261205 iter-2 (DN iter-2, sha bff77062).

Draws ONE 1024x1024 PNG summing up world news on Saturday 5 December 2026.
Python + PIL only, no network, fully deterministic (two runs byte-identical).
Content: 34 stories in the image (13 drawn panels + ALSO ON 21), 21 regions,
31 (region,topic) pairs, 12 numbered map pins + 1 GLOBAL bitcoin marker,
8-event UTC timeline (rendered chronological), 6-number strip,
DATE CHECK strip (20 exclusions) + HOW SURE legend.
Story list: stories-20261205-rev2.md sha d2841dd9 (43 verified, A1-A43).
Probe 6.6 LOLOS 5/5 + 0/5 (761c4d09). Verifier PASS MAJOR 0 MINOR 3 (9b5b0d97).
Corrections vs iter-1: Bitcoin low $40,833 (not ~$43,671); Reko Diq FINAL
8 hostages killed; Fort Hood execution CARRIED OUT 19:17 UTC (not forecast).
Timeline rendered chronological (verifier MINOR 1: DN 3a order was not
chronological; Zaporizhzhia power 17:46 local = 15:46 UTC).
Map is schematic (hand-placed continents + pins in map-box coordinates):
a true equirectangular world does not fit a 1000x136 band readably.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


F_SERIF = font("DejaVuSerif-Bold.ttf", 30)
F_COUNT = font("DejaVuSans-Bold.ttf", 14)
F_SUB = font("DejaVuSans.ttf", 14)
F_STRIP_N = font("DejaVuSans-Bold.ttf", 23)
F_STRIP_L = font("DejaVuSans-Bold.ttf", 9)
F_SEC = font("DejaVuSans-Bold.ttf", 12)
F_TAG = font("DejaVuSans-Bold.ttf", 9)
F_TAG_S = font("DejaVuSans-Bold.ttf", 8)
F_CHIP = font("DejaVuSans-Bold.ttf", 13)
F_CHIP_S = font("DejaVuSans-Bold.ttf", 11)
F_HEAD = font("DejaVuSans-Bold.ttf", 13)
F_HEAD_S = font("DejaVuSans-Bold.ttf", 12)
F_BODY = font("DejaVuSans.ttf", 11)
F_BODY_S = font("DejaVuSans.ttf", 10)
F_SRC = font("DejaVuSans.ttf", 9)
F_SRC_S = font("DejaVuSans.ttf", 8)
F_PILL = font("DejaVuSans-Bold.ttf", 8)
F_TL_T = font("DejaVuSans-Bold.ttf", 11)
F_TL_B = font("DejaVuSans.ttf", 10)
F_ALSO = font("DejaVuSans.ttf", 10)
F_ALSO_N = font("DejaVuSans-Bold.ttf", 10)
F_ALSO_S = font("DejaVuSans.ttf", 8)
F_DC = font("DejaVuSans.ttf", 9)
F_FOOT = font("DejaVuSans.ttf", 9)
F_PIN = font("DejaVuSans-Bold.ttf", 10)
F_LEG = font("DejaVuSans.ttf", 8)

# Palette
PAPER = (248, 244, 232)
INK = (28, 26, 23)
RED = (179, 39, 30)
RED_D = (140, 28, 22)
PANEL_BG = (255, 253, 246)
PANEL_BD = (206, 200, 180)
GRAY = (100, 96, 88)
OCEAN = (214, 230, 240)
LAND = (178, 198, 160)
LAND_BD = (120, 140, 105)
STRIP_BG = (28, 26, 23)
STATUS = {
    "OFFICIAL": (30, 107, 52),
    "CONFIRMED": (31, 78, 121),
    "REPORTED": (138, 109, 0),
    "CLAIM": (107, 63, 160),
    "FORECAST": (85, 85, 85),
}
CAT_COLOR = {
    "UKRAINE": (179, 39, 30),
    "PAKISTAN": (120, 80, 20),
    "CHINA": (179, 39, 30),
    "USA": (31, 78, 121),
    "GLOBAL": (60, 60, 60),
    "UK": (31, 78, 121),
    "UAE": (120, 60, 20),
    "YEMEN": (140, 30, 30),
    "NIGERIA": (30, 107, 52),
    "CONGO": (120, 60, 90),
    "S. SUDAN": (30, 90, 90),
    "GAMBIA": (30, 107, 52),
    "MOROCCO": (179, 39, 30),
}


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, f, maxw, max_lines):
    lines = wrap(d, text, f, maxw)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + "…", font=f) > maxw:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "…"
    return lines


def text(d, x, y, s, f, fill=INK):
    d.text((x, y), s, font=f, fill=fill)


def pill(d, x, y, label, bg):
    w_ = int(d.textlength(label, font=F_PILL)) + 10
    d.rounded_rectangle([x, y, x + w_, y + 13], radius=6, fill=bg)
    d.text((x + 5, y + 2), label, font=F_PILL, fill=(255, 255, 255))
    return w_


def chip(d, x, y, label, f):
    w_ = int(d.textlength(label, font=f)) + 12
    d.rounded_rectangle([x, y, x + w_, y + 20], radius=4, fill=RED)
    d.text((x + 6, y + 3), label, font=f, fill=(255, 255, 255))
    return w_


# ---------------------------------------------------------------- scenes
def figure(d, x, y, s, shirt, skin=(232, 190, 150)):
    d.ellipse([x, y, x + 8 * s, y + 8 * s], fill=skin)
    d.rectangle([x - 1, y + 8 * s, x + 9 * s, y + 22 * s], fill=shirt)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 48))
    for sx, sy in [(8, 12), (30, 6), (55, 16), (75, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    for cx, cy, r in [(22, 34, 12), (58, 26, 9), (74, 44, 7)]:
        for k in range(8):
            a = k * math.pi / 4
            d.line([x + cx, y + cy, x + cx + r * math.cos(a), y + cy + r * math.sin(a)],
                   fill=(255, 170, 40), width=2)
        d.ellipse([x + cx - 4, y + cy - 4, x + cx + 4, y + cy + 4], fill=(255, 210, 90))
    d.rectangle([x + 4, y + h - 42, x + 26, y + h - 12], fill=(40, 44, 70))
    d.rectangle([x + 32, y + h - 52, x + 52, y + h - 12], fill=(52, 56, 84))
    d.rectangle([x + 58, y + h - 36, x + 86, y + h - 12], fill=(40, 44, 70))
    for wx, wy in [(10, 62), (18, 62), (38, 54), (46, 54), (66, 68), (76, 68)]:
        d.rectangle([x + wx, y + wy, x + wx + 4, y + wy + 5], fill=(255, 220, 120))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(24, 28, 40))


def scene_reko(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 205, 150))
    d.polygon([(x, y + h - 12), (x + 30, y + 28), (x + 62, y + h - 12)], fill=(170, 120, 70))
    d.polygon([(x + 45, y + h - 12), (x + 78, y + 40), (x + w, y + h - 12)], fill=(150, 100, 55))
    d.rectangle([x + 34, y + h - 46, x + 58, y + h - 12], fill=(70, 55, 40))
    d.pieslice([x + 36, y + h - 44, x + 56, y + h - 20], 180, 360, fill=(20, 16, 12))
    d.ellipse([x + 62, y + 12, x + 82, y + 26], fill=(90, 100, 110))
    d.line([x + 56, y + 18, x + 90, y + 18], fill=(60, 66, 74), width=2)
    d.line([x + 82, y + 19, x + 92, y + 14], fill=(60, 66, 74), width=2)
    figure(d, x + 12, y + h - 34, 1, (30, 107, 52))
    figure(d, x + 66, y + h - 34, 1, (179, 39, 30))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(190, 150, 95))


def scene_fujian(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 60, 66))
    d.rectangle([x + 8, y + 18, x + w - 8, y + h - 12], fill=(30, 30, 34))
    d.pieslice([x + 14, y + 24, x + w - 14, y + h - 12], 180, 360, fill=(245, 140, 30))
    d.pieslice([x + 24, y + 36, x + w - 24, y + h - 12], 180, 360, fill=(255, 200, 60))
    d.rounded_rectangle([x + 18, y + h - 34, x + 72, y + h - 16], radius=4, fill=(20, 20, 24))
    for wx in (24, 38, 52):
        d.rectangle([x + wx, y + h - 30, x + wx + 9, y + h - 23], fill=(150, 200, 255))
    d.ellipse([x + 24, y + h - 16, x + 32, y + h - 8], fill=(10, 10, 10))
    d.ellipse([x + 58, y + h - 16, x + 66, y + h - 8], fill=(10, 10, 10))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(45, 45, 50))


def scene_forthood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 214, 228))
    d.rectangle([x + 8, y + 10, x + 52, y + 40], fill=(178, 34, 52))
    for i in range(4):
        d.rectangle([x + 8, y + 14 + i * 7, x + 52, y + 17 + i * 7], fill=(255, 255, 255))
    d.rectangle([x + 8, y + 10, x + 24, y + 24], fill=(31, 60, 110))
    d.line([x + 8, y + 40, x + 8, y + h - 12], fill=(90, 80, 60), width=2)
    d.ellipse([x + 62, y + 12, x + 86, y + 36], fill=(255, 255, 255), outline=INK, width=2)
    d.line([x + 74, y + 24, x + 74, y + 16], fill=INK, width=2)
    d.line([x + 74, y + 24, x + 81, y + 24], fill=INK, width=2)
    for i, fx in enumerate((14, 32, 50, 68)):
        figure(d, x + fx, y + h - 36, 1, (40, 60, 40) if i % 2 else (60, 60, 60))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 160, 140))


def scene_bitcoin(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 246, 225))
    pts = [(x + 6, y + 14), (x + 22, y + 22), (x + 40, y + 18), (x + 58, y + 38), (x + 78, y + 54)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + 78, y + 54), (x + 86, y + 50), (x + 80, y + 62)], fill=RED)
    d.ellipse([x + 24, y + 44, x + 62, y + 78], fill=(247, 147, 26))
    d.ellipse([x + 28, y + 48, x + 58, y + 74], outline=(255, 255, 255), width=2)
    d.text((x + 34, y + 50), "₿", font=font("DejaVuSans-Bold.ttf", 20), fill=(255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(230, 210, 170))


def scene_football(d, x, y, w, h):
    # green pitch, goal, ball, two players (A24 Premier League)
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 70))
    d.rectangle([x + 6, y + 8, x + w - 6, y + h - 16], outline=(255, 255, 255), width=2)
    d.line([x + 6, y + (h - 4) // 2, x + w - 6, y + (h - 4) // 2], fill=(255, 255, 255), width=2)
    d.ellipse([x + w // 2 - 10, y + h // 2 - 14, x + w // 2 + 10, y + h // 2 + 6],
              outline=(255, 255, 255), width=2)
    d.line([x + w - 6, y + 22, x + w - 6, y + h - 34], fill=(255, 255, 255), width=3)
    d.line([x + w - 18, y + 22, x + w - 6, y + 22], fill=(255, 255, 255), width=2)
    d.line([x + w - 18, y + h - 34, x + w - 6, y + h - 34], fill=(255, 255, 255), width=2)
    d.ellipse([x + 18, y + h - 34, x + 30, y + h - 22], fill=(255, 255, 255), outline=INK, width=1)
    d.ellipse([x + 22, y + h - 30, x + 26, y + h - 26], fill=INK)
    figure(d, x + 12, y + h - 46, 1, (179, 39, 30))
    figure(d, x + 58, y + h - 46, 1, (31, 78, 121))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 100, 50))


def scene_tanker(d, x, y, w, h):
    # sea, tanker hull, fire + smoke (A30 Fujairah)
    d.rectangle([x, y, x + w, y + h], fill=(170, 205, 230))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(40, 90, 140))
    for sx in (6, 30, 54, 74):
        d.line([x + sx, y + h - 22, x + sx + 14, y + h - 22], fill=(140, 190, 230), width=2)
    d.rectangle([x + 6, y + h - 52, x + w - 6, y + h - 30], fill=(90, 30, 30))
    d.rectangle([x + 6, y + h - 52, x + w - 6, y + h - 46], fill=(120, 40, 40))
    d.rectangle([x + 58, y + h - 70, x + 78, y + h - 52], fill=(230, 230, 220))
    d.rectangle([x + 62, y + h - 78, x + 74, y + h - 70], fill=(200, 60, 40))
    for cx, cy, r, col in [(66, 22, 7, (255, 200, 60)), (60, 30, 9, (245, 140, 30)),
                           (74, 30, 8, (245, 140, 30)), (68, 14, 5, (255, 230, 120))]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=col)
    for sx, sy, r in [(78, 12, 4), (84, 8, 5), (72, 6, 3)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(120, 120, 120))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(40, 90, 140))


def scene_missile(d, x, y, w, h):
    # night sky, intercept burst, descending missile, radar (A31 Saudi-Houthi)
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 48))
    for sx, sy in [(8, 12), (30, 6), (55, 16), (75, 8), (40, 22)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    d.line([x + 12, y + 70, x + 46, y + 24], fill=(255, 170, 40), width=3)
    d.line([x + 80, y + 70, x + 46, y + 24], fill=(120, 180, 255), width=3)
    for k in range(8):
        a = k * math.pi / 4
        d.line([x + 46, y + 24, x + 46 + 13 * math.cos(a), y + 24 + 13 * math.sin(a)],
               fill=(255, 210, 90), width=2)
    d.ellipse([x + 42, y + 20, x + 50, y + 28], fill=(255, 240, 180))
    d.polygon([(x + 74, y + 66), (x + 82, y + 60), (x + 86, y + 68), (x + 78, y + 72)],
              fill=(200, 200, 200))
    d.rectangle([x + 8, y + h - 22, x + 28, y + h - 12], fill=(52, 56, 84))
    d.rectangle([x + 62, y + h - 22, x + 84, y + h - 12], fill=(52, 56, 84))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(24, 28, 40))


def scene_village(d, x, y, w, h):
    # burning village huts, smoke (A33 Plateau)
    d.rectangle([x, y, x + w, y + h], fill=(232, 180, 130))
    d.ellipse([x + 64, y + 8, x + 84, y + 24], fill=(255, 220, 120))
    d.polygon([(x + 4, y + h - 12), (x + 24, y + 34), (x + 44, y + h - 12)], fill=(150, 100, 55))
    d.polygon([(x + 48, y + h - 12), (x + 68, y + 40), (x + 88, y + h - 12)], fill=(130, 85, 45))
    d.rectangle([x + 18, y + h - 30, x + 30, y + h - 12], fill=(70, 50, 35))
    d.rectangle([x + 62, y + h - 30, x + 74, y + h - 12], fill=(70, 50, 35))
    for cx, cy, r, col in [(24, 30, 6, (245, 140, 30)), (68, 36, 7, (255, 180, 40)),
                           (46, 26, 5, (255, 200, 60))]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=col)
    for sx, sy, r in [(30, 14, 4), (36, 8, 5), (66, 16, 4), (72, 10, 5)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(110, 110, 110))
    figure(d, x + 40, y + h - 34, 1, (179, 39, 30))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(180, 130, 80))


def scene_ebola(d, x, y, w, h):
    # clinic: virus spheres + test tubes (A34 Ebola)
    d.rectangle([x, y, x + w, y + h], fill=(225, 238, 235))
    d.rectangle([x + 8, y + 10, x + w - 8, y + 40], fill=(255, 255, 255), outline=(150, 150, 150))
    d.rectangle([x + 40, y + 10, x + 52, y + 40], fill=(179, 39, 30))
    d.rectangle([x + 46, y + 10, x + 46, y + 40], fill=(255, 255, 255))
    d.rectangle([x + 40, y + 22, x + 52, y + 28], fill=(255, 255, 255))
    for cx, cy, r in [(22, 54, 9), (64, 50, 10), (44, 68, 7)]:
        for k in range(8):
            a = k * math.pi / 4
            d.line([x + cx, y + cy, x + cx + (r + 4) * math.cos(a), y + cy + (r + 4) * math.sin(a)],
                   fill=(179, 39, 30), width=2)
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(179, 39, 30))
        d.ellipse([x + cx - 3, y + cy - 3, x + cx + 3, y + cy + 3], fill=(255, 255, 255))
    figure(d, x + 58, y + h - 34, 1, (255, 255, 255))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(180, 200, 195))


def scene_ballot(d, x, y, w, h):
    # ballot box + queue of voters (A35 South Sudan) -- fits w=70
    d.rectangle([x, y, x + w, y + h], fill=(240, 225, 190))
    d.rectangle([x + 18, y + 36, x + 52, y + h - 14], fill=(90, 50, 90))
    d.rectangle([x + 14, y + 28, x + 56, y + 38], fill=(70, 35, 70))
    d.rectangle([x + 30, y + 30, x + 40, y + 34], fill=(20, 20, 20))
    d.polygon([(x + 32, y + 10), (x + 42, y + 10), (x + 40, y + 28), (x + 32, y + 28)],
              fill=(255, 255, 255))
    d.line([(x + 34, y + 18), (x + 37, y + 23), (x + 41, y + 13)], fill=(30, 140, 60), width=2)
    for mx, my, mc in [(20, 12, (220, 60, 60)), (46, 8, (60, 140, 60)), (60, 16, (240, 200, 60))]:
        d.ellipse([x + mx, y + my, x + mx + 7, y + my + 7], fill=mc)
    figure(d, x + 2, y + h - 34, 1, (179, 39, 30))
    figure(d, x + 58, y + h - 34, 1, (31, 78, 121))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(200, 180, 130))


def scene_gambia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 225, 190))
    d.ellipse([x + 20, y + 30, x + 52, y + 46], fill=(40, 90, 140))
    d.rectangle([x + 20, y + 38, x + 52, y + h - 24], fill=(60, 120, 170))
    d.ellipse([x + 20, y + h - 32, x + 52, y + h - 16], fill=(30, 70, 110))
    for mx, my, mc in [(36, 16, (220, 60, 60)), (46, 8, (60, 140, 60)), (30, 24, (240, 200, 60))]:
        d.ellipse([x + mx, y + my, x + mx + 7, y + my + 7], fill=mc)
    figure(d, x + 4, y + h - 34, 1, (179, 39, 30))
    figure(d, x + 56, y + h - 34, 1, (31, 78, 121))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(200, 180, 130))


def scene_scoreboard(d, x, y, w, h):
    # football scoreboard 7-0 + pitch (A39 Ghana)
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 70))
    d.rectangle([x + 8, y + 8, x + w - 8, y + 46], fill=(28, 26, 23))
    d.text((x + 14, y + 12), "7–0", font=font("DejaVuSans-Bold.ttf", 24),
           fill=(255, 255, 255))
    d.line([x + 6, y + 56, x + w - 6, y + 56], fill=(255, 255, 255), width=2)
    d.ellipse([x + 18, y + 62, x + 30, y + 74], fill=(255, 255, 255), outline=INK, width=1)
    d.ellipse([x + 22, y + 66, x + 26, y + 70], fill=INK)
    figure(d, x + 12, y + h - 46, 1, (220, 60, 60))
    figure(d, x + 58, y + h - 46, 1, (255, 210, 90))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 100, 50))


SCENES = [scene_kyiv, scene_reko, scene_fujian, scene_forthood, scene_bitcoin,
          scene_football, scene_tanker, scene_missile, scene_village,
          scene_ebola, scene_ballot, scene_gambia, scene_scoreboard]

# ---------------------------------------------------------------- data
# (region, status, big number, headline, body, source) — order = panel grid order
PANELS = [
    ("UKRAINE", "CONFIRMED", "4 KILLED", "Russia strikes Kyiv overnight",
     "25 Kh-101 all shot down; 123 drones; 17 hurt.",
     "Reuters 09:59 UTC"),
    ("PAKISTAN", "CONFIRMED", "8 HOSTAGES", "Reko Diq siege ends",
     "8 hostages killed; 7 attackers dead; 1,251 safe.",
     "Reuters / AP"),
    ("CHINA", "CONFIRMED", "26 KILLED", "Tunnel fire kills 26 in Fujian",
     "Bus trapped behind a burning truck; driver held.",
     "Reuters / CCTV"),
    ("USA", "OFFICIAL", "19:17 UTC", "Fort Hood execution carried out",
     "First US military execution since 1961; firing squad.",
     "AP / CNN"),
    ("GLOBAL", "CONFIRMED", "$40,833", "Bitcoin crashes to $40,833",
     "Lowest since Jan 2024; $1.92bn liquidated in a day.",
     "Binance / Finnhub"),
    ("UK", "CONFIRMED", "3–0", "Chelsea beat Liverpool 3–0",
     "Liverpool down to 10 men; Villa rally 0–3 to 3–3.",
     "Reuters / BBC"),
    ("UAE", "CONFIRMED", "33 SAFE", "Missile hits tanker off Fujairah",
     "MT Desh Viraat; 33 Indian crew safe; UKMTO 231-26.",
     "UKMTO / Reuters"),
    ("YEMEN", "CONFIRMED", "16 STRIKES", "Saudi–Houthi escalation",
     "Riyadh missile intercepted; coalition hits Taiz 16×.",
     "Reuters"),
    ("NIGERIA", "CONFIRMED", "62 KILLED", "Plateau village attack toll 62",
     "1,000+ homes burned; governor suspends politics.",
     "AFP"),
    ("CONGO", "OFFICIAL", "12,515", "Ebola passes 12,500 cases",
     "6,166 dead; CFR 49.3%; DRC only active.",
     "Africa CDC"),
    ("S. SUDAN", "OFFICIAL", "2.86M", "South Sudan voter roll closes",
     "2,862,400 registered; first vote since 2011.",
     "NEC"),
    ("GAMBIA", "CONFIRMED", "1.15M", "Gambia votes; Barrow seeks 3rd term",
     "1,146,474 registered; result Sunday.",
     "Reuters"),
    ("MOROCCO", "CONFIRMED", "7–0", "Ghana thrash Papua New Guinea 7–0",
     "Zakaria scores 5; Ghana, S. Africa advance.",
     "Reuters"),
]

STRIP = [
    ("$40,833", "BITCOIN SAT LOW", "Binance"),
    ("8", "HOSTAGES KILLED, REKO DIQ", "Reuters"),
    ("26", "KILLED IN FUJIAN", "CCTV"),
    ("62", "KILLED IN PLATEAU", "AFP"),
    ("12,515", "EBOLA CASES", "Africa CDC"),
    ("2,862,400", "S. SUDAN VOTERS", "NEC"),
]

# Chronological UTC (verifier MINOR 1: DN 3a order was not chronological;
# Zaporizhzhia power 17:46 local = 15:46 UTC, EET = UTC+2 in December).
TIMELINE = [
    ("03:00", "Zaporizhzhia ceasefire starts", "IAEA"),
    ("03:05", "SCOTUS clears Fort Hood", "AP"),
    ("04:56", "UKMTO: tanker hit off Fujairah", "UKMTO"),
    ("08:00", "Gambia polls open", "Reuters"),
    ("13:09", "Bitcoin low $40,833", "Binance"),
    ("15:46", "Zaporizhzhia power back", "IAEA"),
    ("17:00", "Gambia polls close", "Reuters"),
    ("19:17", "Fort Hood: Hasan dies", "AP"),
]

ALSO_ON = [
    (14, "USA", "Trump names Waltz as White House spokesman", "AP"),
    (15, "USA", "Nvidia chief: 'I do not recall' 138 times", "AP"),
    (16, "IRAN", "Iran: US F-16 downed by friendly fire", "Reuters"),
    (17, "QATAR", "MI6 chief: 600,000 Russians killed", "Reuters"),
    (18, "QATAR", "Doha Forum: Iran mediation stalls", "AP"),
    (19, "USA", "Forest renamed for John Wayne", "Reuters"),
    (20, "UK", "Channel 4 board reshuffle", "Reuters"),
    (21, "NEW ZEALAND", "Recount confirms Labour win in NZ", "Reuters"),
    (22, "QATAR", "Qatar gas expansion delayed by Hormuz", "Reuters"),
    (23, "BELGIUM", "Belgium budget talks called for Monday", "Reuters"),
    (24, "ITALY", "Italy health workers protest in Rome", "Reuters"),
    (25, "ITALY", "Italy firms told to map encryption", "Reuters"),
    (26, "GLOBAL", "Binance $10m AI-encryption programme", "Reuters"),
    (27, "POLAND", "Bare-knuckle boxer dies in the ring", "Reuters"),
    (28, "S. PACIFIC", "M6.1 quake, East Pacific Rise", "USGS 05:49"),
    (29, "GLOBAL", "Anthropic investor warns on AI", "BBC 06:57"),
    (30, "VENEZUELA", "González pilgrimage attacked in Venezuela", "Reuters"),
    (31, "USA", "Epstein bill 10-day clock starts", "Reuters"),
    (32, "UKRAINE", "Zaporizhzhia ceasefire, power restored", "IAEA"),
    (33, "UAE", "Hadjar takes first F1 pole in Abu Dhabi", "Reuters"),
    (34, "USA", "College football title Saturday", "AP"),
]

DATE_CHECK = [
    "FAA ground stop — 13 Nov", "Siegel dies — 4 Dec",
    "Yoon verdict — 4 Dec", "Tuam update — 4 Dec",
    "UNMISS Warrap — 4 Dec", "Bolton sentenced — 4 Dec",
    "Lebanon grenade — 3 Dec", "Chess Game 9 — 4 Dec",
    "Nvidia −7.81% — 4 Dec", "Sarov blast — 3 Dec",
    "Kim returns — 4 Dec", "Nepal toll — 3 Dec",
    "RBI +50bp — 4 Dec", "US jobs — 4 Dec",
    "Papua toll — 4 Dec", "Gonzalez returns — 3 Dec",
    "LA quake — 28 Nov", "Liverpool–Man City — 8 Feb 2026",
    "Bitcoin $50k break — 4 Dec", "Kyiv Fri toll — 2 killed",
]

# Schematic map (map box x 12-1012, y 578-714): hand-placed continents.
MAP_POLYS = [
    [(30, 606), (90, 600), (150, 604), (210, 602), (260, 610), (282, 628),
     (250, 643), (200, 648), (150, 653), (100, 648), (60, 638), (30, 623)],
    [(272, 653), (312, 650), (342, 658), (337, 683), (317, 703), (292, 703), (277, 678)],
    [(482, 613), (522, 608), (557, 616), (562, 633), (532, 643), (497, 638), (477, 628)],
    [(482, 648), (532, 643), (577, 653), (602, 673), (587, 698), (552, 713),
     (517, 708), (492, 683), (477, 663)],
    [(562, 608), (652, 600), (752, 603), (852, 606), (952, 613), (972, 633),
     (932, 653), (852, 663), (762, 668), (682, 663), (612, 653), (567, 638), (557, 623)],
    [(842, 688), (892, 683), (942, 688), (952, 703), (902, 710), (857, 706)],
]
MAP_BLOBS = [  # (cx, cy, rx, ry): UK, Japan, NZ
    (472, 620, 6, 4), (922, 628, 4, 6), (963, 701, 5, 3),
]
# 1 Kyiv, 2 Balochistan, 3 Fujian, 4 Fort Hood, 5 Fujairah, 6 Riyadh,
# 7 Plateau, 8 DRC, 9 Juba, 10 Banjul, 11 London, 12 Rabat; + GLOBAL bitcoin.
PIN_XY = [
    (560, 620), (760, 650), (880, 645), (110, 640), (725, 660), (695, 645),
    (495, 688), (525, 702), (560, 680), (470, 662), (495, 612), (480, 632),
]
PIN_BITCOIN_XY = (350, 705)
PIN_LEGEND = ("1 KYIV · 2 BALOCHISTAN · 3 FUJIAN · 4 FORT HOOD · 5 FUJAIRAH · "
              "6 RIYADH · 7 PLATEAU · 8 DRC · 9 JUBA · 10 BANJUL · 11 LONDON · "
              "12 RABAT · ₿ BITCOIN")


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead (8-88)
    title = "SATURDAY 5 DECEMBER 2026"
    tw = d.textlength(title, font=F_SERIF)
    d.text(((W - tw) / 2, 8), title, font=F_SERIF, fill=INK)
    count = "34 STORIES  ·  21 REGIONS  ·  13 DRAWN SCENES  ·  ALL 5 DECEMBER 2026"
    cw = d.textlength(count, font=F_COUNT)
    d.text(((W - cw) / 2, 46), count, font=F_COUNT, fill=RED_D)
    d.rectangle([12, 64, W - 12, 67], fill=RED)
    sub = ("Bitcoin crashes to $40,833  ·  8 killed as Reko Diq siege ends  ·  "
           "Fort Hood execution carried out")
    sw = d.textlength(sub, font=F_SUB)
    d.text(((W - sw) / 2, 72), sub, font=F_SUB, fill=INK)

    # ---- numbers strip (94-150)
    d.rectangle([12, 94, W - 12, 150], fill=STRIP_BG)
    text(d, 22, 98, "THE DAY IN NUMBERS", F_STRIP_L, fill=(255, 210, 90))
    cell_w = (W - 24) / 6
    for i, (num, lab, src) in enumerate(STRIP):
        cx = 12 + i * cell_w
        if i:
            d.line([cx, 100, cx, 144], fill=(70, 70, 70), width=1)
        nw = d.textlength(num, font=F_STRIP_N)
        d.text((cx + (cell_w - nw) / 2, 112), num, font=F_STRIP_N, fill=(255, 255, 255))
        lw = d.textlength(lab, font=F_STRIP_L)
        d.text((cx + (cell_w - lw) / 2, 138), lab, font=F_STRIP_L, fill=(200, 200, 200))

    # ---- panels (152-558): rows of 3,3,3,4 x height 96, gap 6
    def panel(px, py, pw, ph, idx, small):
        cat, status, num, head, body, src = PANELS[idx]
        d.rectangle([px, py, px + pw, py + ph], fill=PANEL_BG, outline=PANEL_BD, width=1)
        d.line([px, py, px + pw, py], fill=RED, width=3)
        sw_ = 70 if small else 92
        sh_ = ph - 12
        SCENES[idx](d, px + 6, py + 6, sw_, sh_)
        d.rectangle([px + 6, py + 6, px + 6 + sw_, py + 6 + sh_], outline=(120, 110, 90), width=1)
        tx = px + 6 + sw_ + 8
        tw_ = px + pw - 6 - tx
        f_tag, f_chip, f_head, f_body, f_src = (
            (F_TAG_S, F_CHIP_S, F_HEAD_S, F_BODY_S, F_SRC_S) if small
            else (F_TAG, F_CHIP, F_HEAD, F_BODY, F_SRC))
        text(d, tx, py + 6, cat, f_tag, fill=CAT_COLOR.get(cat, INK))
        chip(d, px + pw - 6 - (int(d.textlength(num, font=f_chip)) + 12),
             py + 4, num, f_chip)
        hl = fit_lines(d, head, f_head, tw_, 2)
        hy = py + 25
        for ln in hl:
            text(d, tx, hy, ln, f_head)
            hy += 14
        bl = fit_lines(d, body, f_body, tw_, 2)
        by = hy + 2
        for ln in bl:
            text(d, tx, by, ln, f_body, fill=(50, 48, 44))
            by += 12
        sy = py + ph - 16
        text(d, tx, sy, src, f_src, fill=GRAY)
        pill(d, px + pw - 6 - (int(d.textlength(status, font=F_PILL)) + 10),
             sy - 1, status, STATUS[status])

    rows = [(152, 3, False), (254, 3, False), (356, 3, False), (458, 4, True)]
    idx = 0
    for ry, ncols, small in rows:
        pw_ = (1000 - (ncols - 1) * 8) / ncols
        for c in range(ncols):
            px = 12 + c * (pw_ + 8)
            panel(int(px), ry, int(pw_), 96, idx, small)
            idx += 1

    # ---- map (564-714)
    mx0, my0, mx1, my1 = 12, 578, W - 12, 714
    text(d, 12, 564, "WHERE IT HAPPENED — 12 NUMBERED PINS + ₿ = BITCOIN (GLOBAL)",
         F_SEC)
    d.rectangle([mx0, my0, mx1, my1], fill=OCEAN, outline=PANEL_BD, width=1)
    for poly in MAP_POLYS:
        d.polygon(poly, fill=LAND, outline=LAND_BD)
    for cx, cy, rx, ry in MAP_BLOBS:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=LAND, outline=LAND_BD)
    # pin legend in the clear ocean strip at the top of the map box
    lw = d.textlength(PIN_LEGEND, font=F_LEG)
    d.text(((W - lw) / 2, 581), PIN_LEGEND, font=F_LEG, fill=(60, 60, 60))
    for i, (px_, py_) in enumerate(PIN_XY):
        d.ellipse([px_ - 9, py_ - 9, px_ + 9, py_ + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        lab = str(i + 1)
        lw = d.textlength(lab, font=F_PIN)
        d.text((px_ - lw / 2, py_ - 7), lab, font=F_PIN, fill=(255, 255, 255))
    bx, by = PIN_BITCOIN_XY
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(247, 147, 26),
              outline=(255, 255, 255), width=2)
    d.text((bx - 5, by - 8), "₿", font=font("DejaVuSans-Bold.ttf", 13),
           fill=(255, 255, 255))

    # ---- timeline (720-786)
    text(d, 12, 720, "SATURDAY IN UTC", F_SEC)
    cell = (W - 24) / 8
    for i, (t, lab, src) in enumerate(TIMELINE):
        cx = 12 + i * cell + cell / 2
        tw_ = d.textlength(t, font=F_TL_T)
        d.text((cx - tw_ / 2, 734), t, font=F_TL_T, fill=RED_D)
    d.line([12, 754, W - 12, 754], fill=INK, width=2)
    for i, (t, lab, src) in enumerate(TIMELINE):
        cx = 12 + i * cell + cell / 2
        d.ellipse([cx - 4, 750, cx + 4, 758], fill=RED)
        ll = fit_lines(d, lab, F_TL_B, cell - 8, 2)
        ly = 762
        for ln in ll:
            lw_ = d.textlength(ln, font=F_TL_B)
            text(d, cx - lw_ / 2, ly, ln, F_TL_B)
            ly += 12

    # ---- ALSO ON (788-926): 3 cols x 7 rows
    text(d, 12, 788, "ALSO ON 5 DECEMBER — 21 MORE STORIES", F_SEC)
    for i, (num, region, head, src) in enumerate(ALSO_ON):
        col = i % 3
        row = i // 3
        ax = 12 + col * 336
        ay = 802 + row * 18
        text(d, ax, ay, str(num) + ".", F_ALSO_N, fill=RED_D)
        hl = fit_lines(d, head, F_ALSO, 336 - 24, 1)
        text(d, ax + 22, ay, hl[0] if hl else "", F_ALSO)
        text(d, ax + 22, ay + 9, region + " — " + src, F_ALSO_S, fill=GRAY)

    # ---- DATE CHECK (930-982)
    text(d, 12, 930, "DATE CHECK — NOT TODAY, LEFT OUT", F_SEC, fill=RED_D)
    for r in range(4):
        y = 944 + r * 10
        for c in range(5):
            k = r * 5 + c
            text(d, 12 + c * 201, y, DATE_CHECK[k], F_DC, fill=(90, 40, 35))

    # ---- footer (988-1010)
    text(d, 12, 988,
         "HOW SURE:  OFFICIAL = an authority’s own word  ·  CONFIRMED = two or more outlets  ·  "
         "REPORTED = one outlet, attributed  ·  CLAIM = one side’s word  ·  FORECAST = scheduled, not yet happened.",
         F_FOOT, fill=GRAY)
    text(d, 12, 1000,
         "Every story above happened or was first reported on Saturday 5 December 2026 (UTC). "
         "All pictures are drawn for this page.  Sources: Reuters, AP, AFP, BBC + official sources.",
         F_FOOT, fill=GRAY)

    img.save(OUT, optimize=True)
    return OUT


if __name__ == "__main__":
    print(build())
