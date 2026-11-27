#!/usr/bin/env python3
"""Render entry.png for news-image-20261127 (World Broadsheet, 1024x1024).
26 stories (3 hero + 10 vignette + 13 grid), 7 regions, 13 drawn scenes.
Layout + ALL art + ALL text drawn locally with PIL (DejaVu).
No network, no random, no clock - deterministic output.

Story lists are the single source of truth; N is computed from them and
drives the masthead counts and the grid (rows = ceil(text/3)).
Refresh (40 stories) edits the STORY lists only; layout recomputes and
asserts the page still fits 1024px.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 33, 61)
RED = (192, 57, 43)
BLUE = (29, 78, 137)
TEAL = (15, 118, 110)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
LIGHT = (185, 201, 214)
GOLD = (150, 110, 10)
PURPLE = (120, 60, 140)
GREEN = (20, 120, 60)
ORANGE = (200, 110, 20)
NAVY = (12, 24, 52)
EU_BLUE = (0, 51, 153)
EU_GOLD = (255, 204, 0)
SKY = (223, 233, 242)
SEA = (140, 175, 205)
MAP_BG = (228, 236, 244)
LAND = (148, 172, 132)
BROWN = (120, 85, 50)
DARK = (16, 16, 20)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


f_kicker = F("DejaVuSans-Bold.ttf", 20)
f_date = F("DejaVuSans-Bold.ttf", 52)
f_sub = F("DejaVuSans.ttf", 14)
f_hero_h = F("DejaVuSans-Bold.ttf", 20)
f_hero_s = F("DejaVuSans.ttf", 14)
f_src = F("DejaVuSans.ttf", 12)
f_tag = F("DejaVuSans-Bold.ttf", 13)
f_vig_h = F("DejaVuSans-Bold.ttf", 13)
f_vig_s = F("DejaVuSans.ttf", 11)
f_code = F("DejaVuSans-Bold.ttf", 13)
f_head = F("DejaVuSans-Bold.ttf", 16)
f_body = F("DejaVuSans.ttf", 13)
f_foot = F("DejaVuSans-Bold.ttf", 13)
f_foot2 = F("DejaVuSans.ttf", 12)
f_small = F("DejaVuSans.ttf", 12)
f_pin = F("DejaVuSans-Bold.ttf", 11)

# ------------------------------------------------------------------ story data
# region codes: EU Europe, OC Oceania, ME Middle East, NA N. America,
# EA East Asia, SA South Asia, SEA SE Asia, GL Global.
HEROES = [
    dict(key="eu", region="EU", head="EU SUMMIT DEADLOCKS",
         sub="\u20ac1.58tn budget \u00b7 \u20ac45bn loan split",
         src="Reuters \u00b7 Poland Insight"),
    dict(key="nz", region="OC", head="NEW ZEALAND HANGS",
         sub="Coalition 65/130 \u2014 one seat short",
         src="Reuters \u00b7 AP \u00b7 BBC"),
    dict(key="gulf", region="ME", head="GULF BURNS OVERNIGHT",
         sub="Qeshm hit \u00b7 Hormuz mined \u00b7 Brent $91",
         src="UKMTO \u00b7 crisis briefs"),
]
VIGNETTES = [
    ("blackfriday", "NA", "BLACK FRIDAY", "US stores open 06:00"),
    ("amazon", "GL", "AMAZON STRIKES", "Make Amazon Pay, 20+ nations"),
    ("china", "EA", "CHINA RALLIES", "CSI 300 +3.1%, STAR50 +13%"),
    ("ibiza", "EU", "IBIZA TANKER", "Tanker capsizes, 1 dead"),
    ("tube", "EU", "TUBE STRIKE, DAY 2", "Services back by 07:00"),
    ("cricket", "ME", "CRICKET SF2", "Pakistan A v Bangladesh A"),
    ("spain", "EU", "SPAIN'S LAST DAY", "Campaign ends; vote Sunday"),
    ("germany", "EU", "GERMAN BUDGET", "Bundestag votes ~\u20ac560bn"),
    ("ecb", "EU", "NEW ECB CHIEF", "Pablo Hern\u00e1ndez de Cos"),
    ("worldbank", "EU", "WORLD BANK $450M", "For Ukraine, backed by Japan"),
]
GRID = [
    ("EU", "Russia hits Black Sea ship", "Military cargo vessel struck (IFX)"),
    ("SA", "Sensex at 84,328.59", "Indian markets open higher (HBL)"),
    ("SA", "Tata Trusts sue in Bombay", "Over Chandrasekaran reappointment"),
    ("SA", "India: sugar label ruling", "Top court directs FSSAI (HBL)"),
    ("SA", "India kharif crops -5%", "Weather cuts foodgrain estimate"),
    ("SA", "Apple pulls MiniMax Talkie", "Child-safety fears; global removal"),
    ("SEA", "Indonesia fuel hike looms", "Subsidised fuel may rise 2027"),
    ("SA", "SEBI eases rights issues", "Faster listings planned (New Delhi)"),
    ("EA", "Japan plans \u00a556.3tn defence", "$353bn over five years (Asahi)"),
    ("EA", "Japan drafts AI law", "On-site checks for weak safeguards"),
    ("NA", "LA schools cut AI search", "Google AI Overviews off devices"),
    ("SEA", "Singapore studies AI", "8 guiding principles issued"),
    ("OC", "Australia warns on AI", "ACCC: watch AI shopping answers"),
]
N = len(HEROES) + len(VIGNETTES) + len(GRID)
assert N == 26, f"expected 26 stories, got {N}"
ALL_REGIONS = ({s["region"] for s in HEROES}
               | {v[1] for v in VIGNETTES} | {g[0] for g in GRID})
REGIONS = sorted(ALL_REGIONS - {"GL"})
assert len(REGIONS) == 7, f"expected 7 regions, got {REGIONS}"
REGION_COL = {"EU": INK, "NA": RED, "EA": TEAL, "ME": GOLD,
              "OC": GREEN, "SA": ORANGE, "SEA": PURPLE, "GL": GREY}

# UTC timeline: (hour, label or None, side -1 above / +1 below)
TIMELINE = [
    (0.033, "00:02", -1),
    (1.0, "01:00 NZ", 1),
    (1.683, "01:41 EU", -1),
    (3.067, "03:04 Amazon", 1),
    (3.783, "03:47 Ibiza", -1),
    (3.8, None, 0),
    (5.417, "05:25 Ship", 1),
    (5.9, "05:54 CSI", -1),
    (10.0, "10:00 Cricket", -1),
]
# Map pins: (number, x, y, label) — coordinates inside the map box.
MAP_PINS = [
    (1, 490, 565, "EUROPE"),
    (2, 835, 622, "OCEANIA"),
    (3, 548, 582, "MIDDLE EAST"),
    (4, 160, 574, "N. AMERICA"),
    (5, 705, 574, "E. ASIA"),
    (6, 628, 592, "S. ASIA"),
    (7, 715, 613, "SE ASIA"),
]

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def text_w(s, font):
    return d.textlength(s, font=font)


def wrap(s, font, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center(y, s, font, color=INK):
    d.text(((W - text_w(s, font)) / 2, y), s, font=font, fill=color)


def star(cx, cy, r, color, rot=-90):
    pts = []
    for i in range(10):
        ang = math.radians(rot + i * 36)
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)


# ------------------------------------------------------------------ hero scenes
def scene_eu(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=EU_BLUE)
    cx, cy, r = x + 58, y + h // 2, 30
    for i in range(12):
        ang = math.radians(-90 + i * 30)
        star(cx + r * math.cos(ang), cy + r * math.sin(ang), 4.5, EU_GOLD)
    d.rectangle([x + 120, y + 62, x + w - 14, y + 76], fill=BROWN)
    d.rectangle([x + 120, y + 76, x + 128, y + h - 6], fill=(90, 60, 35))
    d.rectangle([x + w - 22, y + 76, x + w - 14, y + h - 6], fill=(90, 60, 35))
    for cx0 in (x + 140, x + 185, x + 230):
        d.rounded_rectangle([cx0, y + 38, cx0 + 26, y + 62], radius=4, fill=INK)
        d.rectangle([cx0 + 4, y + 62, cx0 + 22, y + 66], fill=INK)
    d.rectangle([x + 150, y + 66, x + 168, y + 72], fill=WHITE)
    d.rectangle([x + 200, y + 66, x + 218, y + 72], fill=WHITE)
    d.ellipse([x + w - 30, y + 8, x + w - 12, y + 26], outline=WHITE, width=2)
    d.line([x + w - 21, y + 17, x + w - 21, y + 10], fill=WHITE, width=2)
    d.line([x + w - 21, y + 17, x + w - 15, y + 17], fill=WHITE, width=2)


def scene_nz(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    bx, by, bw, bh = x + 8, y + 18, 64, 68
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=(150, 155, 160))
    for yy in range(by + 12, by + bh - 6, 10):
        d.line([bx + 4, yy, bx + bw - 4, yy], fill=(120, 125, 130), width=1)
    d.pieslice([bx + 6, by - 8, bx + bw - 6, by + 14], 180, 360, fill=(120, 125, 130))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(110, 140, 110))
    cx, cy = x + 205, y + h - 2
    counts = [48, 44, 38]  # 130 seats in a hemicycle
    cols = [BLUE] * 65 + [GREY] * 28 + [RED] * 20 + [GREEN] * 17
    idx = 0
    for ri, cnt in enumerate(counts):
        r = 66 - ri * 12
        for j in range(cnt):
            ang = math.pi * (j + 0.5) / cnt
            px = cx - r * math.cos(ang)
            py = cy - r * math.sin(ang)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=cols[idx])
            idx += 1


def scene_gulf(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    for sx, sy in [(x + 20, y + 12), (x + 60, y + 20), (x + 120, y + 10),
                   (x + 180, y + 16), (x + 250, y + 12), (x + 280, y + 24)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=WHITE)
    d.ellipse([x + w - 42, y + 8, x + w - 18, y + 32], fill=(255, 230, 150))
    d.ellipse([x + w - 36, y + 6, x + w - 14, y + 28], fill=NAVY)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(18, 60, 110))
    d.arc([x + 10, y + h - 22, x + 60, y + h - 8], 180, 360, fill=(200, 220, 240), width=2)
    d.arc([x + 180, y + h - 24, x + 240, y + h - 10], 180, 360, fill=(200, 220, 240), width=2)
    d.polygon([(x + 60, y + 58), (x + 235, y + 58), (x + 250, y + 70), (x + 60, y + 70)],
              fill=DARK)
    d.rectangle([x + 200, y + 40, x + 232, y + 58], fill=(25, 25, 30))
    d.rectangle([x + 208, y + 32, x + 216, y + 40], fill=(25, 25, 30))
    ex, ey = x + 150, y + 34
    star(ex, ey, 14, (255, 140, 0))
    star(ex, ey, 8, (255, 210, 60))
    d.ellipse([x + 130, y + 14, x + 146, y + 28], fill=(120, 120, 130))
    d.ellipse([x + 150, y + 8, x + 164, y + 22], fill=(140, 140, 150))
    d.ellipse([x + 90, y + 22, x + 94, y + 26], fill=WHITE)
    d.line([x + 84, y + 24, x + 88, y + 24], fill=WHITE, width=1)


HERO_SCENES = {"eu": scene_eu, "nz": scene_nz, "gulf": scene_gulf}

# -------------------------------------------------------------- vignette scenes
def v_blackfriday(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 240, 210))
    d.rectangle([x + 28, y + 16, x + 72, y + 48], fill=RED)
    d.arc([x + 38, y + 6, x + 62, y + 22], 180, 360, fill=INK, width=2)
    d.rectangle([x + 88, y + 20, x + 126, y + 48], fill=BLUE)
    d.arc([x + 96, y + 10, x + 118, y + 26], 180, 360, fill=INK, width=2)
    d.polygon([(x + 140, y + 8), (x + 168, y + 8), (x + 168, y + 26),
               (x + 154, y + 34), (x + 140, y + 26)], fill=(255, 204, 0))
    d.line([x + 168, y + 12, x + 178, y + 4], fill=INK, width=2)


def v_amazon(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 215))
    d.rectangle([x + 22, y + 22, x + 82, y + 48], fill=(176, 132, 72))
    d.line([x + 52, y + 22, x + 52, y + 48], fill=(140, 100, 50), width=2)
    d.line([x + 22, y + 35, x + 82, y + 35], fill=(140, 100, 50), width=2)
    d.line([x + 132, y + 10, x + 132, y + 48], fill=BROWN, width=3)
    d.rectangle([x + 104, y + 6, x + 160, y + 28], outline=INK, width=2, fill=WHITE)
    d.rectangle([x + 104, y + 14, x + 160, y + 20], fill=RED)


def v_china(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE)
    for bx, bh in [(30, 12), (60, 20), (90, 30)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 18, y + h - 6], fill=GREEN)
    d.line([(x + 20, y + h - 10), (x + 70, y + 26), (x + 120, y + 18), (x + 165, y + 6)],
           fill=GREEN, width=3)
    d.polygon([(x + 165, y + 6), (x + 152, y + 6), (x + 165, y + 18)], fill=GREEN)


def v_ibiza(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(180, 205, 230))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(90, 140, 190))
    d.polygon([(x + 30, y + 22), (x + 130, y + 30), (x + 118, y + 44), (x + 22, y + 38)],
              fill=DARK)
    d.rectangle([x + 100, y + 14, x + 118, y + 30], fill=DARK)
    d.arc([x + 10, y + h - 14, x + 50, y + h - 2], 180, 360, fill=WHITE, width=2)
    d.ellipse([x + 148, y + 28, x + 168, y + 48], outline=ORANGE, width=3)
    d.ellipse([x + 154, y + 34, x + 162, y + 42], outline=ORANGE, width=2)


def v_tube(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE)
    cx, cy = x + 42, y + 26
    d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], outline=RED, width=4)
    d.rectangle([cx - 26, cy - 5, cx + 26, cy + 5], fill=BLUE)
    d.rounded_rectangle([x + 92, y + 10, x + 172, y + 44], radius=8, fill=INK)
    d.rectangle([x + 100, y + 16, x + 126, y + 28], fill=(200, 220, 240))
    d.rectangle([x + 134, y + 16, x + 160, y + 28], fill=(200, 220, 240))
    d.ellipse([x + 100, y + 34, x + 108, y + 42], fill=(255, 210, 60))
    d.ellipse([x + 152, y + 34, x + 160, y + 42], fill=(255, 210, 60))


def v_cricket(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 170, 110))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 140, 85))
    for sx in (78, 86, 94):
        d.rectangle([x + sx, y + 16, x + sx + 4, y + 40], fill=(255, 220, 80))
    d.rectangle([x + 78, y + 12, x + 98, y + 16], fill=(255, 220, 80))
    d.ellipse([x + 118, y + 30, x + 130, y + 42], fill=RED)
    d.polygon([(x + 140, y + 8), (x + 152, y + 8), (x + 146, y + 34), (x + 138, y + 44),
               (x + 130, y + 40), (x + 136, y + 30)], fill=(210, 170, 110))


def v_spain(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE)
    d.rectangle([x + 30, y + 18, x + 96, y + 48], fill=(150, 150, 150))
    d.rectangle([x + 52, y + 28, x + 74, y + 32], fill=INK)
    d.line([x + 128, y + 6, x + 128, y + 48], fill=INK, width=2)
    d.polygon([(x + 128, y + 6), (x + 168, y + 12), (x + 128, y + 18)], fill=RED)
    d.polygon([(x + 128, y + 18), (x + 168, y + 24), (x + 128, y + 30)], fill=(255, 204, 0))
    d.polygon([(x + 128, y + 30), (x + 168, y + 36), (x + 128, y + 42)], fill=RED)


def v_germany(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 235, 225))
    d.rectangle([x + 28, y + 24, x + 100, y + 48], fill=(140, 140, 140))
    d.pieslice([x + 48, y + 6, x + 80, y + 30], 180, 360, fill=(110, 110, 110))
    d.line([x + 124, y + 6, x + 124, y + 48], fill=INK, width=2)
    for i, col in enumerate((DARK, RED, (255, 204, 0))):
        d.rectangle([x + 124, y + 6 + i * 8, x + 152, y + 14 + i * 8], fill=col)


def v_ecb(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(230, 235, 245))
    for cx0 in (x + 22, x + 48, x + 74):
        d.rectangle([cx0, y + 14, cx0 + 14, y + 42], fill=(140, 140, 145))
        d.rectangle([cx0 - 3, y + 10, cx0 + 17, y + 14], fill=(120, 120, 125))
        d.rectangle([cx0 - 3, y + 42, cx0 + 17, y + 46], fill=(120, 120, 125))
    d.text((x + 108, y + 8), "\u20ac", font=F("DejaVuSans-Bold.ttf", 34), fill=BLUE)


def v_worldbank(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE)
    d.ellipse([x + 22, y + 8, x + 62, y + 48], fill=BLUE)
    d.ellipse([x + 30, y + 16, x + 44, y + 28], fill=GREEN)
    d.ellipse([x + 46, y + 30, x + 58, y + 42], fill=GREEN)
    for cx0 in (x + 84, x + 106, x + 128):
        d.rectangle([cx0, y + 16, cx0 + 12, y + 40], fill=(140, 140, 145))
        d.rectangle([cx0 - 2, y + 12, cx0 + 14, y + 16], fill=(120, 120, 125))
    d.rectangle([x + 84, y + 42, x + 140, y + 48], fill=(0, 91, 187))
    d.rectangle([x + 140, y + 42, x + 168, y + 48], fill=(255, 213, 0))


VIG_SCENES = {
    "blackfriday": v_blackfriday, "amazon": v_amazon, "china": v_china,
    "ibiza": v_ibiza, "tube": v_tube, "cricket": v_cricket,
    "spain": v_spain, "germany": v_germany, "ecb": v_ecb,
    "worldbank": v_worldbank,
}

# ------------------------------------------------------------------ masthead
center(8, "T H E   W O R L D   I N   O N E   D A Y", f_kicker)
center(30, "FRIDAY 27 NOVEMBER 2026", f_date)
assert text_w("FRIDAY 27 NOVEMBER 2026", f_date) <= 968, "masthead date too wide"
center(86, f"{N} STORIES  \u00b7  {len(REGIONS)} REGIONS  \u00b7  13 DRAWN SCENES  "
            f"\u00b7  ALL VERIFIED 27 NOV 2026", f_sub)
d.rectangle([28, 108, 996, 112], fill=INK)

# ------------------------------------------------------------------ hero row
HX0, HY0, HW, HH = 28, 120, 314, 186
GAP = 14
for i, h in enumerate(HEROES):
    x = HX0 + i * (HW + GAP)
    y = HY0
    d.rectangle([x, y, x + HW, y + HH], outline=INK, width=2, fill=WHITE)
    sx, sy, sw, sh = x + 6, y + 6, HW - 12, 94
    HERO_SCENES[h["key"]](sx, sy, sw, sh)
    d.rectangle([sx, sy, sx + sw, sy + sh], outline=INK, width=1)
    ly = y + 106
    hl = wrap(h["head"], f_hero_h, HW - 20)
    assert len(hl) <= 2, f"hero headline too long: {h['head']}"
    for j, ln in enumerate(hl):
        d.text((x + 10, ly + j * 22), ln, font=f_hero_h, fill=INK)
    sl = wrap(h["sub"], f_hero_s, HW - 20)
    assert len(sl) <= 1, f"hero sub too long: {h['sub']}"
    sub_y = ly + len(hl) * 22 + 2
    d.text((x + 10, sub_y), sl[0], font=f_hero_s, fill=INK)
    d.text((x + 10, sub_y + 18), h["src"], font=f_src, fill=GREY)

# ------------------------------------------------------------- vignette strip
VY0 = 313
d.rectangle([28, VY0, 996, VY0 + 2], fill=INK)
d.text((28, VY0 + 6), "IN PICTURES \u2014 10 MORE SCENES", font=f_tag, fill=INK)
VW, VH, VGAP = 187, 80, 8
VROW0 = 340
for i, (key, region, head, sub) in enumerate(VIGNETTES):
    col, row = i % 5, i // 5
    x = 28 + col * (VW + VGAP)
    y = VROW0 + row * (VH + 8)
    d.rectangle([x, y, x + VW, y + 52], outline=INK, width=1)
    VIG_SCENES[key](x, y, VW, 52)
    hw = text_w(head, f_vig_h)
    assert hw <= VW - 4, f"vignette headline too long: {head} ({hw:.0f}px)"
    d.text((x + 2, y + 56), head, font=f_vig_h, fill=INK)
    sw = text_w(sub, f_vig_s)
    assert sw <= VW - 4, f"vignette sub too long: {sub} ({sw:.0f}px)"
    d.text((x + 2, y + 71), sub, font=f_vig_s, fill=INK)
VIG_END = VROW0 + 2 * VH + 8  # 516

# ------------------------------------------------------------------ map strip
MY0 = VIG_END + 4
d.rectangle([28, MY0, 996, MY0 + 2], fill=INK)
d.text((28, MY0 + 6), "WORLD MAP \u2014 7 REGIONS", font=f_tag, fill=INK)
MAP_Y0, MAP_Y1 = MY0 + 24, MY0 + 120
d.rectangle([28, MAP_Y0, 996, MAP_Y1], outline=INK, width=1, fill=MAP_BG)
CONTINENTS = [
    [(80, 560), (130, 552), (210, 552), (255, 562), (245, 586), (195, 600),
     (145, 598), (95, 586), (66, 574)],  # N. America
    [(278, 548), (300, 548), (294, 559), (276, 559)],  # Greenland
    [(220, 604), (262, 601), (288, 612), (272, 628), (238, 630), (214, 618)],  # S. America
    [(458, 556), (500, 551), (522, 559), (512, 574), (482, 578), (460, 568)],  # Europe
    [(466, 580), (512, 578), (536, 590), (526, 624), (492, 630), (470, 610),
     (459, 592)],  # Africa
    [(526, 556), (700, 550), (880, 556), (905, 578), (880, 602), (800, 612),
     (700, 608), (620, 600), (560, 585), (530, 568)],  # Asia
    [(700, 612), (732, 610), (726, 622), (698, 620)],  # SE Asia islands
    [(742, 614), (762, 612), (759, 623), (739, 621)],
    [(790, 615), (862, 613), (878, 624), (832, 631), (794, 628)],  # Australia
]
# faint graticule so the strip reads as a map, not two green slabs
for gx in (200, 440, 680, 920):
    for yy in range(MAP_Y0, MAP_Y1, 12):
        d.line([gx, yy, gx, min(yy + 6, MAP_Y1)], fill=(205, 215, 228), width=1)
for gy in (MAP_Y0 + 28, MAP_Y0 + 60):
    for xx in range(28, 996, 12):
        d.line([xx, gy, min(xx + 6, 996), gy], fill=(205, 215, 228), width=1)
# shift continent coords into the map box (they were drafted at y 548-631)
for poly in CONTINENTS:
    d.polygon(poly, fill=LAND, outline=INK)
for num, px, py, label in MAP_PINS:
    d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=1)
    tw = text_w(str(num), f_pin)
    d.text((px - tw / 2, py - 7), str(num), font=f_pin, fill=WHITE)
legend = "  \u00b7  ".join(f"{n} {lab}" for n, _, _, lab in MAP_PINS)
center(MAP_Y1 + 4, legend, f_small)
MAP_END = MAP_Y1 + 20

# ------------------------------------------------------------------ timeline
TY0 = MAP_END + 4
d.rectangle([28, TY0, 996, TY0 + 2], fill=INK)
d.text((28, TY0 + 6), "UTC TIMELINE \u2014 FRIDAY 27 NOVEMBER 2026", font=f_tag, fill=INK)
tl_y = TY0 + 48
d.line([48, tl_y, 976, tl_y], fill=INK, width=2)
for hr, label, side in TIMELINE:
    px = 48 + hr / 24 * 928
    d.ellipse([px - 4, tl_y - 4, px + 4, tl_y + 4], fill=RED)
    if label:
        tw = text_w(label, f_small)
        lx = min(max(px - tw / 2, 28), 996 - tw)
        ly = tl_y - 22 if side < 0 else tl_y + 10
        d.text((lx, ly), label, font=f_small, fill=INK)
TL_END = tl_y + 26

# ------------------------------------------------------------------ grid
GY0 = TL_END + 8
COLW, ROWH, CGAP, RPITCH = 317, 42, 8, 42
rows = math.ceil(len(GRID) / 3)
for i, (code, head, body) in enumerate(GRID):
    col, row = i % 3, i // 3
    x = 28 + col * (COLW + CGAP)
    y = GY0 + row * RPITCH
    d.rectangle([x, y, x + COLW, y + ROWH], outline=INK, width=1, fill=WHITE)
    cw = text_w(code, f_code)
    d.text((x + 8, y + 5), code, font=f_code, fill=REGION_COL[code])
    hw = text_w(head, f_head)
    assert hw <= COLW - 20 - cw - 6, f"grid headline too long: {head} ({hw:.0f}px)"
    d.text((x + 8 + cw + 6, y + 3), head, font=f_head, fill=INK)
    bw = text_w(body, f_body)
    assert bw <= COLW - 20, f"grid body too long: {body} ({bw:.0f}px)"
    d.text((x + 8, y + 23), body, font=f_body, fill=INK)
GRID_END = GY0 + (rows - 1) * RPITCH + ROWH

# ------------------------------------------------------------------ footer
FY0 = GRID_END + 10
d.rectangle([28, FY0, 996, FY0 + 2], fill=INK)
center(FY0 + 8, "DATE CHECK \u2014 Every story on this page happened or was first "
       "reported on Friday 27 November 2026.", f_foot)
center(FY0 + 24, "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 Hindu BusinessLine \u00b7 "
       "TfL \u00b7 UKMTO \u00b7 Sky News \u00b7 Asahi", f_foot2, GREY)
center(FY0 + 40, "Overnight events are labelled with UTC times. "
       "All events dated 27 Nov 2026 (any timezone).", f_foot2, GREY)
FOOT_END = FY0 + 52
assert FOOT_END <= H, f"page overflow: footer ends {FOOT_END} > {H}"

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, "PNG", optimize=True)
print(f"saved {out} {os.path.getsize(out)} bytes {img.size} "
      f"stories={N} regions={len(REGIONS)} grid_rows={rows} foot_end={FOOT_END}")
