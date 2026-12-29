"""Hand-drawn snack sprites (29 Dec 2026). Every shape is drawn here with PIL, no outside artwork.
sprite(kind, odd, size) -> RGBA. odd=True returns the one-change version used by oddone levels."""
import math
from PIL import Image, ImageDraw
from formats.xmas import _new, _circ, S, INK, RED, WHITE, GOLD, LW

PINK, CRUST, CREAM = (255, 120, 178, 255), (226, 158, 84, 255), (255, 240, 206, 255)
GREEN, BROWN, BLUE = (98, 190, 74, 255), (120, 66, 36, 255), (70, 150, 245, 255)
_c = {}

def donut(odd):
    im, d = _new()
    _circ(d, 240, 240, 212, CRUST, LW)
    ring = [(240 + (180 + 13 * math.sin(7 * a)) * math.cos(a), 240 + (180 + 13 * math.sin(7 * a)) * math.sin(a)) for a in (k * math.pi / 90 for k in range(180))]
    d.polygon(ring, fill=PINK, outline=INK, width=8)
    for k in range(9):
        a = k * 2 * math.pi / 9 + .2; x, y = 240 + 126 * math.cos(a), 240 + 126 * math.sin(a); q = a * 2 + k
        d.line((x - 20 * math.cos(q), y - 20 * math.sin(q), x + 20 * math.cos(q), y + 20 * math.sin(q)), fill=(WHITE, GOLD, BLUE)[k % 3], width=17)
    if not odd: _circ(d, 240, 240, 62, (255, 255, 255, 255), LW)      # odd: the hole is gone
    return im

def pizza(odd):
    im, d = _new()
    d.polygon([(240, 456), (66, 118), (414, 118)], fill=(255, 208, 84, 255), outline=INK, width=LW)
    d.rounded_rectangle((38, 46, 442, 142), 48, fill=CRUST, outline=INK, width=LW)
    for i, (x, y) in enumerate(((172, 198), (302, 214), (238, 318))):
        if not (odd and i == 1): _circ(d, x, y, 40, (214, 52, 44, 255), 9)
    return im

def icecream(odd):
    im, d = _new()
    d.polygon([(240, 464), (128, 240), (352, 240)], fill=CRUST, outline=INK, width=LW)
    for a, b in (((172, 262), (280, 384)), ((236, 262), (308, 330)), ((308, 262), (200, 384)), ((244, 262), (172, 330))): d.line(a + b, fill=(180, 112, 50, 255), width=9)
    d.ellipse((96, 66, 384, 282), fill=PINK, outline=INK, width=LW)
    for x in (140, 206, 274, 340): _circ(d, x, 254, 36, PINK)
    d.arc((104, 216, 176, 292), 10, 170, fill=INK, width=9); d.arc((170, 216, 242, 292), 10, 170, fill=INK, width=9)
    d.arc((238, 216, 310, 292), 10, 170, fill=INK, width=9); d.arc((304, 216, 376, 292), 10, 170, fill=INK, width=9)
    if not odd: d.line((254, 44, 290, 10), fill=INK, width=12); _circ(d, 240, 66, 42, RED, 10)      # odd: no cherry
    for x, y, c in ((170, 150, WHITE), (296, 140, GOLD), (232, 190, BLUE), (330, 196, WHITE), (150, 206, GOLD)): _circ(d, x, y, 12, c)
    return im

def burger(odd):
    im, d = _new()
    d.rounded_rectangle((52, 366, 428, 446), 36, fill=CRUST, outline=INK, width=LW)
    d.rounded_rectangle((38, 296, 442, 372), 36, fill=BROWN, outline=INK, width=LW)
    d.polygon([(56, 270), (424, 270), (366, 300), (330, 344), (290, 300)], fill=GOLD, outline=INK, width=8)
    d.rounded_rectangle((34, 234, 446, 280), 22, fill=GREEN, outline=INK, width=9)
    d.pieslice((48, 36, 432, 440), 180, 360, fill=CRUST, outline=INK, width=LW)
    for i, (x, y) in enumerate(((150, 160), (208, 104), (240, 170), (286, 104), (334, 160))):
        if not (odd and i == 2): d.ellipse((x - 21, y - 14, x + 21, y + 14), fill=CREAM, outline=INK, width=6)
    return im

def cookie(odd):
    im, d = _new()
    _circ(d, 240, 240, 208, (222, 164, 96, 255), LW)
    for x, y in ((150, 150), (258, 116), (346, 196), (218, 236), (128, 270), (318, 304), (212, 356)):
        if odd and (x, y) == (218, 236): continue
        _circ(d, x, y, 31, (92, 48, 28, 255)); _circ(d, x - 9, y - 10, 8, (150, 92, 62, 255))
    return im

def sprite(kind, odd=False, size=100):
    k = (kind, odd, int(size))
    if k not in _c: _c[k] = globals()[kind](odd).resize((int(size), int(size)), Image.LANCZOS)
    return _c[k]
