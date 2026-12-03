#!/usr/bin/env python3
"""Render the 3 December 2026 world-news front page (1024x1024 PNG).

Dense winner format: 3 big + 11 small + 28 index + map + timeline +
date check + big-number stat strip + region counts in the header.
Every pictured panel carries a DRAWN SCENE (no photos, no icons-only
panels). Verification tags: OFFICIAL / CONFIRMED / REPORTED / CLAIM.

Morning edition: coverage through 06:00 UTC, Thu 3 Dec 2026. The day
is not over at that hour; later patrol runs refresh the story list.
Midday refresh: coverage through 10:45 UTC, Thu 3 Dec 2026 — Rajya
Sabha vote decided (177-65), Kim's visit confirmed over, Kyiv struck
a third day, Brent near $95. Still partial: the day is not over.
Afternoon refresh: coverage through ~15:30 UTC, Thu 3 Dec 2026 —
Kyiv mall toll up to 5 killed, Brent eases below $95, Eisenkot gets
a lifeline as Bennett's allies defect, Gukesh-Sindarov Game 8 under
way, Wall St opens lower. Still partial: the day is not over.
Evening refresh: coverage through ~20:30 UTC, Thu 3 Dec 2026 —
Kyiv region toll 6 killed / 53 hurt, Brent slides to $93.39,
Game 8 drawn (Sindarov leads 5-3), Huang testifies in the Senate,
Bitcoin plunges 11%, Trump says cut rates. Kim's border crossing
STILL unconfirmed. Still partial: the day is not over.
No network, no external images. Deterministic: same bytes every run.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
IVORY = (253, 251, 245)
INK = (18, 18, 18)
GREY = (96, 96, 96)
RED = (139, 26, 26)
PANEL = (255, 255, 255)
BORDER = (200, 192, 178)
SAND = (240, 236, 226)
LAND = (205, 198, 182)
SKY = (168, 205, 225)
SKY_D = (122, 168, 205)
SEA = (46, 110, 158)
SEA_D = (28, 76, 122)
NIGHT = (32, 44, 78)
ORANGE = (214, 110, 30)
GOLD = (198, 158, 40)

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 36)
F_DATE = font("DejaVuSans-Bold.ttf", 25)
F_SUB = font("DejaVuSans.ttf", 14)
F_RED = font("DejaVuSans-Bold.ttf", 13)
F_REGION = font("DejaVuSans.ttf", 12)
F_KICK = font("DejaVuSans-Bold.ttf", 12)
F_HEAD = font("DejaVuSans-Bold.ttf", 20)
F_DECK = font("DejaVuSans.ttf", 13)
F_TAG = font("DejaVuSans-Bold.ttf", 11)
F_SRC = font("DejaVuSans.ttf", 12)
F_STAT_N = font("DejaVuSans-Bold.ttf", 20)
F_STAT_L = font("DejaVuSans-Bold.ttf", 9)
F_PINLBL = font("DejaVuSans-Bold.ttf", 9)
F_SMALL_HEAD = font("DejaVuSans-Bold.ttf", 13)
F_SMALL_DECK = font("DejaVuSans.ttf", 11)
F_SMALL_SRC = font("DejaVuSans.ttf", 10)
F_MAP_LBL = font("DejaVuSans-Bold.ttf", 11)
F_LOC = font("DejaVuSans.ttf", 10)
F_TIME = font("DejaVuSans-Bold.ttf", 13)
F_DC = font("DejaVuSans.ttf", 12)
F_IDX = font("DejaVuSans.ttf", 11)
F_IDX_H = font("DejaVuSans-Bold.ttf", 14)
F_FOOT = font("DejaVuSans.ttf", 11)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    while out and draw.textlength(out[-1] + " ...", font=fnt) > max_w:
        out[-1] = out[-1][:-1]
    out[-1] = (out[-1] + " ...").strip()
    return out


def text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    if leading is None:
        leading = fnt.size + 4
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def vgrad(draw, x, y, w, h, top, bottom):
    """Vertical gradient band, drawn as 1px strips (real scene content)."""
    if h <= 1:
        draw.rectangle([x, y, x + w, y + h], fill=top)
        return
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)


def clouds(d, x, y, w, h, seed, col=(255, 255, 255)):
    """Deterministic puff clouds inside the given box."""
    s = seed
    for _ in range(3):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        cx = x + 4 + (s % max(1, w - 24))
        s = (s * 1103515245 + 12345) % (2 ** 31)
        cy = y + 2 + (s % max(1, h - 6))
        for dx, dy, r in ((-7, 1, 5), (0, -2, 6), (7, 1, 5), (0, 3, 5)):
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                      fill=col)


def stars(draw, x, y, w, h, seed):
    pts = []
    s = seed
    for _ in range(14):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        px = x + 3 + (s % max(1, w - 6))
        s = (s * 1103515245 + 12345) % (2 ** 31)
        py = y + 2 + (s % max(1, h - 4))
        pts.append((px, py))
    for px, py in pts:
        draw.ellipse([px, py, px + 1, py + 1], fill=(255, 255, 255))


# ---------------------------------------------------------------- stories
# Big: (headline, deck, kicker, tag, source, scene)
BIG = [
    ("KIM WRAPS UP CHINA STATE VISIT",
     "Train home late Wed; crossing unconfirmed.",
     "E ASIA \u00b7 CHINA", "CONFIRMED", "Yonhap \u00b7 Reuters", "train"),
    ("KYIV HIT FOR THIRD DAY",
     "Mall hit Thu; 6 killed, 53 hurt in Kyiv region.",
     "EUROPE \u00b7 UKRAINE", "CONFIRMED", "Kyiv Post \u00b7 Kyiv Independent", "kyiv"),
    ("OIL FALLS BELOW $94 AS TANKERS HIT",
     "Brent $93.39; US stock build weighs.",
     "W ASIA \u00b7 HORMUZ", "CONFIRMED", "Reuters \u00b7 NDTV \u00b7 UKMTO", "tanker"),
]

# Small: (headline, deck, tag, source, scene)
SMALL = [
    ("NEWSOM DECLARES EMERGENCY",
     "LA, Ventura; 250mm rain.",
     "OFFICIAL", "Cal OES \u00b7 NBC LA", "flood"),
    ("RAJYA SABHA PASSES 850-SEAT CAP",
     "177-65; states ratify next.",
     "CONFIRMED", "News18 \u00b7 ET", "parliament"),
    ("EISENKOT GETS LIFELINE",
     "6 break away; deal nears.",
     "CONFIRMED", "Reuters \u00b7 JPost", "knesset"),
    ("NEPAL DECLARES 3,915 MISSING DEAD",
     "Missing from Aug 26 flood.",
     "OFFICIAL", "AFP", "mountain"),
    ("FREIGHTER AGROUND OFF ISTANBUL",
     "Ship driven ashore by gale.",
     "REPORTED", "Qatar Tribune", "freighter"),
    ("EL SALVADOR TRIALS 500+ SUSPECTS",
     "Mass trial opens for 500+.",
     "REPORTED", "Qatar Tribune", "court"),
    ("UAE QUITS SUDAN PEACE GROUP",
     "Quits Sudan peace efforts.",
     "REPORTED", "Reuters", "desert"),
    ("PAPUA RIOTS KILL AT LEAST 10",
     "Rights body puts toll at 11.",
     "REPORTED", "Reuters \u00b7 Arab News", "island"),
    ("SYRIA ELIGIBLE FOR US MILITARY AID",
     "Latest step to normalise ties.",
     "REPORTED", "Reuters", "aid"),
    ("EPSTEIN $35M DEAL APPROVED",
     "Judge OKs accuser settlement.",
     "REPORTED", "Reuters", "gavel"),
    ("SENEGAL: REMOVE MIGRANT-BOAT VIDEOS",
     "After Mauritania wreck.",
     "REPORTED", "Reuters", "phone"),
]

# Index: (one-line item, source)
INDEX = [
    ("Russia daily petrol output down 24% in Nov", "Reuters"),
    ("China rejects UK criticism over London embassy row", "w3space"),
    ("Lebanon refers Hezbollah explosives case to court", "Qatar Tribune"),
    ("Commission: Cyprus ready for Schengen", "w3space"),
    ("Wall St lower; Dow -0.8%, S&P -0.6%", "ET"),
    ("Huang testifies in Senate on Nvidia China ties", "ET"),
    ("Alibaba, ByteDance shaped Nvidia chip-sale rules", "Reuters"),
    ("Mexico lawmakers camp inside electoral office", "Arab News"),
    ("Venezuelans protest court nominations", "Arab News"),
    ("Argentina limits golden passports to Schengen travelers", "Reuters"),
    ("Foreign peacekeepers to deploy to Gaza within 60 days", "Reuters"),
    ("Kurdish leaders hope to avert Baghdad clash", "w3space"),
    ("Syria embassy in Ankara reopens after 14 years", "Qatar Tribune"),
    ("US leaves IMF, World Bank chiefs off G20 list", "Bloomberg"),
    ("Ukraine seeks Patriots; 60 await Pentagon OK", "Arab News"),
    ("Serbia's NIS seeks US sanctions waiver extension", "Reuters"),
    ("Trump: US should cut rates; Warsh called", "Reuters"),
    ("Hasan asks Supreme Court to halt execution", "Reuters"),
    ("Gukesh-Sindarov Game 8 drawn; Sindarov leads 5-3", "Chess.com"),
    ("Poland PM accuses predecessor of Pegasus spying", "w3space"),
    ("Pentagon eyes Arctic overhaul, Greenland build-up", "w3space"),
    ("Malaysia ex-PM Muhyiddin acquitted of sedition", "Reuters"),
    ("Three children killed in Pakistan blast", "w3space"),
    ("Mast alleges Nvidia export-control evasion; Commerce disputes", "Axios"),
    ("Bitcoin plunges 11% on AI encryption fears", "ET"),
    ("Ukrainian strike kills 2 in Belgorod, TASS says", "Reuters"),
    ("Nobel Peace Prize chief denied new term", "Reuters"),
    ("WMO: supersized El Ni\u00f1o to persist into 2027", "Reuters"),
]

TIMELINE = [
    ("15:01 UTC", "Wall St opens lower; Dow -0.8% (reported)"),
    ("15:22 UTC", "Huang testifies; Bitcoin tumbles (reported)"),
    ("17:21 UTC", "Gukesh-Sindarov Game 8 drawn (reported)"),
    ("18:22 UTC", "Brent $93.39, down $1.94 (reported)"),
]

DATE_CHECK = (
    "EARLIER: Buffett dies at 96 (Tue) \u00b7 Mauritania boat toll 224 (Tue) \u00b7 "
    "Alaska 7.5 quake (Mon) \u00b7 Spain PP wins; S\u00e1nchez quits (Sun) \u00b7 "
    "Gukesh draws Game 7 (Wed) \u00b7 PNG rejects Bougainville (Wed) \u00b7 "
    "Cape Town 112 bodies (Wed) \u00b7 UNGA 151\u20138 vote (Tue) \u00b7 "
    "Mottaki: blockade \u201cact of war\u201d (Tue)"
)

# Big-number stat strip: (number, label)
STATS = [
    ("30", "UKRAINE DEAD IN 2 DAYS"),
    ("44", "YRS SINCE LAST DPRK VISIT"),
    ("$93", "BRENT, $/BBL"),
    ("3,915", "MISSING DECLARED DEAD"),
    ("850", "PROPOSED SEAT CAP"),
    ("177", "RAJYA SABHA AYES \u00b7 3 DEC"),
]

REGIONS_LINE = ("E ASIA 1 \u00b7 EUROPE 10 \u00b7 W ASIA 8 \u00b7 N AMER 12 \u00b7 "
                "S ASIA 3 \u00b7 AFRICA 1 \u00b7 OCEANIA 1 \u00b7 SE ASIA 1 \u00b7 "
                "S AMER 2 \u00b7 GLOBAL 3")

# map pins: (story number, lon, lat, label, label-centre x offset from
# the pin, label y offset from the map top). Labels sit in two clear
# bands (top y+6, bottom y+58) so the Eurasia cluster never collides;
# leader lines join each label to its pin. Istanbul and Damascus are
# NOT pinned (they would sit on Kyiv and Jerusalem); their stories are
# numbered panels, resolved in the list below the map.
DOTS = [
    (1, 116.4, 39.9, "BEIJING", -8, 6),
    (2, 30.5, 50.4, "KYIV", -6, 6),
    (3, 56.5, 26.5, "HORMUZ", -24, 58),
    (4, -118.2, 34.0, "LOS ANGELES", -92, 22),
    (5, 77.2, 28.6, "NEW DELHI", -6, 58),
    (6, 35.2, 31.8, "JERUSALEM", -40, 58),
    (7, 85.3, 27.7, "KATHMANDU", -30, 6),
    (9, -89.2, 13.7, "SAN SALVADOR", -86, 44),
    (11, 147.1, -9.5, "PORT MORESBY", -40, 24),
    (13, -77.0, 38.9, "WASHINGTON", 18, 34),
    (14, -17.4, 14.7, "DAKAR", -46, 20),
    (16, -0.1, 51.5, "LONDON", -20, 6),
    (22, -99.1, 19.4, "MEXICO CITY", -40, 16),
    (36, 101.7, 3.1, "KUALA LUMPUR", 6, 58),
]

# schematic continent blobs as (lon, lat) polygons
CONTINENTS = [
    [(-168, 66), (-140, 70), (-110, 72), (-85, 70), (-75, 60), (-80, 45),
     (-95, 30), (-105, 22), (-120, 32), (-125, 48), (-150, 60)],
    [(-80, 10), (-60, 8), (-45, -5), (-40, -20), (-55, -35), (-70, -52),
     (-75, -30), (-80, -5)],
    [(-10, 36), (5, 38), (20, 40), (30, 45), (28, 60), (15, 68), (0, 60),
     (-5, 50), (-10, 44)],
    [(-17, 15), (-10, 30), (10, 35), (30, 32), (43, 12), (40, -5),
     (35, -25), (20, -35), (12, -20), (8, 0), (-8, 5)],
    [(35, 65), (60, 70), (90, 75), (130, 72), (160, 65), (180, 65),
     (160, 55), (140, 40), (125, 32), (105, 10), (95, 8), (80, 8),
     (65, 25), (50, 30), (40, 40)],
    [(113, -22), (125, -15), (142, -12), (150, -25), (146, -38),
     (130, -32), (115, -32)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (132, 34), (136, 35), (140, 38), (141, 42), (144, 44),
     (142, 40), (138, 36)],
    # Indonesia
    [(95, 5), (105, -6), (114, -8), (120, -10), (130, -3), (138, -5),
     (141, -8), (130, -8), (115, -5), (105, 0)],
    # New Zealand
    [(167, -45), (171, -41), (175, -38), (178, -38), (174, -41),
     (169, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -17), (49, -22), (45, -25), (43, -20)],
]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    x = x0 + (lon + 170.0) / 360.0 * w
    y = y0 + (85.0 - lat) / 145.0 * h
    return x, y

# ---------------------------------------------------------------- scenes
def scene_train(d, x, y, w, h):
    """Armoured train crossing a bridge at dawn, flags over the hall."""
    vgrad(d, x, y, w, int(h * 0.55), (232, 190, 140), (240, 214, 170))
    clouds(d, x, y + 2, w, 10, 11, col=(250, 235, 205))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(94, 84, 66))
    # Great Hall colonnade behind
    for i in range(6):
        cx = x + 14 + i * 52
        d.rectangle([cx, y + 8, cx + 10, y + int(h * 0.5)], fill=(180, 60, 50))
    d.rectangle([x + 8, y + 4, x + w - 8, y + 10], fill=(150, 40, 40))
    # hall windows between columns
    for i in range(6):
        wx = x + 28 + i * 52
        d.rectangle([wx, y + 16, wx + 8, y + 26], fill=(250, 220, 140))
    # flags
    for i, fx in enumerate((x + 30, x + w - 40)):
        d.line([(fx, y + 12), (fx, y + 30)], fill=(60, 40, 30), width=2)
        d.polygon([(fx, y + 12), (fx + 14, y + 16), (fx, y + 20)],
                  fill=(200, 40, 40) if i == 0 else (40, 90, 160))
    # catenary poles + wires
    for px0 in (x + 40, x + 170, x + 290):
        d.line([(px0, y + int(h * 0.52)), (px0, y + int(h * 0.62))],
               fill=(60, 55, 50), width=2)
    d.line([(x, y + int(h * 0.52)), (x + w, y + int(h * 0.52))],
           fill=(80, 75, 70), width=1)
    # train body
    ty = y + int(h * 0.62)
    d.rectangle([x + 12, ty, x + w - 12, ty + 18], fill=(30, 40, 70))
    d.rectangle([x + 12, ty, x + w - 12, ty + 5], fill=(200, 170, 60))
    for i in range(9):
        wx = x + 22 + i * 32
        d.rectangle([wx, ty + 7, wx + 18, ty + 14], fill=(220, 220, 200))
    # second carriage roofline + headlight
    d.rectangle([x + 12, ty - 6, x + w - 12, ty], fill=(45, 55, 90))
    d.ellipse([x + w - 22, ty + 8, x + w - 14, ty + 16], fill=(255, 240, 150))
    # wheels + bridge girders
    for i in range(8):
        wx = x + 26 + i * 38
        d.ellipse([wx, ty + 18, wx + 10, ty + 26], fill=(20, 20, 20))
    d.line([(x, ty + 28), (x + w, ty + 28)], fill=(40, 30, 20), width=3)
    for i in range(11):
        gx = x + 8 + i * 30
        d.line([(gx, ty + 28), (gx + 14, y + h - 2)], fill=(70, 55, 40),
               width=2)
    # platform crowd dots under the bridge
    for i in range(7):
        d.ellipse([x + 18 + i * 40, y + h - 6, x + 22 + i * 40, y + h - 2],
                  fill=(50, 40, 60))


def scene_kyiv(d, x, y, w, h):
    """Night skyline: opera house with dome, smoke columns, drone dots."""
    vgrad(d, x, y, w, h, NIGHT, (70, 70, 110))
    stars(d, x, y, w, int(h * 0.4), 7)
    # moon
    d.ellipse([x + w - 52, y + 6, x + w - 30, y + 28], fill=(235, 230, 200))
    d.ellipse([x + w - 46, y + 10, x + w - 40, y + 16], fill=(210, 205, 175))
    # far skyline row (darker, taller)
    base = y + h
    for i, (bx, bw, bh) in enumerate(((10, 24, 40), (60, 20, 46),
                                      (120, 26, 38), (180, 22, 44),
                                      (240, 24, 40), (296, 20, 36))):
        d.rectangle([x + bx, base - bh, x + bx + bw, base - 6],
                    fill=(40, 40, 66))
    for i, (bx, bw, bh) in enumerate(((0, 34, 22), (36, 26, 30), (64, 30, 18),
                                      (96, 28, 34), (126, 34, 24), (162, 26, 30),
                                      (190, 30, 20), (222, 26, 32), (250, 30, 22),
                                      (282, 28, 28))):
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(52, 52, 80))
        for wy in range(base - bh + 4, base - 4, 8):
            for wx in (5, 14, 23):
                if bx + wx + 4 <= bx + bw - 2:
                    d.rectangle([x + bx + wx, wy, x + bx + wx + 4, wy + 4],
                                fill=(240, 200, 90))
    # searchlight beams
    for bx0 in (x + 60, x + 230):
        d.polygon([(bx0, base - 20), (bx0 - 16, y + 4), (bx0 - 8, y + 4)],
                  fill=(200, 200, 160))
    # opera house: columns + dome, centre-left
    ox = x + w // 2 - 46
    d.rectangle([ox, base - 34, ox + 92, base - 28], fill=(210, 200, 170))
    for i in range(5):
        cx = ox + 8 + i * 17
        d.rectangle([cx, base - 28, cx + 6, base - 6], fill=(225, 215, 185))
    d.pieslice([ox + 26, base - 52, ox + 66, base - 28], 180, 360,
               fill=(120, 160, 120))
    # smoke columns
    for sx, sh in ((x + 40, 34), (x + 250, 40)):
        for r, yy in ((10, 0), (13, -10), (9, -20)):
            d.ellipse([sx - r, base - sh + yy, sx + r, base - sh + yy + 14],
                      fill=(120, 120, 125))
    # drone dots + fire glow
    d.ellipse([x + w - 60, y + 10, x + w - 52, y + 18], fill=(255, 180, 60))
    d.ellipse([x + 90, y + 16, x + 96, y + 22], fill=(255, 120, 40))
    d.rectangle([x, base - 3, x + w, base], fill=(200, 90, 40))
    # fire glow pools on the street
    for fx0 in (x + 40, x + 250):
        d.ellipse([fx0 - 14, base - 12, fx0 + 14, base - 2],
                  fill=(230, 130, 50))
        d.ellipse([fx0 - 7, base - 9, fx0 + 7, base - 3],
                  fill=(250, 190, 80))


def scene_tanker(d, x, y, w, h):
    """Tanker at sea with fire on deck, mine buoys, gulls."""
    vgrad(d, x, y, w, int(h * 0.45), SKY, (215, 228, 235))
    clouds(d, x, y + 2, w, 12, 21)
    d.ellipse([x + w - 46, y + 6, x + w - 18, y + 34], fill=(245, 220, 140))
    d.rectangle([x, y + int(h * 0.45), x + w, y + h], fill=SEA)
    for i in range(7):
        wy = y + int(h * 0.5) + i * 6
        d.line([(x + 4 + (i * 37) % 60, wy), (x + 40 + (i * 37) % 60, wy)],
               fill=(150, 200, 230), width=2)
    # tanker hull
    hy = y + int(h * 0.52)
    d.polygon([(x + 16, hy), (x + w - 16, hy), (x + w - 40, hy + 22),
               (x + 40, hy + 22)], fill=(120, 30, 30))
    d.rectangle([x + 20, hy - 14, x + w - 120, hy], fill=(200, 60, 50))
    # LNG spheres on deck (MT Glasgow is an LNG carrier, not a container ship)
    for sx0, sr in ((x + 36, 13), (x + 72, 15), (x + 108, 13)):
        d.ellipse([sx0 - sr, hy - 14 - 2 * sr, sx0 + sr, hy - 14],
                  fill=(220, 225, 230), outline=(150, 160, 170), width=1)
        d.ellipse([sx0 - sr // 2, hy - 14 - 2 * sr + 3, sx0 - sr // 4,
                   hy - 14 - sr - 2], fill=(255, 255, 255))
    d.rectangle([x + w - 110, hy - 26, x + w - 60, hy], fill=(240, 235, 220))
    d.rectangle([x + w - 96, hy - 34, x + w - 74, hy - 26], fill=(60, 60, 60))
    # sun reflection column on the water
    for i in range(6):
        ry = hy + 26 + i * 4
        d.line([(x + w - 44 - i * 2, ry), (x + w - 22 + i * 2, ry)],
               fill=(245, 210, 120), width=2)
    # wake arcs behind the hull
    for i in range(3):
        d.arc([x - 20 + i * 8, hy + 8 + i * 4, x + 30 + i * 8,
               hy + 26 + i * 4], 90, 270, fill=(200, 225, 240))
    # flames on deck
    for fx, fh in ((x + 60, 22), (x + 84, 30), (x + 110, 20)):
        d.polygon([(fx - 10, hy - 12), (fx, hy - 12 - fh),
                   (fx + 10, hy - 12)], fill=ORANGE)
        d.polygon([(fx - 5, hy - 12), (fx, hy - 12 - fh + 8),
                   (fx + 5, hy - 12)], fill=(240, 200, 60))
    # mine buoys
    for mx in (x + 30, x + w - 34):
        d.ellipse([mx - 5, hy + 26, mx + 5, hy + 34], fill=(30, 30, 30))
        d.line([(mx - 8, hy + 26), (mx + 8, hy + 26)], fill=(30, 30, 30),
               width=2)
    # gulls
    for gx, gy in ((x + 40, y + 12), (x + 70, y + 20)):
        d.arc([gx, gy, gx + 12, gy + 6], 200, 340, fill=(40, 40, 40))


def scene_flood(d, x, y, w, h):
    """Flooded street: houses half under water, rain, rescue boat."""
    vgrad(d, x, y, w, int(h * 0.5), (120, 140, 160), (170, 180, 190))
    d.rectangle([x, y + int(h * 0.5), x + w, y + h], fill=(70, 110, 140))
    # houses
    for hx, hw in ((2, 26), (32, 22)):
        d.rectangle([x + hx, y + 12, x + hx + hw, y + int(h * 0.55)],
                    fill=(190, 150, 110))
        d.polygon([(x + hx - 2, y + 12), (x + hx + hw // 2, y + 2),
                   (x + hx + hw + 2, y + 12)], fill=(140, 50, 40))
        d.rectangle([x + hx + 6, y + 22, x + hx + 12, y + 30],
                    fill=(60, 60, 80))
    # rain streaks
    for i in range(9):
        rx = x + 4 + (i * 7) % (w - 4)
        d.line([(rx, y + 2), (rx - 2, y + 14)], fill=(200, 210, 220), width=1)
    # rescue boat with figure
    bx, by = x + w - 30, y + int(h * 0.62)
    d.polygon([(bx, by), (bx + 26, by), (bx + 20, by + 8), (bx + 6, by + 8)],
              fill=(220, 90, 40))
    d.ellipse([bx + 10, by - 8, bx + 16, by - 2], fill=(240, 200, 150))
    d.rectangle([bx + 11, by - 2, bx + 15, by + 2], fill=(40, 80, 160))
    # water lines
    for i in range(3):
        wy = y + int(h * 0.68) + i * 7
        d.line([(x + 2, wy), (x + w - 2, wy)], fill=(150, 200, 220), width=1)


def scene_parliament(d, x, y, w, h):
    """Parliament house: dome, colonnade, flag, crowd dots."""
    vgrad(d, x, y, w, int(h * 0.6), SKY, (225, 232, 235))
    clouds(d, x, y + 2, w, 8, 31)
    cx = x + w // 2
    d.rectangle([x + 4, y + int(h * 0.62), x + w - 4, y + h - 8],
                fill=(200, 180, 140))
    d.pieslice([cx - 16, y + 6, cx + 16, y + 34], 180, 360,
               fill=(160, 60, 50))
    d.rectangle([cx - 2, y + 2, cx + 2, y + 10], fill=(60, 60, 60))
    for i in range(4):
        px = x + 10 + i * 14
        d.rectangle([px, y + int(h * 0.62), px + 6, y + h - 8],
                    fill=(230, 220, 190))
    # flag
    d.line([(x + w - 12, y + 6), (x + w - 12, y + 26)], fill=(60, 40, 30),
           width=2)
    d.polygon([(x + w - 12, y + 6), (x + w - 2, y + 9), (x + w - 12, y + 12)],
              fill=(255, 140, 40))
    # crowd dots
    for i in range(6):
        d.ellipse([x + 4 + i * 10, y + h - 7, x + 8 + i * 10, y + h - 3],
                  fill=(40, 60, 90))


def scene_knesset(d, x, y, w, h):
    """Knesset steps with ballot box and two facing podiums."""
    vgrad(d, x, y, w, int(h * 0.5), SKY, (225, 230, 235))
    clouds(d, x, y + 2, w, 8, 41)
    d.rectangle([x, y + int(h * 0.5), x + w, y + h], fill=(190, 180, 160))
    # building
    d.rectangle([x + 8, y + 10, x + w - 8, y + int(h * 0.5)],
                fill=(215, 205, 180))
    d.polygon([(x + 8, y + 10), (x + w // 2, y + 2), (x + w - 8, y + 10)],
              fill=(180, 60, 50))
    for i in range(3):
        px = x + 16 + i * 16
        d.rectangle([px, y + 18, px + 6, y + int(h * 0.5)],
                    fill=(240, 235, 210))
    # ballot box
    bx, by = x + w // 2 - 11, y + int(h * 0.62)
    d.rectangle([bx, by, bx + 22, by + 16], fill=(40, 80, 140))
    d.rectangle([bx - 2, by - 4, bx + 24, by], fill=(30, 60, 110))
    d.line([(bx + 4, by - 14), (bx + 10, by - 4)], fill=(255, 255, 255),
           width=2)
    d.line([(bx + 10, by - 4), (bx + 20, by - 16)], fill=(255, 255, 255),
           width=2)
    # steps
    for i in range(3):
        d.rectangle([x + 4, y + h - 10 - i * 4, x + w - 4, y + h - 6 - i * 4],
                    fill=(160, 150, 130))


def scene_mountain(d, x, y, w, h):
    """Himalayan peaks, river in flood, small houses on the bank."""
    vgrad(d, x, y, w, int(h * 0.55), SKY, (215, 225, 235))
    # peaks
    d.polygon([(x, y + int(h * 0.55)), (x + 16, y + 8), (x + 34, y + int(h * 0.55))],
              fill=(120, 130, 150))
    d.polygon([(x + 22, y + int(h * 0.55)), (x + 44, y + 2),
               (x + 62, y + int(h * 0.55))], fill=(90, 100, 130))
    d.polygon([(x + 12, y + 8), (x + 16, y + 2), (x + 20, y + 8)],
              fill=(255, 255, 255))
    d.polygon([(x + 40, y + 2), (x + 44, y - 2), (x + 48, y + 4)],
              fill=(255, 255, 255))
    # river
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(90, 140, 170))
    for i in range(4):
        wy = y + int(h * 0.6) + i * 6
        d.line([(x + 2 + (i * 13) % 30, wy), (x + 26 + (i * 13) % 30, wy)],
               fill=(200, 225, 240), width=2)
    # bank houses
    for hx in (4, 40):
        d.rectangle([x + hx, y + int(h * 0.55) - 8, x + hx + 14,
                     y + int(h * 0.55)], fill=(190, 150, 110))
        d.polygon([(x + hx - 1, y + int(h * 0.55) - 8),
                   (x + hx + 7, y + int(h * 0.55) - 14),
                   (x + hx + 15, y + int(h * 0.55) - 8)], fill=(140, 50, 40))


def scene_freighter(d, x, y, w, h):
    """Freighter listing aground, waves, storm clouds, lighthouse beam."""
    vgrad(d, x, y, w, int(h * 0.4), (110, 120, 140), (170, 175, 185))
    d.ellipse([x + 4, y + 4, x + 30, y + 14], fill=(90, 95, 110))
    d.ellipse([x + 36, y + 8, x + 58, y + 16], fill=(100, 105, 120))
    d.rectangle([x, y + int(h * 0.4), x + w, y + h], fill=SEA_D)
    # lighthouse
    d.rectangle([x + w - 14, y + 14, x + w - 8, y + int(h * 0.45)],
                fill=(220, 220, 210))
    d.rectangle([x + w - 15, y + 10, x + w - 7, y + 14], fill=(200, 50, 50))
    d.polygon([(x + w - 14, y + 16), (x + 4, y + 22), (x + 4, y + 30),
               (x + w - 14, y + 24)], fill=(250, 230, 130))
    # listing ship
    d.polygon([(x + 6, y + int(h * 0.62)), (x + 52, y + int(h * 0.5)),
               (x + 58, y + int(h * 0.62)), (x + 14, y + int(h * 0.72))],
              fill=(60, 70, 80))
    d.rectangle([x + 40, y + int(h * 0.42), x + 52, y + int(h * 0.52)],
                fill=(200, 200, 190))
    d.rectangle([x + 44, y + int(h * 0.38), x + 48, y + int(h * 0.42)],
                fill=(180, 60, 50))
    for i in range(5):
        wy = y + int(h * 0.68) + i * 5
        d.arc([x + 2, wy, x + w - 2, wy + 10], 0, 180, fill=(180, 210, 230))
    # rain streaks
    for i in range(8):
        rx = x + 4 + (i * 8) % (w - 4)
        d.line([(rx, y + 2), (rx - 2, y + 12)], fill=(200, 210, 220), width=1)


def scene_court(d, x, y, w, h):
    """Courthouse steps, columns, gavel and scales."""
    vgrad(d, x, y, w, int(h * 0.5), SKY, (225, 230, 235))
    clouds(d, x, y + 2, w, 8, 51)
    d.rectangle([x + 6, y + 12, x + w - 6, y + int(h * 0.55)],
                fill=(210, 200, 175))
    d.polygon([(x + 6, y + 12), (x + w // 2, y + 2), (x + w - 6, y + 12)],
              fill=(150, 50, 45))
    for i in range(3):
        px = x + 12 + i * 16
        d.rectangle([px, y + 18, px + 6, y + int(h * 0.55)],
                    fill=(240, 235, 210))
    # scales
    cx = x + w // 2
    d.line([(cx, y + int(h * 0.6)), (cx, y + int(h * 0.82))],
           fill=(60, 50, 40), width=2)
    d.line([(cx - 12, y + int(h * 0.64)), (cx + 12, y + int(h * 0.64))],
           fill=(60, 50, 40), width=2)
    d.polygon([(cx - 16, y + int(h * 0.68)), (cx - 8, y + int(h * 0.68)),
               (cx - 12, y + int(h * 0.76))], fill=GOLD)
    d.polygon([(cx + 8, y + int(h * 0.68)), (cx + 16, y + int(h * 0.68)),
               (cx + 12, y + int(h * 0.76))], fill=GOLD)
    # steps
    for i in range(2):
        d.rectangle([x + 2, y + h - 8 - i * 4, x + w - 2, y + h - 4 - i * 4],
                    fill=(170, 160, 140))


def scene_desert(d, x, y, w, h):
    """Desert dunes, sun, two flags planted apart."""
    vgrad(d, x, y, w, int(h * 0.45), (250, 210, 140), (250, 230, 180))
    d.ellipse([x + w - 24, y + 4, x + w - 6, y + 22], fill=(245, 200, 90))
    d.polygon([(x, y + int(h * 0.5)), (x + w // 2, y + int(h * 0.35)),
               (x + w, y + int(h * 0.5)), (x + w, y + h), (x, y + h)],
              fill=(230, 190, 120))
    d.polygon([(x, y + int(h * 0.65)), (x + w // 2, y + int(h * 0.5)),
               (x + w, y + int(h * 0.65)), (x + w, y + h), (x, y + h)],
              fill=(210, 165, 95))
    # wind-blown sand lines
    for i in range(4):
        wy = y + int(h * 0.6) + i * 5
        d.arc([x + 4, wy, x + w - 4, wy + 8], 0, 180, fill=(190, 145, 80))
    # flags
    for fx, col in ((x + 12, (40, 120, 60)), (x + w - 24, (200, 60, 50))):
        d.line([(fx, y + int(h * 0.42)), (fx, y + int(h * 0.68))],
               fill=(60, 40, 30), width=2)
        d.polygon([(fx, y + int(h * 0.42)), (fx + 12, y + int(h * 0.45)),
                   (fx, y + int(h * 0.48))], fill=col)
    # camel silhouette (simple)
    d.ellipse([x + w // 2 - 12, y + int(h * 0.62), x + w // 2 + 12,
               y + int(h * 0.72)], fill=(120, 85, 50))
    d.ellipse([x + w // 2 - 4, y + int(h * 0.52), x + w // 2 + 4,
               y + int(h * 0.62)], fill=(120, 85, 50))


def scene_island(d, x, y, w, h):
    """Tropical island: palm, huts, sea, smoke column."""
    vgrad(d, x, y, w, int(h * 0.45), SKY, (220, 232, 238))
    d.rectangle([x, y + int(h * 0.45), x + w, y + h], fill=(60, 140, 170))
    d.ellipse([x + 2, y + int(h * 0.5), x + w - 2, y + int(h * 0.68)],
              fill=(220, 200, 140))
    # huts
    for hx in (6, 34):
        d.rectangle([x + hx, y + int(h * 0.5), x + hx + 14,
                     y + int(h * 0.58)], fill=(170, 130, 90))
        d.polygon([(x + hx - 2, y + int(h * 0.5)),
                   (x + hx + 7, y + int(h * 0.42)),
                   (x + hx + 16, y + int(h * 0.5))], fill=(140, 90, 50))
    # palm
    px = x + w - 14
    d.line([(px, y + int(h * 0.5)), (px + 2, y + int(h * 0.3))],
           fill=(110, 80, 50), width=3)
    for dx, dy in ((-8, -4), (8, -4), (-6, 2), (6, 2)):
        d.line([(px + 1, y + int(h * 0.3)), (px + 1 + dx, y + int(h * 0.3) + dy)],
               fill=(50, 130, 70), width=2)
    # smoke
    for r, yy in ((6, 0), (8, -8), (6, -16)):
        d.ellipse([x + 8 - r, y + int(h * 0.3) + yy, x + 8 + r,
                   y + int(h * 0.3) + yy + 10], fill=(130, 130, 135))


def scene_aid(d, x, y, w, h):
    """Aid crates on a runway, cargo plane overhead, flag."""
    vgrad(d, x, y, w, int(h * 0.5), SKY, (222, 230, 236))
    clouds(d, x, y + 2, w, 8, 61)
    # plane
    px, py = x + 10, y + 8
    d.ellipse([px, py, px + 34, py + 8], fill=(200, 200, 205))
    d.polygon([(px + 30, py + 2), (px + 44, py + 4), (px + 30, py + 6)],
              fill=(200, 200, 205))
    d.polygon([(px + 12, py + 2), (px + 18, py - 6), (px + 24, py + 2)],
              fill=(180, 180, 185))
    # runway
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(150, 145, 135))
    for i in range(4):
        d.rectangle([x + 4 + i * 16, y + int(h * 0.8), x + 12 + i * 16,
                     y + int(h * 0.8) + 2], fill=(240, 240, 230))
    # crates
    for cx, cy, s in ((8, 40, 14), (26, 44, 12), (44, 40, 14)):
        d.rectangle([x + cx, y + cy, x + cx + s, y + cy + s],
                    fill=(190, 160, 100))
        d.line([(x + cx, y + cy), (x + cx + s, y + cy + s)], fill=(140, 110, 60),
               width=1)
        d.line([(x + cx + s, y + cy), (x + cx, y + cy + s)], fill=(140, 110, 60),
               width=1)
    # flag
    d.line([(x + w - 10, y + 30), (x + w - 10, y + 52)], fill=(60, 40, 30),
           width=2)
    d.polygon([(x + w - 10, y + 30), (x + w - 2, y + 33), (x + w - 10, y + 36)],
              fill=(200, 50, 50))


def scene_gavel(d, x, y, w, h):
    """Judge's bench: gavel, sound block, law books, columns."""
    vgrad(d, x, y, w, int(h * 0.5), (90, 90, 120), (140, 140, 165))
    # books
    for i, col in enumerate(((150, 40, 40), (40, 80, 140), (40, 120, 60))):
        bx = x + 6 + i * 14
        d.rectangle([bx, y + int(h * 0.42), bx + 12, y + int(h * 0.62)],
                    fill=col)
        d.line([(bx, y + int(h * 0.46)), (bx + 12, y + int(h * 0.46))],
               fill=(240, 230, 200), width=1)
    # bench
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(120, 85, 55))
    # gavel
    d.line([(x + 34, y + int(h * 0.5)), (x + 56, y + int(h * 0.72))],
           fill=(90, 60, 30), width=3)
    d.rectangle([x + 28, y + int(h * 0.44), x + 44, y + int(h * 0.52)],
                fill=(70, 45, 25))
    d.ellipse([x + 44, y + int(h * 0.74), x + 58, y + int(h * 0.8)],
              fill=(60, 40, 22))


def scene_phone(d, x, y, w, h):
    """Phone screen over waves: a boat outline on the screen."""
    vgrad(d, x, y, w, h, (200, 210, 225), (150, 170, 190))
    # waves at bottom
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=SEA)
    for i in range(2):
        wy = y + int(h * 0.78) + i * 7
        d.arc([x + 2, wy, x + w - 2, wy + 10], 0, 180, fill=(180, 210, 230))
    # phone
    px, py = x + w // 2 - 13, y + 6
    d.rounded_rectangle([px, py, px + 26, py + 48], radius=4,
                        fill=(25, 25, 30))
    d.rectangle([px + 3, py + 6, px + 23, py + 42], fill=(220, 235, 245))
    # boat on screen
    d.polygon([(px + 6, py + 30), (px + 20, py + 30), (px + 17, py + 36),
               (px + 9, py + 36)], fill=(40, 80, 140))
    d.polygon([(px + 12, py + 18), (px + 12, py + 30), (px + 19, py + 30)],
              fill=(200, 60, 50))
    # play triangle (video)
    d.polygon([(px + 9, py + 10), (px + 9, py + 16), (px + 15, py + 13)],
              fill=(200, 40, 40))
    # no-entry mark
    d.ellipse([px + 16, py + 38, px + 22, py + 44], outline=(200, 40, 40),
              width=2)
    d.line([(px + 17, py + 43), (px + 21, py + 39)], fill=(200, 40, 40),
           width=2)


SCENES = {
    "train": scene_train, "kyiv": scene_kyiv, "tanker": scene_tanker,
    "flood": scene_flood, "parliament": scene_parliament,
    "knesset": scene_knesset, "mountain": scene_mountain,
    "freighter": scene_freighter, "court": scene_court,
    "desert": scene_desert, "island": scene_island, "aid": scene_aid,
    "gavel": scene_gavel, "phone": scene_phone,
}

# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)
    # fine newsprint grain over the bare ivory (visible paper texture,
    # pseudo-random so it reads as grain, not a grid)
    s = 1234567
    shades = [(244, 242, 235), (247, 245, 238), (250, 248, 241),
              (242, 240, 232)]
    for _ in range(100000):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        gx = (s >> 21) % W
        s = (s * 1103515245 + 12345) % (2 ** 31)
        gy = (s >> 21) % H
        d.point((gx, gy), fill=shades[s % 4])

    # ---- header
    d.text((16, 8), "THE DAILY GLOBE", font=F_TITLE, fill=INK)
    d.text((16, 50), "THURSDAY, 3 DECEMBER 2026", font=F_DATE, fill=INK)
    d.text((700, 16), "42 STORIES \u00b7 9 REGIONS + GLOBAL", font=F_SUB,
           fill=GREY)
    d.text((700, 38), "EVENING EDITION", font=F_SUB, fill=GREY)
    d.text((700, 60), "COVERAGE THROUGH ~20:30 UTC",
           font=F_RED, fill=RED)
    d.text((16, 76), REGIONS_LINE, font=F_REGION, fill=INK)
    d.line([(16, 96), (1008, 96)], fill=RED, width=3)

    # ---- big-number stat strip, y102-136
    sx, sw = 16, 165
    for i, (num, label) in enumerate(STATS):
        x = sx + i * sw
        if i:
            d.line([(x - 4, 104), (x - 4, 134)], fill=BORDER, width=1)
        d.text((x, 102), num, font=F_STAT_N, fill=RED)
        d.text((x, 126), label, font=F_STAT_L, fill=GREY)

    # ---- 3 big featured panels with drawn scenes, y138-322
    px, py, pw, ph, gap = 16, 138, 325, 184, 8
    for i, (head, deck, kick, tag, src, scene) in enumerate(BIG):
        x = px + i * (pw + gap)
        d.rectangle([x, py, x + pw, py + ph], fill=PANEL, outline=BORDER)
        d.rectangle([x, py, x + pw, py + 4], fill=RED)
        # scene band (tall, scene-led panel)
        SCENES[scene](d, x + 1, py + 5, pw - 2, 80)
        d.line([(x, py + 85), (x + pw, py + 85)], fill=BORDER, width=1)
        # number badge + kicker below the scene
        d.ellipse([x + 10, py + 90, x + 32, py + 112], fill=RED)
        d.text((x + 18, py + 93), str(i + 1), font=F_MAP_LBL,
               fill=(255, 255, 255))
        d.text((x + 40, py + 94), kick, font=F_KICK, fill=RED)
        hl = fit_lines(d, head, F_HEAD, pw - 20, 2)
        assert not any("..." in ln for ln in hl), \
            f"big panel {i+1} headline truncated: {hl}"
        y = text_block(d, x + 10, py + 116, hl, F_HEAD, leading=20)
        dl = fit_lines(d, deck, F_DECK, pw - 20, 1)
        assert not any("..." in ln for ln in dl), \
            f"big panel {i+1} deck truncated: {dl}"
        y = text_block(d, x + 10, y + 1, dl, F_DECK, leading=15)
        assert y <= py + ph - 12, f"big panel {i+1} overflow: deck ends {y}"
        d.text((x + 10, py + ph - 12), tag, font=F_TAG, fill=RED)
        tw = d.textlength(src, font=F_SRC)
        d.text((x + pw - 10 - tw, py + ph - 12), src, font=F_SRC, fill=GREY)

    # ---- 11 small panels with drawn scene blocks, 4 cols x 3 rows
    sx, sy, sw, sh, sgap = 16, 330, 241, 70, 5
    for i, (head, deck, tag, src, scene) in enumerate(SMALL):
        col, row = i % 4, i // 4
        x = sx + col * (sw + sgap)
        y = sy + row * (sh + sgap)
        d.rectangle([x, y, x + sw, y + sh], fill=PANEL, outline=BORDER)
        # scene block on the left
        SCENES[scene](d, x + 1, y + 1, 56, sh - 2)
        d.line([(x + 57, y), (x + 57, y + sh)], fill=BORDER, width=1)
        # number badge over the scene corner
        d.ellipse([x + 4, y + 4, x + 22, y + 22], fill=RED)
        nstr = str(i + 4)
        ntw = d.textlength(nstr, font=F_MAP_LBL)
        d.text((x + 13 - ntw / 2, y + 7), nstr, font=F_MAP_LBL,
               fill=(255, 255, 255))
        tx = x + 63
        hl = fit_lines(d, head, F_SMALL_HEAD, sw - 68, 2)
        assert not any("..." in ln for ln in hl), \
            f"small panel {i+4} headline truncated: {hl}"
        yy = text_block(d, tx, y + 5, hl, F_SMALL_HEAD, leading=15)
        dl = fit_lines(d, deck, F_SMALL_DECK, sw - 68, 1)
        assert not any("..." in ln for ln in dl), \
            f"small panel {i+4} deck truncated: {dl}"
        text_block(d, tx, y + 37, dl, F_SMALL_DECK, leading=13)
        d.text((tx, y + sh - 15), tag, font=F_TAG, fill=RED)
        tw = d.textlength(src, font=F_SMALL_SRC)
        d.text((x + sw - 5 - tw, y + sh - 15), src, font=F_SMALL_SRC,
               fill=GREY)

    # ---- evidence legend in the empty 12th small-panel cell
    lx, ly = sx + 3 * (sw + sgap), sy + 2 * (sh + sgap)
    d.rectangle([lx, ly, lx + sw, ly + sh], fill=SAND, outline=BORDER)
    d.text((lx + 8, ly + 5), "HOW TO READ THE TAGS", font=F_TAG, fill=RED)
    d.text((lx + 8, ly + 20), "OFFICIAL = govt / authority statement",
           font=F_SMALL_SRC, fill=INK)
    d.text((lx + 8, ly + 32), "CONFIRMED = 2+ independent outlets",
           font=F_SMALL_SRC, fill=INK)
    d.text((lx + 8, ly + 44), "REPORTED = one outlet so far",
           font=F_SMALL_SRC, fill=INK)
    d.text((lx + 8, ly + 56), "CLAIM = attributed, not confirmed",
           font=F_SMALL_SRC, fill=INK)

    # ---- world map + numbered location list, y558-678
    mx, my, mw = 16, 558, 992
    d.text((mx, my), "WHERE IT HAPPENED \u00b7 NUMBERS MATCH THE STORIES",
           font=F_KICK, fill=GREY)
    map_y, map_h = my + 16, 76
    d.rectangle([mx, map_y, mx + mw, map_y + map_h], fill=(214, 228, 238),
                outline=BORDER)
    vgrad(d, mx + 1, map_y + 1, mw - 2, map_h - 2,
          (216, 230, 240), (196, 214, 228))
    # graticule every 30 degrees
    for lon in range(-150, 181, 30):
        gx, _ = lonlat_to_xy(lon, 0, mx, map_y, mw, map_h)
        d.line([(gx, map_y + 1), (gx, map_y + map_h - 1)],
               fill=(190, 205, 218), width=1)
    for lat in (-30, 0, 30, 60):
        _, gy = lonlat_to_xy(0, lat, mx, map_y, mw, map_h)
        d.line([(mx + 1, gy), (mx + mw - 1, gy)], fill=(190, 205, 218),
               width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, mx, map_y + 2, mw, map_h - 2)
               for lon, lat in poly]
        d.polygon(pts, fill=LAND)
    for num, lon, lat, label, lcx_off, ly_off in DOTS:
        cx, cy = lonlat_to_xy(lon, lat, mx, map_y + 2, mw, map_h - 2)
        cx = max(mx + 10, min(mx + mw - 10, cx))
        cy = max(map_y + 10, min(map_y + map_h - 10, cy))
        lw = d.textlength(label, font=F_PINLBL)
        lcx = max(mx + 2 + lw / 2, min(mx + mw - 2 - lw / 2, cx + lcx_off))
        ly2 = map_y + ly_off
        # leader line from label to pin (drawn first, pin drawn over it)
        d.line([(lcx, ly2 + 5), (cx, cy)], fill=(110, 110, 110), width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        ntw = d.textlength(str(num), font=F_PINLBL)
        d.text((cx - ntw / 2, cy - 6), str(num), font=F_PINLBL,
               fill=(255, 255, 255))
        d.text((lcx - lw / 2, ly2), label, font=F_PINLBL, fill=INK)
    # location list resolving the pins, two lines
    loc1 = "1 BEIJING \u00b7 2 KYIV \u00b7 3 HORMUZ \u00b7 4 LOS ANGELES \u00b7 " \
           "5 NEW DELHI \u00b7 6 JERUSALEM \u00b7 7 KATHMANDU"
    loc2 = "9 SAN SALVADOR \u00b7 11 PORT MORESBY \u00b7 13 WASHINGTON \u00b7 " \
           "14 DAKAR \u00b7 16 LONDON \u00b7 22 MEXICO CITY \u00b7 36 KUALA LUMPUR"
    d.text((mx, map_y + map_h + 4), loc1, font=F_LOC, fill=INK)
    d.text((mx, map_y + map_h + 16), loc2, font=F_LOC, fill=INK)

    # ---- timeline + date check, y684-786
    ty = 684
    d.text((16, ty), "UTC \u00b7 REPORTS PUBLISHED", font=F_KICK, fill=RED)
    for i, (t, txt) in enumerate(TIMELINE):
        col, row = i % 2, i // 2
        bx = 16 + col * 504
        by = ty + 18 + row * 15
        d.text((bx, by), t, font=F_TIME, fill=INK)
        d.text((bx + 92, by), txt, font=F_TIME, fill=INK)
    d.line([(16, 734), (1008, 734)], fill=BORDER, width=1)
    d.text((16, 740), "DATE CHECK \u00b7 EARLIER CONTEXT, NOT 3 DEC",
           font=F_KICK, fill=RED)
    dc_lines = wrap(d, DATE_CHECK, F_DC, 992)
    assert len(dc_lines) <= 2, f"date check too long: {len(dc_lines)} lines"
    text_block(d, 16, 758, dc_lines, F_DC, leading=14)

    # ---- index, y794-988, 2 cols x 14 rows
    iy = 794
    d.text((16, iy), "ALSO REPORTED ON 3 DECEMBER", font=F_IDX_H, fill=INK)
    d.line([(16, iy + 20), (1008, iy + 20)], fill=INK, width=1)
    col_w, row_h = 496, 12.0
    for i, (item, src) in enumerate(INDEX):
        col, row = i // 14, i % 14
        x = 16 + col * col_w
        y = iy + 26 + row * row_h
        num = str(i + 15)
        d.text((x, y), num + ".", font=F_IDX, fill=RED)
        nw = d.textlength(num + ". ", font=F_IDX)
        line = item + "  (" + src + ")"
        max_w = col_w - nw - 4
        assert d.textlength(line, font=F_IDX) <= max_w, \
            f"index item {i+15} too long: {line}"
        d.text((x + nw, y), line, font=F_IDX, fill=INK)

    # ---- footer
    d.text((16, 1000), "Selected sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 "
           "Yonhap \u00b7 Kyiv Post \u00b7 News18 \u00b7 Chess.com \u00b7 NBC LA \u00b7 "
           "CBS \u00b7 Bloomberg \u00b7 Arab News \u00b7 Qatar Tribune \u00b7 "
           "UKMTO \u00b7 Ynet \u00b7 NDTV \u00b7 ET",
           font=F_FOOT, fill=GREY)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = render()
    assert img.size == (1024, 1024), img.size
    img.save(out, "PNG")
    size = os.path.getsize(out)
    assert size <= 1048576, f"entry.png too big: {size}"
    print(f"wrote {out}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
